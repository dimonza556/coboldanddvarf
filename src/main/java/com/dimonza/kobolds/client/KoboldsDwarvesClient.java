package com.dimonza.kobolds.client;

import com.dimonza.kobolds.Burrows;
import com.dimonza.kobolds.KoboldsDwarves;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.render.block.entity.BlockEntityRendererFactories;
import net.minecraft.client.render.entity.FlyingItemEntityRenderer;

public class KoboldsDwarvesClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        ScreenshotTest.register();
        DivingRenderer.register();
        GateScreen.register();
        EntityRendererRegistry.register(com.dimonza.kobolds.shroom.Shrooms.SHROOM, context -> new ShroomRenderer(context, false));
        EntityRendererRegistry.register(com.dimonza.kobolds.shroom.Shrooms.SPORELING, context -> new ShroomRenderer(context, true));
        EntityRendererRegistry.register(com.dimonza.kobolds.shroom.Shrooms.SNAIL, context -> new MobRenderer<>(context, "shroom_snail", 1.0f));
        EntityRendererRegistry.register(KoboldsDwarves.DWARF, context -> new MobRenderer<>(context, "dwarf", 0.85f));
        EntityRendererRegistry.register(KoboldsDwarves.KOBOLD, context -> new MobRenderer<>(context, "kobold", 0.9f));
        EntityRendererRegistry.register(KoboldsDwarves.DRILL, context -> new MobRenderer<>(context, "dwarf_drill", 1.0f));
        KoboldsDwarves.TRITONS.forEach((kind, type) -> EntityRendererRegistry.register(type,
                context -> new MobRenderer<>(context, "triton_" + kind.name().toLowerCase(java.util.Locale.ROOT), 0.85f)));
        EntityRendererRegistry.register(KoboldsDwarves.MECH_DOG, context -> new MobRenderer<>(context, "mech_dog", 1.0f));
        EntityRendererRegistry.register(KoboldsDwarves.SHOT, FlyingItemEntityRenderer::new);
        EntityRendererRegistry.register(Burrows.HOBBIT, HobbitRenderer::new);
        EntityRendererRegistry.register(com.dimonza.kobolds.Groves.ELF, ElfRenderer::new);
        EntityRendererRegistry.register(Burrows.MOUSE, context -> new MobRenderer<>(context, "pet_mouse", 0.75f));
        EntityRendererRegistry.register(Burrows.ROCKING_CHAIR, context -> new MobRenderer<>(context, "rocking_chair", 1.0f));
        BlockEntityRendererFactories.register(KoboldsDwarves.GEAR_ENTITY, context -> new GearRenderer());
    }
}
