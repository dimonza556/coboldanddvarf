package com.dimonza.kobolds.shroom;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.entity.DwarfEntity;
import com.dimonza.kobolds.entity.ElfEntity;
import com.dimonza.kobolds.entity.FolkEntity;
import com.dimonza.kobolds.entity.HobbitEntity;
import com.dimonza.kobolds.entity.TritonEntity;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtElement;
import net.minecraft.nbt.NbtList;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.structure.StructurePlacementData;
import net.minecraft.structure.StructureTemplate;
import net.minecraft.text.Text;
import net.minecraft.util.BlockMirror;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Direction;
import net.minecraft.world.PersistentState;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

/**
 * The mushroom ways. A great toadstool with a door grows beside every village whose people are a player's
 * friends; stepping inside one, the player picks which of the others to come out of.
 */
public final class Gates {
    public static final Identifier OPEN = KoboldsDwarves.id("gate_open");
    public static final Identifier TRAVEL = KoboldsDwarves.id("gate_travel");
    /** friendship the people of a village must have, on average, before the toadstool grows */
    public static final int NEEDED = 20;
    /** the block of the template that the traveller stands on */
    private static final BlockPos CENTRE = new BlockPos(3, 0, 3);

    /** when each player was last standing on a gate, so the list only opens when they walk in */
    private static final Map<UUID, Long> STANDING = new java.util.HashMap<>();

    public static void register() {
        ServerTickEvents.END_SERVER_TICK.register(Gates::tick);
        ServerPlayNetworking.registerGlobalReceiver(TRAVEL, (server, player, handler, buf, sender) -> {
            BlockPos to = buf.readBlockPos();
            server.execute(() -> travel(player, to));
        });
    }

    // ------------------------------------------------------------------ what is remembered

    public static final class State extends PersistentState {
        private final Map<Long, String> gates = new LinkedHashMap<>();
        private final Map<UUID, Set<Long>> known = new java.util.HashMap<>();
        private final Set<UUID> sprouted = new java.util.HashSet<>();

        static State read(NbtCompound nbt) {
            State state = new State();
            NbtList list = nbt.getList("Gates", NbtElement.COMPOUND_TYPE);
            for (int i = 0; i < list.size(); i++) state.gates.put(list.getCompound(i).getLong("Pos"), list.getCompound(i).getString("Kind"));
            NbtCompound known = nbt.getCompound("Known");
            for (String key : known.getKeys()) {
                Set<Long> set = new LinkedHashSet<>();
                for (long pos : known.getLongArray(key)) set.add(pos);
                state.known.put(UUID.fromString(key), set);
            }
            for (String key : nbt.getCompound("Sprouted").getKeys()) state.sprouted.add(UUID.fromString(key));
            return state;
        }

        @Override
        public NbtCompound writeNbt(NbtCompound nbt) {
            NbtList list = new NbtList();
            gates.forEach((pos, kind) -> {
                NbtCompound gate = new NbtCompound();
                gate.putLong("Pos", pos);
                gate.putString("Kind", kind);
                list.add(gate);
            });
            nbt.put("Gates", list);
            NbtCompound players = new NbtCompound();
            known.forEach((id, set) -> players.putLongArray(id.toString(), set.stream().mapToLong(Long::longValue).toArray()));
            nbt.put("Known", players);
            NbtCompound given = new NbtCompound();
            sprouted.forEach(id -> given.putBoolean(id.toString(), true));
            nbt.put("Sprouted", given);
            return nbt;
        }

        /** true the first time it is asked about a player */
        public boolean claimSprout(UUID player) {
            boolean first = sprouted.add(player);
            if (first) markDirty();
            return first;
        }
    }

    public static State state(MinecraftServer server) {
        return server.getOverworld().getPersistentStateManager().getOrCreate(State::read, State::new, "kobolds_dwarves_gates");
    }

    private static void learn(ServerPlayerEntity player, BlockPos gate) {
        State state = state(player.getServer());
        if (state.known.computeIfAbsent(player.getUuid(), id -> new LinkedHashSet<>()).add(gate.asLong())) state.markDirty();
    }

    private static void record(MinecraftServer server, BlockPos gate, String kind) {
        State state = state(server);
        if (!kind.equals(state.gates.get(gate.asLong()))) {
            state.gates.put(gate.asLong(), kind);
            state.markDirty();
        }
    }

    // ------------------------------------------------------------------ friends make it grow

