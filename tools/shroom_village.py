"""The swamp village of the mushroom folk, the gate toadstool, their blocks, loot, names and worldgen.
build() gets make_resources' namespace."""
import json, math, random
from PIL import Image

W = 48          # the village is a square of this size; y0 is mud under the ground, y1 the ground, y2 the first free layer
C = 24


def state(st):
    s = st.S(); s.air_cells = set(); s.mobs = []; s.loot = {}
    return s


def put(s, x, y, z, b, **p):
    s.v[x, y, z] = (b, p)


def disc(cx, cz, r):
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            if d <= r + .3: yield x, z, d


def island(s, cx, cz, r, n, top='moss_block'):
    for x, z, d in disc(cx, cz, r):
        if not (0 <= x < W and 0 <= z < W) or d > r - n.random() * 1.2: continue
        put(s, x, 0, z, 'mud')
        roll = n.random()
        put(s, x, 1, z, top if roll < .76 else 'mycelium' if roll < .9 else 'mud' if roll < .95 else 'muddy_mangrove_roots')
        for y in range(2, 11): s.air_cells.add((x, y, z))


def plant(s, x, z, b):
    if (x, 2, z) not in s.v and s.v.get((x, 1, z), ('',))[0] in ('moss_block', 'mycelium'): put(s, x, 2, z, b)


def boardwalk(s, a, b):
    (x0, z0), (x1, z1) = a, b
    steps = max(abs(x1 - x0), abs(z1 - z0))
    for i in range(steps + 1):
        x, z = round(x0 + (x1 - x0) * i / steps), round(z0 + (z1 - z0) * i / steps)
        for dx, dz in ((0, 0), (1, 0), (0, 1)):
            here = (x + dx, 1, z + dz)
            if s.v.get(here, ('',))[0] in ('mangrove_planks', 'spruce_planks'): continue
            put(s, *here, 'mangrove_planks' if (x + z) % 4 else 'spruce_planks')
            if (x + z) % 5 == 0: put(s, here[0], 0, here[2], 'mangrove_log', axis='y')
            for y in range(2, 5):
                cell = (here[0], y, here[2])
                if cell not in s.v: s.air_cells.add(cell)


def lamp(s, x, z, block='shroomlight', h=2):
    for y in range(2, 2 + h): put(s, x, y, z, 'mushroom_stem')
    put(s, x, 2 + h, z, block)


def tiny(s, x, z, cap, h):
    """a knee- to head-high toadstool growing about the village"""
    for y in range(2, 2 + h): put(s, x, y, z, 'mushroom_stem')
    for ax, az, _ in disc(x, z, 1.2): put(s, ax, 2 + h, az, cap)
    put(s, x, 3 + h, z, cap)


def dome(s, cx, y, cz, radii, cap, dots, n, glow=()):
    for i, r in enumerate(radii):
        for x, z, d in disc(cx, cz, r):
            spot = dots and d > r - 1.3 and n.random() < .16
            put(s, x, y + i, z, 'mushroom_stem' if spot else cap)
    for gx, gz in glow:
        put(s, cx + gx, y, cz + gz, 'shroomlight')


