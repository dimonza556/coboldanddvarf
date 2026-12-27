package com.dimonza.kobolds.item;

import com.dimonza.kobolds.Burrows;
import com.dimonza.kobolds.entity.MouseEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

/** Sets down a rocking chair, or lets the mouse out of your pocket. */
public class PetItem extends Item {
    private final boolean mouse;

    public PetItem(Settings settings, boolean mouse) {
        super(settings);
        this.mouse = mouse;
    }

    @Override
    public ActionResult useOnBlock(ItemUsageContext context) {
        World world = context.getWorld();
        if (world.isClient) return ActionResult.SUCCESS;
        MobEntity mob = mouse ? Burrows.MOUSE.create(world) : Burrows.ROCKING_CHAIR.create(world);
        if (mob == null || context.getPlayer() == null) return ActionResult.FAIL;
        BlockPos at = context.getBlockPos().offset(context.getSide());
        float yaw = Math.round((context.getPlayer().getYaw() + 180) / 45) * 45;    // towards the one who put it down
        mob.refreshPositionAndAngles(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, yaw, 0);
        if (mob instanceof MouseEntity pet) pet.setOwner(context.getPlayer());
        if (!world.isSpaceEmpty(mob)) return ActionResult.FAIL;
        world.spawnEntity(mob);
        world.playSound(null, at, mouse ? Burrows.SQUEAK : SoundEvents.BLOCK_WOOD_PLACE, net.minecraft.sound.SoundCategory.NEUTRAL, 0.8f, 1);
        if (!context.getPlayer().getAbilities().creativeMode) context.getStack().decrement(1);
        return ActionResult.CONSUME;
    }
}
