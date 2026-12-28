package com.dimonza.kobolds.world;

import net.minecraft.block.BlockState;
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

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** The winding footpaths from every garden gate to the party tree, with a lamp here and there. */
public class PathPiece extends StructurePiece {
    private final int[] cells;    // x, z ...
    private final int[] lamps;    // x, z ...

    private PathPiece(BlockBox box, int[] cells, int[] lamps) {
        super(ModStructures.PATH_PIECE, 0, box);
        this.cells = cells;
        this.lamps = lamps;
    }

    public PathPiece(NbtCompound nbt) {
        super(ModStructures.PATH_PIECE, nbt);
        cells = nbt.getIntArray("Cells");
        lamps = nbt.getIntArray("Lamps");
    }

    /** from each gate to the green, never through a house or across the green itself */
    public static PathPiece between(List<BlockPos> gates, BlockPos centre, List<BlockBox> houses, BlockBox green, Random random) {
        Set<BlockPos> path = new LinkedHashSet<>();
        List<BlockPos> lamps = new ArrayList<>();
        for (BlockPos gate : gates) {
            double dx = centre.getX() - gate.getX(), dz = centre.getZ() - gate.getZ();
            double length = Math.max(1, Math.sqrt(dx * dx + dz * dz));
            double bend = (random.nextDouble() - 0.5) * length * 0.6;
            double mx = gate.getX() + dx / 2 - dz / length * bend, mz = gate.getZ() + dz / 2 + dx / length * bend;
            int steps = (int) (length * 2.5);
            for (int i = 0; i <= steps; i++) {
                double t = i / (double) steps, u = 1 - t;
                int x = (int) Math.floor(u * u * gate.getX() + 2 * u * t * mx + t * t * centre.getX() + 0.5);
                int z = (int) Math.floor(u * u * gate.getZ() + 2 * u * t * mz + t * t * centre.getZ() + 0.5);
                if (Math.hypot(x - centre.getX(), z - centre.getZ()) < 7) break;
                for (int[] o : new int[][]{{0, 0}, {1, 0}, {0, 1}}) {
                    if (houses.stream().noneMatch(box -> inside(box, x + o[0], z + o[1]))) path.add(new BlockPos(x + o[0], 0, z + o[1]));
                }
                if (i % 22 == 11 && !inside(green, x, z)) {
                    int lx = x + (Math.abs(dz) > Math.abs(dx) ? 3 : 0), lz = z + (Math.abs(dz) > Math.abs(dx) ? 0 : 3);
                    if (houses.stream().noneMatch(box -> inside(box, lx, lz))) lamps.add(new BlockPos(lx, 0, lz));
                }
            }
        }
        BlockBox box = new BlockBox(centre.getX(), centre.getY() - 24, centre.getZ(), centre.getX(), centre.getY() + 24, centre.getZ());
        for (BlockPos p : path) box.encompass(new BlockPos(p.getX(), centre.getY(), p.getZ()));
        for (BlockPos p : lamps) box.encompass(new BlockPos(p.getX(), centre.getY(), p.getZ()));
        return new PathPiece(box, pack(path.stream().toList()), pack(lamps));
    }

    private static boolean inside(BlockBox box, int x, int z) {
        return x >= box.getMinX() && x <= box.getMaxX() && z >= box.getMinZ() && z <= box.getMaxZ();
    }

    private static int[] pack(List<BlockPos> list) {
        int[] out = new int[list.size() * 2];
        for (int i = 0; i < list.size(); i++) {
            out[i * 2] = list.get(i).getX();
            out[i * 2 + 1] = list.get(i).getZ();
        }
        return out;
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        nbt.putIntArray("Cells", cells);
        nbt.putIntArray("Lamps", lamps);
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        BlockPos.Mutable at = new BlockPos.Mutable();
        int high = boundingBox.getMaxY(), low = boundingBox.getMinY();
        for (int i = 0; i + 1 < cells.length; i += 2) {
            int x = cells[i], z = cells[i + 1];
            if (!inside(chunkBox, x, z)) continue;
            int y = Ground.top(world, x, z, high, low);
            BlockState ground = world.getBlockState(at.set(x, y, z));
            BlockState paving;
            if (ground.isOf(Blocks.GRASS_BLOCK) || ground.isOf(Blocks.DIRT) || ground.isOf(Blocks.COARSE_DIRT) || ground.isOf(Blocks.PODZOL)) {
                paving = Blocks.DIRT_PATH.getDefaultState();
            } else if (ground.isOf(Blocks.STONE) || ground.isOf(Blocks.SNOW_BLOCK)) {
                paving = Blocks.GRAVEL.getDefaultState();
            } else {
                continue;       // flagstones and floors stay as they are
            }
            if (!world.getBlockState(at.set(x, y + 1, z)).getCollisionShape(world, at).isEmpty()) continue;
            world.setBlockState(at, Blocks.AIR.getDefaultState(), 2);
            world.setBlockState(at.set(x, y, z), paving, 2);
        }
        for (int i = 0; i + 1 < lamps.length; i += 2) {
            int x = lamps[i], z = lamps[i + 1];
            if (!inside(chunkBox, x, z)) continue;
            int y = Ground.top(world, x, z, high, low);
            if (!world.getBlockState(at.set(x, y, z)).isOf(Blocks.GRASS_BLOCK)) continue;
            world.setBlockState(at.set(x, y + 1, z), Blocks.SPRUCE_FENCE.getDefaultState(), 2);
            world.setBlockState(at.set(x, y + 2, z), Blocks.LANTERN.getDefaultState(), 2);
        }
    }
}
