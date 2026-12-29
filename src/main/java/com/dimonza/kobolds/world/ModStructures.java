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

    public static final StructureType<BuriedStructure> BURIED_TYPE =
            Registry.register(Registries.STRUCTURE_TYPE, KoboldsDwarves.id("buried"), () -> BuriedStructure.CODEC);
    public static final StructurePieceType BURIED_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("buried"), (StructurePieceType.ManagerAware) BuriedPiece::new);
    public static final StructureType<HobbitStructure> HOBBIT_TYPE =
            Registry.register(Registries.STRUCTURE_TYPE, KoboldsDwarves.id("hobbit_village"), () -> HobbitStructure.CODEC);
    public static final StructurePieceType HOBBIT_HOUSE_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("hobbit_house"), (StructurePieceType.ManagerAware) HobbitHousePiece::new);
    public static final StructurePieceType TUNNEL_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("hobbit_tunnel"), (StructurePieceType) (context, nbt) -> new TunnelPiece(nbt));

    public static final StructurePieceType LANDSCAPE_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("hobbit_land"), (StructurePieceType) (context, nbt) -> new LandscapePiece(nbt));
    public static final StructurePieceType PATH_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("hobbit_path"), (StructurePieceType) (context, nbt) -> new PathPiece(nbt));

    public static final StructureType<ElfStructure> ELF_TYPE =
            Registry.register(Registries.STRUCTURE_TYPE, KoboldsDwarves.id("elf_village"), () -> ElfStructure.CODEC);
    public static final StructurePieceType ELF_TREE_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("elf_tree"), (StructurePieceType.ManagerAware) ElfTreePiece::new);
    public static final StructurePieceType ELF_CLEARING_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("elf_clearing"), (StructurePieceType) (context, nbt) -> new ElfClearingPiece(nbt));
    public static final StructurePieceType BRIDGE_PIECE =
            Registry.register(Registries.STRUCTURE_PIECE, KoboldsDwarves.id("elf_bridge"), (StructurePieceType) (context, nbt) -> new BridgePiece(nbt));

    public static void register() {
    }
}
