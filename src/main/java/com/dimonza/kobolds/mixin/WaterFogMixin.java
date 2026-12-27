package com.dimonza.kobolds.mixin;

import com.dimonza.kobolds.item.DivingGear;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.render.BackgroundRenderer;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.CameraSubmersionType;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Through diving goggles the water is clear: the underwater fog is pushed far away. */
@Mixin(BackgroundRenderer.class)
public abstract class WaterFogMixin {
    @Inject(method = "applyFog", at = @At("TAIL"))
    private static void koboldsDwarves$clearWater(Camera camera, BackgroundRenderer.FogType fogType, float viewDistance,
                                                  boolean thickFog, float tickDelta, CallbackInfo info) {
        if (camera.getSubmersionType() == CameraSubmersionType.WATER && camera.getFocusedEntity() instanceof LivingEntity living
                && living.getEquippedStack(EquipmentSlot.HEAD).isOf(DivingGear.GOGGLES)) {
            RenderSystem.setShaderFogStart(8);
            RenderSystem.setShaderFogEnd(Math.max(192, viewDistance));
        }
    }
}
