"""Furniture variant 02. World coordinates and dimensions in millimetres."""

import hashlib
import json
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "kv26_replanning_02"
sys.path.insert(0, str(BASE))
import variant as v

TARGET = HERE / "kv26_furnished_02.pln"
K, H, O, B, C, W, A = "26-33", "26-32", "26-34", "26-35", "36", "37", "38"


def sources():
    for file, sha in json.loads((HERE / "sources.json").read_text()).items():
        assert hashlib.sha256((HERE.parent / file).read_bytes()).hexdigest() == sha, file


old = json.loads((HERE.parent / "kv26_furnished/furniture.json").read_text())
prev = {o["id"]: o for o in old["items"]}
palette = {h: k for k, h in old["palette"].items()}
items = {}


def new(key, title, room):
    items[key] = {"name": title, "room": room, "parts": []}
    return items[key]["parts"]


def add(parts, x, y, z, w, d, h, mat="cream", form="box"):
    parts.append({"q": [round(k, 2) for k in (x, y, z, w, d, h)], "mat": mat, "form": form})


def take(key, x=None, y=None, w=None, d=None, sz=1, name=None):
    a = prev[key]
    o = new(key, name or a["name"], a["room"])
    sx = w / (a["w"] * 1000) if w else 1
    sy = d / (a["d"] * 1000) if d else 1
    for p in a["parts"]:
        mat = palette.get(p["color"], "white")
        if "mirror" in key and mat == "metal":
            mat = "mirror"
        if key in ("office-tv", "tv", "bedroom-monitor", "office-monitor") and mat == "blue":
            mat = "screen"
        add(
            o,
            (a["x"] * 1000 if x is None else x) + p["x"] * sx * 1000,
            (a["y"] * 1000 if y is None else y) + p["y"] * sy * 1000,
            p["z"] * 1000 * sz,
            p["w"] * sx * 1000,
            p["d"] * sy * 1000,
            p["h"] * sz * 1000,
            mat,
            p["shape"],
        )
    return o


# Dining and media. Island-free route through the kitchen.
take("sofa", 7255, 1650)
take("tv", 7400, 344)
take("media", 7405, 339)
take("dining", 8800, 780)
for i, key in enumerate(("dining-chair-north", "dining-chair-south")):
    take(key, 8985, 900 + 770 * i)
take("kitchen-pendant", 8945, 1350)
take("cat-food", 7290, 895)
s = take("tv-niche-library", 7250, 8, w=270, d=300, name="Открытая дубовая секция 270 мм")
# Full-width console moves out of the narrowed recess.
s[:] = [p for p in s if not 350 <= p["q"][2] <= 400]
s = new("ps5", "Приставка на тумбе под ТВ", K)
add(s, 7490, 370, 335, 360, 245, 78, "white", "rounded")
add(s, 7490, 370, 365, 360, 246, 12, "dark")
# Confirmed position. Equipment and meter are reference volumes only.
s = new("boiler", "Innovita 28 · габарит по аналогу, низ условный", K)
add(s, 10640, 0, 1510, 400, 335, 740, "white", "rounded")
add(s, 10722, 335, 1575, 236, 7, 73, "stone", "rounded")
add(s, 10807, 342, 1590, 66, 3, 38, "dark")
for x in (10742, 10911):
    add(s, x, 342, 1596, 24, 4, 24, "metal", "frontRound")
s = new("meter", "Счётчик у котла · ориентировочно", K)
add(s, 10960, 380, 1840, 170, 190, 255, "metal", "rounded")
add(s, 10945, 411, 1970, 15, 120, 55, "dark")
# 620 mm top with real cutouts and inset sink. Kitchen faces west.
s = new("worktop", "Столешница 2700 × 620, верх 900", K)
for y, end in [(950, 1390), (1810, 2770), (3330, 3650)]:
    add(s, 10510, y, 868, 620, end - y, 32, "stone")
for y, dy, left, right in [(1390, 420, 10605, 10995), (2770, 560, 10565, 11075)]:
    add(s, 10510, y, 868, left - 10510, dy, 32, "stone")
    add(s, right, y, 868, 11130 - right, dy, 32, "stone")
