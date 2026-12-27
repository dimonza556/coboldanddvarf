"""Hobbits, their pet mice, rocking chairs, round doors and windows, and the burrow templates.
Executed by make_resources.py in its own namespace (save, write, item, chest, st, NS, A, D are already there)."""
_g = {'__name__': 'hobbit_models'}
_src = open(f'{HERE}/gen.py').read().replace("OUT='/home/claude/mod/assets/kobolds_dwarves'", f"OUT={A!r}")
exec(_src.split('def dwarf():')[0], _g)
exec(_src[_src.index('# ---------- animations'):_src.index('def dwarf_anims')], _g)
exec(_src[_src.index('def flip('):_src.index("data={'dwarf'")], _g)
Model, A_, R_, P_, K, keys, wave, export, rgb, mul = (_g[n] for n in ('Model', 'A', 'R', 'P', 'K', 'keys', 'wave', 'export', 'rgb', 'mul'))
TAU, sin, cos = _g['TAU'], _g['sin'], _g['cos']
_base = _g['texel']

LOOKS = {'': ('6b3f1f', '4f7a35', 'e8dcc0'), '_b': ('c89a48', '9c3a30', 'dfe4e8'), '_c': ('33241c', '2f5a86', 'ead9b0')}  # hair, vest, shirt
LOOK = LOOKS['']

