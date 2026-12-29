package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.entity.HobbitEntity;
import com.dimonza.kobolds.entity.Speaker;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.LivingEntity;
import net.minecraft.text.Text;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.model.DefaultedEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class MobRenderer<T extends LivingEntity & GeoEntity> extends GeoEntityRenderer<T> {
    public MobRenderer(EntityRendererFactory.Context context, String name, float scale) {
        super(context, new DefaultedEntityGeoModel<T>(KoboldsDwarves.id(name)));
        withScale(scale);
        shadowRadius = 0.5f;
        addRenderLayer(new GlowLayer<>(this, name));
    }

    /** for a renderer that brings its own model and adds its own glow */
    protected MobRenderer(EntityRendererFactory.Context context, software.bernie.geckolib.model.GeoModel<T> model, float scale) {
        super(context, model);
        withScale(scale);
        shadowRadius = 0.5f;
    }

    @Override
    public void render(T entity, float entityYaw, float partialTick, MatrixStack matrices, VertexConsumerProvider buffers, int light) {
        // children are small and have no beards yet
        getGeoModel().getBone("beard").ifPresent(bone -> bone.setHidden(entity.isBaby()));
        getGeoModel().getBone("whiskers").ifPresent(bone -> bone.setHidden(entity.isBaby()));
        if (entity instanceof HobbitEntity hobbit) {
            getGeoModel().getBone("hat").ifPresent(bone -> bone.setHidden(!hobbit.isMouser()));
            getGeoModel().getBone("cigar").ifPresent(bone -> bone.setHidden(hobbit.activity() != HobbitEntity.POSE_SMOKE));
            getGeoModel().getBone("oldbeard").ifPresent(bone -> bone.setHidden(!hobbit.isElder()));
            getGeoModel().getBone("bun").ifPresent(bone -> bone.setHidden(!hobbit.isGranny()));
            getGeoModel().getBone("shawl").ifPresent(bone -> bone.setHidden(!hobbit.isGranny()));
            boolean onFoot = !hobbit.hasVehicle() && hobbit.activity() != HobbitEntity.POSE_SIT && hobbit.activity() != HobbitEntity.POSE_DANCE;
            getGeoModel().getBone("cane").ifPresent(bone -> bone.setHidden(!hobbit.isOld() || !onFoot));
        }
        matrices.push();
        if (entity.isBaby()) matrices.scale(0.55f, 0.55f, 0.55f);
        super.render(entity, entityYaw, partialTick, matrices, buffers, light);
        matrices.pop();
        if (entity instanceof Speaker speaker && !speaker.speech().isEmpty()) {
            renderLabelIfPresent(entity, Text.translatable(speaker.speech()), matrices, buffers, light);
        }
    }
}
