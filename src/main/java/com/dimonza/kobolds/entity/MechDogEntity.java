package com.dimonza.kobolds.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.Goal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.world.World;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.EnumSet;
import java.util.List;
import java.util.UUID;

/** A clockwork dog of the dwarves: pat it and it follows you for a while, otherwise it trots after a dwarf. */
public class MechDogEntity extends PathAwareEntity implements GeoEntity {
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.mech_dog.idle");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.mech_dog.walk");
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private UUID patter;
    private int devotion;

    public MechDogEntity(EntityType<? extends MechDogEntity> type, World world) {
        super(type, world);
    }

    public static DefaultAttributeContainer.Builder createDogAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 20)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.3)
                .add(EntityAttributes.GENERIC_ARMOR, 6);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(2, new Heel());
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.8));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 6));
        goalSelector.add(7, new LookAroundGoal(this));
    }

    private LivingEntity master() {
        if (devotion > 0 && patter != null) {
            PlayerEntity player = getWorld().getPlayerByUuid(patter);
            if (player != null) return player;
        }
        List<DwarfEntity> dwarves = getWorld().getEntitiesByClass(DwarfEntity.class, getBoundingBox().expand(12), d -> d.isAlive());
        return dwarves.isEmpty() ? null : dwarves.stream().filter(DwarfEntity::isBaby).findFirst().orElse(dwarves.get(0));
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        if (devotion > 0) devotion--;
        if (age % 100 == 0 && getHealth() < getMaxHealth()) heal(1);
    }

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (hand != Hand.MAIN_HAND) return ActionResult.PASS;
        if (getWorld() instanceof ServerWorld world) {
            patter = player.getUuid();
            devotion = 20 * 180;
            world.spawnParticles(ParticleTypes.HEART, getX(), getBodyY(1.2), getZ(), 4, 0.3, 0.2, 0.3, 0);
            playSound(SoundEvents.ENTITY_WOLF_AMBIENT, 0.6f, 1.5f);
        }
        return ActionResult.success(getWorld().isClient);
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (source.getAttacker() instanceof DwarfEntity) return false;
        return super.damage(source, amount);
    }

    @Override
    public boolean canImmediatelyDespawn(double distanceSquared) {
        return false;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 3, state -> state.setAndContinue(state.isMoving() ? WALK : IDLE)));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }

    private class Heel extends Goal {
        private LivingEntity master;

        Heel() {
            setControls(EnumSet.of(Goal.Control.MOVE));
        }

        @Override
        public boolean canStart() {
            if (random.nextInt(10) != 0) return false;
            master = master();
            return master != null && squaredDistanceTo(master) > 9;
        }

        @Override
        public void start() {
            getNavigation().startMovingTo(master, 1.1);
        }

        @Override
        public boolean shouldContinue() {
            return !getNavigation().isIdle() && squaredDistanceTo(master) > 4;
        }
    }
}
