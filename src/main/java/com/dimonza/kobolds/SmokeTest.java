package com.dimonza.kobolds;

import com.dimonza.kobolds.entity.DwarfEntity;
import com.dimonza.kobolds.entity.KoboldEntity;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.structure.StructurePlacementData;
import net.minecraft.structure.StructureTemplate;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import com.dimonza.kobolds.world.GrottoPiece;
import com.dimonza.kobolds.world.HobbitHousePiece;
import com.dimonza.kobolds.world.TunnelPiece;
import com.mojang.datafixers.util.Pair;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.block.Blocks;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.registry.entry.RegistryEntryList;
import net.minecraft.structure.StructureStart;
import net.minecraft.util.math.BlockBox;
import net.minecraft.world.gen.structure.Structure;

import java.io.IOException;
import java.nio.file.Files;
import java.util.Optional;

/** Runs only in CI (KD_SMOKE=1): places every structure, lets the mobs live for a while and stops the server. */
public final class SmokeTest {
    private static final Logger LOG = LoggerFactory.getLogger("KD-SMOKE");
    private static final String[] STRUCTURES = {"dwarf_house", "dwarf_forge", "dwarf_tower", "kobold_den", "kobold_shrine", "kobold_tower",
            "dwarf_village_iron", "dwarf_village_diamond", "dwarf_village_emerald", "kobold_village", "triton_ruins", "triton_grotto",
            "hobbit_house_0", "hobbit_house_1", "elf_tree_elder", "elf_song", "elf_tree_archer", "elf_tree_garden",
            "elf_tree_workshop", "elf_range", "shroom_village", "shroom_gate"};
    private static int ticks = -1;

    public static void register() {
        if (!"1".equals(System.getenv("KD_SMOKE"))) return;
        ServerLifecycleEvents.SERVER_STARTED.register(SmokeTest::start);
        ServerTickEvents.END_SERVER_TICK.register(SmokeTest::tick);
    }

    private static void start(MinecraftServer server) {
        ServerWorld world = server.getOverworld();
        int x = 0;
        for (String name : STRUCTURES) {
            Optional<StructureTemplate> template = world.getStructureTemplateManager().getTemplate(KoboldsDwarves.id(name));
            if (template.isEmpty()) {
                LOG.error("FAIL missing template {}", name);
                continue;
            }
            BlockPos pos = new BlockPos(x, -40, 0);
            for (int cx = x >> 4; cx <= (x + 90) >> 4; cx++) {
                for (int cz = 0; cz <= 6; cz++) world.setChunkForced(cx, cz, true);
            }
            if (name.equals("triton_ruins")) {          // the ruins expect to stand in the sea
                for (BlockPos p : BlockPos.iterate(x - 1, -40, -1, x + 48, -22, 48)) {
                    boolean wall = p.getX() < x || p.getX() > x + 47 || p.getZ() < 0 || p.getZ() > 47 || p.getY() < -38;
                    world.setBlockState(p, (wall ? Blocks.SANDSTONE : Blocks.WATER).getDefaultState(), 2);
                }
            }
            template.get().place(world, pos, pos, new StructurePlacementData(), world.getRandom(), 2);
            LOG.info("OK placed {} {}", name, template.get().getSize());
            x += 100;
        }
        for (String name : new String[]{"dwarf_village_iron", "dwarf_village_diamond", "dwarf_village_emerald", "kobold_village"}) {
            server.getCommandManager().executeWithPrefix(server.getCommandSource(), "locate structure kobolds_dwarves:" + name);
        }
        natural(world, "triton_ruins");
        natural(world, "triton_grotto");
        natural(world, "hobbit_village");
        natural(world, "elf_village");
        natural(world, "kobold_village");
        natural(world, "shroom_village");
        growGate(world);
        world.setTimeOfDay(13000);      // evening: villagers should gather at their bells
        ticks = 0;
    }

