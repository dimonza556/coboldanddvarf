package com.dimonza.kobolds.shroom;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.entity.FolkEntity;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.EntityData;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.Goal;
import net.minecraft.entity.ai.goal.LongDoorInteractGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtCustomerGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.StopFollowingCustomerGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.ai.pathing.MobNavigation;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.CreeperEntity;
import net.minecraft.entity.mob.EndermanEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.potion.PotionUtil;
import net.minecraft.potion.Potions;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.village.TradeOffer;
import net.minecraft.village.TradeOfferList;
import net.minecraft.world.LocalDifficulty;
import net.minecraft.world.ServerWorldAccess;
import net.minecraft.world.World;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * The mushroom folk of the swamps. Grown ones are fly agaric witches and porcini knights, the small ones are
 * sporelings. By day some of them stand about as ordinary toadstools; getting close gives the game away.
 */
public class ShroomEntity extends FolkEntity {
    private static final String[][] LOOKS = {{"shroom_witch", "shroom_knight"}, {"shroomling_red", "shroomling_brown"}};
    private static final TrackedData<Integer> ROLE = DataTracker.registerData(ShroomEntity.class, TrackedDataHandlerRegistry.INTEGER);
    /** hide and seek: how many sporelings a player has found today, and on which day */
    private static final Map<UUID, long[]> FOUND = new HashMap<>();

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private int hideCooldown = 200;

    public ShroomEntity(EntityType<? extends ShroomEntity> type, World world) {
        super(type, world);
        ((MobNavigation) getNavigation()).setCanPathThroughDoors(true);
    }

