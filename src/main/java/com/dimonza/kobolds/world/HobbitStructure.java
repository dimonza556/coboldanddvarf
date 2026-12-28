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
        if (high - low < 3 || high - low > 40) return Optional.empty();     // hills, but not cliffs

        // the green goes to the flattest dry spot near the middle
        int cx = 0, cz = 0, floor = 0, rough = Integer.MAX_VALUE;
        for (int dx = -16; dx <= 16; dx += 8) {
            for (int dz = -16; dz <= 16; dz += 8) {
                int h = surface(context, x + dx, z + dz);
                if (h <= 65) continue;
                int uneven = 0;
                for (int ex = -8; ex <= 8; ex += 8) {
                    for (int ez = -8; ez <= 8; ez += 8) uneven += Math.abs(surface(context, x + dx + ex, z + dz + ez) - h);
                }
                if (uneven < rough) {
                    rough = uneven;
                    cx = x + dx;
                    cz = z + dz;
                    floor = h - 1;
                }
            }
        }
        if (rough > 45) return Optional.empty();
        BlockPos centre = new BlockPos(cx, floor, cz);
        HobbitHousePiece green = HobbitHousePiece.green(context.structureTemplateManager(), new BlockPos(cx - 10, floor - 1, cz - 10));
        BlockBox greenBox = new BlockBox(cx - 10, floor, cz - 10, cx + 10, floor, cz + 10);

        Random random = context.random();
        List<HobbitHousePiece> houses = new ArrayList<>();
        List<LandscapePiece> land = new ArrayList<>();
        List<BlockBox> taken = new ArrayList<>();
        List<BlockPos> gates = new ArrayList<>();
        land.add(new LandscapePiece(floor, greenBox, null));
        double start = random.nextDouble() * Math.PI * 2;
        for (int attempt = 0; attempt < 120 && houses.size() < 6; attempt++) {
            double angle = start + attempt * 2.4 + random.nextDouble() * 0.5;       // spread all the way round
            int radius = 19 + random.nextInt(attempt < 60 ? 10 : 16);
            int px = cx + (int) Math.round(Math.cos(angle) * radius), pz = cz + (int) Math.round(Math.sin(angle) * radius);
            // the door looks towards the green
            int out = Math.abs(cx - px) > Math.abs(cz - pz) ? (cx > px ? 3 : 1) : (cz > pz ? 0 : 2);
            int ground = surface(context, px, pz) - 1;
            if (ground < 64 || ground - floor < -3 || ground - floor > (attempt < 60 ? 6 : 9)) continue;
            int rise = surface(context, px - OUT[out][0] * 7, pz - OUT[out][1] * 7) - ground - 1;
            if (rise < (attempt < 60 ? -1 : -4) || rise > 14) continue;
            BlockRotation rotation = TURNS[out];
            BlockPos step = StructureTemplate.transformAround(HobbitHousePiece.DOORSTEP, BlockMirror.NONE, rotation, BlockPos.ORIGIN);
            BlockPos origin = new BlockPos(px, ground, pz).subtract(step);
            HobbitHousePiece house = new HobbitHousePiece(context.structureTemplateManager(), houses.size() % 4, origin, rotation);
            BlockBox box = house.getBoundingBox();
            if (box.intersectsXZ(cx - 11, cz - 11, cx + 11, cz + 11)) continue;
            if (taken.stream().anyMatch(other -> other.intersectsXZ(box.getMinX() - 3, box.getMinZ() - 3, box.getMaxX() + 3, box.getMaxZ() + 3))) continue;
            houses.add(house);
            taken.add(box);
            land.add(new LandscapePiece(ground, area(house, 0, 10, 12, 14), area(house, 0, 0, 12, 9)));
            gates.add(house.toWorld(new BlockPos(6, 1, 15)));
        }
        if (houses.size() < 3) return Optional.empty();
        // every plot: the green, then each garden and the house behind it
        List<BlockBox> plots = new ArrayList<>(taken);
        plots.add(greenBox);
        land.forEach(piece -> piece.spare(plots));
        List<BlockPos> trapdoors = houses.stream().map(h -> h.toWorld(HobbitHousePiece.TRAPDOOR)).toList();
        PathPiece paths = PathPiece.between(gates, centre, taken, greenBox, random);
        return Optional.of(new StructurePosition(new BlockPos(x, middle, z), collector -> {
            land.forEach(collector::addPiece);              // the land first, the houses on it
            houses.forEach(collector::addPiece);
            collector.addPiece(green);
            collector.addPiece(paths);
            collector.addPiece(TunnelPiece.between(trapdoors));
        }));
    }

    /** a rectangle of the house template as it lies in the world */
    private static BlockBox area(HobbitHousePiece house, int x0, int z0, int x1, int z1) {
        return BlockBox.create(house.toWorld(new BlockPos(x0, 1, z0)), house.toWorld(new BlockPos(x1, 1, z1)));
    }

    private static int surface(Context context, int x, int z) {
        return context.chunkGenerator().getHeight(x, z, Heightmap.Type.WORLD_SURFACE_WG, context.world(), context.noiseConfig());
    }

    @Override
    public StructureType<?> getType() {
        return ModStructures.HOBBIT_TYPE;
    }
}
