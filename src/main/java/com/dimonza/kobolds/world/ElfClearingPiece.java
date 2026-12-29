package com.dimonza.kobolds.world;

import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.structure.StructureContext;
import net.minecraft.structure.StructurePiece;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.StructureWorldAccess;
import net.minecraft.world.gen.StructureAccessor;
import net.minecraft.world.gen.chunk.ChunkGenerator;

import java.util.List;

/** Fells the wild trees where the village trees and bridges are about to stand. */
public class ElfClearingPiece extends StructurePiece {
    private static final int RADIUS = 11, ELDER_RADIUS = 23, DEPTH = 8, HEIGHT = 52;
    private final int[] spots;    // x, y, z ...

    private ElfClearingPiece(BlockBox box, int[] spots) {
        super(ModStructures.ELF_CLEARING_PIECE, 0, box);
        this.spots = spots;
    }

    public ElfClearingPiece(NbtCompound nbt) {
        super(ModStructures.ELF_CLEARING_PIECE, nbt);
        spots = nbt.getIntArray("Spots");
    }

    public static ElfClearingPiece around(List<BlockPos> points) {
        int[] spots = new int[points.size() * 3];
        BlockBox box = new BlockBox(points.get(0));
        int i = 0;
        for (BlockPos p : points) {
            spots[i++] = p.getX();
            spots[i++] = p.getY();
            spots[i++] = p.getZ();
            box.encompass(p);
        }
        return new ElfClearingPiece(new BlockBox(box.getMinX() - ELDER_RADIUS, box.getMinY() - DEPTH, box.getMinZ() - ELDER_RADIUS,
                box.getMaxX() + ELDER_RADIUS, box.getMaxY() + HEIGHT, box.getMaxZ() + ELDER_RADIUS), spots);
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        nbt.putIntArray("Spots", spots);
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        BlockPos.Mutable at = new BlockPos.Mutable();
        for (int x = Math.max(boundingBox.getMinX(), chunkBox.getMinX()); x <= Math.min(boundingBox.getMaxX(), chunkBox.getMaxX()); x++) {
            for (int z = Math.max(boundingBox.getMinZ(), chunkBox.getMinZ()); z <= Math.min(boundingBox.getMaxZ(), chunkBox.getMaxZ()); z++) {
                for (int i = 0; i + 2 < spots.length; i += 3) {
                    int dx = x - spots[i], dz = z - spots[i + 2];
                    int radius = i == 0 ? ELDER_RADIUS : RADIUS;      // the first spot is the elder tree
                    if (dx * dx + dz * dz > radius * radius) continue;
                    for (int y = spots[i + 1] - DEPTH; y <= spots[i + 1] + HEIGHT; y++) {
                        BlockState state = world.getBlockState(at.set(x, y, z));
                        if (state.isIn(BlockTags.LOGS) || state.isIn(BlockTags.LEAVES) || state.isOf(Blocks.VINE) || state.isOf(Blocks.BEE_NEST)
                                || state.isOf(Blocks.RED_MUSHROOM_BLOCK) || state.isOf(Blocks.BROWN_MUSHROOM_BLOCK) || state.isOf(Blocks.MUSHROOM_STEM)) {
                            world.setBlockState(at, Blocks.AIR.getDefaultState(), 2);
                        }
                    }
                    break;
                }
            }
        }
    }
}
