package com.dimonza.kobolds.entity;

import com.dimonza.kobolds.KoboldsDwarves;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.projectile.thrown.ThrownItemEntity;
import net.minecraft.item.Item;
import net.minecraft.item.Items;
import net.minecraft.util.hit.EntityHitResult;
import net.minecraft.util.hit.HitResult;
import net.minecraft.world.World;

/** A sling stone or a blunderbuss pellet. */
public class ShotEntity extends ThrownItemEntity {
    private float power = 3;

    public ShotEntity(EntityType<? extends ShotEntity> type, World world) {
        super(type, world);
    }

    public ShotEntity(LivingEntity owner, World world, float power) {
        super(KoboldsDwarves.SHOT, owner, world);
        this.power = power;
    }

    @Override
    protected Item getDefaultItem() {
        return Items.FLINT;
    }

    @Override
    protected boolean canHit(Entity entity) {
        Entity owner = getOwner();
        // no friendly fire inside one race
        if (owner != null && owner.getType() == entity.getType()) return false;
        return super.canHit(entity);
    }

    @Override
    protected void onEntityHit(EntityHitResult hit) {
        super.onEntityHit(hit);
        hit.getEntity().damage(getDamageSources().thrown(this, getOwner()), power);
    }

    @Override
    protected void onCollision(HitResult hit) {
        super.onCollision(hit);
        if (!getWorld().isClient) discard();
    }
}
