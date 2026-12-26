"""Kobold village carved into a natural cavern: no box, dwellings dug into the rock."""
import math, random
from structures import S, crystal, lantern, connect

W, H, D = 68, 34, 64          # x, y, z
BASE = 6                      # main floor level
CX, CZ = 33, 29               # middle of the great hall

def noise3(seed, scale):
    cache = {}
    def lat(p):
        if p not in cache: cache[p] = random.Random(hash((seed,) + p)).uniform(-1, 1)
        return cache[p]
    def f(x, y, z):
        x, y, z = x / scale, y / scale, z / scale
        ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
        t = [c - i for c, i in ((x, ix), (y, iy), (z, iz))]
        u, v, w = [a * a * (3 - 2 * a) for a in t]
        r = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    r += lat((ix + dx, iy + dy, iz + dz)) * (u if dx else 1 - u) * (v if dy else 1 - v) * (w if dz else 1 - w)
        return r
    return f

big, small, tone = noise3(1, 8.0), noise3(2, 3.5), noise3(3, 5.0)

def inside_bounds(x, y, z): return 0 <= x < W and 0 <= y < H and 0 <= z < D

def build():
    rnd = random.Random(42)
    blobs = [  # centre, radii
        ((33, 11, 29), (19, 15, 17)),   # great hall
        ((31, 9, 13), (13, 9, 10)),     # entrance hollow
        ((34, 13, 48), (12, 14, 11)),   # shrine grotto
        ((17, 10, 38), (11, 9, 10)),    # west pocket
        ((50, 12, 33), (10, 13, 12)),   # tower cavity
        ((18, 9, 20), (9, 8, 9)),
    ]
    air = set()
    floor = {}
    for x in range(W):
        for z in range(D):
            h = BASE + int(round(max(0, big(x, 0, z) * 2.2)))
            if z >= 40 and abs(x - 34) < 13: h = BASE + min(3, max(0, (z - 39) // 2))   # steps up to the shrine
            floor[x, z] = h
    # lava rift across the hall
    rift = set()
    for x in range(12, 56):
        mid = 22 + 3.2 * math.sin(x * .19) + 1.2 * math.sin(x * .57)
        half = 1.9 + .9 * small(x, 0, 7)
        for z in range(D):
            if abs(z - mid) <= half: rift.add((x, z)); floor[x, z] = 1

    for x in range(1, W - 1):
        for z in range(1, D - 1):
            for y in range(1, H - 2):
                for (c, r) in blobs:
                    d = math.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2)
                    if d < 1 + big(x, y, z) * .28 + small(x, y, z) * .13:
                        if y > floor[x, z]: air.add((x, y, z))
                        break
    # two natural tunnels out into the world
    def tunnel(a, b, r):
        n = int(max(abs(b[i] - a[i]) for i in range(3))) + 1
        for i in range(n + 1):
            p = [a[k] + (b[k] - a[k]) * i / n for k in range(3)]
            p[0] += 2.0 * math.sin(i * .35); p[2] += 1.2 * math.sin(i * .5)
            for x in range(int(p[0] - r - 1), int(p[0] + r + 2)):
                for y in range(BASE + 1, int(p[1] + r + 2)):
                    for z in range(int(p[2] - r - 1), int(p[2] + r + 2)):
                        if inside_bounds(x, y, z) and math.dist((x, y, z), p) <= r + small(x, y, z) * .7: air.add((x, y, z))
    tunnel((31, 9, 12), (27, 9, 0), 3.2)
    tunnel((16, 9, 36), (0, 9, 46), 2.6)

    deco = {}            # anything that is not plain rock
    rock_add = set()     # rock put back into the cavern (ledges, stairs, columns, stalagmites)
    keep_clear = set()

    def put(x, y, z, b, **p): deco[x, y, z] = (b, p); air.discard((x, y, z))
    def solid(x, y, z):
        if inside_bounds(x, y, z): rock_add.add((x, y, z)); air.discard((x, y, z))
    def carve(x, y, z):
        if inside_bounds(x, y, z): air.add((x, y, z)); rock_add.discard((x, y, z)); deco.pop((x, y, z), None); keep_clear.add((x, y, z))

    # ---------- natural rock bridge over the rift ----------
    for bx in (31, 32, 33, 34, 35):
        zs = [z for z in range(D) if (bx, z) in rift]
        if not zs: continue
        a, b = min(zs) - 1, max(zs) + 1
        for z in range(a, b + 1):
            t = (z - a) / max(1, b - a)
            top = BASE + (1 if .2 < t < .8 else 0)
            thick = 1 if .2 < t < .8 else 3
            for y in range(top - thick + 1, top + 1): solid(bx, y, z)
            for y in range(top + 1, top + 5): carve(bx, y, z)
    for (x, z) in rift: put(x, 1, z, 'lava')

    # ---------- dwellings dug into the walls ----------
    mobs_at = []
    ledges = {}
    def dwelling(angle, level, seed):
        r = random.Random(seed)
        a = math.radians(angle)
        dx, dz = math.sin(a), math.cos(a)        # 0 deg = towards the back (+z)
        tx, tz = dz, -dx                          # along the wall
        fy = BASE + level
        t = 4.0
        while t < 30:
            x, z = int(round(CX + dx * t)), int(round(CZ + dz * t))
            if (x, fy + 2, z) not in air: break
            t += .5
        def at(depth, side, up):
            return (int(round(CX + dx * (t + depth) + tx * side)), fy + up, int(round(CZ + dz * (t + depth) + tz * side)))
        def steps(lo, hi, stp=.5):
            v = lo
            while v <= hi + 1e-6: yield v; v += stp
        # rock face around the door, so the house really sits inside the wall
        for dp in steps(.5, 9):
            for sd in steps(-5, 5):
                for up in range(-1, 8):
                    if (sd / 5.2) ** 2 + ((up - 2) / 5.5) ** 2 < 1: solid(*at(dp, sd, up))
        # room
        for dp in steps(2, 7):
            for sd in steps(-3.2, 3.2):
                for up in range(1, 5):
                    if ((dp - 4.5) / 2.8) ** 2 + (sd / 3.4) ** 2 + (max(0, up - 1) / 3.6) ** 2 <= 1.05: carve(*at(dp, sd, up))
        # doorway
        for dp in steps(-1.5, 3):
            for sd in (-.5, 0, .5):
                for up in (1, 2, 3): carve(*at(dp, sd, up))
        # ledge in front
        for dp in steps(-3, .5):
            for sd in steps(-3.5, 3.5):
                if dp < -2.4 and abs(sd) > 2.5: continue
                x, y, z = at(dp, sd, 0)
                for yy in range(max(1, y - 2 - int(r.random() * 2)), y + 1): solid(x, yy, z)
                for up in range(1, 4): carve(x, y + up, z)
        ledges[int(angle)] = at(-2.2, 0, 0)
        # bone frame, lanterns and lit windows
        for sd in (-2, 2):
            for up in (1, 2, 3): put(*at(0, sd * .75, up), 'bone_block', axis='y')
            put(*at(.4, sd * 1.35, 2), 'purple_stained_glass'); put(*at(1.4, sd * 1.35, 2), 'shroomlight')
        for sd in (-1, 0, 1): put(*at(0, sd, 4), 'bone_block', axis='x' if abs(dz) > abs(dx) else 'z')
        # stretched-hide awning over the door, on bone posts
        for sd in steps(-2.2, 2.2):
            put(*at(-.6, sd, 5), 'red_wool' if abs(sd) % 2 < 1 else 'brown_wool')
            put(*at(-1.6, sd, 4), 'brown_wool' if abs(sd) % 2 < 1 else 'red_wool')
        for sd in (-2.2, 2.2):
            for up in (1, 2, 3): put(*at(-1.7, sd, up), 'dark_oak_fence')
        put(*at(-1.6, -1, 3), 'lantern', hanging='true'); put(*at(-1.6, 1, 3), 'lantern', hanging='true')
        put(*at(4.5, -2, 1), 'campfire', lit='true')
        # inside
        put(*at(5.6, -1.6, 1), 'barrel', facing='up'); put(*at(5.6, -1.6, 2), 'skeleton_skull')
        for sd in (.8, 1.8):
            put(*at(5.6, sd, 1), 'red_carpet')
        put(*at(4.5, 0, 4), 'lantern', hanging='true')
        put(*at(3.4, 2.4, 1), 'crafting_table')
        mobs_at.append(at(3.5, 0, 1))
        # rough stair along the wall down to the cavern floor
        if level >= 3:
            side = 1 if r.random() < .5 else -1
            for i in range(1, level + 3):
                for w in (-2.2, -1.4, -.6):
                    x, y, z = at(w, side * (3.5 + i), -i)
                    if y < BASE: continue
                    for yy in range(BASE, y + 1): solid(x, yy, z)
                    for up in range(1, 4): carve(x, y + up, z)

    for i, (angle, level) in enumerate(((-52, 0), (-92, 6), (-128, 1), (58, 6), (92, 0), (128, 3), (-34, 8), (34, 9))):
        dwelling(angle, level, 100 + i)

    # ---------- hanging bridges between the upper ledges ----------
    def bridge(a, b, sag):
        n = int(math.dist((a[0], a[2]), (b[0], b[2])) * 2)
        px, pz = -(b[2] - a[2]), b[0] - a[0]
        ln = math.hypot(px, pz); px, pz = px / ln, pz / ln
        for i in range(n + 1):
            t = i / n
            x = a[0] + (b[0] - a[0]) * t; z = a[2] + (b[2] - a[2]) * t
            yf = a[1] + (b[1] - a[1]) * t - sag * math.sin(math.pi * t) + 1     # walking surface
            y = int(math.floor(yf * 2 + .5)) / 2
            cy = int(math.ceil(y)) - 1
            half = 'top' if y == int(y) else 'bottom'
            for w in (-1, 0, 1):
                q = (int(round(x + px * w)), cy, int(round(z + pz * w)))
                if q in air or deco.get(q, ('',))[0] == 'dark_oak_slab':
                    put(*q, 'dark_oak_slab', type=half)
                    for up in (1, 2, 3):
                        h = (q[0], q[1] + up, q[2])
                        if h not in deco and h not in air: carve(*h)
                    keep_clear.add(q)
            for w in (-1.7, 1.7):
                q = (int(round(x + px * w)), cy + 1, int(round(z + pz * w)))
                if q in air and (q[0], q[1] - 1, q[2]) not in air:
                    put(*q, 'dark_oak_fence')
                    if i % 12 == 6 and (q[0], q[1] + 1, q[2]) in air: put(q[0], q[1] + 1, q[2], 'lantern', hanging='false')
    bridge(ledges[-92], ledges[58], 1.6)
    bridge(ledges[-34], ledges[34], 1.0)

    # ---------- watch tower: a giant stalagmite grown into a stalactite, hollowed out ----------
    tx, tz = 49, 31
    for y in range(BASE - 2, H - 3):
        k = (y - BASE) / (H - 3 - BASE)
        rad = 3.4 + 3.0 * (1 - min(1, k * 2.6)) + 3.6 * max(0, k - .62) / .38
        for x in range(tx - 8, tx + 9):
            for z in range(tz - 8, tz + 9):
                d = math.hypot(x - tx, z - tz) - small(x, y, z) * .9
                if d <= rad:
                    if d < 2.4 and BASE < y < BASE + 17: carve(x, y, z)
                    elif inside_bounds(x, y, z) and (x, y, z) not in keep_clear: solid(x, y, z)
    for x in range(tx - 9, tx):                       # door faces the hall (west)
        for z in (tz, tz + 1):
            for y in (BASE + 1, BASE + 2, BASE + 3):
                carve(x, y, z)
    for i, y in enumerate((BASE + 6, BASE + 10, BASE + 14)):
        for ux, uz in (((-1, 0), (0, -1), (-1, 0))[i],):
            d = 1
            while (tx + ux * d, y, tz + uz * d) not in air and d < 3: d += 1
            while (tx + ux * d, y, tz + uz * d) not in air and d < 9:
                put(tx + ux * d, y, tz + uz * d, 'purple_stained_glass'); put(tx + ux * d, y + 1, tz + uz * d, 'purple_stained_glass'); d += 1
        put(tx, y - 1, tz + 1, 'sea_lantern'); put(tx, y - 2 + 3, tz + 2, 'soul_lantern', hanging='false')
    for y in range(BASE + 1, BASE + 15): put(tx + 1, y, tz + 1, 'chain', axis='y')
    put(tx, BASE + 4, tz, 'soul_lantern', hanging='false')

    # ---------- shrine: dragon skull breaking out of the back wall ----------
    bz = CZ + 8
    while (34, BASE + 9, bz) in air and bz < D - 6: bz += 1
    sk = bz - 3                                        # front of the cranium
    fy = floor[34, sk - 6]
    for x in range(30, 39):                            # rock the skull grows from
        for y in range(fy + 1, fy + 14):
            for z in range(sk + 2, sk + 6):
                if ((x - 34) / 5) ** 2 + ((y - fy - 7) / 7) ** 2 < 1.1: solid(x, y, z)
    for x in range(31, 38):
        for y in range(fy + 6, fy + 11):
            for z in range(sk, sk + 3):
                if not (y == fy + 10 and x in (31, 37)): put(x, y, z, 'bone_block', axis='y')
    for x0 in (32, 35):
        for x in (x0, x0 + 1):
            for y in (fy + 8, fy + 9): put(x, y, sk, 'blackstone')
    put(33, fy + 8, sk, 'sea_lantern'); put(35, fy + 8, sk, 'sea_lantern')
    for x in range(33, 36):
        for z in range(sk - 3, sk):
            put(x, fy + 6, z, 'bone_block', axis='z'); put(x, fy + 7, z, 'bone_block', axis='z')
    put(33, fy + 7, sk - 3, 'blackstone'); put(35, fy + 7, sk - 3, 'blackstone')
    for x in (33, 35):
        for z in (sk - 3, sk - 1): put(x, fy + 5, z, 'pointed_dripstone', vertical_direction='down', thickness='tip')
    for x, d in ((31, -1), (37, 1)):
        for ox, oy, oz in ((0, 9, 1), (1, 9, 1), (1, 10, 1), (2, 10, 0), (2, 11, 0), (3, 11, 0), (3, 12, -1)):
            put(x + d * ox, fy + oy, sk + oz, 'polished_basalt', axis='y')
    for x in range(32, 37):                            # altar under the jaws
        for z in range(sk - 2, sk + 2):
            put(x, fy + 1, z, 'polished_blackstone_bricks')
    for x in range(33, 36): put(x, fy + 2, sk, 'crying_obsidian')
    put(34, fy + 3, sk, 'gold_block')
    for x in (30, 38):
        for z in (sk - 4, sk - 9):
            y = floor[x, z]
            for i in (1, 2, 3): put(x, y + i, z, 'polished_basalt', axis='y')
            put(x, y + 4, z, 'soul_campfire', lit='true')

    # ---------- turn the rock into blocks ----------
    s = S()
    shell = set(rock_add)
    for (x, y, z) in list(air) + list(deco):
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                for oz in range(-2, 3):
                    p = (x + ox, y + oy, z + oz)
                    if inside_bounds(*p) and p not in air and p not in deco: shell.add(p)
    for p in shell:
        x, y, z = p
        v = tone(x, y * 2.2, z) + .35 * small(x, y, z)
        band = y + int(2 * big(x, y, z))
        b = ('smooth_basalt' if v < -.34 else 'blackstone' if v < -.08 else 'tuff' if v > .42 else 'deepslate')
        if band % 11 in (4, 5) and v > -.05: b = 'dripstone_block'
        if (p[0], p[1] + 1, p[2]) in air and v > .2: b = 'cobbled_deepslate'
        s.set(x, y, z, b)
    for p, (b, props) in deco.items(): s.set(*p, b, **props)

    # ---------- paths, spikes, crystals, lights ----------
    def is_air(x, y, z): return (x, y, z) in air
    for i in range(0, 41):                             # worn path: entrance -> bridge -> shrine
        z = 3 + i
        x = int(round(33 + 3 * math.sin(z * .22) * (0 if 17 < z < 28 else 1) - (5 if z < 8 else 0)))
        for ox in (-1, 0, 1):
            for y in range(H - 2, 1, -1):
                if (x + ox, y, z) in s.v and is_air(x + ox, y + 1, z) and y <= BASE + 4:
                    s.set(x + ox, y, z, 'polished_blackstone' if rnd.random() < .8 else 'crying_obsidian'); break

    near_path = lambda x, z: 27 <= x <= 41
    ceil_spots = [p for p in air if (p[0], p[1] + 1, p[2]) in s.v and p[1] > BASE + 8 and (p[0], p[1] - 3, p[2]) in air]
    floor_spots = [p for p in air if (p[0], p[1] - 1, p[2]) in s.v and p[1] <= BASE + 4 and p not in keep_clear and not near_path(p[0], p[2])
                   and s.v[p[0], p[1] - 1, p[2]][0] in ('deepslate', 'blackstone', 'tuff', 'cobbled_deepslate', 'smooth_basalt', 'dripstone_block')]
    ceil_spots.sort(); floor_spots.sort(); rnd.shuffle(ceil_spots); rnd.shuffle(floor_spots)
    def occupy(x, y, z, b, **p): air.discard((x, y, z)); s.set(x, y, z, b, **p)
    for x, y, z in ceil_spots[:85]:                    # stalactites
        n = rnd.choice((1, 2, 2, 3, 4))
        if not all((x, y - i, z) in air for i in range(n + 2)): continue
        for i in range(n):
            occupy(x, y - i, z, 'pointed_dripstone', vertical_direction='down', thickness='tip' if i == n - 1 else 'frustum' if i == n - 2 else 'middle')
    for x, y, z in ceil_spots[85:215]:
        if (x, y, z) in air: occupy(x, y, z, 'amethyst_cluster', facing='down')
    lamps = []
    for x, y, z in ceil_spots[215:]:
        if len(lamps) >= 14: break
        if all(math.dist((x, y, z), q) > 9 for q in lamps) and all((x, y - i, z) in air for i in range(6)):
            n = rnd.randint(1, 3)
            for i in range(n): occupy(x, y - i, z, 'chain', axis='y')
            occupy(x, y - n, z, 'soul_lantern', hanging='true'); lamps.append((x, y, z))
    for x, y, z in floor_spots[:55]:                   # stalagmites
        n = rnd.choice((1, 1, 2, 3))
        if not all((x, y + i, z) in air for i in range(n + 1)): continue
        for i in range(n):
            occupy(x, y + i, z, 'pointed_dripstone', vertical_direction='up', thickness='tip' if i == n - 1 else 'frustum' if i == n - 2 else 'middle')
    for x, y, z in floor_spots[55:110]:
        if (x, y, z) in air: occupy(x, y, z, 'amethyst_cluster', facing='up')

    # big crystal outcrops
    for x, z, h, lean in ((22, 10, 6, (-1, 1)), (45, 14, 5, (1, -1)), (12, 40, 8, (1, 0)), (26, 50, 10, (-1, 1)), (43, 50, 9, (1, 1)), (19, 17, 5, (-1, -1)), (41, 41, 6, (1, 0))):
        y = next((yy for yy in range(BASE - 1, BASE + 9) if (x, yy, z) in s.v and (x, yy + 1, z) in air), None)
        if y is None: continue
        tmp = S(); crystal(tmp, 10, 0, 10, h, lean, 1)
        for (px, py, pz), (b, props) in tmp.v.items():
            q = (px - 10 + x, py + y + 1, pz - 10 + z)
            if q in air: occupy(*q, b, **props)

    # drop anything that would pop off in game because nothing holds it
    loose = ('lantern', 'soul_lantern', 'amethyst_cluster', 'pointed_dripstone', 'chain', 'skeleton_skull', 'red_carpet')
    def holds(q, b):
        n = s.v.get(q)
        if not n: return False
        if n[0] == b or n[0] == 'chain': return True
        return n[0] not in ('lantern', 'soul_lantern', 'amethyst_cluster', 'pointed_dripstone', 'skeleton_skull', 'red_carpet', 'lava')
    while True:
        bad = []
        for (x, y, z), (b, p) in s.v.items():
            if b not in loose or b == 'chain': continue
            down = p.get('hanging') == 'true' or p.get('facing') == 'down' or p.get('vertical_direction') == 'down'
            if not holds((x, y + 1 if down else y - 1, z), b): bad.append((x, y, z))
        if not bad: break
        for q in bad: del s.v[q]; air.add(q)
    air.difference_update(s.v)
    s.inside = air
    s.ledges = ledges
    connect(s)

    def stand(x, z, y0=BASE):
        for r in range(0, 6):
            for ox in range(-r, r + 1):
                for oz in range(-r, r + 1):
                    for y in range(y0, y0 + 9):
                        a, b, c = x + ox, y + 1, z + oz
                        under = s.v.get((a, b - 1, c))
                        if under and under[0] not in ('lava', 'pointed_dripstone', 'amethyst_cluster') and (a, b, c) in air and (a, b + 1, c) in air:
                            return (a, b, c)
    mobs = [stand(x, z) for x, z in ((33, 16), (38, 12), (25, 14), (30, 33), (38, 34), (24, 32), (34, 42))]
    mobs += [stand(m[0], m[2], m[1] - 1) for m in mobs_at[:6]]
    s.mobs = [('kobold',) + p for p in dict.fromkeys(m for m in mobs if m)]
    return s

def check(s):
    """lava must never touch air sideways or below"""
    for (x, y, z), (b, _) in s.v.items():
        if b == 'lava':
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y - 1, z)):
                assert q in s.v, ('lava leak', (x, y, z), q)

if __name__ == '__main__':
    s = build(); check(s)
    print('blocks', len(s.v), 'air', len(s.inside), 'mobs', len(s.mobs))
