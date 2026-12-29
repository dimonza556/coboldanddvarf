package com.dimonza.kobolds;

import com.dimonza.kobolds.block.ElfTargetBlock;
import com.dimonza.kobolds.entity.ElfEntity;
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

/** Everything of the elves: the folk, their archery butts and their music. */
public final class Groves {
    public static final EntityType<ElfEntity> ELF = Registry.register(Registries.ENTITY_TYPE, KoboldsDwarves.id("elf"),
            FabricEntityTypeBuilder.<ElfEntity>create(SpawnGroup.CREATURE, ElfEntity::new)
                    .dimensions(EntityDimensions.changing(0.6f, 1.95f)).build());
    public static final Block TARGET = Registry.register(Registries.BLOCK, KoboldsDwarves.id("elf_target"),
            new ElfTargetBlock(AbstractBlock.Settings.copy(Blocks.TARGET)));
    public static final Item TARGET_ITEM = Registry.register(Registries.ITEM, KoboldsDwarves.id("elf_target"),
            new BlockItem(TARGET, new FabricItemSettings()));
    public static final Item ELF_EGG = Registry.register(Registries.ITEM, KoboldsDwarves.id("elf_spawn_egg"),
            new SpawnEggItem(ELF, 0x46703c, 0xe8c66a, new FabricItemSettings()));
    public static final SoundEvent ELF_TUNE = Registry.register(Registries.SOUND_EVENT, KoboldsDwarves.id("music.elves"),
            SoundEvent.of(KoboldsDwarves.id("music.elves")));

    public static List<ItemConvertible> tab() {
        return List.of(ELF_EGG, TARGET_ITEM);
    }

    public static void register() {
        FabricDefaultAttributeRegistry.register(ELF, ElfEntity.createElfAttributes());
    }
}
