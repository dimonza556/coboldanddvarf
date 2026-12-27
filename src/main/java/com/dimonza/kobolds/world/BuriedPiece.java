package com.dimonza.kobolds.world;

import net.minecraft.nbt.NbtCompound;
import net.minecraft.structure.SimpleStructurePiece;
import net.minecraft.structure.StructureContext;
import net.minecraft.structure.StructurePlacementData;
import net.minecraft.structure.StructureTemplateManager;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.ServerWorldAccess;

public class BuriedPiece extends SimpleStructurePiece {
    public BuriedPiece(StructureTemplateManager manager, Identifier template, BlockPos pos, BlockRotation rotation) {
        super(ModStructures.BURIED_PIECE, 0, manager, template, template.toString(), data(rotation), pos);
    }

    public BuriedPiece(StructureTemplateManager manager, NbtCompound nbt) {
        super(ModStructures.BURIED_PIECE, nbt, manager, id -> data(BlockRotation.valueOf(nbt.getString("Rot"))));
    }

    private static StructurePlacementData data(BlockRotation rotation) {
        return new StructurePlacementData().setRotation(rotation).setPlaceFluids(false);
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
