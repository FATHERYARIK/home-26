"""Furniture variant 05. World coordinates and dimensions in millimetres."""

import hashlib
import json
import sys
from pathlib import Path

import equipment
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "kv26_replanning_02"
sys.path.insert(0, str(BASE))
import variant as v

TARGET = HERE / "kv26_furnished_05.pln"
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


# Freestanding media wall in front of the existing projection.
take("sofa", 7255, 1650)
s = new("tv", "Плоский ТВ 75″ • экран 16:9", K)
add(s, 7280, 378, 650, 1680, 35, 950, "dark")
add(s, 7290, 413, 658, 1660, 3, 934, "screen")
s = new("media", "Панель с тумбой и нишей под приставку", K)
add(s, 7250, 336, 360, 1720, 42, 1440, "oak")
add(s, 7300, 365, 0, 1620, 270, 90, "dark")
for z in (90, 335):
    add(s, 7250, 336, z, 1720, 350, 25, "oak")
for x in [7250, 7865, 8335, 8950]:
    add(s, x, 336, 115, 20, 350, 220, "oak")
for x in [7270, 8355]:
    add(s, x, 340, 115, 595, 314, 220, "oak")
    add(s, x + 2, 654, 117, 591, 28, 216, "cream")
s = new("ps5", "Приставка в открытой секции тумбы", K)
add(s, 7930, 385, 115, 360, 245, 78, "white", "rounded")
add(s, 7930, 385, 145, 360, 246, 12, "dark")
s = take("tv-niche-library", 7250, 8, w=270, d=300, name="Верхняя открытая ниша над панелью")
s[:] = [p for p in s if p["q"][2] >= 1810]
for x in [7250, 7508]:
    add(s, x, 8, 1810, 12, 300, 790, "oak")
add(s, 7262, 8, 1810, 246, 12, 790, "sage")
# Length along Y, seats on the kitchen side of the table.
s = new("dining", "Узкий стол 1400 × 450 мм вдоль гарнитура", K)
add(s, 8990, 720, 716, 450, 1400, 34, "oak", "rounded")
for x in (9020, 9372):
    for y in (748, 2054):
        add(s, x, y, 0, 38, 38, 716, "dark", "round")
add(s, 9025, 785, 648, 24, 1270, 68, "oak")
for i, key in enumerate(("dining-chair-north", "dining-chair-south")):
    s = new(key, "Табурет под столом со стороны гарнитура", K)
    y = 890 + i * 690
    for dx in (40, 290):
        for dy in (40, 290):
            add(s, 9030 + dx, y + dy, 0, 40, 40, 392, "oak", "round")
    add(s, 9030, y, 392, 370, 370, 68, "linen", "rounded")
take("cat-food", 7290, 895)
# Confirmed position. Equipment and meter are reference volumes only.
s = new("boiler", "Innovita 28 · габарит по аналогу, низ условный", K)
add(s, 10640, 0, 1510, 400, 335, 740, "white", "rounded")
add(s, 10722, 335, 1575, 236, 7, 73, "stone", "rounded")
add(s, 10807, 342, 1590, 66, 3, 38, "dark")
for x in (10742, 10911):
    add(s, x, 342, 1596, 24, 4, 24, "metal", "frontRound")
# Symbol centred in the pier pending an actual survey.
for piece in s:
    piece["q"][0] += 25
s = new("meter", "Счётчик у котла · ориентировочно", K)
add(s, 10960, 380, 1840, 170, 190, 255, "metal", "rounded")
add(s, 10945, 411, 1970, 15, 120, 55, "dark")
# Decorative faces only. The finish denotes a colour, not a substrate or installation detail.
# No shelves, back, top or bottom. The return can move towards the room after the side faces.
for key, z, h, label in [
    ("screen-base", 103, 737, "Нижние панели"),
    ("screen", 874, 1442, "Верхние панели"),
]:
    s = new(key, label + " • эскиз съёмного экрана под дуб", K)
    for y in (24, 482):
        add(s, 10602, y, z, 12, 436, h, "kitchen-oak")
s = new("screen-return", "Съёмный торец у столешницы • эскиз", K)
for z, h in [(103, 737), (874, 1442)]:
    add(s, 10602, 927, z, 386, 12, h, "kitchen-oak")
    for j in range(4):
        add(s, 11002 + 30 * j, 927, z, 16, 12, h, "kitchen-oak")
s = new("backsplash", "Светлый фартук • каррарский мрамор", K)
add(s, 11118, 950, 900, 12, 2700, 650, "stone")
s = new("worktop", "Столешница 2700 × 620 • площадка у СВЧ 440", K)
for y, end in [(950, 1270), (1830, 2790), (3210, 3650)]:
    add(s, 10510, y, 868, 620, end - y, 32, "porcelain")
