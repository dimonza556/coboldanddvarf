"""The templates of the elven village, its loot, names and worldgen. build() gets make_resources' namespace."""
import json, math, random
import elf_great

TRUNK = 14
HEIGHT = {'elf_tree_elder': 14, 'elf_song': 11, 'elf_tree_archer': 11, 'elf_tree_garden': 10, 'elf_tree_workshop': 12}

def tree(st, kind):
    """A great tree: winding stair, round platform and on it a pavilion (or, for singing, only the open sky).
    y 0 is the first layer above ground, the trunk stands at (TRUNK, *, TRUNK)."""
    s = st.S(); n = random.Random(sum(map(ord, kind))); air = set(); mobs = []
    T, H = TRUNK, HEIGHT[kind]
    def put(x, y, z, b, **p): s.v[x, y, z] = (b, p); air.discard((x, y, z))
    def free(x, y, z, b, **p):
        if (x, y, z) not in s.v: put(x, y, z, b, **p)
    def clear(x, y, z): s.v.pop((x, y, z), None); air.add((x, y, z))
    def disc(cx, cz, r):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                if math.hypot(x - cx, z - cz) <= r: yield x, z, math.hypot(x - cx, z - cz)
    def leaves(cx, cy, cz, rx, ry):
        for x, z, _ in disc(cx, cz, rx):
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                d = ((x - cx) ** 2 + (z - cz) ** 2) / rx ** 2 + ((y - cy) / ry) ** 2
                if d < 1 + n.uniform(-.3, .05) and x >= 0 and z >= 0:
                    free(x, y, z, 'flowering_azalea_leaves' if n.random() < .06 else 'azalea_leaves' if (x + z) % 3 else 'oak_leaves', persistent='true')
    def vines(cy, r, count):
        for _ in range(count):
            x, z = T + n.randint(-r, r), T + n.randint(-r, r)
            for y in range(cy - 4, cy + 8):
                if (x, y, z) in s.v and 'leaves' in s.v[x, y, z][0] and (x, y - 1, z) not in s.v:
                    cells = []
                    for k in range(1, n.randint(3, 5)):
                        if (x, y - k, z) in s.v: break
                        cells.append(y - k)
                    for i, yy in enumerate(cells):
                        if i == len(cells) - 1: put(x, yy, z, 'cave_vines', berries=str(n.random() < .5).lower(), age='25')
                        else: put(x, yy, z, 'cave_vines_plant', berries=str(n.random() < .3).lower())
                    break
    # trunk with spreading roots
    for y in range(0, H + 10):
        r = 2.3 if y < 2 else 1.6 if y < H + 5 else 1.0
        for x, z, _ in disc(T, T, r): put(x, y, z, 'dark_oak_log', axis='y')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in range(2, 4 + n.randint(0, 1)):
            for y in range(0, max(1, 4 - k)): put(T + dx * k, y, T + dz * k, 'dark_oak_log', axis='x' if dx else 'z')
    # platform
    for x, z, d in disc(T, T, 7.3):
        if (x, H, z) not in s.v:
            if d > 6.2: put(x, H, z, 'stripped_birch_wood', axis='x')
            else: put(x, H, z, 'birch_planks')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(2, 7): put(T + dx * k, H - max(1, 6 - k), T + dz * k, 'stripped_dark_oak_log', axis='x' if dx else 'z')
    for x, z, d in disc(T, T, 7.3):
        if d > 6.2: put(x, H + 1, z, 'birch_fence', east='false', west='false', north='false', south='false')
    for x, y, z in list(s.v):                                                # join the railing up
        if s.v[x, y, z][0] == 'birch_fence':
            for side, (dx, dz) in dict(east=(1, 0), west=(-1, 0), south=(0, 1), north=(0, -1)).items():
                if s.v.get((x + dx, y, z + dz), ('',))[0] == 'birch_fence': s.v[x, y, z][1][side] = 'true'
    wall = [(x, z, d) for x, z, d in disc(T, T, 4.6) if d > 3.5]
    posts = [(T + dx, T + dz) for dx, dz in ((4, 2), (2, 4), (-2, 4), (-4, 2), (-4, -2), (-2, -4), (2, -4), (4, -2))]
    def pavilion(height, glass):
        for x, z, d in wall:
            door = z < T and abs(x - T) < 2 or x > T and abs(z - T) < 2
            for y in range(H + 1, H + height):
                if (x, z) in posts: put(x, y, z, 'stripped_birch_log', axis='y')
                elif not door:
                    if y == H + 1: put(x, y, z, 'birch_planks')
                    elif y < H + height - 1: put(x, y, z, glass[(x + z) % 3 == 0])
                    else: put(x, y, z, 'birch_slab', type='top')
                elif y == H + height - 1: put(x, y, z, 'birch_slab', type='top')
    def spire(base, block, cap):
        for i, r in enumerate((6.2, 5.2, 4.1, 3.1, 2.3, 1.5)):
            for x, z, d in disc(T, T, r):
                if d <= r - 1.6: continue
                f = ('east' if x < T else 'west') if abs(x - T) > abs(z - T) else ('south' if z < T else 'north')
                put(x, base + i, z, block, facing=f, half='bottom')
        for y in (base + 6, base + 7): put(T, y, T, cap)
        put(T, base + 8, T, 'end_rod', facing='up')
    def eaves(y, kind_='soul_lantern'):
        for x, z in posts:
            lx, lz = T + (x - T) * 3 // 2, T + (z - T) * 3 // 2
            drop = 1 + (x + z) % 2
            for k in range(1, drop): put(lx, y - k, lz, 'chain', axis='y')
            put(lx, y - drop, lz, kind_, hanging='true')
    def elf(role, dx, dz, child=False):
        mobs.append(('elf_child' if child else 'elf', T + dx, H + 1, T + dz, {'Role': role}))
    if kind == 'elf_tree_archer':
        pavilion(5, ('light_blue_stained_glass', 'yellow_stained_glass'))
        spire(H + 5, 'oxidized_cut_copper_stairs', 'oxidized_copper'); eaves(H + 5)
        put(T - 3, H + 1, T, 'fletching_table'); put(T - 2, H + 1, T + 2, 'barrel', facing='up'); put(T - 2, H + 2, T + 2, 'lantern', hanging='false')
        put(T + 1, H + 1, T + 3, 'green_bed', facing='west', part='foot'); put(T, H + 1, T + 3, 'green_bed', facing='west', part='head')
        elf(0, 5, 3); elf(1, -3, 1)
    elif kind == 'elf_tree_garden':
        pavilion(4, ('pink_stained_glass', 'white_stained_glass'))
        leaves(T, H + 5, T, 5.6, 2.6)                                       # a living roof
        eaves(H + 4)
        put(T - 3, H + 1, T, 'composter'); put(T - 3, H + 1, T + 1, 'potted_allium'); put(T - 2, H + 1, T + 2, 'potted_blue_orchid')
        put(T + 1, H + 1, T + 3, 'pink_bed', facing='west', part='foot'); put(T, H + 1, T + 3, 'pink_bed', facing='west', part='head')
        for x, z, f in ((T - 5, T + 1, 'flowering_azalea'), (T - 4, T - 3, 'potted_lily_of_the_valley'), (T + 2, T + 5, 'potted_azure_bluet'),
                        (T - 2, T + 5, 'potted_allium'), (T - 5, T - 1, 'potted_cornflower')):
            put(x, H + 1, z, f)
        elf(1, 5, 3); elf(1, -5, 3); elf(1, -3, -1, child=True)
    elif kind == 'elf_tree_workshop':
        pavilion(5, ('glass', 'lime_stained_glass'))
        spire(H + 5, 'spruce_stairs', 'spruce_planks'); eaves(H + 5, 'lantern')
        put(T - 3, H + 1, T - 1, 'loom', facing='east'); put(T - 3, H + 1, T + 1, 'crafting_table'); put(T - 2, H + 1, T + 2, 'fletching_table')
        put(T - 1, H + 1, T + 3, 'barrel', facing='up'); put(T - 1, H + 2, T + 3, 'potted_fern')
        put(T + 1, H + 1, T + 3, 'barrel', facing='north'); s.loot = {(T + 1, H + 1, T + 3): 'elf'}
        put(T + 1, H + 1, T - 3, 'bookshelf'); put(T + 1, H + 2, T - 3, 'lantern', hanging='false')
        elf(0, 5, -3); elf(0, -3, 0)
    elif kind == 'elf_tree_elder':
        pavilion(6, ('purple_stained_glass', 'light_blue_stained_glass'))
        spire(H + 6, 'dark_prismarine_stairs', 'dark_prismarine'); eaves(H + 6)
        put(T - 3, H + 1, T, 'lectern', facing='east'); put(T - 2, H + 1, T + 2, 'bookshelf'); put(T - 2, H + 2, T + 2, 'bookshelf')
        put(T, H + 1, T + 3, 'bookshelf'); put(T - 1, H + 1, T + 3, 'bookshelf'); put(T - 1, H + 2, T + 3, 'amethyst_cluster', facing='up')
        put(T + 2, H + 1, T + 2, 'barrel', facing='up'); s.loot = {(T + 2, H + 1, T + 2): 'elf'}
        put(T + 1, H + 1, T - 3, 'amethyst_block'); put(T + 1, H + 2, T - 3, 'amethyst_cluster', facing='up')
        elf(2, 5, 3); elf(1, -5, 2); elf(0, 3, -5)
    else:                                                                   # the singing platform, open to the sky
        put(T - 4, H + 1, T + 1, 'bell', attachment='floor', facing='east', powered='false')
        for a in range(20, 341, 24):
            x, z = round(T + math.cos(math.radians(a)) * 5.4), round(T + math.sin(math.radians(a)) * 5.4)
            if x > T + 3 and abs(z - T) < 2 or z < T - 3 and abs(x - T) < 3 or math.hypot(x - T + 4, z - T - 1) < 2: continue
            f = ('west' if x < T else 'east') if abs(x - T) > abs(z - T) else ('north' if z < T else 'south')
            put(x, H + 1, z, 'birch_stairs', facing=f, half='bottom')
        for x, z in posts:
            for y in range(H + 1, H + 4): put(x, y, z, 'birch_fence', east='false', west='false', north='false', south='false')
            put(x, H + 4, z, 'soul_lantern', hanging='false')
        put(T + 3, H + 1, T + 3, 'jukebox')
        elf(1, -2, 3); elf(1, 2, 3); elf(2, -3, -2); elf(1, 3, -2, child=True)
    # the winding stair, from the ground up through the planks
    steps = H * 2
    for i in range(steps):
        a = math.pi * 1.5 - (steps - 1 - i) * .235
        y = i // 2
        half = 'bottom' if i % 2 == 0 else 'top'
        cells = {(round(T + math.cos(a) * r), round(T + math.sin(a) * r)) for r in (3.0, 3.5, 4.0, 4.5, 5.0)}
        for x, z in cells:
            if i % 2 == 0: y_, t_ = i // 2, 'bottom'
            else: y_, t_ = i // 2, 'top'
            if (x, y_, z) in s.v and s.v[x, y_, z][0] == 'spruce_slab' and s.v[x, y_, z][1]['type'] != t_: put(x, y_, z, 'spruce_planks')
            elif (x, y_, z) not in s.v or s.v[x, y_, z][0] != 'spruce_planks': put(x, y_, z, 'spruce_slab', type=t_)
            for up in range(1, 4):
                if y_ + up <= H + 3 and s.v.get((x, y_ + up, z), ('',))[0] not in ('spruce_slab', 'spruce_planks', 'dark_oak_log'):
                    clear(x, y_ + up, z)
        x, z = round(T + math.cos(a) * 5.9), round(T + math.sin(a) * 5.9)
        if i % 2 == 0 and i < steps - 5 and (x, i // 2 + 1, z) not in s.v:
            put(x, i // 2, z, 'spruce_planks'); put(x, i // 2 + 1, z, 'birch_fence', east='false', west='false', north='false', south='false')
            if i % 8 == 4: put(x, i // 2 + 2, z, 'soul_lantern', hanging='false')
    # crowns, high above the roof
    top = H + (2 if kind == 'elf_tree_elder' else 0)
    for dx, dy, dz, rx, ry in ((-7, 10, 2, 5.5, 3), (6, 12, 5, 6, 3.2), (-1, 14, 7, 6.5, 3.2), (4, 13, -6, 4.2, 2.4), (-6, 13, -4, 4, 2.4)):
        leaves(T + dx, top + dy, T + dz, rx, ry)
    for dx, dy, dz in ((-1, 0, 0), (1, 1, 1), (0, 3, 1), (1, 2, -1), (-1, 2, -1)):
        for k in range(1, 7): free(T + dx * k, top + 6 + dy + k // 2, T + dz * k, 'dark_oak_log', axis='y')
    vines(top + 11, 12, 80)
    for x, z, d in disc(T, T, 6.2):                                         # nothing may grow into the living space
        for y in range(H + 1, H + 4):
            if (x, y, z) not in s.v: air.add((x, y, z))
    s.inside = {c for c in air if c not in s.v}
    return s, mobs

def shooting_range(st):
    """x 0..8, z 0..22 on the ground: shoot from the line at z 4 towards the butts at z 16..20. y 0 is the ground."""
    s = st.S()
    def put(x, y, z, b, **p): s.v[x, y, z] = (b, p)
    for x in range(9):
        for z in range(23):
            put(x, 0, z, 'moss_block' if 2 <= x <= 6 else 'grass_block')
    for x in range(1, 8): put(x, 0, 4, 'stripped_birch_wood', axis='x')
    for x, z in ((2, 16), (4, 20), (6, 18)):
        put(x, 1, z, 'stripped_spruce_log', axis='y'); put(x, 2, z, 'kobolds_dwarves:elf_target')
        for dx in (-1, 0, 1): put(x + dx, 1, z + 1, 'hay_block', axis='x')
        put(x, 2, z + 1, 'hay_block', axis='x')
    for z in range(2, 23, 1):
        for x in (0, 8):
            put(x, 1, z, 'birch_fence', north=str(z > 2).lower(), south=str(z < 22).lower(), east='false', west='false')
    for z in (2, 8, 14, 20):
        for x in (0, 8): put(x, 2, z, 'lantern', hanging='false')
    put(1, 1, 2, 'barrel', facing='up'); s.loot = {(1, 1, 2): 'elf'}
    put(7, 1, 2, 'fletching_table'); put(7, 1, 1, 'barrel', facing='up'); put(7, 2, 1, 'potted_fern')
    s.inside = {(x, y, z) for x in range(9) for y in range(1, 5) for z in range(23) if (x, y, z) not in s.v}
    return s, [('elf', 3, 1, 3, {'Role': 0}), ('elf', 5, 1, 3, {'Role': 0})]

def build(G):
    st, save, write, item, chest, NS, A, D = (G[k] for k in ('st', 'save', 'write', 'item', 'chest', 'NS', 'A', 'D'))
    for kind in HEIGHT:
        if kind == 'elf_tree_elder':
            s, mobs = elf_great.great(st)
            elf_great.glade(s)
        else:
            s, mobs = tree(st, kind)
        assert min(min(p) for p in s.v) >= 0, kind
        s.no_air = True
        print(kind, save(s, f'{D}/structures/{kind}.nbt', mobs))
    s, mobs = shooting_range(st)
    s.no_air = True
    print('elf_range', save(s, f'{D}/structures/elf_range.nbt', mobs))

    write(f'{D}/worldgen/structure/elf_village.json', {"type": f"{NS}:elf_village", "biomes": f"#{NS}:has_structure/elf_village",
        "step": "top_layer_modification", "spawn_overrides": {}, "terrain_adaptation": "none"})
    write(f'{D}/tags/worldgen/biome/has_structure/elf_village.json', {"replace": False, "values": [f"minecraft:{b}" for b in (
        'forest', 'birch_forest', 'old_growth_birch_forest', 'flower_forest', 'dark_forest')]})
    write(f'{D}/worldgen/structure_set/elf_villages.json', {"structures": [{"structure": f"{NS}:elf_village", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 24, "separation": 9, "salt": 41372911}})
    chest('elf', (4, 7), [item('arrow', 14, 4, 16), item('apple', 10, 1, 4), item('glow_berries', 10, 2, 8), item('honey_bottle', 6, 1, 2),
        item('string', 8, 2, 6), item('feather', 8, 2, 8), item('emerald', 6, 1, 5), item('birch_sapling', 6, 1, 3), item('bow', 4),
        item('book', 4, 1, 3), item('amethyst_shard', 4, 1, 3)],
        [item('golden_apple', 8), item('spectral_arrow', 8, 6, 14), item('diamond', 4)])
    write(f'{D}/loot_tables/blocks/elf_target.json', {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:elf_target"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    write(f'{D}/loot_tables/entities/elf.json', {"type": "minecraft:entity", "pools": [G['drop']("minecraft:arrow", 0, 3), G['drop']("minecraft:apple", 0, 1)]})
    write(f'{A}/blockstates/elf_target.json', {"variants": {"": {"model": "minecraft:block/target"}, }})
    write(f'{A}/models/item/elf_target.json', {"parent": "minecraft:block/target"})
    write(f'{A}/models/item/elf_spawn_egg.json', {"parent": "minecraft:item/template_spawn_egg"})
    lang = {'ru_ru': ('Эльф', 'Яйцо призыва эльфа', 'Эльфийская мишень', 'Подойди не ближе %s блоков', 'Очков: %s из 10 (с %s блоков)', 'В яблочко! С %s блоков'),
            'en_us': ('Elf', 'Elf Spawn Egg', 'Elven Target', 'Shoot from at least %s blocks away', '%s of 10 points (from %s blocks)', 'Bullseye! From %s blocks')}
    keys = [f'entity.{NS}.elf', f'item.{NS}.elf_spawn_egg', f'block.{NS}.elf_target'] + [f'message.{NS}.target_{k}' for k in ('close', 'points', 'bull')]
    for code, names in lang.items():
        p = f'{A}/lang/{code}.json'; t = json.load(open(p)); t.update(dict(zip(keys, names))); write(p, t)
