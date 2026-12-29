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

def bones_of(model, anims):
    return {k: dict(v, bones={b: c for b, c in v['bones'].items() if b in model.by}) for k, v in anims.items()}

for _name, _look in ELVES.items():
    LOOK = _look
    _model = elf(_name)
    export(_model, bones_of(_model, elf_anims()))

