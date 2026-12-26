# Kobolds & Dwarves

Мод для Minecraft 1.20.1 (Fabric): дворфы и кобольды, пещерные деревни, война и механизмы.

## Установка
1. Поставь [Fabric Loader](https://fabricmc.net/use/) для 1.20.1.
2. Положи в папку `mods`: [Fabric API](https://modrinth.com/mod/fabric-api), [GeckoLib 4](https://modrinth.com/mod/geckolib) и jar из [Releases](../../releases/latest).

## Что внутри
- Дворфы: торгуют, машут при встрече, рубят топором и стреляют из мушкета.
- Кобольды: шипят, бьют кинжалом, стреляют из пращи, нападают на игроков и дворфов.
- Набеги кобольдов на дворфов рядом с игроком.
- Вращающиеся шестерни (ПКМ пустой рукой меняет размер).
- Подземные деревни: дворфы на железной (90%), алмазной (5%) и изумрудной (5%) жилах, деревни кобольдов.

`/locate structure kobolds_dwarves:dwarf_village_iron` (или `_diamond`, `_emerald`, `kobold_village`).

## Ресурсы
Модели и постройки генерируются скриптом `python3 tools/make_resources.py`.
