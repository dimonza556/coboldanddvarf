package com.dimonza.kobolds.world;

import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.LadderBlock;
import net.minecraft.block.TrapdoorBlock;
import net.minecraft.block.enums.BlockHalf;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.structure.StructureContext;
import net.minecraft.structure.StructurePiece;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.StructureWorldAccess;
import net.minecraft.world.gen.StructureAccessor;
import net.minecraft.world.gen.chunk.ChunkGenerator;

import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * The crawl ways between the burrows: one block high, all on one level under the houses, with a ladder up into
 * every house. Closing the trapdoor over your head at the foot of a ladder puts you on all fours.
 */
public class TunnelPiece extends StructurePiece {
    private final int level;
    private final int[] cells;     // x, z, x, z ...
    private final int[] shafts;    // x, z, height of the house floor ...

    private TunnelPiece(BlockBox box, int level, int[] cells, int[] shafts) {
        super(ModStructures.TUNNEL_PIECE, 0, box);
        this.level = level;
        this.cells = cells;
        this.shafts = shafts;
    }

    public TunnelPiece(NbtCompound nbt) {
        super(ModStructures.TUNNEL_PIECE, nbt);
        level = nbt.getInt("Level");
        cells = nbt.getIntArray("Cells");
        shafts = nbt.getIntArray("Shafts");
    }

    /** an L shaped way from every trapdoor to the next one */
    public static TunnelPiece between(List<BlockPos> trapdoors) {
        int level = trapdoors.stream().mapToInt(BlockPos::getY).min().orElse(64) - 4;
        Set<BlockPos> path = new LinkedHashSet<>();
        for (int i = 0; i + 1 < trapdoors.size(); i++) {
            BlockPos a = trapdoors.get(i), b = trapdoors.get(i + 1);
            for (int x = Math.min(a.getX(), b.getX()); x <= Math.max(a.getX(), b.getX()); x++) path.add(new BlockPos(x, level, a.getZ()));
            for (int z = Math.min(a.getZ(), b.getZ()); z <= Math.max(a.getZ(), b.getZ()); z++) path.add(new BlockPos(b.getX(), level, z));
        }
        int[] cells = new int[path.size() * 2];
        int i = 0, minX = Integer.MAX_VALUE, minZ = Integer.MAX_VALUE, maxX = Integer.MIN_VALUE, maxZ = Integer.MIN_VALUE, top = level;
        for (BlockPos p : path) {
            cells[i++] = p.getX();
            cells[i++] = p.getZ();
            minX = Math.min(minX, p.getX());
            minZ = Math.min(minZ, p.getZ());
            maxX = Math.max(maxX, p.getX());
            maxZ = Math.max(maxZ, p.getZ());
        }
        int[] shafts = new int[trapdoors.size() * 3];
        int j = 0;
        for (BlockPos t : trapdoors) {
            shafts[j++] = t.getX();
            shafts[j++] = t.getZ();
            shafts[j++] = t.getY();
            top = Math.max(top, t.getY());
        }
        return new TunnelPiece(new BlockBox(minX - 1, level - 1, minZ - 1, maxX + 1, top, maxZ + 1), level, cells, shafts);
    }

    /** looks along the longest stretch, for the screenshot test */
    public String view() {
        int x = cells[0], z = cells[1];
        float yaw = cells.length > 3 && cells[2] == x + 1 ? -90 : cells.length > 3 && cells[3] == z + 1 ? 0 : 90;
        return "tp @a " + (x + 0.5) + " " + (level - 1.1) + " " + (z + 0.5) + " " + yaw + " 0";
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        nbt.putInt("Level", level);
        nbt.putIntArray("Cells", cells);
        nbt.putIntArray("Shafts", shafts);
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        Set<BlockPos> path = new HashSet<>();
        for (int i = 0; i + 1 < cells.length; i += 2) path.add(new BlockPos(cells[i], level, cells[i + 1]));
        Set<BlockPos> up = new HashSet<>();
        for (int i = 0; i + 2 < shafts.length; i += 3) up.add(new BlockPos(shafts[i], level, shafts[i + 1]));

        for (BlockPos p : path) {
            put(world, chunkBox, p, Blocks.CAVE_AIR.getDefaultState());
            put(world, chunkBox, p.down(), Blocks.PACKED_MUD.getDefaultState());
            if (!up.contains(p)) put(world, chunkBox, p.up(), Blocks.ROOTED_DIRT.getDefaultState());
            for (Direction side : Direction.Type.HORIZONTAL) {
                BlockPos wall = p.offset(side);
                if (!path.contains(wall)) put(world, chunkBox, wall, wall(wall));
            }
        }
        for (int i = 0; i + 2 < shafts.length; i += 3) {
            BlockPos foot = new BlockPos(shafts[i], level, shafts[i + 1]);
            int floor = shafts[i + 2];
            Direction facing = Direction.SOUTH;           // the ladder leans on the side no way leads through
            for (Direction side : Direction.Type.HORIZONTAL) {
                if (!path.contains(foot.offset(side.getOpposite()))) {
                    facing = side;
                    break;
                }
            }
            BlockState trapdoor = Blocks.SPRUCE_TRAPDOOR.getDefaultState().with(TrapdoorBlock.FACING, facing);
            for (int y = level + 1; y < floor; y++) {
                for (Direction side : Direction.Type.HORIZONTAL) {
                    put(world, chunkBox, new BlockPos(shafts[i], y, shafts[i + 1]).offset(side), Blocks.COARSE_DIRT.getDefaultState());
                }
            }
            put(world, chunkBox, foot.offset(facing.getOpposite()), Blocks.STRIPPED_SPRUCE_LOG.getDefaultState());
            for (int y = level; y < floor; y++) {
                put(world, chunkBox, new BlockPos(shafts[i], y, shafts[i + 1]), y == level + 1
                        ? trapdoor.with(TrapdoorBlock.OPEN, true).with(TrapdoorBlock.HALF, BlockHalf.BOTTOM)
                        : Blocks.LADDER.getDefaultState().with(LadderBlock.FACING, facing));
            }
            put(world, chunkBox, new BlockPos(shafts[i], floor, shafts[i + 1]), trapdoor.with(TrapdoorBlock.HALF, BlockHalf.TOP));
        }
    }

    private static BlockState wall(BlockPos p) {
        int pick = Math.floorMod(p.getX() * 7 + p.getZ() * 13, 11);
        return (pick == 0 ? Blocks.SHROOMLIGHT : pick < 4 ? Blocks.STRIPPED_SPRUCE_LOG : Blocks.COARSE_DIRT).getDefaultState();
    }

    private static void put(StructureWorldAccess world, BlockBox box, BlockPos pos, BlockState state) {
        if (box.contains(pos)) world.setBlockState(pos, state, 2);
    }
}
