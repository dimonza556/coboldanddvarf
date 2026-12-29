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
 * A village in the crowns of a forest: the keeper's great tree in the middle, the others in a ring round it, each
 * placed on its own ground, joined by bridges; an archery range and mossy paths below.
 */
public class ElfStructure extends Structure {
    public static final Codec<ElfStructure> CODEC = createCodec(ElfStructure::new);
    /* the outer trees and the height of their platforms, as in tools/elves.py */
    private static final String[] TREES = {"elf_song", "elf_tree_archer", "elf_tree_garden", "elf_tree_workshop"};
    private static final int[] HEIGHTS = {11, 11, 10, 12};
    private static final int ELDER_HEIGHT = 12;
    private static final int YARD = 21;                  // half the side of the glade round the elder tree

    public ElfStructure(Structure.Config config) {
        super(config);
    }

    @Override
    public Optional<StructurePosition> getStructurePosition(Context context) {
        ChunkPos chunk = context.chunkPos();
        int x = chunk.getCenterX(), z = chunk.getCenterZ();
        int middle = surface(context, x, z);
        if (middle <= 64 || middle > 130) return Optional.empty();
        int low = middle, high = middle;
        for (int dx = -34; dx <= 34; dx += 34) {
            for (int dz = -34; dz <= 34; dz += 34) {
                int h = surface(context, x + dx, z + dz);
                low = Math.min(low, h);
                high = Math.max(high, h);
            }
        }
        if (low <= 63 || high - low > 12) return Optional.empty();       // dry and fairly level

        Random random = context.random();
        List<ElfTreePiece> trees = new ArrayList<>();
        List<BlockPos> decks = new ArrayList<>(), trunks = new ArrayList<>(), gates = new ArrayList<>();
        BlockRotation turned = BlockRotation.random(random);
        BlockPos elder = tree(context, "elf_tree_elder", x, middle, z, turned, trees);
        decks.add(elder.up(ELDER_HEIGHT));
        trunks.add(elder);

        // the bridges must not run into the two pod houses, which hang at 348 and 196 degrees of the template
        double start = Math.toRadians(turned.ordinal() * 90 + 15 + random.nextInt(11));
        List<LandscapePiece.Plot> plots = new ArrayList<>();
        plots.add(new LandscapePiece.Plot(middle - 1, new BlockBox(x - YARD, middle - 1, z - YARD, x + YARD, middle - 1, z + YARD), null));
        int kind = 0;
        for (int slot = 0; slot < 5; slot++) {
            double angle = start + slot * Math.PI * 2 / 5;
            int radius = 33 + random.nextInt(3);
            int px = x + (int) Math.round(Math.cos(angle) * radius), pz = z + (int) Math.round(Math.sin(angle) * radius);
            int ground = surface(context, px, pz);
            if (ground <= 63 || Math.abs(ground - middle) > 3) continue;
            if (slot == 2) {                                              // the archery range, on the ground
                int floor = ground - 1;
                BlockPos corner = new BlockPos(px - 4, floor, pz - 11);
                trees.add(new ElfTreePiece(context.structureTemplateManager(), "elf_range", corner, BlockRotation.NONE));
                plots.add(new LandscapePiece.Plot(floor, new BlockBox(px - 4, floor, pz - 11, px + 4, floor, pz + 11), null));
                continue;
            }
            BlockPos base = tree(context, TREES[kind], px, ground, pz, BlockRotation.random(random), trees);
            decks.add(base.up(HEIGHTS[kind]));
            trunks.add(base);
            gates.add(new BlockPos(px - (int) Math.round(Math.cos(angle) * 6), 0, pz - (int) Math.round(Math.sin(angle) * 6)));
            kind++;
        }
        if (decks.size() < 4) return Optional.empty();

        List<BridgePiece> bridges = new ArrayList<>();
        for (int i = 1; i < decks.size(); i++) {
            bridges.add(new BridgePiece(decks.get(0), decks.get(i), BridgePiece.ELDER_RIM));
            BlockPos next = decks.get(i % (decks.size() - 1) + 1);
            double flat = Math.hypot(next.getX() - decks.get(i).getX(), next.getZ() - decks.get(i).getZ());
            if (flat <= 44 && Math.abs(next.getY() - decks.get(i).getY()) <= (flat - 15) / 2) bridges.add(new BridgePiece(decks.get(i), next, BridgePiece.RIM));
        }
        ElfClearingPiece clearing = ElfClearingPiece.around(trunks);
        BlockPos centre = new BlockPos(x, middle - 1, z);
        PathPiece paths = PathPiece.between(gates, centre, List.of(), new BlockBox(x - 7, middle, z - 7, x + 7, middle, z + 7), random);
        LandscapePiece land = LandscapePiece.of(plots);
        return Optional.of(new StructurePosition(new BlockPos(x, middle, z), collector -> {
            collector.addPiece(clearing);
            collector.addPiece(land);
            collector.addPiece(paths);
            trees.forEach(collector::addPiece);
            bridges.forEach(collector::addPiece);
        }));
    }

    /** places a tree template with its trunk on the given spot, turned at random; returns the foot of the trunk */
    private static BlockPos tree(Context context, String name, int x, int ground, int z, BlockRotation rotation,
                                 List<ElfTreePiece> out) {
        BlockPos base = new BlockPos(x, ground, z);
        BlockPos trunk = StructureTemplate.transformAround(new BlockPos(ElfTreePiece.trunk(name), 0, ElfTreePiece.trunk(name)),
                BlockMirror.NONE, rotation, BlockPos.ORIGIN);
        out.add(new ElfTreePiece(context.structureTemplateManager(), name, base.subtract(trunk), rotation));
        return base;
    }

    private static int surface(Context context, int x, int z) {
        return context.chunkGenerator().getHeight(x, z, Heightmap.Type.WORLD_SURFACE_WG, context.world(), context.noiseConfig());
    }

    @Override
    public StructureType<?> getType() {
        return ModStructures.ELF_TYPE;
    }
}
