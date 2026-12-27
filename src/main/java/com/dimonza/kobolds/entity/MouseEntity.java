package com.dimonza.kobolds.entity;

import com.dimonza.kobolds.Burrows;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.Goal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.EnumSet;
import java.util.UUID;

/** A tiny pet: runs after its owner, sits up and washes itself when told to stay. */
public class MouseEntity extends PathAwareEntity implements GeoEntity {
    private static final TrackedData<Boolean> SITTING = DataTracker.registerData(MouseEntity.class, TrackedDataHandlerRegistry.BOOLEAN);
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.pet_mouse.idle");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.pet_mouse.walk");
    private static final RawAnimation SIT = RawAnimation.begin().thenLoop("animation.pet_mouse.sit");
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private UUID owner;

    public MouseEntity(EntityType<? extends MouseEntity> type, World world) {
        super(type, world);
        setPersistent();
    }

    public static DefaultAttributeContainer.Builder createMouseAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 8)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.3);
    }

    public void setOwner(PlayerEntity player) {
        owner = player.getUuid();
    }

    @Override
    protected void initDataTracker() {
        super.initDataTracker();
        dataTracker.startTracking(SITTING, false);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(2, new FollowOwner());
        goalSelector.add(5, new WanderAroundGoal(this, 0.8, 60) {
            @Override
            public boolean canStart() {
                return !dataTracker.get(SITTING) && super.canStart();
            }
        });
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 6));
        goalSelector.add(7, new LookAroundGoal(this));
    }

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (hand != Hand.MAIN_HAND) return ActionResult.PASS;
        if (getWorld() instanceof ServerWorld world) {
            if (player.getUuid().equals(owner)) {
                dataTracker.set(SITTING, !dataTracker.get(SITTING));
                getNavigation().stop();
                world.spawnParticles(ParticleTypes.HEART, getX(), getY() + 0.5, getZ(), 2, 0.15, 0.1, 0.15, 0);
            }
            playSound(Burrows.SQUEAK, 0.7f, 1);
        }
        return ActionResult.success(getWorld().isClient);
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (source.getAttacker() != null && source.getAttacker().getUuid().equals(owner)) return false;
        return super.damage(source, amount);
    }

    @Override
    public boolean canImmediatelyDespawn(double distanceSquared) {
        return false;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return Burrows.SQUEAK;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return Burrows.SQUEAK;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return Burrows.SQUEAK;
    }

    @Override
    public int getMinAmbientSoundDelay() {
        return 200;
    }

    @Override
    protected float getSoundVolume() {
        return 0.5f;
    }

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        if (owner != null) nbt.putUuid("Owner", owner);
        nbt.putBoolean("Sitting", dataTracker.get(SITTING));
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        if (nbt.containsUuid("Owner")) owner = nbt.getUuid("Owner");
        dataTracker.set(SITTING, nbt.getBoolean("Sitting"));
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 3, state -> state.setAndContinue(
                state.isMoving() ? WALK : dataTracker.get(SITTING) ? SIT : IDLE)));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }

    private class FollowOwner extends Goal {
        private PlayerEntity master;

        FollowOwner() {
            setControls(EnumSet.of(Goal.Control.MOVE));
        }

        @Override
        public boolean canStart() {
            if (owner == null || dataTracker.get(SITTING)) return false;
            master = getWorld().getPlayerByUuid(owner);
            return master != null && !master.isSpectator() && squaredDistanceTo(master) > 5;
        }

        @Override
        public boolean shouldContinue() {
            return !dataTracker.get(SITTING) && master.isAlive() && squaredDistanceTo(master) > 3;
        }

        @Override
        public void tick() {
            if (age % 5 != 0) return;
            if (squaredDistanceTo(master) > 12 * 12) {           // lost: scurry straight back to the feet
                BlockPos p = master.getBlockPos();
                refreshPositionAndAngles(p.getX() + 0.5, master.getY(), p.getZ() + 0.5, getYaw(), getPitch());
                getNavigation().stop();
            } else {
                getNavigation().startMovingTo(master, 1.35);
            }
        }

        @Override
        public void stop() {
            getNavigation().stop();
        }
    }
}
