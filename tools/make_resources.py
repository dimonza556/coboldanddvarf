"""Builds src/main/resources from the model and structure generators. Run: python3 tools/make_resources.py"""
import os, sys, json, math, random, shutil, gzip, struct, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); RES = f'{ROOT}/src/main/resources'
sys.path.insert(0, HERE)
from PIL import Image
NS = 'kobolds_dwarves'; A = f'{RES}/assets/{NS}'; D = f'{RES}/data/{NS}'
TMP = tempfile.mkdtemp()
sys.path.insert(0, HERE)
import kobold_caves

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
        if not k.endswith(('.idle', '.walk', '.sit', '.dance')): v['loop'] = False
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

# ---- drill: model, texture, item ----
def drill_assets():
    iron, brass, dark = [0, 0], [0, 48], [0, 80]
    def cube(x, y, z, w, h, d, uv, **kw): return dict(origin=[x, y, z], size=[w, h, d], uv=uv, **kw)
    body = [cube(-9, 4, -7, 18, 6, 18, iron), cube(-10, 9, -8, 20, 2, 3, brass), cube(-10, 9, 9, 20, 2, 3, brass),
            cube(-9, 10, -5, 2, 6, 14, iron), cube(7, 10, -5, 2, 6, 14, iron), cube(-7, 10, 7, 14, 10, 2, brass),
            cube(-6, 10, -1, 12, 2, 8, dark), cube(4, 12, 9, 3, 10, 3, dark), cube(3, 22, 8, 5, 2, 5, brass),
            cube(-8, 11, -7, 4, 4, 2, brass), cube(4, 11, -7, 4, 4, 2, brass)]
    for x in (-13, 9):
        body.append(cube(x, 0, -10, 4, 6, 22, dark))
        body += [cube(x - .5, 1, z, 5, 4, 4, brass) for z in (-9, -1, 7)]
    bit = [cube(-8, 1, -10, 16, 16, 3, brass)]
    for i, size in enumerate((14, 12, 10, 8, 6, 4, 2)):
        bit.append(cube(-size / 2, 9 - size / 2, -13 - i * 3, size, size, 3, iron if i < 6 else brass, pivot=[0, 9, 0], rotation=[0, 0, i * 22.5]))
    write(f'{A}/geo/entity/dwarf_drill.geo.json', {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": "geometry.dwarf_drill", "texture_width": 128, "texture_height": 128,
                        "visible_bounds_width": 5, "visible_bounds_height": 4, "visible_bounds_offset": [0, 1, 0]},
        "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": body}, {"name": "bit", "parent": "body", "pivot": [0, 9, 0], "cubes": bit}]}]})
    write(f'{A}/animations/entity/dwarf_drill.animation.json', {"format_version": "1.8.0", "animations": {"animation.dwarf_drill.drill": {
        "loop": True, "animation_length": 0.5, "bones": {"bit": {"rotation": {"0.0": [0, 0, 0], "0.5": [0, 0, 360]}}}}}})
    r = random.Random(12); img = Image.new('RGBA', (128, 128))
    for y in range(128):
        for x in range(128):
            c = (152, 154, 162) if y < 48 else (196, 150, 62) if y < 80 else (56, 52, 56)
            k = .9 + r.random() * .16 + (.2 if y % 6 == 0 else 0) - (.22 if y % 6 == 5 or x % 12 == 11 else 0)
            if x % 6 == 2 and y % 6 == 2: k += .35   # rivets
            img.putpixel((x, y), tuple(min(255, int(v * k)) for v in c) + (255,))
    os.makedirs(f'{A}/textures/entity', exist_ok=True)
    img.save(f'{A}/textures/entity/dwarf_drill.png')
    glow = Image.new('RGBA', (128, 128)); glow.putpixel((2, 50), (255, 214, 120, 255))   # GeckoLib crashes on an empty mask
    glow.save(f'{A}/textures/entity/dwarf_drill_eyes.png')
    icon = Image.new('RGBA', (16, 16))
    for x in range(1, 10):
        h = (x + 1) // 2
        for y in range(8 - h, 8 + h): icon.putpixel((x, y), (200, 200, 208, 255) if (x + y) % 3 else (110, 112, 122, 255))
    for x in range(9, 15):
        for y in range(4, 12): icon.putpixel((x, y), (196, 150, 62, 255))
        for y in (12, 13): icon.putpixel((x, y), (56, 52, 56, 255))
    icon.save(f'{A}/textures/item/dwarf_drill.png')
    write(f'{A}/models/item/dwarf_drill.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/dwarf_drill"}})
    write(f'{D}/recipes/dwarf_drill.json', {"type": "minecraft:crafting_shaped", "pattern": [" I ", "IGI", "BMB"],
        "key": {"I": {"item": "minecraft:iron_ingot"}, "G": {"item": f"{NS}:copper_gear"}, "B": {"item": "minecraft:iron_block"}, "M": {"item": "minecraft:minecart"}},
        "result": {"item": f"{NS}:dwarf_drill"}})
    write(f'{D}/tags/worldgen/structure/kobold_villages.json', {"replace": False, "values": [f"{NS}:kobold_village"]})
drill_assets()
for lang, extra in (('ru_ru', ('Дворфийский бур', 'Дворфийский бур', 'Кобольды там: X %s, Z %s', 'Впереди лава, бур остановлен')),
                    ('en_us', ('Dwarven Drill', 'Dwarven Drill', 'Kobolds are at X %s, Z %s', 'Lava ahead, drill stopped'))):
    p = f'{A}/lang/{lang}.json'; t = json.load(open(p))
    t.update(zip((f'entity.{NS}.dwarf_drill', f'item.{NS}.dwarf_drill', f'message.{NS}.drill_target', f'message.{NS}.drill_lava'), extra))
    write(p, t)

# ---- blunderbuss item: 3D model built like the dwarf's gun ----
def gun_model():
    parts = [('gold', -10, 5, -6, 3, 3, 8), ('iron', -9.5, 5.5, -11, 2, 2, 5), ('gold', -10.5, 4.5, -14, 4, 4, 3),
             ('hole', -9.5, 5.5, -14.1, 2, 2, 1), ('iron', -9, 8, -4, 1, 2, 2), ('wood', -9.5, 3, -1, 2, 3, 2), ('wood', -10, 5, 2, 3, 3, 3)]
    elements = []
    for mat, x, y, z, w, h, d in parts:
        a = [round(x + 16.5, 2), round(y + 1.5, 2), round(z + 12.5, 2)]
        elements.append({"from": a, "to": [round(a[0] + w, 2), round(a[1] + h, 2), round(a[2] + d, 2)],
                         "faces": {f: {"texture": f"#{mat}"} for f in ('north', 'south', 'east', 'west', 'up', 'down')}})
    hand = {"rotation": [0, 0, 0], "translation": [0, 2.5, 0], "scale": [0.8, 0.8, 0.8]}
    first = {"rotation": [0, 0, 0], "translation": [1, 3, 0], "scale": [0.7, 0.7, 0.7]}
    write(f'{A}/models/item/dwarf_blunderbuss.json', {"textures": {"gold": "minecraft:block/gold_block", "iron": "minecraft:block/iron_block",
        "wood": "minecraft:block/spruce_planks", "hole": "minecraft:block/coal_block", "particle": "minecraft:block/gold_block"},
        "gui_light": "front", "elements": elements, "display": {
            "thirdperson_righthand": hand, "thirdperson_lefthand": hand, "firstperson_righthand": first, "firstperson_lefthand": first,
            "gui": {"rotation": [20, 90, 0], "translation": [0, 0, 0], "scale": [0.85, 0.85, 0.85]},
            "fixed": {"rotation": [0, 90, 0], "scale": [1.1, 1.1, 1.1]},
            "ground": {"translation": [0, 3, 0], "scale": [0.6, 0.6, 0.6]}}})
gun_model()
for lang, name in (('ru_ru', 'Дворфийский мушкетон'), ('en_us', 'Dwarven Blunderbuss')):
    p = f'{A}/lang/{lang}.json'; t = json.load(open(p)); t[f'item.{NS}.dwarf_blunderbuss'] = name; write(p, t)

# ---- tritons ----
import newts
newts.OUT = A
for who, make in (('guard', newts.guard), ('shaman', newts.shaman), ('hunter', newts.hunter), ('angler', newts.angler)):
    m = make(); an = newts.anims(m, who); m.name = f'triton_{who}'
    newts.export(m, an)
    p = f'{A}/animations/entity/triton_{who}.animation.json'; js = json.load(open(p))
    js['animations'][f'animation.triton_{who}.attack']['loop'] = False
    write(p, js)
    write(f'{A}/models/item/triton_{who}_spawn_egg.json', {"parent": "minecraft:item/template_spawn_egg"})
    write(f'{D}/loot_tables/entities/triton_{who}.json', {"type": "minecraft:entity", "pools": [drop("minecraft:prismarine_shard", 0, 3), drop("minecraft:cod", 0, 2)]})
TRITON_NAMES = dict(ru_ru=('Тритон-страж', 'Аксолотль-шаман', 'Тритон-охотник', 'Удильщик'),
                    en_us=('Triton Guard', 'Axolotl Shaman', 'Triton Hunter', 'Angler'))
for lang, names in TRITON_NAMES.items():
    p = f'{A}/lang/{lang}.json'; t = json.load(open(p))
    for who, name in zip(('guard', 'shaman', 'hunter', 'angler'), names):
        t[f'entity.{NS}.triton_{who}'] = name
        t[f'item.{NS}.triton_{who}_spawn_egg'] = ('Яйцо призыва: ' if lang == 'ru_ru' else 'Spawn Egg: ') + name
    write(p, t)

# ---- chest loot: useful, not a treasury ----
def item(name, weight, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": name if ':' in name else 'minecraft:' + name, "weight": weight}
    if hi > 1: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    return e
def chest(name, rolls, entries, rare):
    write(f'{D}/loot_tables/chests/{name}.json', {"type": "minecraft:chest", "pools": [
        {"rolls": {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]}, "entries": entries},
        {"rolls": 1, "entries": rare + [{"type": "minecraft:empty", "weight": 80}]}]})
chest('dwarf', (3, 6), [item('iron_ingot', 10, 1, 5), item('coal', 10, 2, 8), item('bread', 10, 1, 4), item('torch', 8, 4, 12), item('cooked_beef', 6, 1, 3),
    item('gold_ingot', 5, 1, 3), item('iron_pickaxe', 3), item('emerald', 3, 1, 3), item('rail', 4, 4, 10)],
    [item('diamond', 12, 1, 2), item('golden_apple', 5), item('iron_chestplate', 3)])
chest('kobold', (3, 6), [item('redstone', 10, 2, 7), item('gold_nugget', 10, 3, 9), item('string', 8, 1, 4), item('arrow', 8, 3, 10), item('amethyst_shard', 7, 1, 5),
    item('glowstone_dust', 6, 2, 6), item('gold_ingot', 5, 1, 3), item('iron_ingot', 5, 1, 3), item('gunpowder', 4, 1, 4)],
    [item('diamond', 10, 1, 2), item('ender_pearl', 6), item('golden_sword', 4)])
chest('triton_ruins', (3, 6), [item('prismarine_shard', 14, 3, 12), item('prismarine_crystals', 7, 1, 5), item('cod', 8, 1, 5), item('kelp', 7, 2, 8),
    item('gold_nugget', 6, 2, 8), item('ink_sac', 5, 1, 3), item('iron_ingot', 4, 1, 3), item('emerald', 3, 1, 2)],
    [item('nautilus_shell', 10), item(f'{NS}:air_cylinder', 6), item('diamond', 5), item('heart_of_the_sea', 1)])
chest('triton_grotto', (3, 6), [item('prismarine_shard', 14, 4, 14), item('prismarine_crystals', 7, 1, 5), item('cooked_cod', 9, 2, 5), item('cooked_salmon', 7, 1, 4),
    item('sea_pickle', 6, 1, 4), item('glow_ink_sac', 5, 1, 3), item('emerald', 4, 1, 3), item('gold_ingot', 4, 1, 3), item('fishing_rod', 3)],
    [item(f'{NS}:air_cylinder', 10), item('nautilus_shell', 8), item('diamond', 6, 1, 2)])

# ---- diving gear: icons, the worn model's texture, names ----
def paint(path, size, rects):
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    for x0, y0, x1, y1, colour in rects:
        for x in range(x0, x1):
            for y in range(y0, y1):
                k = ((x * 7 + y * 13) % 5 - 2) * 4
                im.putpixel((x, y), tuple(max(0, min(255, c + k)) for c in colour) + (255,))
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)
BRASS, DARK, GLASS, SHINE, STEEL, RUBBER = (201, 154, 60), (110, 80, 34), (70, 190, 220), (210, 248, 255), (130, 150, 165), (38, 40, 44)
paint(f'{A}/textures/armor/diving.png', (64, 64), [
    (0, 0, 12, 5, BRASS), (1, 1, 5, 4, GLASS), (2, 1, 3, 2, SHINE), (6, 1, 10, 4, GLASS), (12, 0, 20, 4, DARK), (0, 8, 40, 20, RUBBER),
    (0, 24, 12, 36, STEEL), (0, 27, 12, 28, BRASS), (0, 33, 12, 34, BRASS), (3, 24, 4, 36, SHINE), (16, 24, 24, 28, BRASS), (24, 24, 40, 28, RUBBER), (40, 0, 64, 10, RUBBER)])
