"""Triton village: an underground lagoon with cosy stilt houses. Water level WL, decks one block above."""
import math, random
from structures import S, connect
from kobold_caves import noise3

W, H, D, WL = 56, 28, 56, 5
CX, CZ = 28, 29
big, small = noise3(11, 8.0), noise3(12, 3.5)

def build():
    rnd = random.Random(5)
    air, water, deco = set(), set(), {}
    bed = {}
    def inb(x, y, z): return 0 <= x < W and 0 <= y < H and 0 <= z < D
    for x in range(1, W - 1):
        for z in range(1, D - 1):
            d = math.hypot((x - CX) / 26, (z - CZ) / 26) + big(x, 0, z) * .1
            # lagoon bed: deep in the middle, a dry beach around the rim
            bed[x, z] = 1 + (1 if small(x, 0, z) > .3 else 0) if d < .66 else 3 if d < .76 else WL if d < .84 else WL + 1
            for y in range(1, H - 2):
                e = math.sqrt(((x - CX) / 27) ** 2 + ((y - WL) / 20) ** 2 + ((z - CZ) / 27) ** 2)
                if e < .95 + big(x, y, z) * .2 + small(x, y, z) * .08 and y > bed[x, z]:
                    (water if y <= WL else air).add((x, y, z))
    # entrance tunnel from the shore to the outside
    for z in range(0, 13):
        for x in range(CX - 3, CX + 4):
            for y in range(WL + 1, WL + 7):
                if math.hypot(x - CX, (y - WL - 2) * 1.1) < 3.6 + small(x, y, z) * .5:
                    air.add((x, y, z)); water.discard((x, y, z))

    def put(x, y, z, b, **p):
        if inb(x, y, z):
            deco[x, y, z] = (b, p); air.discard((x, y, z)); water.discard((x, y, z))
    def clear(x, y, z):
        if y > WL and inb(x, y, z): deco.pop((x, y, z), None); air.add((x, y, z))
    def wet(p, q): return dict(q, waterlogged='true') if p in water else q
    def post(x, z, top, b='mangrove_log'):
        for y in range(bed.get((x, z), 1) + 1, top): put(x, y, z, b, axis='y')
    DECK = WL + 1

    def disc(cx, cz, r):
        for x in range(cx - int(r) - 1, cx + int(r) + 2):
            for z in range(cz - int(r) - 1, cz + int(r) + 2):
                d = math.hypot(x - cx, z - cz)
                if d <= r + .3: yield x, z, d

    def walk(a, b):
        n = int(math.dist(a, b) * 2) + 1
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / n; z = a[1] + (b[1] - a[1]) * i / n
            for ox in (-1, 0, 1):
                for oz in (-1, 0, 1):
                    q = (int(round(x)) + ox, DECK, int(round(z)) + oz)
                    if inb(*q) and q not in deco:
                        put(*q, 'spruce_planks' if rnd.random() < .8 else 'stripped_spruce_wood', **({} if rnd.random() < 2 else {}))
                    for up in (1, 2, 3):
                        h = (q[0], q[1] + up, q[2])
                        if h not in deco: clear(*h)
            if i % 9 == 4:
                for sx in (-2, 2):
                    px, pz = int(round(x)) + (sx if abs(b[1] - a[1]) > abs(b[0] - a[0]) else 0), int(round(z)) + (0 if abs(b[1] - a[1]) > abs(b[0] - a[0]) else sx)
                    post(px, pz, DECK, 'mangrove_log')
                    if (px, DECK, pz) not in deco:
                        put(px, DECK, pz, 'mangrove_log', axis='y'); put(px, DECK + 1, pz, 'mangrove_fence')
                        put(px, DECK + 2, pz, 'lantern', hanging='false')

    mobs = []
    def hut(cx, cz, r, kind, wall_h, roof, ring, trim, window):
        face = math.atan2(CX - cx, CZ - 6 - cz) if False else math.atan2(CZ - cz, CX - cx)   # door looks at the fire
        for x, z, d in disc(cx, cz, r + 2):
            put(x, DECK, z, 'spruce_planks' if d <= r else 'stripped_spruce_wood')
            for y in range(DECK + 1, DECK + wall_h + r + 5): clear(x, y, z)
        for k in range(8):
            a = k * math.pi / 4 + .39
            post(int(round(cx + math.cos(a) * (r + 1))), int(round(cz + math.sin(a) * (r + 1))), DECK)
        def angle_from_door(x, z): return abs((math.atan2(z - cz, x - cx) - face + math.pi) % (2 * math.pi) - math.pi)
        for x, z, d in disc(cx, cz, r):
            if d > r - .75:
                for y in range(DECK + 1, DECK + wall_h + 1):
                    a = math.atan2(z - cz, x - cx)
                    if angle_from_door(x, z) * r < 1.2 and y <= DECK + 2: continue
                    corner = int((a % (2 * math.pi)) / (math.pi / 4) * 2) % 4 == 0
                    if y == DECK + 2 and not corner and angle_from_door(x, z) > 1.0: put(x, y, z, window)
                    else: put(x, y, z, trim if corner or y == DECK + wall_h else ring)
        # layered dome roof with an overhang
        top = DECK + wall_h + 1
        radii = [r + 1.3, r + .4, r - .5, r - 1.6, r - 2.7]
        for i, rr in enumerate([q for q in radii if q > .3]):
            for x, z, d in disc(cx, cz, rr):
                inner = radii[i + 1] if i + 1 < len(radii) else -1
                if d > min(inner, rr - 1.2) - .2:
                    put(x, top + i, z, roof[i % len(roof)])
        cap = top + len([q for q in radii if q > .3])
        put(cx, cap, cz, roof[0]); put(cx, cap + 1, cz, 'end_rod', facing='up')
        for y in range(top, cap): 
            if (cx, y, cz) not in deco: clear(cx, y, cz)
        # porch lanterns under the eaves
        for side in (-1, 1):
            a = face + side * .6
            x, z = int(round(cx + math.cos(a) * (r + 1))), int(round(cz + math.sin(a) * (r + 1)))
            put(x, DECK + wall_h, z, 'lantern', hanging='true')
            if (x, DECK + wall_h + 1, z) not in deco: put(x, DECK + wall_h + 1, z, roof[0])
        # inside: bed, shelves, rug, warm light
        bx, bz = int(round(cx - math.cos(face) * (r - 1.4))), int(round(cz - math.sin(face) * (r - 1.4)))
        tx, tz = -math.sin(face), math.cos(face)
        def at(side, back=0): return (int(round(bx + tx * side + math.cos(face) * back)), int(round(bz + tz * side + math.sin(face) * back)))
        along = ('east' if tx > 0 else 'west') if abs(tx) > abs(tz) else ('south' if tz > 0 else 'north')
        step = dict(east=(1, 0), west=(-1, 0), south=(0, 1), north=(0, -1))[along]
        put(bx, DECK + 1, bz, 'cyan_bed', part='foot', facing=along); put(bx + step[0], DECK + 1, bz + step[1], 'cyan_bed', part='head', facing=along)
        x, z = at(-1.6); put(x, DECK + 1, z, 'barrel', facing='up'); put(x, DECK + 2, z, 'flower_pot')
        x, z = at(-2, 1.4); put(x, DECK + 1, z, {'shaman': 'brewing_stand', 'hunter': 'smoker', 'guard': 'smithing_table', 'angler': 'cauldron'}[kind])
        x, z = at(2.2, 1); put(x, DECK + 1, z, 'bookshelf'); put(x, DECK + 2, z, 'lantern', hanging='false')
        for x, z, d in disc(cx, cz, 1.2):
            if (x, DECK + 1, z) not in deco: put(x, DECK + 1, z, 'moss_carpet')
        put(cx, top, cz, 'chain', axis='y'); put(cx, top - 1, cz, 'lantern', hanging='true')
        if (cx, cap - 1, cz) != (cx, top, cz):
            for y in range(top + 1, cap): put(cx, y, cz, 'chain', axis='y')
        walk((cx + math.cos(face) * (r + 1), cz + math.sin(face) * (r + 1)), (CX + (cx > CX) * 3 - (cx < CX) * 3, CZ + (cz > CZ) * 3 - (cz < CZ) * 3))
        mobs.append((kind, int(round(cx + math.cos(face) * 1)), DECK + 1, int(round(cz + math.sin(face) * 1))))

    hut(14, 22, 5, 'hunter', 3, ('mangrove_planks', 'mangrove_planks', 'stripped_mangrove_wood'), 'spruce_planks', 'stripped_spruce_log', 'glass_pane')
    hut(42, 22, 5, 'guard', 4, ('prismarine_bricks', 'dark_prismarine'), 'prismarine_bricks', 'dark_prismarine', 'light_blue_stained_glass')
    hut(17, 41, 5, 'shaman', 3, ('pink_terracotta', 'white_terracotta'), 'calcite', 'stripped_mangrove_log', 'pink_stained_glass')
    hut(39, 41, 6, 'angler', 3, ('dark_prismarine', 'blue_terracotta'), 'deepslate_bricks', 'dark_prismarine', 'purple_stained_glass')

    # ---------- the common deck with a fire ----------
    for x, z, d in disc(CX, CZ, 6):
        put(x, DECK, z, 'stripped_spruce_wood' if 3.5 < d <= 4.6 else 'spruce_planks')
        for y in range(DECK + 1, DECK + 6): clear(x, y, z)
    for x, z in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        post(CX + x, CZ + z, DECK)
        for y in (1, 2, 3): put(CX + x, DECK + y, CZ + z, 'mangrove_fence')
        put(CX + x, DECK + 4, CZ + z, 'lantern', hanging='false')
    for x, z in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)): put(CX + x, DECK, CZ + z, 'smooth_stone')
    put(CX, DECK + 1, CZ, 'campfire', lit='true')
    for x in (-1, 0, 1):
        put(CX + x, DECK + 1, CZ - 3, 'stripped_spruce_log', axis='x'); put(CX + x, DECK + 1, CZ + 3, 'stripped_spruce_log', axis='x')
    put(CX + 3, DECK + 1, CZ, 'barrel', facing='up'); put(CX - 3, DECK + 1, CZ, 'composter')
    walk((CX, CZ - 5), (CX, 8))                      # pier from the entrance beach
    mobs += [('hunter', CX - 3, DECK + 1, CZ + 2), ('guard', CX + 1, DECK + 1, 13), ('shaman', CX + 2, DECK + 1, CZ + 2)]

    # drying racks by the hunter's house, fishing rod posts by the angler's
    for x in (8, 9, 10):
        put(x, DECK, 30, 'spruce_planks'); put(x, DECK + 3, 30, 'mangrove_fence')
    for x in (8, 10):
        post(x, 30, DECK)
        for y in (1, 2): put(x, DECK + y, 30, 'mangrove_fence')
    put(9, DECK + 2, 30, 'chain', axis='y')
    walk((11, 29), (13, 27))

    # ---------- rock, shores and water life ----------
    s = S()
    empty = air | water
    shell = set()
    for x, y, z in list(empty) + list(deco):
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                for oz in range(-2, 3):
                    p = (x + ox, y + oy, z + oz)
                    if inb(*p) and p not in empty and p not in deco: shell.add(p)
    for p in shell:
        x, y, z = p
        v = small(x, y * 2, z) + .5 * big(x, y, z)
        b = 'tuff' if v > .38 else 'andesite' if v > .15 else 'calcite' if v < -.4 else 'stone'
        above = (x, y + 1, z)
        if y <= WL + 2 and above in water: b = 'clay' if v > .2 else 'sand' if v > -.2 else 'gravel'
        elif y <= WL + 2 and above in air: b = 'moss_block' if v > .05 else 'sand'
        elif v > -.05 and y > WL and any(q in air for q in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1))) and small(x, y, z) > .3: b = 'moss_block'
        s.set(x, y, z, b)
    # sand and gravel must rest on something
    for (x, y, z), (b, _) in list(s.v.items()):
        if b in ('sand', 'gravel') and (x, y - 1, z) not in s.v: s.set(x, y, z, 'stone')
    for p, (b, props) in deco.items():
        if b.endswith(('_fence', '_log', '_slab', 'lantern')) and p[1] <= WL: props = dict(props, waterlogged='true')
        s.set(*p, b, **props)
    water.difference_update(s.v); air.difference_update(s.v)

    rock = {'stone', 'tuff', 'andesite', 'calcite', 'moss_block', 'sand', 'clay', 'gravel'}
    def solid(q): return q in s.v and s.v[q][0] in rock
    cells = sorted(water); rnd.shuffle(cells)
    for x, y, z in cells:
        if (x, y, z) in water and solid((x, y - 1, z)) and s.v[x, y - 1, z][0] != 'gravel' or solid((x, y - 1, z)):
            r = rnd.random()
            if r < .14: water.discard((x, y, z)); s.set(x, y, z, 'seagrass')
            elif r < .19:
                water.discard((x, y, z)); s.set(x, y, z, 'sea_pickle', pickles=str(rnd.randint(1, 4)), waterlogged='true')
            elif r < .23:
                top = y
                while top + 1 < WL and (x, top + 1, z) in water and rnd.random() < .8: top += 1
                for yy in range(y, top + 1):
                    water.discard((x, yy, z))
                    s.set(x, yy, z, 'kelp' if yy == top else 'kelp_plant', **({'age': '20'} if yy == top else {}))
    for x, y, z in sorted(water):
        if y == WL and (x, y + 1, z) in air and rnd.random() < .045:
            air.discard((x, y + 1, z)); s.set(x, y + 1, z, 'lily_pad')
    spots = sorted(air); rnd.shuffle(spots)
    lamps, vines = [], 0
    for x, y, z in spots:
        above, below = (x, y + 1, z), (x, y - 1, z)
        if solid(above) and y > WL + 8:
            n = rnd.randint(1, 4)
            if not all((x, y - i, z) in air for i in range(n + 1)): continue
            if vines < 90:
                vines += 1
                for i in range(n):
                    air.discard((x, y - i, z))
                    s.set(x, y - i, z, 'cave_vines' if i == n - 1 else 'cave_vines_plant', berries=str(rnd.random() < .45).lower(), **({'age': '20'} if i == n - 1 else {}))
            elif len(lamps) < 16 and all(math.dist((x, y, z), q) > 8 for q in lamps):
                for i in range(n): air.discard((x, y - i, z)); s.set(x, y - i, z, 'chain', axis='y')
                air.discard((x, y - n, z)); s.set(x, y - n, z, 'lantern', hanging='true'); lamps.append((x, y, z))
        elif below in s.v and s.v[below][0] == 'moss_block' and rnd.random() < .22:
            air.discard((x, y, z))
            s.set(x, y, z, rnd.choice(['azalea', 'flowering_azalea', 'moss_carpet', 'moss_carpet', 'blue_orchid', 'red_mushroom', 'brown_mushroom']))
    s.inside = air
    s.water = water
    for p in water: s.set(*p, 'water', level='0')
    connect(s)
    s.mobs, used = [], set()
    for kind, x, y, z in mobs:
        for ox, oz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (2, 0), (0, 2)):
            q = (x + ox, y, z + oz)
            if q not in used and q in s.inside and (q[0], y + 1, q[2]) in s.inside and (q[0], y - 1, q[2]) in s.v:
                used.add(q); s.mobs.append(('triton_' + kind,) + q); break
    return s

def check(s):
    """water must be held on every side and below, or it pours out in game"""
    holds = lambda q: q in s.v and s.v[q][0] not in ('lily_pad',)
    bad = [(p, q) for p in s.water for q in ((p[0] + 1, p[1], p[2]), (p[0] - 1, p[1], p[2]), (p[0], p[1], p[2] + 1), (p[0], p[1], p[2] - 1), (p[0], p[1] - 1, p[2])) if not holds(q)]
    assert not bad, ('water leak', len(bad), bad[:5])

if __name__ == '__main__':
    s = build(); check(s)
    print('blocks', len(s.v), 'air', len(s.inside), 'water', len(s.water), 'mobs', len(s.mobs), [m[0] for m in s.mobs])
