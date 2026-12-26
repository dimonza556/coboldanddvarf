package com.dimonza.kobolds.client;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.util.ScreenshotRecorder;
import net.minecraft.server.MinecraftServer;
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
            {"village_triton", "effect clear @a", "tp @a 1028 -31 8 0 14"},
            {"village_triton_top", "tp @a 1028 -23 12 0 38"},
            {"village_iron", "effect clear @a", "tp @a 642 -26 19 0 22"},
            {"village_diamond", "tp @a 742 -26 19 0 22"},
            {"village_emerald", "tp @a 842 -26 19 0 22"},
            {"village_kobold", "tp @a 933 -28 8 0 12"},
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
                for (int i = 1; i < SHOTS[shot].length; i++) run(server, SHOTS[shot][i]);
            });
        }
        if (step == PER_SHOT - 5) {
            ScreenshotRecorder.saveScreenshot(client.runDirectory, SHOTS[shot][0] + ".png", client.getFramebuffer(), text -> {
            });
        }
    }

    private static void run(MinecraftServer server, String command) {
        server.getCommandManager().executeWithPrefix(server.getCommandSource(), command);
    }
}
