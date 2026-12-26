"""Four amphibian-folk (triton) variants: geometry, textures, animations. Writes preview data only."""
import os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f'{HERE}/gen.py').read()
exec(_src.split('def dwarf():')[0])
exec(_src[_src.index('# ---------- animations'):_src.index('def dwarf_anims')])      # keyframe helpers
exec(_src[_src.index('def flip('):_src.index("data={'dwarf'")])                        # exporter
_base = texel
_cube = Model.cube
def _int_cube(s, bone, x, y, z, w, h, d, mat, *a, **kw):
    _cube(s, bone, x, y, z, *(max(1, int(v + .5)) for v in (w, h, d)), mat, *a, **kw)
Model.cube = _int_cube      # textures need whole-pixel sizes

PAL = dict(   # skin, shade/pattern, belly, fin, fin rays, eye
    guard=('2f8f8a', '1f6470', 'bfe3c8', '3fc6d8', '1d5f86', 'ffd21f'),
    shaman=('e88fa6', 'c96a88', 'ffd9d6', 'd8405f', '8e1f3c', '2a1030'),
    hunter=('2b2a30', 'f08a24', 'f4a83a', 'f06a1f', '8a2f10', 'b6ff5a'),
    angler=('2c2f5c', '1b1c3c', '6c6a9a', '5a3f8c', '2a1a4a', '7ffcff'))
for p in PAL.values(): GLOW.add(rgb(p[5]))
LURE = rgb('8dfff0'); GLOW.add(LURE)

