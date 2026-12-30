package com.dimonza.kobolds;

import com.dimonza.kobolds.block.GearBlock;
import com.dimonza.kobolds.block.GearBlockEntity;
import com.dimonza.kobolds.entity.DrillEntity;
import com.dimonza.kobolds.entity.DwarfEntity;
import com.dimonza.kobolds.entity.KoboldEntity;
import com.dimonza.kobolds.entity.ShotEntity;
import com.dimonza.kobolds.entity.TritonEntity;
import com.dimonza.kobolds.item.BlunderbussItem;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.item.v1.FabricItemSettings;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricEntityTypeBuilder;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.EntityDimensions;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.SpawnEggItem;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

public class KoboldsDwarves implements ModInitializer {
    public static final String ID = "kobolds_dwarves";

    public static Identifier id(String path) {
        return new Identifier(ID, path);
    }

    public static final EntityType<DwarfEntity> DWARF = Registry.register(Registries.ENTITY_TYPE, id("dwarf"),
            FabricEntityTypeBuilder.<DwarfEntity>create(SpawnGroup.CREATURE, DwarfEntity::new)
                    .dimensions(EntityDimensions.fixed(0.8f, 1.4f)).build());
    public static final EntityType<KoboldEntity> KOBOLD = Registry.register(Registries.ENTITY_TYPE, id("kobold"),
            FabricEntityTypeBuilder.<KoboldEntity>create(SpawnGroup.MONSTER, KoboldEntity::new)
                    .dimensions(EntityDimensions.fixed(0.7f, 1.5f)).build());
    public static final EntityType<ShotEntity> SHOT = Registry.register(Registries.ENTITY_TYPE, id("shot"),
            FabricEntityTypeBuilder.<ShotEntity>create(SpawnGroup.MISC, ShotEntity::new)
                    .dimensions(EntityDimensions.fixed(0.25f, 0.25f)).trackRangeBlocks(64).trackedUpdateRate(10).build());

    public static final EntityType<DrillEntity> DRILL = Registry.register(Registries.ENTITY_TYPE, id("dwarf_drill"),
            FabricEntityTypeBuilder.<DrillEntity>create(SpawnGroup.MISC, DrillEntity::new)
                    .dimensions(EntityDimensions.fixed(1.4f, 1.2f)).trackRangeBlocks(80).build());

    public static final Block COPPER_GEAR = gear("copper_gear");
    public static final Block IRON_GEAR = gear("iron_gear");
    public static final Block OXIDIZED_GEAR = gear("oxidized_gear");

    public static final BlockEntityType<GearBlockEntity> GEAR_ENTITY = Registry.register(Registries.BLOCK_ENTITY_TYPE, id("gear"),
            FabricBlockEntityTypeBuilder.create(GearBlockEntity::new, COPPER_GEAR, IRON_GEAR, OXIDIZED_GEAR).build());

    public static final Item DWARF_EGG = Registry.register(Registries.ITEM, id("dwarf_spawn_egg"),
            new SpawnEggItem(DWARF, 0x47586a, 0xc4963a, new FabricItemSettings()));
    public static final Item KOBOLD_EGG = Registry.register(Registries.ITEM, id("kobold_spawn_egg"),
            new SpawnEggItem(KOBOLD, 0x9a2f22, 0xffd21f, new FabricItemSettings()));

    public static final Item DRILL_ITEM = Registry.register(Registries.ITEM, id("dwarf_drill"),
            new SpawnEggItem(DRILL, 0xffffff, 0xffffff, new FabricItemSettings().maxCount(1)));

    public static final Item BLUNDERBUSS = Registry.register(Registries.ITEM, id("dwarf_blunderbuss"),
            new BlunderbussItem(new FabricItemSettings().maxDamage(250)));

    public static final java.util.Map<TritonEntity.Kind, EntityType<TritonEntity>> TRITONS = new java.util.EnumMap<>(TritonEntity.Kind.class);
    public static final java.util.List<Item> TRITON_EGGS = new java.util.ArrayList<>();