    public static DefaultAttributeContainer.Builder createShroomAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 30)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.25)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 8)
                .add(EntityAttributes.GENERIC_ATTACK_KNOCKBACK, 1.0)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 32);
    }

    public boolean small() {
        return getType() == Shrooms.SPORELING;
    }

    public int role() {
        return Math.floorMod(dataTracker.get(ROLE), 2);
    }

    public void setRole(int role) {
        dataTracker.set(ROLE, role);
    }

    private boolean knight() {
        return !small() && role() == 1;
    }

    private boolean witch() {
        return !small() && role() == 0;
    }

    /** the name of the model, texture and animation files */
    public String look() {
        return LOOKS[small() ? 1 : 0][role()];
    }

    public boolean hidden() {
        return activity() == POSE_HIDE;
    }

    @Override
    protected void initDataTracker() {
        super.initDataTracker();
        dataTracker.startTracking(ROLE, 0);
    }

    @Override
    public EntityData initialize(ServerWorldAccess world, LocalDifficulty difficulty, SpawnReason reason, EntityData data, NbtCompound nbt) {
        setRole(random.nextInt(2));
        return super.initialize(world, difficulty, reason, data, nbt);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(1, new StayHiddenGoal());
        goalSelector.add(1, new StopFollowingCustomerGoal(this));
        goalSelector.add(1, new LookAtCustomerGoal(this));
        goalSelector.add(2, new LongDoorInteractGoal(this, true));
        goalSelector.add(3, new MeleeAttackGoal(this, 1.1, true));
        goalSelector.add(4, new RoutineGoal());
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.6));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8));
        goalSelector.add(7, new LookAroundGoal(this));
        targetSelector.add(1, new RevengeGoal(this));
        targetSelector.add(2, new ActiveTargetGoal<>(this, HostileEntity.class, 10, true, false,
                e -> knight() && !hidden() && !(e instanceof CreeperEntity) && !(e instanceof EndermanEntity)));
    }

    /** only knights go for a foe; the rest fight only beside a friend they travel with */
    @Override
    public void setTarget(LivingEntity target) {
        if (target instanceof PlayerEntity || target != null && !knight() && companionOf() == null) return;
        super.setTarget(target);
    }

    private class StayHiddenGoal extends Goal {
        StayHiddenGoal() {
            setControls(java.util.EnumSet.of(Goal.Control.MOVE, Goal.Control.LOOK, Goal.Control.JUMP));
        }

        @Override
        public boolean canStart() {
            return hidden();
        }

        @Override
        public void start() {
            getNavigation().stop();
        }
    }

    // ------------------------------------------------------------------ pretending to be a toadstool

    @Override
    protected boolean dormant() {
        return hidden();
    }

    private boolean playtime() {
        long hour = getWorld().getTimeOfDay() % 24000L;
        return hour >= 500 && hour < 11000;
    }

    public void hide() {
        hush();
        getNavigation().stop();
        pose(POSE_HIDE);
    }

    private void popOut() {
        pose(POSE_NONE);
        hideCooldown = 600 + random.nextInt(900);
        playAction("popout");
        playSound(SoundEvents.ENTITY_SLIME_JUMP_SMALL, 1, small() ? 1.6f : 0.9f);
        puff(14);
    }

    private void puff(int count) {
        if (getWorld() instanceof ServerWorld world) {
            world.spawnParticles(ParticleTypes.HAPPY_VILLAGER, getX(), getBodyY(0.7), getZ(), count, 0.5, 0.4, 0.5, 0);
        }
    }

    /** somebody found it: sporelings count this as a round of hide and seek */
    private void found(PlayerEntity player) {
        popOut();
        if (!small()) {
            say("shroom.boo");
            return;
        }
        long day = getWorld().getTimeOfDay() / 24000L;
        long[] score = FOUND.computeIfAbsent(player.getUuid(), id -> new long[]{day, 0});
        if (score[0] != day) {
            score[0] = day;
            score[1] = 0;
        }
        befriend(player, 4);
        if (++score[1] == 3) {
            say("shroom.seek.won");
            ItemStack prize = new ItemStack(Items.EMERALD, 3);
            if (!player.giveItemStack(prize)) player.dropItem(prize, false);
            for (ShroomEntity other : getWorld().getEntitiesByClass(ShroomEntity.class, getBoundingBox().expand(24), e -> e.isAlive())) {
                other.befriend(player, 6);
            }
            playSound(SoundEvents.ENTITY_PLAYER_LEVELUP, 0.6f, 1.4f);
        } else {
            say("shroom.seek");
        }
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        if (hidden()) {
            if (age % 5 == 0) {
                PlayerEntity near = getWorld().getClosestPlayer(this, small() ? 1.8 : 2.4);
                if (near != null && !near.isSpectator()) found(near);
                else if (!playtime()) popOut();
            }
            // the only clue: a giggle of spores now and then
            if (hidden() && age % 70 == 0 && random.nextInt(2) == 0) {
                puff(3);
                playSound(SoundEvents.ENTITY_VEX_AMBIENT, 0.15f, 1.8f);
            }
            return;
        }
        if (getTarget() != null || companionOf() != null) return;
        if (hideCooldown > 0) hideCooldown--;
        else if (age % 20 == 0 && playtime() && random.nextInt(8) == 0 && !hasCustomer() && !hasVehicle() && isOnGround()
                && getWorld().getClosestPlayer(this, 9) == null) {
            hide();
        }
        if (witch() && age % 60 == 0) hex();
    }

    /** a witch puts a cloud of sleepy spores over monsters that come too close */
    private void hex() {
        var foes = getWorld().getEntitiesByClass(HostileEntity.class, getBoundingBox().expand(7), e -> e.isAlive() && !(e instanceof EndermanEntity));
        if (foes.isEmpty() || hasCustomer()) return;
        playAction("cast");
        playSound(SoundEvents.ENTITY_EVOKER_CAST_SPELL, 0.8f, 1.3f);
        for (HostileEntity foe : foes) {
            foe.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 100, 2), this);
            foe.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, 100, 0), this);
            foe.damage(getDamageSources().magic(), 3);
        }
    }

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (!hidden()) return super.interactMob(player, hand);
        if (hand != Hand.MAIN_HAND) return ActionResult.PASS;
        if (!getWorld().isClient) found(player);
        return ActionResult.success(getWorld().isClient);
    }

    /** taking an axe to a toadstool that turns out to be a neighbour offends the whole village */
    @Override
    public boolean damage(DamageSource source, float amount) {
        if (!getWorld().isClient && hidden()) {
            popOut();
            if (source.getAttacker() instanceof PlayerEntity player) {
                for (ShroomEntity other : getWorld().getEntitiesByClass(ShroomEntity.class, getBoundingBox().expand(24), e -> e != this && e.isAlive())) {
                    other.befriend(player, -10);
                }
                boolean hurt = super.damage(source, amount);
                say("shroom.offended");
                return hurt;
            }
        }
        return super.damage(source, amount);
    }

    @Override
    public boolean tryAttack(net.minecraft.entity.Entity target) {
        if (knight()) playAction("slam");
        return super.tryAttack(target);
    }

    @Override
    public boolean isPushable() {
        return !hidden() && super.isPushable();
    }

    // ------------------------------------------------------------------ what every resident has to say for itself

    @Override
    protected String voice() {
        return "shroom";
    }

    @Override
    protected boolean likes(ItemStack stack) {
        return stack.isOf(Items.BONE_MEAL) || stack.isOf(Items.BROWN_MUSHROOM) || stack.isOf(Items.RED_MUSHROOM)
                || stack.isOf(Items.ROTTEN_FLESH) || stack.isOf(Items.MUSHROOM_STEW);
    }

    @Override
    protected ItemStack presentFor(PlayerEntity friend) {
        return switch (random.nextInt(4)) {
            case 0 -> new ItemStack(Items.MUSHROOM_STEW);
            case 1 -> new ItemStack(Items.BONE_MEAL, 8);
            case 2 -> new ItemStack(Items.SLIME_BALL, 4);
            default -> PotionUtil.setPotion(new ItemStack(Items.POTION), Potions.LONG_NIGHT_VISION);
        };
    }

    @Override
    protected boolean isWorkplace(BlockState state) {
        return state.isOf(Blocks.CAULDRON) || state.isOf(Blocks.COMPOSTER) || state.isOf(Blocks.BREWING_STAND) || state.isOf(Shrooms.HEART);
    }

    @Override
    protected void workSwing() {
        greetGesture();
    }

    @Override
    protected void greetGesture() {
        playAction(small() ? "sneeze" : knight() ? "greet" : "cast");
    }

    private void playAction(String name) {
        triggerAnim("action", name + "_" + look());
    }

    @Override
    protected void workSound() {
        playSound(SoundEvents.BLOCK_BREWING_STAND_BREW, 0.3f, 1.3f);
    }

    @Override
    protected SoundEvent tune() {
        return KoboldsDwarves.REEF_TUNE;
    }

    @Override
    protected void fillRecipes() {
        TradeOfferList offers = getOffers();
        if (small()) {
            offers.add(offer(Items.BONE_MEAL, 12, new ItemStack(Items.EMERALD), 8));
        } else if (role() == 1) {
            offers.add(offer(Items.BROWN_MUSHROOM, 16, new ItemStack(Items.EMERALD), 16));
            offers.add(offer(Items.ROTTEN_FLESH, 24, new ItemStack(Items.EMERALD), 16));
            offers.add(offer(Items.EMERALD, 2, new ItemStack(Items.MUSHROOM_STEW), 8));
            offers.add(offer(Items.EMERALD, 3, new ItemStack(Items.SLIME_BALL, 4), 12));
            offers.add(offer(Items.EMERALD, 6, new ItemStack(Items.MYCELIUM, 4), 8));
        } else {
            offers.add(offer(Items.RED_MUSHROOM, 16, new ItemStack(Items.EMERALD), 16));
            offers.add(offer(Items.SPIDER_EYE, 8, new ItemStack(Items.EMERALD), 12));
            offers.add(offer(Items.EMERALD, 6, potion(Potions.LONG_NIGHT_VISION), 4));
            offers.add(offer(Items.EMERALD, 6, potion(Potions.STRONG_LEAPING), 4));
            offers.add(offer(Items.EMERALD, 7, potion(Potions.LONG_WATER_BREATHING), 4));
            offers.add(offer(Items.EMERALD, 8, potion(Potions.LONG_SLOW_FALLING), 4));
        }
    }

    private static ItemStack potion(net.minecraft.potion.Potion potion) {
        return PotionUtil.setPotion(new ItemStack(Items.POTION), potion);
    }

    private static TradeOffer offer(Item pay, int count, ItemStack sell, int uses) {
        return new TradeOffer(new ItemStack(pay, count), sell, uses, 2, 0.05f);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return hidden() ? null : SoundEvents.ENTITY_VILLAGER_AMBIENT;
    }

    @Override
    public float getSoundPitch() {
        return small() ? 1.9f : role() == 0 ? 1.3f : 0.6f;
    }

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        nbt.putInt("Role", role());
        nbt.putBoolean("Hidden", hidden());
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        if (nbt.contains("Role")) setRole(nbt.getInt("Role"));     // before the offers are read
        super.readCustomDataFromNbt(nbt);
        if (nbt.getBoolean("Hidden")) pose(POSE_HIDE);
    }

    // ------------------------------------------------------------------ animation

    private RawAnimation loop(String name) {
        return RawAnimation.begin().thenLoop("animation." + look() + "." + name);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 2, state -> state.setAndContinue(loop(
                hidden() ? "hidden" : state.isMoving() ? "walk" : "idle"))));
        AnimationController<ShroomEntity> action = new AnimationController<>(this, "action", 2, state -> PlayState.STOP);
        String[][] actions = {{"shroom_witch", "cast", "popout"}, {"shroom_knight", "greet", "slam", "popout"},
                {"shroomling_red", "sneeze", "popout"}, {"shroomling_brown", "sneeze", "popout"}};
        for (String[] set : actions) {
            for (int i = 1; i < set.length; i++) {
                action.triggerableAnim(set[i] + "_" + set[0],
                        RawAnimation.begin().then("animation." + set[0] + "." + set[i], Animation.LoopType.PLAY_ONCE));
            }
        }
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
