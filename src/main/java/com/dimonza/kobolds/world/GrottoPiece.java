package com.dimonza.kobolds.world;

import com.dimonza.kobolds.KoboldsDwarves;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.structure.SimpleStructurePiece;
import net.minecraft.structure.StructureContext;
import net.minecraft.structure.StructurePlacementData;
import net.minecraft.structure.StructureTemplate;
import net.minecraft.structure.StructureTemplateManager;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.ServerWorldAccess;

public class GrottoPiece extends SimpleStructurePiece {
    public GrottoPiece(StructureTemplateManager manager, BlockPos pos, BlockRotation rotation) {
        super(ModStructures.GROTTO_PIECE, 0, manager, KoboldsDwarves.id("triton_grotto"), "kobolds_dwarves:triton_grotto", data(rotation), pos);
    }

    public GrottoPiece(StructureTemplateManager manager, NbtCompound nbt) {
        super(ModStructures.GROTTO_PIECE, nbt, manager, id -> data(BlockRotation.valueOf(nbt.getString("Rot"))));
    }

    private static StructurePlacementData data(BlockRotation rotation) {
        // the template says itself where water is, so the old fluids of the world must not leak into it
        return new StructurePlacementData().setRotation(rotation).setPlaceFluids(false);
    }

    /** where a point of the template ended up in the world */
    public BlockPos toWorld(BlockPos local) {
        return StructureTemplate.transform(placementData, local).add(pos);
    }

    public BlockRotation templateRotation() {
        return placementData.getRotation();
    }

    @Override
    protected void writeNbt(StructureContext context, NbtCompound nbt) {
        super.writeNbt(context, nbt);
        nbt.putString("Rot", placementData.getRotation().name());
    }

    @Override
    protected void handleMetadata(String metadata, BlockPos pos, ServerWorldAccess world, Random random, BlockBox boundingBox) {
    }
}