    private static void registerTritons() {
        int[][] eggs = {{0x2f8f8a, 0xffd21f}, {0xe88fa6, 0xd8405f}, {0x2b2a30, 0xf08a24}, {0x2c2f5c, 0x8dfff0}};
        for (TritonEntity.Kind kind : TritonEntity.Kind.values()) {
            String name = "triton_" + kind.name().toLowerCase(java.util.Locale.ROOT);
            EntityType<TritonEntity> type = Registry.register(Registries.ENTITY_TYPE, id(name),
                    FabricEntityTypeBuilder.<TritonEntity>create(SpawnGroup.CREATURE, (t, world) -> new TritonEntity(t, world, kind))
                            .dimensions(EntityDimensions.fixed(0.8f, 1.6f)).build());
            TRITONS.put(kind, type);
            FabricDefaultAttributeRegistry.register(type, TritonEntity.createTritonAttributes());
            TRITON_EGGS.add(Registry.register(Registries.ITEM, id(name + "_spawn_egg"),
                    new SpawnEggItem(type, eggs[kind.ordinal()][0], eggs[kind.ordinal()][1], new FabricItemSettings())));
        }
    }

    public static final EntityType<com.dimonza.kobolds.entity.MechDogEntity> MECH_DOG = Registry.register(Registries.ENTITY_TYPE, id("mech_dog"),
            FabricEntityTypeBuilder.<com.dimonza.kobolds.entity.MechDogEntity>create(SpawnGroup.CREATURE, com.dimonza.kobolds.entity.MechDogEntity::new)
                    .dimensions(EntityDimensions.fixed(0.7f, 0.8f)).build());
    public static final Item MECH_DOG_EGG = Registry.register(Registries.ITEM, id("mech_dog_spawn_egg"),
            new SpawnEggItem(MECH_DOG, 0xc4963a, 0x47586a, new FabricItemSettings()));

    public static final net.minecraft.sound.SoundEvent TAVERN_TUNE = sound("music.tavern");
    public static final net.minecraft.sound.SoundEvent REEF_TUNE = sound("music.reef");

    private static net.minecraft.sound.SoundEvent sound(String name) {
        return Registry.register(Registries.SOUND_EVENT, id(name), net.minecraft.sound.SoundEvent.of(id(name)));
    }

    private static Block gear(String name) {
        Block block = Registry.register(Registries.BLOCK, id(name),
                new GearBlock(AbstractBlock.Settings.copy(Blocks.COPPER_BLOCK).nonOpaque().noCollision()));
        Registry.register(Registries.ITEM, id(name), new BlockItem(block, new FabricItemSettings()));
        return block;
    }

    @Override
    public void onInitialize() {
        FabricDefaultAttributeRegistry.register(DWARF, DwarfEntity.createDwarfAttributes());
        FabricDefaultAttributeRegistry.register(KOBOLD, KoboldEntity.createKoboldAttributes());
        FabricDefaultAttributeRegistry.register(DRILL, DrillEntity.createDrillAttributes());
        registerTritons();
        FabricDefaultAttributeRegistry.register(MECH_DOG, com.dimonza.kobolds.entity.MechDogEntity.createDogAttributes());
        com.dimonza.kobolds.village.VillageLife.register();
        com.dimonza.kobolds.item.DivingGear.register();
        com.dimonza.kobolds.world.ModStructures.register();
        Burrows.register();
        Groves.register();
        com.dimonza.kobolds.shroom.Shrooms.register();
        Registry.register(Registries.ITEM_GROUP, id("main"), FabricItemGroup.builder()
                .icon(() -> new ItemStack(COPPER_GEAR))
                .displayName(Text.translatable("itemGroup.kobolds_dwarves"))
                .entries((context, entries) -> {
                    entries.add(DWARF_EGG);
                    entries.add(KOBOLD_EGG);
                    entries.add(DRILL_ITEM);
                    entries.add(BLUNDERBUSS);
                    TRITON_EGGS.forEach(entries::add);
                    entries.add(MECH_DOG_EGG);
                    Burrows.tab().forEach(entries::add);
                    Groves.tab().forEach(entries::add);
                    com.dimonza.kobolds.shroom.Shrooms.tab().forEach(entries::add);
                    entries.add(com.dimonza.kobolds.item.DivingGear.GOGGLES);
                    entries.add(com.dimonza.kobolds.item.DivingGear.SCUBA);
                    entries.add(com.dimonza.kobolds.item.DivingGear.CYLINDER);
                    entries.add(COPPER_GEAR);
                    entries.add(IRON_GEAR);
                    entries.add(OXIDIZED_GEAR);
                })
                .build());
        KoboldRaids.register();
        SmokeTest.register();
    }
}
