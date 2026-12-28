package com.dimonza.kobolds.entity;

import com.dimonza.kobolds.Burrows;
import com.dimonza.kobolds.block.RoundDoorBlock;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.JukeboxBlock;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.FleeEntityGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtCustomerGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.StopFollowingCustomerGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.math.BlockPos;
import net.minecraft.village.TradeOffer;
import net.minecraft.village.TradeOfferList;
import net.minecraft.world.World;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.List;

/** A homebody of the hills: trades food, smokes in the rocking chair, and cannot hear music without dancing. */
public class HobbitEntity extends FolkEntity {
    private static final TrackedData<Boolean> MOUSER = DataTracker.registerData(HobbitEntity.class, TrackedDataHandlerRegistry.BOOLEAN);
    private static final TrackedData<Integer> OLD = DataTracker.registerData(HobbitEntity.class, TrackedDataHandlerRegistry.INTEGER);
    private static final RawAnimation OLD_IDLE = RawAnimation.begin().thenLoop("animation.hobbit.old_idle");
    private static final RawAnimation OLD_WALK = RawAnimation.begin().thenLoop("animation.hobbit.old_walk");
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.hobbit.idle");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.hobbit.walk");
    private static final RawAnimation SIT = RawAnimation.begin().thenLoop("animation.hobbit.sit");
    private static final RawAnimation SMOKE = RawAnimation.begin().thenLoop("animation.hobbit.smoke");
    private static final RawAnimation DANCE = RawAnimation.begin().thenLoop("animation.hobbit.dance");
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    private RockingChairEntity chair;
    private BlockPos door;
    private boolean music, seated;
    private int sitTicks, chairCooldown = 100, chairPatience;

    public HobbitEntity(EntityType<? extends HobbitEntity> type, World world) {
        super(type, world);
    }

    public static DefaultAttributeContainer.Builder createHobbitAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 20)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.27)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 24);
    }

    /** the one hobbit of a village who keeps mice */
    public boolean isMouser() {
        return dataTracker.get(MOUSER);
    }

    public boolean isElder() {
        return dataTracker.get(OLD) == 1;
    }

    public boolean isGranny() {
        return dataTracker.get(OLD) == 2;
    }

    public boolean isOld() {
        return dataTracker.get(OLD) != 0;
    }

    @Override
    protected void initDataTracker() {
        super.initDataTracker();
        dataTracker.startTracking(MOUSER, false);
        dataTracker.startTracking(OLD, 0);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(1, new StopFollowingCustomerGoal(this));
        goalSelector.add(1, new LookAtCustomerGoal(this));
        goalSelector.add(2, new FleeEntityGoal<>(this, HostileEntity.class, 8, 0.9, 1.2));
        goalSelector.add(4, new RoutineGoal());
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.6));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8));
        goalSelector.add(7, new LookAroundGoal(this));
    }

    /** hobbits do not fight, they only keep their friend company */
    @Override
    public void setTarget(LivingEntity target) {
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        if (companionOf() != null) {
            if (hasVehicle()) stopRiding();
            setPositionTarget(getBlockPos(), -1);
            return;
        }
        if (!hasPositionTarget()) setPositionTarget(getBlockPos(), 12);      // never far from home
        if (age % 5 == 0) minDoor();
        if (age % 40 == 3) music = hearsMusic();
        if (isOld() && speech().isEmpty() && random.nextInt(900) == 0) say("elder");
        if (music) {
            dance();
        } else if (getVehicle() instanceof RockingChairEntity seat) {
            relax(seat);
        } else {
            seated = false;
            lookForAChair();
        }
    }

    private void dance() {
        if (hasVehicle()) stopRiding();
        chair = null;
        getNavigation().stop();
        pose(POSE_DANCE);
        if (age % 8 == 0 && getWorld() instanceof ServerWorld world) {
            world.spawnParticles(ParticleTypes.NOTE, getX(), getY() + 1.4, getZ(), 1, 0.3, 0.1, 0.3, 1);
        }
        if (speech().isEmpty() && random.nextInt(120) == 0) say("music");
    }

    private void relax(RockingChairEntity seat) {
        if (!seated) {
            seated = true;
            sitTicks = (600 + random.nextInt(900)) * (isOld() ? 3 : 1);
        }
        getNavigation().stop();
        setYaw(seat.getYaw());
        setBodyYaw(seat.getYaw());
        boolean smoking = !isBaby() && !isGranny() && !hasCustomer();
        pose(smoking ? POSE_SMOKE : POSE_SIT);
        if (smoking && age % 100 > 62 && age % 100 < 90 && age % 4 == 0 && getWorld() instanceof ServerWorld world) {
            double yaw = Math.toRadians(headYaw);
            world.spawnParticles(ParticleTypes.SMOKE, getX() - Math.sin(yaw) * 0.45, getY() + 0.92, getZ() + Math.cos(yaw) * 0.45,
                    3, 0.04, 0.04, 0.04, 0.004);
        }
        if (smoking && speech().isEmpty() && random.nextInt(500) == 0) say("smoke");
        if (--sitTicks <= 0 || getAttacker() != null && age - getLastAttackedTime() < 40) {
            stopRiding();
            chairCooldown = isOld() ? 100 + random.nextInt(200) : 600 + random.nextInt(900);
        }
    }

    private void lookForAChair() {
        if (hasCustomer()) return;
        if (chair != null) {
            if (!chair.isAlive() || chair.hasPassengers() || --chairPatience <= 0) {
                chair = null;
                chairCooldown = 200;
            } else if (squaredDistanceTo(chair) < 2.6) {
                startRiding(chair);
                chair = null;
            } else if (getNavigation().isIdle()) {
                getNavigation().startMovingTo(chair, 0.7);
            }
            return;
        }
        if (--chairCooldown > 0) return;
        chairCooldown = 100 + random.nextInt(200);
        List<RockingChairEntity> free = getWorld().getEntitiesByClass(RockingChairEntity.class, getBoundingBox().expand(8, 3, 8),
                c -> c.isAlive() && !c.hasPassengers());
        if (!free.isEmpty()) {
            chair = free.get(random.nextInt(free.size()));
            chairPatience = 200;
        }
    }

    private boolean hearsMusic() {
        return BlockPos.findClosest(getBlockPos(), 10, 4, this::isPlaying).isPresent();
    }

    private boolean isPlaying(BlockPos pos) {
        BlockState state = getWorld().getBlockState(pos);
        if (!state.isOf(Blocks.JUKEBOX) || !state.get(JukeboxBlock.HAS_RECORD)) return false;
        BlockEntity box = getWorld().getBlockEntity(pos);
        if (box == null) return false;
        NbtCompound nbt = box.createNbt();
        return !nbt.contains("IsPlaying") || nbt.getBoolean("IsPlaying");
    }

    /** opens the round door on the way through and closes it behind */
    private void minDoor() {
        if (door != null) {
            if (door.getSquaredDistance(getBlockPos()) > 3) {
                BlockState state = getWorld().getBlockState(door);
                if (state.getBlock() instanceof RoundDoorBlock && state.get(RoundDoorBlock.OPEN)) RoundDoorBlock.swing(getWorld(), door, state, false);
                door = null;
            }
            return;
        }
        if (getNavigation().isIdle()) return;
        for (BlockPos p : BlockPos.iterate(getBlockPos().add(-1, 0, -1), getBlockPos().add(1, 0, 1))) {
            BlockState state = getWorld().getBlockState(p);
            if (state.getBlock() instanceof RoundDoorBlock && !state.get(RoundDoorBlock.OPEN)) {
                door = p.toImmutable();
                RoundDoorBlock.swing(getWorld(), door, state, true);
                return;
            }
        }
    }

    @Override
    public double getHeightOffset() {
        return 0.12;
    }

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        ActionResult result = super.interactMob(player, hand);
        if (!getWorld().isClient && hand == Hand.MAIN_HAND && !isBaby() && hasCustomer()) {
            if (isMouser()) say("mouse.keeper");
            else if (isOld()) say("elder");
        }
        return result;
    }

    @Override
    protected void fillRecipes() {
        TradeOfferList offers = getOffers();
        offers.add(offer(new ItemStack(Items.WHEAT, 18), new ItemStack(Items.EMERALD), 16));
        offers.add(offer(new ItemStack(Items.POTATO, 20), new ItemStack(Items.EMERALD), 16));
        if (isMouser()) offers.add(offer(new ItemStack(Items.EMERALD, 12), new ItemStack(Burrows.PET_MOUSE_ITEM), 1));
        offers.add(offer(new ItemStack(Items.EMERALD), new ItemStack(Items.BREAD, 6), 12));
        offers.add(offer(new ItemStack(Items.EMERALD, 2), new ItemStack(Items.PUMPKIN_PIE, 4), 12));
        offers.add(offer(new ItemStack(Items.EMERALD, 4), new ItemStack(Items.CAKE), 4));
        offers.add(offer(new ItemStack(Items.EMERALD, 8), new ItemStack(Burrows.ROCKING_CHAIR_ITEM), 3));
    }

    private static TradeOffer offer(ItemStack buy, ItemStack sell, int uses) {
        return new TradeOffer(buy, sell, uses, 2, 0.05f);
    }

    @Override
    protected String voice() {
        return "hobbit";
    }

    @Override
    protected boolean likes(ItemStack stack) {
        return stack.isOf(Items.CAKE) || stack.isOf(Items.COOKIE) || stack.isOf(Items.PUMPKIN_PIE) || stack.isOf(Items.SWEET_BERRIES);
    }

    @Override
    protected ItemStack presentFor(PlayerEntity friend) {
        return switch (random.nextInt(4)) {
            case 0 -> new ItemStack(Items.PUMPKIN_PIE, 2);
            case 1 -> new ItemStack(Items.BREAD, 5);
            case 2 -> new ItemStack(Items.COOKIE, 8);
            default -> new ItemStack(Items.APPLE, 5);
        };
    }

    @Override
    protected boolean isWorkplace(BlockState state) {
        return state.isOf(Blocks.CRAFTING_TABLE) || state.isOf(Blocks.COMPOSTER) || state.isOf(Blocks.SMOKER) || state.isOf(Blocks.BARREL);
    }

    @Override
    protected void workSwing() {
        playAction("greet");
    }

    @Override
    protected void greetGesture() {
        if (!hasVehicle()) playAction("greet");
    }

    private void playAction(String name) {
        triggerAnim("action", name);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SoundEvents.ENTITY_VILLAGER_AMBIENT;
    }

    @Override
    public float getSoundPitch() {
        return isBaby() ? 1.7f : 1.25f;
    }

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        nbt.putBoolean("Mouser", isMouser());
        nbt.putBoolean("Elder", isElder());
        nbt.putBoolean("Granny", isGranny());
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        dataTracker.set(MOUSER, nbt.getBoolean("Mouser"));
        dataTracker.set(OLD, nbt.getBoolean("Elder") ? 1 : nbt.getBoolean("Granny") ? 2 : 0);
        super.readCustomDataFromNbt(nbt);
        if (isOld()) getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED).setBaseValue(0.19);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 5, state -> state.setAndContinue(
                activity() == POSE_SMOKE ? SMOKE : hasVehicle() ? SIT : state.isMoving() ? (isOld() ? OLD_WALK : WALK)
                        : activity() == POSE_DANCE ? DANCE : activity() == POSE_SIT ? SIT : isOld() ? OLD_IDLE : IDLE)));
        AnimationController<HobbitEntity> action = new AnimationController<>(this, "action", 3, state -> PlayState.STOP);
        action.triggerableAnim("greet", RawAnimation.begin().then("animation.hobbit.greet", Animation.LoopType.PLAY_ONCE));
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