    private static void tick(MinecraftServer server) {
        if (server.getTicks() % 100 != 0) return;
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            if (!player.isSpectator() && player.getServerWorld() == server.getOverworld()) befriendedVillage(player);
        }
    }

    private static void befriendedVillage(ServerPlayerEntity player) {
        ServerWorld world = player.getServerWorld();
        List<FolkEntity> folk = world.getEntitiesByClass(FolkEntity.class, new Box(player.getBlockPos()).expand(32, 20, 32),
                f -> f.isAlive() && !f.isBaby() && f.companionOf() == null);
        if (folk.size() < 3) return;
        double friendship = 0, x = 0, y = 0, z = 0;
        for (FolkEntity f : folk) {
            friendship += f.friendshipWith(player);
            x += f.getX();
            y += f.getY();
            z += f.getZ();
        }
        if (friendship / folk.size() < NEEDED) return;
        BlockPos centre = BlockPos.ofFloored(x / folk.size(), y / folk.size(), z / folk.size());
        State state = state(player.getServer());
        for (long packed : new ArrayList<>(state.gates.keySet())) {
            BlockPos gate = BlockPos.fromLong(packed);
            if (gate.isWithinDistance(centre, 72)) {                   // this village already has one: show the way
                Set<Long> mine = state.known.get(player.getUuid());
                if (mine == null || !mine.contains(packed)) {
                    learn(player, gate);
                    player.sendMessage(Text.translatable("message.kobolds_dwarves.gate_known"), false);
                }
                return;
            }
        }
        BlockPos gate = existing(world, centre);                       // a swamp village is built with one
        boolean grown = gate == null;
        if (grown) gate = grow(world, centre);
        if (gate == null) return;
        record(world.getServer(), gate, kindOf(folk));
        learn(player, gate);
        player.sendMessage(Text.translatable("message.kobolds_dwarves." + (grown ? "gate_grown" : "gate_known")), false);
        if (grown) world.playSound(null, gate, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundCategory.BLOCKS, 0.8f, 1.2f);
    }

    private static BlockPos existing(ServerWorld world, BlockPos centre) {
        for (BlockPos p : BlockPos.iterate(centre.add(-40, -8, -40), centre.add(40, 8, 40))) {
            if (world.isChunkLoaded(p.getX() >> 4, p.getZ() >> 4) && world.getBlockState(p).isOf(Shrooms.GATE_FLOOR)) return p.toImmutable();
        }
        return null;
    }

    private static String kindOf(List<? extends FolkEntity> folk) {
        Map<String, Integer> count = new java.util.HashMap<>();
        for (FolkEntity f : folk) {
            String kind = f instanceof ShroomEntity ? "shroom" : f instanceof DwarfEntity ? "dwarf" : f instanceof ElfEntity ? "elf"
                    : f instanceof HobbitEntity ? "hobbit" : f instanceof TritonEntity ? "triton" : "wild";
            count.merge(kind, 1, Integer::sum);
        }
        return count.entrySet().stream().max(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse("wild");
    }

    /** finds room near the village and grows a gate there; returns the block to stand on, or null if there is no room */
    public static BlockPos grow(ServerWorld world, BlockPos centre) {
        Optional<StructureTemplate> template = world.getStructureTemplateManager().getTemplate(KoboldsDwarves.id("shroom_gate"));
        if (template.isEmpty()) return null;
        for (int radius = 6; radius <= 34; radius += 4) {
            for (int step = 0; step < 16; step++) {
                double angle = step * Math.PI / 8;
                int x = centre.getX() + (int) Math.round(Math.cos(angle) * radius);
                int z = centre.getZ() + (int) Math.round(Math.sin(angle) * radius);
                for (int off = 0; off <= 20; off++) {
                    int y = centre.getY() - 1 + (off % 2 == 0 ? off / 2 : -(off + 1) / 2);
                    BlockPos floor = new BlockPos(x, y, z);
                    if (!fits(world, floor)) continue;
                    place(world, template.get(), floor, centre);
                    return floor;
                }
            }
        }
        return null;
    }

    /** firm ground under the middle, and nothing above but air, plants and plain rock that can be cleared */
    private static boolean fits(ServerWorld world, BlockPos floor) {
        if (!world.isChunkLoaded(floor.getX() >> 4, floor.getZ() >> 4)) return false;
        if (!world.getBlockState(floor).isSolidBlock(world, floor) || !world.getBlockState(floor.up()).isReplaceable()) return false;
        int solid = 0, open = 0, total = 0;
        BlockPos.Mutable at = new BlockPos.Mutable();
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                at.set(floor.getX() + dx, floor.getY(), floor.getZ() + dz);
                if (!world.isChunkLoaded(at.getX() >> 4, at.getZ() >> 4)) return false;
                if (world.getBlockState(at).isSolidBlock(world, at)) solid++;
                for (int dy = 1; dy <= 6; dy++) {
                    at.set(floor.getX() + dx, floor.getY() + dy, floor.getZ() + dz);
                    BlockState state = world.getBlockState(at);
                    if (!state.getFluidState().isEmpty()) return false;
                    total++;
                    if (state.isAir() || state.isReplaceable()) open++;
                    else if (!(state.isIn(BlockTags.BASE_STONE_OVERWORLD) || state.isIn(BlockTags.DIRT) || state.isIn(BlockTags.LEAVES)
                            || state.isOf(Blocks.SNOW_BLOCK))) return false;
                }
            }
        }
        return solid >= 30 && open * 10 >= total * 6;
    }

    private static void place(ServerWorld world, StructureTemplate template, BlockPos floor, BlockPos village) {
        int dx = village.getX() - floor.getX(), dz = village.getZ() - floor.getZ();
        // the door of the template looks towards -z
        BlockRotation rotation = Math.abs(dz) >= Math.abs(dx) ? (dz <= 0 ? BlockRotation.NONE : BlockRotation.CLOCKWISE_180)
                : (dx > 0 ? BlockRotation.CLOCKWISE_90 : BlockRotation.COUNTERCLOCKWISE_90);
        BlockPos origin = floor.subtract(StructureTemplate.transformAround(CENTRE, BlockMirror.NONE, rotation, BlockPos.ORIGIN));
        template.place(world, origin, origin, new StructurePlacementData().setRotation(rotation), world.getRandom(), 2);
        world.spawnParticles(ParticleTypes.HAPPY_VILLAGER, floor.getX() + 0.5, floor.getY() + 3, floor.getZ() + 0.5, 80, 2.5, 2.5, 2.5, 0);
    }

    // ------------------------------------------------------------------ going through

    /** called every tick while a player stands on the floor of a gate */
    public static void standingOn(ServerPlayerEntity player, BlockPos gate) {
        long now = player.getWorld().getTime();
        Long last = STANDING.put(player.getUuid(), now);
        if (last == null || now - last > 40 || now < last) open(player, gate);
    }

    public static void open(ServerPlayerEntity player, BlockPos gate) {
        if (player.getServerWorld() != player.getServer().getOverworld()) return;
        STANDING.put(player.getUuid(), player.getWorld().getTime());
        State state = state(player.getServer());
        if (!state.gates.containsKey(gate.asLong())) {
            List<FolkEntity> folk = player.getServerWorld().getEntitiesByClass(FolkEntity.class, new Box(gate).expand(32, 20, 32), f -> f.isAlive());
            record(player.getServer(), gate, folk.isEmpty() ? "wild" : kindOf(folk));
        }
        learn(player, gate);
        List<BlockPos> others = new ArrayList<>();
        for (long packed : state.known.getOrDefault(player.getUuid(), Set.of())) {
            if (packed != gate.asLong() && state.gates.containsKey(packed)) others.add(BlockPos.fromLong(packed));
        }
        PacketByteBuf buf = PacketByteBufs.create();
        buf.writeVarInt(Math.min(others.size(), 64));
        for (BlockPos pos : others.subList(0, Math.min(others.size(), 64))) {
            buf.writeBlockPos(pos);
            buf.writeString(state.gates.get(pos.asLong()));
        }
        ServerPlayNetworking.send(player, OPEN, buf);
    }

    public static void travel(ServerPlayerEntity player, BlockPos to) {
        ServerWorld world = player.getServerWorld();
        if (world != player.getServer().getOverworld() || player.isSpectator()) return;
        State state = state(player.getServer());
        Set<Long> mine = state.known.getOrDefault(player.getUuid(), Set.of());
        Long stood = STANDING.get(player.getUuid());
        // only from inside a gate, and only to one the player has found
        if (!mine.contains(to.asLong()) || stood == null || world.getTime() - stood > 20 * 60 || !insideGate(player)) return;
        world.getChunk(to);
        if (!world.getBlockState(to).isOf(Shrooms.GATE_FLOOR)) {
            state.gates.remove(to.asLong());
            state.markDirty();
            player.sendMessage(Text.translatable("message.kobolds_dwarves.gate_gone"), true);
            return;
        }
        world.spawnParticles(ParticleTypes.PORTAL, player.getX(), player.getY() + 1, player.getZ(), 60, 0.4, 0.8, 0.4, 0.3);
        STANDING.put(player.getUuid(), world.getTime());
        player.stopRiding();
        player.teleport(world, to.getX() + 0.5, to.getY() + 1, to.getZ() + 0.5, doorYaw(world, to), 0);
        world.playSound(null, to, SoundEvents.BLOCK_PORTAL_TRAVEL, SoundCategory.BLOCKS, 0.25f, 1.6f);
        world.spawnParticles(ParticleTypes.HAPPY_VILLAGER, to.getX() + 0.5, to.getY() + 2, to.getZ() + 0.5, 30, 0.8, 0.8, 0.8, 0);
    }

    private static boolean insideGate(ServerPlayerEntity player) {
        for (BlockPos p : BlockPos.iterate(player.getBlockPos().add(-1, -2, -1), player.getBlockPos().add(1, 0, 1))) {
            if (player.getWorld().getBlockState(p).isOf(Shrooms.GATE_FLOOR)) return true;
        }
        return false;
    }

    /** turn whoever comes out to look at the door */
    private static float doorYaw(ServerWorld world, BlockPos gate) {
        for (Direction side : Direction.Type.HORIZONTAL) {
            if (world.getBlockState(gate.offset(side, 2).up()).isIn(BlockTags.DOORS)) return side.asRotation();
        }
        return 0;
    }
}
