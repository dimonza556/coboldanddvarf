package com.dimonza.kobolds.shroom;

import com.dimonza.kobolds.KoboldsDwarves;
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

import java.util.List;

/** Everything of the mushroom folk. */
public final class Shrooms {
    public static final EntityType<ShroomEntity> SHROOM = Registry.register(Registries.ENTITY_TYPE, KoboldsDwarves.id("shroom"),
            FabricEntityTypeBuilder.<ShroomEntity>create(SpawnGroup.CREATURE, ShroomEntity::new)
                    .dimensions(EntityDimensions.fixed(0.8f, 1.9f)).build());
    public static final EntityType<ShroomEntity> SPORELING = Registry.register(Registries.ENTITY_TYPE, KoboldsDwarves.id("sporeling"),
            FabricEntityTypeBuilder.<ShroomEntity>create(SpawnGroup.CREATURE, ShroomEntity::new)
                    .dimensions(EntityDimensions.fixed(0.6f, 0.95f)).build());
    public static final EntityType<SnailEntity> SNAIL = Registry.register(Registries.ENTITY_TYPE, KoboldsDwarves.id("shroom_snail"),
            FabricEntityTypeBuilder.<SnailEntity>create(SpawnGroup.CREATURE, SnailEntity::new)
                    .dimensions(EntityDimensions.fixed(1.7f, 2.6f)).trackRangeBlocks(80).build());

    public static final Block GATE_FLOOR = block("spore_gate",
            new GateFloorBlock(AbstractBlock.Settings.copy(Blocks.MUSHROOM_STEM).strength(3.0f).luminance(state -> 12)));
    public static final Block HEART = block("mycelium_heart",
            new HeartBlock(AbstractBlock.Settings.copy(Blocks.MUSHROOM_STEM).strength(3.0f).luminance(state -> 10)));

    public static final Item SPROUT = item("shroom_sprout", new SproutItem(new FabricItemSettings().maxCount(1)));
    public static final Item SHROOM_EGG = item("shroom_spawn_egg", new SpawnEggItem(SHROOM, 0xc4261f, 0xf7f1e1, new FabricItemSettings()));
    public static final Item SPORELING_EGG = item("sporeling_spawn_egg", new SpawnEggItem(SPORELING, 0x7d4520, 0xeadfc4, new FabricItemSettings()));
    public static final Item SNAIL_EGG = item("shroom_snail_spawn_egg", new SpawnEggItem(SNAIL, 0xaebd86, 0xa8713f, new FabricItemSettings()));

    private static Block block(String name, Block block) {
        Registry.register(Registries.BLOCK, KoboldsDwarves.id(name), block);
        item(name, new BlockItem(block, new FabricItemSettings()));
        return block;
    }

    private static Item item(String name, Item item) {
        return Registry.register(Registries.ITEM, KoboldsDwarves.id(name), item);
    }

    public static List<ItemConvertible> tab() {
        return List.of(SHROOM_EGG, SPORELING_EGG, SNAIL_EGG, SPROUT, GATE_FLOOR, HEART);
    }

    public static void register() {
        FabricDefaultAttributeRegistry.register(SHROOM, ShroomEntity.createShroomAttributes());
        FabricDefaultAttributeRegistry.register(SPORELING, ShroomEntity.createShroomAttributes());
        FabricDefaultAttributeRegistry.register(SNAIL, SnailEntity.createSnailAttributes());
        Gates.register();
    }
}
