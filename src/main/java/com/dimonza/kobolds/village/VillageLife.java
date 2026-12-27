package com.dimonza.kobolds.village;

import com.dimonza.kobolds.entity.FolkEntity;
import com.dimonza.kobolds.entity.KoboldEntity;
import net.fabricmc.fabric.api.entity.event.v1.ServerEntityCombatEvents;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Things that happen around villagers: gratitude for defending them, and remembering what explosions broke. */
public final class VillageLife {
    public static void register() {
        ServerEntityCombatEvents.AFTER_KILLED_OTHER_ENTITY.register((world, killer, killed) -> {
            if (!(killer instanceof PlayerEntity player) || !(killed instanceof HostileEntity)) return;
            int points = killed instanceof KoboldEntity ? 3 : 1;
            for (FolkEntity folk : world.getEntitiesByClass(FolkEntity.class, killed.getBoundingBox().expand(16), f -> f.isAlive())) {
                folk.befriend(player, points);
            }
        });
    }

    /** nobody puts back what only does harm */
    public static boolean worthRebuilding(BlockState state) {
        return !state.isOf(Blocks.TNT) && !state.isIn(BlockTags.FIRE) && !state.isOf(Blocks.LAVA) && !state.isOf(Blocks.WATER);
    }

    /** called just before an explosion removes its blocks */
    public static void beforeExplosion(World world, List<BlockPos> blocks) {
        if (!(world instanceof ServerWorld server) || blocks.isEmpty()) return;
        List<FolkEntity> folk = server.getEntitiesByClass(FolkEntity.class, new Box(blocks.get(0)).expand(32), f -> f.isAlive() && !f.isBaby());
        if (folk.isEmpty()) return;
        List<BlockPos> sorted = new ArrayList<>(blocks);
        sorted.sort(Comparator.comparingInt(BlockPos::getY));      // rebuild from the ground up
        int next = 0;
        for (BlockPos pos : sorted) {
            BlockState state = server.getBlockState(pos);
            if (state.isAir() || state.hasBlockEntity() || state.getBlock() instanceof net.minecraft.block.FluidBlock || !worthRebuilding(state)) continue;
            folk.get(next++ / 40 % folk.size()).rememberDamage(pos, net.minecraft.block.Block.getRawIdFromState(state));
        }
    }
}