def texel(m, i, j, w, h, f, r, kw):
    n = 1 + r.uniform(-.06, .06)
    edge = i == 0 or j == 0 or i == w - 1 or j == h - 1
    def c(x, k=1): return mul(rgb(x), n * k)
    hair, vest, shirt = LOOK
    if m == 'hskin':
        if kw.get('face') and f == 'front':
            if j in (5, 6) and (i in (3, 4) or i in (9, 10)): return rgb('2a1a12') if j == 6 or i in (4, 9) else rgb('f4f1ea')
            if j == 4 and (2 <= i <= 4 or 9 <= i <= 11): return c(hair)
            if j in (8, 9) and (i in (1, 2) or i in (11, 12)): return c('e8927a')
            if j == 11 and 5 <= i <= 8: return c('8a4a38')
        return c('e2a884', .86 if edge else 1)
    if m == 'curls':
        k = (1.25, .8, 1.0, .9)[((i // 2) * 3 + (j // 2) * 5 + (i + j) // 3) % 4]
        return c(hair, k)
    if m == 'vest':
        if f == 'front' and abs(i - (w - 1) / 2) < 2: return rgb('e3b53c') if j % 4 == 1 and abs(i - (w - 1) / 2) < 1 else c(shirt)
        return c(vest, .7 if edge else 1.1 if (i + j) % 5 == 0 else 1)
    if m == 'shirt': return c(shirt, .8 if edge else 1)
    if m == 'pants': return c('5a4630', .7 if edge else 1.1 if i % 3 == 0 else 1)
    if m == 'cigar':
        if f in ('left', 'right'):
            k = i if f == 'left' else w - 1 - i
            if w >= 6 and 4 <= k <= 5: return rgb('c22f26')
        return c('6e4322', .8 if (i + j) % 3 == 0 else 1)
    if m == 'ember': return rgb('ffb347') if (i + j) % 2 == 0 else c('b8b2a8')
    if m == 'felt': return c(vest, .55 if edge else .75)
    if m == 'feather': return c('e8e4d8', 1 if j % 2 else .8)
    if m == 'fur':
        if kw.get('face') and f in ('right', 'left'):
            k = i if f == 'left' else w - 1 - i
            if 1 <= k <= 2 and 1 <= j <= 2: return rgb('14100e')
        if kw.get('face') and f == 'front' and 1 <= j <= 2 and (i <= 1 or i >= w - 2): return rgb('14100e')
        return c('a9a39c', 1.12 if (i * 3 + j * 7) % 5 == 0 else .9 if (i + j) % 4 == 0 else 1)
    if m == 'belly': return c('e4ddd2', 1)
    if m == 'pink': return c('e79aa0', .85 if edge and w > 2 else 1)
    if m == 'chairwood': return c('8a5a30', .7 if edge else .85 if j % 3 == 0 else 1.05)
    if m == 'cushion': return c('a83432', .65 if edge else 1.2 if (i % 4 == 2 and j % 4 == 2) else 1)
    return _base(m, i, j, w, h, f, r, kw)
_g['texel'] = texel
_g['LABEL'] = {}

# ---------------------------------------------------------------- hobbit
def hobbit(name):
    m = Model(name); B = m.bone; C = m.cube
    B('root', (0, 0, 0)); B('body', (0, 5, 0), 'root')
    for s, sx in (('r', 1), ('l', -1)):
        x = 2 * sx
        B('leg_' + s, (x, 5, 0), 'root')
        C('leg_' + s, x - 1.5, 2, -1.5, 3, 3, 3, 'pants')
        C('leg_' + s, x - 1.5, 1, -1, 3, 1, 2, 'hskin')
        C('leg_' + s, x - 2, 0, -5, 4, 2, 7, 'hskin')       # big feet
        C('leg_' + s, x - 2, 1.6, -2.5, 4, 1, 4, 'curls')   # with curls on top
    C('body', -4, 5, -2.5, 8, 7, 5, 'shirt')
    C('body', -4, 6, -2.5, 8, 6, 5, 'vest', inflate=.35)
    C('body', -4, 5, -2.5, 8, 1, 5, 'leather', inflate=.45)
    C('body', -1, 5, -3.4, 2, 1, 1, 'gold')
    B('head', (0, 12, 0), 'body')
    C('head', -3.5, 12, -3.5, 7, 7, 7, 'hskin', face=True)
    C('head', -1, 13.6, -4.6, 2, 2, 2, 'hskin')
    for x in (-4.5, 3.5): C('head', x, 14, -.5, 1, 3, 2, 'hskin')
    C('head', -4, 17.6, -4, 8, 3, 8, 'curls')
    C('head', -4, 13, 2.2, 8, 5, 2, 'curls')
    for x in (-4.3, 2.3): C('head', x, 16.5, -2, 2, 2, 5, 'curls')
    C('head', -2.5, 19.8, -2.5, 3, 2, 3, 'curls'); C('head', .5, 20, -.5, 3, 1, 3, 'curls')
    C('head', -3, 17.2, -4.2, 2, 2, 1, 'curls'); C('head', 1.5, 17, -4.2, 2, 2, 1, 'curls')
    B('hat', (0, 20, 0), 'head')                             # only the mouse keeper wears it
    C('hat', -6, 20.2, -6, 12, 1, 12, 'felt')
    C('hat', -3.5, 21, -3.5, 7, 4, 7, 'felt')
    C('hat', -3.5, 21, -3.5, 7, 1, 7, 'gold', inflate=.15)
    C('hat', 3.6, 22, -1, 1, 5, 2, 'feather')
    B('cigar', (0, 13, -3.5), 'head')
    C('cigar', .3, 12.6, -8, 1, 1, 5, 'cigar')
    C('cigar', .3, 12.6, -9, 1, 1, 1, 'ember', glow=True)
    for s, sx in (('r', 1), ('l', -1)):
        x = 5.3 * sx
        B('arm_' + s, (4.5 * sx, 11, 0), 'body', (0, 0, 6 * sx))
        C('arm_' + s, x - 1.5, 7, -1.5, 3, 5, 3, 'shirt')
        B('forearm_' + s, (x, 7.5, 0), 'arm_' + s)
        C('forearm_' + s, x - 1.5, 5, -1.5, 3, 3, 3, 'shirt', inflate=-.15)
        C('forearm_' + s, x - 1, 3, -1, 2, 2, 2, 'hskin')
    return m

def still(x, y, z, L): return R_(K((0, (x, y, z)), (L, (x, y, z))))

def hobbit_anims():
    a = {}; L = 3
    a['idle'] = A_(L, True, body=P_(wave(L, 12, 1, .25)), head=R_(keys(L, 12, lambda p: (2 * sin(TAU * p), 8 * sin(TAU * p), 0))),
                   arm_r=R_(wave(L, 12, 2, 2.5)), arm_l=R_(wave(L, 12, 2, -2.5)))
    a['walk'] = A_(.8, True, leg_r=R_(wave(.8, 8, 0, 38)), leg_l=R_(wave(.8, 8, 0, -38)),
                   root=P_(keys(.8, 8, lambda p: (0, .8 * abs(sin(TAU * p)), 0))), body=R_(wave(.8, 8, 2, 4)),
                   arm_r=R_(wave(.8, 8, 0, -30)), arm_l=R_(wave(.8, 8, 0, 30)), head=R_(wave(.8, 8, 2, -3)))
    a['greet'] = A_(2, False, arm_r=R_(K((0, (0, 0, 0)), (.35, (-20, 0, 125)), (1.6, (-20, 0, 125)), (2, (0, 0, 0)))),
                    forearm_r=R_(K((0, (0, 0, 0)), (.35, (0, 0, 20)), (.6, (0, 0, -25)), (.85, (0, 0, 25)), (1.1, (0, 0, -25)), (1.35, (0, 0, 25)), (2, (0, 0, 0)))),
                    head=R_(K((0, (0, 0, 0)), (.4, (6, 0, 8)), (1.6, (6, 0, 8)), (2, (0, 0, 0)))))
    sit = lambda L: dict(root=P_(K((0, (0, -3, 0)), (L, (0, -3, 0)))), leg_r=still(-86, -7, 0, L), leg_l=still(-86, 7, 0, L))
    a['sit'] = A_(3, True, **sit(3), body=still(6, 0, 0, 3), head=R_(keys(3, 12, lambda p: (4 * sin(TAU * p), 8 * sin(TAU * p), 0))),
                  arm_r=still(-32, 0, 0, 3), arm_l=still(-32, 0, 0, 3), forearm_r=still(-48, 0, 0, 3), forearm_l=still(-48, 0, 0, 3))
    L = 5   # in the chair: take the cigar, draw on it, lean back and let the smoke out
    a['smoke'] = A_(L, True, **sit(L),
                    body=R_(K((0, (8, 0, 0)), (1.0, (2, 0, 0)), (2.4, (2, 0, 0)), (3.4, (13, 0, 0)), (L, (8, 0, 0)))),
                    head=R_(K((0, (0, 0, 0)), (1.0, (8, 0, 0)), (2.4, (8, 0, 0)), (3.2, (-18, 8, 0)), (4.2, (-12, -8, 0)), (L, (0, 0, 0)))),
                    arm_r=R_(K((0, (-32, 0, 0)), (.9, (-62, -28, 0)), (2.3, (-62, -28, 0)), (3.2, (-28, 0, 0)), (L, (-32, 0, 0)))),
                    forearm_r=R_(K((0, (-48, 0, 0)), (.9, (-108, 0, 0)), (2.3, (-108, 0, 0)), (3.2, (-40, 0, 0)), (L, (-48, 0, 0)))),
                    arm_l=still(-32, 0, 0, L), forearm_l=still(-48, 0, 0, L))
    a['dance'] = A_(1.2, True, root=P_(keys(1.2, 12, lambda p: (1.6 * sin(TAU * p), 2.4 * abs(sin(TAU * p)), 0))),
                    body=R_(keys(1.2, 12, lambda p: (0, 22 * sin(TAU * p), 9 * sin(TAU * p)))),
                    head=R_(keys(1.2, 12, lambda p: (7 * sin(2 * TAU * p), 0, -12 * sin(TAU * p)))),
                    arm_r=R_(keys(1.2, 12, lambda p: (-10, 0, 100 + 35 * sin(2 * TAU * p)))),
                    arm_l=R_(keys(1.2, 12, lambda p: (-10, 0, -100 + 35 * sin(2 * TAU * p)))),
                    leg_r=R_(keys(1.2, 12, lambda p: (-45 * max(0, sin(TAU * p)), 0, 0))),
                    leg_l=R_(keys(1.2, 12, lambda p: (-45 * max(0, -sin(TAU * p)), 0, 0))))
    return a

for suffix, look in LOOKS.items():
    LOOK = look
    export(hobbit('hobbit' + suffix), hobbit_anims())

# ---------------------------------------------------------------- the little mouse
def mouse():
    m = Model('pet_mouse'); B = m.bone; C = m.cube
    B('root', (0, 0, 0)); B('body', (0, 2, 2), 'root')
    C('body', -2, 1, -2, 4, 4, 6, 'fur'); C('body', -1.5, .7, -1.5, 3, 1, 5, 'belly')
    B('head', (0, 3, -2), 'body')
    C('head', -1.5, 2, -5, 3, 3, 3, 'fur', face=True)
    C('head', -1, 2.2, -6, 2, 2, 1, 'fur'); C('head', -.5, 2.7, -6.6, 1, 1, 1, 'pink')
    for x in (-3, 1): C('head', x, 4.2, -3.5, 2, 2, 1, 'pink')
    for x in (-3, 1.6): C('head', x, 2.6, -5.4, 1, 1, 1, 'belly', inflate=-.4)
    for name, x, z in (('fr', 1, -1.5), ('fl', -2, -1.5), ('br', 1, 2.5), ('bl', -2, 2.5)):
        B('leg_' + name, (x + .5, 1, z + .5), 'root'); C('leg_' + name, x, 0, z, 1, 1, 1, 'pink')
    B('tail1', (0, 2, 4), 'body'); C('tail1', -.5, 1.5, 4, 1, 1, 3, 'pink')
    B('tail2', (0, 2, 7), 'tail1'); C('tail2', -.5, 1.5, 7, 1, 1, 3, 'pink', inflate=-.15)
    B('tail3', (0, 2, 10), 'tail2'); C('tail3', -.5, 1.5, 10, 1, 1, 3, 'pink', inflate=-.25)
    return m

def mouse_anims():
    def tail(L, amp, freq=1): return {f'tail{i}': R_(keys(L, 12, lambda p, i=i: (0, amp * sin(TAU * freq * p - i), 0))) for i in (1, 2, 3)}
    a = {'idle': A_(2, True, head=R_(keys(2, 24, lambda p: (6 * sin(TAU * 4 * p) * (p < .5), 25 * sin(TAU * p), 0))), **tail(2, 24)),
         'walk': A_(.3, True, leg_fr=R_(wave(.3, 6, 0, 45)), leg_bl=R_(wave(.3, 6, 0, 45)), leg_fl=R_(wave(.3, 6, 0, -45)),
                    leg_br=R_(wave(.3, 6, 0, -45)), body=P_(keys(.3, 6, lambda p: (0, .7 * abs(sin(TAU * p)), 0))), **tail(.3, 18)),
         'sit': A_(2.4, True, body=still(-48, 0, 0, 2.4), head=R_(keys(2.4, 24, lambda p: (44 + 9 * sin(TAU * 5 * p) * (p > .5), 0, 0))),
                   leg_fr=P_(K((0, (0, 3, 0)), (2.4, (0, 3, 0)))), leg_fl=P_(K((0, (0, 3, 0)), (2.4, (0, 3, 0)))), **tail(2.4, 30))}
    return a
export(mouse(), mouse_anims())

# ---------------------------------------------------------------- rocking chair
def chair():
    m = Model('rocking_chair'); B = m.bone; C = m.cube
    B('root', (0, 0, 0)); B('rock', (0, 0, 0), 'root')
    for x in (-6, 5):
        C('rock', x, 0, -6, 1, 1, 13, 'chairwood')
        C('rock', x, .6, -8, 1, 1, 2, 'chairwood'); C('rock', x, .6, 7, 1, 1, 2, 'chairwood')
        C('rock', x, 1.4, -9, 1, 1, 1, 'chairwood'); C('rock', x, 1.4, 9, 1, 1, 1, 'chairwood')
        C('rock', x, 1, -5, 1, 6, 1, 'chairwood'); C('rock', x, 1, 4, 1, 6, 1, 'chairwood')
        C('rock', x, 7, 4, 1, 14, 1, 'chairwood')          # back posts
        C('rock', x, 8, -5, 1, 4, 1, 'chairwood'); C('rock', x - .5, 12, -6, 2, 1, 11, 'chairwood')   # arm rests
    C('rock', -6, 7, -6, 12, 1, 11, 'chairwood')
    C('rock', -5, 8, -5.5, 10, 1, 9, 'cushion')
    for y in (11, 14, 18): C('rock', -5, y, 4.2, 10, 2, 1, 'chairwood')
    C('rock', -4, 10, 3.4, 8, 8, 1, 'cushion')
    return m
export(chair(), {'idle': A_(2, True, rock=still(0, 0, 0, 2)),
                 'rock': A_(3.2, True, rock=R_(keys(3.2, 16, lambda p: (6.5 * sin(TAU * p), 0, 0))))})

# ---------------------------------------------------------------- round doors and windows
COLORS = {'green': (74, 128, 52), 'blue': (48, 96, 158), 'red': (156, 52, 40), 'yellow': (206, 156, 44)}
tdir = f'{A}/textures/block'; os.makedirs(tdir, exist_ok=True)
rr = random.Random(9)
for cname, col in COLORS.items():
    img = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            k = (.92 + rr.random() * .12) * (.68 if x % 4 == 3 else 1.12 if x % 4 == 0 else 1)
            img.putpixel((x, y), tuple(min(255, int(v * k)) for v in col) + (255,))
    img.save(f'{tdir}/round_{cname}.png')
pane = Image.new('RGBA', (16, 16))
for y in range(16):
    for x in range(16):
        d = math.hypot(x - 7.5, y - 7.5)
        col = (92, 62, 36) if x in (7, 8) or y in (7, 8) else (255, max(150, int(232 - d * 9)), max(70, int(150 - d * 11)))
        pane.putpixel((x, y), col + (255,))
pane.save(f'{tdir}/round_pane.png')

def box(x0, y0, z0, x1, y1, z1, tex, uv=None):
    faces = {}
    for f in ('north', 'south', 'east', 'west', 'up', 'down'):
        u = uv or ((x0, 16 - y1, x1, 16 - y0) if f in ('north', 'south') else (z0, 16 - y1, z1, 16 - y0) if f in ('east', 'west') else (x0, z0, x1, z1))
        faces[f] = {"texture": '#' + tex, "uv": [round(max(0, min(16, v)), 3) for v in u]}
    return {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": faces}

def door_elements(opened):
    els = []
    for y in range(0, 24, 2):
        half = round(math.sqrt(144 - (y + 1 - 12) ** 2) * 2) / 2
        a0, a1 = 8 - half, 8 + half
        for t0, t1, tex in ((a0, a0 + 1.5, 'frame'), (a0 + 1.5, a1 - 1.5, 'wood'), (a1 - 1.5, a1, 'frame')):
            uv = ((t0 + 4) / 1.5, (24 - y - 2) / 1.5, (t1 + 4) / 1.5, (24 - y) / 1.5)
            if opened:   # swung inwards against the left side of the frame
                els.append(box(0, y, 13 - (t1 + 4), 2, y + 2, 13 - (t0 + 4), tex, uv))
            else:
                els.append(box(t0, y, 13 if tex == 'wood' else 12.5, t1, y + 2, 16 if tex == 'wood' else 16.5, tex, uv))
    if opened: els.append(box(2, 11, -4, 3.5, 13.5, -1.5, 'knob'))
    else: els.append(box(6.75, 10.75, 16, 9.25, 13.25, 17.5, 'knob'))
    return els

def window_elements():
    els = []
    for y in range(0, 16, 2):
        d = abs(y + 1 - 8)
        outer = round(math.sqrt(max(0, 56 - d * d)) * 2) / 2
        inner = round(math.sqrt(max(0, 30 - d * d)) * 2) / 2
        if not outer:
            els.append(box(0, y, 13, 16, y + 2, 16, 'wall')); continue
        els.append(box(0, y, 13, 8 - outer, y + 2, 16, 'wall')); els.append(box(8 + outer, y, 13, 16, y + 2, 16, 'wall'))
        if inner:
            els.append(box(8 - outer, y, 12.5, 8 - inner, y + 2, 16.5, 'frame')); els.append(box(8 + inner, y, 12.5, 8 + outer, y + 2, 16.5, 'frame'))
            els.append(box(8 - inner, y, 13.5, 8 + inner, y + 2, 15, 'pane'))
        else:
            els.append(box(8 - outer, y, 12.5, 8 + outer, y + 2, 16.5, 'frame'))
    return els

YAW = dict(south=0, west=90, north=180, east=270)
variants = {}
for cname in COLORS:
    tex = {"wood": f"{NS}:block/round_{cname}", "frame": "minecraft:block/dark_oak_planks", "knob": "minecraft:block/gold_block",
           "particle": f"{NS}:block/round_{cname}"}
    for opened in (False, True):
        mname = f'hobbit_door_{cname}{"_open" if opened else ""}'
        write(f'{A}/models/block/{mname}.json', {"ambientocclusion": False, "textures": tex, "elements": door_elements(opened)})
        for facing, yaw in YAW.items():
            variants[f'color={cname},facing={facing},open={str(opened).lower()}'] = {"model": f"{NS}:block/{mname}", "y": yaw}
write(f'{A}/blockstates/hobbit_door.json', {"variants": variants})
variants = {}
for cname in COLORS:
    write(f'{A}/models/block/round_window_{cname}.json', {"ambientocclusion": False, "textures": {
        "wall": "minecraft:block/bricks", "frame": f"{NS}:block/round_{cname}", "pane": f"{NS}:block/round_pane", "particle": "minecraft:block/bricks"},
        "elements": window_elements()})
    for facing, yaw in YAW.items():
        variants[f'color={cname},facing={facing}'] = {"model": f"{NS}:block/round_window_{cname}", "y": yaw}
write(f'{A}/blockstates/round_window.json', {"variants": variants})

# item icons
def disc(img, cx, cy, r, col):
    for y in range(16):
        for x in range(16):
            if math.hypot(x - cx, y - cy) <= r: img.putpixel((x, y), col + (255,))
def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1):
        for x in range(x0, x1): img.putpixel((x, y), col + (255,))
os.makedirs(f'{A}/textures/item', exist_ok=True)
def icon(name, draw):
    img = Image.new('RGBA', (16, 16)); draw(img); img.save(f'{A}/textures/item/{name}.png')
    write(f'{A}/models/item/{name}.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{name}"}})
def door_icon(i):
    disc(i, 7.5, 7.5, 7.5, (66, 43, 20)); disc(i, 7.5, 7.5, 6.2, COLORS['green']); disc(i, 7.5, 7.5, 1.4, (245, 205, 69))
def window_icon(i):
    disc(i, 7.5, 7.5, 7.5, COLORS['blue']); disc(i, 7.5, 7.5, 5.5, (255, 214, 120)); rect(i, 7, 2, 9, 14, (92, 62, 36)); rect(i, 2, 7, 14, 9, (92, 62, 36))
def mouse_icon(i):
    disc(i, 8, 10, 4.2, (169, 163, 156)); disc(i, 4.5, 8.5, 2.8, (169, 163, 156)); disc(i, 4, 5.2, 1.8, (231, 154, 160)); disc(i, 7, 5.6, 1.8, (231, 154, 160))
    rect(i, 3, 8, 4, 9, (20, 16, 14)); rect(i, 1, 10, 2, 11, (231, 154, 160))
    for x, y in ((12, 12), (13, 12), (14, 11), (14, 10), (15, 9), (14, 8)): i.putpixel((x, y), (231, 154, 160, 255))
def chair_icon(i):
    rect(i, 10, 1, 12, 10, (138, 90, 48)); rect(i, 3, 8, 12, 10, (138, 90, 48)); rect(i, 4, 7, 10, 8, (168, 52, 50)); rect(i, 9, 3, 10, 8, (168, 52, 50))
    rect(i, 4, 10, 5, 13, (110, 70, 36)); rect(i, 10, 10, 11, 13, (110, 70, 36)); rect(i, 2, 13, 13, 14, (138, 90, 48)); rect(i, 1, 12, 2, 13, (138, 90, 48)); rect(i, 13, 12, 14, 13, (138, 90, 48))
icon('pet_mouse', mouse_icon); icon('rocking_chair', chair_icon)
for name, draw in (('hobbit_door', door_icon), ('round_window', window_icon)):
    icon(name, draw)
    write(f'{D}/loot_tables/blocks/{name}.json', {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{name}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
write(f'{A}/models/item/hobbit_spawn_egg.json', {"parent": "minecraft:item/template_spawn_egg"})
write(f'{D}/loot_tables/entities/hobbit.json', {"type": "minecraft:entity", "pools": [drop("minecraft:bread", 0, 2), drop("minecraft:apple", 0, 2)]})

chest('hobbit', (4, 8), [item('bread', 14, 1, 4), item('apple', 12, 1, 4), item('baked_potato', 10, 1, 4), item('carrot', 10, 2, 6),
    item('pumpkin_pie', 8, 1, 3), item('cookie', 10, 2, 8), item('honey_bottle', 4, 1, 2), item('wheat', 8, 2, 8), item('emerald', 6, 1, 5),
    item('sweet_berries', 8, 2, 6), item('book', 4, 1, 3), item('lead', 2), item('bone_meal', 5, 2, 6)],
    [item('music_disc_cat', 8), item('music_disc_13', 8), item(f'{NS}:rocking_chair', 4)])

LANG = {
    'ru_ru': {'entity.kobolds_dwarves.hobbit': 'Хоббит', 'entity.kobolds_dwarves.pet_mouse': 'Мышонок', 'entity.kobolds_dwarves.rocking_chair': 'Кресло-качалка',
              'item.kobolds_dwarves.hobbit_spawn_egg': 'Яйцо призыва хоббита', 'item.kobolds_dwarves.pet_mouse': 'Мышонок в кармане',
              'item.kobolds_dwarves.rocking_chair': 'Кресло-качалка', 'block.kobolds_dwarves.hobbit_door': 'Круглая дверь',
              'block.kobolds_dwarves.round_window': 'Круглое окошко', 'subtitles.kobolds_dwarves.mouse': 'Мышонок пищит'},
    'en_us': {'entity.kobolds_dwarves.hobbit': 'Hobbit', 'entity.kobolds_dwarves.pet_mouse': 'Mouse', 'entity.kobolds_dwarves.rocking_chair': 'Rocking Chair',
              'item.kobolds_dwarves.hobbit_spawn_egg': 'Hobbit Spawn Egg', 'item.kobolds_dwarves.pet_mouse': 'Pocket Mouse',
              'item.kobolds_dwarves.rocking_chair': 'Rocking Chair', 'block.kobolds_dwarves.hobbit_door': 'Round Door',
              'block.kobolds_dwarves.round_window': 'Round Window', 'subtitles.kobolds_dwarves.mouse': 'Mouse squeaks'},
}
for lang, table in LANG.items():
    p = f'{A}/lang/{lang}.json'; t = json.load(open(p)); t.update(table); write(p, t)

# ---------------------------------------------------------------- the burrows
def burrow(kind):
    """One house in a mound. x 0..12, z 0..14; the facade is at z=9 and looks towards +z."""
    color, rug = (('green', 'red'), ('blue', 'brown'), ('red', 'green'), ('yellow', 'blue'))[kind]
    s = st.S(); n = random.Random(70 + kind); air = set(); mobs = []
    def put(x, y, z, b, **p): s.v[x, y, z] = (b, p); air.discard((x, y, z))
    def hollow(x, y, z): s.v.pop((x, y, z), None); air.add((x, y, z))
    def height(x, z):
        k = 1 - ((x - 6) / 7.2) ** 2 - ((z - 4.5) / 7.5) ** 2
        return max(1, min(7, int(round(1.6 + 5.6 * max(0, k)))))
    # the mound
    for x in range(13):
        for z in range(10):
            inside_walls = 2 <= x <= 10 and 1 <= z <= 9
            top = max(height(x, z), 4 if inside_walls else 1)
            put(x, 0, z, 'dirt')
            for y in range(4 if inside_walls else 1, top + 1):
                put(x, y, z, 'grass_block' if y == top else 'dirt')
            if not (inside_walls and top == 4) and n.random() < .3:
                put(x, top + 1, z, n.choice(('grass', 'grass', 'grass', 'fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy')))
            elif (x, top + 1, z) not in s.v:
                hollow(x, top + 1, z)
    # walls of the room: wooden panelling
    for y in (1, 2, 3):
        for x in range(2, 11):
            put(x, y, 1, 'spruce_planks' if y < 3 else 'stripped_oak_wood', **({} if y < 3 else {'axis': 'x'}))
        for z in range(1, 9):
            for x in (2, 10):
                put(x, y, z, 'spruce_planks' if y < 3 else 'stripped_oak_wood', **({} if y < 3 else {'axis': 'z'}))
    for y in (1, 2, 3):
        for x, z in ((3, 2), (9, 2), (3, 8), (9, 8)):
            put(x, y, z, 'stripped_spruce_log', axis='y')                     # round the corners off
    # floor, room and ceiling: a floor block top at 1 and top slabs at 3.5 leave 2.5 of headroom
    for x in range(3, 10):
        for z in range(2, 9):
            put(x, 0, z, 'spruce_planks')
            for y in (1, 2):
                if (x, z) not in ((3, 2), (9, 2), (3, 8), (9, 8)): hollow(x, y, z)
            put(x, 3, z, 'dark_oak_slab' if z in (3, 7) else 'spruce_slab', type='top')
    for x, z in ((3, 2), (9, 2), (3, 8), (9, 8)): put(x, 3, z, 'stripped_spruce_log', axis='y')
    put(3, 3, 5, 'ochre_froglight', axis='y'); put(9, 3, 5, 'ochre_froglight', axis='y'); put(6, 4, 5, 'dirt')
    # facade
    for x in range(2, 11):
        for y in (1, 2, 3):
            put(x, y, 9, 'bricks')
        put(x, 0, 9, 'bricks')
    put(6, 1, 9, f'{NS}:hobbit_door', facing='south', open='false', color=color)
    put(6, 2, 9, 'brick_slab', type='top')                       # a doorway one and a half blocks high
    hollow(6, 1, 8); hollow(6, 2, 8)
    for x in (3, 9): put(x, 2, 9, f'{NS}:round_window', facing='south', color=color)
    # the arched beam over the front
    for x in range(3, 10): put(x, 4, 9, 'stripped_dark_oak_wood', axis='x'); put(x, 4, 10, 'dark_oak_slab', type='bottom')
    for x, face in ((2, 'east'), (10, 'west')):
        put(x, 4, 9, 'dark_oak_stairs', facing=face, half='bottom'); put(x, 3, 9, 'stripped_dark_oak_wood', axis='y')
    for x in (1, 11):
        for y in (1, 2, 3): put(x, y, 9, 'stripped_dark_oak_log', axis='y')
    put(1, 4, 9, 'grass_block'); put(11, 4, 9, 'grass_block')
    for x, face in ((3, 'east'), (9, 'west')): put(x, 3, 10, 'dark_oak_stairs', facing=face, half='top')
    put(4, 3, 10, 'lantern', hanging='true')
    for x in (4, 5, 7, 8): put(x, 5, 9, 'grass_block'); put(x, 6, 9, n.choice(('poppy', 'dandelion', 'cornflower', 'grass')))
    # front garden
    for x in range(13):
        for z in range(10, 15):
            path = x == 6 or (x in (5, 7) and z == 10)
            put(x, 0, z, n.choice(('mossy_cobblestone', 'andesite', 'cobblestone')) if path else 'grass_block')
            put(x, -1, z, 'dirt')
            for y in range(1, 7):
                if (x, y, z) not in s.v: hollow(x, y, z)
    flowers = ('poppy', 'dandelion', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy', 'orange_tulip', 'pink_tulip')
    for x in range(13):
        for z in range(10, 14):
            if x != 6 and not (x in (5, 7) and z == 10) and n.random() < (.75 if z == 10 else .4):
                put(x, 1, z, n.choice(flowers))
    for x in (0, 1, 11, 12):
        if n.random() < .8: put(x, 1, 10, 'flowering_azalea')
    for x in range(13):
        if x != 6: put(x, 1, 14, 'spruce_fence', east=str(x not in (5, 12)).lower(), west=str(x not in (0, 7)).lower())
    for x in (5, 7): put(x, 2, 14, 'lantern', hanging='false')
    # chimney with its smoke
    top = height(8, 2) + 1
    for y in range(max(4, top - 1), top + 2): put(8, y, 2, 'bricks')
    put(8, top + 2, 2, 'campfire', lit='true', signal_fire='false')
    # furniture: back wall
    put(3, 1, 3, 'barrel', facing='up'); put(3, 2, 3, 'lantern', hanging='false')
    put(4, 0, 2, 'spruce_trapdoor', facing='south', half='top', open='false')     # the way down into the tunnels
    hollow(4, 1, 2); hollow(4, 2, 2)
    put(5, 1, 2, 'bookshelf'); put(5, 2, 2, 'bookshelf' if kind % 2 else 'potted_fern')
    put(6, 1, 2, 'campfire', facing='south', lit='true', signal_fire='false')
    put(7, 1, 2, 'bricks'); put(7, 2, 2, 'flower_pot' if kind else 'potted_red_tulip')
    put(8, 1, 2, 'crafting_table'); put(8, 2, 2, 'potted_dandelion')
    put(9, 1, 3, 'barrel', facing='west'); s.loot = {(9, 1, 3): 'hobbit'}
    # right side: a bed
    put(9, 1, 6, 'red_bed' if rug == 'red' else f'{rug}_bed', facing='north', part='foot')
    put(9, 1, 5, 'red_bed' if rug == 'red' else f'{rug}_bed', facing='north', part='head')
    # left side: the table
    put(3, 1, 7, 'spruce_fence'); put(3, 2, 7, 'spruce_pressure_plate')
    if kind == 0: put(3, 1, 6, 'barrel', facing='up'); put(3, 2, 6, 'cake')
    elif kind == 1: put(3, 1, 4, 'jukebox')
    elif kind == 2: put(3, 1, 5, 'barrel', facing='east'); put(3, 1, 4, 'bookshelf'); put(3, 2, 4, 'candle', candles='3', lit='true')
    else: put(3, 1, 5, 'barrel', facing='up'); put(3, 1, 4, 'barrel', facing='east'); put(3, 2, 4, 'potted_blue_orchid')
    for x in (5, 6, 7):
        for z in (4, 5, 6): put(x, 1, z, f'{rug}_carpet')
    mobs += [('rocking_chair', 4, 1, 5), ('rocking_chair', 7, 1, 3)]
    mobs.append(('hobbit', 6, 1, 6, {'Mouser': 1} if kind == 0 else {}))
    if kind in (1, 3): mobs.append(('hobbit_child', 5, 1, 7, {}))
    if kind == 0: mobs += [('pet_mouse', 7, 1, 7, {}), ('pet_mouse', 8, 1, 4, {})]
    s.inside = air - set(s.v)
    return s, mobs

for kind in range(4):
    house, mobs = burrow(kind)
    # the template starts at y=-1 so that the garden has soil under it
    shifted = st.S(); shifted.v = {(x, y + 1, z): v for (x, y, z), v in house.v.items()}
    shifted.inside = {(x, y + 1, z) for x, y, z in house.inside}
    shifted.loot = {(x, y + 1, z): t for (x, y, z), t in house.loot.items()}
    moved = [(m[0], m[1], m[2] + 1, m[3]) + tuple(m[4:]) for m in mobs]
    print('hobbit_house', kind, save(shifted, f'{D}/structures/hobbit_house_{kind}.nbt', moved))

write(f'{D}/worldgen/structure/hobbit_village.json', {"type": f"{NS}:hobbit_village", "biomes": f"#{NS}:has_structure/hobbit_village",
    "step": "top_layer_modification", "spawn_overrides": {}, "terrain_adaptation": "none"})
write(f'{D}/tags/worldgen/biome/has_structure/hobbit_village.json', {"replace": False, "values": [f"minecraft:{b}" for b in (
    'meadow', 'windswept_hills', 'windswept_forest', 'windswept_gravelly_hills', 'cherry_grove', 'plains', 'sunflower_plains', 'forest', 'birch_forest', 'flower_forest')]})
write(f'{D}/worldgen/structure_set/hobbit_villages.json', {"structures": [{"structure": f"{NS}:hobbit_village", "weight": 1}],
    "placement": {"type": "minecraft:random_spread", "spacing": 22, "separation": 8, "salt": 90817263}})