paint(f'{A}/textures/item/diving_goggles.png', (16, 16), [(0, 7, 16, 9, RUBBER), (1, 4, 8, 12, BRASS), (8, 4, 15, 12, BRASS), (2, 5, 7, 11, GLASS), (9, 5, 14, 11, GLASS),
    (3, 6, 5, 7, SHINE), (10, 6, 12, 7, SHINE)])
paint(f'{A}/textures/item/scuba_tank.png', (16, 16), [(3, 3, 7, 15, STEEL), (9, 3, 13, 15, STEEL), (4, 4, 5, 14, SHINE), (10, 4, 11, 14, SHINE), (4, 1, 6, 3, BRASS), (10, 1, 12, 3, BRASS),
    (5, 0, 11, 1, RUBBER), (2, 6, 14, 8, RUBBER), (2, 11, 14, 13, RUBBER)])
paint(f'{A}/textures/item/air_cylinder.png', (16, 16), [(5, 4, 11, 15, (52, 170, 200)), (6, 5, 7, 14, SHINE), (6, 2, 10, 4, BRASS), (7, 0, 9, 2, STEEL), (5, 8, 11, 10, BRASS)])
DIVING = {'ru_ru': ('Водолазные очки', 'Акваланг', 'Баллон с воздухом', 'Воздух: %s', 'Баллоны и так полные', 'Сначала надень акваланг', 'Акваланг заправлен: %s', 'Воздух кончился! Нужен новый баллон', 'Воздуха осталось: %s'),
          'en_us': ('Diving Goggles', 'Scuba Tanks', 'Air Cylinder', 'Air: %s', 'The tanks are already full', 'Put the scuba tanks on first', 'Tanks refilled: %s', 'Out of air! You need a new cylinder', 'Air left: %s')}
