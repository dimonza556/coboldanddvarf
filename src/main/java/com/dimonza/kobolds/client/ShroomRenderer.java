package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.shroom.ShroomEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.model.GeoModel;

/** Four figures out of two entity types. */
public class ShroomRenderer extends MobRenderer<ShroomEntity> {
    public ShroomRenderer(EntityRendererFactory.Context context, boolean small) {
        super(context, new Model(), small ? 0.9f : 0.8f);
        for (String look : small ? new String[]{"shroomling_red", "shroomling_brown"} : new String[]{"shroom_witch", "shroom_knight"}) {
            addRenderLayer(new GlowLayer<>(this, look) {
                @Override
                public void render(MatrixStack matrices, ShroomEntity shroom, BakedGeoModel model, RenderLayer type,
                                   VertexConsumerProvider buffers, VertexConsumer buffer, float partialTick, int light, int overlay) {
                    if (shroom.look().equals(look)) super.render(matrices, shroom, model, type, buffers, buffer, partialTick, light, overlay);
                }
            });
        }
    }

    private static final class Model extends GeoModel<ShroomEntity> {
        @Override
        public Identifier getModelResource(ShroomEntity shroom) {
            return KoboldsDwarves.id("geo/entity/" + shroom.look() + ".geo.json");
        }

        @Override
        public Identifier getTextureResource(ShroomEntity shroom) {
            return KoboldsDwarves.id("textures/entity/" + shroom.look() + ".png");
        }

        @Override
        public Identifier getAnimationResource(ShroomEntity shroom) {
            return KoboldsDwarves.id("animations/entity/" + shroom.look() + ".animation.json");
        }
    }
}
