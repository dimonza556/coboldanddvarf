package com.dimonza.kobolds.block;

import com.dimonza.kobolds.entity.ElfEntity;
import net.minecraft.block.BlockState;
import net.minecraft.block.TargetBlock;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.projectile.PersistentProjectileEntity;
import net.minecraft.entity.projectile.ProjectileEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** The butts of an elven village: hit the middle from far enough and the archers pay up. */
public class ElfTargetBlock extends TargetBlock {
    private static final int RANGE = 10;
    private final Map<UUID, Long> paid = new HashMap<>();

    public ElfTargetBlock(Settings settings) {
        super(settings);
    }

    @Override
    public void onProjectileHit(World world, BlockState state, BlockHitResult hit, ProjectileEntity projectile) {
        super.onProjectileHit(world, state, hit, projectile);
        if (world.isClient || !(projectile instanceof PersistentProjectileEntity) || !(projectile.getOwner() instanceof PlayerEntity player)) return;
        BlockPos pos = hit.getBlockPos();
        Vec3d off = hit.getPos().subtract(Vec3d.ofCenter(pos));
        Direction.Axis axis = hit.getSide().getAxis();
        double miss = Math.max(axis == Direction.Axis.X ? 0 : Math.abs(off.x),
                Math.max(axis == Direction.Axis.Y ? 0 : Math.abs(off.y), axis == Direction.Axis.Z ? 0 : Math.abs(off.z)));
        int points = Math.max(1, 10 - (int) (miss * 20));
        double distance = Math.sqrt(player.getBlockPos().getSquaredDistance(pos));
        if (distance < RANGE) {
            player.sendMessage(Text.translatable("message.kobolds_dwarves.target_close", RANGE), true);
            return;
        }
        if (points < 8) {
            player.sendMessage(Text.translatable("message.kobolds_dwarves.target_points", points, (int) distance), true);
            return;
        }
        player.sendMessage(Text.translatable("message.kobolds_dwarves.target_bull", (int) distance), true);
        world.playSound(null, pos, SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.BLOCKS, 0.6f, 1.5f);
        List<ElfEntity> elves = world.getEntitiesByClass(ElfEntity.class, player.getBoundingBox().expand(32), e -> e.isAlive() && !e.isBaby());
        if (elves.isEmpty()) return;                      // nobody there to hand out prizes
        ElfEntity judge = elves.get(world.random.nextInt(elves.size()));
        judge.say("target");
        judge.befriend(player, 3);
        Long last = paid.get(player.getUuid());
        if (last != null && world.getTime() - last < 20 * 60 && world.getTime() >= last) return;
        paid.put(player.getUuid(), world.getTime());
        for (ItemStack prize : new ItemStack[]{new ItemStack(Items.EMERALD, 1 + (int) distance / 10), new ItemStack(Items.ARROW, 4)}) {
            if (!player.giveItemStack(prize)) player.dropItem(prize, false);
        }
    }
}
