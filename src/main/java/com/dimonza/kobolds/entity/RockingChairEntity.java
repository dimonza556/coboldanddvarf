package com.dimonza.kobolds.entity;

import com.dimonza.kobolds.Burrows;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.registry.tag.DamageTypeTags;
import net.minecraft.sound.SoundEvent;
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

/** A rocking chair. It is a creature only in the eyes of the game: it rocks while somebody sits in it. */
public class RockingChairEntity extends PathAwareEntity implements GeoEntity {
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.rocking_chair.idle");
    private static final RawAnimation ROCK = RawAnimation.begin().thenLoop("animation.rocking_chair.rock");
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public RockingChairEntity(EntityType<? extends RockingChairEntity> type, World world) {
        super(type, world);
        setPersistent();
    }

    public static DefaultAttributeContainer.Builder createChairAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 6)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 1);
    }

    @Override
    public void tick() {
        super.tick();
        bodyYaw = prevBodyYaw = headYaw = prevHeadYaw = getYaw();
    }

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (player.isSneaking() || hasPassengers()) return ActionResult.PASS;
        if (!getWorld().isClient) player.startRiding(this);
        return ActionResult.success(getWorld().isClient);
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (source.isIn(DamageTypeTags.BYPASSES_INVULNERABILITY)) return super.damage(source, amount);
        if (getWorld().isClient || !(source.getAttacker() instanceof PlayerEntity player) || isRemoved()) return false;
        if (!player.getAbilities().creativeMode) dropItem(Burrows.ROCKING_CHAIR_ITEM);
        playSound(SoundEvents.BLOCK_WOOD_BREAK, 1, 1);
        discard();
        return true;
    }

    @Override
    public double getMountedHeightOffset() {
        return 0.26;
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return null;           // whoever sits in it does not steer it
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    protected void pushAway(Entity entity) {
    }

    @Override
    public boolean canImmediatelyDespawn(double distanceSquared) {
        return false;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.BLOCK_WOOD_HIT;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "rock", 8, state -> state.setAndContinue(hasPassengers() ? ROCK : IDLE)));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
