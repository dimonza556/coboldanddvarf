package com.dimonza.kobolds.client;

import com.dimonza.kobolds.shroom.Gates;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** The list of friendly villages shown inside a gate toadstool. */
public class GateScreen extends Screen {
    private static final int PER_PAGE = 7, WIDTH = 240;

    public record Way(BlockPos pos, String kind) {
    }

    private final List<Way> ways;
    private int page;

    public GateScreen(List<Way> ways) {
        super(Text.translatable("gate.kobolds_dwarves.title"));
        this.ways = new ArrayList<>(ways);
    }

    public static void register() {
        ClientPlayNetworking.registerGlobalReceiver(Gates.OPEN, (client, handler, buf, sender) -> {
            int count = buf.readVarInt();
            List<Way> ways = new ArrayList<>();
            for (int i = 0; i < count; i++) ways.add(new Way(buf.readBlockPos(), buf.readString()));
            client.execute(() -> client.setScreen(new GateScreen(ways)));
        });
    }

    @Override
    protected void init() {
        if (client == null || client.player == null) return;
        BlockPos here = client.player.getBlockPos();
        ways.sort(Comparator.comparingDouble(way -> way.pos().getSquaredDistance(here)));
        int x = width / 2 - WIDTH / 2, y = height / 2 - PER_PAGE * 12;
        for (int i = page * PER_PAGE; i < Math.min(ways.size(), (page + 1) * PER_PAGE); i++) {
            Way way = ways.get(i);
            addDrawableChild(ButtonWidget.builder(label(way, here), button -> choose(way)).dimensions(x, y, WIDTH, 20).build());
            y += 24;
        }
        int bottom = height / 2 + PER_PAGE * 12 + 6;
        if (ways.size() > PER_PAGE) {
            addDrawableChild(ButtonWidget.builder(Text.literal(">>"), button -> {
                page = (page + 1) % ((ways.size() + PER_PAGE - 1) / PER_PAGE);
                clearAndInit();
            }).dimensions(x + WIDTH - 40, bottom, 40, 20).build());
        }
        addDrawableChild(ButtonWidget.builder(Text.translatable("gate.kobolds_dwarves.stay"), button -> close())
                .dimensions(width / 2 - 60, bottom, 120, 20).build());
    }

    private static Text label(Way way, BlockPos here) {
        int dx = way.pos().getX() - here.getX(), dz = way.pos().getZ() - here.getZ();
        String[] sides = {"n", "ne", "e", "se", "s", "sw", "w", "nw"};
        int side = Math.floorMod((int) Math.round(Math.atan2(dx, -dz) / (Math.PI / 4)), 8);
        return Text.translatable("gate.kobolds_dwarves.way", Text.translatable("gate.kobolds_dwarves.kind." + way.kind()),
                (int) Math.sqrt(dx * (double) dx + dz * (double) dz), Text.translatable("gate.kobolds_dwarves.side." + sides[side]));
    }

    private void choose(Way way) {
        PacketByteBuf buf = PacketByteBufs.create();
        buf.writeBlockPos(way.pos());
        ClientPlayNetworking.send(Gates.TRAVEL, buf);
        close();
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        renderBackground(context);
        context.drawCenteredTextWithShadow(textRenderer, title, width / 2, height / 2 - PER_PAGE * 12 - 22, 0xffe9a8);
        if (ways.isEmpty()) {
            context.drawCenteredTextWithShadow(textRenderer, Text.translatable("gate.kobolds_dwarves.none"), width / 2, height / 2 - 30, 0xd0d0d0);
            context.drawCenteredTextWithShadow(textRenderer, Text.translatable("gate.kobolds_dwarves.hint"), width / 2, height / 2 - 16, 0xa0a0a0);
        }
        super.render(context, mouseX, mouseY, delta);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