def house(s, cx, cz, half, height, radii, cap, dots, side, n):
    """a toadstool house: stem walls without corners, a door on one side, lit from the ceiling"""
    dx, dz = dict(north=(0, -1), south=(0, 1), west=(-1, 0), east=(1, 0))[side]
    inward = dict(north='south', south='north', west='east', east='west')[side]
    for x in range(cx - half, cx + half + 1):
        for z in range(cz - half, cz + half + 1):
            edge_x, edge_z = abs(x - cx) == half, abs(z - cz) == half
            if edge_x and edge_z: continue
            put(s, x, 1, z, 'spruce_planks'); put(s, x, 0, z, 'mud')
            for y in range(2, 2 + height):
                if edge_x or edge_z:
                    window = y == 3 and (x == cx or z == cz)
                    put(s, x, y, z, 'yellow_stained_glass' if window else 'mushroom_stem')
                else:
                    s.air_cells.add((x, y, z))
    door = (cx + dx * half, cz + dz * half)
    put(s, door[0], 2, door[1], 'mangrove_door', facing=inward, half='lower', hinge='left', open='false', powered='false')
    put(s, door[0], 3, door[1], 'mangrove_door', facing=inward, half='upper', hinge='left', open='false', powered='false')
    for k in (1, 2):
        step = (door[0] + dx * k, door[1] + dz * k)
        if (step[0], 1, step[1]) not in s.v: put(s, step[0], 1, step[1], 'mangrove_planks')
        s.v.pop((step[0], 2, step[1]), None); s.v.pop((step[0], 3, step[1]), None)
        s.air_cells.update({(step[0], 2, step[1]), (step[0], 3, step[1])})
    for x, z, _ in disc(cx, cz, radii[0]):              # pale gills under the cap
        if (x, 2 + height, z) not in s.v: put(s, x, 2 + height, z, 'mushroom_stem')
    dome(s, cx, 2 + height, cz, radii, cap, dots, n)
    for x in range(cx - half + 1, cx + half):
        for z in range(cz - half + 1, cz + half):
            put(s, x, 2 + height, z, 'mushroom_stem')
    put(s, cx, 2 + height, cz, 'shroomlight')
    # a flared foot, lanterns under the brim and moss growing on the cap
    for ax in (-1, 1):
        for az in (-1, 1):
            foot = (cx + ax * half, cz + az * half)
            put(s, foot[0], 1, foot[1], 'mushroom_stem')
            put(s, foot[0], 2, foot[1], 'mushroom_stem')
    reach = half + 1
    for ax, az in ((dx * reach + dz * 2, dz * reach + dx * 2), (dx * reach - dz * 2, dz * reach - dx * 2),
                   (-dx * reach, -dz * reach), (dz * reach, dx * reach), (-dz * reach, -dx * reach)):
        x, z = cx + ax, cz + az
        if (x, 2 + height, z) in s.v and (x, 1 + height, z) not in s.v:
            put(s, x, 1 + height, z, 'soul_lantern' if (ax + az) % 2 else 'lantern', hanging='true')
            s.air_cells.discard((x, 1 + height, z))
    for x, z, _ in disc(cx, cz, radii[0]):
        for y in range(2 + height + len(radii), 2 + height, -1):
            if (x, y - 1, z) in s.v:
                if (x, y, z) not in s.v and n.random() < (.05 if dots else .14): put(s, x, y, z, 'moss_carpet')
                break


def gate(s, ox, oy, oz, n):
    """the travelling toadstool, 7 x 8 x 7, its door towards -z; also used by itself when one grows in play"""
    def at(x, y, z, b, **p): put(s, ox + x, oy + y, oz + z, b, **p)
    for x in range(1, 6):
        for z in range(1, 6):
            if x in (1, 5) and z in (1, 5): continue
            at(x, 0, z, 'spruce_planks')
            for y in range(1, 4):
                if x in (1, 5) or z in (1, 5):
                    at(x, y, z, 'purple_stained_glass' if y == 2 and (x == 3 or z == 3) else 'mushroom_stem')
                else:
                    s.air_cells.add((ox + x, oy + y, oz + z))
    at(3, 0, 3, 'kobolds_dwarves:spore_gate')
    at(3, 1, 1, 'mangrove_door', facing='south', half='lower', hinge='left', open='false', powered='false')
    at(3, 2, 1, 'mangrove_door', facing='south', half='upper', hinge='left', open='false', powered='false')
    for y in (1, 2): s.air_cells.add((ox + 3, oy + y, oz))
    for x, z, d in disc(3, 3, 3.2):
        if 0 <= x < 7 and 0 <= z < 7: at(x, 4, z, 'red_mushroom_block')
    for i, r in ((5, 2.6), (6, 1.8), (7, .8)):
        for x, z, d in disc(3, 3, r):
            at(x, i, z, 'mushroom_stem' if (x * 5 + z * 3 + i) % 7 == 0 else 'red_mushroom_block')
    at(3, 4, 3, 'shroomlight')
    for x, z in ((1, 0), (5, 0)):                        # lanterns under the brim, either side of the door
        if (ox + x, oy + 4, oz + z) not in s.v: at(x, 4, z, 'red_mushroom_block')
        at(x, 3, z, 'soul_lantern', hanging='true')


