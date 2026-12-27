package com.dimonza.kobolds.world;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.Vec3i;
import net.minecraft.world.gen.structure.Structure;
import net.minecraft.world.gen.structure.StructureType;

import java.util.Optional;

/** A village deep underground. Unlike a jigsaw it does not let the water of the world into its blocks. */
public class BuriedStructure extends Structure {
    public static final Codec<BuriedStructure> CODEC = RecordCodecBuilder.<BuriedStructure>mapCodec(instance -> instance.group(
            configCodecBuilder(instance),
            Identifier.CODEC.fieldOf("template").forGetter(structure -> structure.template)
    ).apply(instance, BuriedStructure::new)).codec();

    private final Identifier template;

    public BuriedStructure(Structure.Config config, Identifier template) {
        super(config);
        this.template = template;
    }

    @Override
    public Optional<StructurePosition> getStructurePosition(Context context) {
        ChunkPos chunk = context.chunkPos();
        BlockRotation rotation = BlockRotation.random(context.random());
        int y = -48 + context.random().nextInt(41);
        Vec3i size = context.structureTemplateManager().getTemplateOrBlank(template).getSize();
        BlockPos middle = new BlockPos(size.getX() / 2, 0, size.getZ() / 2).rotate(rotation);
        BlockPos origin = new BlockPos(chunk.getCenterX() - middle.getX(), y, chunk.getCenterZ() - middle.getZ());
        return Optional.of(new StructurePosition(new BlockPos(chunk.getCenterX(), y + 10, chunk.getCenterZ()),
                collector -> collector.addPiece(new BuriedPiece(context.structureTemplateManager(), template, origin, rotation))));
    }

    @Override
    public StructureType<?> getType() {
        return ModStructures.BURIED_TYPE;
    }
}
