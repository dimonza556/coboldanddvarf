package com.dimonza.kobolds.client;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.util.ScreenshotRecorder;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.world.ServerWorld;
import org.slf4j.LoggerFactory;

/** Runs only in CI (KD_SHOT=1): looks around the world made by the server test and takes screenshots. */
public final class ScreenshotTest {
    private static final int PER_SHOT = 300;
    private static int ticks;

    /** name, then the commands that set the shot up. Villages were placed by SmokeTest at y=-40. */
    private static final String[][] SHOTS = {
            {"closeup",
                    "effect give @a minecraft:night_vision 600 0 true",
                    "fill -10 150 -10 10 150 10 minecraft:polished_andesite",
                    "fill -8 151 4 8 156 4 minecraft:spruce_planks",
                    "fill -8 154 -2 8 154 -2 minecraft:light",
                    "fill -5 151 -3 5 151 -3 minecraft:light",
                    "setblock -5 153 3 kobolds_dwarves:copper_gear[size=1,facing=north]",
                    "setblock 5 153 3 kobolds_dwarves:iron_gear[size=2,facing=north]",
                    "summon kobolds_dwarves:dwarf -1.3 151 0 {NoAI:1b,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:kobold 1.3 151 0 {NoAI:1b,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:dwarf_drill 3.8 151 0.5 {NoAI:1b,Rotation:[135f,0f]}",
                    "summon minecraft:item_frame 0 153 3 {Facing:2b,Item:{id:\"kobolds_dwarves:dwarf_blunderbuss\",Count:1b}}",
                    "tp @a 0 151 -5 0 8"},
            {"tritons",
                    "fill -10 170 -10 10 170 10 minecraft:polished_andesite",
                    "fill -8 171 4 8 175 4 minecraft:spruce_planks",
                    "summon kobolds_dwarves:triton_guard 3 171 0 {NoAI:1b,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:triton_shaman 1 171 0 {NoAI:1b,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:triton_hunter -1 171 0 {NoAI:1b,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:triton_angler -3 171 0 {NoAI:1b,Rotation:[180f,0f]}",
                    "tp @a 0 170.6 -4.6 0 8"},
            // a long pool with lamps every eight blocks: first with bare eyes, then through the goggles
            {"water_plain", "gamemode creative @a", "fill 100 180 -8 116 190 50 minecraft:sandstone", "fill 101 181 -7 115 189 49 minecraft:water",
                    "fill 101 182 -7 115 182 49 minecraft:barrier",
                    "fill 102 181 8 102 186 8 minecraft:sea_lantern", "fill 114 181 16 114 186 16 minecraft:red_concrete",
                    "fill 103 181 24 103 186 24 minecraft:sea_lantern", "fill 113 181 32 113 186 32 minecraft:yellow_concrete",
                    "fill 104 181 40 104 186 40 minecraft:sea_lantern", "effect give @a minecraft:night_vision 600 0 true",
                    "tp @a 108 183 -5 0 0"},
            {"water_goggles", "gamemode creative @a", "item replace entity @a armor.head with kobolds_dwarves:diving_goggles",
                    "item replace entity @a armor.chest with kobolds_dwarves:scuba_tank", "tp @a 108 183 -5 0 0"},
            {"diving_suit", "gamemode spectator @a", "fill -10 230 -10 10 230 10 minecraft:polished_andesite",
                    "fill -8 231 4 8 236 4 minecraft:spruce_planks",
                    "summon minecraft:armor_stand 1.2 231 0 {Rotation:[180f,0f],ShowArms:1b,ArmorItems:[{},{},{id:\"kobolds_dwarves:scuba_tank\",Count:1b},{id:\"kobolds_dwarves:diving_goggles\",Count:1b}]}",
                    "summon minecraft:armor_stand -1.2 231 0 {Rotation:[20f,0f],ShowArms:1b,ArmorItems:[{},{},{id:\"kobolds_dwarves:scuba_tank\",Count:1b},{id:\"kobolds_dwarves:diving_goggles\",Count:1b}]}",
                    "tp @a 0 230.6 -3 0 8"},
            {"children_and_dog",
                    "fill -10 190 -10 10 190 10 minecraft:polished_andesite",
                    "fill -8 191 4 8 195 4 minecraft:spruce_planks",
                    "summon kobolds_dwarves:dwarf 2 191 0 {NoAI:1b,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:dwarf 0.6 191 0 {NoAI:1b,Age:-1000000,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:mech_dog -2.2 191 -0.5 {NoAI:1b,Rotation:[150f,0f]}",
                    "summon kobolds_dwarves:triton_shaman -0.7 191 0 {NoAI:1b,Age:-1000000,Rotation:[180f,0f]}",
                    "tp @a 0 190.4 -3.6 0 10"},
            {"sit_and_dance", "#poses", "tp @a 0 190.4 -3.6 0 10"},
            {"companion", "gamemode creative @a",
                    "fill -5 210 -10 45 210 10 minecraft:polished_andesite",
                    "tp @a 0 211 -4 0 10",
                    "#companion"},
            {"village_iron", "effect clear @a", "gamemode spectator @a", "time set 13000", "tp @a 642 -26 19 0 22"},
            {"tavern", "time set 13000", "#repairs", "tp @a 623 -31 38 -12 18"},
            {"tavern_later", "time set 13000", "#repairs"},
            {"village_diamond", "tp @a 742 -26 19 0 22"},
            {"village_emerald", "tp @a 842 -26 19 0 22"},
            {"village_kobold", "tp @a 933 -28 8 0 12"},
            // template copies made by SmokeTest, then the ones the world generated by itself
            {"triton_ruins", "effect give @a minecraft:night_vision 600 0 true", "tp @a 1024 -26 2 0 22"},
            {"triton_grotto", "tp @a 1128 -27 49 0 14"},
            {"natural_ruins", "@kd_triton_ruins.txt"},
            {"natural_grotto", "@kd_triton_grotto.txt"},
            {"natural_kobold", "@kd_kobold_village.txt"},
            {"elf_village", "effect give @a minecraft:night_vision 600 0 true", "@kd_elf_village.txt"},
            {"elf_side", "@kd_elf_side.txt"},
            {"elf_platform", "@kd_elf_platform.txt"},
            {"elf_ground", "@kd_elf_ground.txt"},
            {"elf_range", "@kd_elf_range.txt"},
            {"elves", "effect clear @a", "forceload add -16 -16 16 16", "tp @a 0 270.6 -4 0 10",
                    "fill -10 270 -10 10 270 10 minecraft:moss_block",
                    "fill -8 271 4 8 275 4 minecraft:stripped_birch_wood",
                    "summon kobolds_dwarves:elf 2.4 271 0 {NoAI:1b,PersistenceRequired:1b,Role:0,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:elf 0.8 271 0 {NoAI:1b,PersistenceRequired:1b,Role:1,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:elf -0.8 271 0 {NoAI:1b,PersistenceRequired:1b,Role:2,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:elf -2.4 271 0 {NoAI:1b,PersistenceRequired:1b,Role:1,Age:-1000000,Rotation:[180f,0f]}",
                    "tp @a 0 270.6 -4 0 10"},
            {"hobbit_village", "effect clear @a", "@kd_hobbit_village.txt"},
            {"hobbit_green", "@kd_hobbit_green.txt"},
            {"hobbit_facade", "@kd_hobbit_facade.txt"},
            {"hobbit_door", "@kd_hobbit_door.txt"},
            {"hobbit_inside", "@kd_hobbit_inside.txt"},
            {"hobbit_tunnel", "effect give @a minecraft:night_vision 600 0 true", "@kd_hobbit_tunnel.txt"},
            // hobbits in their chairs, a mouse at their feet; then the music starts
            {"hobbit_smoke", "effect clear @a",
                    "forceload add -16 -16 16 16", "tp @a 0 250.6 -3.2 0 14",
                    "fill -10 250 -10 10 250 10 minecraft:spruce_planks",
                    "fill -8 251 4 8 255 4 minecraft:stripped_oak_wood",
                    "setblock 4 251 2 kobolds_dwarves:hobbit_door[color=green,facing=north]",
                    "setblock -4 252 2 kobolds_dwarves:round_window[color=blue,facing=north]",
                    "summon kobolds_dwarves:rocking_chair 1.2 251 0.5 {Rotation:[150f,0f],Passengers:[{id:\"kobolds_dwarves:hobbit\",PersistenceRequired:1b}]}",
                    "summon kobolds_dwarves:rocking_chair -1.2 251 0.5 {Rotation:[210f,0f],Passengers:[{id:\"kobolds_dwarves:hobbit\",PersistenceRequired:1b,Mouser:1b}]}",
                    "summon kobolds_dwarves:pet_mouse 0 251 -0.6 {NoAI:1b,Rotation:[120f,0f]}",
                    "summon kobolds_dwarves:hobbit 2.8 251 1 {NoAI:1b,PersistenceRequired:1b,Elder:1b,Rotation:[170f,0f]}",
                    "summon kobolds_dwarves:hobbit -2.8 251 1 {NoAI:1b,PersistenceRequired:1b,Granny:1b,Rotation:[190f,0f]}",
                    "tp @a 0 250.6 -3.2 0 14"},
            {"hobbit_dance",
                    "setblock 0 251 2 minecraft:jukebox[has_record=true]{RecordItem:{id:\"minecraft:music_disc_cat\",Count:1b},IsPlaying:1b}",
                    "tp @a 0 250.8 -3.8 0 14"},
            // the mushroom folk; the last one is pretending
            {"shrooms", "effect clear @a", "time set noon", "forceload add -16 -16 16 16", "tp @a 0 310.6 -6 0 10",
                    "fill -10 310 -10 10 310 10 minecraft:moss_block",
                    "fill -9 311 5 9 317 5 minecraft:stripped_spruce_wood",
                    "summon kobolds_dwarves:shroom_snail 4 311 1.5 {NoAI:1b,PersistenceRequired:1b,Rotation:[140f,0f]}",
                    "summon kobolds_dwarves:shroom 1.5 311 0 {NoAI:1b,PersistenceRequired:1b,Role:0,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:shroom -0.4 311 0 {NoAI:1b,PersistenceRequired:1b,Role:1,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:sporeling -2.1 311 -0.6 {NoAI:1b,PersistenceRequired:1b,Role:0,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:sporeling -3.2 311 -0.3 {NoAI:1b,PersistenceRequired:1b,Role:1,Rotation:[180f,0f]}",
                    "summon kobolds_dwarves:sporeling -4.3 311 -0.6 {NoAI:1b,PersistenceRequired:1b,Role:0,Hidden:1b,Rotation:[180f,0f]}",
                    "tp @a 0 310.6 -6 0 10"},
            {"shroom_village", "@kd_shroom_village.txt"},
            {"shroom_square", "@kd_shroom_square.txt"},
            {"shroom_night", "time set 18000", "@kd_shroom_square.txt"},
            // two gates far apart: visit one, walk into the other, pick the first in the list and go
            {"gate", "#gate"},
    };

