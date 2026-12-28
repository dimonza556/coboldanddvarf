package com.dimonza.kobolds.world;

import net.minecraft.block.BlockState;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.StructureWorldAccess;

/** Finding the real ground under grass, snow and trees. */
final class Ground {
    private Ground() {
    }

    /** height of the highest solid block of the land, looking no further than from top down to bottom */
    static int top(StructureWorldAccess world, int x, int z, int top, int bottom) {
        BlockPos.Mutable at = new BlockPos.Mutable();
        for (int y = top; y > bottom; y--) {
            BlockState state = world.getBlockState(at.set(x, y, z));
            if (!state.getFluidState().isEmpty()) return y;
            if (state.isAir() || state.isIn(BlockTags.LEAVES) || state.isIn(BlockTags.LOGS)
                    || state.getCollisionShape(world, at).isEmpty()) continue;
            return y;
        }
        return bottom;
    }
}
