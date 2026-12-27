package com.dimonza.kobolds.entity;

import net.minecraft.nbt.NbtCompound;
import com.dimonza.kobolds.item.DivingGear;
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
import net.minecraft.entity.mob.DrownedEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemConvertible;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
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

/** Amphibious fish traders. Their money is prismarine shards; the shaman also changes it for emeralds. */
public class TritonEntity extends FolkEntity {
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
                    fish -> !isBaby() && !fish.getCommandTags().contains("kd_pet")
                            && getWorld().getEntitiesByClass(FishEntity.class, getBoundingBox().expand(24), e -> true).size() > 6));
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
        goalSelector.add(3, new net.minecraft.entity.ai.goal.FleeEntityGoal<>(this, net.minecraft.entity.mob.HostileEntity.class, 8, 1.0, 1.2) {
            @Override
            public boolean canStart() {
                return isBaby() && super.canStart();
            }
        });
        goalSelector.add(4, new RoutineGoal());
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

    /** tritons saved before the diving shop opened get their goods again */
    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        nbt.putInt("Goods", 2);
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        if (nbt.getInt("Goods") < 2) offers = null;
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
                offers.add(new TradeOffer(new ItemStack(shard, 64), new ItemStack(Items.PRISMARINE_CRYSTALS, 16),
                        new ItemStack(DivingGear.SCUBA), 1, 20, 0.05f));
                offers.add(offer(shard, 16, DivingGear.CYLINDER, 1, 8));
            }
            case ANGLER -> {
                offers.add(offer(shard, 6, Items.TROPICAL_FISH, 2, 12));
                offers.add(offer(shard, 5, Items.PUFFERFISH, 2, 12));
                offers.add(offer(shard, 12, Items.TROPICAL_FISH_BUCKET, 1, 4));
                offers.add(offer(Items.PUFFERFISH, 3, shard, 5, 12));
                offers.add(offer(Items.TROPICAL_FISH, 3, shard, 5, 12));
                offers.add(offer(shard, 64, DivingGear.GOGGLES, 1, 1));
                offers.add(offer(shard, 16, DivingGear.CYLINDER, 1, 8));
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
    protected String voice() {
        return "triton";
    }

    @Override
    protected boolean likes(ItemStack stack) {
        return stack.isOf(Items.NAUTILUS_SHELL) || stack.isOf(Items.KELP) || stack.isOf(Items.SEA_PICKLE) || stack.isOf(Items.GLOW_INK_SAC)
                || stack.isOf(Items.CAKE);
    }

    @Override
    protected ItemStack presentFor(PlayerEntity friend) {
        return switch (random.nextInt(4)) {
            case 0 -> new ItemStack(Items.PRISMARINE_SHARD, 4);
            case 1 -> new ItemStack(Items.COOKED_COD, 5);
            case 2 -> new ItemStack(Items.PRISMARINE_CRYSTALS, 2);
            default -> new ItemStack(Items.SEA_PICKLE, 3);
        };
    }

    @Override
    protected boolean isWorkplace(net.minecraft.block.BlockState state) {
        return state.isOf(net.minecraft.block.Blocks.SMOKER) || state.isOf(net.minecraft.block.Blocks.BREWING_STAND)
                || state.isOf(net.minecraft.block.Blocks.CAULDRON) || state.isOf(net.minecraft.block.Blocks.SMITHING_TABLE)
                || state.isOf(net.minecraft.block.Blocks.BARREL);
    }

    @Override
    protected void workSwing() {
        triggerAnim("action", "attack");
    }

    @Override
    protected void greetGesture() {
    }

    /** the little tame fish swim after the children and grown-ups */
    @Override
    protected void mobTick() {
        super.mobTick();
        if (age % 40 == 0) {
            for (FishEntity fish : getWorld().getEntitiesByClass(FishEntity.class, getBoundingBox().expand(8),
                    f -> f.getCommandTags().contains("kd_pet") && f.squaredDistanceTo(this) > 6)) {
                if (random.nextInt(2) == 0) fish.getNavigation().startMovingTo(this, 1.2);
            }
        }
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
        RawAnimation sit = RawAnimation.begin().thenLoop(prefix + "sit");
        RawAnimation dance = RawAnimation.begin().thenLoop(prefix + "dance");
        controllers.add(new AnimationController<>(this, "move", 6, state ->
                state.setAndContinue(activity() == POSE_DANCE ? dance : activity() == POSE_SIT && !state.isMoving() ? sit
                        : isSubmergedInWater() ? swim : state.isMoving() ? walk : idle)));
        AnimationController<TritonEntity> action = new AnimationController<>(this, "action", 3, state -> PlayState.STOP);
        action.triggerableAnim("attack", RawAnimation.begin().then(prefix + "attack", Animation.LoopType.PLAY_ONCE));
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
