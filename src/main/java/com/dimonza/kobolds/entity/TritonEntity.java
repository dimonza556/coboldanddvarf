package com.dimonza.kobolds.entity;

import net.minecraft.entity.Entity;
import net.minecraft.util.math.Vec3d;
import net.minecraft.entity.passive.FishEntity;
import net.minecraft.entity.ai.goal.SwimAroundGoal;
import net.minecraft.entity.ai.control.YawAdjustingLookControl;
import net.minecraft.entity.ai.control.AquaticMoveControl;
import net.minecraft.entity.MovementType;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtCustomerGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.StopFollowingCustomerGoal;
import net.minecraft.entity.ai.goal.WanderAroundGoal;
import net.minecraft.entity.ai.pathing.AmphibiousSwimNavigation;
import net.minecraft.entity.ai.pathing.EntityNavigation;
import net.minecraft.entity.ai.pathing.PathNodeType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.DrownedEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.passive.MerchantEntity;
import net.minecraft.entity.passive.PassiveEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemConvertible;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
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

/** Amphibious fish traders. Their money is prismarine shards; the shaman also changes it for emeralds. */
public class TritonEntity extends MerchantEntity implements GeoEntity {
    public enum Kind { GUARD, SHAMAN, HUNTER, ANGLER }

    private final Kind kind;
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public TritonEntity(EntityType<? extends TritonEntity> type, World world, Kind kind) {
        super(type, world);
        this.kind = kind;
        setPathfindingPenalty(PathNodeType.WATER, 0);
        moveControl = new AquaticMoveControl(this, 85, 10, 0.3f, 1.0f, false);
        lookControl = new YawAdjustingLookControl(this, 10);
        // hunters and anglers catch fish, but always leave a few alive
        if (kind == Kind.HUNTER || kind == Kind.ANGLER) {
            targetSelector.add(3, new ActiveTargetGoal<>(this, FishEntity.class, 200, true, false,
                    fish -> getWorld().getEntitiesByClass(FishEntity.class, getBoundingBox().expand(24), e -> true).size() > 6));
        }
    }

    public static DefaultAttributeContainer.Builder createTritonAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 30)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.25)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 6)
                .add(EntityAttributes.GENERIC_ARMOR, 4)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 24);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(1, new StopFollowingCustomerGoal(this));
        goalSelector.add(1, new LookAtCustomerGoal(this));
        goalSelector.add(2, new MeleeAttackGoal(this, 1.2, false));
        goalSelector.add(5, new SwimAroundGoal(this, 0.8, 40) {
            @Override
            public boolean canStart() {
                return isTouchingWater() && super.canStart();
            }
        });
        goalSelector.add(5, new WanderAroundGoal(this, 0.7, 80) {
            @Override
            public boolean canStart() {
                return !isTouchingWater() && super.canStart();
            }
        });
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8));
        goalSelector.add(7, new LookAroundGoal(this));
        targetSelector.add(1, new RevengeGoal(this).setGroupRevenge());
        targetSelector.add(2, new ActiveTargetGoal<>(this, DrownedEntity.class, true));
    }

    @Override
    public void travel(Vec3d movementInput) {
        if (canMoveVoluntarily() && isTouchingWater()) {
            updateVelocity(getMovementSpeed(), movementInput);
            move(MovementType.SELF, getVelocity());
            setVelocity(getVelocity().multiply(0.9));
        } else {
            super.travel(movementInput);
        }
    }

    @Override
    protected EntityNavigation createNavigation(World world) {
        return new AmphibiousSwimNavigation(this, world);
    }

    @Override
    public boolean canBreatheInWater() {
        return true;
    }

    @Override
    public boolean isPushedByFluids() {
        return false;
    }

    @Override
    public boolean tryAttack(Entity target) {
        triggerAnim("action", "attack");
        return super.tryAttack(target);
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
        ItemConvertible shard = Items.PRISMARINE_SHARD;
        switch (kind) {
            case HUNTER -> {
                offers.add(offer(shard, 3, Items.COD, 4, 16));
                offers.add(offer(shard, 4, Items.SALMON, 4, 16));
                offers.add(offer(Items.COD, 8, shard, 3, 16));
                offers.add(offer(shard, 8, Items.FISHING_ROD, 1, 3));
            }
            case GUARD -> {
                offers.add(offer(shard, 4, Items.COOKED_COD, 4, 16));
                offers.add(offer(shard, 5, Items.COOKED_SALMON, 4, 16));
                offers.add(offer(Items.SALMON, 8, shard, 4, 16));
                offers.add(offer(shard, 48, Items.TRIDENT, 1, 1));
            }
            case ANGLER -> {
                offers.add(offer(shard, 6, Items.TROPICAL_FISH, 2, 12));
                offers.add(offer(shard, 5, Items.PUFFERFISH, 2, 12));
                offers.add(offer(shard, 12, Items.TROPICAL_FISH_BUCKET, 1, 4));
                offers.add(offer(Items.PUFFERFISH, 3, shard, 5, 12));
                offers.add(offer(Items.TROPICAL_FISH, 3, shard, 5, 12));
            }
            case SHAMAN -> {
                // the only place to change prismarine for emeralds; selling back costs more, so no loop
                offers.add(offer(shard, 8, Items.EMERALD, 1, 32));
                offers.add(offer(Items.PRISMARINE_CRYSTALS, 5, Items.EMERALD, 1, 16));
                offers.add(offer(Items.EMERALD, 1, shard, 5, 32));
                offers.add(offer(shard, 10, Items.SEA_LANTERN, 2, 8));
            }
        }
    }

    private static TradeOffer offer(ItemConvertible buy, int buyCount, ItemConvertible sell, int sellCount, int uses) {
        return new TradeOffer(new ItemStack(buy, buyCount), new ItemStack(sell, sellCount), uses, 2, 0.05f);
    }

    @Override
    protected void afterUsing(TradeOffer offer) {
    }

    @Override
    public void tickMovement() {
        tickHandSwing();
        super.tickMovement();
        if (!getWorld().isClient && age % 24000 == 0 && offers != null) {
            for (TradeOffer offer : offers) offer.resetUses();
        }
        if (!getWorld().isClient && age % 100 == 0 && getHealth() < getMaxHealth()) heal(1);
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
        if (source.getAttacker() instanceof TritonEntity) return false;
        return super.damage(source, amount);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return isTouchingWater() ? SoundEvents.ENTITY_DOLPHIN_AMBIENT_WATER : SoundEvents.ENTITY_FROG_AMBIENT;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        String prefix = "animation.triton_" + kind.name().toLowerCase(java.util.Locale.ROOT) + ".";
        RawAnimation idle = RawAnimation.begin().thenLoop(prefix + "idle");
        RawAnimation walk = RawAnimation.begin().thenLoop(prefix + "walk");
        RawAnimation swim = RawAnimation.begin().thenLoop(prefix + "swim");
        controllers.add(new AnimationController<>(this, "move", 6, state ->
                state.setAndContinue(isSubmergedInWater() ? swim : state.isMoving() ? walk : idle)));
        AnimationController<TritonEntity> action = new AnimationController<>(this, "action", 3, state -> PlayState.STOP);
        action.triggerableAnim("attack", RawAnimation.begin().then(prefix + "attack", Animation.LoopType.PLAY_ONCE));
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