    public static void register() {
        if (!"1".equals(System.getenv("KD_SHOT"))) return;
        ClientTickEvents.END_CLIENT_TICK.register(ScreenshotTest::tick);
    }

    private static void tick(MinecraftClient client) {
        MinecraftServer server = client.getServer();
        if (server == null || client.player == null || client.world == null) return;
        client.options.hudHidden = true;
        int shot = ticks / PER_SHOT;
        int step = ticks % PER_SHOT;
        ticks++;
        if (shot >= SHOTS.length) {
            LoggerFactory.getLogger("KD-SHOT").info("SHOTS DONE");
            client.scheduleStop();
            return;
        }
        if (step == 20) {
            server.execute(() -> {
                run(server, "gamemode spectator @a");
                run(server, "time set noon");
                run(server, "gamerule doDaylightCycle false");
                run(server, "difficulty easy");
                for (int i = 1; i < SHOTS[shot].length; i++) {
                    String command = SHOTS[shot][i];
                    if (command.equals("#repairs")) {
                        int left = server.getOverworld().getEntitiesByClass(com.dimonza.kobolds.entity.FolkEntity.class,
                                        new net.minecraft.util.math.Box(550, -64, -20, 700, 0, 90), e -> true)
                                .stream().mapToInt(e -> e.pendingRepairs()).sum();
                        LoggerFactory.getLogger("KD-SHOT").info("blocks still to repair in the tavern village: {}", left);
                        continue;
                    }
                    if (command.equals("#poses")) {
                        poses(server);
                        continue;
                    }
                    if (command.equals("#companion")) {
                        makeCompanion(server);
                        continue;
                    }
                    if (command.equals("#gate")) {
                        run(server, "gamemode survival @a");
                        for (int x : new int[]{0, 160}) {
                            run(server, "forceload add " + (x - 8) + " -8 " + (x + 16) + " 16");
                            run(server, "fill " + (x - 6) + " 289 -6 " + (x + 12) + " 289 12 minecraft:moss_block");
                            run(server, "place template kobolds_dwarves:shroom_gate " + x + " 289 0");
                        }
                        run(server, "tp @a 163.5 290 3.5 0 0");
                        continue;
                    }
                    if (command.startsWith("@") && !command.startsWith("@a")) command = read(command.substring(1));
                    run(server, command);
                }
            });
        }
        if (SHOTS[shot][0].equals("companion")) {
            if (step == 60) ScreenshotRecorder.saveScreenshot(client.runDirectory, "companion_start.png", client.getFramebuffer(), text -> {
            });
            // walk far away, the friend has to come along
            if (step == 100) server.execute(() -> run(server, "tp @a 38 211 -4 0 10"));
            if (step == 240) server.execute(() -> {
                run(server, "execute at @e[type=kobolds_dwarves:dwarf,x=38,y=211,z=-4,distance=..12,limit=1] run tp @a ~ ~0.6 ~-3.5 0 12");
                var player = server.getPlayerManager().getPlayerList().get(0);
                var friends = player.getWorld().getEntitiesByClass(com.dimonza.kobolds.entity.DwarfEntity.class,
                        player.getBoundingBox().expand(8), d -> d.companionOf() != null);
                LoggerFactory.getLogger("KD-SHOT").info("companion beside the player: {}", friends.size());
            });
        }
        if (SHOTS[shot][0].equals("water_goggles") && step == 200) server.execute(() -> {
            // breathing needs a diver who can drown
            run(server, "gamemode survival @a");
        });
        if (SHOTS[shot][0].equals("water_goggles") && step == 280) server.execute(() -> {
            var diver = server.getPlayerManager().getPlayerList().get(0);
            LoggerFactory.getLogger("KD-SHOT").info("diver: lungs={} tanks={}", diver.getAir(),
                    com.dimonza.kobolds.item.ScubaItem.air(diver.getEquippedStack(net.minecraft.entity.EquipmentSlot.CHEST)));
        });
        if (SHOTS[shot][0].equals("gate")) gate(client, server, step);
        if (step == PER_SHOT - 5) {
            ScreenshotRecorder.saveScreenshot(client.runDirectory, SHOTS[shot][0] + ".png", client.getFramebuffer(), text -> {
            });
        }
    }

