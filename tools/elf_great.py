"""The great elder tree: fluted trunk with a hall inside, buttress roots, two tiers under swooping roofs,
pod houses hung from the boughs and a layered blossoming crown. y 0 is the first layer above ground."""
import math, random

C, H1, H2 = 23, 12, 24

def great(st, seed=5):
    s = st.S(); n = random.Random(seed)
    def put(x, y, z, b, **p):
        if y >= 0: s.v[x, y, z] = (b, p)
    def free(x, y, z, b, **p):
        if y >= 0 and (x, y, z) not in s.v: s.v[x, y, z] = (b, p)
    air = set()
    def clear(x, y, z): s.v.pop((x, y, z), None); air.add((x, y, z))
    def disc(cx, cz, r):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                d = math.hypot(x - cx, z - cz)
                if d <= r: yield x, z, d
    def pol(a, r): return C + math.cos(a) * r, C + math.sin(a) * r
    def curve(p0, p1, p2, r0, r1, block, fill=put, **p):
        for i in range(61):
            t = i / 60
            c = [(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * d for a, b, d in zip(p0, p1, p2)]
            r = r0 + (r1 - r0) * t
            k = int(r + 1)
            for dx in range(-k, k + 1):
                for dy in range(-k, k + 1):
                    for dz in range(-k, k + 1):
                        q = round(c[0]) + dx, round(c[1]) + dy, round(c[2]) + dz
                        if math.dist(q, c) <= max(r, .72): fill(*q, block, **p)
    def fence(x, y, z, b='birch_fence'): put(x, y, z, b, east='false', west='false', north='false', south='false')

    # ---- fluted trunk
    def radius(y): return 6.2 - y * .5 if y < 5 else 3.7 - (y - 5) * .035 if y < 32 else 2.6 - (y - 32) * .2
    for y in range(0, 39):
        r = radius(y)
        for x, z, d in disc(C, C, r + .9):
            a = math.atan2(z - C, x - C) + y * .045
            rib = math.cos(a * 7)
            if d > r + max(0, rib) * .9 - .1: continue
            put(x, y, z, 'dark_oak_wood' if rib < .1 else 'spruce_wood' if rib < .8 else 'stripped_dark_oak_wood', axis='y')
    # ---- buttress roots, leaving the way to the door open (door looks towards -z)
    for i, deg in enumerate((-35, 15, 62, 90, 122, 168, 215)):
        a = math.radians(deg); L = n.uniform(11, 14)
        x0, z0 = pol(a, 2.5); x1, z1 = pol(a + n.uniform(-.2, .2), L * .55); x2, z2 = pol(a + n.uniform(-.35, .35), L)
        curve((x0, 7, z0), (x1, 3, z1), (x2, 0, z2), 1.7, .5, 'dark_oak_wood' if i % 2 else 'spruce_wood', axis='y')
    # ---- the hall inside
    for y in range(0, 6):
        for x, z, _ in disc(C, C, 3.2 if y < 4 else 2.2): clear(x, y, z)
    for z in range(C - 8, C):
        for dx in range(-2, 3):
            for y in range(0, 6):
                if abs(dx) < 2 and y < 4 or dx == 0 and y == 4: clear(C + dx, y, z)
    for y in range(0, 4):
        for dx in (-2, 2): put(C + dx, y, C - 4, 'stripped_birch_log', axis='y')
    put(C - 2, 4, C - 4, 'birch_stairs', facing='east', half='top'); put(C + 2, 4, C - 4, 'birch_stairs', facing='west', half='top')
    put(C - 1, 4, C - 4, 'birch_slab', type='top'); put(C + 1, 4, C - 4, 'birch_slab', type='top'); put(C, 5, C - 4, 'pearlescent_froglight', axis='y')
    put(C, 5, C, 'pearlescent_froglight', axis='y')
    for dx, dz in ((-3, 0), (3, 0), (0, 3)): put(C + dx, 0, C + dz, 'bookshelf'); put(C + dx, 1, C + dz, 'amethyst_cluster', facing='up')
    # ---- tiers
    def tier(y, r, cols, col_r, col_h, door_a=-math.pi / 2):
        for x, z, d in disc(C, C, r):
            free(x, y, z, 'stripped_birch_wood' if d > r - 1.1 or r - 4 < d <= r - 3 else 'birch_planks', **({'axis': 'x'} if d > r - 1.1 or r - 4 < d <= r - 3 else {}))
        for k in range(cols):                                              # curved white brackets
            a = door_a + (k + .5) * 2 * math.pi / cols
            x0, z0 = pol(a, radius(y - 6) - .5); x1, z1 = pol(a, r * .55); x2, z2 = pol(a, r - 1)
            curve((x0, y - 6, z0), (x1, y - 5, z1), (x2, y - 1, z2), .6, .6, 'stripped_birch_wood', fill=free, axis='y')
        rail = [(x, z) for x, z, d in disc(C, C, r) if d > r - 1.1]
        for x, z in rail: fence(x, y + 1, z)
        for k in range(cols):
            a = door_a + (k + .5) * 2 * math.pi / cols
            x, z = min(rail, key=lambda q: math.dist(q, pol(a, r)))
            fence(x, y + 2, z); put(x, y + 3, z, 'lantern', hanging='false')
        posts = []
        for k in range(cols):
            a = door_a + (k + .5) * 2 * math.pi / cols
            x, z = map(round, pol(a, col_r)); posts.append((x, z, a))
            for yy in range(y + 1, y + col_h + 1): put(x, yy, z, 'stripped_birch_log', axis='y')
        ring = [(x, z) for x, z, d in disc(C, C, col_r + .5) if d > col_r - .6]
        for x, z in ring:                                                  # pointed arches between columns
            near = min(math.dist((x, z), q[:2]) for q in posts)
            free(x, y + col_h, z, 'birch_planks')
            if near <= 1.45: free(x, y + col_h - 1, z, 'birch_slab', type='top')
        return posts
    def roof(y, profile, posts):
        for i, (r, dy) in enumerate(profile):
            inner = profile[i + 1][0] if i + 1 < len(profile) else r - 1.4
            for x, z, d in disc(C, C, r):
                if d < inner - .5: continue
                f = ('east' if x < C else 'west') if abs(x - C) > abs(z - C) else ('south' if z < C else 'north')
                if i and dy == profile[i - 1][1]: put(x, y + dy, z, 'warped_planks')
                else: put(x, y + dy, z, 'warped_stairs', facing=f, half='bottom')
        r = profile[0][0]
        for x0, z0, a in posts:                                            # upturned tips
            for k, (rr, dy) in enumerate(((r + .6, 0), (r + 1.4, 1))):
                x, z = map(round, pol(a, rr)); put(x, y + dy, z, 'warped_slab', type='bottom' if k else 'top')
            x, z = map(round, pol(a, r + .6))
            for k in range(1, 3): put(x, y - k, z, 'chain', axis='y')
            put(x, y - 3, z, 'soul_lantern', hanging='true')
    p1 = tier(H1, 10.6, 10, 7.4, 5)
    roof(H1 + 5, ((9.4, 0), (8.1, 1), (7.0, 1), (6.1, 2), (5.3, 3), (4.6, 4), (4.3, 5)), p1)
    p2 = tier(H2, 7.6, 8, 5.2, 4)
    roof(H2 + 4, ((6.8, 0), (5.6, 1), (4.7, 1), (4.0, 2), (3.6, 3), (3.3, 4)), p2)
    # ---- pod houses hung from the boughs, reached over little walkways
    def pod(a, dist, floor):
        px, pz = map(round, pol(a, dist))
        for dy in range(-4, 8):
            r = (1.2, 2.0, 2.8, 3.4)[dy + 4] if dy < 0 else (3.8, 3.9, 3.9, 3.6, 3.1, 2.4, 1.6, .8)[dy]
            for x, z, d in disc(px, pz, r):
                shell = d > r - 1.1 or dy in (-4, 7)
                if dy < 0: put(x, floor + dy, z, 'stripped_birch_wood' if dy > -3 else 'birch_planks', **({'axis': 'y'} if dy > -3 else {}))
                elif dy == 0: put(x, floor, z, 'birch_planks')
                elif shell and dy < 4: put(x, floor + dy, z, 'yellow_stained_glass' if dy == 2 and (x == px or z == pz) else 'stripped_birch_wood', **({} if dy == 2 and (x == px or z == pz) else {'axis': 'y'}))
                elif dy >= 4: put(x, floor + dy, z, 'warped_planks' if dy % 2 else 'dark_prismarine')
                else: clear(x, floor + dy, z)
        for y in range(floor + 8, floor + 11): put(px, y, pz, 'dark_oak_fence', east='false', west='false', north='false', south='false')
        curve((px, floor + 10, pz), (*(pol(a, dist * .6)[:1]), floor + 15, pol(a, dist * .6)[1]), (C, floor + 11, C), .7, 1.4, 'dark_oak_wood', fill=free, axis='y')
        for y in (floor - 5, floor - 6): put(px, y, pz, 'chain', axis='y')
        put(px, floor - 7, pz, 'soul_lantern', hanging='true')
        put(px, floor + 3, pz, 'lantern', hanging='true')
        put(px, floor + 1, pz + 1, 'green_bed', facing='east', part='head'); put(px - 1, floor + 1, pz + 1, 'green_bed', facing='east', part='foot')
        # walkway and doorway
        for i in range(int(dist * 4)):
            r = 8.5 + i * .25
            if r > dist - 2.2: break
            for off in (-.9, 0, .9):
                x, z = map(round, (pol(a, r)[0] - math.sin(a) * off, pol(a, r)[1] + math.cos(a) * off))
                if r > 10: put(x, floor, z, 'spruce_planks')
                for y in (1, 2, 3):
                    if (x, floor + y, z) in s.v and 'glass' not in s.v[x, floor + y, z][0]: clear(x, floor + y, z)
            for off in (-2, 2):
                x, z = map(round, (pol(a, r)[0] - math.sin(a) * off, pol(a, r)[1] + math.cos(a) * off))
                if 10.6 < r < dist - 3.6: free(x, floor, z, 'stripped_dark_oak_log', axis='y'); fence(x, floor + 1, z)
    pod(math.radians(-12), 17.5, H1)
    pod(math.radians(196), 17, H1)
    # ---- stairs
    def stair(y0, y1, r0, r1, a_end, turn):
        total = (y1 - y0) * 2
        for i in range(total):
            a = a_end - (total - 1 - i) * turn
            y, half = y0 + i // 2 + (1 if y0 else 0), 'bottom' if i % 2 == 0 else 'top'
            cells = {tuple(map(round, pol(a + da, r))) for r in (r0, (r0 + r1) / 2, r1) for da in (0, turn / 2)}
            for x, z in cells:
                if s.v.get((x, y, z), ('',))[0].endswith('_wood') and math.hypot(x - C, z - C) < 4.2: continue
                old = s.v.get((x, y, z), ('', {}))
                if old[0] == 'spruce_slab' and old[1]['type'] != half: put(x, y, z, 'spruce_planks')
                elif old[0] != 'spruce_planks': put(x, y, z, 'spruce_slab', type=half)
                for up in (1, 2, 3):
                    b = s.v.get((x, y + up, z), ('',))[0]
                    if b and not b.startswith('spruce') and not b.endswith('_wood'): clear(x, y + up, z)
            x, z = map(round, pol(a, r1 + .9))
            if i % 2 == 0 and i < total - 4 and (x, y + 1, z) not in s.v:
                free(x, y, z, 'spruce_planks'); fence(x, y + 1, z)
                if i % 8 == 4: put(x, y + 2, z, 'soul_lantern', hanging='false')
    stair(0, H1, 7.2, 9.2, math.radians(60), .14)
    stair(H1, H2, 4.3, 5.9, math.radians(250), .2)
    # ---- boughs and crown
    def cloud(cx, cy, cz, rx, ry, leaf):
        for x, z, _ in disc(cx, cz, rx):
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                d = ((x - cx) ** 2 + (z - cz) ** 2) / rx ** 2 + ((y - cy) / (ry if y > cy else ry * .6)) ** 2
                if d < 1 + n.uniform(-.35, .1):
                    b = leaf
                    if leaf == 'oak_leaves' and n.random() < .45: b = 'azalea_leaves'
                    if leaf == 'oak_leaves' and n.random() < .05: b = 'flowering_azalea_leaves'
                    free(x, y, z, b, persistent='true')
    ends = []
    for k, (deg, r, y, rx, leaf) in enumerate(((10, 16, 36, 7, 'oak_leaves'), (62, 13, 40, 6.5, 'cherry_leaves'), (118, 17, 35, 7.5, 'oak_leaves'),
            (168, 14, 40, 6, 'oak_leaves'), (225, 16, 37, 6.5, 'cherry_leaves'), (285, 12, 42, 6, 'oak_leaves'), (335, 17, 33, 5.5, 'oak_leaves'))):
        a = math.radians(deg); x, z = pol(a, r); xm, zm = pol(a, r * .4)
        curve((C, 30 + k % 3 * 2, C), (xm, y + 2, zm), (x, y - 1, z), 1.5, .7, 'dark_oak_wood', axis='y')
        cloud(x, y, z, rx, 3.2, leaf); ends.append((x, y, z, rx))
    cloud(C, 43, C, 9, 4, 'oak_leaves'); cloud(C - 3, 47, C + 2, 6, 3, 'oak_leaves')
    for x, y, z, rx in ends:                                                # weeping strands and lamps under each cloud
        for k in range(16):
            vx, vz = round(x + n.uniform(-rx, rx) * .85), round(z + n.uniform(-rx, rx) * .85)
            for yy in range(y - 5, y + 2):
                if 'leaves' in s.v.get((vx, yy, vz), ('',))[0]:
                    length = n.randint(2, 7)
                    cells = []
                    for j in range(1, length + 1):
                        if (vx, yy - j, vz) in s.v: break
                        cells.append(yy - j)
                    if k < 3 and len(cells) > 2:
                        for c in cells[:-1]: put(vx, c, vz, 'chain', axis='y')
                        put(vx, cells[-1], vz, 'lantern' if k else 'soul_lantern', hanging='true')
                    else:
                        for i, c in enumerate(cells): put(vx, c, vz, 'cave_vines' if i == len(cells) - 1 else 'cave_vines_plant', berries=str(i == len(cells) - 1 or n.random() < .15).lower())
                    break
    for x, y, z in list(s.v):                                               # join up the railings
        b, props = s.v[x, y, z]
        if b.endswith('_fence'):
            for side, (dx, dz) in dict(east=(1, 0), west=(-1, 0), south=(0, 1), north=(0, -1)).items():
                props[side] = str(s.v.get((x + dx, y, z + dz), ('',))[0].endswith('_fence')).lower()
    for y, r in ((H1, 10.6), (H2, 7.6)):                                    # nothing may grow into the living space
        for x, z, _ in disc(C, C, r):
            for up in (1, 2, 3):
                if (x, y + up, z) not in s.v: air.add((x, y + up, z))
    s.inside = {c for c in air if c not in s.v and c[1] >= 0}
    def on_floor(who, a, r, y, role):
        x, z = map(round, pol(math.radians(a), r)); return who, x, y, z, {'Role': role}
    s.put_loot = (C + 2, 0, C + 1); put(*s.put_loot, 'barrel', facing='up'); s.loot = {s.put_loot: 'elf'}
    mobs = [on_floor('elf', 270, 6, H2 + 1, 2), on_floor('elf', 250, 9, H1 + 1, 1), on_floor('elf', 40, 9, H1 + 1, 0),
            on_floor('elf', 140, 9, H1 + 1, 0), ('elf', C + 5, 0, C - 14, {'Role': 1}), ('elf_child', C - 5, 0, C - 13, {'Role': 1})]
    s.no_air = True
    return s, mobs

def glade(s, n=None):
    """The ground about the tree: a moon well, a stone walk to it, moss, flowers and glowing things."""
    n = n or random.Random(9)
    def free(x, y, z, b, **p):
        if (x, y, z) not in s.v: s.v[x, y, z] = (b, p)
    wz = C - 16
    for x in range(C - 5, C + 6):
        for z in range(wz - 5, wz + 6):
            d = math.hypot(x - C, z - wz)
            if d <= 3: s.v[x, 0, z] = ('water', {})
            elif d <= 4.3: s.v[x, 0, z] = ('calcite', {})
    for k in range(6):
        a = k * math.pi / 3
        x, z = round(C + math.cos(a) * 4), round(wz + math.sin(a) * 4)
        s.v[x, 1, z] = ('quartz_pillar', {'axis': 'y'}); s.v[x, 2, z] = ('amethyst_cluster' if k % 2 else 'end_rod', {'facing': 'up'})
    for x in range(C - 20, C + 21):
        for z in range(C - 22, C + 21):
            d = math.hypot(x - C, z - C); r = n.random()
            if abs(x - C) < 2 and wz + 4 < z < C - 3: free(x, 0, z, *(('smooth_quartz_slab', ) if r < .7 else ('moss_carpet',)), **({'type': 'bottom'} if r < .7 else {})); continue
            if d > 21 or math.hypot(x - C, z - wz) < 5: continue
            if r < .10: free(x, 0, z, 'moss_carpet')
            elif r < .16: free(x, 0, z, ('fern', 'grass', 'grass')[int(r * 997) % 3])
            elif r < .19: free(x, 0, z, ('lily_of_the_valley', 'allium', 'azure_bluet', 'blue_orchid')[int(r * 991) % 4])
            elif r < .197: free(x, 0, z, 'flowering_azalea')
    for x, z in ((C - 9, C - 9), (C + 10, C - 7), (C - 13, C + 6), (C + 12, C + 9), (C - 4, C - 20), (C + 6, C - 19)):
        h = 2 + (x + z) % 2
        for y in range(h): s.v[x, y, z] = ('mushroom_stem', {})
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1): s.v[x + dx, h, z + dz] = ('pearlescent_froglight' if not dx and not dz else 'light_blue_stained_glass', {'axis': 'y'} if not dx and not dz else {})
