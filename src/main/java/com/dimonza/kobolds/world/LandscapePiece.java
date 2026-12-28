package com.dimonza.kobolds.world;

import net.minecraft.block.Blocks;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.structure.StructureContext;
import net.minecraft.structure.StructurePiece;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.StructureWorldAccess;
import net.minecraft.world.gen.StructureAccessor;
import net.minecraft.world.gen.chunk.ChunkGenerator;

import java.util.Arrays;
import java.util.List;

/**
 * Shapes the land round a burrow before the house is put down: the yard in front is level, the slopes around it
 * are no steeper than a step, and low ground is heaped up round the mound.
 */
public class LandscapePiece extends StructurePiece {
    private static final int BLEND = 8, REACH = 24;

    private final int floor;          // height of the grass block the house stands on
    private final BlockBox yard;      // made level
    private final BlockBox mound;     // under the house: only filled up; may be null
    private int[] keep = new int[0];  // the neighbours' plots, four numbers each: left alone

    public LandscapePiece(int floor, BlockBox yard, BlockBox mound) {
        super(ModStructures.LANDSCAPE_PIECE, 0, bounds(floor, yard, mound));
        this.floor = floor;
        this.yard = yard;
        this.mound = mound;
    }

    public LandscapePiece(NbtCompound nbt) {
        super(ModStructures.LANDSCAPE_PIECE, nbt);
        floor = nbt.getInt("Floor");
        yard = unpack(nbt.getIntArray("Yard"));
        mound = nbt.contains("Mound") ? unpack(nbt.getIntArray("Mound")) : null;
        keep = nbt.getIntArray("Keep");
    }

    /** slopes must not eat into the plots of the neighbours */
    public void spare(List<BlockBox> plots) {
        keep = plots.stream().filter(p -> p != yard).flatMapToInt(p -> Arrays.stream(pack(p))).toArray();
    }

    private boolean spared(int x, int z) {
        for (int i = 0; i + 3 < keep.length; i += 4) {
            if (x >= keep[i] - 1 && z >= keep[i + 1] - 1 && x <= keep[i + 2] + 1 && z <= keep[i + 3] + 1) return true;
        }
        return false;
    }

    private static BlockBox bounds(int floor, BlockBox yard, BlockBox mound) {
        int minX = yard.getMinX(), minZ = yard.getMinZ(), maxX = yard.getMaxX(), maxZ = yard.getMaxZ();
        if (mound != null) {
            minX = Math.min(minX, mound.getMinX());
            minZ = Math.min(minZ, mound.getMinZ());
            maxX = Math.max(maxX, mound.getMaxX());
            maxZ = Math.max(maxZ, mound.getMaxZ());
        }
        return new BlockBox(minX - BLEND, floor - REACH, minZ - BLEND, maxX + BLEND, floor + REACH, maxZ + BLEND);
    }

    private static int[] pack(BlockBox box) {
        return new int[]{box.getMinX(), box.getMinZ(), box.getMaxX(), box.getMaxZ()};
    }

    private static BlockBox unpack(int[] a) {
        return new BlockBox(a[0], 0, a[1], a[2], 0, a[3]);
    }

    private static double distance(BlockBox box, int x, int z) {
        int dx = Math.max(0, Math.max(box.getMinX() - x, x - box.getMaxX()));
        int dz = Math.max(0, Math.max(box.getMinZ() - z, z - box.getMaxZ()));
        return Math.sqrt(dx * dx + dz * dz);
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        nbt.putInt("Floor", floor);
        nbt.putIntArray("Yard", pack(yard));
        if (mound != null) nbt.putIntArray("Mound", pack(mound));
        nbt.putIntArray("Keep", keep);
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        BlockPos.Mutable at = new BlockPos.Mutable();
        for (int x = Math.max(boundingBox.getMinX(), chunkBox.getMinX()); x <= Math.min(boundingBox.getMaxX(), chunkBox.getMaxX()); x++) {
            for (int z = Math.max(boundingBox.getMinZ(), chunkBox.getMinZ()); z <= Math.min(boundingBox.getMaxZ(), chunkBox.getMaxZ()); z++) {
                int land = Ground.top(world, x, z, floor + REACH, floor - REACH);
                if (!world.getBlockState(at.set(x, land, z)).getFluidState().isEmpty()) continue;
                double fromYard = distance(yard, x, z);
                double fromMound = mound == null ? Double.MAX_VALUE : distance(mound, x, z);
                if (fromYard > 0 && fromMound > 0 && spared(x, z)) continue;
                int want = land;
                if (fromMound == 0 && fromYard > 0) {
                    want = Math.max(land, floor);
                } else if (fromYard <= BLEND) {
                    int step = (int) Math.round(fromYard);
                    want = Math.max(floor - step, Math.min(floor + step, land));
                }
                if (fromMound > 0 && fromYard > 0 && fromMound <= 5) want = Math.max(want, floor + 3 - (int) Math.round(fromMound));
                if (want == land && fromYard > 0) continue;

                for (int y = land + 1; y < want; y++) world.setBlockState(at.set(x, y, z), Blocks.DIRT.getDefaultState(), 2);
                // clear what is left above: the cut hillside, plants and overhanging trees
                for (int y = want + 1; y <= floor + REACH; y++) {
                    if (!world.getBlockState(at.set(x, y, z)).isAir()) world.setBlockState(at, Blocks.AIR.getDefaultState(), 2);
                }
                world.setBlockState(at.set(x, want, z), Blocks.GRASS_BLOCK.getDefaultState(), 2);
                if (fromYard > 0 && random.nextInt(7) == 0) {
                    world.setBlockState(at.set(x, want + 1, z),
                            (random.nextInt(5) == 0 ? Blocks.OXEYE_DAISY : Blocks.GRASS).getDefaultState(), 2);
                }
            }
        }
    }
}
