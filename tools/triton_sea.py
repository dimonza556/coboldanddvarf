"""Two underwater triton settlements: ruins-like village on the sea floor and a flooded grotto behind a siphon."""
import math, random
from structures import S, connect
from kobold_caves import noise3

big, small = noise3(21, 8.0), noise3(22, 3.5)
WET = ('_fence', '_wall', '_slab', '_stairs', '_pane', 'iron_bars', 'lantern', 'chain', 'trapdoor', 'sea_pickle', 'lightning_rod')
CORALS = ('tube_coral_block', 'brain_coral_block', 'bubble_coral_block', 'fire_coral_block', 'horn_coral_block')

def disc(cx, cz, r):
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            if d <= r + .3: yield x, z, d

def sea_life(s, water, spots, rnd, plants=.16):
    """seagrass, kelp, pickles and coral on whatever floor cells are free"""
    for x, y, z in spots:
        if (x, y, z) not in water or (x, y - 1, z) not in s.v: continue
        under = s.v[x, y - 1, z][0]
        if under.endswith(('lantern', 'fence', 'slab', 'chain', 'stairs', 'pane')) or under in ('seagrass', 'kelp', 'sea_pickle'): continue
        r = rnd.random()
        if r < plants: water.discard((x, y, z)); s.set(x, y, z, 'seagrass')
        elif r < plants + .03: water.discard((x, y, z)); s.set(x, y, z, 'sea_pickle', pickles=str(rnd.randint(1, 4)), waterlogged='true')
        elif r < plants + .06:
            top = y + rnd.randint(1, 6)
            yy = y
            while yy <= top and (x, yy, z) in water:
                water.discard((x, yy, z))
                last = yy == top or (x, yy + 1, z) not in water
                s.set(x, yy, z, 'kelp' if last else 'kelp_plant', **({'age': '20'} if last else {}))
                yy += 1
        elif r < plants + .08 and under in ('stone', 'sand', 'gravel', 'prismarine', 'mossy_cobblestone', 'tuff'):
            water.discard((x, y, z)); s.set(x, y, z, rnd.choice(CORALS))

def swim_spots(s, water, rnd, wanted):
    """one free water cell near each requested point"""
    out, used = [], set()
    for who, x, y, z in wanted:
        for r in range(0, 6):
            found = next(((x + ox, y + oy, z + oz) for oy in range(0, 4) for ox in range(-r, r + 1) for oz in range(-r, r + 1)
                          if (x + ox, y + oy, z + oz) in water and (x + ox, y + oy + 1, z + oz) in water and (x + ox, y + oy, z + oz) not in used), None)
            if found: used.add(found); out.append((who,) + found); break
    return out