    /** opens every loot chest of the test buildings once, so a broken loot table shows up here */
    private static void chests(ServerWorld world, net.minecraft.util.math.Box all) {
        java.util.Map<String, int[]> found = new java.util.TreeMap<>();
        for (int cx = ((int) all.minX) >> 4; cx <= ((int) all.maxX) >> 4; cx++) {
            for (int cz = ((int) all.minZ) >> 4; cz <= ((int) all.maxZ) >> 4; cz++) {
                for (var entity : java.util.List.copyOf(world.getChunk(cx, cz).getBlockEntities().values())) {
                    if (!(entity instanceof net.minecraft.block.entity.LootableContainerBlockEntity container)) continue;
                    var nbt = container.createNbt();
                    String table = nbt.getString("LootTable");
                    if (!table.startsWith("kobolds_dwarves")) continue;
                    container.checkLootInteraction(null);
                    int stacks = 0;
                    for (int i = 0; i < container.size(); i++) if (!container.getStack(i).isEmpty()) stacks++;
                    int[] sum = found.computeIfAbsent(table, t -> new int[2]);
                    sum[0]++;
                    sum[1] += stacks;
                }
            }
        }
        found.forEach((table, sum) -> LOG.info("OK loot {}: chests={} stacks={}", table, sum[0], sum[1]));
        if (found.size() < 4) LOG.error("FAIL loot tables seen: {}", found.keySet());
    }

    /** generates a structure the way the world itself would, and tells the screenshot test where to look */
    private static void natural(ServerWorld world, String name) {
        Registry<Structure> registry = world.getRegistryManager().get(RegistryKeys.STRUCTURE);
        RegistryEntry<Structure> entry = registry.entryOf(RegistryKey.of(RegistryKeys.STRUCTURE, KoboldsDwarves.id(name)));
        Pair<BlockPos, RegistryEntry<Structure>> found = world.getChunkManager().getChunkGenerator()
                .locateStructure(world, RegistryEntryList.of(entry), BlockPos.ORIGIN, 40, false);
        if (found == null) {
            LOG.error("FAIL not found in the world: {}", name);
            return;
        }
        int cx = found.getFirst().getX() >> 4, cz = found.getFirst().getZ() >> 4;
        for (int dx = -5; dx <= 5; dx++) {
            for (int dz = -5; dz <= 5; dz++) {
                world.getChunk(cx + dx, cz + dz);
                world.setChunkForced(cx + dx, cz + dz, true);
            }
        }
        StructureStart start = world.getChunk(cx, cz).getStructureStart(entry.value());
        if (start == null || !start.hasChildren()) {
            LOG.error("FAIL no structure start for {} at {}", name, found.getFirst());
            return;
        }
        BlockBox box = start.getBoundingBox();
        if (name.equals("elf_village")) {
            elfViews(world, start);
            return;
        }
        if (name.equals("shroom_village")) {
            shroomViews(world, box);
            return;
        }
        if (name.equals("hobbit_village")) {
            hobbitViews(start);
            return;
        }
        String view;
        if (start.getChildren().get(0) instanceof GrottoPiece piece) {
            BlockPos eye = piece.toWorld(new BlockPos(28, 14, 49));
            float yaw = switch (piece.templateRotation()) {
                case NONE -> 0;
                case CLOCKWISE_90 -> 90;
                case CLOCKWISE_180 -> 180;
                case COUNTERCLOCKWISE_90 -> -90;
            };
            view = "tp @a " + eye.getX() + " " + eye.getY() + " " + eye.getZ() + " " + yaw + " 14";
        } else {
            view = "tp @a " + box.getCenter().getX() + " " + (box.getMinY() + 14) + " " + (box.getMinZ() - 4) + " 0 25";
        }
        LOG.info("OK natural {} box={} view={}", name, box, view);
        try {
            Files.writeString(FabricLoader.getInstance().getGameDir().resolve("kd_" + name + ".txt"), view);
        } catch (IOException e) {
            LOG.error("FAIL cannot write view", e);
        }
    }

