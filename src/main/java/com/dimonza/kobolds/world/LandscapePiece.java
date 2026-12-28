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

import java.util.List;

/**
 * Shapes the land of a whole village before anything is put down: every plot is level, the slopes between them
 * are no steeper than a step, and low ground is heaped up round the mounds. All plots are weighed together, so
 * that levelling one garden cannot leave a cliff under its neighbour.
 */
public class LandscapePiece extends StructurePiece {
    private static final int BLEND = 10, REACH = 24, STRIDE = 9;

    /** nine numbers per plot: floor, the level yard, then the mound under the house (empty for the green) */
    private final int[] plots;

    private LandscapePiece(BlockBox box, int[] plots) {
        super(ModStructures.LANDSCAPE_PIECE, 0, box);
        this.plots = plots;
    }

    public LandscapePiece(NbtCompound nbt) {
        super(ModStructures.LANDSCAPE_PIECE, nbt);
        plots = nbt.getIntArray("Plots");
    }

    public record Plot(int floor, BlockBox yard, BlockBox mound) {
    }

    public static LandscapePiece of(List<Plot> list) {
        int[] data = new int[list.size() * STRIDE];
        int i = 0, minX = Integer.MAX_VALUE, minY = Integer.MAX_VALUE, minZ = Integer.MAX_VALUE;
        int maxX = Integer.MIN_VALUE, maxY = Integer.MIN_VALUE, maxZ = Integer.MIN_VALUE;
        for (Plot plot : list) {
            data[i++] = plot.floor();
            for (BlockBox box : new BlockBox[]{plot.yard(), plot.mound()}) {
                data[i++] = box == null ? 1 : box.getMinX();
                data[i++] = box == null ? 1 : box.getMinZ();
                data[i++] = box == null ? 0 : box.getMaxX();
                data[i++] = box == null ? 0 : box.getMaxZ();
                if (box == null) continue;
                minX = Math.min(minX, box.getMinX());
                minZ = Math.min(minZ, box.getMinZ());
                maxX = Math.max(maxX, box.getMaxX());
                maxZ = Math.max(maxZ, box.getMaxZ());
            }
            minY = Math.min(minY, plot.floor());
            maxY = Math.max(maxY, plot.floor());
        }
        return new LandscapePiece(new BlockBox(minX - BLEND, minY - REACH, minZ - BLEND, maxX + BLEND, maxY + REACH, maxZ + BLEND), data);
    }

    /** how far (x, z) is from the rectangle stored at the given index; very far if it is empty */
    private double distance(int i, int x, int z) {
        if (plots[i] > plots[i + 2]) return Double.MAX_VALUE;
        int dx = Math.max(0, Math.max(plots[i] - x, x - plots[i + 2]));
        int dz = Math.max(0, Math.max(plots[i + 1] - z, z - plots[i + 3]));
        return Math.sqrt(dx * dx + dz * dz);
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        nbt.putIntArray("Plots", plots);
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        BlockPos.Mutable at = new BlockPos.Mutable();
        int top = boundingBox.getMaxY(), bottom = boundingBox.getMinY();
        for (int x = Math.max(boundingBox.getMinX(), chunkBox.getMinX()); x <= Math.min(boundingBox.getMaxX(), chunkBox.getMaxX()); x++) {
            for (int z = Math.max(boundingBox.getMinZ(), chunkBox.getMinZ()); z <= Math.min(boundingBox.getMaxZ(), chunkBox.getMaxZ()); z++) {
                int land = Ground.top(world, x, z, top, bottom);
                if (!world.getBlockState(at.set(x, land, z)).getFluidState().isEmpty()) continue;
                int low = Integer.MIN_VALUE, high = Integer.MAX_VALUE, heap = Integer.MIN_VALUE, level = Integer.MIN_VALUE;
                boolean yard = false, house = false;
                for (int i = 0; i + STRIDE - 1 < plots.length; i += STRIDE) {
                    int floor = plots[i];
                    double fromYard = distance(i + 1, x, z), fromMound = distance(i + 5, x, z);
                    if (fromYard == 0) {
                        yard = true;
                        level = floor;
                    } else if (fromMound == 0) {
                        house = true;
                        level = floor;
                    }
                    if (fromYard <= BLEND) {
                        int step = (int) Math.round(fromYard);
                        low = Math.max(low, floor - step);
                        high = Math.min(high, floor + step);
                    }
                    if (fromMound > 0 && fromMound <= 5) heap = Math.max(heap, floor + 3 - (int) Math.round(fromMound));
                }
                int want = land;
                if (yard) {
                    want = level;
                } else if (house) {
                    want = Math.max(land, level);        // the hill over the house stays
                } else {
                    if (low != Integer.MIN_VALUE) want = low > high ? (low + high) / 2 : Math.max(low, Math.min(high, land));
                    want = Math.max(want, Math.min(heap, high));
                }
                if (want == land && !yard) continue;

                for (int y = land + 1; y < want; y++) world.setBlockState(at.set(x, y, z), Blocks.DIRT.getDefaultState(), 2);
                // clear what is left above: the cut hillside, plants and overhanging trees
                for (int y = want + 1; y <= top; y++) {
                    if (!world.getBlockState(at.set(x, y, z)).isAir()) world.setBlockState(at, Blocks.AIR.getDefaultState(), 2);
                }
                world.setBlockState(at.set(x, want, z), Blocks.GRASS_BLOCK.getDefaultState(), 2);
                if (!yard && random.nextInt(7) == 0) {
                    world.setBlockState(at.set(x, want + 1, z),
                            (random.nextInt(5) == 0 ? Blocks.OXEYE_DAISY : Blocks.GRASS).getDefaultState(), 2);
                }
            }
        }
    }
}
