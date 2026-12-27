package com.dimonza.kobolds.item;

import com.dimonza.kobolds.KoboldsDwarves;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.item.v1.FabricItemSettings;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;

public final class DivingGear {
    public static final Item GOGGLES = Registry.register(Registries.ITEM, KoboldsDwarves.id("diving_goggles"),
            new ArmorItem(DivingArmorMaterial.INSTANCE, ArmorItem.Type.HELMET, new FabricItemSettings().maxCount(1)));
    public static final Item SCUBA = Registry.register(Registries.ITEM, KoboldsDwarves.id("scuba_tank"),
            new ScubaItem(new FabricItemSettings().maxCount(1)));
    public static final Item CYLINDER = Registry.register(Registries.ITEM, KoboldsDwarves.id("air_cylinder"),
            new AirCylinderItem(new FabricItemSettings().maxCount(16)));

    public static void register() {
        ServerTickEvents.END_SERVER_TICK.register(server -> {
            for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
                breathe(player);
            }
        });
    }

    private static void breathe(ServerPlayerEntity player) {
        ItemStack tanks = player.getEquippedStack(EquipmentSlot.CHEST);
        if (!(tanks.getItem() instanceof ScubaItem) || !player.isSubmergedIn(FluidTags.WATER)) return;
        int air = ScubaItem.air(tanks);
        if (air <= 0 || player.getAbilities().invulnerable) return;
        player.setAir(player.getMaxAir());
        if (player.age % 20 != 0) return;
        ScubaItem.setAir(tanks, --air);
        if (air == 0) player.sendMessage(Text.translatable("message.kobolds_dwarves.tanks_empty"), true);
        else if (air % 60 == 0 || air == 30 || air <= 10) {
            player.sendMessage(Text.translatable("message.kobolds_dwarves.air_left", ScubaItem.clock(air)), true);
        }
    }
}