def village(st):
    s = state(st); n = random.Random(77)
    # islands: the square, the gate, two big houses, two little ones and the snail's meadow
    spots = dict(heart=(C, C, 9), gate=(C, 8, 7), witch=(9, C, 9), knight=(39, C, 8), red=(12, 39, 6), brown=(36, 39, 6), snail=(C, 41, 6))
    for name, (x, z, r) in spots.items(): island(s, x, z, r, n)
    for name, (x, z, r) in spots.items():
        if name != 'heart': boardwalk(s, (C, C), (x, z))
    for x, z in ((14, 14), (34, 14), (8, 12), (41, 36), (5, 32), (43, 11)): island(s, x, z, 3.2, n)

    # the heart of the mycelium on its mound, the bell, four lamps
    for x, z, d in disc(C, C, 3.4): put(s, x, 1, z, 'mycelium')
    for x, z, d in disc(C, C, 1.2): put(s, x, 2, z, 'mycelium')
    put(s, C, 3, C, 'kobolds_dwarves:mycelium_heart')
    for x, z in ((C - 2, C), (C + 2, C), (C, C - 2), (C, C + 2)): put(s, x, 2, z, 'shroomlight')
    put(s, C + 4, 2, C + 3, 'bell', attachment='floor', facing='north', powered='false')
    put(s, C - 4, 2, C + 3, 'composter')
    for x, z in ((C - 6, C - 5), (C + 6, C - 5), (C - 6, C + 5), (C + 6, C + 5)): lamp(s, x, z, h=3)

    # the gate; its door faces the square (+z), so build it facing -z and turn it half round
    g = state(st); gate(g, 0, 0, 0, n)
    ox, oz = C - 3, 5
    turn = dict(north='south', south='north', east='west', west='east')
    for (x, y, z), (b, p) in g.v.items():
        p = dict(p)
        if 'facing' in p: p['facing'] = turn[p['facing']]
        put(s, ox + 6 - x, 1 + y, oz + 6 - z, b, **p)
    for x, y, z in g.air_cells:
        cell = (ox + 6 - x, 1 + y, oz + 6 - z)
        s.v.pop(cell, None); s.air_cells.add(cell)

    # the witch: a great fly agaric with her cauldron and shelves
    house(s, 9, C, 4, 4, (6.6, 6.0, 4.8, 3.2, 1.6), 'red_mushroom_block', True, 'east', n)
    put(s, 7, 2, C - 2, 'water_cauldron', level='3'); put(s, 7, 1, C - 2, 'spruce_planks')
    put(s, 6, 2, C, 'brewing_stand', has_bottle_0='true', has_bottle_1='false', has_bottle_2='true')
    put(s, 7, 2, C + 2, 'bookshelf'); put(s, 7, 3, C + 2, 'potted_red_mushroom')
    put(s, 9, 2, C - 3, 'barrel', facing='up'); s.loot[9, 2, C - 3] = 'shroom'
    put(s, 9, 2, C + 3, 'composter')
    s.air_cells -= set(s.v)
    s.mobs.append(('shroom', 10, 2, C, {'Role': 0}))
    # the knight: a stout porcini
    house(s, 39, C, 4, 4, (6.2, 6.2, 5.2, 3.4), 'brown_mushroom_block', False, 'west', n)
    put(s, 41, 2, C - 2, 'red_bed', facing='east', part='head'); put(s, 40, 2, C - 2, 'red_bed', facing='east', part='foot')
    put(s, 42, 2, C, 'grindstone', face='floor', facing='west')
    put(s, 41, 2, C + 2, 'barrel', facing='up'); s.loot[41, 2, C + 2] = 'shroom'
    s.mobs.append(('shroom', 38, 2, C, {'Role': 1}))
    s.mobs.append(('shroom', 32, 2, C + 4, {'Role': 1}))
    # two little houses for the sporelings
    for (hx, hz), cap, role, bed in (((12, 39), 'red_mushroom_block', 0, 'pink_bed'), ((36, 39), 'brown_mushroom_block', 1, 'lime_bed')):
        house(s, hx, hz, 3, 3, (4.6, 4.0, 2.6, 1.2), cap, role == 0, 'north', n)
        put(s, hx - 2, 2, hz + 1, bed, facing='south', part='foot'); put(s, hx - 2, 2, hz + 2, bed, facing='south', part='head')
        put(s, hx + 2, 2, hz + 2, 'barrel', facing='up'); s.loot[hx + 2, 2, hz + 2] = 'shroom'
        s.mobs.append(('sporeling', hx, 2, hz, {'Role': role}))
        s.mobs.append(('sporeling', hx + (4 if role == 0 else -4), 2, hz - 6, {'Role': 1 - role}))
    s.mobs.append(('sporeling', C - 4, 2, C - 3, {'Role': 0}))
    s.mobs.append(('shroom', C + 3, 2, C - 4, {'Role': 0}))
    s.mobs.append(('shroom_snail', C - 1, 2, 42, {}))

    # toadstools, ferns and lily pads everywhere else
    for x, z, cap, h in ((17, 19, 'red_mushroom_block', 2), (31, 18, 'brown_mushroom_block', 3), (18, 31, 'brown_mushroom_block', 1),
                         (30, 31, 'red_mushroom_block', 2), (14, 14, 'red_mushroom_block', 4), (34, 14, 'brown_mushroom_block', 4),
                         (5, 32, 'red_mushroom_block', 3), (43, 11, 'red_mushroom_block', 3), (41, 36, 'brown_mushroom_block', 2),
                         (8, 12, 'brown_mushroom_block', 2)):
        tiny(s, x, z, cap, h)
    for _ in range(420):
        x, z = n.randrange(W), n.randrange(W)
        plant(s, x, z, n.choice(('red_mushroom', 'brown_mushroom', 'brown_mushroom', 'fern', 'fern', 'grass', 'azalea')))
    for _ in range(140):
        x, z = n.randrange(W), n.randrange(W)
        if not any((x, y, z) in s.v for y in range(0, 3)) and math.hypot(x - C, z - C) < 22:
            put(s, x, 2, z, 'lily_pad')
    s.air_cells -= set(s.v)
    s.air_cells = {p for p in s.air_cells if all(v >= 0 for v in p)}
    return s


