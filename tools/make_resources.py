"""Builds src/main/resources from the model and structure generators. Run: python3 tools/make_resources.py"""
import os, sys, json, math, random, shutil, gzip, struct, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); RES = f'{ROOT}/src/main/resources'
sys.path.insert(0, HERE)
from PIL import Image
NS = 'kobolds_dwarves'; A = f'{RES}/assets/{NS}'; D = f'{RES}/data/{NS}'
TMP = tempfile.mkdtemp()

def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f: json.dump(obj, f, indent=1, ensure_ascii=False)

# ---- mob models, textures and animations (gen.py) ----
src = open(f'{HERE}/gen.py').read().replace("OUT='/home/claude/mod/assets/kobolds_dwarves'", f"OUT={A!r}")
src = src[:src.index("data={'dwarf'")] + "export(dwarf(),dwarf_anims()); export(kobold(),kobold_anims())\n"
exec(compile(src, 'gen', 'exec'), {'__name__': 'gen'})
for n in ('dwarf', 'kobold'):
    p = f'{A}/animations/entity/{n}.animation.json'; an = json.load(open(p))
    for k, v in an['animations'].items():
        if not k.endswith(('.idle', '.walk')): v['loop'] = False
    write(p, an)

# ---- gear block: one model per size ----
def gear_geo(r):
    R = (r + 1.15) * 16; n = {1: 8, 2: 10, 3: 14, 4: 14}[r]; cubes = []
    def cube(w, h, d, y, angle, uv, inflate=0):
        e = dict(origin=[-w / 2, 8 + y, 2 - d / 2], size=[w, h, d], uv=uv, pivot=[0, 8, 2], rotation=[0, 0, round(angle, 2)])
        if inflate: e['inflate'] = inflate
        cubes.append(e)
    for i in range(n):
        cube(round(R * 2 * math.pi / n * .42), round(R * .22), 8, round(R * .78), i * 360 / n, [0, 0], -0.12)
    for i in range(24):
        cube(math.ceil(2 * R * .8 * math.tan(math.pi / 24)), round(R * .2), 8, round(R * .6), i * 15, [0, 0], 0 if i % 2 else -0.06)
    for i in range(4):
        cube(max(2, round(R * .16)), round(R * .38), 6, round(R * .24), i * 90 + 45, [0, 0])
    hub = round(R * .46)
    for a in (0, 45): cube(hub, hub, 10 if a == 0 else 9, -hub / 2, a, [0, 64])
    ax = max(3, round(R * .14)); cube(ax, ax, 12, -ax / 2, 0, [0, 128])
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.gear_{r}",
        "texture_width": 128, "texture_height": 160, "visible_bounds_width": 12, "visible_bounds_height": 12, "visible_bounds_offset": [0, .5, 0]},
        "bones": [{"name": "gear", "pivot": [0, 8, 2], "cubes": cubes}]}]}
for r in range(1, 5): write(f'{A}/geo/block/gear_{r}.geo.json', gear_geo(r))
write(f'{A}/animations/block/gear.animation.json', {"format_version": "1.8.0", "animations": {"animation.gear.spin": {
    "loop": True, "animation_length": 8, "bones": {"gear": {"rotation": {"0.0": [0, 0, 0], "8.0": [0, 0, 360]}}}}}})

