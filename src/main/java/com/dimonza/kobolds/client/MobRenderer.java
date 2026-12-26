package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.entity.LivingEntity;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.model.DefaultedEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;
import software.bernie.geckolib.renderer.layer.AutoGlowingGeoLayer;

public class MobRenderer<T extends LivingEntity & GeoEntity> extends GeoEntityRenderer<T> {
    public MobRenderer(EntityRendererFactory.Context context, String name, float scale) {
        super(context, new DefaultedEntityGeoModel<T>(KoboldsDwarves.id(name)));
        withScale(scale);
        shadowRadius = 0.5f;
        addRenderLayer(new AutoGlowingGeoLayer<>(this));
    }
}
