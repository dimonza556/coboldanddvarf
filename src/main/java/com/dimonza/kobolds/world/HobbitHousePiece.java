package com.dimonza.kobolds.world;

import com.dimonza.kobolds.KoboldsDwarves;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.structure.SimpleStructurePiece;
import net.minecraft.structure.StructureContext;
import net.minecraft.structure.StructurePlacementData;
import net.minecraft.structure.StructureTemplate;
import net.minecraft.structure.StructureTemplateManager;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.ServerWorldAccess;
import net.minecraft.world.StructureWorldAccess;
import net.minecraft.world.gen.StructureAccessor;
import net.minecraft.world.gen.chunk.ChunkGenerator;

/** One hobbit house; every house finds its own place and height on the hillside. */
public class HobbitHousePiece extends SimpleStructurePiece {
    /* points of the template, see tools/hobbits.py */
    public static final BlockPos DOORSTEP = new BlockPos(6, 1, 9);
    public static final BlockPos TRAPDOOR = new BlockPos(4, 1, 2);

    private final boolean green;

    public HobbitHousePiece(StructureTemplateManager manager, int kind, BlockPos pos, BlockRotation rotation) {
        this(manager, "hobbit_house_" + kind, false, pos, rotation);
    }

    private HobbitHousePiece(StructureTemplateManager manager, String name, boolean green, BlockPos pos, BlockRotation rotation) {
        super(ModStructures.HOBBIT_HOUSE_PIECE, 0, manager, KoboldsDwarves.id(name), "kobolds_dwarves:" + name, data(rotation), pos);
        this.green = green;
    }

    /** the party tree in the middle of the village */
    public static HobbitHousePiece green(StructureTemplateManager manager, BlockPos pos) {
        return new HobbitHousePiece(manager, "hobbit_green", true, pos, BlockRotation.NONE);
    }

    public boolean isGreen() {
        return green;
    }

    public HobbitHousePiece(StructureTemplateManager manager, NbtCompound nbt) {
        super(ModStructures.HOBBIT_HOUSE_PIECE, nbt, manager, id -> data(BlockRotation.valueOf(nbt.getString("Rot"))));
        green = nbt.getBoolean("Green");
    }

    private static StructurePlacementData data(BlockRotation rotation) {
        return new StructurePlacementData().setRotation(rotation).setPlaceFluids(false);
    }

    public BlockPos toWorld(BlockPos local) {
        return StructureTemplate.transform(placementData, local).add(pos);
    }

    public BlockRotation templateRotation() {
        return placementData.getRotation();
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        super.generate(world, accessor, generator, random, chunkBox, chunkPos, pivot);
        // on the downhill side the house must not hang in the air
        BlockPos.Mutable at = new BlockPos.Mutable();
        for (int x = boundingBox.getMinX(); x <= boundingBox.getMaxX(); x++) {
            for (int z = boundingBox.getMinZ(); z <= boundingBox.getMaxZ(); z++) {
                for (int depth = 0; depth < 10; depth++) {
                    at.set(x, boundingBox.getMinY() - depth, z);
                    if (!chunkBox.contains(at)) break;
                    BlockState state = world.getBlockState(at);
                    if (!state.isAir() && !state.isReplaceable()) break;
                    world.setBlockState(at, Blocks.DIRT.getDefaultState(), 2);
                }
            }
        }
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        super.writeNbt(context, nbt);
        nbt.putString("Rot", placementData.getRotation().name());
        nbt.putBoolean("Green", green);
    }

    @Override
    protected void handleMetadata(String metadata, BlockPos pos, ServerWorldAccess world, Random random, BlockBox boundingBox) {
    }
}
