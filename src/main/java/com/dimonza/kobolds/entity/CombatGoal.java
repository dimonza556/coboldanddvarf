package com.dimonza.kobolds.entity;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.Goal;
import net.minecraft.entity.mob.PathAwareEntity;

import java.util.EnumSet;

/** Melee when close, ranged when far. Damage lands at the right moment of the animation. */
public class CombatGoal<T extends PathAwareEntity & Fighter> extends Goal {
    private final T mob;
    private final String melee;
    private final int meleeHitTick;
    private final String ranged;
    private final int rangedHitTick;
    private final double speed;
    private int cooldown;
    private int windup = -1;
    private boolean shooting;

    public CombatGoal(T mob, double speed, String melee, int meleeHitTick, String ranged, int rangedHitTick) {
        this.mob = mob;
        this.speed = speed;
        this.melee = melee;
        this.meleeHitTick = meleeHitTick;
        this.ranged = ranged;
        this.rangedHitTick = rangedHitTick;
        setControls(EnumSet.of(Goal.Control.MOVE, Goal.Control.LOOK));
    }

    @Override
    public boolean canStart() {
        LivingEntity target = mob.getTarget();
        return !mob.isBaby() && target != null && target.isAlive();
    }

    @Override
    public boolean shouldRunEveryTick() {
        return true;
    }

    @Override
    public void stop() {
        windup = -1;
        mob.getNavigation().stop();
    }

    @Override
    public void tick() {
        LivingEntity target = mob.getTarget();
        if (target == null) return;
        mob.getLookControl().lookAt(target, 30, 30);
        double distance = mob.squaredDistanceTo(target);
        boolean sees = mob.getVisibilityCache().canSee(target);
        double reach = 4.0 + target.getWidth() * 2;
        if (cooldown > 0) cooldown--;

        if (windup >= 0) {
            mob.getNavigation().stop();
            if (--windup < 0 && sees) {
                if (shooting) mob.shootAt(target);
                else if (mob.squaredDistanceTo(target) <= reach * 2) mob.tryAttack(target);
            }
            return;
        }
        if (distance <= reach) {
            mob.getNavigation().stop();
            if (cooldown == 0) begin(false, melee, meleeHitTick, 26);
        } else if (sees && distance > 36 && distance < 256 && cooldown == 0) {
            begin(true, ranged, rangedHitTick, 60);
        } else {
            mob.getNavigation().startMovingTo(target, speed);
        }
    }

    private void begin(boolean ranged, String animation, int hitTick, int rest) {
        shooting = ranged;
        windup = hitTick;
        cooldown = rest;
        mob.playAction(animation);
    }
}
