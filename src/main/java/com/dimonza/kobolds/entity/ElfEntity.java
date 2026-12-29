package com.dimonza.kobolds.entity;

import com.dimonza.kobolds.Groves;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.enchantment.EnchantmentLevelEntry;
import net.minecraft.enchantment.Enchantments;
import net.minecraft.entity.EntityData;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.ai.RangedAttackMob;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.FleeEntityGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtCustomerGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.ProjectileAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.StopFollowingCustomerGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.mob.CreeperEntity;
import net.minecraft.entity.mob.EndermanEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.projectile.ArrowEntity;
import net.minecraft.entity.projectile.PersistentProjectileEntity;
import net.minecraft.item.EnchantedBookItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.potion.PotionUtil;
import net.minecraft.potion.Potions;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.BlockPos;
import net.minecraft.village.TradeOffer;
import net.minecraft.village.TradeOfferList;
import net.minecraft.world.LocalDifficulty;
import net.minecraft.world.ServerWorldAccess;
import net.minecraft.world.World;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

/** Forest folk of the tree villages: archers who guard and practise, singers, and a keeper in each village. */
public class ElfEntity extends FolkEntity implements RangedAttackMob {
    public static final String[] ROLES = {"elf_archer", "elf_singer", "elf_keeper"};
    public static final int ARCHER = 0, SINGER = 1, KEEPER = 2;
    private static final TrackedData<Integer> ROLE = DataTracker.registerData(ElfEntity.class, TrackedDataHandlerRegistry.INTEGER);
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    private BlockPos target;
    private int draw, practiseCooldown = 100;

    public ElfEntity(EntityType<? extends ElfEntity> type, World world) {
        super(type, world);
    }