for k, title, y, span in [
    ("prep-window", "Ящики у окна", 950, 400),
    ("sink", "Тумба мойки", 1350, 500),
    ("dishwasher", "Встраиваемая ПММ", 2150, 600),
    ("prep", "Рабочие ящики", 1850, 300),
    ("oven", "Индукция и духовой шкаф", 2750, 600),
    ("landing", "Выдвижная секция", 3350, 300),
]:
    s = new(k, title, K)
    add(s, 10600, y, 0, 500, span, 100, "dark")
    add(s, 10550, y, 100, 560, span, 768, "sage")
    for z, h in (
        [(103, 293), (400, 270), (674, 191)] if k in ["prep-window", "prep"] else [(103, 762)]
    ):
        add(s, 10530, y + 2, z, 20, span - 4, h, "sage" if k != "oven" else "dark")
        add(s, 10528, y + 18, z + h - 22, 3, span - 36, 11, "dark")
    if k == "sink":
        add(s, 10605, 1390, 868, 390, 420, 33, "metal", "rounded")
        add(s, 10623, 1406, 901, 354, 388, 3, "dark", "rounded")
        add(s, 11037, 1588, 900, 30, 30, 275, "metal", "round")
        add(s, 10880, 1588, 1150, 180, 30, 25, "metal")
        add(s, 10880, 1588, 1110, 30, 30, 40, "metal", "round")
    if k == "oven":
        add(s, 10522, 2800, 250, 8, 500, 410, "screen")
        add(s, 10498, 2840, 675, 32, 420, 22, "metal")
        add(s, 10565, 2770, 868, 510, 560, 38, "dark")
        for x in (10600, 10840):
            for yy in (2810, 3070):
                add(s, x, yy, 906, 192, 192, 2, "iron", "round")
    if y >= 1350:
        s = new("upper-" + k, "Вытяжка в шкафу" if k == "oven" else "Верхний шкаф", K)
        bottom = 1600 if k == "oven" else 1500
        add(s, 10798, y, bottom, 330, span, 2600 - bottom)
        for z, h in [(bottom, 2195 - bottom), (2200, 396)]:
            add(s, 10778, y + 2, z, 20, span - 4, h)
        add(s, 10828, y + 6, bottom - 5, 16, span - 12, 5, "white")
        if k == "oven":
            add(s, 10790, y + 4, bottom - 42, 330, span - 8, 36, "metal")
s = new("fridge", "Встроенный холодильник с антресолью", K)
add(s, 10570, 3650, 0, 560, 600, 2600)
for z, h in [(100, 650), (755, 1290), (2050, 547)]:
    add(s, 10550, 3652, z, 20, 596, h)
add(s, 10550, 4250, 0, 580, 40, 2600)
# Entry. Shallow library is offset from the bathroom swing.
take("hall-niche", 9090, 5810, w=716, name="Шкаф с 4 дверями в нише 750 × 2050")
take("mirror-hall")
take("hall-shoes", 10850, 6340, sz=460 / 810, name="Обувница и сиденье 460 мм")
take("hall-coats", 10910, 6340)
take("hall-bench", 8015, 4370, d=215, name="Открытые полки в прихожей, низ")
take("hall-niche-library", 8015, 4370, d=215)
take("cat-water", 8600, 5525)
take("laundry", 3295, 5940)
take("laundry-tower", 3955, 5940, w=690, name="Хозяйственный шкаф 690 мм")
# Office
take("office-desk", 5130, 120, w=700, name="Рабочий стол 1400 × 700")
take("office-chair", 5890, 515)
for key in ["office-monitor", "office-lamp", "office-plant", "office-shelf"]:
    take(key, y=prev[key]["y"] * 1000 + 110)
for key in ["office-media", "office-tv", "office-console", "office-bookcase"]:
    take(key)
take("office-pouf", 6420, 2430)
# Bedroom
for key in (
    "bed",
    "bedroom-art",
    "bedside",
    "vanity",
    "vanity-chair",
    "vanity-mirror",
    "vanity-tower",
    "cat-scratcher",
):
    take(key)
