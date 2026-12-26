package com.dimonza.kobolds.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.sound.SoundEvents;
import net.minecraft.world.World;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

/** Hostile cave dweller, at war with the dwarves. */
public class KoboldEntity extends HostileEntity implements GeoEntity, Fighter, Speaker {
    private static final net.minecraft.entity.data.TrackedData<String> SPEECH = net.minecraft.entity.data.DataTracker.registerData(
            KoboldEntity.class, net.minecraft.entity.data.TrackedDataHandlerRegistry.STRING);
    private int speechTicks, tauntCooldown;

    @Override
    protected void initDataTracker() {
        super.initDataTracker();
        dataTracker.startTracking(SPEECH, "");
    }

    @Override
    public String speech() {
        return dataTracker.get(SPEECH);
    }

    private void taunt() {
        if (speechTicks > 0 && --speechTicks == 0) dataTracker.set(SPEECH, "");
        if (tauntCooldown > 0) {
            tauntCooldown--;
        } else if (age % 20 == 0 && getWorld().getClosestPlayer(this, 10) != null) {
            tauntCooldown = 300 + random.nextInt(500);
            dataTracker.set(SPEECH, "speech.kobolds_dwarves.kobold.taunt." + random.nextInt(4));
            speechTicks = 60;
        }
    }

    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.kobold.idle");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.kobold.walk");
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private boolean hadTarget;

    public KoboldEntity(EntityType<? extends KoboldEntity> type, World world) {
        super(type, world);
    }

    public static DefaultAttributeContainer.Builder createKoboldAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 22)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.3)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 4)
                .add(EntityAttributes.GENERIC_ARMOR, 2)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 24);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(2, new CombatGoal<>(this, 1.15, "dagger_attack", 9, "sling_attack", 20));
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.8));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 10));
        goalSelector.add(7, new LookAroundGoal(this));
        targetSelector.add(1, new RevengeGoal(this).setGroupRevenge());
        targetSelector.add(2, new ActiveTargetGoal<>(this, DwarfEntity.class, true));
        targetSelector.add(3, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        taunt();
        boolean hasTarget = getTarget() != null;
        if (hasTarget && !hadTarget) {
            playAction("hiss");
            playSound(SoundEvents.ENTITY_CAT_HISS, 1, 0.7f);
        }
        hadTarget = hasTarget;
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (source.getAttacker() instanceof KoboldEntity) return false;
        return super.damage(source, amount);
    }

    @Override
    public void shootAt(LivingEntity target) {
        ShotEntity shot = new ShotEntity(this, getWorld(), 4);
        shot.setItem(new ItemStack(Items.FLINT));
        double dx = target.getX() - getX();
        double dy = target.getBodyY(0.5) - shot.getY();
        double dz = target.getZ() - getZ();
        shot.setVelocity(dx, dy + Math.sqrt(dx * dx + dz * dz) * 0.15, dz, 1.4f, 4);
        getWorld().spawnEntity(shot);
        playSound(SoundEvents.ENTITY_SNOWBALL_THROW, 1, 0.6f);
    }

    @Override
    public void playAction(String name) {
        triggerAnim("action", name);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 4, state -> state.setAndContinue(state.isMoving() ? WALK : IDLE)));
        AnimationController<KoboldEntity> action = new AnimationController<>(this, "action", 3, state -> PlayState.STOP);
        for (String name : new String[]{"hiss", "dagger_attack", "sling_attack"}) {
            action.triggerableAnim(name, RawAnimation.begin().then("animation.kobold." + name, Animation.LoopType.PLAY_ONCE));
        }
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
