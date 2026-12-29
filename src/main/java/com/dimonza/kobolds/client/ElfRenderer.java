package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.entity.ElfEntity;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.util.Identifier;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

/** One entity, three figures: each role has its own model. */
public class ElfRenderer extends MobRenderer<ElfEntity> {
    public ElfRenderer(EntityRendererFactory.Context context) {
        super(context, new Model(), 0.95f);
        for (String role : ElfEntity.ROLES) {
            Identifier eyes = KoboldsDwarves.id("textures/entity/" + role + "_eyes.png");
            addRenderLayer(new GlowLayer<>(this, role) {
                @Override
                public void render(net.minecraft.client.util.math.MatrixStack matrices, ElfEntity elf,
                                   software.bernie.geckolib.cache.object.BakedGeoModel model, net.minecraft.client.render.RenderLayer type,
                                   net.minecraft.client.render.VertexConsumerProvider buffers, net.minecraft.client.render.VertexConsumer buffer,
                                   float partialTick, int light, int overlay) {
                    if (ElfEntity.ROLES[elf.role()].equals(role)) {
                        super.render(matrices, elf, model, type, buffers, buffer, partialTick, light, overlay);
                    }
                }
            });
        }
    }

    private static final class Model extends GeoModel<ElfEntity> {
        @Override
        public Identifier getModelResource(ElfEntity elf) {
            return KoboldsDwarves.id("geo/entity/" + ElfEntity.ROLES[elf.role()] + ".geo.json");
        }

        @Override
        public Identifier getTextureResource(ElfEntity elf) {
            return KoboldsDwarves.id("textures/entity/" + ElfEntity.ROLES[elf.role()] + ".png");
        }

        @Override
        public Identifier getAnimationResource(ElfEntity elf) {
            return KoboldsDwarves.id("animations/entity/" + ElfEntity.ROLES[elf.role()] + ".animation.json");
        }
    }
}
