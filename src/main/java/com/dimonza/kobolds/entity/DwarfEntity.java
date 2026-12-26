package com.dimonza.kobolds.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtCustomerGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.StopFollowingCustomerGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.passive.MerchantEntity;
import net.minecraft.entity.passive.PassiveEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.village.TradeOffer;
import net.minecraft.village.TradeOfferList;
import net.minecraft.world.World;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

/** Friendly trader who fights kobolds and monsters. */
public class DwarfEntity extends MerchantEntity implements GeoEntity, Fighter {
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.dwarf.idle");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.dwarf.walk");
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private int greetCooldown;

    public DwarfEntity(EntityType<? extends DwarfEntity> type, World world) {
        super(type, world);
    }

    public static DefaultAttributeContainer.Builder createDwarfAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 36)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.26)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 7)
                .add(EntityAttributes.GENERIC_ARMOR, 8)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 0.5)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 24);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(1, new StopFollowingCustomerGoal(this));
        goalSelector.add(1, new LookAtCustomerGoal(this));
        goalSelector.add(2, new CombatGoal<>(this, 1.1, "axe_attack", 13, "shoot", 14));
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.7));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8));
        goalSelector.add(7, new LookAroundGoal(this));
        targetSelector.add(1, new RevengeGoal(this).setGroupRevenge());
        targetSelector.add(2, new ActiveTargetGoal<>(this, KoboldEntity.class, true));
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        if (greetCooldown > 0) {
            greetCooldown--;
        } else if (getTarget() == null && age % 10 == 0 && getWorld().getClosestPlayer(this, 5) != null) {
            playAction("greet");
            greetCooldown = 20 * 30;
        }
        if (age % 100 == 0 && getHealth() < getMaxHealth()) heal(1);
    }

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (!isAlive() || hasCustomer() || getTarget() == player) return super.interactMob(player, hand);
        if (!getWorld().isClient && !getOffers().isEmpty()) {
            setCustomer(player);
            sendOffers(player, getDisplayName(), 1);
        }
        return ActionResult.success(getWorld().isClient);
    }

    @Override
    protected void fillRecipes() {
        TradeOfferList offers = getOffers();
        // what the dwarves buy
        offers.add(offer(new ItemStack(Items.COAL, 20), new ItemStack(Items.EMERALD), 16));
        offers.add(offer(new ItemStack(Items.RAW_IRON, 8), new ItemStack(Items.EMERALD), 16));
        // what they sell
        offers.add(offer(new ItemStack(Items.EMERALD, 2), new ItemStack(Items.IRON_INGOT, 4), 12));
        offers.add(offer(new ItemStack(Items.EMERALD, 8), new ItemStack(Items.IRON_PICKAXE), 4));
        offers.add(offer(new ItemStack(Items.EMERALD, 10), new ItemStack(Items.IRON_AXE), 4));
        offers.add(offer(new ItemStack(Items.EMERALD, 3), new ItemStack(Items.LANTERN, 4), 12));
        offers.add(offer(new ItemStack(Items.EMERALD, 14), new ItemStack(Items.DIAMOND), 6));
        offers.add(offer(new ItemStack(Items.DIAMOND, 48), new ItemStack(com.dimonza.kobolds.KoboldsDwarves.BLUNDERBUSS), 1));
    }

    private static TradeOffer offer(ItemStack buy, ItemStack sell, int uses) {
        return new TradeOffer(buy, sell, uses, 2, 0.05f);
    }

    @Override
    protected void afterUsing(TradeOffer offer) {
        int xp = 3 + random.nextInt(4);
        getWorld().spawnEntity(new net.minecraft.entity.ExperienceOrbEntity(getWorld(), getX(), getY() + 0.5, getZ(), xp));
    }

    /** Offers restock over time. */
    @Override
    public void tickMovement() {
        super.tickMovement();
        if (!getWorld().isClient && age % 24000 == 0 && offers != null) {
            for (TradeOffer offer : offers) offer.resetUses();
        }
    }

    public boolean isLeveledMerchant() {
        return false;
    }

    @Override
    public PassiveEntity createChild(ServerWorld world, PassiveEntity other) {
        return null;
    }

    @Override
    public boolean canImmediatelyDespawn(double distanceSquared) {
        return false;
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (source.getAttacker() instanceof DwarfEntity) return false;
        return super.damage(source, amount);
    }

    @Override
    protected net.minecraft.sound.SoundEvent getAmbientSound() {
        return SoundEvents.ENTITY_VILLAGER_AMBIENT;
    }

    @Override
    public float getSoundPitch() {
        return 0.65f;
    }

    @Override
    public void shootAt(LivingEntity target) {
        for (int i = 0; i < 4; i++) {
            ShotEntity shot = new ShotEntity(this, getWorld(), 2.5f);
            shot.setItem(new ItemStack(Items.IRON_NUGGET));
            double dx = target.getX() - getX();
            double dy = target.getBodyY(0.5) - shot.getY();
            double dz = target.getZ() - getZ();
            shot.setVelocity(dx, dy + Math.sqrt(dx * dx + dz * dz) * 0.08, dz, 1.8f, 5);
            getWorld().spawnEntity(shot);
        }
        playSound(SoundEvents.ENTITY_GENERIC_EXPLODE, 0.4f, 1.8f);
    }

    @Override
    public void playAction(String name) {
        triggerAnim("action", name);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 5, state -> state.setAndContinue(state.isMoving() ? WALK : IDLE)));
        AnimationController<DwarfEntity> action = new AnimationController<>(this, "action", 3, state -> PlayState.STOP);
        for (String name : new String[]{"greet", "axe_attack", "shoot"}) {
            action.triggerableAnim(name, RawAnimation.begin().then("animation.dwarf." + name, Animation.LoopType.PLAY_ONCE));
        }
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