# ---------------------------------------------------------------- 1. ruins on the sea floor
def ruins():
    rnd = random.Random(31); W = D = 48; C = 24; FL = 3
    s = S(); water, solid = set(), {}
    def put(x, y, z, b, **p):
        if 0 <= x < W and 0 <= z < D and y >= 0: solid[x, y, z] = (b, p); water.discard((x, y, z))
    def room(x, y, z):
        if (x, y, z) not in solid: water.add((x, y, z))
    old = ('mossy_stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'mossy_cobblestone', 'prismarine', 'prismarine_bricks')
    # foundation that sinks into the sea bed, with worn paving
    for x, z, d in disc(C, C, 22):
        if d + small(x, 0, z) * 3 > 22: continue
        for y in range(0, FL):
            put(x, y, z, 'stone' if y < FL - 1 else 'sand' if big(x, 1, z) > -.1 else 'gravel')
        if small(x, 5, z) > .25 and d < 17: put(x, FL - 1, z, rnd.choice(old))

    def house(cx, cz, r, keep, trim):
        face = math.atan2(C - cz, C - cx)
        for x, z, d in disc(cx, cz, r):
            put(x, FL - 1, z, rnd.choice(('prismarine_bricks', 'dark_prismarine', 'mossy_stone_bricks')))
            for y in range(FL, FL + 5): room(x, y, z)
            if d > r - .8:
                a = abs((math.atan2(z - cz, x - cx) - face + math.pi) % (2 * math.pi) - math.pi)
                broken = 1.6 + 2.4 * max(0, small(x, 9, z) + keep)
                corner = int((math.atan2(z - cz, x - cx) % (2 * math.pi)) / (math.pi / 8)) % 4 == 0
                for y in range(FL, FL + 4):
                    if a * r < 1.6 and y < FL + 3: continue
                    if y - FL > broken: break
                    put(x, y, z, trim if corner else rnd.choice(old))
        for i, rr in enumerate((r + .6, r - .4, r - 1.6, r - 2.8)):     # what is left of the dome
            for x, z, d in disc(cx, cz, max(.4, rr)):
                if d > rr - 1.5 and small(x, i * 3, z) + keep > .15: put(x, FL + 4 + i, z, rnd.choice(('dark_prismarine', 'prismarine_bricks', 'prismarine')))
        put(cx, FL, cz, 'barrel', facing='up'); put(cx - 1, FL, cz + 1, 'dried_kelp_block'); put(cx - 1, FL, cz + 2, 'dried_kelp_block')
        put(cx + 1, FL, cz - 1, 'sea_lantern')
        for x, z, d in disc(cx, cz, r + 3):                              # rubble fallen off the walls
            if d > r + .5 and rnd.random() < .06: put(x, FL, z, rnd.choice(old + ('mossy_stone_brick_slab',)), **({}))

    house(11, 14, 5, .55, 'dark_prismarine'); house(36, 12, 5, .1, 'prismarine_bricks')
    house(10, 34, 4, -.2, 'stone_bricks'); house(37, 34, 6, .35, 'dark_prismarine'); house(23, 39, 4, .2, 'prismarine_bricks')

    # the old sea hall: a ring of columns, some of them fallen
    for k in range(10):
        a = k * math.pi / 5
        x, z = int(round(C + math.cos(a) * 7)), int(round(C + math.sin(a) * 7))
        h = (7, 7, 3, 7, 5, 2, 7, 4, 7, 6)[k]
        put(x, FL, z, 'dark_prismarine')
        for y in range(FL + 1, FL + h): put(x, y, z, 'prismarine_wall')
        if h == 7: put(x, FL + 7, z, 'sea_lantern')
    for k in range(10):                                                  # broken lintel
        if k in (1, 2, 5, 6): continue
        for t in range(1, 8):
            a = (k + t / 8) * math.pi / 5
            if rnd.random() < .8: put(int(round(C + math.cos(a) * 7)), FL + 7, int(round(C + math.sin(a) * 7)), 'prismarine_brick_slab')
    for i in range(7): put(C + 8 + i // 3, FL, C - 4 + i, 'prismarine_bricks')
    for x, z, d in disc(C, C, 6.4):
        put(x, FL - 1, z, 'prismarine_bricks' if int(d) % 3 else 'dark_prismarine')
        for y in range(FL, FL + 6): room(x, y, z)
    for x, z, d in disc(C, C, 1.6): put(x, FL, z, 'prismarine_bricks')
    put(C, FL + 1, C, 'gold_block'); put(C, FL + 2, C, 'sea_lantern')

    # fishing nets stretched between old posts
    for x0, z0, ax in ((18, 8, 'x'), (41, 22, 'z'), (5, 22, 'z')):
        for i in range(7):
            x, z = (x0 + i, z0) if ax == 'x' else (x0, z0 + i)
            if i in (0, 6):
                for y in range(FL, FL + 5): put(x, y, z, 'mangrove_log', axis='y')
            else:
                for y in range(FL + 1, FL + 4 + (i in (2, 3, 4))):
                    if rnd.random() < .85: put(x, y, z, 'spruce_fence')

    for (x, y, z), (b, p) in solid.items():
        s.set(x, y, z, b, **(dict(p, waterlogged='true') if b.endswith(WET) and b != 'sea_lantern' and y >= FL else p))
    water.difference_update(s.v)
    spots = [(x, FL, z) for x, z, d in disc(C, C, 21)]
    for p in spots:
        if p not in s.v and (p[0], p[1] - 1, p[2]) in s.v: water.add(p)
    for x, y, z in list(water):
        for k in range(1, 6):
            if (x, y + k, z) not in s.v: water.add((x, y + k, z))
    rnd.shuffle(spots); sea_life(s, water, spots, rnd, .2)
    mobs = swim_spots(s, water, rnd, [('triton_hunter', 16, FL + 1, 20), ('triton_guard', C, FL + 3, C - 3), ('triton_shaman', C + 2, FL + 1, C + 2),
                                      ('triton_angler', 37, FL + 1, 34), ('triton_hunter', 30, FL + 2, 17)]
                      + [('minecraft:' + f, rnd.randint(10, 38), FL + rnd.randint(1, 4), rnd.randint(10, 38)) for f in ('cod',) * 5 + ('salmon',) * 3 + ('tropical_fish',) * 3])
    water.difference_update(s.v)
    for p in water: s.set(*p, 'water', level='0')
    connect(s); s.inside = set(); s.no_air = True; s.mobs = mobs
    return s

# ---------------------------------------------------------------- 2. the flooded grotto behind a siphon
GW, GH, GD = 56, 34, 100
MOUTH = (28, 26, 6)          # where the siphon opens into the sea (also used by the Java placement)
CAVE = (28, 70)              # x, z of the cave centre
WT, FLOOR = 24, 5            # water surface and floor of the cave

def grotto():
    rnd = random.Random(41); CX, CZ = CAVE
    s = S(); water, air, deco, mouth = set(), set(), {}, set()
    def inb(x, y, z): return 0 <= x < GW and 0 <= y < GH and 0 <= z < GD
    for x in range(1, GW - 1):
        for z in range(CZ - 29, GD - 1):
            floor = FLOOR + int(round(max(0, big(x, 0, z) * 2.0))) if math.hypot(x - CX, z - CZ) > 21 else FLOOR - 1
            for y in range(floor + 1, GH - 2):
                e = math.sqrt(((x - CX) / 26) ** 2 + ((y - 10) / 21) ** 2 + ((z - CZ) / 27) ** 2)
                if e < 1 + big(x, y, z) * .16 + small(x, y, z) * .08: (water if y <= WT else air).add((x, y, z))
    # the siphon: from the sea bed down, under the land, and up into the cave
    path = [(28, 26, 6), (28, 20, 13), (28, 9, 22), (28, 8, 34), (28, 9, 48)]
    for a, b in zip(path, path[1:]):
        n = int(math.dist(a, b) * 2) + 1
        for i in range(n + 1):
            p = [a[k] + (b[k] - a[k]) * i / n for k in range(3)]
            p[0] += 1.6 * math.sin(p[2] * .22)
            for x in range(int(p[0]) - 4, int(p[0]) + 5):
                for y in range(int(p[1]) - 4, int(p[1]) + 5):
                    for z in range(int(p[2]) - 4, int(p[2]) + 5):
                        if inb(x, y, z) and math.dist((x, y, z), p) <= 2.9 + small(x, y, z) * .5: water.add((x, y, z)); air.discard((x, y, z))
    for x, z, d in disc(MOUTH[0], MOUTH[2], 3.2):                         # open the mouth to the sea above
        for y in range(MOUTH[1], MOUTH[1] + 5):
            if inb(x, y, z): water.add((x, y, z)); mouth.add((x, z))

    lamp_points = [(28 + int(round(1.6 * math.sin(z * .22))), y, z) for y, z in ((20, 13), (9, 22), (8, 31), (8, 40))]
    def put(x, y, z, b, **p):
        if inb(x, y, z): deco[x, y, z] = (b, p); water.discard((x, y, z)); air.discard((x, y, z))
    def clear(x, y, z):
        if inb(x, y, z) and y > 0: deco.pop((x, y, z), None); (water if y <= WT else air).add((x, y, z))
    F = FLOOR

    def base(cx, cz, r):
        for x, z, d in disc(cx, cz, r):
            for y in range(1, F): put(x, y, z, 'stone')

    def house(cx, cz, r, roof, wall, trim, window, kind):
        face = math.atan2(CZ - cz, CX - cx)
        base(cx, cz, r + 1)
        for x, z, d in disc(cx, cz, r + 1): put(x, F - 1, z, 'spruce_planks' if d <= r else 'stripped_spruce_wood')
        for x, z, d in disc(cx, cz, r):
            for y in range(F, F + 8): clear(x, y, z)
            if d > r - .75:
                a = abs((math.atan2(z - cz, x - cx) - face + math.pi) % (2 * math.pi) - math.pi)
                corner = int((math.atan2(z - cz, x - cx) % (2 * math.pi)) / (math.pi / 4) * 2) % 4 == 0
                for y in range(F, F + 4):
                    if a * r < 2.0 and y < F + 3: continue
                    if y == F + 1 and not corner and a > 1.1: put(x, y, z, window)
                    else: put(x, y, z, trim if corner or y == F + 3 else wall)
        radii = [q for q in (r + 1.3, r + .3, r - .8, r - 2.0, r - 3.2) if q > .3]
        for i, rr in enumerate(radii):
            inner = radii[i + 1] if i + 1 < len(radii) else -1
            for x, z, d in disc(cx, cz, rr):
                if d > min(inner, rr - 1.2) - .2: put(x, F + 4 + i, z, roof[i % len(roof)])
        cap = F + 4 + len(radii)
        put(cx, cap, cz, 'sea_lantern')
        for y in range(F + 4, cap - 1): put(cx, y, cz, 'chain', axis='y')
        put(cx, F + 3, cz, 'lantern', hanging='true')
        for side in (-1, 1):                                              # lamps under the eaves
            a = face + side * .7
            x, z = int(round(cx + math.cos(a) * (r + 1))), int(round(cz + math.sin(a) * (r + 1)))
            put(x, F + 3, z, 'lantern', hanging='true'); put(x, F + 4, z, roof[0])
        bx, bz = cx - math.cos(face) * (r - 1.6), cz - math.sin(face) * (r - 1.6)
        tx, tz = -math.sin(face), math.cos(face)
        def at(side, fwd=0): return int(round(bx + tx * side + math.cos(face) * fwd)), int(round(bz + tz * side + math.sin(face) * fwd))
        for side in (-.5, .5, 1.5): x, z = at(side); put(x, F, z, 'dried_kelp_block')             # kelp bed
        x, z = at(-1.8); put(x, F, z, 'barrel', facing='up'); put(x, F + 1, z, 'sea_pickle', pickles='3')
        x, z = at(-2.2, 1.6); put(x, F, z, {'shaman': 'brewing_stand', 'hunter': 'smoker', 'guard': 'smithing_table', 'angler': 'cauldron'}[kind])
        x, z = at(2.4, 1.4); put(x, F, z, 'bookshelf'); put(x, F + 1, z, 'turtle_egg', eggs='2')

    house(13, 58, 5, ('mangrove_planks', 'mangrove_planks', 'stripped_mangrove_wood'), 'spruce_planks', 'stripped_spruce_log', 'glass_pane', 'hunter')
    house(43, 58, 5, ('prismarine_bricks', 'dark_prismarine'), 'prismarine_bricks', 'dark_prismarine', 'light_blue_stained_glass_pane', 'guard')
    house(12, 79, 5, ('pink_terracotta', 'white_terracotta'), 'calcite', 'stripped_mangrove_log', 'pink_stained_glass_pane', 'shaman')
    house(44, 79, 5, ('dark_prismarine', 'blue_terracotta'), 'deepslate_bricks', 'dark_prismarine', 'purple_stained_glass_pane', 'angler')

    # ---------- the sea town hall ----------
    hx, hz = CX, 81
    base(hx, hz, 10)
    for x, z, d in disc(hx, hz, 10):
        put(x, F - 1, z, 'prismarine_bricks' if d <= 7.5 else 'dark_prismarine')
        for y in range(F, WT + 1): clear(x, y, z)
    for x, z, d in disc(hx, hz, 8):
        if d > 7.2:
            k = int((math.atan2(z - hz, x - hx) % (2 * math.pi)) / (math.pi / 12))
            door = math.sin(math.atan2(z - hz, x - hx)) < -.88 or abs(math.cos(math.atan2(z - hz, x - hx))) > .95
            for y in range(F, F + 7):
                if door and y < F + 4: continue
                if k % 3 == 0: put(x, y, z, 'quartz_pillar', axis='y')
                elif y in (F + 2, F + 3, F + 4): put(x, y, z, 'light_blue_stained_glass_pane')
                else: put(x, y, z, 'prismarine_bricks')
    radii = (9.2, 8.0, 6.8, 5.4, 3.8, 2.2)
    for i, rr in enumerate(radii):
        inner = radii[i + 1] if i + 1 < len(radii) else -1
        for x, z, d in disc(hx, hz, rr):
            if d > min(inner, rr - 1.2) - .2: put(x, F + 7 + i, z, 'dark_prismarine' if i % 2 == 0 else 'prismarine_bricks')
        for k in range(8):
            a = k * math.pi / 4
            put(int(round(hx + math.cos(a) * (rr - .3))), F + 7 + i, int(round(hz + math.sin(a) * (rr - .3))), 'sea_lantern' if i in (1, 3) else 'oxidized_copper')
    for y in range(F + 13, WT + 2): put(hx, y, hz, 'quartz_pillar', axis='y')       # spire up into the air pocket
    for x, z, d in disc(hx, hz, 3):
        put(x, WT + 2, z, 'dark_prismarine')
        if d > 2.2: put(x, WT + 3, z, 'prismarine_wall')
    put(hx, WT + 3, hz, 'sea_lantern'); put(hx, WT + 4, hz, 'lightning_rod', facing='up')
    for y in (F + 11, F + 12): put(hx, y, hz, 'chain', axis='y')
    put(hx, F + 10, hz, 'sea_lantern')
    for x in range(hx - 4, hx + 5):                                                  # council table and seats
        put(x, F, hz + 1, 'prismarine_slab', type='top')
        if x % 2 == 0: put(x, F, hz - 1, 'mangrove_stairs', facing='north'); put(x, F, hz + 3, 'mangrove_stairs', facing='south')
    put(hx, F, hz + 5, 'gold_block'); put(hx, F + 1, hz + 5, 'bell', attachment='floor', facing='north')
    for x in (hx - 5, hx + 5):
        put(x, F, hz + 4, 'bookshelf'); put(x, F + 1, hz + 4, 'bookshelf'); put(x, F + 2, hz + 4, 'sea_pickle', pickles='4')

    # ---------- square, paths, lamps, nets and a fish farm ----------
    def path_to(a, b):
        n = int(math.dist(a, b) * 2) + 1
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / n; z = a[1] + (b[1] - a[1]) * i / n
            for ox in (0, 1):
                for oz in (0, 1):
                    q = (int(x) + ox, F - 2, int(z) + oz)
                    if inb(*q): put(*q, 'mossy_stone_bricks' if rnd.random() < .3 else 'stone_bricks')
    for end in ((13, 58), (43, 58), (12, 79), (44, 79)):
        path_to((CX, 62), ((end[0] * 3 + CX) / 4, (end[1] * 3 + 62) / 4))
    path_to((CX, 48), (CX, 72))
    for x, z in ((23, 52), (33, 52), (22, 64), (34, 64), (16, 69), (40, 69), (20, 90), (36, 90)):
        for y in range(F - 2, F + 3): put(x, y, z, 'mangrove_fence')
        put(x, F + 3, z, 'lantern', hanging='false')
    def net(x0, z0, ax, n):
        for i in range(n):
            x, z = (x0 + i, z0) if ax == 'x' else (x0, z0 + i)
            if i in (0, n - 1):
                for y in range(1, F + 7): put(x, y, z, 'mangrove_log', axis='y')
                put(x, F + 7, z, 'lantern', hanging='false')
            else:
                sag = int(round(1.6 * math.sin(math.pi * i / (n - 1))))
                for y in range(F + 2 - sag, F + 6 - sag):
                    if (i + y) % 5: put(x, y, z, 'spruce_fence')
                put(x, F + 6 - sag, z, 'chain', axis='x' if ax == 'x' else 'z')
    net(14, 67, 'x', 9); net(34, 70, 'x', 9); net(22, 93, 'x', 13); net(6, 63, 'z', 9)
    for x, z in ((19, 66), (38, 71)):
        put(x, F - 1, z, 'barrel', facing='up'); put(x + 1, F - 1, z, 'barrel', facing='up'); put(x, F, z, 'barrel', facing='north')

    # ---------- rock ----------
    empty = water | air
    shell = set()
    for x, y, z in list(empty) + list(deco):
        if y >= MOUTH[1] and (x, z) in mouth: continue          # nothing caps the way out to the sea
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                for oz in range(-2, 3):
                    p = (x + ox, y + oy, z + oz)
                    if inb(*p) and p not in empty and p not in deco: shell.add(p)
    for x, y, z in shell:
        v = small(x, y * 2, z) + .5 * big(x, y, z)
        b = 'tuff' if v > .38 else 'andesite' if v > .15 else 'deepslate' if v < -.4 else 'stone'
        if (x, y + 1, z) in water and y < WT - 6: b = 'sand' if v > -.1 else 'gravel'
        if (x, y + 1, z) in air: b = 'moss_block'
        elif y > WT and v > .2: b = 'moss_block'
        if (x, y + 1, z) in water and v > .5: b = 'prismarine'
        s.set(x, y, z, b)
    for x, y, z in lamp_points:                           # glow stones that lead through the siphon
        while (x, y, z) not in s.v and y > 1: y -= 1
        s.set(x, y, z, 'sea_lantern')
    for (x, y, z), (b, _) in list(s.v.items()):
        if b in ('sand', 'gravel') and (x, y - 1, z) not in s.v: s.set(x, y, z, 'stone')
    for p, (b, props) in deco.items():
        s.set(*p, b, **(dict(props, waterlogged='true') if b.endswith(WET) and b != 'sea_lantern' and p[1] <= WT else props))
    water.difference_update(s.v); air.difference_update(s.v)
    spots = [p for p in water if (p[0], p[1] - 1, p[2]) in s.v and p[1] < WT - 4
             and s.v[p[0], p[1] - 1, p[2]][0] in ('sand', 'gravel', 'stone', 'tuff', 'andesite', 'prismarine', 'deepslate')]
    spots.sort(); rnd.shuffle(spots); sea_life(s, water, spots, rnd, .2)
    # stalactites of light: prismarine drips and lanterns under the roof of the cave
    top = sorted(p for p in air if (p[0], p[1] + 1, p[2]) in s.v); rnd.shuffle(top)
    lamps = []
    for x, y, z in top:
        if len(lamps) < 22 and all(math.dist((x, y, z), q) > 6 for q in lamps) and (x, y - 1, z) in air:
            air.discard((x, y, z)); s.set(x, y, z, 'sea_lantern' if len(lamps) % 2 else 'glowstone'); lamps.append((x, y, z))
    mobs = [('triton_hunter', 15, F + 1, 66), ('triton_hunter', 36, F + 6, 66), ('triton_guard', 28, F + 1, 50), ('triton_guard', 28, F + 1, 72),
            ('triton_shaman', 28, F + 1, 83), ('triton_angler', 40, F + 1, 74), ('triton_shaman', 15, F + 1, 76), ('triton_hunter', 22, F + 4, 92)]
    mobs += [('triton_hunter_child', 24, F + 1, 68), ('triton_shaman_child', 32, F + 1, 68), ('triton_guard_child', 28, F + 1, 64)]
    mobs += [('pet_fish', x, F + 3, z) for x, z in ((24, 74), (33, 76), (26, 60), (38, 64), (18, 72))]
    mobs += [('minecraft:' + f, rnd.randint(12, 44), F + rnd.randint(7, 14), rnd.randint(56, 92)) for f in ('cod',) * 8 + ('salmon',) * 5 + ('tropical_fish',) * 5]
    s.mobs = swim_spots(s, water, rnd, mobs)
    water.difference_update(s.v)
    for p in water: s.set(*p, 'water', level='0')
    connect(s); s.inside = air; s.water = water
    return s

def check(s):
    """inside the grotto water must be held on the sides and below, except where the mouth meets the sea"""
    leaks = [(p, q) for p in s.water if p[2] > 14 for q in ((p[0] + 1, p[1], p[2]), (p[0] - 1, p[1], p[2]), (p[0], p[1], p[2] + 1), (p[0], p[1], p[2] - 1), (p[0], p[1] - 1, p[2]))
             if q not in s.v]
    assert not leaks, ('water leak', len(leaks), leaks[:4])

if __name__ == '__main__':
    a = ruins(); b = grotto(); check(b)
    print('ruins', len(a.v), len(a.mobs), 'grotto', len(b.v), len(b.inside), len(b.mobs))
