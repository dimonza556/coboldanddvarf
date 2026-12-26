package com.dimonza.kobolds;

import com.dimonza.kobolds.entity.DwarfEntity;
import com.dimonza.kobolds.entity.KoboldEntity;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.Difficulty;

import java.util.List;

/** The war: now and then a kobold war party attacks dwarves that live near a player. */
public final class KoboldRaids {
    private static final int CHECK_EVERY = 20 * 60 * 5;

    public static void register() {
        ServerTickEvents.END_WORLD_TICK.register(KoboldRaids::tick);
    }

    private static void tick(ServerWorld world) {
        if (world.getTime() % CHECK_EVERY != 0 || world.getDifficulty() == Difficulty.PEACEFUL) return;
        for (ServerPlayerEntity player : world.getPlayers()) {
            if (world.random.nextInt(3) == 0) raid(world, player);
        }
    }

    private static void raid(ServerWorld world, PlayerEntity player) {
        List<DwarfEntity> dwarves = world.getEntitiesByClass(DwarfEntity.class, player.getBoundingBox().expand(48), d -> d.isAlive());
        if (dwarves.isEmpty()) return;
        List<KoboldEntity> already = world.getEntitiesByClass(KoboldEntity.class, player.getBoundingBox().expand(48), k -> k.isAlive());
        if (already.size() > 6) return;
        Random random = world.random;
        DwarfEntity victim = dwarves.get(random.nextInt(dwarves.size()));
        int wanted = 3 + random.nextInt(3);
        int spawned = 0;
        for (int attempt = 0; attempt < 120 && spawned < wanted; attempt++) {
            BlockPos pos = victim.getBlockPos().add(random.nextInt(33) - 16, random.nextInt(9) - 4, random.nextInt(33) - 16);
            if (pos.isWithinDistance(player.getBlockPos(), 10) || !world.getBlockState(pos.down()).isSolidBlock(world, pos.down())) continue;
            KoboldEntity kobold = KoboldsDwarves.KOBOLD.create(world);
            if (kobold == null) return;
            kobold.refreshPositionAndAngles(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, random.nextFloat() * 360, 0);
            if (!world.isSpaceEmpty(kobold) || world.containsFluid(kobold.getBoundingBox())) continue;
            world.spawnEntity(kobold);
            kobold.setTarget(victim);
            spawned++;
        }
        if (spawned > 0) player.sendMessage(Text.translatable("message.kobolds_dwarves.raid"), true);
    }
}
