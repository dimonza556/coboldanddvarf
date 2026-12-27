package com.dimonza.kobolds.mixin;

import com.dimonza.kobolds.item.DivingGear;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.hud.InGameOverlayRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.EquipmentSlot;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(InGameOverlayRenderer.class)
public abstract class WaterOverlayMixin {
    @Inject(method = "renderUnderwaterOverlay", at = @At("HEAD"), cancellable = true)
    private static void koboldsDwarves$noBlur(MinecraftClient client, MatrixStack matrices, CallbackInfo info) {
        if (client.player != null && client.player.getEquippedStack(EquipmentSlot.HEAD).isOf(DivingGear.GOGGLES)) info.cancel();
    }
}
