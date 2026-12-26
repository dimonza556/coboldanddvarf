package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.block.GearBlock;
import com.dimonza.kobolds.block.GearBlockEntity;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoBlockRenderer;

public class GearRenderer extends GeoBlockRenderer<GearBlockEntity> {
    public GearRenderer() {
        super(new Model());
    }

    @Override
    public boolean rendersOutsideBoundingBox(GearBlockEntity gear) {
        return true;
    }

    private static class Model extends GeoModel<GearBlockEntity> {
        @Override
        public Identifier getModelResource(GearBlockEntity gear) {
            return KoboldsDwarves.id("geo/block/gear_" + gear.getCachedState().get(GearBlock.SIZE) + ".geo.json");
        }

        @Override
        public Identifier getTextureResource(GearBlockEntity gear) {
            String name = Registries.BLOCK.getId(gear.getCachedState().getBlock()).getPath();
            return KoboldsDwarves.id("textures/block/" + name + ".png");
        }

        @Override
        public Identifier getAnimationResource(GearBlockEntity gear) {
            return KoboldsDwarves.id("animations/block/gear.animation.json");
        }
    }
}
