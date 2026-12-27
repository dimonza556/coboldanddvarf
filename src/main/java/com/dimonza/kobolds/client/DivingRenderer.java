package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.item.DivingGear;
import net.fabricmc.fabric.api.client.rendering.v1.ArmorRenderer;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.util.Identifier;

/** Real 3D goggles on the face and two tanks on the back instead of flat armour paint. */
public final class DivingRenderer {
    private static final Identifier TEXTURE = KoboldsDwarves.id("textures/armor/diving.png");

    public static void register() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();
        // head space: the face is at z = -4, y runs from -8 (top) to 0
        root.addChild("goggles", ModelPartBuilder.create()
                .uv(0, 0).cuboid(-4.5f, -5.5f, -5.5f, 4, 3, 1)      // left lens frame
                .uv(0, 0).cuboid(0.5f, -5.5f, -5.5f, 4, 3, 1)       // right lens frame
                .uv(12, 0).cuboid(-0.5f, -4.5f, -5.25f, 1, 1, 1)    // bridge
                .uv(0, 8).cuboid(-4.6f, -4.6f, -4.6f, 9.2f, 1.2f, 9.2f), ModelTransform.NONE); // strap
        // body space: the back is at z = +2, y runs from 0 (neck) to 12
        root.addChild("tanks", ModelPartBuilder.create()
                .uv(0, 24).cuboid(-3.75f, 1.5f, 2.2f, 3, 9, 3)
                .uv(0, 24).cuboid(0.75f, 1.5f, 2.2f, 3, 9, 3)
                .uv(16, 24).cuboid(-3f, 0.3f, 2.9f, 1.5f, 1.2f, 1.5f)
                .uv(16, 24).cuboid(1.5f, 0.3f, 2.9f, 1.5f, 1.2f, 1.5f)
                .uv(24, 24).cuboid(-3f, 0.0f, 3.2f, 6, 0.5f, 0.8f)   // hose
                .uv(40, 0).cuboid(-4.2f, 3f, -2.3f, 8.4f, 1, 7.7f)   // straps
                .uv(40, 0).cuboid(-4.2f, 8f, -2.3f, 8.4f, 1, 7.7f), ModelTransform.NONE);
        ModelPart model = TexturedModelData.of(data, 64, 64).createModel();
        ModelPart goggles = model.getChild("goggles"), tanks = model.getChild("tanks");

        ArmorRenderer.register((matrices, buffers, stack, entity, slot, light, context) -> {
            ModelPart part = stack.isOf(DivingGear.GOGGLES) ? goggles : tanks;
            part.copyTransform(part == goggles ? context.head : context.body);
            part.render(matrices, buffers.getBuffer(RenderLayer.getEntityCutoutNoCull(TEXTURE)), light, OverlayTexture.DEFAULT_UV);
        }, DivingGear.GOGGLES, DivingGear.SCUBA);
    }
}
