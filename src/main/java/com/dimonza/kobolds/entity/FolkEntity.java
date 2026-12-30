package com.dimonza.kobolds.entity;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.village.VillageLife;
import net.minecraft.block.BlockState;
import net.minecraft.block.ShapeContext;
import net.minecraft.state.property.Properties;
import net.minecraft.util.math.Box;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.Goal;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.passive.MerchantEntity;
import net.minecraft.entity.passive.PassiveEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.math.BlockPos;
import net.minecraft.village.TradeOffer;
import net.minecraft.world.World;
import software.bernie.geckolib.animatable.GeoEntity;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Everything that makes dwarves and tritons feel alive: they talk, remember who was kind to them, keep a daily
 * routine, gossip, celebrate, follow friends on adventures and patch up their village after explosions.
 */
public abstract class FolkEntity extends MerchantEntity implements GeoEntity, Speaker {
    public static final int POSE_NONE = 0, POSE_SIT = 1, POSE_DANCE = 2, POSE_SMOKE = 3, POSE_SING = 4, POSE_SHOOT = 5, POSE_HIDE = 6;
    private static final TrackedData<String> SPEECH = DataTracker.registerData(FolkEntity.class, TrackedDataHandlerRegistry.STRING);
    private static final TrackedData<Integer> ACTIVITY = DataTracker.registerData(FolkEntity.class, TrackedDataHandlerRegistry.INTEGER);
    private static final int FRIEND = 30;

    /** when the tune was last started at a bell, so that a whole crowd does not start it at once */
    private static final Map<BlockPos, Long> MUSIC = new HashMap<>();

    private final Map<UUID, Integer> friendship = new HashMap<>();
    private final Map<UUID, Long> giftTaken = new HashMap<>();
    private final Map<UUID, Long> giftGiven = new HashMap<>();
    private final java.util.ArrayDeque<long[]> repairs = new java.util.ArrayDeque<>();   // {packed position, state id}
    private BlockPos home, bell, work;
    private UUID companionOf;
    private int speechTicks, greetCooldown, chatCooldown = 200, replyDelay, replyLine, commentCooldown = 300, searchCooldown;
    private FolkEntity chatPartner;

    protected FolkEntity(EntityType<? extends FolkEntity> type, World world) {
        super(type, world);
    }

    /** "dwarf" or "triton": which set of lines they speak */
    protected abstract String voice();

    protected abstract boolean likes(ItemStack stack);

    protected abstract ItemStack presentFor(PlayerEntity friend);

    protected abstract boolean isWorkplace(net.minecraft.block.BlockState state);

    protected abstract void workSwing();

    protected abstract void greetGesture();

    // ------------------------------------------------------------------ state

    @Override
    protected void initDataTracker() {
        super.initDataTracker();
        dataTracker.startTracking(SPEECH, "");
        dataTracker.startTracking(ACTIVITY, POSE_NONE);
    }

    @Override
    public String speech() {
        return dataTracker.get(SPEECH);
    }

    public int activity() {
        return dataTracker.get(ACTIVITY);
    }

    public void say(String group) {
        say(group, random.nextInt(4));
    }

    public void say(String group, int line) {
        dataTracker.set(SPEECH, "speech.kobolds_dwarves." + group + "." + line);
        speechTicks = 70;
    }

    /** POSE_SIT and friends; the routine overrides it again on the next check */
    public void pose(int activity) {
        dataTracker.set(ACTIVITY, activity);
    }

    public UUID companionOf() {
        return companionOf;
    }

    /** while this is true the resident neither talks, walks nor works */
    protected boolean dormant() {
        return false;
    }

    protected void hush() {
        dataTracker.set(SPEECH, "");
        speechTicks = 0;
        replyDelay = 0;
        chatPartner = null;
    }

    /** ties somebody to a player from the start, as with a sporeling planted by a friend */
    public void settleWith(PlayerEntity player) {
        befriend(player, 60);
        home = getBlockPos();
    }

