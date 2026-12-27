package com.dimonza.kobolds.item;

import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Hand;
import net.minecraft.util.TypedActionResult;
import net.minecraft.world.World;

/** A full bottle of air: use it to refill the tanks you are wearing. */
public class AirCylinderItem extends Item {
    public AirCylinderItem(Settings settings) {
        super(settings);
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity player, Hand hand) {
        ItemStack cylinder = player.getStackInHand(hand);
        ItemStack tanks = player.getEquippedStack(EquipmentSlot.CHEST);
        if (!(tanks.getItem() instanceof ScubaItem) || ScubaItem.air(tanks) >= ScubaItem.CAPACITY) {
            if (!world.isClient) {
                player.sendMessage(Text.translatable(tanks.getItem() instanceof ScubaItem
                        ? "message.kobolds_dwarves.tanks_full" : "message.kobolds_dwarves.wear_tanks"), true);
            }
            return TypedActionResult.fail(cylinder);
        }
        if (!world.isClient) {
            ScubaItem.setAir(tanks, ScubaItem.CAPACITY);
            if (!player.getAbilities().creativeMode) cylinder.decrement(1);
            player.sendMessage(Text.translatable("message.kobolds_dwarves.refilled", ScubaItem.clock(ScubaItem.CAPACITY)), true);
            world.playSound(null, player.getBlockPos(), SoundEvents.ITEM_BOTTLE_FILL, SoundCategory.PLAYERS, 1, 0.7f);
        }
        return TypedActionResult.success(cylinder, world.isClient);
    }
}