# ------------------------------------------------------------------ block and item pictures

def _picture(path, pixel):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); r = random.Random(sum(map(ord, path)))
    for x in range(16):
        for y in range(16):
            c = pixel(x, y)
            if c:
                k = 1 + r.uniform(-.07, .07)
                im.putpixel((x, y), tuple(max(0, min(255, int(v * k))) for v in c) + (255,))
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)


def pictures(assets):
    def gate_top(x, y):
        d = math.hypot(x - 7.5, y - 7.5); a = math.atan2(y - 7.5, x - 7.5)
        if d < 1.6: return (255, 246, 200)
        if d < 7.6: return (190, 130, 255) if math.sin(a * 3 + d * 1.3) > .25 else (110, 60, 160)
        return (210, 196, 166)
    _picture(f'{assets}/textures/block/spore_gate_top.png', gate_top)
    def heart(x, y):
        vein = abs(math.sin(x * .9 + math.sin(y * .7) * 2)) < .22 or abs(math.sin(y * .8 + math.sin(x * .6) * 2)) < .18
        if math.hypot(x - 7.5, y - 7.5) < 3: return (182, 255, 106)
        return (236, 226, 200) if vein else (112, 84, 110)
    _picture(f'{assets}/textures/block/mycelium_heart.png', heart)
    def sprout(x, y):
        if 2 <= y <= 7 and abs(x - 7.5) <= y - 1: return (247, 241, 225) if (x, y) in ((6, 4), (10, 6), (5, 7), (8, 3)) else (196, 38, 31)
        if 8 <= y <= 12 and 5 <= x <= 10: return (43, 27, 18) if y == 10 and x in (6, 9) else (238, 220, 188)
        if 13 <= y <= 15 and 4 <= x <= 11: return (107, 74, 44)
    _picture(f'{assets}/textures/item/shroom_sprout.png', sprout)


# ------------------------------------------------------------------ everything else