METAL = dict(copper_gear=((192, 108, 79), (222, 176, 60)), iron_gear=((200, 200, 204), (222, 176, 60)), oxidized_gear=((82, 162, 132), (222, 176, 60)))
rnd = random.Random(4)
for name, (main, hub) in METAL.items():
    img = Image.new('RGBA', (128, 160))
    for y in range(160):
        for x in range(128):
            c = main if y < 64 else hub if y < 128 else (58, 56, 60)
            k = .9 + rnd.random() * .16 + (.18 if y % 8 == 0 else 0) - (.22 if y % 8 == 7 or x % 16 == 15 else 0)
            img.putpixel((x, y), tuple(min(255, int(v * k)) for v in c) + (255,))
    os.makedirs(f'{A}/textures/block', exist_ok=True); os.makedirs(f'{A}/textures/item', exist_ok=True)
    img.save(f'{A}/textures/block/{name}.png')
    icon = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5; d = math.hypot(dx, dy); tooth = math.cos(math.atan2(dy, dx) * 8) > .2
            if 2 <= d <= 5.6 or (5.6 < d <= 7.8 and tooth):
                c = hub if d < 3.6 else main; k = 1.2 if dy < -2 else .8 if dy > 3 else 1
                icon.putpixel((x, y), tuple(min(255, int(v * k)) for v in c) + (255,))
    icon.save(f'{A}/textures/item/{name}.png')
    if name == 'copper_gear': icon.resize((128, 128), Image.NEAREST).save(f'{A}/icon.png')
    block = {'copper_gear': 'copper_block', 'iron_gear': 'iron_block', 'oxidized_gear': 'oxidized_copper'}[name]
    write(f'{A}/blockstates/{name}.json', {"variants": {"": {"model": f"{NS}:block/{name}"}}})
    write(f'{A}/models/block/{name}.json', {"textures": {"particle": f"minecraft:block/{block}"}})
    write(f'{A}/models/item/{name}.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{name}"}})
    write(f'{D}/loot_tables/blocks/{name}.json', {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{name}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
for egg in ('dwarf_spawn_egg', 'kobold_spawn_egg'):
    write(f'{A}/models/item/{egg}.json', {"parent": "minecraft:item/template_spawn_egg"})
write(f'{RES}/data/minecraft/tags/blocks/mineable/pickaxe.json', {"replace": False, "values": [f"{NS}:{n}" for n in METAL]})
for name, ing in (('copper_gear', 'minecraft:copper_ingot'), ('iron_gear', 'minecraft:iron_ingot')):
    write(f'{D}/recipes/{name}.json', {"type": "minecraft:crafting_shaped", "pattern": [" # ", "#S#", " # "],
        "key": {"#": {"item": ing}, "S": {"item": "minecraft:stick"}}, "result": {"item": f"{NS}:{name}", "count": 2}})
write(f'{D}/recipes/oxidized_gear.json', {"type": "minecraft:crafting_shapeless", "ingredients": [{"item": f"{NS}:copper_gear"}, {"item": "minecraft:moss_block"}], "result": {"item": f"{NS}:oxidized_gear"}})

def drop(item, lo, hi):
    return {"rolls": 1, "entries": [{"type": "minecraft:item", "name": item, "functions": [
        {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]}]}
write(f'{D}/loot_tables/entities/kobold.json', {"type": "minecraft:entity", "pools": [drop("minecraft:amethyst_shard", 0, 2), drop("minecraft:gold_nugget", 0, 3), drop("minecraft:flint", 0, 2)]})

for lang, t in dict(ru_ru=('Дворф', 'Кобольд', 'Камень', 'Яйцо призыва дворфа', 'Яйцо призыва кобольда', 'Медная шестерня', 'Железная шестерня', 'Окисленная шестерня', 'Дворфы и кобольды', 'Кобольды идут на дворфов!'),
                    en_us=('Dwarf', 'Kobold', 'Shot', 'Dwarf Spawn Egg', 'Kobold Spawn Egg', 'Copper Gear', 'Iron Gear', 'Oxidized Gear', 'Kobolds & Dwarves', 'Kobolds are attacking the dwarves!')).items():
    keys = [f'entity.{NS}.dwarf', f'entity.{NS}.kobold', f'entity.{NS}.shot', f'item.{NS}.dwarf_spawn_egg', f'item.{NS}.kobold_spawn_egg',
            f'block.{NS}.copper_gear', f'block.{NS}.iron_gear', f'block.{NS}.oxidized_gear', f'itemGroup.{NS}', f'message.{NS}.raid']
    write(f'{A}/lang/{lang}.json', dict(zip(keys, t)))

# ---- structures and world generation ----
import structures as st
st.OUT = TMP
def tag(v):
    if isinstance(v, float): return 6, struct.pack('>d', v)
    return old_tag(v)
old_tag = st.T; st.T = tag
vsrc = open(f'{HERE}/variants.py').read().replace('datapack(); preview()', '')
V = {'__name__': 'variants'}; exec(compile(vsrc, 'variants', 'exec'), V)

def mech(s):
    """block silhouettes of cog wheels become real turning gear blocks"""
    for g in s.gears:
        for c in g['cells']: s.v.pop(c, None)
    for g in s.gears:
        pos = tuple(int(math.floor(a - .5 + 1e-6)) for a in g['c'])
        kind = 'iron_gear' if g['b'] == 'iron_block' else 'oxidized_gear' if 'weathered' in g['b'] or 'oxidized' in g['b'] else 'copper_gear'
        s.v[pos] = (f'{NS}:{kind}', {'facing': 'north' if g['axis'] == 'z' else 'west', 'size': str(g['r'])})
    s.gears = []

def save(s, path, mobs=()):
    inside = getattr(s, 'inside', set())
    cells = list(s.v) + list(inside)
    size = [max(p[i] for p in cells) + 1 for i in range(3)]
    pal, idx = [], {}
    def state(b, p):
        k = (b, tuple(sorted(p.items())))
        if k not in idx:
            idx[k] = len(pal); e = {'Name': b if ':' in b else 'minecraft:' + b}
            if p: e['Properties'] = {a: str(c) for a, c in p.items()}
            pal.append(e)
        return idx[k]
    blocks = [{'pos': list(p), 'state': state(*v)} for p, v in s.v.items()]
    if inside: blocks += [{'pos': list(p), 'state': state('air', {})} for p in inside if p not in s.v]
    else: blocks += [{'pos': [x, y, z], 'state': state('air', {})} for x in range(size[0]) for y in range(size[1]) for z in range(size[2]) if (x, y, z) not in s.v]
    ents = [{'pos': [x + .5, float(y), z + .5], 'blockPos': [x, y, z], 'nbt': {'id': f'{NS}:{who}', 'PersistenceRequired': 1}} for who, x, y, z in mobs]
    t, d = st.T({'DataVersion': 3465, 'size': size, 'palette': pal, 'blocks': blocks, 'entities': ents})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f: f.write(gzip.compress(bytes([10, 0, 0]) + d, mtime=0))
    return size

for name in ('dwarf_house', 'dwarf_forge', 'dwarf_tower', 'kobold_den', 'kobold_shrine', 'kobold_tower'):
    s = getattr(st, name)(); st.connect(s); mech(s); print(name, save(s, f'{D}/structures/{name}.nbt'))

def stand(s, who, wanted, y):
    """put each mob on the nearest free floor cell"""
    out, used = [], set()
    for wx, wz in wanted:
        spots = sorted(((abs(dx) + abs(dz), wx + dx, wz + dz) for dx in range(-4, 5) for dz in range(-4, 5)))
        for _, x, z in spots:
            if (x, z) not in used and (x, y, z) not in s.v and (x, y + 1, z) not in s.v and (x, y - 1, z) in s.v and 'water' not in s.v[(x, y - 1, z)][0]:
                out.append((who, x, y, z)); used.add((x, z)); break
    return out

def kobold_village():
    base = st.village('kobold'); s = st.S(); s.put(base, 0, V['DEPTH'], 0)
    n = random.Random(9); rock = st.mix(('deepslate', 7), ('blackstone', 2), ('smooth_basalt', 1))
    for x in range(V['W'] + 1):
        for z in range(V['D'] + 1):
            for y in range(V['DEPTH']):
                s.set(x, y, z, 'amethyst_block' if n.random() < .03 else rock())
    V['enclose'](s, 'kobold'); st.connect(s); return s

def village(name, s, who, wanted, weight_set):
    mech(s); mobs = stand(s, who, wanted, V['DEPTH'] + 1)
    print(name, save(s, f'{D}/structures/{name}.nbt', mobs), 'mobs', len(mobs))
    write(f'{D}/worldgen/template_pool/{name}.json', {"fallback": "minecraft:empty", "elements": [{"weight": 1, "element": {
        "element_type": "minecraft:single_pool_element", "location": f"{NS}:{name}", "processors": "minecraft:empty", "projection": "rigid"}}]})
    write(f'{D}/worldgen/structure/{name}.json', {"type": "minecraft:jigsaw", "biomes": "#minecraft:is_overworld", "step": "underground_structures",
        "spawn_overrides": {}, "terrain_adaptation": "none", "start_pool": f"{NS}:{name}", "size": 1,
        "start_height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": -48}, "max_inclusive": {"absolute": -8}},
        "max_distance_from_center": 80, "use_expansion_hack": False})

dwarves = [(26, 7), (15, 8), (38, 8), (23, 26), (34, 9), (12, 9), (29, 17), (8, 17)]
for kind in ('iron', 'diamond', 'emerald'):
    village(f'dwarf_village_{kind}', V['build'](kind, True), 'dwarf', dwarves, None)
village('kobold_village', kobold_village(), 'kobold', [(23, 6), (29, 8), (15, 4), (25, 18), (40, 11), (12, 6), (34, 14), (10, 20), (44, 26)], None)

def placement(salt):
    return {"type": "minecraft:random_spread", "spacing": 32, "separation": 10, "salt": salt}
write(f'{D}/worldgen/structure_set/dwarf_villages.json', {"structures": [{"structure": f"{NS}:dwarf_village_{k}", "weight": w} for k, w in (('iron', 18), ('diamond', 1), ('emerald', 1))], "placement": placement(84127365)})
write(f'{D}/worldgen/structure_set/kobold_villages.json', {"structures": [{"structure": f"{NS}:kobold_village", "weight": 1}], "placement": placement(51973021)})
shutil.rmtree(TMP)