    private static void elfViews(ServerWorld world, StructureStart start) {
        int trees = 0, bridges = 0;
        for (var child : start.getChildren()) {
            if (child instanceof com.dimonza.kobolds.world.BridgePiece) bridges++;
            if (!(child instanceof com.dimonza.kobolds.world.ElfTreePiece tree)) continue;
            trees++;
            if (tree.name().equals("elf_tree_elder")) {
                BlockPos foot = tree.toWorld(new BlockPos(com.dimonza.kobolds.world.ElfTreePiece.ELDER_TRUNK, 0, com.dimonza.kobolds.world.ElfTreePiece.ELDER_TRUNK));
                // the elder's door looks towards -z of its template, turned like the tree
                BlockPos door = tree.toWorld(new BlockPos(com.dimonza.kobolds.world.ElfTreePiece.ELDER_TRUNK, 0, 0)).subtract(foot);
                int dx = Integer.signum(door.getX()), dz = Integer.signum(door.getZ());
                int yaw = dz < 0 ? 0 : dz > 0 ? 180 : dx < 0 ? -90 : 90;
                view("elf_village", at(foot.add(dx * 62, 46, dz * 62)) + yaw + " 24");
                view("elf_side", at(foot.add(dx * 44, 22, dz * 44)) + yaw + " 3");
                view("elf_platform", at(foot.add(dx * 9, 14, dz * 9)) + (yaw + 35) + " 8");
                view("elf_ground", at(foot.add(dx * 23, 4, dz * 23)) + yaw + " -8");
            } else if (tree.name().equals("elf_range")) {
                view("elf_range", at(tree.toWorld(new BlockPos(4, 4, -4))) + "0 18");
            }
        }
        LOG.info("OK natural elf_village trees={} bridges={} box={} elves={}", trees, bridges, start.getBoundingBox(),
                world.getEntitiesByClass(com.dimonza.kobolds.entity.ElfEntity.class, Box.from(start.getBoundingBox()).expand(8), e -> true).size());
    }

    private static void shroomViews(ServerWorld world, BlockBox box) {
        int cx = box.getCenter().getX(), cz = box.getCenter().getZ();
        view("shroom_village", "tp @a " + cx + " " + (box.getMinY() + 24) + " " + (box.getMinZ() - 8) + " 0 34");
        view("shroom_square", "tp @a " + (cx - 9) + " " + (box.getMinY() + 7) + " " + (cz - 11) + " -40 16");
        LOG.info("OK natural shroom_village box={}", box);
    }

    /** a gate grows on a bare meadow, the way it does beside a friendly village */
    private static void growGate(ServerWorld world) {
        BlockPos centre = new BlockPos(-200, -40, 0);
        for (int cx = -16; cx <= -10; cx++) {
            for (int cz = -3; cz <= 3; cz++) world.setChunkForced(cx, cz, true);
        }
        for (BlockPos p : BlockPos.iterate(centre.add(-20, 0, -20), centre.add(20, 0, 20))) {
            world.setBlockState(p, Blocks.MOSS_BLOCK.getDefaultState(), 2);
        }
        BlockPos gate = com.dimonza.kobolds.shroom.Gates.grow(world, centre);
        if (gate == null || !world.getBlockState(gate).isOf(com.dimonza.kobolds.shroom.Shrooms.GATE_FLOOR)) LOG.error("FAIL no gate grown: {}", gate);
        else LOG.info("OK gate grown at {}", gate);
    }

    private static void hobbitViews(StructureStart start) {
        int houses = 0;
        for (var child : start.getChildren()) {
            if (child instanceof HobbitHousePiece green && green.isGreen()) {
                BlockPos c = green.toWorld(new BlockPos(10, 1, 10));
                view("hobbit_green", at(c.add(0, 7, -19)) + "0 20");
                view("hobbit_village", "tp @a " + c.getX() + " " + (c.getY() + 30) + " " + (c.getZ() - 40) + " 0 38");
            } else if (child instanceof HobbitHousePiece house) {
                if (houses++ > 0) continue;
                float turn = switch (house.templateRotation()) {
                    case NONE -> 0;
                    case CLOCKWISE_90 -> 90;
                    case CLOCKWISE_180 -> 180;
                    case COUNTERCLOCKWISE_90 -> -90;
                };
                view("hobbit_door", at(house.toWorld(new BlockPos(6, 3, 17))) + (180 + turn) + " 14");
                view("hobbit_facade", at(house.toWorld(new BlockPos(9, 4, 21))) + (163 + turn) + " 14");
                view("hobbit_inside", at(house.toWorld(new BlockPos(8, 2, 8))) + (141 + turn) + " 22");
            } else if (child instanceof TunnelPiece tunnel) {
                view("hobbit_tunnel", tunnel.view());
            }
        }
        BlockBox box = start.getBoundingBox();
        LOG.info("OK natural hobbit_village houses={} box={}", houses, box);
    }

