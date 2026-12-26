package com.dimonza.kobolds.item;

import com.dimonza.kobolds.entity.ShotEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.Hand;
import net.minecraft.util.TypedActionResult;
import net.minecraft.world.World;

/** The dwarves' gun: a short-range spread of iron pellets. */
public class BlunderbussItem extends Item {
    public BlunderbussItem(Settings settings) {
        super(settings);
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (!world.isClient) {
            for (int i = 0; i < 7; i++) {
                ShotEntity shot = new ShotEntity(user, world, 3.0f);
                shot.setItem(new ItemStack(Items.IRON_NUGGET));
                shot.setVelocity(user, user.getPitch(), user.getYaw(), 0, 2.2f, 6);
                world.spawnEntity(shot);
            }
            stack.damage(1, user, player -> player.sendToolBreakStatus(hand));
        }
        world.playSound(null, user.getX(), user.getY(), user.getZ(), SoundEvents.ENTITY_GENERIC_EXPLODE, SoundCategory.PLAYERS, 0.5f, 1.7f);
        // recoil
        float yaw = user.getYaw() * ((float) Math.PI / 180);
        user.addVelocity(Math.sin(yaw) * 0.2, 0.05, -Math.cos(yaw) * 0.2);
        user.getItemCooldownManager().set(this, 30);
        return TypedActionResult.success(stack, world.isClient);
    }

    @Override
    public boolean canRepair(ItemStack stack, ItemStack ingredient) {
        return ingredient.isOf(Items.IRON_INGOT) || super.canRepair(stack, ingredient);
    }
}
