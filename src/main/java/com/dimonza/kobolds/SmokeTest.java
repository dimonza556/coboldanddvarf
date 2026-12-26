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

import java.util.Optional;

/** Runs only in CI (KD_SMOKE=1): places every structure, lets the mobs live for a while and stops the server. */
public final class SmokeTest {
    private static final Logger LOG = LoggerFactory.getLogger("KD-SMOKE");
    private static final String[] STRUCTURES = {"dwarf_house", "dwarf_forge", "dwarf_tower", "kobold_den", "kobold_shrine", "kobold_tower",
            "dwarf_village_iron", "dwarf_village_diamond", "dwarf_village_emerald", "kobold_village", "triton_village"};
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
                for (int cz = 0; cz <= 3; cz++) world.setChunkForced(cx, cz, true);
            }
            template.get().place(world, pos, pos, new StructurePlacementData(), world.getRandom(), 2);
            LOG.info("OK placed {} {}", name, template.get().getSize());
            x += 100;
        }
        for (String name : new String[]{"dwarf_village_iron", "dwarf_village_diamond", "dwarf_village_emerald", "kobold_village", "triton_village"}) {
            server.getCommandManager().executeWithPrefix(server.getCommandSource(), "locate structure kobolds_dwarves:" + name);
        }
        ticks = 0;
    }

    private static void tick(MinecraftServer server) {
        if (ticks < 0 || ++ticks < 300) return;
        ticks = -1;
        ServerWorld world = server.getOverworld();
        Box all = new Box(-50, -64, -50, 1200, 40, 100);
        LOG.info("OK alive dwarves={} kobolds={}",
                world.getEntitiesByClass(DwarfEntity.class, all, e -> true).size(),
                world.getEntitiesByClass(KoboldEntity.class, all, e -> true).size());
        LOG.info("OK alive tritons={}",
                world.getEntitiesByClass(com.dimonza.kobolds.entity.TritonEntity.class, all, e -> true).size());
        LOG.info("SMOKE DONE");
        server.stop(false);
    }
}