KEYS = [f'item.{NS}.diving_goggles', f'item.{NS}.scuba_tank', f'item.{NS}.air_cylinder', f'tooltip.{NS}.air'] + [f'message.{NS}.{k}' for k in ('tanks_full', 'wear_tanks', 'refilled', 'tanks_empty', 'air_left')]
for n in ('diving_goggles', 'scuba_tank', 'air_cylinder'):
    write(f'{A}/models/item/{n}.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{n}"}})
for lang, names in DIVING.items():
    p = f'{A}/lang/{lang}.json'; t = json.load(open(p)); t.update(dict(zip(KEYS, names))); write(p, t)

# ---- clockwork dog, lines, tunes ----
g = {'__name__': 'gen'}; exec(compile(src.replace("export(dwarf(),dwarf_anims()); export(kobold(),kobold_anims())\n", "export(mech_dog(),mech_dog_anims())\n"), 'gen', 'exec'), g)
write(f'{A}/models/item/mech_dog_spawn_egg.json', {"parent": "minecraft:item/template_spawn_egg"})
write(f'{D}/loot_tables/entities/mech_dog.json', {"type": "minecraft:entity", "pools": [drop("minecraft:iron_ingot", 0, 2)]})
import speech, music
for lang, table in (('ru_ru', speech.RU), ('en_us', speech.EN)):
    p = f'{A}/lang/{lang}.json'; t = json.load(open(p)); t.update(speech.EXTRA[lang])
    for group, lines in table.items():
        for i, line in enumerate(lines): t[f'speech.{NS}.{group}.{i}'] = line
    write(p, t)
music.build(f'{A}/sounds')
write(f'{A}/sounds.json', {**{f'music.{n}': {"sounds": [{"name": f"{NS}:{n}", "stream": True}]} for n in ('tavern', 'reef')},
    'music.elves': {"sounds": [{"name": f"{NS}:elves", "stream": True}]},
    'entity.mouse.squeak': {"subtitle": f"subtitles.{NS}.mouse", "sounds": [f"{NS}:squeak1", f"{NS}:squeak2", f"{NS}:squeak3"]}})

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

def mob_entry(who, x, y, z, extra=None):
    nbt = {'PersistenceRequired': 1, **(extra or {})}
    if who.endswith('_child'):
        who = who[:-6]; nbt['Age'] = -1000000000
    if who == 'pet_fish':
        who = 'minecraft:tropical_fish'; nbt['Tags'] = ['kd_pet']
    if who == 'minecraft:tropical_fish':
        nbt['Variant'] = (65536, 117506305, 67108865, 918529, 16778497)[(x + z) % 5]
    if who == 'dwarf_drill': nbt['FromVillage'] = 1
    nbt['id'] = who if ':' in who else f'{NS}:{who}'
    return {'pos': [x + .5, float(y), z + .5], 'blockPos': [x, y, z], 'nbt': nbt}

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
    elif not getattr(s, 'no_air', False): blocks += [{'pos': [x, y, z], 'state': state('air', {})} for x in range(size[0]) for y in range(size[1]) for z in range(size[2]) if (x, y, z) not in s.v]
    for b in blocks:
        table = getattr(s, 'loot', {}).get(tuple(b['pos']))
        if table: b['nbt'] = {'id': 'minecraft:' + s.v[tuple(b['pos'])][0], 'LootTable': f'{NS}:chests/{table}'}
    ents = [mob_entry(*m) for m in mobs]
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

LOOT_WET = ('water',)
def add_loot(s, table, count, seed=5):
    """give some barrels and chests of a building loot, putting out more chests where there are too few"""
    rnd = random.Random(seed); s.loot = {}
    def apart(p): return all(math.dist(p, q) > 7 for q in s.loot)
    have = sorted(p for p, (b, _) in s.v.items() if b in ('barrel', 'chest')); rnd.shuffle(have)
    for p in have:
        if len(s.loot) < (count + 1) // 2 and apart(p): s.loot[p] = table
    wet = any(b == 'water' for b, _ in s.v.values())
    def free(p): return s.v.get(p, ('water' if wet else 'air',))[0] == ('water' if wet else 'air')
    def solid(p): return s.v.get(p, ('air',))[0].endswith(('planks', 'bricks', 'stone', 'deepslate', 'tuff', 'andesite', 'sand', 'gravel', 'prismarine', 'wood', 'tiles', 'terracotta', 'blackstone', 'basalt'))
    xs, ys, zs = (max(p[i] for p in s.v) for i in range(3))
    spots = []
    for (x, y, z) in sorted(s.v):
        p = (x, y + 1, z)
        if not (4 < x < xs - 4 and 4 < z < zs - 4 and y + 1 < ys - 3 and solid((x, y, z)) and free(p) and free((x, y + 2, z))): continue
        near = [(x + 1, y + 1, z), (x - 1, y + 1, z), (x, y + 1, z + 1), (x, y + 1, z - 1)]
        roofed = any(not free((x, y + k, z)) for k in range(3, 14))
        if roofed and any(solid(q) for q in near) and sum(free(q) for q in near) >= 2: spots.append(p)
    rnd.shuffle(spots)
    for p in spots:
        if len(s.loot) >= count: break
        if apart(p):
            s.v[p] = ('chest', {'facing': rnd.choice(('north', 'south', 'east', 'west')), **({'waterlogged': 'true'} if wet else {})})
            s.loot[p] = table
    print('  loot', table, len(s.loot))

def village(name, s, mobs):
    mech(s)
    if name.startswith('dwarf'): add_loot(s, 'dwarf', 8)
    else: add_loot(s, 'kobold', 7)
    print(name, save(s, f'{D}/structures/{name}.nbt', mobs), 'mobs', len(mobs))
    write(f'{D}/worldgen/structure/{name}.json', {"type": f"{NS}:buried", "biomes": "#minecraft:is_overworld", "step": "top_layer_modification",
        "spawn_overrides": {}, "terrain_adaptation": "none", "template": f"{NS}:{name}"})
    if os.path.exists(f'{D}/worldgen/template_pool/{name}.json'): os.remove(f'{D}/worldgen/template_pool/{name}.json')

def seal(s):
    """nothing of the world may look into the open air of a village: every neighbour of an air cell is defined"""
    added = 0
    for x, y, z in list(s.inside):
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if min(q) >= 0 and q not in s.v and q not in s.inside: s.v[q] = ('deepslate', {}); added += 1
    print('  sealed', added)

TUNNEL = 16
def add_tunnels(village):
    """shift the village and lead three mine tunnels out of it: front, left and right"""
    s = st.S(); d = V['DEPTH']; r = random.Random(31); T = TUNNEL
    for (x, y, z), v in village.v.items(): s.v[x + T, y, z + T] = v
    s.inside = {(x + T, y, z + T) for x, y, z in village.inside}
    rock = lambda: r.choices(('stone', 'andesite', 'cobblestone'), (7, 2, 1))[0]
    def tunnel(cell, start, end):
        """cell(step, across) -> (x, z); step grows outwards"""
        for i in range(start, end + 1):
            for a in range(-2, 3):
                x, z = cell(i, a)
                for y in range(d, d + 6):
                    p = (x, y, z); wall = abs(a) == 2 or y in (d, d + 5)
                    if wall:
                        if p not in s.v and p not in s.inside: s.v[p] = (rock(), {})
                    else:
                        s.v.pop(p, None); s.inside.add(p)
            x, z = cell(i, 0)
            s.v[x, d, z] = ('cobblestone' if r.random() < .25 else 'stone_bricks', {})
            s.inside.discard((x, d, z))
            if i % 5 == 2:                                  # timber support with a lamp
                for a in (-1, 1):
                    for y in range(d + 1, d + 4):
                        q = cell(i, a); p = (q[0], y, q[1]); s.v[p] = ('spruce_fence', {}); s.inside.discard(p)
                for a in (-1, 0, 1):
                    q = cell(i, a); p = (q[0], d + 4, q[1]); s.v[p] = ('dark_oak_planks', {}); s.inside.discard(p)
                q = cell(i, 0); p = (q[0], d + 3, q[1]); s.v[p] = ('lantern', {'hanging': 'true'}); s.inside.discard(p)
    W = V['W']
    tunnel(lambda i, a: (26 + T + a, T + 2 - i), 0, T + 2)          # front
    tunnel(lambda i, a: (T + 12 - i, T + 8 + a), 0, T + 12)         # left
    tunnel(lambda i, a: (T + W - 12 + i, T + 8 + a), 0, T + 12)     # right
    st.connect(s)
    return s

dwarves = [(26, 7), (15, 8), (38, 8), (23, 26), (34, 9), (12, 9), (29, 17), (8, 17)]
for kind in ('iron', 'diamond', 'emerald'):
    s = V['build'](kind, True); mech(s)
    s = add_tunnels(s)
    mobs = stand(s, 'dwarf', [(x + TUNNEL, z + TUNNEL) for x, z in dwarves], V['DEPTH'] + 1)
    mobs += stand(s, 'dwarf_child', [(x + TUNNEL, z + TUNNEL) for x, z in ((22, 9), (31, 16), (14, 22))], V['DEPTH'] + 1)
    mobs += stand(s, 'mech_dog', [(TUNNEL + 24, TUNNEL + 12), (TUNNEL + 13, TUNNEL + 23)], V['DEPTH'] + 1)
    # a drill waits in a side tunnel; it removes itself if no kobolds live nearby
    mobs += [('dwarf_drill', 6, V['DEPTH'] + 1, TUNNEL + 8), ('dwarf_drill', TUNNEL * 2 + V['W'] - 6, V['DEPTH'] + 1, TUNNEL + 8)]
    seal(s)
    village(f'dwarf_village_{kind}', s, mobs)
caves = kobold_caves.build(); kobold_caves.check(caves)
seal(caves)
village('kobold_village', caves, caves.mobs)

import triton_sea
# type 1: ruins that stand on the sea floor (no air in the template, the sea stays around them)
ruins = triton_sea.ruins()
add_loot(ruins, 'triton_ruins', 6)
print('triton_ruins', save(ruins, f'{D}/structures/triton_ruins.nbt', ruins.mobs))
write(f'{D}/worldgen/template_pool/triton_ruins.json', {"fallback": "minecraft:empty", "elements": [{"weight": 1, "element": {
    "element_type": "minecraft:single_pool_element", "location": f"{NS}:triton_ruins", "processors": "minecraft:empty", "projection": "rigid"}}]})
write(f'{D}/worldgen/structure/triton_ruins.json', {"type": "minecraft:jigsaw", "biomes": "#minecraft:is_ocean", "step": "surface_structures",
    "spawn_overrides": {}, "terrain_adaptation": "none", "start_pool": f"{NS}:triton_ruins", "size": 1,
    "start_height": {"absolute": -2}, "project_start_to_heightmap": "OCEAN_FLOOR_WG", "max_distance_from_center": 80, "use_expansion_hack": False})
# type 2: the grotto behind a siphon; where it goes is decided in GrottoStructure.java
grotto = triton_sea.grotto(); triton_sea.check(grotto)
add_loot(grotto, 'triton_grotto', 8)
print('triton_grotto', save(grotto, f'{D}/structures/triton_grotto.nbt', grotto.mobs))
write(f'{D}/worldgen/structure/triton_grotto.json', {"type": f"{NS}:grotto", "biomes": "#minecraft:is_overworld", "step": "underground_structures",
    "spawn_overrides": {}, "terrain_adaptation": "none"})

def placement(salt):
    return {"type": "minecraft:random_spread", "spacing": 32, "separation": 10, "salt": salt}
write(f'{D}/worldgen/structure_set/dwarf_villages.json', {"structures": [{"structure": f"{NS}:dwarf_village_{k}", "weight": w} for k, w in (('iron', 18), ('diamond', 1), ('emerald', 1))], "placement": placement(84127365)})
write(f'{D}/worldgen/structure_set/kobold_villages.json', {"structures": [{"structure": f"{NS}:kobold_village", "weight": 1}], "placement": placement(51973021)})
write(f'{D}/worldgen/structure_set/triton_ruins.json', {"structures": [{"structure": f"{NS}:triton_ruins", "weight": 1}], "placement": {**placement(33017759), "spacing": 24, "separation": 8}})
write(f'{D}/worldgen/structure_set/triton_grottos.json', {"structures": [{"structure": f"{NS}:triton_grotto", "weight": 1}], "placement": {**placement(60221413), "spacing": 16, "separation": 6}})
exec(compile(open(f'{HERE}/hobbits.py').read(), 'hobbits', 'exec'))
exec(compile(open(f'{HERE}/elves.py').read(), 'elves', 'exec'))
import elf_village
elf_village.build(globals())
import shroom_village
shroom_village.build(globals())
shutil.rmtree(TMP)
