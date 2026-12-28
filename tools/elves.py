"""Forest elves: models, animations and their tree homes. Model part runs inside the same helper namespace as hobbits.py."""
_g = {'__name__': 'elf_models'}
_src = open(f'{HERE}/gen.py').read().replace("OUT='/home/claude/mod/assets/kobolds_dwarves'", f"OUT={A!r}")
exec(_src.split('def dwarf():')[0], _g)
exec(_src[_src.index('# ---------- animations'):_src.index('def dwarf_anims')], _g)
exec(_src[_src.index('def flip('):_src.index("data={'dwarf'")], _g)
Model, A_, R_, P_, K, keys, wave, export, rgb, mul = (_g[n] for n in ('Model', 'A', 'R', 'P', 'K', 'keys', 'wave', 'export', 'rgb', 'mul'))
TAU, sin = _g['TAU'], _g['sin']
_base = _g['texel']

# hair, tunic, trim, cloak, eyes
ELVES = {'elf_archer': ('6e4526', '46703c', 'd9b95a', '2f4f34', '3f8f5a'),
         'elf_singer': ('e8c66a', 'd9d2c0', '6fb8a8', '7aa6a0', '3a78c8'),
         'elf_keeper': ('e4e8ee', '3c4a78', 'cfd8ea', '6b5a92', '8a5ac8')}
LOOK = ELVES['elf_archer']

