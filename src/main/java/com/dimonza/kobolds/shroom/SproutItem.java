package com.dimonza.kobolds.shroom;

import net.minecraft.entity.SpawnReason;
import net.minecraft.item.Item;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.math.BlockPos;

/** A sprout given by the mycelium to a good friend: planted, it grows into a sporeling that lives there. */
public class SproutItem extends Item {
    public SproutItem(Settings settings) {
        super(settings);
    }

    @Override
    public ActionResult useOnBlock(ItemUsageContext context) {
        if (!(context.getWorld() instanceof ServerWorld world) || context.getPlayer() == null) return ActionResult.SUCCESS;
        BlockPos pos = context.getBlockPos().offset(context.getSide());
        ShroomEntity child = Shrooms.SPORELING.create(world);
        if (child == null) return ActionResult.FAIL;
        child.refreshPositionAndAngles(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, world.getRandom().nextFloat() * 360, 0);
        child.initialize(world, world.getLocalDifficulty(pos), SpawnReason.SPAWN_EGG, null, null);
        child.setPersistent();
        child.settleWith(context.getPlayer());
        world.spawnEntity(child);
        child.say("shroom.born");
        world.spawnParticles(ParticleTypes.HEART, pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5, 6, 0.3, 0.3, 0.3, 0);
        world.playSound(null, pos, SoundEvents.BLOCK_FUNGUS_PLACE, SoundCategory.BLOCKS, 1, 1);
        context.getStack().decrement(1);
        return ActionResult.CONSUME;
    }
}
