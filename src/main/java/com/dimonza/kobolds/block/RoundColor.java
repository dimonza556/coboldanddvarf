package com.dimonza.kobolds.block;

import net.minecraft.util.StringIdentifiable;

public enum RoundColor implements StringIdentifiable {
    GREEN, BLUE, RED, YELLOW;

    @Override
    public String asString() {
        return name().toLowerCase(java.util.Locale.ROOT);
    }
}
