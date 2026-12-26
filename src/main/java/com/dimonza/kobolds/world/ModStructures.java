package com.dimonza.kobolds.world;

import com.dimonza.kobolds.KoboldsDwarves;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.structure.StructurePieceType;
import net.minecraft.world.gen.structure.StructureType;

public final class ModStructures {
    public static final StructureType<GrottoStructure> GROTTO_TYPE =
            Registry.register(Registries.STRUCTURE_TYPE, KoboldsDwarves.id("grotto"), () -> GrottoStructure.CODEC);
    public static final StructurePieceType GROTTO_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("grotto"), (StructurePieceType.ManagerAware) GrottoPiece::new);

    public static void register() {
    }
}
