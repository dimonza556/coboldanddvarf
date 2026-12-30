"""Swamp mushroom folk: models and animations. Not wired into the mod yet; export() writes into OUT."""
import os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
_g = {'__name__': 'shroom_models'}
_src = open(f'{HERE}/gen.py').read()
exec(_src.split('def dwarf():')[0], _g)
exec(_src[_src.index('# ---------- animations'):_src.index('def dwarf_anims')], _g)
exec(_src[_src.index('def flip('):_src.index("data={'dwarf'")], _g)
Model, A, R, P, K, keys, wave, export, rgb, mul = (_g[n] for n in ('Model', 'A', 'R', 'P', 'K', 'keys', 'wave', 'export', 'rgb', 'mul'))
TAU, sin, cos = math.tau, math.sin, math.cos
SC = lambda k: {'scale': k}

def texel(m, i, j, w, h, f, r, kw):
    n = 1 + r.uniform(-.045, .045)
    edge = i == 0 or j == 0 or i == w - 1 or j == h - 1
    def c(x, k=1): return mul(rgb(x), n * k)
    if m == 'stem': return c('eadfc4', (.9 if i % 5 == 0 else 1.04 if i % 5 == 2 else 1) * (.9 if edge else 1))
    if m == 'net':                                                   # the netted stem of a porcini
        return c('b79a6e' if (i + j) % 6 == 0 or (i - j) % 6 == 0 else 'e2cfa6', .9 if edge else 1)
    if m in ('red', 'brown'):
        if f == 'bottom': return c('efe2bd' if m == 'red' else 'd9bd6a', .8 if i % 3 == 0 else 1.02)
        base = 'c4261f' if m == 'red' else '7d4520'
        k = 1 + .13 * sin(i * .45 + j * .3) + (.2 if m == 'brown' and 3 < (i + j) % 23 < 7 else 0)
        if r.random() < .03: return c('e8564a' if m == 'red' else 'a86a35')
        return c(base, k * (.82 if edge else 1))
    if m == 'gill': return c('efe2bd', .72 if (i if w > h else j) % 3 == 0 else 1)
    if m == 'wart': return c('f7f1e1', .84 if edge else 1.04)
    if m == 'veil':                                                  # lace: a skirt with holes and a scalloped hem
        if f in ('top', 'bottom'): return None if (i + j) % 2 else c('f3ecda')
        if j >= h - 2 and i % 4 in (0, 3): return None
        if j >= h - 5 and i % 4 == 1 and j == h - 4: return c('c9b98f')
        return c('f1e7d0', .84 if i % 6 == 0 else 1.04 if i % 6 == 3 else 1)
    if m == 'cloak':                                                 # a ragged violet shawl with gold stitching
        if f not in ('top', 'bottom') and j >= h - 3 and (i * 5 + j * 3) % 7 < 3: return None
        if j == h - 5 and i % 2 == 0: return c('e0b552')
        return c('47285e', .75 if edge else 1.15 if i % 5 == 2 else 1)
    if m == 'eyeball':
        if f == 'front' and abs(i - w / 2 + .5) < 2 and abs(j - h / 2 + .5) < 2: return rgb('ffffff') if (i, j) == (w // 2 - 1, h // 2 - 1) else rgb('23170f')
        return c('f4f0dc', .85 if edge else 1)
    if m == 'nose': return c(kw.get('tone', 'e4bf98'), 1.12 if j < 2 else .82 if edge else 1)
    if m == 'face':
        if f == 'front':
            x, y = i / 2, j / 2
            mood = kw.get('mood')
            eye_l, eye_r = (1.5 <= x < 3, w / 2 - 3 <= x < w / 2 - 1.5) if mood == 'witch' else (1 <= x < 3, w / 2 - 3 <= x < w / 2 - 1)
            top = h / 4 - .5
            if mood == 'witch':                                      # dark sockets with glowing eyes, a crooked smile
                if (1 <= x < 3.5 or w / 2 - 3.5 <= x < w / 2 - 1) and top - .5 <= y < top + 2:
                    if (1.5 <= x < 3 or w / 2 - 3 <= x < w / 2 - 1.5) and top + .5 <= y < top + 1.5: return rgb('fff27a')
                    return c('4a3040')
                if top + 3.5 <= y < top + 4 and w / 4 - 1.5 <= x < w / 4 + 1.5 or top + 3 <= y < top + 3.5 and w / 4 + 1.5 <= x < w / 4 + 2.5: return c('6e1f33')
            elif (eye_l or eye_r) and top <= y < top + 2:
                return rgb('ffffff') if (x % 1 == 0 and y == top) else rgb('2b1b12')
            if not mood == 'witch' and top + 2.5 <= y < top + 3.5 and (.5 <= x < 2 or w / 2 - 2 <= x < w / 2 - .5): return c('e59a86')
            if not mood and top + 3 <= y < top + 3.5 and w / 4 - 1 <= x < w / 4 + 1: return c('8a5540')
        if kw.get('mood') == 'witch': return c('cdb99c', (.62 if j < h * .28 and f != 'bottom' else .9 if edge else 1))
        return c('eedcbc', .9 if edge else 1)
    if m == 'moss': return c('5d8a2c', (1.25 if (i * 7 + j * 3) % 5 == 0 else .8 if (i + j * 5) % 7 == 0 else 1))
    if m == 'root': return c('6b4a2c', (.72 if (i + j // 3) % 3 == 0 else 1) * (.85 if edge else 1))
    if m == 'stone': return c('8b8d86', .7 if edge else 1.15 if (i * 3 + j) % 7 == 0 else 1)
    if m == 'iron': return c('5a5e66', .7 if edge else 1.3 if i == 1 or j == 1 else 1)
    if m == 'string': return c('4a3a26')
    if m == 'leaf': return c('72a83a', 1.2 if (i + j) % 3 == 0 else .9)
    if m == 'spore': return c('b6ff6a', 1.1 if (i + j) % 2 else .92)
    if m == 'violet': return c('c59aff', 1.12 if (i + j) % 2 else .92)
    if m == 'amber': return c('ffc04d', .85 if edge else 1.12)
    if m == 'shell':
        d = math.hypot(i - w / 2, j - h / 2) if f in ('right', 'left') else j
        ring = int(d // 4) % 3
        return c(('a8713f', 'c99a62', '7c4e2c')[ring], .8 if edge else 1)
    if m == 'slug':
        if r.random() < .05: return c('8fa46a', .85)
        return c('aebd86' if f != 'bottom' else 'd8d3a8', .86 if edge else 1.06 if (i // 3 + j // 3) % 2 else 1)
    if m == 'plank': return c('7a5430', (.65 if j % 6 == 5 else 1) * (.8 if i % 13 == 0 else 1))
    if m == 'window':
        if edge or abs(i - w / 2 + .5) < 1 or abs(j - h / 2 + .5) < 1: return rgb('4a3019')
        return c('ffd66a')
    return c('ff00ff')
_g['texel'] = texel
_g['GLOW'].add(rgb('fff27a'))
_g['LABEL'] = {}

def disc(m, bone, y, wide, high, mat, cx=0, cz=0, **kw):
    """a rounded slab: two crossed boxes and a core"""
    cut = max(1, wide // 6)
    m.cube(bone, cx - wide / 2, y, cz - wide / 2 + cut, wide, high, wide - 2 * cut, mat, **kw)
    m.cube(bone, cx - wide / 2 + cut, y, cz - wide / 2, wide - 2 * cut, high, wide, mat, inflate=-.02, **kw)

def limb_pair(m, name, parent, pivot_x, y, make, **bone):
    for s, sx in (('r', 1), ('l', -1)):
        m.bone(f'{name}_{s}', (pivot_x * sx, y, 0), parent, **bone); make(f'{name}_{s}', pivot_x * sx, sx)

def witch():
    m = Model('shroom_witch'); B, C = m.bone, m.cube
    B('root', (0, 0, 0)); B('body', (0, 8, 0), 'root')
    def leg(b, x, sx):
        C(b, x - 1.5, 2, -1.5, 3, 6, 3, 'stem')
        C(b, x - 2, 0, -2.5, 4, 2, 4, 'stem', inflate=.15); C(b, x - 2.5, 2, -3, 5, 1, 5, 'veil')
    limb_pair(m, 'leg', 'root', 2.5, 8, leg)
    C('body', -3.5, 8, -2.5, 7, 9, 5, 'stem')
    C('body', -4, 17, -3, 8, 2, 6, 'veil', inflate=.2)                     # lace collar
    B('cape', (0, 18, 3), 'body', (-8, 0, 0))
    C('cape', -5, 6, 3.5, 10, 12, 1, 'cloak'); C('body', -6, 15, -3.5, 3, 4, 7, 'cloak', inflate=.1); C('body', 3, 15, -3.5, 3, 4, 7, 'cloak', inflate=.1)
    C('body', -1, 16, -4, 2, 2, 1, 'amber', glow=True)
    B('skirt', (0, 13, 0), 'body')
    C('skirt', -5, 9, -4, 10, 5, 8, 'veil'); C('skirt', -6.5, 4, -5.5, 13, 5, 11, 'veil')
    C('skirt', -3, 5, -6.2, 6, 8, 1, 'cloak')
    C('body', -4, 12, -3, 8, 1, 6, 'string', inflate=.15)
    for x, mat in ((-4, 'spore'), (2, 'violet')):                          # flasks on the belt
        C('body', x, 9.5, -5, 2, 2, 2, mat, glow=True); C('body', x + .5, 11.5, -4.5, 1, 1, 1, 'root')
    B('head', (0, 18, 0), 'body')
    C('head', -4.5, 18, -4, 9, 8, 8, 'face', mood='witch')
    C('head', -1, 20.5, -5, 2, 2, 1, 'nose', tone='c9ad8c'); C('head', -.5, 19.5, -6, 1, 2, 1, 'nose', tone='bd9c7c')
    for x in (-5.5, 4.5):                                                  # thready hair
        C('head', x, 16, -2, 1, 9, 4, 'gill')
    B('cap', (0, 26, 0), 'head', (-7, 0, 4))
    disc(m, 'cap', 24.8, 22, 1, 'gill'); disc(m, 'cap', 25.8, 22, 2, 'red'); disc(m, 'cap', 27.8, 16, 3, 'red')
    disc(m, 'cap', 30.8, 11, 3, 'red')
    for x, y, z, s in ((-8, 27.4, -7, 3), (6, 27.4, -9, 2), (7, 27.4, 3, 3), (-9, 27.4, 4, 2), (-1, 27.4, -10, 2), (0, 27.4, 8, 2),
                       (-7, 30.2, -1, 2), (3, 30.2, -8, 3), (6, 30.2, -1, 2), (-3, 30.2, 5, 2), (-5, 33, -4, 2), (2, 33.3, 0, 2)):
        C('cap', x, y, z, s, 1, s, 'wart')
    B('tip', (0, 33.5, 1), 'cap', (20, 0, -8)); C('tip', -3.5, 33.5, -2.5, 7, 4, 7, 'red'); C('tip', -1, 37, -1, 2, 1, 2, 'wart')
    B('tip2', (0, 37.5, 2), 'tip', (38, 0, -10)); C('tip2', -2, 37.2, 0, 4, 4, 4, 'red'); C('tip2', -1, 40.8, 1, 2, 3, 2, 'red'); C('tip2', -1, 43.4, 1, 2, 2, 2, 'spore', glow=True)
    for i, (x, z, drop, mat) in enumerate(((-9, -5, 4, 'amber'), (9, -4, 6, 'spore'), (-8, 7, 6, 'violet'), (8, 8, 4, 'amber'))):
        B(f'charm{i}', (x, 25, z), 'cap')                                  # lamps swinging from the brim
        C(f'charm{i}', x - .5, 25 - drop, z - .5, 1, drop, 1, 'string', inflate=-.3); C(f'charm{i}', x - 1, 23 - drop, z - 1, 2, 2, 2, mat, glow=True)
    def arm(b, x, sx):
        C(b, x - 1, 11, -1, 2, 7, 2, 'stem'); C(b, x - 1.5, 15, -1.5, 3, 3, 3, 'veil', inflate=.25)
        C(b, x - 1.5, 9, -1.5, 3, 2, 3, 'stem')
    limb_pair(m, 'arm', 'body', 5, 17, arm, rot=(0, 0, 0))
    B('staff', (5, 10, -1), 'arm_r')
    for x, y, h in ((4.5, 0, 12), (5, 12, 9), (4.3, 21, 6)): C('staff', x, y, -2.5, 1, h, 1, 'root', inflate=.1)
    C('staff', 3, 27, -2.5, 2, 1, 1, 'root'); C('staff', 2, 28, -2.5, 1, 3, 1, 'root'); C('staff', 5.5, 26, -2.5, 1, 4, 1, 'root')
    C('staff', 2.5, 30.5, -3, 4, 1, 3, 'violet', glow=True); C('staff', 3.5, 31.5, -2.5, 2, 1, 2, 'violet', glow=True); C('staff', 4, 28.5, -2, 1, 2, 1, 'stem', glow=True)
    for i in range(10):
        B(f'spore{i}', (0, 30, 0), 'root'); s = 2 if i % 3 == 0 else 1
        C(f'spore{i}', -s / 2, 30 - s / 2, -s / 2, s, s, s, 'violet' if i % 2 else 'spore', glow=True)
    decoy(m, 'cap', 'red', 7, 14, 22)
    return m

def knight():
    m = Model('shroom_knight'); B, C = m.bone, m.cube
    B('root', (0, 0, 0)); B('body', (0, 9, 0), 'root')
    def leg(b, x, sx):
        C(b, x - 2.5, 2, -2.5, 5, 8, 5, 'net'); C(b, x - 3, 0, -3.5, 6, 3, 6, 'root'); C(b, x - 1, 0, -5, 2, 1, 2, 'root')
    limb_pair(m, 'leg', 'root', 3.5, 9, leg)
    C('body', -6, 9, -4, 12, 6, 8, 'net'); C('body', -7, 11, -5, 14, 9, 10, 'net', inflate=-.05); C('body', -5.5, 20, -4, 11, 3, 8, 'net')
    C('body', -7, 12, -5, 14, 2, 10, 'root', inflate=.35); C('body', -2, 11.5, -6, 4, 3, 1, 'amber', glow=True)
    for x in (-9, 3): C('body', x, 19, -4.5, 6, 3, 9, 'moss', inflate=.1)
    C('body', -9, 22, -2, 1, 3, 1, 'stem'); C('body', -10, 25, -3, 3, 1, 3, 'red'); C('body', -7.5, 22, 1, 1, 2, 1, 'stem'); C('body', -8, 24, .5, 2, 1, 2, 'brown')
    C('body', 6, 22, 0, 1, 4, 1, 'leaf'); C('body', 7, 23, 0, 2, 1, 1, 'leaf'); C('body', 4, 24, 0, 2, 1, 1, 'leaf')
    B('head', (0, 22, -1), 'body')
    C('head', -5, 22, -5, 10, 8, 9, 'face', mood='knight')
    C('head', -1.5, 23.5, -6.5, 3, 3, 2, 'nose', tone='d99a7a')
    for x in (-4.5, 1.5): C('head', x, 27.5, -5.6, 3, 1, 1, 'moss')
    B('beard', (0, 23, -5), 'head')
    C('beard', -4, 20, -6, 8, 3, 2, 'moss'); C('beard', -3, 17, -6.3, 6, 3, 2, 'moss'); C('beard', -2.5, 14.5, -6.5, 2, 3, 1, 'moss'); C('beard', .5, 15.5, -6.5, 2, 2, 1, 'moss'); C('beard', -1, 13, -6.7, 2, 3, 1, 'moss')
    for s_ in (1, -1):
        C('beard', .3 if s_ > 0 else -4.3, 22.6, -6.9, 4, 1, 1, 'moss'); C('beard', 3.6 if s_ > 0 else -5.6, 21, -6.9, 2, 2, 1, 'moss')
    C('beard', -1.5, 21.6, -6.2, 3, 1, 1, 'root')
    B('sprout', (0, 30, 0), 'head'); C('sprout', -.5, 30, -.5, 1, 3, 1, 'leaf'); C('sprout', .5, 32, -.5, 2, 1, 1, 'leaf'); C('sprout', -2.5, 33, -.5, 2, 1, 1, 'leaf')
    C('sprout', 2, 30, -3, 2, 2, 2, 'shell'); C('sprout', 1.5, 30, -4, 3, 1, 2, 'slug')            # a snail asleep under the hat
    B('cap', (0, 29, 0), 'head', (-6, 0, -3))
    disc(m, 'cap', 29.2, 20, 1, 'gill'); disc(m, 'cap', 30.2, 21, 2, 'brown'); disc(m, 'cap', 32.2, 18, 3, 'brown'); disc(m, 'cap', 35.2, 13, 2, 'brown'); disc(m, 'cap', 37.2, 7, 1, 'brown')
    C('cap', -7, 35, 1, 3, 1, 4, 'moss'); C('cap', 4, 35, -4, 2, 1, 3, 'moss'); C('cap', 2, 38, 1, 1, 2, 1, 'leaf')
    def arm(b, x, sx):
        C(b, x - 2, 13, -2, 4, 8, 4, 'net'); C(b, x - 2.5, 10, -2.5, 5, 4, 5, 'root'); C(b, x - 2, 8, -2, 4, 2, 4, 'net')
    limb_pair(m, 'arm', 'body', 9, 20, arm)
    B('club', (9, 9, 0), 'arm_r', (78, 0, 0))
    C('club', 8, 3, -1, 2, 14, 2, 'root'); C('club', 6, 16, -3, 6, 7, 6, 'stone'); C('club', 5, 18, -1, 8, 2, 2, 'iron'); C('club', 8, 18, -4, 2, 2, 8, 'iron'); C('club', 7, 23, -2, 4, 1, 4, 'moss')
    B('shield', (-11, 12, -1), 'arm_l')
    C('shield', -13.5, 6, -7, 3, 12, 12, 'shell'); C('shield', -14.5, 8, -5, 1, 8, 8, 'shell'); C('shield', -15.5, 10, -3, 1, 4, 4, 'shell'); C('shield', -16, 11, -2, 1, 2, 2, 'amber', glow=True)
    decoy(m, 'cap', 'brown', 12, 17, 24)
    return m

def sporeling(name, mat):
    m = Model(name); B, C = m.bone, m.cube
    B('root', (0, 0, 0)); B('body', (0, 3, 0), 'root')
    limb_pair(m, 'leg', 'root', 2, 3, lambda b, x, sx: C(b, x - 1.5, 0, -2, 3, 3, 3, 'stem'))
    C('body', -4, 3, -3.5, 8, 8, 7, 'face', mood='' if mat == 'red' else 'calm')
    limb_pair(m, 'arm', 'body', 4.5, 8, lambda b, x, sx: C(b, x - .5 + .5 * sx, 4, -1, 1, 4, 2, 'stem'))
    B('cap', (0, 11, 0), 'body')
    disc(m, 'cap', 10.2, 13, 1, 'gill'); disc(m, 'cap', 11.2, 14, 2, mat); disc(m, 'cap', 13.2, 10, 2, mat); disc(m, 'cap', 15.2, 5, 1, mat)
    if mat == 'red':
        for x, y, z, s in ((-5, 12.6, -5, 2), (3, 12.6, -6, 2), (4, 12.6, 2, 2), (-6, 12.6, 1, 2), (-2, 14.6, -3, 2), (1, 15.6, 0, 1)): C('cap', x, y, z, s, 1, s, 'wart')
    for i in range(6):
        B(f'spore{i}', (0, 8, -5), 'root'); C(f'spore{i}', -.5, 7.5, -5.5, 1, 1, 1, 'spore', glow=True)
    decoy(m, 'cap', mat, 4, 6, 12)
    return m

def snail():
    m = Model('shroom_snail'); B, C = m.bone, m.cube
    B('root', (0, 0, 0)); B('foot', (0, 3, 0), 'root')
    C('foot', -7, 0, -14, 14, 5, 28, 'slug'); C('foot', -5, 0, 14, 10, 3, 6, 'slug'); C('foot', -3, 0, 20, 6, 2, 5, 'slug'); C('foot', -8, 0, -12, 16, 1, 24, 'slug')
    B('neck', (0, 4, -12), 'foot'); C('neck', -5, 3, -19, 10, 10, 9, 'slug'); C('neck', -4, 0, -20, 8, 5, 7, 'slug')
    B('head', (0, 11, -17), 'neck'); C('head', -5.5, 9, -23, 11, 9, 8, 'face', mood='calm')
    for s, sx in (('r', 1), ('l', -1)):
        B('eye_' + s, (3 * sx, 18, -20), 'head', (-12, 0, 16 * sx))
        C('eye_' + s, 3 * sx - 1, 18, -21, 2, 9, 2, 'slug'); C('eye_' + s, 3 * sx - 2, 26, -22, 4, 4, 4, 'eyeball')
    B('lamp', (0, 17, -22), 'head'); C('lamp', -.5, 17, -28, 1, 1, 6, 'root'); C('lamp', -.5, 14, -28, 1, 3, 1, 'string', inflate=-.3); C('lamp', -1.5, 11, -29, 3, 3, 3, 'amber', glow=True)
    B('shell', (0, 6, 2), 'foot')
    C('shell', -8, 5, -8, 16, 18, 20, 'shell'); C('shell', -9, 8, -5, 18, 12, 14, 'shell', inflate=-.1); C('shell', -10, 11, -2, 20, 6, 8, 'shell', inflate=-.15)
    C('shell', -7, 23, -8, 14, 3, 18, 'moss'); C('shell', -6, 8, 12, 12, 12, 3, 'shell')
    B('house', (0, 26, 1), 'shell')                                        # the cabin on its back, under a mushroom roof
    C('house', -6, 26, -5, 12, 9, 12, 'plank')
    C('house', -6.5, 26, -5.5, 2, 9, 2, 'root'); C('house', 4.5, 26, -5.5, 2, 9, 2, 'root'); C('house', -6.5, 26, 5.5, 2, 9, 2, 'root'); C('house', 4.5, 26, 5.5, 2, 9, 2, 'root')
    C('house', -3, 26, -5.6, 6, 8, 1, 'root'); C('house', -2, 26, -5.9, 4, 7, 1, 'window', glow=True)
    for x in (-6.4, 5.4): C('house', x, 29, -1, 1, 4, 4, 'window', glow=True)
    C('house', -8, 25, -8, 16, 1, 17, 'plank')
    for x in (-8, 7):
        for z in (-8, -2, 8): C('house', x, 26, z, 1, 3, 1, 'root')
        C('house', x, 29, -8, 1, 1, 17, 'root')
    disc(m, 'house', 34.5, 20, 1, 'gill', 0, 1); disc(m, 'house', 35.5, 20, 3, 'red', 0, 1); disc(m, 'house', 38.5, 15, 3, 'red', 0, 1); disc(m, 'house', 41.5, 8, 2, 'red', 0, 1)
    for x, y, z, s in ((-8, 37.8, -5, 3), (5, 37.8, -7, 3), (6, 37.8, 5, 2), (-7, 37.8, 6, 2), (-4, 40.8, -5, 2), (3, 40.8, 2, 3), (-1, 43, -1, 2)): C('house', x, y, z, s, 1, s, 'wart')
    C('house', 3, 39, 4, 3, 9, 3, 'stone'); C('house', 2.5, 48, 3.5, 4, 1, 4, 'stone')
    for i, (x, z) in enumerate(((-9, -6), (9, -6), (-9, 8), (9, 8))):
        B(f'charm{i}', (x, 35, z), 'house'); C(f'charm{i}', x - .5, 31, z - .5, 1, 4, 1, 'string', inflate=-.3); C(f'charm{i}', x - 1, 29, z - 1, 2, 2, 2, ('spore', 'violet', 'violet', 'amber')[i], glow=True)
    for i in range(3):
        B(f'smoke{i}', (4.5, 49, 5), 'house'); C(f'smoke{i}', 3.5, 49, 4, 2, 2, 2, 'gill')
    return m

def decoy(m, cap, mat, stem_w, stem_h, wide):
    """the plain mushroom a creature pretends to be; only shown while it hides"""
    B, C = m.bone, m.cube
    B('decoy', (0, 0, 0), 'root')
    C('decoy', -stem_w / 2 - 1, 0, -stem_w / 2 - 1, stem_w + 2, 2, stem_w + 2, 'stem')
    C('decoy', -stem_w / 2, 2, -stem_w / 2, stem_w, stem_h - 2, stem_w, 'stem')
    if mat == 'red': C('decoy', -stem_w / 2 - 1, stem_h - 4, -stem_w / 2 - 1, stem_w + 2, 1, stem_w + 2, 'veil')
    disc(m, 'decoy', stem_h - .2, wide, 1, 'gill'); disc(m, 'decoy', stem_h + .8, wide, 2, mat); disc(m, 'decoy', stem_h + 2.8, wide - 6, 3, mat)
    disc(m, 'decoy', stem_h + 5.8, max(3, wide - 13), 2, mat)
    if mat == 'red':
        for x, z, dy in ((-.36, -.3, 0), (.24, -.4, 0), (.3, .2, 0), (-.4, .2, 0), (-.18, -.14, 3), (.08, .1, 3), (-.05, -.05, 5)):
            C('decoy', round(x * wide), stem_h + 2.4 + dy, round(z * wide), 2, 1, 2, 'wart')

def still3(L, v): return K((0, v), (L, v))
def others_still(others, L): return {name: SC(still3(L, (0, 0, 0))) for name in others}

def pretend(m, anims, L, others):
    """squash down, swap for the plain mushroom, wobble, and spring back"""
    t0, t1, t2, t3 = 1.0, 1.25, L - 1.9, L - 1.65
    body = [b['name'] for b in m.bones if b['parent'] == 'root' and b['name'] != 'decoy' and not b['name'].startswith('spore')]
    out = {}
    for name in body:
        rest, squash, pop = (1, 1, 1), (1.25, .45, 1.25), (.85, 1.3, .85)
        out[name] = {'scale': K((0, rest), (.5, rest), (t0, squash), (t1, (0, 0, 0)), (t2, (0, 0, 0)), (t3, pop), (t3 + .35, rest), (L, rest))}
    out['decoy'] = {'scale': K((0, (0, 0, 0)), (t0, (0, 0, 0)), (t1, (1.2, .7, 1.2)), (t1 + .25, (.95, 1.08, .95)), (t1 + .45, (1, 1, 1)), (t2 - .1, (1, 1, 1)), (t2, (1.2, .7, 1.2)), (t3, (0, 0, 0)), (L, (0, 0, 0))),
                    'rotation': K((0, (0, 0, 0)), (2.6, (0, 0, 0)), (2.75, (0, 0, 6)), (2.9, (0, 0, -5)), (3.05, (0, 0, 2)), (3.2, (0, 0, 0)), (L, (0, 0, 0)))}
    out['root'] = P(K((0, (0, 0, 0)), (t2, (0, 0, 0)), (t3, (0, 8, 0)), (t3 + .35, (0, 0, 0)), (L, (0, 0, 0))))
    out.update(others)
    for k, a in anims.items(): a['bones'].setdefault('decoy', SC(K((0, (0, 0, 0)), (a['length'], (0, 0, 0)))))
    anims['hide'] = A(L, False, **out)
    gone = {name: SC(still3(1, (0, 0, 0))) for name in body}
    anims['hidden'] = A(3, True, decoy={'scale': K((0, (1, 1, 1)), (3, (1, 1, 1))),
                                        'rotation': K((0, (0, 0, 0)), (2.2, (0, 0, 0)), (2.35, (0, 0, 5)), (2.5, (0, 0, -4)), (2.65, (0, 0, 0)), (3, (0, 0, 0)))}, **{**gone, **others_still(others, 3)})
    jump = {name: {'scale': K((0, (0, 0, 0)), (.12, (.8, 1.35, .8)), (.35, (1.15, .85, 1.15)), (.55, (1, 1, 1)), (.8, (1, 1, 1)))} for name in body}
    anims['popout'] = A(.8, False, decoy=SC(K((0, (1.3, .6, 1.3)), (.12, (0, 0, 0)), (.8, (0, 0, 0)))),
                        root=P(K((0, (0, 0, 0)), (.25, (0, 9, 0)), (.55, (0, 0, 0)), (.8, (0, 0, 0)))), **jump)
    return anims

# ---------------------------------------------------------------- animations
def hidden(prefix, n, L): return {f'{prefix}{i}': SC(K((0, (0, 0, 0)), (L, (0, 0, 0)))) for i in range(n)}
def still(L, v): return R(K((0, v), (L, v)))
def swing(L, n, amp, k): return {f'charm{i}': R(keys(L, n, lambda p, i=i: (amp * sin(TAU * k * p + i * 1.7), 0, amp * cos(TAU * k * p + i)))) for i in range(4)}

def witch_anims():
    a = {}
    L = 4
    a['idle'] = A(L, True, body=P(wave(L, 16, 1, .35)), head=R(keys(L, 16, lambda p: (3 * sin(TAU * p), 9 * sin(TAU * p), 0))),
                  cape=R(keys(L, 16, lambda p: (-4 * sin(TAU * p), 0, 2 * sin(TAU * p)))),
                  cap=R(keys(L, 16, lambda p: (2 * sin(TAU * 2 * p), 0, 3 * sin(TAU * p)))), tip=R(keys(L, 16, lambda p: (6 * sin(TAU * 2 * p - 1), 0, 0))),
                  tip2=R(keys(L, 16, lambda p: (10 * sin(TAU * 2 * p - 2), 0, 4 * sin(TAU * p)))), skirt=R(wave(L, 16, 2, 2)),
                  arm_r=R(wave(L, 16, 0, 3, off=12)), arm_l=R(keys(L, 16, lambda p: (8, 0, -8 - 4 * sin(TAU * p)))), **swing(L, 16, 9, 2), **hidden('spore', 10, L))
    L = 1.2
    a['walk'] = A(L, True, root=P(keys(L, 12, lambda p: (0, 1.4 * abs(sin(TAU * p)), 0))), body=R(keys(L, 12, lambda p: (-5, 0, 7 * sin(TAU * p)))),
                  leg_r=R(wave(L, 12, 0, 30)), leg_l=R(wave(L, 12, 0, -30)), skirt=R(keys(L, 12, lambda p: (0, 0, -9 * sin(TAU * p - .7)))), cape=R(keys(L, 12, lambda p: (-24 - 7 * sin(TAU * 2 * p), 0, 5 * sin(TAU * p)))),
                  cap=R(keys(L, 12, lambda p: (5 * abs(sin(TAU * p)), 0, -8 * sin(TAU * p - .9)))), tip2=R(keys(L, 12, lambda p: (14 * sin(TAU * 2 * p - 1), 0, 0))),
                  arm_r=R(wave(L, 12, 0, 10, off=25)), arm_l=R(wave(L, 12, 0, 28)), **swing(L, 12, 22, 1), **hidden('spore', 10, L))
    L = 3
    burst = {}
    for i in range(10):
        an = i * TAU / 10
        burst[f'spore{i}'] = {'position': K((0, (0, -2, -4)), (1.0, (0, 4, -4)), (1.3, (cos(an) * 6, 8, sin(an) * 6)), (2.2, (cos(an) * 20, 2 + (i % 3) * 5, sin(an) * 20)), (L, (cos(an) * 26, -10, sin(an) * 26))),
                              'scale': K((0, (0, 0, 0)), (.9, (0, 0, 0)), (1.3, (1.8, 1.8, 1.8)), (2.3, (1.2, 1.2, 1.2)), (2.9, (0, 0, 0)), (L, (0, 0, 0)))}
    a['cast'] = A(L, False, arm_r=R(K((0, (12, 0, 0)), (.9, (150, 0, 12)), (1.3, (95, 0, 0)), (2.3, (95, 0, 0)), (L, (12, 0, 0)))),
                  arm_l=R(K((0, (8, 0, -8)), (.9, (120, 0, -40)), (1.3, (70, 0, -60)), (2.3, (70, 0, -60)), (L, (8, 0, -8)))),
                  staff=R(K((0, (0, 0, 0)), (.9, (-130, 0, 0)), (1.3, (-70, 0, 0)), (2.3, (-70, 0, 0)), (L, (0, 0, 0)))),
                  body=R(K((0, (0, 0, 0)), (.9, (12, 0, 0)), (1.3, (-18, 0, 0)), (2.3, (-10, 0, 0)), (L, (0, 0, 0)))),
                  cap={'rotation': K((0, (0, 0, 0)), (.9, (10, -60, 0)), (1.6, (-8, 360, 0)), (L, (0, 360, 0))), 'scale': K((0, (1, 1, 1)), (.9, (.9, 1.2, .9)), (1.3, (1.2, .85, 1.2)), (1.7, (1, 1, 1)), (L, (1, 1, 1)))},
                  tip2=R(K((0, (0, 0, 0)), (1.3, (-40, 0, 0)), (1.8, (30, 0, 0)), (L, (0, 0, 0)))), **swing(L, 24, 26, 3), **burst)
    return a

def knight_anims():
    a = {}
    L = 3.6
    a['idle'] = A(L, True, body={'scale': keys(L, 12, lambda p: (1 + .02 * sin(TAU * p), 1 + .015 * sin(TAU * p), 1 + .03 * sin(TAU * p)))},
                  head=R(keys(L, 12, lambda p: (2 * sin(TAU * p), 10 * sin(TAU * p), 0))), beard=R(wave(L, 12, 0, 4, -1)),
                  arm_r=R(wave(L, 12, 2, 2, off=3)), arm_l=R(wave(L, 12, 2, -2, off=-3)), sprout=SC(K((0, (0, 0, 0)), (L, (0, 0, 0)))))
    L = 1.4
    a['walk'] = A(L, True, root=P(keys(L, 14, lambda p: (0, 1.6 * abs(sin(TAU * p)), 0))), body=R(keys(L, 14, lambda p: (-4, 8 * sin(TAU * p), 6 * cos(TAU * p)))),
                  leg_r=R(wave(L, 14, 0, 26)), leg_l=R(wave(L, 14, 0, -26)), arm_r=R(wave(L, 14, 0, -18)), arm_l=R(wave(L, 14, 0, 18)),
                  beard=R(keys(L, 14, lambda p: (10 * abs(sin(TAU * p)), 0, 0))), cap=P(keys(L, 14, lambda p: (0, .9 * abs(sin(TAU * p + .6)), 0))), sprout=SC(K((0, (0, 0, 0)), (L, (0, 0, 0)))))
    L = 3.2
    def hat(rest, mid, off): return K((0, rest), (.6, mid), (1.1, off), (2.2, off), (2.7, mid), (L, rest))
    a['greet'] = A(L, False,                                                # takes its own cap off like a hat
                   arm_r=R(hat((0, 0, 0), (165, 0, -10), (62, -40, 0))), club=R(hat((0, 0, 0), (-60, 0, 0), (-70, 0, 0))),
                   cap={'position': hat((0, 0, 0), (1, 8, -3), (5, -15, -15)), 'rotation': hat((0, 0, 0), (-14, 0, 8), (48, 0, -6))},
                   body=R(K((0, (0, 0, 0)), (1.1, (-18, 0, 0)), (2.2, (-18, 0, 0)), (L, (0, 0, 0)))),
                   head=R(K((0, (0, 0, 0)), (1.1, (-12, 0, 0)), (2.2, (-12, 0, 0)), (L, (0, 0, 0)))),
                   sprout={'scale': K((0, (0, 0, 0)), (.55, (0, 0, 0)), (.8, (1.3, 1.3, 1.3)), (1.0, (1, 1, 1)), (2.6, (1, 1, 1)), (2.75, (0, 0, 0)), (L, (0, 0, 0))),
                           'rotation': keys(L, 24, lambda p: (0, 0, 9 * sin(TAU * 4 * p)))})
    L = 2
    a['slam'] = A(L, False, arm_r=R(K((0, (0, 0, 0)), (.7, (185, 0, 0)), (.95, (195, 0, 0)), (1.15, (38, 0, 0)), (1.6, (38, 0, 0)), (L, (0, 0, 0)))),
                  club=R(K((0, (0, 0, 0)), (.7, (-40, 0, 0)), (1.15, (20, 0, 0)), (1.6, (20, 0, 0)), (L, (0, 0, 0)))),
                  arm_l=R(K((0, (0, 0, 0)), (.7, (40, 0, -30)), (1.15, (-20, 0, -20)), (L, (0, 0, 0)))),
                  body=R(K((0, (0, 0, 0)), (.7, (18, -20, 0)), (.95, (22, -24, 0)), (1.15, (-28, 16, 0)), (1.6, (-24, 12, 0)), (L, (0, 0, 0)))),
                  root=P(K((0, (0, 0, 0)), (.8, (0, 4, 0)), (1.15, (0, -1, -5)), (1.6, (0, -1, -5)), (L, (0, 0, 0)))),
                  cap=P(K((0, (0, 0, 0)), (1.15, (0, 0, 0)), (1.25, (0, 3, 0)), (1.45, (0, -.5, 0)), (L, (0, 0, 0)))),
                  sprout=SC(K((0, (0, 0, 0)), (L, (0, 0, 0)))))
    return a

def sporeling_anims():
    a = {}
    L = 2.4
    a['idle'] = A(L, True, body={'scale': keys(L, 12, lambda p: (1 - .03 * sin(TAU * p), 1 + .05 * sin(TAU * p), 1 - .03 * sin(TAU * p)))},
                  cap=R(keys(L, 12, lambda p: (0, 0, 7 * sin(TAU * p)))), arm_r=R(wave(L, 12, 2, 8, off=8)), arm_l=R(wave(L, 12, 2, -8, off=-8)), **hidden('spore', 6, L))
    L = .7
    a['walk'] = A(L, True, root=P(K((0, (0, 0, 0)), (.15, (0, 0, 0)), (.38, (0, 6, 0)), (.58, (0, 0, 0)), (L, (0, 0, 0)))),
                  body={'scale': K((0, (1.15, .8, 1.15)), (.15, (.9, 1.18, .9)), (.38, (1, 1, 1)), (.58, (1.2, .76, 1.2)), (L, (1.15, .8, 1.15)))},
                  cap=P(K((0, (0, -.5, 0)), (.38, (0, 1.5, 0)), (.58, (0, -1, 0)), (L, (0, -.5, 0)))), arm_r=R(K((0, (0, 0, 10)), (.38, (0, 0, 70)), (L, (0, 0, 10)))),
                  arm_l=R(K((0, (0, 0, -10)), (.38, (0, 0, -70)), (L, (0, 0, -10)))), leg_r=R(wave(L, 8, 0, 25)), leg_l=R(wave(L, 8, 0, 25)), **hidden('spore', 6, L))
    L = 2.2
    puff = {f'spore{i}': {'position': K((0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.6, ((i - 2.5) * 3, (i % 3) * 3 - 2, -10 - i % 2 * 4)), (L, ((i - 2.5) * 4, -5, -13))),
                          'scale': K((0, (0, 0, 0)), (.98, (0, 0, 0)), (1.1, (1.5, 1.5, 1.5)), (1.8, (.8, .8, .8)), (L, (0, 0, 0)))} for i in range(6)}
    a['sneeze'] = A(L, False, body={'rotation': K((0, (0, 0, 0)), (.8, (22, 0, 0)), (1.05, (-30, 0, 0)), (1.6, (-8, 0, 0)), (L, (0, 0, 0))),
                                    'scale': K((0, (1, 1, 1)), (.8, (.92, 1.14, .92)), (1.05, (1.2, .82, 1.2)), (1.4, (1, 1, 1)), (L, (1, 1, 1)))},
                    root=P(K((0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.25, (0, 3, 4)), (1.5, (0, 0, 5)), (L, (0, 0, 0)))),
                    cap={'position': K((0, (0, 0, 0)), (1.05, (0, 0, 0)), (1.35, (0, 5, 0)), (1.65, (0, 0, 0)), (L, (0, 0, 0))), 'rotation': K((0, (0, 0, 0)), (1.35, (20, 40, 10)), (1.65, (0, 0, 0)), (L, (0, 0, 0)))}, **puff)
    return a

def snail_anims():
    a = {}
    smoke = lambda L, k: {f'smoke{i}': {'position': keys(L, 30, lambda p, i=i: (2 * sin(TAU * p + i), 14 * ((p * k + i / 3) % 1), 0)),
                                        'scale': keys(L, 30, lambda p, i=i: (lambda s: (s, s, s))(1.6 * sin(math.pi * ((p * k + i / 3) % 1))))} for i in range(3)}
    L = 5
    a['idle'] = A(L, True, head=R(keys(L, 20, lambda p: (3 * sin(TAU * p), 12 * sin(TAU * p), 0))), eye_r=R(keys(L, 20, lambda p: (9 * sin(TAU * 2 * p), 0, 8 * sin(TAU * p)))),
                  eye_l=R(keys(L, 20, lambda p: (9 * sin(TAU * 2 * p + 2), 0, 8 * sin(TAU * p + 2)))), lamp=R(keys(L, 20, lambda p: (0, 0, 7 * sin(TAU * 2 * p)))),
                  shell={'scale': keys(L, 20, lambda p: (1, 1 + .012 * sin(TAU * p), 1))}, **swing(L, 20, 8, 2), **smoke(L, 2))
    L = 2.4
    a['walk'] = A(L, True, foot={'scale': keys(L, 16, lambda p: (1 - .03 * sin(TAU * p), 1, 1 + .07 * sin(TAU * p)))},
                  neck=P(keys(L, 16, lambda p: (0, 0, -2 * sin(TAU * p - .6)))), head=R(keys(L, 16, lambda p: (4 * sin(TAU * p), 0, 0))),
                  shell=R(keys(L, 16, lambda p: (-3 * sin(TAU * p - 1.4), 0, 2 * cos(TAU * p)))), eye_r=R(wave(L, 16, 0, 12, -.5)), eye_l=R(wave(L, 16, 0, 12, -1.3)),
                  **swing(L, 16, 14, 1), **smoke(L, 1))
    L = 5
    def tuck(rest, down): return K((0, rest), (.4, rest), (1.3, down), (3.4, down), (4.4, rest), (L, rest))
    a['hide'] = A(L, False, neck={'position': tuck((0, 0, 0), (0, 3, 9)), 'scale': tuck((1, 1, 1), (.4, .4, .4))}, eye_r={'scale': tuck((1, 1, 1), (1, .12, 1))},
                  eye_l={'scale': tuck((1, 1, 1), (1, .12, 1))}, lamp={'scale': tuck((1, 1, 1), (.01, .01, .01))}, foot={'scale': tuck((1, 1, 1), (.9, .8, .72))},
                  shell=P(tuck((0, 0, 0), (0, -2, -4))), **swing(L, 20, 12, 3), **hidden('smoke', 3, L))
    return a

LABELS = {'idle': 'Покой', 'walk': 'Ходьба', 'cast': 'Колдовство спорами', 'hide': 'Притворяется грибом', 'greet': 'Снимает шляпку',
          'slam': 'Удар дубиной', 'sneeze': 'Чихает спорами'}

def views(out):
    _g['OUT'] = out; _g['LABEL'].update(LABELS)
    data = {}
    def tricky(m, an, prefix='', n=0):
        return m, pretend(m, an, 6, hidden('spore', n, 6))
    for m, an in (tricky(witch(), witch_anims(), n=10), tricky(knight(), knight_anims()), tricky(sporeling('shroomling_red', 'red'), sporeling_anims(), n=6),
                  tricky(sporeling('shroomling_brown', 'brown'), sporeling_anims(), n=6), (snail(), snail_anims())):
        data[m.name] = export(m, an)
    return data
