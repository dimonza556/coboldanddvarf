package com.dimonza.kobolds.world;

import com.mojang.serialization.Codec;
import net.minecraft.structure.StructureTemplate;
import net.minecraft.util.BlockMirror;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.world.Heightmap;
import net.minecraft.world.gen.structure.Structure;
import net.minecraft.world.gen.structure.StructureType;

import java.util.Optional;

/**
 * The flooded triton cave. It is only built on a coast: the mouth of its siphon has to come out on the sea floor,
 * and the cave itself has to be buried under dry land.
 */
public class GrottoStructure extends Structure {
    public static final Codec<GrottoStructure> CODEC = createCodec(GrottoStructure::new);

    /* points of the template, see tools/triton_sea.py */
    private static final BlockPos MOUTH = new BlockPos(28, 26, 6);
    private static final BlockPos CAVE = new BlockPos(28, 0, 70);

    public GrottoStructure(Structure.Config config) {
        super(config);
    }

    @Override
    public Optional<StructurePosition> getStructurePosition(Context context) {
        ChunkPos chunk = context.chunkPos();
        int x = chunk.getCenterX(), z = chunk.getCenterZ();
        int land = floor(context, x, z);
        if (land < 63) return Optional.empty();
        BlockRotation[] rotations = BlockRotation.values();
        int first = Math.floorMod(chunk.x * 31 + chunk.z, rotations.length);
        for (int i = 0; i < rotations.length; i++) {
            BlockRotation rotation = rotations[(first + i) % rotations.length];
            BlockPos cave = StructureTemplate.transformAround(CAVE, BlockMirror.NONE, rotation, BlockPos.ORIGIN);
            BlockPos mouth = StructureTemplate.transformAround(MOUTH, BlockMirror.NONE, rotation, BlockPos.ORIGIN);
            int originX = x - cave.getX(), originZ = z - cave.getZ();
            int seabed = floor(context, originX + mouth.getX(), originZ + mouth.getZ());
            if (seabed > 56 || seabed < 30) continue;
            int originY = seabed - MOUTH.getY();
            if (!covered(context, x, z, originY)) continue;
            BlockPos origin = new BlockPos(originX, originY, originZ);
            return Optional.of(new StructurePosition(new BlockPos(x, originY + 10, z),
                    collector -> collector.addPiece(new GrottoPiece(context.structureTemplateManager(), origin, rotation))));
        }
        return Optional.empty();
    }

    /** enough rock over the dome, also towards its edges */
    private static boolean covered(Context context, int x, int z, int originY) {
        if (floor(context, x, z) < originY + 37) return false;
        for (int[] side : new int[][]{{18, 0}, {-18, 0}, {0, 18}, {0, -18}}) {
            if (floor(context, x + side[0], z + side[1]) < originY + 32) return false;
        }
        return true;
    }

    private static int floor(Context context, int x, int z) {
        return context.chunkGenerator().getHeight(x, z, Heightmap.Type.OCEAN_FLOOR_WG, context.world(), context.noiseConfig());
    }

    @Override
    public StructureType<?> getType() {
        return ModStructures.GROTTO_TYPE;
    }
}