    public int friendshipWith(PlayerEntity player) {
        return friendship.getOrDefault(player.getUuid(), 0);
    }

    public void befriend(PlayerEntity player, int points) {
        friendship.put(player.getUuid(), Math.max(-50, Math.min(100, friendshipWith(player) + points)));
    }

    private int level(PlayerEntity player) {
        int points = friendshipWith(player);
        return points >= 60 ? 3 : points >= FRIEND ? 2 : points >= 10 ? 1 : 0;
    }

    private long day() {
        return getWorld().getTimeOfDay() / 24000L;
    }

    private int hour() {
        return (int) (getWorld().getTimeOfDay() % 24000L);
    }

    private boolean isEvening() {
        return hour() >= 11500 && hour() < 15000;
    }

    private boolean isNight() {
        return hour() >= 15000 && hour() < 23000;
    }

    public boolean isFestival() {
        return bell != null && isEvening() && day() % 3 == 2;
    }

    private boolean busy() {
        return getTarget() != null || hasCustomer();
    }

    // ------------------------------------------------------------------ talking to the player

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (!isAlive() || hasCustomer() || getTarget() == player) return super.interactMob(player, hand);
        if (hand != Hand.MAIN_HAND) return ActionResult.PASS;
        if (getWorld().isClient) return ActionResult.success(true);
        ItemStack held = player.getStackInHand(hand);
        if (isBaby()) {
            say("child.greet");
            hearts(2);
        } else if (player.isSneaking() && held.isEmpty()) {
            toggleCompanion(player);
        } else if (likes(held)) {
            takeGift(player, held);
        } else {
            trade(player);
        }
        return ActionResult.success(false);
    }

    private void trade(PlayerEntity player) {
        if (friendshipWith(player) <= -20) {
            say("angry");
            return;
        }
        if (getOffers().isEmpty()) return;
        for (TradeOffer offer : getOffers()) {
            offer.clearSpecialPrice();
            int off = (int) Math.floor(offer.getOriginalFirstBuyItem().getCount() * 0.1 * level(player));
            if (off > 0) offer.increaseSpecialPrice(-off);
        }
        player.sendMessage(Text.translatable("message.kobolds_dwarves.friendship",
                Text.translatable("friendship.kobolds_dwarves." + level(player)), friendshipWith(player)), true);
        setCustomer(player);
        sendOffers(player, getDisplayName(), 1);
    }

    private void takeGift(PlayerEntity player, ItemStack held) {
        if (giftTaken.getOrDefault(player.getUuid(), -1L) == day()) {
            say("gift.later");
            return;
        }
        giftTaken.put(player.getUuid(), day());
        if (!player.getAbilities().creativeMode) held.decrement(1);
        befriend(player, 8);
        say("gift.thanks");
        hearts(5);
        playSound(SoundEvents.ENTITY_PLAYER_LEVELUP, 0.3f, 1.6f);
    }

    private void toggleCompanion(PlayerEntity player) {
        if (player.getUuid().equals(companionOf)) {
            companionOf = null;
            home = getBlockPos();
            bell = work = null;
            say("follow.stop");
        } else if (companionOf == null && friendshipWith(player) >= FRIEND) {
            companionOf = player.getUuid();
            dataTracker.set(ACTIVITY, POSE_NONE);
            say("follow.start");
            hearts(3);
        } else {
            say("follow.need");
        }
    }

    private void hearts(int count) {
        if (getWorld() instanceof ServerWorld world) {
            world.spawnParticles(ParticleTypes.HEART, getX(), getBodyY(1.1), getZ(), count, 0.3, 0.2, 0.3, 0);
        }
    }

    @Override
    protected void afterUsing(TradeOffer offer) {
        if (getCustomer() != null) befriend(getCustomer(), 2);
        getWorld().spawnEntity(new net.minecraft.entity.ExperienceOrbEntity(getWorld(), getX(), getY() + 0.5, getZ(), 3 + random.nextInt(4)));
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (source.getAttacker() != null && source.getAttacker().getClass() == getClass()) return false;
        if (source.getAttacker() instanceof PlayerEntity player && !getWorld().isClient) {
            if (player.getUuid().equals(companionOf)) return false;      // no friendly fire on a companion
            befriend(player, -15);
            say("angry");
        }
        return super.damage(source, amount);
    }

    // ------------------------------------------------------------------ life

    @Override
    protected void mobTick() {
        super.mobTick();
        if (age % 100 == 0 && getHealth() < getMaxHealth()) heal(1);
        if (age % 24000 == 0 && offers != null) {
            for (TradeOffer offer : offers) offer.resetUses();
        }
        if (speechTicks > 0 && --speechTicks == 0) dataTracker.set(SPEECH, "");
        if (home == null) home = getBlockPos();
        if (dormant()) return;
        if (replyDelay > 0 && --replyDelay == 0) say(voice() + ".reply", replyLine);
        if (chatPartner != null) {
            if (speechTicks == 0 && replyDelay == 0 || !chatPartner.isAlive()) chatPartner = null;
            else getLookControl().lookAt(chatPartner, 30, 30);
        }
        if (companionOf != null) {
            accompany();
            return;
        }
        if (--searchCooldown <= 0) findPlaces();
        if (greetCooldown > 0) greetCooldown--;
        if (chatCooldown > 0) chatCooldown--;
        if (busy()) {
            dataTracker.set(ACTIVITY, POSE_NONE);
            return;
        }
        if (age % 10 == 0) {
            meetPlayer();
            chat();
            liveTheHour();
        }
        repair();
        if (age % 20 == 7 && !hasVehicle() && isInsideWall()) climbOut();
    }

    private void findPlaces() {
        searchCooldown = 1200;
        if (bell == null) {
            bell = BlockPos.findClosest(getBlockPos(), 32, 8, p -> getWorld().getBlockState(p).isOf(Blocks.BELL))
                    .map(BlockPos::toImmutable).orElse(null);
        }
        if (work == null) {
            work = BlockPos.findClosest(getBlockPos(), 20, 4, p -> isWorkplace(getWorld().getBlockState(p)))
                    .map(BlockPos::toImmutable).orElse(null);
        }
    }

    private void meetPlayer() {
        if (greetCooldown > 0 || isNight()) return;
        PlayerEntity player = getWorld().getClosestPlayer(this, 6);
        if (player == null || player.isSpectator() || !canSee(player)) return;
        greetCooldown = 20 * 40;
        getLookControl().lookAt(player, 30, 30);
        if (isBaby()) {
            say("child.greet");
            return;
        }
        greetGesture();
        int level = level(player);
        if (level >= 2 && giftGiven.getOrDefault(player.getUuid(), -1L) != day()) {
            giftGiven.put(player.getUuid(), day());
            say("gift.give");
            ItemStack present = presentFor(player);
            if (!player.giveItemStack(present)) player.dropItem(present, false);
            hearts(3);
        } else {
            say(voice() + (level >= 1 ? ".friend" : ".greet"));
        }
    }

    private void chat() {
        if (chatCooldown > 0 || chatPartner != null || speechTicks > 0 || isNight()) return;
        if (isBaby()) {
            chatCooldown = 200 + random.nextInt(300);
            say("child.play");
            List<FolkEntity> kids = getWorld().getEntitiesByClass(FolkEntity.class, getBoundingBox().expand(12), f -> f != this && f.isBaby());
            if (!kids.isEmpty()) getNavigation().startMovingTo(kids.get(random.nextInt(kids.size())), 1.3);
            return;
        }
        chatCooldown = 100;
        if (random.nextInt(4) != 0) return;
        List<FolkEntity> near = getWorld().getEntitiesByClass(FolkEntity.class, getBoundingBox().expand(5),
                f -> f != this && f.isAlive() && !f.isBaby() && !f.busy() && f.chatPartner == null && f.voice().equals(voice()));
        if (near.isEmpty()) return;
        FolkEntity other = near.get(random.nextInt(near.size()));
        int line = random.nextInt(4);
        chatPartner = other;
        other.chatPartner = this;
        say(voice() + ".chat", line);
        other.replyDelay = 50;
        other.replyLine = line;
        chatCooldown = other.chatCooldown = 600 + random.nextInt(600);
        getNavigation().stop();
        other.getNavigation().stop();
    }

    /** where they should be right now, or null to wander freely */
    private BlockPos duty() {
        if (isBaby()) return isNight() ? home : null;
        if (isNight()) return home;
        if (isEvening()) return bell;
        if (hour() < 8000) return work;
        return null;
    }

    private void liveTheHour() {
        BlockPos place = duty();
        boolean there = place != null && place.isWithinDistance(getBlockPos(), isEvening() ? 7 : 3.2)
                && (!isEvening() || getNavigation().isIdle());
        int pose = POSE_NONE;
        if (isFestival() && there) {
            pose = POSE_DANCE;
            getNavigation().stop();
            if (getWorld() instanceof ServerWorld world && random.nextInt(3) == 0) {
                world.spawnParticles(ParticleTypes.NOTE, getX(), getBodyY(1.2), getZ(), 1, 0.3, 0.1, 0.3, 1);
            }
            if (speechTicks == 0 && random.nextInt(60) == 0) say("festival");
        } else if (there && isEvening()) {
            pose = eveningPose();
            getNavigation().stop();
        } else if (there && isNight()) {
            pose = POSE_SIT;
            getNavigation().stop();
            if (speechTicks == 0 && random.nextInt(40) == 0) say("sleep");
        } else if (there && !isBaby() && random.nextInt(5) == 0) {
            getLookControl().lookAt(place.getX() + 0.5, place.getY() + 0.5, place.getZ() + 0.5);
            workSwing();
            workSound();
            if (speechTicks == 0 && random.nextInt(6) == 0) say(voice() + ".work");
        }
        dataTracker.set(ACTIVITY, pose);
        if (isEvening() && there) playTune();
    }

    private void playTune() {
        long now = getWorld().getTime();
        Long last = MUSIC.get(bell);
        if (last != null && now - last < 20 * 24 && now >= last) return;
        if (getWorld().getClosestPlayer(bell.getX(), bell.getY(), bell.getZ(), 32, false) == null) return;
        MUSIC.put(bell, now);
        getWorld().playSound(null, bell, tune(),
                SoundCategory.RECORDS, isFestival() ? 2.0f : 1.2f, 1.0f);
    }

    protected int eveningPose() {
        return random.nextInt(8) == 0 ? POSE_DANCE : POSE_SIT;
    }

    protected void workSound() {
        playSound(SoundEvents.BLOCK_ANVIL_USE, 0.15f, 1.4f + random.nextFloat() * 0.3f);
    }

    protected net.minecraft.sound.SoundEvent tune() {
        return voice().equals("dwarf") ? KoboldsDwarves.TAVERN_TUNE : KoboldsDwarves.REEF_TUNE;
    }

    /** walks to the place the current hour calls for */
    public class RoutineGoal extends Goal {
        private BlockPos target;

        public RoutineGoal() {
            setControls(EnumSet.of(Goal.Control.MOVE));
        }

        @Override
        public boolean canStart() {
            if (companionOf != null || busy() || chatPartner != null || random.nextInt(10) != 0) return false;
            target = duty();
            if (target != null && isEvening() && !isBaby()) {
                // everybody has a place of their own around the bell, so they do not pile up
                double angle = getId() * 2.39996, radius = 2.5 + getId() % 3;
                target = target.add((int) Math.round(Math.cos(angle) * radius), 0, (int) Math.round(Math.sin(angle) * radius));
            }
            return target != null && !target.isWithinDistance(getBlockPos(), 2.0);
        }

        @Override
        public void start() {
            getNavigation().startMovingTo(target.getX() + 0.5, target.getY(), target.getZ() + 0.5, 0.8);
        }

        @Override
        public boolean shouldContinue() {
            return !busy() && !getNavigation().isIdle() && !target.isWithinDistance(getBlockPos(), 1.5);
        }
    }

    // ------------------------------------------------------------------ going on adventures

    private void accompany() {
        PlayerEntity owner = getWorld().getPlayerByUuid(companionOf);
        dataTracker.set(ACTIVITY, POSE_NONE);
        if (owner == null || owner.isSpectator()) return;
        LivingEntity foe = owner.getAttacking() != null && owner.age - owner.getLastAttackTime() < 100 ? owner.getAttacking() : owner.getAttacker();
        if (foe instanceof HostileEntity || foe instanceof KoboldEntity) {
            if (foe.isAlive() && getTarget() == null) setTarget(foe);
        }
        double distance = squaredDistanceTo(owner);
        if (distance > 24 * 24) teleportNear(owner);
        else if (getTarget() == null && !hasCustomer() && age % 10 == 0) {
            if (distance > 16) getNavigation().startMovingTo(owner, distance > 100 ? 1.35 : 1.0);
            else getNavigation().stop();
        }
        if (--commentCooldown <= 0 && getTarget() == null) comment(owner);
    }

    private void comment(PlayerEntity owner) {
        commentCooldown = 600 + random.nextInt(600);
        BlockPos at = owner.getBlockPos();
        if (owner.getHealth() < owner.getMaxHealth() * 0.4f) say("comment.hurt");
        else if (BlockPos.findClosest(at, 7, 5, p -> getWorld().getBlockState(p).isIn(BlockTags.DIAMOND_ORES)).isPresent()) say("comment.ore");
        else if (owner.isTouchingWater()) say("comment.water");
        else if (!getWorld().isSkyVisible(at) && at.getY() < 50) say("comment.dark");
        else if (isNight()) say("comment.night");
        else say("comment.idle");
    }

    private void teleportNear(PlayerEntity owner) {
        for (int attempt = 0; attempt < 20; attempt++) {
            BlockPos p = owner.getBlockPos().add(random.nextInt(5) - 2, random.nextInt(3) - 1, random.nextInt(5) - 2);
            boolean floor = getWorld().getBlockState(p.down()).isSolidBlock(getWorld(), p.down()) || getWorld().getFluidState(p).isStill();
            if (!floor || !getWorld().isSpaceEmpty(this, getBoundingBox().offset(p.getX() + 0.5 - getX(), p.getY() - getY(), p.getZ() + 0.5 - getZ()))) continue;
            refreshPositionAndAngles(p.getX() + 0.5, p.getY(), p.getZ() + 0.5, getYaw(), getPitch());
            getNavigation().stop();
            return;
        }
    }

    // ------------------------------------------------------------------ repairs

    public int pendingRepairs() {
        return repairs.size();
    }

    public void rememberDamage(BlockPos pos, int stateId) {
        if (repairs.size() < 600) repairs.add(new long[]{pos.asLong(), stateId});
    }

    private void repair() {
        if (repairs.isEmpty() || age % 20 != 0 || isBaby()) return;
        long[] next = repairs.peek();
        BlockPos pos = BlockPos.fromLong(next[0]);
        if (!getWorld().isChunkLoaded(pos.getX() >> 4, pos.getZ() >> 4)) return;
        if (squaredDistanceTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5) > 36) {
            getNavigation().startMovingTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 0.9);
            if (++patience < 3) return;           // cannot get there: build it from here anyway
        }
        patience = 0;
        repairs.poll();
        BlockState current = getWorld().getBlockState(pos);
        if (!current.isAir() && !(current.getBlock() instanceof net.minecraft.block.FluidBlock)) return;
        BlockState state = Block.getStateFromRawId((int) next[1]);
        if (!VillageLife.worthRebuilding(state)) return;                  // never put the dynamite back
        if (state.contains(Properties.WATERLOGGED)) state = state.with(Properties.WATERLOGGED, false);
        if (inTheWay(state, pos) || !state.canPlaceAt(getWorld(), pos)) {
            // somebody is standing there (or the support is not back yet): try again later
            long tries = next.length > 2 ? next[2] + 1 : 1;
            if (tries < 40) repairs.add(new long[]{next[0], next[1], tries});
            if (++blocked >= 6 && isBelow(pos)) {
                blocked = 0;
                climbOut();
            }
            return;
        }
        blocked = 0;
        getWorld().setBlockState(pos, state);
        getLookControl().lookAt(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5);
        workSwing();
        playSound(state.getSoundGroup().getPlaceSound(), 1, 1);
        if (speechTicks == 0 && random.nextInt(8) == 0) say("repair");
    }

    /** would this block end up inside somebody, or roof somebody over who is still down in the hole? */
    private boolean inTheWay(BlockState state, BlockPos pos) {
        if (state.getCollisionShape(getWorld(), pos).isEmpty()) return false;
        if (!getWorld().canPlace(state, pos, ShapeContext.absent())) return true;
        Box below = new Box(pos.getX(), pos.getY() - 3, pos.getZ(), pos.getX() + 1, pos.getY() + 1, pos.getZ() + 1);
        return !getWorld().getEntitiesByClass(LivingEntity.class, below, LivingEntity::isAlive).isEmpty();
    }

    private boolean isBelow(BlockPos pos) {
        return getY() <= pos.getY() && Math.abs(getX() - pos.getX() - 0.5) < 1 && Math.abs(getZ() - pos.getZ() - 0.5) < 1;
    }

    /** out of a crater or out of a wall: up to the nearest free floor */
    private void climbOut() {
        for (int up = 1; up <= 12; up++) {
            for (int r = 0; r <= 3; r++) {
                for (int dx = -r; dx <= r; dx++) {
                    for (int dz = -r; dz <= r; dz++) {
                        BlockPos p = getBlockPos().add(dx, up, dz);
                        if (!getWorld().getBlockState(p.down()).isSolidBlock(getWorld(), p.down())) continue;
                        if (!getWorld().isSpaceEmpty(this, getBoundingBox().offset(p.getX() + 0.5 - getX(), p.getY() - getY(), p.getZ() + 0.5 - getZ()))) continue;
                        refreshPositionAndAngles(p.getX() + 0.5, p.getY(), p.getZ() + 0.5, getYaw(), getPitch());
                        getNavigation().stop();
                        return;
                    }
                }
            }
        }
    }

    private int blocked;

    private int patience;

    // ------------------------------------------------------------------ saving

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        NbtCompound friends = new NbtCompound();
        friendship.forEach((id, points) -> friends.putInt(id.toString(), points));
        nbt.put("Friends", friends);
        if (home != null) nbt.putLong("Home", home.asLong());
        if (companionOf != null) nbt.putUuid("CompanionOf", companionOf);
        long[] positions = new long[repairs.size()], states = new long[repairs.size()];
        int i = 0;
        for (long[] entry : repairs) {
            positions[i] = entry[0];
            states[i++] = entry[1];
        }
        nbt.putLongArray("RepairPos", positions);
        nbt.putLongArray("RepairState", states);
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        NbtCompound friends = nbt.getCompound("Friends");
        for (String key : friends.getKeys()) friendship.put(UUID.fromString(key), friends.getInt(key));
        if (nbt.contains("Home")) home = BlockPos.fromLong(nbt.getLong("Home"));
        if (nbt.containsUuid("CompanionOf")) companionOf = nbt.getUuid("CompanionOf");
        long[] positions = nbt.getLongArray("RepairPos"), states = nbt.getLongArray("RepairState");
        repairs.clear();
        for (int i = 0; i < Math.min(positions.length, states.length); i++) repairs.add(new long[]{positions[i], states[i]});
    }

    public boolean isLeveledMerchant() {
        return false;
    }

    @Override
    public PassiveEntity createChild(ServerWorld world, PassiveEntity other) {
        return null;
    }

    @Override
    public boolean canImmediatelyDespawn(double distanceSquared) {
        return false;
    }
}