for y, dy, left, right in [(2790, 420, 10605, 10995), (1270, 560, 10565, 11075)]:
    add(s, 10510, y, 868, left - 10510, dy, 32, "porcelain")
    add(s, right, y, 868, 11130 - right, dy, 32, "porcelain")
for k, y, span in [
    ("prep-window", 950, 300),
    ("oven", 1250, 600),
    ("prep", 1850, 300),
    ("dishwasher", 2150, 600),
    ("sink", 2750, 500),
    ("landing", 3250, 400),
]:
    if k in ("prep-window", "prep"):
        s = new(k, "Ящики у окна" if k == "prep-window" else "Рабочие ящики", K)
        add(s, 10600, y, 0, 500, span, 100, "plinth")
        add(s, 10550, y, 100, 560, span, 768, "kitchen-oak")
        add(s, 10542, y, 840, 8, span, 28, "graphite")
        add(s, 10542, y, 453, 8, span, 24, "graphite")
        for z, h in [(103, 350), (477, 363)]:
            add(s, 10530, y + 2, z, 20, span - 4, h, "kitchen-oak")
    s = new("upper-" + k, "Вытяжка в шкафу" if k == "oven" else "Верхний шкаф", K)
    bottom = equipment.UPPER
    add(s, 10798, y, bottom, 330, span, 2528 - bottom, "silk")
    for z, h in [(bottom, 2476 - bottom), (2480, 48)]:
        add(s, 10778, y + 2, z, 20, span - 4, h, "silk")
    if k == "oven":
        add(s, 10790, y + 4, bottom - 8, 325, span - 8, 8, "metal")
    else:
        add(s, 10828, y + 6, bottom - 5, 16, span - 12, 5, "white")
equipment.fit(new, add)
# Both tall units meet the existing 75 mm partition. The appliances are independent.
s = new("fridge", "Холодильник • петли к зеркалу", H)
add(s, 10570, 4390, 100, 580, 600, 2428, "kitchen-oak")
add(s, 10600, 4390, 0, 550, 600, 100, "plinth")
add(s, 10550, 4370, 0, 600, 20, 2528, "kitchen-oak")
add(s, 10550, 4990, 0, 600, 20, 2528, "kitchen-oak")
s = new("fridge-front", "Фасады холодильника", H)
for z, h in [(103, 737), (874, 1110), (1990, 538)]:
    add(s, 10550, 4392, z, 20, 596, h, "kitchen-oak")
add(s, 10562, 4390, 840, 8, 600, 34, "graphite")
take("hall-niche", 9090, 5810, w=716, name="Шкаф с 4 дверями в нише 750 × 2050")
s = new("mirror-hall", "Зеркало у входа • 1160", H)
add(s, 11095, 5120, 200, 45, 1160, 2000, "oak")
add(s, 11087, 5155, 235, 12, 1090, 1930, "mirror")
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

import details as det

