package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import net.minecraft.client.render.LightmapTextureManager;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.util.math.MatrixStack;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.core.animatable.GeoAnimatable;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/**
 * Glowing eyes, lamps and crystals, drawn the way vanilla draws spider eyes. GeckoLib's own glowmask layer cuts
 * these pixels out of the main texture, and in the screenshot test they came out black.
 */
public class GlowLayer<T extends GeoAnimatable> extends GeoRenderLayer<T> {
    private final RenderLayer glow;

    public GlowLayer(GeoRenderer<T> renderer, String name) {
        super(renderer);
        glow = RenderLayer.getEyes(KoboldsDwarves.id("textures/entity/" + name + "_eyes.png"));
    }

    @Override
    public void render(MatrixStack matrices, T animatable, BakedGeoModel model, RenderLayer renderType,
                       VertexConsumerProvider buffers, VertexConsumer buffer, float partialTick, int light, int overlay) {
        getRenderer().reRender(model, matrices, buffers, animatable, glow, buffers.getBuffer(glow), partialTick,
                LightmapTextureManager.MAX_LIGHT_COORDINATE, OverlayTexture.DEFAULT_UV, 1, 1, 1, 1);
    }
}
