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

/** One tree of an elven village (or the archery range on the ground), from a template of tools/elves.py. */
public class ElfTreePiece extends SimpleStructurePiece {
    /** where the trunk stands in a tree template */
    public static final int TRUNK = 14, ELDER_TRUNK = 23;

    public static int trunk(String name) {
        return name.equals("elf_tree_elder") ? ELDER_TRUNK : TRUNK;
    }
    private final String name;

    public ElfTreePiece(StructureTemplateManager manager, String name, BlockPos pos, BlockRotation rotation) {
        super(ModStructures.ELF_TREE_PIECE, 0, manager, KoboldsDwarves.id(name), "kobolds_dwarves:" + name, data(rotation), pos);
        this.name = name;
    }

    public ElfTreePiece(StructureTemplateManager manager, NbtCompound nbt) {
        super(ModStructures.ELF_TREE_PIECE, nbt, manager, id -> data(BlockRotation.valueOf(nbt.getString("Rot"))));
        name = nbt.getString("Name");
    }

    private static StructurePlacementData data(BlockRotation rotation) {
        return new StructurePlacementData().setRotation(rotation).setPlaceFluids(false);
    }

    public String name() {
        return name;
    }

    public BlockPos toWorld(BlockPos local) {
        return StructureTemplate.transform(placementData, local).add(pos);
    }

    @Override
    public void generate(StructureWorldAccess world, StructureAccessor accessor, ChunkGenerator generator, Random random,
                         BlockBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
        super.generate(world, accessor, generator, random, chunkBox, chunkPos, pivot);
        if (name.equals("elf_range")) return;
        // the trunk and its roots go down until they meet the ground
        BlockPos base = toWorld(new BlockPos(trunk(name), 0, trunk(name)));
        BlockPos.Mutable at = new BlockPos.Mutable();
        for (int x = -2; x <= 2; x++) {
            for (int z = -2; z <= 2; z++) {
                if (x * x + z * z > 5) continue;
                for (int depth = 1; depth <= 10; depth++) {
                    at.set(base.getX() + x, base.getY() - depth, base.getZ() + z);
                    if (!chunkBox.contains(at)) break;
                    BlockState state = world.getBlockState(at);
                    if (!state.isAir() && !state.isReplaceable()) break;
                    world.setBlockState(at, Blocks.DARK_OAK_LOG.getDefaultState(), 2);
                }
            }
        }
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        super.writeNbt(context, nbt);
        nbt.putString("Rot", placementData.getRotation().name());
        nbt.putString("Name", name);
    }

    @Override
    protected void handleMetadata(String metadata, BlockPos pos, ServerWorldAccess world, Random random, BlockBox boundingBox) {
    }
}
