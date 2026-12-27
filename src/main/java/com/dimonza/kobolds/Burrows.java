package com.dimonza.kobolds;

import com.dimonza.kobolds.block.RoundBlock;
import com.dimonza.kobolds.block.RoundDoorBlock;
import com.dimonza.kobolds.entity.HobbitEntity;
import com.dimonza.kobolds.entity.MouseEntity;
import com.dimonza.kobolds.entity.RockingChairEntity;
import com.dimonza.kobolds.item.PetItem;
import net.fabricmc.fabric.api.item.v1.FabricItemSettings;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricEntityTypeBuilder;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.entity.EntityDimensions;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemConvertible;
import net.minecraft.item.SpawnEggItem;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.SoundEvent;

import java.util.List;

/** Everything of the hobbits: the folk, their mice and chairs, the round doors and windows. */
public final class Burrows {
    // under a block tall on purpose: the game then lets them path through the low round doors
    public static final EntityType<HobbitEntity> HOBBIT = Registry.register(Registries.ENTITY_TYPE, KoboldsDwarves.id("hobbit"),
            FabricEntityTypeBuilder.<HobbitEntity>create(SpawnGroup.CREATURE, HobbitEntity::new)
                    .dimensions(EntityDimensions.changing(0.6f, 0.98f)).build());
    public static final EntityType<MouseEntity> MOUSE = Registry.register(Registries.ENTITY_TYPE, KoboldsDwarves.id("pet_mouse"),
            FabricEntityTypeBuilder.<MouseEntity>create(SpawnGroup.CREATURE, MouseEntity::new)
                    .dimensions(EntityDimensions.fixed(0.4f, 0.35f)).build());
    public static final EntityType<RockingChairEntity> ROCKING_CHAIR = Registry.register(Registries.ENTITY_TYPE, KoboldsDwarves.id("rocking_chair"),
            FabricEntityTypeBuilder.<RockingChairEntity>create(SpawnGroup.MISC, RockingChairEntity::new)
                    .dimensions(EntityDimensions.fixed(0.8f, 0.9f)).build());

    public static final Block DOOR = block("hobbit_door", new RoundDoorBlock(AbstractBlock.Settings.copy(Blocks.SPRUCE_PLANKS).nonOpaque()));
    public static final Block WINDOW = block("round_window", new RoundBlock(AbstractBlock.Settings.copy(Blocks.BRICKS).nonOpaque().luminance(state -> 10)));

    public static final Item HOBBIT_EGG = item("hobbit_spawn_egg", new SpawnEggItem(HOBBIT, 0x4f7a35, 0xc89a48, new FabricItemSettings()));
    public static final Item PET_MOUSE_ITEM = item("pet_mouse", new PetItem(new FabricItemSettings().maxCount(1), true));
    public static final Item ROCKING_CHAIR_ITEM = item("rocking_chair", new PetItem(new FabricItemSettings().maxCount(16), false));

    public static final SoundEvent SQUEAK = Registry.register(Registries.SOUND_EVENT, KoboldsDwarves.id("entity.mouse.squeak"),
            SoundEvent.of(KoboldsDwarves.id("entity.mouse.squeak")));

    private static Block block(String name, Block block) {
        Registry.register(Registries.BLOCK, KoboldsDwarves.id(name), block);
        item(name, new BlockItem(block, new FabricItemSettings()));
        return block;
    }

    private static Item item(String name, Item item) {
        return Registry.register(Registries.ITEM, KoboldsDwarves.id(name), item);
    }

    public static List<ItemConvertible> tab() {
        return List.of(HOBBIT_EGG, PET_MOUSE_ITEM, ROCKING_CHAIR_ITEM, DOOR, WINDOW);
    }

    public static void register() {
        FabricDefaultAttributeRegistry.register(HOBBIT, HobbitEntity.createHobbitAttributes());
        FabricDefaultAttributeRegistry.register(MOUSE, MouseEntity.createMouseAttributes());
        FabricDefaultAttributeRegistry.register(ROCKING_CHAIR, RockingChairEntity.createChairAttributes());
    }
}