def texel(m, i, j, w, h, f, r, kw):
    n = 1 + r.uniform(-.05, .05)
    edge = i == 0 or j == 0 or i == w - 1 or j == h - 1
    hair, tunic, trim, cloak, eyes = LOOK
    def c(x, k=1): return mul(rgb(x), n * k)
    if m == 'eskin':
        if kw.get('face') and f == 'front':
            if j in (6, 7) and i in (2, 3, 4, 9, 10, 11):
                if j == 6: return rgb('2b1c16')
                return rgb(eyes) if i in (3, 4, 9, 10) else rgb('f6f3ee')
            if j == 4 and (2 <= i <= 4 or 9 <= i <= 11): return c(hair, .7)
            if j == 11 and 5 <= i <= 8: return c('b8665a')
        return c('f0cdb0', .9 if edge else 1)
    if m == 'ehair':
        k = (1.14, .92, 1.0, .82, 1.06)[(i * 2 + (j // 5)) % 5]
        return c(hair, k * (1.12 if j % 9 == 2 else 1))
    if m == 'tunic':
        if f in ('front', 'back') and (j >= h - 2): return c(trim)
        if f == 'front' and abs(i - (w - 1) / 2) < 1: return c(trim, .95)
        return c(tunic, .76 if edge else 1.08 if (i + j * 2) % 7 == 0 else 1)
    if m == 'cloak':
        if j >= h - 2 or (f == 'back' and i in (1, w - 2)): return c(trim, .85)
        return c(cloak, .72 if edge else (1.1 if i % 4 == 1 else .9 if i % 4 == 3 else 1))
    if m == 'trim': return c(trim, .78 if edge else 1.12 if (i + j) % 3 == 0 else 1)
    if m == 'leggings': return c('4a4438', .72 if edge else 1.08 if i % 3 == 0 else 1)
    if m == 'boot': return c('6a4a2c', 1.25 if j < 2 else .7 if edge else 1)
    if m == 'bow': return c('a8743c', .7 if edge and w > 2 else 1)
    if m == 'string': return rgb('ece8da')
    if m == 'leafgreen': return c('5fa83e', 1.2 if (i + j) % 2 else .85)
    if m == 'petal': return c('f2a9c8', 1.1 if (i + j) % 2 else .9)
    if m == 'crystal': return c('8ff0ff', 1.15 if (i + j) % 3 == 0 else 1)
    return _base(m, i, j, w, h, f, r, kw)
_g['texel'] = texel
_g['LABEL'] = {}

def elf(name):
    m = Model(name); B = m.bone; C = m.cube
    archer, singer, keeper = (name == n for n in ('elf_archer', 'elf_singer', 'elf_keeper'))
    B('root', (0, 0, 0)); B('body', (0, 12, 0), 'root')
    for s, x in (('r', 2), ('l', -2)):
        B('leg_' + s, (x, 12, 0), 'root')
        C('leg_' + s, x - 1.5, 5, -1.5, 3, 7, 3, 'leggings')
        C('leg_' + s, x - 1.5, 0, -1.5, 3, 5, 3, 'boot', inflate=.25)
        C('leg_' + s, x - 1, 0, -2.6, 2, 1, 1, 'boot')                     # pointed toes
    C('body', -3.5, 12, -2, 7, 10, 4, 'tunic')
    C('body', -3.5, 14, -2, 7, 1, 4, 'leather', inflate=.3)
    C('body', -.5, 14, -2.8, 1, 1, 1, 'crystal', glow=True)
    if archer:
        C('body', -4, 10, -2.3, 8, 3, 5, 'tunic', inflate=-.05)
    else:                                                                # long robes
        C('body', -4, 7, -2.3, 8, 6, 5, 'tunic', inflate=.1)
        C('body', -4.5, 3, -2.8, 9, 4, 6, 'tunic', inflate=-.05)
    B('cloak', (0, 22, 2), 'body', (-7, 0, 0))
    C('cloak', -4, 5, 2.2, 8, 17, 1, 'cloak')
    for x in (-4.6, 2.6): C('body', x, 20.5, -2.4, 2, 2, 5, 'cloak')
    C('body', -1, 21, -2.7, 2, 1, 1, 'trim')
    if archer:
        C('body', -3.5, 14, 3.4, 3, 10, 2, 'leather')                      # quiver
        for x in (-3, -1.6): C('body', x, 23.6, 4, 1, 4, 1, 'bow'); C('body', x - .2, 27, 3.8, 1, 2, 1, 'petal', inflate=-.1)
    B('head', (0, 22, 0), 'body')
    C('head', -3.5, 22, -3.5, 7, 7, 7, 'eskin', face=True)
    C('head', -.5, 23.8, -4.1, 1, 2, 1, 'eskin')
    for sx in (1, -1):                                                    # long pointed ears
        def ex(x, w): return x if sx > 0 else -x - w
        C('head', ex(3.5, 1), 24.5, -.5, 1, 2, 2, 'eskin')
        C('head', ex(4.4, 1), 25.8, 0, 1, 2, 1, 'eskin')
        C('head', ex(5.2, 1), 27.2, .5, 1, 2, 1, 'eskin', inflate=-.2)
    C('head', -3.5, 29, -3.5, 7, 1, 7, 'ehair', inflate=.3)
    for x in (-4.2, 3.2): C('head', x, 27.5, -2.5, 1, 2, 6, 'ehair')
    C('head', -3.8, 27.4, -4, 3, 2, 1, 'ehair'); C('head', .8, 27.8, -4, 3, 2, 1, 'ehair')
    back = 13 if singer else 17 if keeper else 20
    C('head', -3.8, back, 3, 7.6 if False else 8, 30 - back, 1, 'ehair')
    if singer:
        for x in (-4.4, 3.4): C('head', x, 17, -2.2, 1, 10, 1, 'ehair')   # braids
        C('head', -4, 28.6, -4.2, 8, 1, 1, 'leafgreen'); C('head', -4, 28.6, 3.4, 8, 1, 1, 'leafgreen')
        for x in (-4.3, 3.3): C('head', x, 28.6, -3.4, 1, 1, 7, 'leafgreen')
        for x, z in ((-3, -4.5), (0, -4.6), (2.4, -4.5), (-4.6, 0), (3.6, 0)): C('head', x, 28.9, z, 1, 1, 1, 'petal', inflate=.15)
    if keeper:
        C('head', -4, 27.8, -4, 8, 1, 1, 'trim')
        C('head', -.5, 27.5, -4.6, 1, 2, 1, 'crystal', glow=True)
    for s, sx in (('r', 1), ('l', -1)):
        x = 4.9 * sx
        B('arm_' + s, (4 * sx, 21, 0), 'body', (0, 0, 4 * sx))
        C('arm_' + s, x - 1.5, 16, -1.5, 3, 6, 3, 'tunic', inflate=-.1)
        B('forearm_' + s, (x, 16.5, 0), 'arm_' + s)
        C('forearm_' + s, x - 1.5, 12, -1.5, 3, 5, 3, 'trim' if archer else 'tunic', inflate=-.2 if archer else .15)
        C('forearm_' + s, x - 1, 10, -1, 2, 2, 2, 'eskin')
    if archer:
        B('bow', (-4.9, 11, 0), 'forearm_l')
        C('bow', -5.4, 9, -2, 1, 4, 1, 'bow')                              # grip and curved limbs, held upright
        for dy, dz in ((4, -1), (-3, -1)): C('bow', -5.4, 9 + dy, dz - .5, 1, 3, 1, 'bow')
        for y in (16, 3): C('bow', -5.4, y, -.2, 1, 3, 1, 'bow', inflate=-.05)
        C('bow', -5.1, 4, .7, .4 if False else 1, 14, 1, 'string', inflate=-.4)
    if keeper:
        B('staff', (4.9, 11, -1), 'forearm_r')
        C('staff', 4.4, 0, -2.4, 1, 28, 1, 'bow')
        C('staff', 3.4, 28, -2.4, 3, 1, 1, 'bow'); C('staff', 3.4, 29, -2.4, 1, 3, 1, 'bow'); C('staff', 5.4, 29, -2.4, 1, 3, 1, 'bow')
        C('staff', 3.9, 29.5, -2.9, 2, 3, 2, 'crystal', glow=True)
    return m

def still(x, y, z, L): return R_(K((0, (x, y, z)), (L, (x, y, z))))

def elf_anims():
    a = {}
    a['idle'] = A_(4, True, body=P_(wave(4, 16, 1, .2)), head=R_(keys(4, 16, lambda p: (2 * sin(TAU * p), 7 * sin(TAU * p), 0))),
                   cloak=R_(keys(4, 16, lambda p: (-3 - 3 * sin(TAU * p), 0, 0))), arm_r=R_(wave(4, 12, 2, 2)), arm_l=R_(wave(4, 12, 2, -2)))
    a['walk'] = A_(1.0, True, leg_r=R_(wave(1.0, 8, 0, 30)), leg_l=R_(wave(1.0, 8, 0, -30)), arm_r=R_(wave(1.0, 8, 0, -24)),
                   arm_l=R_(wave(1.0, 8, 0, 24)), cloak=R_(keys(1.0, 8, lambda p: (-22 - 5 * sin(TAU * 2 * p), 0, 0))), body=R_(wave(1.0, 8, 1, 3)))
    a['greet'] = A_(2.2, False,                                             # hand on the heart and a slight bow
                    arm_r=R_(K((0, (0, 0, 0)), (.5, (38, 0, -18)), (1.6, (38, 0, -18)), (2.2, (0, 0, 0)))),
                    forearm_r=R_(K((0, (0, 0, 0)), (.5, (62, -55, 0)), (1.6, (62, -55, 0)), (2.2, (0, 0, 0)))),
                    body=R_(K((0, (0, 0, 0)), (.7, (-16, 0, 0)), (1.4, (-16, 0, 0)), (2.2, (0, 0, 0)))),
                    head=R_(K((0, (0, 0, 0)), (.7, (-14, 0, 0)), (1.4, (-14, 0, 0)), (2.2, (0, 0, 0)))))
    a['shoot'] = A_(2.4, True,
                    bow=R_(K((0, (-20, 0, 0)), (.5, (-90, 0, 0)), (1.8, (-90, 0, 0)), (2.4, (-20, 0, 0)))),
                    body=still(0, -28, 0, 2.4), head=still(0, 26, 0, 2.4),
                    arm_l=R_(K((0, (20, 0, 0)), (.5, (90, 28, 0)), (1.8, (90, 28, 0)), (2.4, (20, 0, 0)))),
                    arm_r=R_(K((0, (20, 0, 0)), (.5, (88, -10, 0)), (1.3, (86, 34, 0)), (1.75, (86, 34, 0)), (1.85, (80, 50, 0)), (2.4, (20, 0, 0)))),
                    forearm_r=R_(K((0, (0, 0, 0)), (.5, (8, -20, 0)), (1.3, (20, -125, 0)), (1.75, (20, -125, 0)), (1.85, (20, -80, 0)), (2.4, (0, 0, 0)))))
    a['sing'] = A_(4, True, body=R_(keys(4, 16, lambda p: (3, 7 * sin(TAU * p), 4 * sin(TAU * p)))),
                   head=R_(keys(4, 16, lambda p: (13 + 4 * sin(2 * TAU * p), 0, -6 * sin(TAU * p)))),
                   arm_r=R_(keys(4, 16, lambda p: (25, 0, 38 + 12 * sin(TAU * p)))), arm_l=R_(keys(4, 16, lambda p: (25, 0, -38 + 12 * sin(TAU * p)))),
                   forearm_r=still(35, 0, 0, 4), forearm_l=still(35, 0, 0, 4))
    sit = P_(K((0, (0, -10, 0)), (5, (0, -10, 0))))
    a['sit'] = A_(5, True, root=sit, leg_r=R_(keys(5, 20, lambda p: (82 + 9 * sin(TAU * 2 * p), 0, 3))),
                  leg_l=R_(keys(5, 20, lambda p: (82 - 9 * sin(TAU * 2 * p), 0, -3))), body=still(6, 0, 0, 5),
                  head=R_(keys(5, 20, lambda p: (10 * sin(TAU * p), 14 * sin(TAU * p), 0))), arm_r=still(-24, 0, 10, 5), arm_l=still(-24, 0, -10, 5),
                  cloak=still(8, 0, 0, 5))
    return a

# ================ tree homes
def elf_home(st, random, math):
    """A great tree with a round platform, a pointed copper pavilion, a winding stair and a bridge to a lookout."""
    s = st.S(); n = random.Random(5)
    def put(x, y, z, b, **p): s.v[x, y, z] = (b, p)
    def free(x, y, z, b, **p):
        if (x, y, z) not in s.v: put(x, y, z, b, **p)
    def disc(cx, cz, r):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                if math.hypot(x - cx, z - cz) <= r: yield x, z, math.hypot(x - cx, z - cz)
    def leaves(cx, cy, cz, rx, ry, flowers=.06, hang=.0):
        for x, z, _ in disc(cx, cz, rx):
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                d = ((x - cx) ** 2 + (z - cz) ** 2) / rx ** 2 + ((y - cy) / ry) ** 2
                if d < 1 + n.uniform(-.3, .05):
                    free(x, y, z, 'flowering_azalea_leaves' if n.random() < flowers else 'azalea_leaves' if (x + z) % 3 else 'oak_leaves', persistent='true')
    def vines(cx, cy, cz, r, count):
        for _ in range(count):
            x, z = cx + n.randint(-r, r), cz + n.randint(-r, r)
            for y in range(cy - 6, cy + 8):
                if (x, y, z) in s.v and 'leaves' in s.v[x, y, z][0] and (x, y - 1, z) not in s.v:
                    for k in range(1, n.randint(2, 5)):
                        if (x, y - k, z) in s.v: break
                        put(x, y - k, z, 'cave_vines_plant', berries=str(n.random() < .4).lower())
                    break
    def lamp(x, y, z, drop, kind='soul_lantern'):
        for k in range(1, drop): put(x, y - k, z, 'chain', axis='y')
        put(x, y - drop, z, kind, hanging='true')
    T, H = 14, 11                                                   # trunk centre, platform height
    # trunk with spreading roots
    for y in range(0, H + 10):
        r = 2.3 if y < 2 else 1.6 if y < H + 5 else 1.0
        for x, z, _ in disc(T, T, r): put(x, y, z, 'dark_oak_log', axis='y')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in range(2, 5 + n.randint(0, 1)):
            x, z = T + dx * k, T + dz * k
            for y in range(0, max(1, 4 - k)): put(x, y, z, 'dark_oak_log', axis='x' if dx else 'z')
    # platform: pale planks, dark rim, curved braces under it
    for x, z, d in disc(T, T, 7.3):
        if (x, H, z) not in s.v: put(x, H, z, 'stripped_birch_wood' if d > 6.2 else 'birch_planks', **({'axis': 'x'} if d > 6.2 else {}))
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(2, 7): put(T + dx * k, H - max(1, 6 - k), T + dz * k, 'stripped_dark_oak_log', axis='x' if dx else 'z')
    for x, z, d in disc(T, T, 7.3):
        if d > 6.2 and not (z < T and abs(x - T) < 2):               # open where the stair and bridge arrive
            if not (x > T + 5 and abs(z - T) < 2): put(x, H + 1, z, 'birch_fence', **{a: 'true' for a in ('north', 'south', 'east', 'west')})
    # the house: slender posts, arched windows, a tall pointed roof of green copper
    ring = [(x, z, d) for x, z, d in disc(T, T, 4.6) if d > 3.5]
    posts = [(T + dx, T + dz) for dx, dz in ((4, 2), (2, 4), (-2, 4), (-4, 2), (-4, -2), (-2, -4), (2, -4), (4, -2))]
    for x, z, d in ring:
        door = z < T and abs(x - T) < 2
        for y in range(H + 1, H + 5):
            if (x, z) in posts: put(x, y, z, 'stripped_birch_log', axis='y')
            elif not door:
                if y == H + 1: put(x, y, z, 'birch_planks')
                elif y < H + 4: put(x, y, z, 'light_blue_stained_glass' if (x + z) % 3 else 'yellow_stained_glass')
                else: put(x, y, z, 'birch_slab', type='top')
    def roof_ring(y, r, inner):
        for x, z, d in disc(T, T, r):
            if d <= inner: continue
            f = ('east' if x < T else 'west') if abs(x - T) > abs(z - T) else ('south' if z < T else 'north')
            put(x, y, z, 'oxidized_cut_copper_stairs', facing=f, half='bottom')
    for y, r in ((H + 5, 6.2), (H + 6, 5.2), (H + 7, 4.1), (H + 8, 3.1), (H + 9, 2.3), (H + 10, 1.5)):
        roof_ring(y, r, r - 1.6)
    for y in (H + 11, H + 12): put(T, y, T, 'oxidized_copper')
    put(T, H + 13, T, 'end_rod', facing='up')
    for x, z in posts: lamp(T + (x - T) * 3 // 2, H + 5, T + (z - T) * 3 // 2, 1 + (x + z) % 2)
    # the winding stair, from the ground to the open side of the platform
    steps = H * 2
    for i in range(steps):
        a = math.pi * 1.5 - (steps - 1 - i) * .235
        for r in (3.0, 4.0, 5.0):
            x, z = round(T + math.cos(a) * r), round(T + math.sin(a) * r)
            y = (i + 1) // 2
            if i % 2: put(x, y, z, 'spruce_slab', type='bottom')
            else: put(x, y, z, 'spruce_slab', type='top')
            if y == H: s.v.pop((x, y + 1, z), None)
        x, z = round(T + math.cos(a) * 5.9), round(T + math.sin(a) * 5.9)
        if i % 2 == 0 and i < steps - 3:
            put(x, (i + 1) // 2 + 1, z, 'birch_fence')
            if i % 8 == 4: put(x, (i + 1) // 2 + 2, z, 'soul_lantern', hanging='false')
    # a sagging rope bridge to the lookout tree
    U = T + 18
    for x in range(T + 8, U - 3):
        t = (x - (T + 8)) / (U - 4 - (T + 8))
        y = H - round(math.sin(t * math.pi) * 1.2)
        for z in (T - 1, T, T + 1): put(x, y, z, 'spruce_slab', type='top')
        for z in (T - 2, T + 2):
            put(x, y, z, 'stripped_dark_oak_log', axis='x'); put(x, y + 1, z, 'birch_fence', east='true', west='true')
        if x % 4 == 1: put(x, y + 2, T - 2, 'lantern', hanging='false'); put(x, y + 2, T + 2, 'lantern', hanging='false')
    for y in range(0, H + 7):
        for x, z, _ in disc(U, T, 1.2 if y < H + 4 else .5): put(x, y, z, 'dark_oak_log', axis='y')
    for x, z, d in disc(U, T, 3.6):
        if (x, H, z) not in s.v: put(x, H, z, 'birch_planks')
        if d > 2.6 and not (x < U and abs(z - T) < 2): put(x, H + 1, z, 'birch_fence')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in (2, 3): put(U + dx * k, H - (4 - k), T + dz * k, 'stripped_dark_oak_log', axis='x' if dx else 'z')
    # crowns, high enough to leave the roof in view
    for x, y, z, rx, ry in ((T - 7, H + 10, T + 2, 5.5, 3), (T + 6, H + 12, T + 5, 6, 3.2), (T - 1, H + 14, T + 8, 7, 3.5),
                            (T + 4, H + 13, T - 6, 4.2, 2.4), (T - 6, H + 13, T - 4, 4, 2.4), (U, H + 8, T, 5, 2.8)):
        leaves(x, y, z, rx, ry)
    for dx, dy, dz in ((-1, 0, 0), (1, 1, 1), (0, 3, 1), (1, 2, -1), (-1, 2, -1)):   # boughs holding the crowns
        for k in range(1, 7): free(T + dx * k, H + 6 + dy + k // 2, T + dz * k, 'dark_oak_log', axis='y')
    vines(T, H + 11, T, 12, 90); vines(U, H + 7, T, 5, 16)
    # life on the platforms and below
    put(T - 5, H + 1, T - 3, 'barrel', facing='up'); put(T - 5, H + 2, T - 3, 'potted_blue_orchid')
    put(U, H + 1, T + 2, 'barrel', facing='up'); put(U, H + 2, T + 2, 'lantern', hanging='false')
    for x, z, d in disc(T + 3, T, 17):
        if (x, 0, z) not in s.v and n.random() < .09:
            put(x, 0, z, n.choice(('fern', 'fern', 'grass', 'grass', 'azure_bluet', 'blue_orchid', 'allium', 'flowering_azalea', 'brown_mushroom')))
    for x, z in ((T - 6, T - 8), (T + 8, T - 9), (T - 10, T + 3), (T + 12, T + 7)):
        put(x, 0, z, 'mossy_cobblestone'); put(x, 1, z, 'mossy_cobblestone'); put(x, 2, z, 'soul_lantern', hanging='false')
    return s
