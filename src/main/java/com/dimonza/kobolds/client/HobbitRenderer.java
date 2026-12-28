package com.dimonza.kobolds.client;

import com.dimonza.kobolds.KoboldsDwarves;
import com.dimonza.kobolds.entity.HobbitEntity;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.util.Identifier;

/** Hobbits come with three colours of hair and waistcoat. */
public class HobbitRenderer extends MobRenderer<HobbitEntity> {
    private static final Identifier[] LOOKS = {KoboldsDwarves.id("textures/entity/hobbit.png"),
            KoboldsDwarves.id("textures/entity/hobbit_b.png"), KoboldsDwarves.id("textures/entity/hobbit_c.png")};
    private static final Identifier[] GREY = {KoboldsDwarves.id("textures/entity/hobbit_old.png"),
            KoboldsDwarves.id("textures/entity/hobbit_old_b.png")};

    public HobbitRenderer(EntityRendererFactory.Context context) {
        super(context, "hobbit", 1.0f);
        shadowRadius = 0.35f;
    }

    @Override
    public Identifier getTextureLocation(HobbitEntity hobbit) {
        if (hobbit.isOld()) return GREY[Math.floorMod(hobbit.getUuid().hashCode(), GREY.length)];
        return LOOKS[Math.floorMod(hobbit.getUuid().hashCode(), LOOKS.length)];
    }
}