take("bedroom-wardrobe", 10, 3890, d=585, name="Шкаф 2750 мм, раздвижные фасады")
take("bedroom-desk", 630, 20, d=680, name="Стол у окна 1450 × 680")
take("bedroom-monitor", 1080, 230)
take("bedroom-lamp", 720, 180)
take("bedroom-chair", 1080, 810)
take("vanity-lamp", 4390, 830)
# Wet rooms
take("bath", 8170, 5965)
take("bath-vanity", 6365, 5970, d=1430, name="Подвесная тумба с раковиной 1430 × 470")
take("bath-mirror", 6365, 5970)
take("bath-niche-storage", 7765, 7580, w=1160, name="Шкаф и полки в нише 1160 × 240")
take("toilet", 5440, 6725)
s = take("wc-basin", 5125, 6110)
for p in s:
    p["q"][0] = 5355 - (p["q"][0] - 5125) - p["q"][3]
s = take("cat-litter")
for p in s:
    x, y, z, w, d, h = p["q"]
    p["q"] = [5130 + y - 6290, 6080 + x - 5140, z, d, w, h]
# General lighting under the existing slab
for key in prev:
    if key.startswith("linear-"):
        take(key)


def rect(q):
    x, y, _z, w, d, _h = q
    return box(x, y, x + w, y + d)


def validate():
    sources()
    rooms = {k: Polygon(r) for k, r in v.rooms.items()}
    solids = []
    objs = {}
    issues = []
    for key, item in items.items():
        parts = item["parts"]
        assert parts
        objs[key] = unary_union([rect(p["q"]) for p in parts])
        diff = objs[key].difference(rooms[item["room"]].buffer(0.1))
        if diff.area > 1:
            issues.append((key, "outside", diff.bounds))
        for p in parts:
            x, y, z, w, d, h = p["q"]
            assert min(w, d, h) > 0 and z >= 0 and z + h <= 2600.01, (key, p)
            for other, (a, b, c, u, t, r) in solids:
                if (
                    other != key
                    and min(
                        min(x + w, a + u) - max(x, a),
                        min(y + d, b + t) - max(y, b),
                        min(z + h, c + r) - max(z, c),
                    )
                    > 0.2
                ):
                    issues.append((key, other, "collision", p["q"], [a, b, c, u, t, r]))
            solids.append((key, p["q"]))
    swings = {
        "Д7": (6920, 4280, -800, -800),
        "Д6": (4180, 0, -1110, 1110),
        "Д5": (4380, 4510, -995, -995),
        "Д3": (7730, 5785, -820, -820),
        "Д2": (5360, 5785, 700, -700),
    }
    for label, (x, y, dx, dy) in swings.items():
        sector = Point(x, y).buffer(abs(dx), quad_segs=60).intersection(box(x, y, x + dx, y + dy))
        for k, q in solids:
            if q[2] < v.openings[label][3] and rect(q).intersection(sector).area > 0.05:
                issues.append((label, k, "door swing"))
    zones = {
        "aisle": (9350, 950, 10510, 2700),
        "entry": (9165, 3660, 10550, 4365),
        "hall": (9840, 6200, 10840, 7540),
        "bedroom": (3310, 3210, 4340, 4500),
        "office": (5860, 3180, 7050, 4280),
        "boiler-front": (10610, 350, 10940, 945),
    }
    for label, coords in zones.items():
        for k, q in solids:
            if q[2] < 2050 and box(*coords).intersection(rect(q)).area > 0.01:
                issues.append((label, k, "clearance"))
    if issues:
        for issue in issues[:20]:
            print(issue)
        raise ValueError(len(issues))
    assert abs(objs["dining"].distance(objs["worktop"]) - 1160) < 0.1
    assert abs(objs["worktop"].area - ((620 * 2700) - (390 * 420) - (510 * 560))) < 0.1
    out = {
        "items": len(items),
        "parts": len(solids),
        "no_inter_item_collisions": True,
        "swings_checked": list(swings),
        "clear_rectangles_mm": zones,
        "table_to_worktop_mm": 1160,
    }
    print(out)
    return out


if __name__ == "__main__":
    validate()