    private static String at(BlockPos p) {
        return "tp @a " + (p.getX() + 0.5) + " " + p.getY() + " " + (p.getZ() + 0.5) + " ";
    }

    private static void view(String name, String command) {
        try {
            Files.writeString(FabricLoader.getInstance().getGameDir().resolve("kd_" + name + ".txt"), command);
        } catch (IOException e) {
            LOG.error("FAIL cannot write view", e);
        }
    }

    private static void tick(MinecraftServer server) {
        if (ticks < 0) return;
        if (++ticks == 60) {
            // a creeper-sized blast in the dwarf tavern: someone has to remember what stood there
            server.getOverworld().createExplosion(null, 623.5, -33, 42.5, 2.5f, net.minecraft.world.World.ExplosionSourceType.TNT);
        }
        if (ticks < 300) return;
        ticks = -1;
        ServerWorld world = server.getOverworld();
        Box all = new Box(-50, -64, -50, 1500, 40, 100);
        LOG.info("OK burrows: hobbits={} mice={} chairs={}",
                world.getEntitiesByClass(com.dimonza.kobolds.entity.HobbitEntity.class, all, e -> true).size(),
                world.getEntitiesByClass(com.dimonza.kobolds.entity.MouseEntity.class, all, e -> true).size(),
                world.getEntitiesByClass(com.dimonza.kobolds.entity.RockingChairEntity.class, all, e -> true).size());
        LOG.info("OK alive dwarves={} kobolds={}",
                world.getEntitiesByClass(DwarfEntity.class, all, e -> true).size(),
                world.getEntitiesByClass(KoboldEntity.class, all, e -> true).size());
        LOG.info("OK alive tritons={}",
                world.getEntitiesByClass(com.dimonza.kobolds.entity.TritonEntity.class, all, e -> true).size());
        LOG.info("OK triton structures: fish={}",
                world.getEntitiesByClass(net.minecraft.entity.passive.FishEntity.class, all, e -> true).size());
        java.util.List<? extends com.dimonza.kobolds.entity.FolkEntity> folk =
                world.getEntitiesByClass(com.dimonza.kobolds.entity.FolkEntity.class, all, e -> true);
        LOG.info("OK life: folk={} children={} sitting={} dancing={} talking={} repairsQueued={} dogs={}", folk.size(),
                folk.stream().filter(f -> f.isBaby()).count(),
                folk.stream().filter(f -> f.activity() == com.dimonza.kobolds.entity.FolkEntity.POSE_SIT).count(),
                folk.stream().filter(f -> f.activity() == com.dimonza.kobolds.entity.FolkEntity.POSE_DANCE).count(),
                folk.stream().filter(f -> !f.speech().isEmpty()).count(),
                folk.stream().mapToInt(f -> f.pendingRepairs()).sum(),
                world.getEntitiesByClass(com.dimonza.kobolds.entity.MechDogEntity.class, all, e -> true).size());
        Box wide = new Box(-30000, -64, -30000, 30000, 320, 30000);
        LOG.info("OK shrooms: grown={} sporelings={} snails={} hidden={}",
                world.getEntitiesByType(com.dimonza.kobolds.shroom.Shrooms.SHROOM, wide, e -> true).size(),
                world.getEntitiesByType(com.dimonza.kobolds.shroom.Shrooms.SPORELING, wide, e -> true).size(),
                world.getEntitiesByType(com.dimonza.kobolds.shroom.Shrooms.SNAIL, wide, e -> true).size(),
                world.getEntitiesByType(com.dimonza.kobolds.shroom.Shrooms.SPORELING, wide, e -> e.hidden()).size());
        chests(world, new Box(-50, -64, -50, 2300, 40, 100));
        LOG.info("SMOKE DONE");
        server.stop(false);
    }
}
