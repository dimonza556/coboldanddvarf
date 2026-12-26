package com.dimonza.kobolds.entity;

import net.minecraft.entity.LivingEntity;

/** Something that can swing a weapon up close and shoot from a distance. */
public interface Fighter {
    void playAction(String name);

    void shootAt(LivingEntity target);
}
