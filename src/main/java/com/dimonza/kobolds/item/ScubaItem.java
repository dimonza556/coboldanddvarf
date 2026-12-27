package com.dimonza.kobolds.item;

import net.minecraft.client.item.TooltipContext;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.ItemStack;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.world.World;

import java.util.List;

/** Worn instead of a chestplate. The air left in the tanks is kept on the stack, in seconds. */
public class ScubaItem extends ArmorItem {
    public static final int CAPACITY = 600;

    public ScubaItem(Settings settings) {
        super(DivingArmorMaterial.INSTANCE, Type.CHESTPLATE, settings);
    }

    public static int air(ItemStack stack) {
        return stack.hasNbt() && stack.getNbt().contains("Air") ? stack.getNbt().getInt("Air") : CAPACITY;
    }

    public static void setAir(ItemStack stack, int seconds) {
        stack.getOrCreateNbt().putInt("Air", Math.max(0, Math.min(CAPACITY, seconds)));
    }

    public static String clock(int seconds) {
        return String.format("%d:%02d", seconds / 60, seconds % 60);
    }

    @Override
    public boolean isItemBarVisible(ItemStack stack) {
        return true;
    }

    @Override
    public int getItemBarStep(ItemStack stack) {
        return Math.round(13f * air(stack) / CAPACITY);
    }

    @Override
    public int getItemBarColor(ItemStack stack) {
        return air(stack) > CAPACITY / 5 ? 0x4fd8ff : 0xff5040;
    }

    @Override
    public void appendTooltip(ItemStack stack, World world, List<Text> tooltip, TooltipContext context) {
        tooltip.add(Text.translatable("tooltip.kobolds_dwarves.air", clock(air(stack))).formatted(Formatting.AQUA));
    }
}