    private static void gate(MinecraftClient client, MinecraftServer server, int step) {
        var log = LoggerFactory.getLogger("KD-SHOT");
        if (step == 90) {
            client.setScreen(null);
            server.execute(() -> run(server, "tp @a 3.5 290 -3 0 5"));
        }
        if (step == 120) ScreenshotRecorder.saveScreenshot(client.runDirectory, "gate_outside.png", client.getFramebuffer(), text -> {
        });
        if (step == 130) server.execute(() -> run(server, "tp @a 3.5 290 3.5 180 0"));
        if (step == 190) {
            log.info("gate menu open: {}", client.currentScreen instanceof GateScreen);
            ScreenshotRecorder.saveScreenshot(client.runDirectory, "gate_menu.png", client.getFramebuffer(), text -> {
            });
        }
        if (step == 200 && client.currentScreen instanceof GateScreen screen) {
            screen.children().stream().filter(net.minecraft.client.gui.widget.ButtonWidget.class::isInstance).findFirst()
                    .ifPresent(button -> ((net.minecraft.client.gui.widget.ButtonWidget) button).onPress());
        }
        if (step == 260) log.info("after travel: pos={} menu={}", client.player.getBlockPos(), client.currentScreen instanceof GateScreen);
    }

    private static String read(String file) {
        try {
            return java.nio.file.Files.readString(net.fabricmc.loader.api.FabricLoader.getInstance().getGameDir().resolve(file));
        } catch (java.io.IOException e) {
            return "say missing " + file;
        }
    }

