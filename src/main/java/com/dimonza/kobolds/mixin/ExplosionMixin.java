package com.dimonza.kobolds.mixin;

import com.dimonza.kobolds.village.VillageLife;
import net.minecraft.world.World;
import net.minecraft.world.explosion.Explosion;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Explosion.class)
public abstract class ExplosionMixin {
    @Shadow
    @Final
    private World world;

    @Inject(method = "affectWorld", at = @At("HEAD"))
    private void koboldsDwarves$remember(boolean particles, CallbackInfo info) {
        VillageLife.beforeExplosion(world, ((Explosion) (Object) this).getAffectedBlocks());
    }
}
