package com.dimonza.kobolds.shroom;

import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.world.World;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** The heart of the mycelium: whoever feeds it is known to every mushroom in the village. */
public class HeartBlock extends Block {
    private static final int PER_DAY = 6;
    private static final Map<UUID, long[]> FED = new HashMap<>();   // day, times

    public HeartBlock(Settings settings) {
        super(settings);
    }

    public static boolean food(ItemStack stack) {
        return stack.isOf(Items.BONE_MEAL) || stack.isOf(Items.ROTTEN_FLESH) || stack.isOf(Items.BROWN_MUSHROOM)
                || stack.isOf(Items.RED_MUSHROOM) || stack.isOf(Items.PODZOL) || stack.isOf(Items.DIRT);
    }

    @Override
    public ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, Hand hand, BlockHitResult hit) {
        ItemStack held = player.getStackInHand(hand);
        if (!food(held)) {
            if (world.isClient) return ActionResult.SUCCESS;
            player.sendMessage(Text.translatable("message.kobolds_dwarves.heart_hungry"), true);
            return ActionResult.CONSUME;
        }
        if (!(player instanceof ServerPlayerEntity server)) return ActionResult.SUCCESS;
        feed(server, (ServerWorld) world, pos, held);
        return ActionResult.CONSUME;
    }

    private static void feed(ServerPlayerEntity player, ServerWorld world, BlockPos pos, ItemStack held) {
        long day = world.getTimeOfDay() / 24000L;
        long[] today = FED.computeIfAbsent(player.getUuid(), id -> new long[]{day, 0});
        if (today[0] != day) {
            today[0] = day;
            today[1] = 0;
        }
        if (today[1] >= PER_DAY) {
            player.sendMessage(Text.translatable("message.kobolds_dwarves.heart_full"), true);
            return;
        }
        List<ShroomEntity> folk = world.getEntitiesByClass(ShroomEntity.class, new Box(pos).expand(40, 16, 40), e -> e.isAlive());
        if (folk.isEmpty()) {
            player.sendMessage(Text.translatable("message.kobolds_dwarves.heart_alone"), true);
            return;
        }
        today[1]++;
        if (!player.getAbilities().creativeMode) held.decrement(1);
        int total = 0;
        for (ShroomEntity shroom : folk) {
            shroom.befriend(player, 4);
            total += shroom.friendshipWith(player);
        }
        world.spawnParticles(ParticleTypes.HAPPY_VILLAGER, pos.getX() + 0.5, pos.getY() + 1.4, pos.getZ() + 0.5, 30, 1.2, 0.6, 1.2, 0);
        world.playSound(null, pos, SoundEvents.BLOCK_COMPOSTER_READY, SoundCategory.BLOCKS, 1, 1.3f);
        int average = total / folk.size();
        player.sendMessage(Text.translatable("message.kobolds_dwarves.heart_fed", average), true);
        if (average >= 30 && Gates.state(player.getServer()).claimSprout(player.getUuid())) {
            ItemStack sprout = new ItemStack(Shrooms.SPROUT);
            if (!player.giveItemStack(sprout)) player.dropItem(sprout, false);
            player.sendMessage(Text.translatable("message.kobolds_dwarves.sprout"), false);
        }
    }
}