def build(G):
    st, save, write, item, chest, NS, A, D = (G[k] for k in ('st', 'save', 'write', 'item', 'chest', 'NS', 'A', 'D'))
    drop = G['drop']
    import shrooms
    shrooms.views(A)

    for name, s in (('shroom_village', village(st)),):
        s.inside = s.air_cells
        save(s, f'{D}/structures/{name}.nbt', s.mobs)
    s = state(st); gate(s, 0, 0, 0, random.Random(1)); s.inside = s.air_cells - set(s.v)
    save(s, f'{D}/structures/shroom_gate.nbt')

    pictures(A)
    top, side = f'{NS}:block/spore_gate_top', 'minecraft:block/mushroom_stem'
    write(f'{A}/models/block/spore_gate.json', {"parent": "minecraft:block/cube_column", "textures": {"end": top, "side": side}})
    write(f'{A}/models/block/mycelium_heart.json', {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/mycelium_heart"}})
    for name in ('spore_gate', 'mycelium_heart'):
        write(f'{A}/blockstates/{name}.json', {"variants": {"": {"model": f"{NS}:block/{name}"}}})
        write(f'{A}/models/item/{name}.json', {"parent": f"{NS}:block/{name}"})
        write(f'{D}/loot_tables/blocks/{name}.json', {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{name}"}],
                                                      "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    write(f'{A}/models/item/shroom_sprout.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/shroom_sprout"}})
    for who in ('shroom', 'sporeling', 'shroom_snail'):
        write(f'{A}/models/item/{who}_spawn_egg.json', {"parent": "minecraft:item/template_spawn_egg"})
    write(f'{D}/loot_tables/entities/shroom.json', {"type": "minecraft:entity", "pools": [drop("minecraft:red_mushroom", 0, 2), drop("minecraft:brown_mushroom", 0, 2)]})
    write(f'{D}/loot_tables/entities/sporeling.json', {"type": "minecraft:entity", "pools": [drop("minecraft:bone_meal", 0, 2)]})
    write(f'{D}/loot_tables/entities/shroom_snail.json', {"type": "minecraft:entity", "pools": [drop("minecraft:slime_ball", 2, 5)]})
    chest('shroom', (3, 6), [item('red_mushroom', 10, 2, 7), item('brown_mushroom', 10, 2, 7), item('bone_meal', 9, 3, 10), item('slime_ball', 8, 1, 5),
                             item('mushroom_stew', 7), item('glow_berries', 6, 2, 8), item('emerald', 4, 1, 3), item('glass_bottle', 4, 1, 4)],
          [item('diamond', 6, 1, 2), item('golden_carrot', 8, 2, 5), item('name_tag', 4)])

    names = {
        'ru_ru': {
            'entity.%s.shroom': 'Грибной житель', 'entity.%s.sporeling': 'Грибочек', 'entity.%s.shroom_snail': 'Ездовая улитка',
            'item.%s.shroom_spawn_egg': 'Яйцо призыва: грибной житель', 'item.%s.sporeling_spawn_egg': 'Яйцо призыва: грибочек',
            'item.%s.shroom_snail_spawn_egg': 'Яйцо призыва: ездовая улитка', 'item.%s.shroom_sprout': 'Росток грибницы',
            'block.%s.spore_gate': 'Споровый портал', 'block.%s.mycelium_heart': 'Сердце грибницы',
            'message.%s.gate_grown': 'Рядом вырос грибной портал! Открой дверь и заходи.',
            'message.%s.gate_known': 'Грибница рассказала тебе про здешний грибной портал.',
            'message.%s.gate_gone': 'Этот портал больше не отвечает',
            'message.%s.heart_hungry': 'Грибница ест костную муку, грибы и гнилую плоть',
            'message.%s.heart_full': 'Грибница сыта, приходи завтра', 'message.%s.heart_alone': 'Рядом нет грибного народа',
            'message.%s.heart_fed': 'Грибница довольна. Дружба с грибами: %%s',
            'message.%s.sprout': 'Грибница подарила тебе росток. Посади его у дома.',
            'gate.%s.title': 'Куда идём?', 'gate.%s.stay': 'Остаться', 'gate.%s.way': '%%s: %%s блоков, %%s',
            'gate.%s.none': 'Других грибных порталов ты пока не знаешь.', 'gate.%s.hint': 'Подружись с другой деревней, и там вырастет свой.',
            'gate.%s.kind.shroom': 'Грибная деревня', 'gate.%s.kind.dwarf': 'Деревня дворфов', 'gate.%s.kind.elf': 'Деревня эльфов',
            'gate.%s.kind.hobbit': 'Норы хоббитов', 'gate.%s.kind.triton': 'Деревня тритонов', 'gate.%s.kind.wild': 'Одинокий гриб'},
        'en_us': {
            'entity.%s.shroom': 'Mushroom Folk', 'entity.%s.sporeling': 'Sporeling', 'entity.%s.shroom_snail': 'Riding Snail',
            'item.%s.shroom_spawn_egg': 'Spawn Egg: Mushroom Folk', 'item.%s.sporeling_spawn_egg': 'Spawn Egg: Sporeling',
            'item.%s.shroom_snail_spawn_egg': 'Spawn Egg: Riding Snail', 'item.%s.shroom_sprout': 'Mycelium Sprout',
            'block.%s.spore_gate': 'Spore Gate', 'block.%s.mycelium_heart': 'Mycelium Heart',
            'message.%s.gate_grown': 'A mushroom gate has grown nearby! Open the door and step in.',
            'message.%s.gate_known': 'The mycelium told you about the gate here.',
            'message.%s.gate_gone': 'That gate no longer answers',
            'message.%s.heart_hungry': 'The mycelium eats bone meal, mushrooms and rotten flesh',
            'message.%s.heart_full': 'The mycelium is full, come back tomorrow', 'message.%s.heart_alone': 'No mushroom folk nearby',
            'message.%s.heart_fed': 'The mycelium is pleased. Friendship: %%s',
            'message.%s.sprout': 'The mycelium gave you a sprout. Plant it at home.',
            'gate.%s.title': 'Where to?', 'gate.%s.stay': 'Stay', 'gate.%s.way': '%%s: %%s blocks, %%s',
            'gate.%s.none': 'You know no other mushroom gates yet.', 'gate.%s.hint': 'Befriend another village and one will grow there.',
            'gate.%s.kind.shroom': 'Mushroom village', 'gate.%s.kind.dwarf': 'Dwarf village', 'gate.%s.kind.elf': 'Elven village',
            'gate.%s.kind.hobbit': 'Hobbit burrows', 'gate.%s.kind.triton': 'Triton village', 'gate.%s.kind.wild': 'A lonely toadstool'}}
    sides = {'ru_ru': ('север', 'северо-восток', 'восток', 'юго-восток', 'юг', 'юго-запад', 'запад', 'северо-запад'),
             'en_us': ('north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west')}
    for lang, table in names.items():
        p = f'{A}/lang/{lang}.json'; t = json.load(open(p))
        t.update({k % NS: v.replace('%%', '%') for k, v in table.items()})
        for key, word in zip(('n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw'), sides[lang]): t[f'gate.{NS}.side.{key}'] = word
        write(p, t)

    write(f'{D}/tags/worldgen/biome/has_shroom_village.json', {"replace": False, "values": ["minecraft:swamp", "minecraft:mangrove_swamp"]})
    write(f'{D}/worldgen/template_pool/shroom_village.json', {"fallback": "minecraft:empty", "elements": [{"weight": 1, "element": {
        "element_type": "minecraft:single_pool_element", "location": f"{NS}:shroom_village", "projection": "rigid", "processors": "minecraft:empty"}}]})
    write(f'{D}/worldgen/structure/shroom_village.json', {"type": "minecraft:jigsaw", "biomes": f"#{NS}:has_shroom_village",
        "step": "surface_structures", "spawn_overrides": {}, "terrain_adaptation": "none", "start_pool": f"{NS}:shroom_village", "size": 1,
        "start_height": {"absolute": -1}, "project_start_to_heightmap": "WORLD_SURFACE_WG", "max_distance_from_center": 80, "use_expansion_hack": False})
    write(f'{D}/worldgen/structure_set/shroom_village.json', {"structures": [{"structure": f"{NS}:shroom_village", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 22, "separation": 8, "salt": 73019245}})
