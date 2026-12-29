package com.dimonza.kobolds.world;

import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.LanternBlock;
import net.minecraft.block.SlabBlock;
import net.minecraft.block.enums.SlabType;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.state.property.Properties;
import net.minecraft.structure.StructureContext;
import net.minecraft.structure.StructurePiece;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.StructureWorldAccess;
import net.minecraft.world.gen.StructureAccessor;
import net.minecraft.world.gen.chunk.ChunkGenerator;

/** A sagging rope bridge between the platforms of two trees, climbing by half blocks. */
public class BridgePiece extends StructurePiece {
    public static final double RIM = 7.3, ELDER_RIM = 10.6;    // radius of the platforms
    private final double fromRim;
    private final BlockPos from, to;             // middle of each platform, at the height of its planks

    public BridgePiece(BlockPos from, BlockPos to, double fromRim) {
        super(ModStructures.BRIDGE_PIECE, 0, new BlockBox(Math.min(from.getX(), to.getX()) - 3, Math.min(from.getY(), to.getY()) - 3,
                Math.min(from.getZ(), to.getZ()) - 3, Math.max(from.getX(), to.getX()) + 3, Math.max(from.getY(), to.getY()) + 5,
                Math.max(from.getZ(), to.getZ()) + 3));
        this.from = from;
        this.to = to;
        this.fromRim = fromRim;
    }

    public BridgePiece(NbtCompound nbt) {
        super(ModStructures.BRIDGE_PIECE, nbt);
        from = BlockPos.fromLong(nbt.getLong("From"));
        to = BlockPos.fromLong(nbt.getLong("To"));
        fromRim = nbt.contains("Rim") ? nbt.getDouble("Rim") : RIM;
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        nbt.putLong("From", from.asLong());
        nbt.putLong("To", to.asLong());
        nbt.putDouble("Rim", fromRim);
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        double dx = to.getX() - from.getX(), dz = to.getZ() - from.getZ();
        double length = Math.sqrt(dx * dx + dz * dz), span = Math.max(1, length - fromRim - RIM);
        BlockPos.Mutable at = new BlockPos.Mutable();
        for (int x = Math.max(boundingBox.getMinX(), chunkBox.getMinX()); x <= Math.min(boundingBox.getMaxX(), chunkBox.getMaxX()); x++) {
            for (int z = Math.max(boundingBox.getMinZ(), chunkBox.getMinZ()); z <= Math.min(boundingBox.getMaxZ(), chunkBox.getMaxZ()); z++) {
                double px = x - from.getX(), pz = z - from.getZ();
                double along = (px * dx + pz * dz) / length, side = Math.abs(px * dz - pz * dx) / length;
                if (along < fromRim - 1.8 || along > length - 5.5 || side > 2.3) continue;
                double u = Math.max(0, Math.min(1, (along - fromRim) / span));
                double top = from.getY() + 1 + (to.getY() - from.getY()) * u - Math.sin(Math.PI * u) * Math.min(1.2, span / 14);
                int halves = (int) Math.round(top * 2);
                boolean upper = halves % 2 == 0;
                int y = upper ? halves / 2 - 1 : halves / 2;
                boolean onPlatform = Math.hypot(x - from.getX(), z - from.getZ()) <= fromRim + 0.2
                        || Math.hypot(x - to.getX(), z - to.getZ()) <= RIM + 0.2;
                if (side <= 1.3) {
                    if (!onPlatform) {
                        world.setBlockState(at.set(x, y, z), Blocks.SPRUCE_SLAB.getDefaultState()
                                .with(SlabBlock.TYPE, upper ? SlabType.TOP : SlabType.BOTTOM), 2);
                    }
                    // headroom, which also opens the railing where the bridge lands
                    for (int up = 1; up <= 3; up++) {
                        if (!world.getBlockState(at.set(x, y + up, z)).isAir()) world.setBlockState(at, Blocks.AIR.getDefaultState(), 2);
                    }
                } else if (!onPlatform) {
                    world.setBlockState(at.set(x, y, z), Blocks.STRIPPED_DARK_OAK_LOG.getDefaultState(), 2);
                    fence(world, at.set(x, y + 1, z));
                    if (Math.floorMod((int) along, 6) == 2) {
                        world.setBlockState(at.set(x, y + 2, z), Blocks.LANTERN.getDefaultState().with(LanternBlock.HANGING, false), 2);
                    }
                }
            }
        }
    }

    private static void fence(StructureWorldAccess world, BlockPos pos) {
        BlockState state = Blocks.BIRCH_FENCE.getDefaultState().with(Properties.WATERLOGGED, false);
        world.setBlockState(pos, state, 2);
        world.getChunk(pos).markBlockForPostProcessing(pos);      // join up with the posts beside it
    }
}