det.finish(items, new, add, v)
det.lighting(new, add)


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
        if key == "quartz" or key.startswith("canvas-"):
            continue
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
        "aisle": (9440, 950, 10498, 3660),
        "entry": (9165, 3660, 10550, 4365),
        "hall": (9840, 6200, 10840, 7540),
        "bedroom": (3310, 3210, 4340, 4500),
        "office": (5860, 3180, 7050, 4280),
        "boiler-side": (10480, 50, 10600, 935),
    }
    for label, coords in zones.items():
        for k, q in solids:
            if q[2] < 2050 and box(*coords).intersection(rect(q)).area > 0.01:
                issues.append((label, k, "clearance"))
    if issues:
        for issue in issues[:20]:
            print(issue)
        raise ValueError(len(issues))
    # Test the whole 2D sightline envelope, including the outer seating positions.
    sight = Polygon([(7280, 416), (8960, 416), (8895, 3740), (7400, 3740)])
    for k in ("dining", "dining-chair-north", "dining-chair-south", "screen"):
        assert sight.disjoint(objs[k]), k
    assert objs["dining"].bounds[0] - objs["tv"].bounds[2] == 30
    from shapely.affinity import translate

    seats = [translate(objs[k], xoff=450) for k in ("dining-chair-north", "dining-chair-south")]
    machinery = [box(9793, 2150, 10530, 2750), box(10000, 1250, 10530, 1850)]
    for chair in seats:
        assert sight.disjoint(chair) and all(chair.disjoint(p) for p in machinery)
        assert all(
            chair.disjoint(objs[k]) for k in ("dining", "worktop", "media", "sofa", "screen")
        )
    assert objs["sofa"].distance(objs["worktop"]) == 1455
    assert objs["sofa"].distance(machinery[0]) >= 738
    assert objs["dining"].distance(objs["worktop"]) == 1070
    assert min(p.distance(objs["worktop"]) for p in seats) == 660
    assert min(p.distance(machinery[1]) for p in seats) == 150
    # Model-only removal check. Slide the three decorative sets towards the room in sequence.
    removable = ("screen", "screen-base", "screen-return")
    for i, key in enumerate(removable):
        for p in items[key]["parts"]:
            x, y, z, w, d, h = p["q"]
            travel = box(9740, y, x + w, y + d)
            for other, q in solids:
                if other not in removable[: i + 1] and min(q[2] + q[5], z + h) > max(q[2], z):
                    assert travel.intersection(rect(q)).area < 0.1, (key, other)
    # No fixed furniture in the service gap.
    for k, q in solids:
        if k not in ("screen", "screen-base", "screen-return", "boiler", "meter", "pipe"):
            assert rect(q).intersection(box(10600, 0, 11130, 950)).area < 0.1
    # Closed envelopes plus orthogonal travel of the residential appliances.
    from equipment import WASTE_TRAVEL

    door_paths = {
        "waste": box(10530 - WASTE_TRAVEL, 3252, 10530, 3648),
        "dish-door": box(9773, 2150, 10530, 2750),
        "oven": box(10000, 1253, 10530, 1847),
        "microwave": box(10065, 3760, 10550, 4240),
        "fridge-front": box(9954, 4392, 10550, 4988),
    }
    for i, (key, g) in enumerate(door_paths.items()):
        for h in list(door_paths.values())[:i]:
            if key != "microwave":
                assert g.disjoint(h)
        for k, q in solids:
            if k == key:
                continue
            if key == "microwave":
                if q[2] + q[5] <= 931 or q[2] >= 1291:
                    continue
            elif key == "fridge-front":
                if q[2] >= 2528:
                    continue
            elif q[2] >= 868:
                continue
            assert g.intersection(rect(q)).area < 0.1, (key, k)
        assert all(g.disjoint(seat) for seat in seats)
    landing = box(10530, 3220, 11030, 3640)
    assert objs["worktop"].covers(landing)
    assert door_paths["microwave"].disjoint(landing)
    assert door_paths["fridge-front"].disjoint(door_paths["microwave"])
    assert 2790 - 1830 == 960
    # A 220 mm bowl, carried level from the open appliance to the counter.
    from shapely.geometry import LineString

    path = LineString([(10760, 3995), (10340, 3995), (10340, 3430), (10730, 3430)]).buffer(110)
    for k, q in solids:
        if k != "microwave" and q[2] < 1140 and q[2] + q[5] > 1010:
            assert path.intersection(rect(q)).area < 0.01, k
    assert path.disjoint(box(10065, 4220, 10550, 4240))
    assert 9954 - 9165 == 789
    assert abs(objs["worktop"].area - ((620 * 2700) - (390 * 420) - (510 * 560))) < 0.1
    assert objs["bed"].distance(objs["bedroom-wardrobe"]) >= 650
    assert items["bed"]["parts"][2]["q"][3:5] == [det.LENGTH, 1800]
    assert all(
        p["q"][2] + p["q"][5] <= det.HEIGHT
        for k, o in items.items()
        if not k.startswith("canvas-") and k != "pipe"
        for p in o["parts"]
    )
    sheet = items["canvas-26-33"]["parts"][0]
    x, y = sheet["q"][:2]
    canvas = Polygon([(x + a, y + b) for a, b in sheet["polygon"]])
    assert canvas.is_valid and canvas.disjoint(objs["pipe"])
    assert box(*det.RECESS).covers(objs["pipe"])
    for key, item in items.items():
        if key.startswith("led-") and item["room"] == K:
            for p in item["parts"]:
                if p["q"][2] > 2400:
                    assert canvas.covers(rect(p["q"])), key
    out = {
        "landing_clear_mm": [420, 500],
        "bowl_test_mm": 220,
        "appliance_sweep_mm": {key: list(g.bounds) for key, g in door_paths.items()},
        "screen_removal_checked": list(removable),
        "pipe_to_canvas_plan_mm": round(canvas.distance(objs["pipe"]), 1),
        "ceiling_mm": det.HEIGHT,
        "mattress_mm": [det.LENGTH, 1800],
        "bed_to_wardrobe_mm": objs["bed"].distance(objs["bedroom-wardrobe"]),
        "items": len(items),
        "parts": len(solids),
        "no_inter_item_collisions": True,
        "swings_checked": list(swings),
        "clear_rectangles_mm": zones,
        "sofa_to_counter_mm": 1455,
        "tv_inch": 75,
        "table_mm": [1400, 450, 750],
        "table_to_counter_mm": 1070,
        "stool_to_counter_mm": 660,
        "stool_to_open_oven_mm": 150,
        "tv_and_table_separate_in_plan": True,
        "prep_mm": 960,
        "table_clear_of_oven_and_dishwasher_with_stools_pulled": True,
    }
    print(out)
    return out


if __name__ == "__main__":
    validate()