    /** the sitting and dancing poses side by side, on the floor left over from the previous shot */
    private static void poses(MinecraftServer server) {
        run(server, "kill @e[type=!player,x=0,y=191,z=0,distance=..12]");
        ServerWorld world = server.getPlayerManager().getPlayerList().get(0).getServerWorld();
        var types = java.util.List.of(com.dimonza.kobolds.KoboldsDwarves.DWARF, com.dimonza.kobolds.KoboldsDwarves.DWARF,
                com.dimonza.kobolds.KoboldsDwarves.TRITONS.get(com.dimonza.kobolds.entity.TritonEntity.Kind.HUNTER),
                com.dimonza.kobolds.KoboldsDwarves.TRITONS.get(com.dimonza.kobolds.entity.TritonEntity.Kind.GUARD));
        for (int i = 0; i < types.size(); i++) {
            var folk = (com.dimonza.kobolds.entity.FolkEntity) types.get(i).create(world);
            folk.refreshPositionAndAngles(2.4 - i * 1.6, 191, 0, 160, 0);
            folk.setAiDisabled(true);
            folk.pose(i % 2 == 0 ? com.dimonza.kobolds.entity.FolkEntity.POSE_SIT : com.dimonza.kobolds.entity.FolkEntity.POSE_DANCE);
            world.spawnEntity(folk);
        }
    }

    private static void makeCompanion(MinecraftServer server) {
        var player = server.getPlayerManager().getPlayerList().get(0);
        var dwarf = com.dimonza.kobolds.KoboldsDwarves.DWARF.create(player.getServerWorld());
        dwarf.refreshPositionAndAngles(0.5, 211, 0.5, 180, 0);
        player.getServerWorld().spawnEntity(dwarf);
        dwarf.befriend(player, 60);
        player.setSneaking(true);
        dwarf.interactMob(player, net.minecraft.util.Hand.MAIN_HAND);
        player.setSneaking(false);
    }

    private static void run(MinecraftServer server, String command) {
        server.getCommandManager().executeWithPrefix(server.getCommandSource(), command);
    }
}
