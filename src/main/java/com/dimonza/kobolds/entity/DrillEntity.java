package com.dimonza.kobolds.entity;

import com.dimonza.kobolds.KoboldsDwarves;
import net.minecraft.block.BlockState;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.fluid.Fluids;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.registry.tag.TagKey;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;
import net.minecraft.world.gen.structure.Structure;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

/**
 * Dwarven tunnelling machine. Right click to sit in it, hold "forward" to drill where you look
 * (look down or up to dig a slope), sneak to get out, sneak + right click an empty drill to pack it up.
 */
public class DrillEntity extends PathAwareEntity implements GeoEntity {
    private static final RawAnimation SPIN = RawAnimation.begin().thenLoop("animation.dwarf_drill.drill");
    private static final TagKey<Structure> KOBOLD_VILLAGES = TagKey.of(RegistryKeys.STRUCTURE, KoboldsDwarves.id("kobold_villages"));
    private static final int NEARBY = 400;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    /** drills that come with a dwarf village only stay if kobolds live nearby */
    private boolean fromVillage;
    private BlockPos kobolds;

    public DrillEntity(EntityType<? extends DrillEntity> type, World world) {
        super(type, world);
        setStepHeight(1.0f);
        setPersistent();
    }

    public static DefaultAttributeContainer.Builder createDrillAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 40)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.16)
                .add(EntityAttributes.GENERIC_ARMOR, 10)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 1);
    }

    @Override
    protected ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (hasPassengers()) return ActionResult.PASS;
        if (!getWorld().isClient) {
            if (player.isSneaking()) {
                ItemStack item = new ItemStack(KoboldsDwarves.DRILL_ITEM);
                if (!player.getInventory().insertStack(item)) player.dropItem(item, false);
                discard();
            } else {
                player.startRiding(this);
                if (kobolds != null) player.sendMessage(Text.translatable("message.kobolds_dwarves.drill_target",
                        kobolds.getX(), kobolds.getZ()), true);
            }
        }
        return ActionResult.success(getWorld().isClient);
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof PlayerEntity player ? player : null;
    }

    @Override
    protected void tickControlled(PlayerEntity player, Vec3d movementInput) {
        super.tickControlled(player, movementInput);
        float yaw = Direction.fromRotation(player.getYaw()).asRotation();
        setYaw(yaw);
        prevYaw = yaw;
        bodyYaw = yaw;
        headYaw = yaw;
    }

    @Override
    protected Vec3d getControlledMovementInput(PlayerEntity player, Vec3d movementInput) {
        float forward = player.forwardSpeed;
        return new Vec3d(0, 0, forward > 0 ? 1 : forward < 0 ? -0.5 : 0);
    }

    @Override
    protected float getSaddledSpeed(PlayerEntity player) {
        return (float) getAttributeValue(EntityAttributes.GENERIC_MOVEMENT_SPEED);
    }

    @Override
    public double getMountedHeightOffset() {
        return 0.75;
    }

    @Override
    public void tick() {
        super.tick();
        if (!(getWorld() instanceof ServerWorld world)) return;
        if (fromVillage) {
            fromVillage = false;
            aimAtKobolds(world);
        }
        if (age % 5 == 0 && getFirstPassenger() instanceof ServerPlayerEntity player && player.forwardSpeed > 0) {
            drill(world, player);
        }
    }

    private void aimAtKobolds(ServerWorld world) {
        BlockPos found = world.locateStructure(KOBOLD_VILLAGES, getBlockPos(), 1, false);
        if (found == null || Math.hypot(found.getX() - getX(), found.getZ() - getZ()) > NEARBY) {
            discard();
            return;
        }
        kobolds = found;
        float yaw = Direction.getFacing(found.getX() - getX(), 0, found.getZ() - getZ()).asRotation();
        setYaw(yaw);
        bodyYaw = yaw;
        headYaw = yaw;
    }

    private void drill(ServerWorld world, ServerPlayerEntity player) {
        if (!player.getAbilities().allowModifyWorld) return;
        Direction ahead = Direction.fromRotation(player.getYaw());
        Direction side = ahead.rotateYClockwise();
        int slope = player.getPitch() > 25 ? -1 : player.getPitch() < -25 ? 1 : 0;
        BlockPos base = BlockPos.ofFloored(getX(), getY() + 0.1, getZ());
        boolean broke = false;
        // going down: open the step below; going up: keep the block ahead as a step
        int low = slope, high = slope > 0 ? 3 : 2;
        for (int distance = 1; distance <= (slope == 0 ? 2 : 1); distance++) {
            for (int across = -1; across <= 1; across++) {
                for (int up = low; up <= high; up++) {
                    BlockPos pos = base.offset(ahead, distance).offset(side, across).up(up);
                    BlockState state = world.getBlockState(pos);
                    float hardness = state.getHardness(world, pos);
                    if (state.isAir() || !state.getFluidState().isOf(Fluids.EMPTY) || hardness < 0 || hardness >= 50
                            || state.hasBlockEntity() || !world.canPlayerModifyAt(player, pos)) continue;
                    if (nextToLava(world, pos)) {
                        player.sendMessage(Text.translatable("message.kobolds_dwarves.drill_lava"), true);
                        return;
                    }
                    broke |= world.breakBlock(pos, true, player);
                }
            }
        }
        if (slope > 0) broke |= clearAbove(world, player, base.up(3));
        if (broke) playSound(SoundEvents.BLOCK_GRINDSTONE_USE, 0.6f, 0.6f);
    }

    private boolean clearAbove(ServerWorld world, ServerPlayerEntity player, BlockPos pos) {
        BlockState state = world.getBlockState(pos);
        float hardness = state.getHardness(world, pos);
        return !state.isAir() && hardness >= 0 && hardness < 50 && !state.hasBlockEntity()
                && world.canPlayerModifyAt(player, pos) && !nextToLava(world, pos) && world.breakBlock(pos, true, player);
    }

    private static boolean nextToLava(ServerWorld world, BlockPos pos) {
        for (Direction direction : Direction.values()) {
            if (world.getFluidState(pos.offset(direction)).isIn(FluidTags.LAVA)) return true;
        }
        return false;
    }

    @Override
    public boolean handleFallDamage(float fallDistance, float damageMultiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public void onDeath(DamageSource source) {
        super.onDeath(source);
        if (!getWorld().isClient) dropItem(KoboldsDwarves.DRILL_ITEM);
    }

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        nbt.putBoolean("FromVillage", fromVillage);
        if (kobolds != null) nbt.putLong("Kobolds", kobolds.asLong());
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        fromVillage = nbt.getBoolean("FromVillage");
        kobolds = nbt.contains("Kobolds") ? BlockPos.fromLong(nbt.getLong("Kobolds")) : null;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "drill", 2,
                state -> hasPassengers() ? state.setAndContinue(SPIN) : PlayState.STOP));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