    public static DefaultAttributeContainer.Builder createElfAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 24)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.3)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 40);
    }

    public int role() {
        return Math.floorMod(dataTracker.get(ROLE), ROLES.length);
    }

    public void setRole(int role) {
        dataTracker.set(ROLE, role);
    }

    @Override
    protected void initDataTracker() {
        super.initDataTracker();
        dataTracker.startTracking(ROLE, ARCHER);
    }

    @Override
    public EntityData initialize(ServerWorldAccess world, LocalDifficulty difficulty, SpawnReason reason, EntityData data, NbtCompound nbt) {
        setRole(random.nextInt(ROLES.length));
        return super.initialize(world, difficulty, reason, data, nbt);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(1, new StopFollowingCustomerGoal(this));
        goalSelector.add(1, new LookAtCustomerGoal(this));
        goalSelector.add(2, new FleeEntityGoal<>(this, CreeperEntity.class, 7, 0.9, 1.2));
        goalSelector.add(2, new FleeEntityGoal<>(this, HostileEntity.class, 8, 0.9, 1.2,
                e -> role() != ARCHER && companionOf() == null));
        goalSelector.add(3, new ProjectileAttackGoal(this, 0.9, 30, 18));
        goalSelector.add(4, new RoutineGoal());
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.55));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8));
        goalSelector.add(7, new LookAroundGoal(this));
        targetSelector.add(1, new RevengeGoal(this));
        targetSelector.add(2, new ActiveTargetGoal<>(this, HostileEntity.class, 10, true, false,
                e -> role() == ARCHER && !(e instanceof CreeperEntity) && !(e instanceof EndermanEntity)));
    }

    /** only archers go looking for a fight; the others draw a bow only for a friend they travel with */
    @Override
    public void setTarget(LivingEntity target) {
        if (target instanceof PlayerEntity || target != null && role() != ARCHER && companionOf() == null) return;
        super.setTarget(target);
    }

    @Override
    public void attack(LivingEntity foe, float pull) {
        shoot(foe.getX(), foe.getBodyY(0.4), foe.getZ(), 4);
    }

    private void shoot(double x, double y, double z, float spread) {
        ArrowEntity arrow = new ArrowEntity(getWorld(), this);
        double dx = x - getX(), dz = z - getZ(), dy = y - arrow.getY();
        arrow.setVelocity(dx, dy + Math.sqrt(dx * dx + dz * dz) * 0.12, dz, 1.9f, spread);
        arrow.setDamage(3);
        arrow.pickupType = PersistentProjectileEntity.PickupPermission.DISALLOWED;
        playSound(SoundEvents.ENTITY_ARROW_SHOOT, 1, 1.1f + random.nextFloat() * 0.2f);
        getWorld().spawnEntity(arrow);
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        if (getTarget() != null) {
            pose(POSE_SHOOT);
            target = null;
            return;
        }
        if (companionOf() != null) return;
        if (role() == ARCHER) practise();
        if (isFireflyHour() && age % 8 == 0 && getWorld() instanceof ServerWorld world) {
            world.spawnParticles(ParticleTypes.END_ROD, getX() + random.nextInt(13) - 6, getY() + random.nextDouble() * 4 - 1,
                    getZ() + random.nextInt(13) - 6, 1, 0, 0, 0, 0.004);
        }
    }

    private boolean isFireflyHour() {
        long hour = getWorld().getTimeOfDay() % 24000;
        return hour >= 11500 && hour < 23000;
    }

    /** an idle archer near the butts looses an arrow now and then */
    private void practise() {
        long hour = getWorld().getTimeOfDay() % 24000;
        if (isBaby() || hasCustomer() || hour >= 11500) {
            target = null;
            return;
        }
        if (target == null) {
            if (--practiseCooldown > 0) return;
            practiseCooldown = 200 + random.nextInt(300);
            target = BlockPos.findClosest(getBlockPos(), 20, 4, p -> getWorld().getBlockState(p).isOf(Groves.TARGET))
                    .map(BlockPos::toImmutable).orElse(null);
            draw = 0;
            return;
        }
        getNavigation().stop();
        getLookControl().lookAt(target.getX() + 0.5, target.getY() + 0.5, target.getZ() + 0.5);
        float yaw = (float) Math.toDegrees(Math.atan2(-(target.getX() + 0.5 - getX()), target.getZ() + 0.5 - getZ()));
        setYaw(yaw);
        setBodyYaw(yaw);
        pose(POSE_SHOOT);
        if (++draw >= 35) {
            shoot(target.getX() + 0.5, target.getY() + 0.5, target.getZ() + 0.5, 2.5f);
            target = null;
            pose(POSE_NONE);
        }
    }

    @Override
    protected int eveningPose() {
        if (isBaby()) return POSE_SIT;
        if (role() == SINGER || role() == KEEPER && age / 600 % 2 == 0) {
            if (getWorld() instanceof ServerWorld world && random.nextInt(2) == 0) {
                world.spawnParticles(ParticleTypes.NOTE, getX(), getY() + 2.2, getZ(), 1, 0.3, 0.1, 0.3, 1);
            }
            if (speech().isEmpty() && random.nextInt(60) == 0) say("elf.sing");
            return POSE_SING;
        }
        return POSE_SIT;
    }

    /** light feet: the bridges are high, but elves do not get hurt by a fall */
    @Override
    public boolean handleFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    protected void workSound() {
        playSound(SoundEvents.ENTITY_VILLAGER_WORK_FLETCHER, 0.4f, 1.2f);
    }

    @Override
    protected SoundEvent tune() {
        return Groves.ELF_TUNE;
    }

    @Override
    protected void fillRecipes() {
        TradeOfferList offers = getOffers();
        switch (role()) {
            case ARCHER -> {
                offers.add(offer(Items.FEATHER, 16, new ItemStack(Items.EMERALD), 16));
                offers.add(offer(Items.FLINT, 20, new ItemStack(Items.EMERALD), 16));
                offers.add(offer(Items.EMERALD, 1, new ItemStack(Items.ARROW, 16), 16));
                offers.add(offer(Items.EMERALD, 3, new ItemStack(Items.SPECTRAL_ARROW, 12), 12));
                ItemStack bow = new ItemStack(Items.BOW);
                bow.addEnchantment(Enchantments.POWER, 2);
                bow.addEnchantment(Enchantments.UNBREAKING, 2);
                offers.add(offer(Items.EMERALD, 16, bow, 3));
            }
            case SINGER -> {
                offers.add(offer(Items.APPLE, 12, new ItemStack(Items.EMERALD), 16));
                offers.add(offer(Items.EMERALD, 1, new ItemStack(Items.BIRCH_SAPLING, 6), 12));
                offers.add(offer(Items.EMERALD, 2, new ItemStack(Items.DARK_OAK_SAPLING, 4), 12));
                offers.add(offer(Items.EMERALD, 4, new ItemStack(Items.CHERRY_SAPLING, 2), 8));
                offers.add(offer(Items.EMERALD, 1, new ItemStack(Items.GLOW_BERRIES, 8), 12));
                offers.add(offer(Items.EMERALD, 6, new ItemStack(Groves.TARGET), 4));
            }
            default -> {
                offers.add(offer(Items.AMETHYST_SHARD, 12, new ItemStack(Items.EMERALD), 12));
                offers.add(offer(Items.EMERALD, 5, PotionUtil.setPotion(new ItemStack(Items.POTION), Potions.STRONG_HEALING), 6));
                offers.add(offer(Items.EMERALD, 4, new ItemStack(Items.GOLDEN_CARROT, 6), 8));
                offers.add(offer(Items.EMERALD, 24, EnchantedBookItem.forEnchantment(new EnchantmentLevelEntry(Enchantments.FEATHER_FALLING, 3)), 2));
                offers.add(offer(Items.EMERALD, 12, new ItemStack(Items.NAME_TAG), 3));
            }
        }
    }

    private static TradeOffer offer(Item pay, int count, ItemStack sell, int uses) {
        return new TradeOffer(new ItemStack(pay, count), sell, uses, 2, 0.05f);
    }

    @Override
    protected String voice() {
        return "elf";
    }

    @Override
    protected boolean likes(ItemStack stack) {
        return stack.isOf(Items.GLOW_BERRIES) || stack.isOf(Items.HONEY_BOTTLE) || stack.isOf(Items.APPLE) || stack.isOf(Items.ALLIUM)
                || stack.isOf(Items.LILY_OF_THE_VALLEY) || stack.isOf(Items.PEONY);
    }

    @Override
    protected ItemStack presentFor(PlayerEntity friend) {
        return switch (random.nextInt(4)) {
            case 0 -> new ItemStack(Items.ARROW, 16);
            case 1 -> new ItemStack(Items.GLOW_BERRIES, 8);
            case 2 -> new ItemStack(Items.HONEY_BOTTLE, 3);
            default -> new ItemStack(Items.GOLDEN_APPLE);
        };
    }

    @Override
    protected boolean isWorkplace(BlockState state) {
        return state.isOf(Blocks.FLETCHING_TABLE) || state.isOf(Blocks.LOOM) || state.isOf(Blocks.COMPOSTER) || state.isOf(Blocks.LECTERN);
    }

    @Override
    protected void workSwing() {
        playAction("greet");
    }

    @Override
    protected void greetGesture() {
        playAction("greet");
    }

    private void playAction(String name) {
        triggerAnim("action", name + "_" + ROLES[role()]);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SoundEvents.ENTITY_VILLAGER_AMBIENT;
    }

    @Override
    public float getSoundPitch() {
        return isBaby() ? 1.8f : 1.35f;
    }

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        nbt.putInt("Role", role());
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        if (nbt.contains("Role")) setRole(nbt.getInt("Role"));     // before the offers are read
        super.readCustomDataFromNbt(nbt);
    }

    private RawAnimation loop(String name) {
        return RawAnimation.begin().thenLoop("animation." + ROLES[role()] + "." + name);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 5, state -> state.setAndContinue(loop(
                activity() == POSE_SHOOT ? "shoot" : hasVehicle() ? "sit" : state.isMoving() ? "walk"
                        : activity() == POSE_SING || activity() == POSE_DANCE ? "sing" : activity() == POSE_SIT ? "sit" : "idle"))));
        AnimationController<ElfEntity> action = new AnimationController<>(this, "action", 3, state -> PlayState.STOP);
        for (String role : ROLES) {
            action.triggerableAnim("greet_" + role, RawAnimation.begin().then("animation." + role + ".greet", Animation.LoopType.PLAY_ONCE));
        }
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