def texel(m, i, j, w, h, f, r, kw):
    if ':' not in m: return _base(m, i, j, w, h, f, r, kw)
    kind, who = m.split(':'); skin, shade, belly, fin, ray, eye = PAL[who]
    n = 1 + r.uniform(-.06, .06); edge = i == 0 or j == 0 or i == w - 1 or j == h - 1
    c = lambda x, k=1: mul(rgb(x), n * k)
    if kind == 'skin':
        if who == 'hunter':
            spot = ((i // 3) * 7 + (j // 3) * 5 + len(f)) % 9 < 2
            return c(shade) if spot else c(skin, .8 if edge else 1)
        if who == 'angler' and (i * 5 + j * 11 + len(f)) % 47 == 0: return LURE
        k = .82 if ((i // 2) * 3 + (j // 2) * 7) % 11 < 2 else (1.08 if (i + j * 3) % 13 == 0 else 1)
        return c(skin, k * (.9 if edge else 1))
    if kind == 'back': return c(shade, .85 if edge else 1.05)
    if kind == 'belly': return c(belly, .8 if j % 4 == 0 else 1)
    if kind == 'fin':   # ragged membrane with darker rays; the long axis is the face width
        u, v = (i, j)
        if f in ('right', 'left') and v < 2 and (u % 6) in (2, 3, 4) and v < (2 if u % 6 == 3 else 1): return None
        return c(ray, 1) if u % 5 == 0 else c(fin, 1.12 if v < 3 else .92)
    if kind == 'gill': return c(ray) if (i + j) % 3 == 0 else c(fin, 1.1)
    if kind == 'eye':   # one eye per side: pupil on the front face, the side only carries the iris round the corner
        if f == 'front':
            cx, cy = (w - 1) / 2, (h - 1) / 2
            return rgb('0c0a10') if abs(i - cx) < 1 and abs(j - cy) < 2 else rgb(eye)
        if f == kw.get('out') and (i if f == 'left' else w - 1 - i) < 2: return rgb(eye)
        return c(shade)
    if kind == 'jaw':   # skin coloured lip with a dark mouth line; pale only underneath
        if f == 'bottom': return c(belly)
        if f == 'top': return c('3a1420')
        return c('1c0d14') if j < 1 else c(skin, .92 if j < h - 1 else .75)
    raise ValueError(m)

EXTRA = dict(shell=('d9b98c', 'a9845c'), coral=('e4675a', 'a83a40'), pearl=('e8f6ff', 'a9c8dc'), net=('b8a27a', None), bronze=('b0853c', '7a5520'))
_t2 = texel
def texel(m, i, j, w, h, f, r, kw):
    if m in EXTRA:
        a, b = EXTRA[m]; n = 1 + r.uniform(-.07, .07)
        if m == 'net': return mul(rgb(a), n) if (i + j) % 4 == 0 or (i - j) % 4 == 0 else None
        if m == 'shell': return mul(rgb(b if (i % 3 == 0) else a), n)
        return mul(rgb(b if i == 0 or j == 0 or i == w - 1 or j == h - 1 or (i + j) % 7 == 0 else a), n)
    if m == 'orb': return rgb('e9ffff') if abs(i - w / 2) + abs(j - h / 2) < w * .4 else LURE
    return _t2(m, i, j, w, h, f, r, kw)

SIZE = dict(guard=dict(body=9, chest=7, head=8, headh=5, leg=0), shaman=dict(body=8, chest=6, head=11, headh=6, leg=-2),
            hunter=dict(body=7, chest=5, head=7, headh=4, leg=1), angler=dict(body=13, chest=10, head=12, headh=8, leg=-1))

TILT = dict(shaman=-30, angler=-32, guard=-8, hunter=-8)   # lean weapons away from wide heads

def amph(who):
    z = SIZE[who]; m = Model(who); B = m.bone; C = m.cube
    S_, BK, BL, FIN = (f'{k}:{who}' for k in ('skin', 'back', 'belly', 'fin'))
    bw, bd, hw, hh, dy = z['body'], z['chest'], z['head'], z['headh'], z['leg']
    y0 = 11 + dy                                   # hip height
    B('root', (0, 0, 0)); B('hips', (0, y0, 0), 'root')
    for s, sx in (('r', 1), ('l', -1)):
        x = (bw / 2 - 1) * sx
        B('leg_' + s, (x, y0, 0), 'hips', (38, -8 * sx, 0))
        C('leg_' + s, x - 2, y0 / 2, -2, 4, y0 / 2 + 1, 4, S_)
        B('shin_' + s, (x, y0 / 2 + .5, 0), 'leg_' + s, (-74, 0, 0))
        C('shin_' + s, x - 1.5, .5, -1.5, 3, int(y0 / 2) + 1, 3, S_)
        C('shin_' + s, x - .5, 2, 1.5, 1, 4, 2, FIN)
        B('foot_' + s, (x, 1, 0), 'shin_' + s, (36, 0, 0))
        C('foot_' + s, x - 2, 0, -3, 4, 1, 4, S_)
        C('foot_' + s, x - 3, 0, -6, 6, 1, 3, FIN)                        # webbing
        for t in (-3, -.5, 2): C('foot_' + s, x + t, 0, -7, 1, 1, 3, 'claw')
    C('hips', -(bw - 2) / 2, y0 - 2, -(bd - 1) / 2, bw - 2, 4, bd - 1, S_)
    B('body', (0, y0 + 2, 0), 'hips', (-12, 0, 0))
    by = y0 + 1
    C('body', -(bw - 2) / 2, by, -(bd - 1) / 2, bw - 2, 5, bd - 1, BL)
    C('body', -bw / 2, by + 3, -bd / 2, bw, 7, bd, S_)
    C('body', -(bw - 2) / 2, by + 3.5, -bd / 2 - .6, bw - 2, 6, 1, BL)
    C('body', -(bw - 3) / 2, by + 2, bd / 2 - 1, bw - 3, 8, 2, BK)
    ny = by + 10
    B('neck', (0, ny, -.5), 'body', (-12, 0, 0))
    C('neck', -(hw - 4) / 2, ny - 1, -2.5, hw - 4, 4, 5, S_)
    B('head', (0, ny + 2, -1), 'neck', (24, 0, 0))
    hy = ny + 2
    C('head', -hw / 2, hy, -5, hw, hh, 7, S_)
    C('head', -(hw - 2) / 2, hy + 1, -9, hw - 2, hh - 2, 4, S_)          # blunt snout
    C('head', -(hw - 3) / 2, hy + hh, -4, hw - 3, 1, 5, BK)
    C('head', -2, hy + hh - 2.5, -9.4, 1, 1, 1, 'hole'); C('head', 1, hy + hh - 2.5, -9.4, 1, 1, 1, 'hole')
    for sx, out in ((1, 'left'), (-1, 'right')):                          # bulging eyes
        ex = sx * (hw / 2 - 1.2)
        C('head', ex - 1.5, hy + hh - 2, -6, 3, 3, 3, f'eye:{who}', out='left' if sx > 0 else 'right')
    B('jaw', (0, hy + .5, -2), 'head', (-4, 0, 0))
    under = 1.5 if who == 'angler' else 0
    C('jaw', -(hw - 2) / 2, hy - 1, -9 - under, hw - 2, 2, 7 + under, f'jaw:{who}')
    for s, sx in (('r', 1), ('l', -1)):
        ax = sx * (bw / 2 + 1.5); ay = by + 9
        B('arm_' + s, (sx * bw / 2, ay, 0), 'body', (8, 0, 14 * sx))
        C('arm_' + s, ax - 1.5, ay - 6, -1.5, 3, 7, 3, S_)
        B('forearm_' + s, (ax, ay - 5, 0), 'arm_' + s, (34, 0, -6 * sx))
        C('forearm_' + s, ax - 1.5, ay - 11, -1.5, 3, 6, 3, S_)
        C('forearm_' + s, ax - .5 + sx * 1.6, ay - 10, -.5, 1, 5, 3, FIN)
        C('forearm_' + s, ax - 2, ay - 14, -2, 4, 3, 4, S_)
        for t in (-2, -.5, 1): C('forearm_' + s, ax + t, ay - 15, -2, 1, 1, 1, 'claw')
    # tail with a fin along the top
    parent, tz, ty = 'hips', bd / 2 - 1, y0
    sizes = ((5, 5, 30), (4, 6, 4), (3, 5, -22), (2, 5, -30), (1, 4, -24))
    if who == 'angler': sizes = ((7, 5, 32), (5, 5, 2), (4, 5, -22), (3, 4, -30), (2, 3, -24))
    for i, (t, l, rx) in enumerate(sizes):
        name = f'tail{i + 1}'
        B(name, (0, ty, tz), parent, (rx, 0, 0))
        C(name, -t / 2, ty - t / 2, tz - .5, t, t, l + 1, S_)
        fh = (2, 3, 3, 4, 4)[i]
        C(name, -.5, ty + t / 2, tz, 1, fh, l, FIN)
        if i >= 2: C(name, -.5, ty - t / 2 - fh + 1, tz, 1, fh - 1, l, FIN)
        parent = name; tz += l
    return m, dict(ny=ny, hy=hy, by=by, bw=bw, bd=bd, hw=hw, hh=hh, y0=y0)

def hand(m, g, s):
    sx = 1 if s == 'r' else -1
    return sx * (g['bw'] / 2 + 1.5), g['by'] + 9 - 13

def guard():
    m, g = amph('guard'); B = m.bone; C = m.cube; hy, hh, by, bw = g['hy'], g['hh'], g['by'], g['bw']
    B('crest', (0, hy + hh, -2), 'head')
    for z, h in ((-5, 3), (-3, 6), (-1, 8), (1, 6), (3, 4)): C('crest', -.5, hy + hh, z, 1, h, 2, 'fin:guard')
    for y, h in ((by + 8, 4), (by + 5, 3), (by + 2, 2)): C('body', -.5, y, g['bd'] / 2, 1, 3, h, 'fin:guard')
    for sx, s in ((1, 'r'), (-1, 'l')):
        ax = sx * (bw / 2 + 1.5)
        C('arm_' + s, ax - 2.5, by + 7, -2.5, 5, 3, 5, 'shell'); C('arm_' + s, ax - 1.5, by + 10, -1.5, 3, 1, 3, 'bronze')
    C('hips', -(bw - 1) / 2, g['y0'], -g['bd'] / 2, bw - 1, 2, g['bd'], 'bronze'); C('hips', -1.5, g['y0'] - 4, -g['bd'] / 2 - .4, 3, 4, 1, 'shell')
    x, y = hand(m, g, 'r'); B('weapon', (x, y, -2), 'forearm_r', (-42, 0, TILT.get(m.name, -8)))
    C('weapon', x - .5, y - 9, -2.5, 1, 30, 1, 'bronze')
    C('weapon', x - 3.5, y + 21, -2.5, 7, 1, 1, 'bronze')
    for t in (-3.5, -.5, 2.5): C('weapon', x + t, y + 22, -2.5, 1, 5 if t == -.5 else 4, 1, 'steel', blade=True)
    C('weapon', x - 1, y + 20, -3, 2, 2, 2, 'orb', glow=True)
    return m

def shaman():
    m, g = amph('shaman'); B = m.bone; C = m.cube; hy, hh, by, bw, hw = g['hy'], g['hh'], g['by'], g['bw'], g['hw']
    for s, sx in (('r', 1), ('l', -1)):                                   # feathery axolotl gills
        for n, (up, tilt) in enumerate(((hh - 1, 38), (hh - 3, 5), (hh - 5, -28))):
            x = sx * hw / 2; name = f'gill_{s}{n}'
            B(name, (x, hy + up, 0), 'head', (0, -18 * sx, tilt * sx))
            C(name, x if sx > 0 else x - 6, hy + up - .5, 0, 6, 1, 1, 'gill:shaman')
            C(name, x + 1 if sx > 0 else x - 7, hy + up - 1.5, .2, 6, 3, .6, 'gill:shaman')
    C('head', -1, hy + hh + 1, -3, 2, 1, 2, 'pearl')
    for x in range(-3, 4, 2): C('body', x - .5, by + 8 - (1 if abs(x) < 2 else 0), -g['bd'] / 2 - 1.4, 1, 1, 1, 'pearl')
    C('hips', -(bw + 1) / 2, g['y0'] - 4, -(g['bd'] + 1) / 2, bw + 1, 5, g['bd'] + 1, 'net')
    C('hips', -(bw) / 2, g['y0'], -g['bd'] / 2 - .2, bw, 1, g['bd'] + .4, 'coral')
    x, y = hand(m, g, 'r'); B('weapon', (x, y, -2), 'forearm_r', (-42, 0, TILT.get(m.name, -8)))
    C('weapon', x - .5, y - 7, -2.5, 1, 24, 1, 'coral')
    C('weapon', x - 2.5, y + 14, -2.5, 2, 1, 1, 'coral'); C('weapon', x - 2.5, y + 15, -2.5, 1, 6, 1, 'coral')
    C('weapon', x + .5, y + 16, -2.5, 2, 1, 1, 'coral'); C('weapon', x + 1.5, y + 17, -2.5, 1, 5, 1, 'coral')
    B('orb', (x, y + 20, -2), 'weapon'); C('orb', x - 1.5, y + 18.5, -3.5, 3, 3, 3, 'orb', glow=True)
    return m

def hunter():
    m, g = amph('hunter'); B = m.bone; C = m.cube; hy, hh, by, bw = g['hy'], g['hh'], g['by'], g['bw']
    for z in range(-4, 3, 2): C('head', -.5, hy + hh + 1, z, 1, 2 if z in (-2, 0) else 1, 2, 'fin:hunter')
    for i in range(5): C('body', -.5, by + 2 + i * 1.7, g['bd'] / 2 + .8, 1, 1.4, 2, 'fin:hunter')
    C('body', -bw / 2 - .3, by + 6, -g['bd'] / 2 - .9, bw + .6, 2, g['bd'] + 2, 'rope')
    C('body', -(bw - 1) / 2, by + 1, g['bd'] / 2 + 1, bw - 1, 8, 2, 'net')
    C('body', 2, by + 8, g['bd'] / 2 + 1, 1, 9, 1, 'wood'); C('body', 2, by + 17, g['bd'] / 2 + 1, 1, 3, 1, 'steel', blade=True)
    C('hips', -(bw - 1) / 2, g['y0'], -g['bd'] / 2, bw - 1, 2, g['bd'], 'leather'); C('hips', -2, g['y0'] - 4, -g['bd'] / 2 - .3, 4, 4, 1, 'leather')
    x, y = hand(m, g, 'r'); B('weapon', (x, y, -2), 'forearm_r', (-42, 0, TILT.get(m.name, -8)))
    C('weapon', x - .5, y - 8, -2.5, 1, 24, 1, 'wood')
    C('weapon', x - 1, y + 16, -3, 2, 5, 2, 'steel', blade=True); C('weapon', x - .5, y + 21, -2.5, 1, 3, 1, 'steel', blade=True)
    C('weapon', x - 2, y + 15, -2.5, 1, 3, 1, 'steel', blade=True); C('weapon', x + 1, y + 15, -2.5, 1, 3, 1, 'steel', blade=True)
    C('weapon', x - 1, y + 2, -3, 2, 3, 2, 'rope')
    return m

def angler():
    m, g = amph('angler'); B = m.bone; C = m.cube; hy, hh, by, bw, hw = g['hy'], g['hh'], g['by'], g['bw'], g['hw']
    for x in range(int(-(hw - 3) / 2), int((hw - 3) / 2) + 1, 2):
        C('jaw', x - .5, hy + .5, -10.4, 1, 2 + (x % 3 == 0), 1, 'tooth')
        C('head', x + .3, hy - .6, -9.2, 1, 2, 1, 'tooth')
    B('lure1', (0, hy + hh, -3), 'head', (-25, 0, 0)); C('lure1', -.5, hy + hh, -3.5, 1, 7, 1, 'back:angler')
    B('lure2', (0, hy + hh + 7, -3), 'lure1', (-65, 0, 0)); C('lure2', -.5, hy + hh + 7, -3.5, 1, 6, 1, 'back:angler')
    B('lamp', (0, hy + hh + 13, -3), 'lure2'); C('lamp', -1.5, hy + hh + 12, -4.5, 3, 3, 3, 'orb', glow=True)
    for sx in (1, -1):
        for n in range(3): C('head', sx * hw / 2 - (0 if sx > 0 else 1), hy + 1 + n * 2.2, -1, 1, 1, 4 + n, 'fin:angler')
    for z_, h in ((-2, 4), (0, 6), (2, 4)): C('body', -.5, by + 10, z_, 1, h, 2, 'fin:angler')
    C('hips', -(bw - 1) / 2, g['y0'], -g['bd'] / 2, bw - 1, 2, g['bd'], 'rope')
    x, y = hand(m, g, 'r'); B('weapon', (x, y, -2), 'forearm_r', (-42, 0, TILT.get(m.name, -8)))    # ship's anchor as a club
    C('weapon', x - 1, y - 3, -3, 2, 19, 2, 'iron')
    C('weapon', x - 3, y - 4.5, -3, 6, 2, 2, 'iron')
    C('weapon', x - 5, y + 14, -3, 10, 2, 2, 'iron'); C('weapon', x - 6, y + 11, -3, 2, 4, 2, 'iron'); C('weapon', x + 4, y + 11, -3, 2, 4, 2, 'iron')
    C('weapon', x - 1.5, y + 16, -3.5, 3, 2, 3, 'bronze')
    return m

def anims(m, who):
    a = {}
    def T(L, n, amp, freq=1, lift=0): return tail(L, n, amp, freq, lift)
    extra = {}
    L = 2.4
    idle = dict(body=R(wave(L, 12, 0, 2.5)), head=R(keys(L, 12, lambda p: (2 * sin(TAU * p - 1), 10 * sin(TAU * p), 0))),
                jaw=R(wave(L, 24, 0, -4, 0, 2, -3)), arm_l=R(wave(L, 12, 2, -3)), arm_r=R(wave(L, 12, 2, 2)), **T(L, 12, 13))
    if who == 'shaman':
        for s, sx in (('r', 1), ('l', -1)):
            for n in range(3): idle[f'gill_{s}{n}'] = R(wave(L, 12, 2, 10 * sx, -n * .9))
        idle['orb'] = dict(position=wave(L, 12, 1, .8), rotation=keys(L, 12, lambda p: (0, 360 * p, 0)))
    if who == 'angler':
        idle['lure1'] = R(wave(L, 12, 0, 7)); idle['lure2'] = R(wave(L, 12, 0, 12, -1))
    a['idle'] = A(L, True, **idle)
    L = 1
    a['walk'] = A(L, True, leg_r=R(wave(L, 8, 0, 30)), leg_l=R(wave(L, 8, 0, -30)),
        shin_r=R(wave(L, 8, 0, 20, math.pi / 2)), shin_l=R(wave(L, 8, 0, -20, math.pi / 2)),
        foot_r=R(wave(L, 8, 0, -16, .6)), foot_l=R(wave(L, 8, 0, 16, .6)),
        root=P(keys(L, 8, lambda p: (0, .9 * abs(sin(TAU * p)), 0))),
        body=R(keys(L, 8, lambda p: (-10, 7 * sin(TAU * p), 3 * cos(TAU * p)))),
        head=R(keys(L, 8, lambda p: (8, -7 * sin(TAU * p), 0))),
        arm_r=R(wave(L, 8, 0, -14)), arm_l=R(wave(L, 8, 0, 28)), **T(L, 8, 18, 1, 5))
    L = 1.4
    a['swim'] = A(L, True,
        hips=dict(rotation=keys(L, 16, lambda p: (-72 + 4 * sin(TAU * p), 6 * sin(TAU * p), 8 * sin(TAU * p))), position=keys(L, 16, lambda p: (0, 4 + sin(TAU * p), 0))),
        neck=R(wave(L, 16, 0, 4, 0, 1, 26)), head=R(wave(L, 16, 0, 3, 1, 1, 36)),
        leg_r=R(wave(L, 16, 0, 26, 0, 2, -34)), leg_l=R(wave(L, 16, 0, -26, 0, 2, -34)),
        shin_r=R(wave(L, 16, 0, 14, 1, 2, 40)), shin_l=R(wave(L, 16, 0, -14, 1, 2, 40)),
        arm_l=R(keys(L, 16, lambda p: (25 + 55 * sin(TAU * p), 0, -28 - 22 * cos(TAU * p)))),
        arm_r=R(wave(L, 16, 0, 8, 0, 1, -6)), weapon=R(K((0, (0, 0, -14)), (L, (0, 0, -14)))),
        **{**T(L, 16, 30), 'tail1': R(keys(L, 16, lambda p: (52, 30 * sin(TAU * p - .8), 0)))})
    L = 1.2
    out = 14 if who == 'angler' else 0       # his head is wide: swing the anchor further out
    a['attack'] = A(L, True,
        # side thrust: draw the weapon back level, then stab forward (arm x + weapon x = -90)
        arm_r=R(K((0, (0, 0, 0)), (.4, (-38, 0, 30)), (.55, (-38, 0, 30)), (.68, (52 - out * 2, 0, 36 + out)), (.9, (52 - out * 2, 0, 36 + out)), (L, (0, 0, 0)))),
        weapon=R(K((0, (0, 0, 0)), (.4, (-52, 0, -20)), (.55, (-52, 0, -20)), (.68, (-142 + out * 2, 0, -20 - out)), (.9, (-142 + out * 2, 0, -20 - out)), (L, (0, 0, 0)))),
        body=R(K((0, (0, 0, 0)), (.45, (8, -22, 0)), (.68, (-16, 8, 0)), (.9, (-14, 8, 0)), (L, (0, 0, 0)))),
        head=R(K((0, (0, 0, 0)), (.45, (-4, 18, 0)), (.68, (14, -16, 0)), (L, (0, 0, 0)))),
        jaw=R(K((0, (0, 0, 0)), (.45, (0, 0, 0)), (.68, (-30, 0, 0)), (.95, (-8, 0, 0)), (L, (0, 0, 0)))),
        root=P(K((0, (0, 0, 0)), (.45, (0, 0, 1.5)), (.68, (0, 0, -4)), (.9, (0, 0, -4)), (L, (0, 0, 0)))), **T(L, 12, 22))
    a['sit'] = A(2.4, True,
        root=P(K((0, (0, -4.5, 0)), (2.4, (0, -4.5, 0)))),
        leg_r=R(K((0, (-52, 0, 0)), (2.4, (-52, 0, 0)))), leg_l=R(K((0, (-52, 0, 0)), (2.4, (-52, 0, 0)))),
        shin_r=R(K((0, (62, 0, 0)), (2.4, (62, 0, 0)))), shin_l=R(K((0, (62, 0, 0)), (2.4, (62, 0, 0)))),
        head=R(keys(2.4, 12, lambda p: (5 * sin(TAU * p), 6 * sin(TAU * p), 0))), jaw=R(wave(2.4, 12, 0, -3)), **T(2.4, 12, 9))
    a['dance'] = A(1.2, True,
        root=P(keys(1.2, 12, lambda p: (1.2 * sin(TAU * p), 1.8 * abs(sin(TAU * p)), 0))),
        body=R(keys(1.2, 12, lambda p: (0, 16 * sin(TAU * p), 7 * sin(TAU * p)))), head=R(keys(1.2, 12, lambda p: (6 * sin(2 * TAU * p), 0, -10 * sin(TAU * p)))),
        arm_r=R(keys(1.2, 12, lambda p: (-20, 0, 95 + 28 * sin(TAU * p)))), arm_l=R(keys(1.2, 12, lambda p: (-20, 0, -95 + 28 * sin(TAU * p)))),
        leg_r=R(keys(1.2, 12, lambda p: (-24 * max(0, sin(TAU * p)), 0, 0))), leg_l=R(keys(1.2, 12, lambda p: (-24 * max(0, -sin(TAU * p)), 0, 0))), **T(1.2, 12, 26, 1, 6))
    return a

LABEL = dict(idle='Покой', walk='Ходьба', swim='Плавание', attack='Атака')
NAMES = dict(guard='Страж глубин', shaman='Аксолотль-шаман', hunter='Охотник-тритон', angler='Удильщик-громила')

if __name__ == '__main__':
    OUT = '/tmp/newts_out'
    data = {}
    for who, make in (('guard', guard), ('shaman', shaman), ('hunter', hunter), ('angler', angler)):
        m = make(); data[who] = export(m, anims(m, who))
    open('/home/claude/web/ndata.js', 'w').write('export default ' + json.dumps(data))
