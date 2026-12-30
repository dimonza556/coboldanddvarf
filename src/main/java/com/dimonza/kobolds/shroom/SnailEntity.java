package com.dimonza.kobolds.shroom;

import com.dimonza.kobolds.entity.Speaker;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtCustomerGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.StopFollowingCustomerGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.passive.MerchantEntity;
import net.minecraft.entity.passive.PassiveEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.village.TradeOffer;
import net.minecraft.village.TradeOfferList;
import net.minecraft.world.World;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;

/** A great slow snail with a cabin on its back: climb aboard for a ride, or sneak and click to see its wares. */
public class SnailEntity extends MerchantEntity implements GeoEntity, Speaker {
    private static final TrackedData<Boolean> TUCKED = DataTracker.registerData(SnailEntity.class, TrackedDataHandlerRegistry.BOOLEAN);
    private static final TrackedData<String> SPEECH = DataTracker.registerData(SnailEntity.class, TrackedDataHandlerRegistry.STRING);

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private int tuckedTicks, speechTicks;

    public SnailEntity(EntityType<? extends SnailEntity> type, World world) {
        super(type, world);
    }

    public static DefaultAttributeContainer.Builder createSnailAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 60)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.1)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    protected void initDataTracker() {
        super.initDataTracker();
        dataTracker.startTracking(TUCKED, false);
        dataTracker.startTracking(SPEECH, "");
    }

    @Override
    public String speech() {
        return dataTracker.get(SPEECH);
    }

    private void say(String group) {
        dataTracker.set(SPEECH, "speech.kobolds_dwarves." + group + "." + random.nextInt(4));
        speechTicks = 70;
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(1, new StopFollowingCustomerGoal(this));
        goalSelector.add(1, new LookAtCustomerGoal(this));
        goalSelector.add(3, new WanderAroundFarGoal(this, 1.0, 0.02f) {
            @Override
            public boolean canStart() {
                return tuckedTicks == 0 && super.canStart();
            }
        });
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 8));
        goalSelector.add(7, new LookAroundGoal(this));
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        if (speechTicks > 0 && --speechTicks == 0) dataTracker.set(SPEECH, "");
        if (tuckedTicks > 0) {
            getNavigation().stop();
            if (--tuckedTicks == 0) dataTracker.set(TUCKED, false);
        }
        if (age % 24000 == 0 && offers != null) {
            for (TradeOffer offer : offers) offer.resetUses();
        }
        if (age % 200 == 0 && getHealth() < getMaxHealth()) heal(2);
    }

    /** hurt once, it pulls its head in and nothing gets through the shell for a while */
    @Override
    public boolean damage(DamageSource source, float amount) {
        if (tuckedTicks > 0 && source.getAttacker() != null) return false;
        boolean hurt = super.damage(source, amount);
        if (hurt && !getWorld().isClient) {
            tuckedTicks = 100;
            dataTracker.set(TUCKED, true);
        }
        return hurt;
    }

    @Override
    public ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (!isAlive() || hasCustomer() || hand != Hand.MAIN_HAND) return ActionResult.PASS;
        if (getWorld().isClient) return ActionResult.success(true);
        if (player.isSneaking()) {
            if (!getOffers().isEmpty()) {
                setCustomer(player);
                sendOffers(player, getDisplayName(), 1);
            }
        } else if (!hasPassengers()) {
            say("snail");
            player.startRiding(this);
        }
        return ActionResult.success(false);
    }

    /** the passenger sits on the roof of the cabin and only rides: the snail goes where it likes */
    @Override
    public double getMountedHeightOffset() {
        return 2.75;
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return null;
    }

    @Override
    protected void fillRecipes() {
        TradeOfferList offers = getOffers();
        offers.add(offer(Items.EMERALD, 5, new ItemStack(Items.SPORE_BLOSSOM, 1), 8));
        offers.add(offer(Items.EMERALD, 3, new ItemStack(Items.GLOW_LICHEN, 8), 8));
        offers.add(offer(Items.EMERALD, 10, new ItemStack(Items.FROGSPAWN, 2), 4));
        offers.add(offer(Items.EMERALD, 14, new ItemStack(Items.SADDLE), 2));
        offers.add(offer(Items.EMERALD, 18, new ItemStack(Items.NAUTILUS_SHELL, 2), 4));
        offers.add(offer(Items.SLIME_BALL, 8, new ItemStack(Items.EMERALD), 16));
        offers.add(offer(Items.KELP, 32, new ItemStack(Items.EMERALD), 16));
    }

    private static TradeOffer offer(Item pay, int count, ItemStack sell, int uses) {
        return new TradeOffer(new ItemStack(pay, count), sell, uses, 2, 0.05f);
    }

    @Override
    protected void afterUsing(TradeOffer offer) {
        playSound(SoundEvents.BLOCK_SLIME_BLOCK_PLACE, 1, 1.2f);
    }

    @Override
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

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "move", 8, state -> state.setAndContinue(dataTracker.get(TUCKED)
                ? RawAnimation.begin().thenPlayAndHold("animation.shroom_snail.hide")
                : RawAnimation.begin().thenLoop("animation.shroom_snail." + (state.isMoving() ? "walk" : "idle")))));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
