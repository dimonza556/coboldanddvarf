package com.dimonza.kobolds.world;

import com.mojang.serialization.Codec;
import net.minecraft.structure.StructureTemplate;
import net.minecraft.util.BlockMirror;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.math.BlockBox;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.Heightmap;
import net.minecraft.world.gen.structure.Structure;
import net.minecraft.world.gen.structure.StructureType;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * A hobbit hamlet in hills and low mountains. Each house is placed on its own, with its door looking downhill,
 * and the crawl tunnels are dug between them afterwards.
 */
public class HobbitStructure extends Structure {
    public static final Codec<HobbitStructure> CODEC = createCodec(HobbitStructure::new);

    /* the front of the template looks towards +z; {rotation, x and z of the way out} */
    private static final BlockRotation[] TURNS = {BlockRotation.NONE, BlockRotation.CLOCKWISE_90,
            BlockRotation.CLOCKWISE_180, BlockRotation.COUNTERCLOCKWISE_90};
    private static final int[][] OUT = {{0, 1}, {-1, 0}, {0, -1}, {1, 0}};

    public HobbitStructure(Structure.Config config) {
        super(config);
    }

    @Override
    public Optional<StructurePosition> getStructurePosition(Context context) {
        ChunkPos chunk = context.chunkPos();
        int x = chunk.getCenterX(), z = chunk.getCenterZ();
        int middle = surface(context, x, z);
        if (middle <= 64 || middle > 160) return Optional.empty();
        int low = middle, high = middle;
        for (int dx = -24; dx <= 24; dx += 24) {
            for (int dz = -24; dz <= 24; dz += 24) {
                int h = surface(context, x + dx, z + dz);
                low = Math.min(low, h);
                high = Math.max(high, h);
            }
        }
        if (high - low < 4 || high - low > 44) return Optional.empty();     // hills, but not cliffs

        Random random = context.random();
        List<HobbitHousePiece> houses = new ArrayList<>();
        for (int attempt = 0; attempt < 90 && houses.size() < 6; attempt++) {
            int px = x + random.nextInt(61) - 30, pz = z + random.nextInt(61) - 30;
            int ground = surface(context, px, pz);
            if (ground <= 64) continue;
            int best = -1, slope = Integer.MIN_VALUE;
            for (int i = 0; i < OUT.length; i++) {
                int rise = surface(context, px - OUT[i][0] * 6, pz - OUT[i][1] * 6) - surface(context, px + OUT[i][0] * 6, pz + OUT[i][1] * 6);
                if (rise > slope) {
                    slope = rise;
                    best = i;
                }
            }
            if (slope < (attempt < 55 ? 2 : 0) || slope > 12) continue;
            if (Math.abs(surface(context, px + OUT[best][0] * 3, pz + OUT[best][1] * 3) - ground) > 3) continue;
            BlockRotation rotation = TURNS[best];
            BlockPos step = StructureTemplate.transformAround(HobbitHousePiece.DOORSTEP, BlockMirror.NONE, rotation, BlockPos.ORIGIN);
            BlockPos origin = new BlockPos(px, ground - 1, pz).subtract(step);
            HobbitHousePiece house = new HobbitHousePiece(context.structureTemplateManager(), houses.size() % 4, origin, rotation);
            BlockBox box = house.getBoundingBox();
            if (houses.stream().anyMatch(other -> other.getBoundingBox().intersectsXZ(box.getMinX() - 2, box.getMinZ() - 2, box.getMaxX() + 2, box.getMaxZ() + 2))) continue;
            houses.add(house);
        }
        if (houses.size() < 3) return Optional.empty();
        List<BlockPos> trapdoors = houses.stream().map(h -> h.toWorld(HobbitHousePiece.TRAPDOOR)).toList();
        return Optional.of(new StructurePosition(new BlockPos(x, middle, z), collector -> {
            houses.forEach(collector::addPiece);
            collector.addPiece(TunnelPiece.between(trapdoors));
        }));
    }

    private static int surface(Context context, int x, int z) {
        return context.chunkGenerator().getHeight(x, z, Heightmap.Type.WORLD_SURFACE_WG, context.world(), context.noiseConfig());
    }

    @Override
    public StructureType<?> getType() {
        return ModStructures.HOBBIT_TYPE;
    }
}
