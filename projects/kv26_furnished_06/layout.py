"""Furniture variant 06. World coordinates and dimensions in millimetres."""

import hashlib
import json
import sys
from pathlib import Path

import atelier
import equipment
import lower
import modules
import wetzone
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "kv26_replanning_02"
sys.path.insert(0, str(BASE))
import variant as v

TARGET = HERE / "kv26_furnished_06.pln"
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
    y = 810 + i * 600
    for dx in (40, 290):
        for dy in (40, 290):
            add(s, 9030 + dx, y + dy, 0, 40, 40, 392, "oak", "round")
    add(s, 9030, y, 392, 370, 370, 68, "linen", "rounded")
take("cat-food", 7290, 895)
# Confirmed position. Equipment and meter are reference volumes only.
s = new("boiler", "Innovita Kaldaia 28/35 • 400 × 335 × 740 • низ условный", K)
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
# Independent removable visual screen only. The underside and floor stay open.
s = new("screen", "Котёл • съёмная белая панель от 1450 до 2540 • эскиз", K)
add(s, 10602, 24, 1450, 12, 595, 1010, "silk")
add(s, 10602, 140, 2460, 12, 479, 80, "silk")
s = new("screen-return", "Съёмный торец • эскиз", K)
add(s, 10602, 627, 1450, 386, 12, 1090, "silk")
for j in range(4):
    add(s, 11002 + 30 * j, 627, 1450, 16, 12, 1090, "silk")
s = new("backsplash", "Цельный гладкий фартук • тёплый белый", K)
add(s, 11118, 650, 900, 12, 2400, 650, "porcelain")

s = new("worktop", "Столешница 2400 × 620", K)
for y, end in [(650, 1115), (1385, 2195), (2535, 3050)]:
    add(s, 10510, y, 868, 620, end - y, 32, "porcelain")
for y, dy, left, right in [(2195, 340, 10594, 10994), (1115, 270, 10575, 11065)]:
    add(s, 10510, y, 868, left - 10510, dy, 32, "porcelain")
    add(s, right, y, 868, 11130 - right, dy, 32, "porcelain")
modules.build(new, add, K)
equipment.fit(new, add)
import kettle

kettle.fit(new, add, K)
wetzone.fit(new, add, items, K)
lower.fit(new, add, items, K)
import counterfit

counterfit.build(new, add, items, K)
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

import details as det

det.finish(items, new, add, v)
atelier.rooms(items, new, add)
atelier.fixtures(new, add)
det.lighting(new, add)
det.lightplan.fittings(new, add)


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
        "aisle": (9440, 950, 10488, 3660),
        "entry": (9165, 3660, 10520, 4365),
        "hall": (9840, 6200, 10840, 7540),
        "bedroom": (3310, 3210, 4340, 4500),
        "office": (5860, 3180, 7050, 4280),
        "boiler-side": (10480, 50, 10600, 650),
    }
    for label, coords in zones.items():
        for k, q in solids:
            if k == "serving-cart" and label == "boiler-side":
                continue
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
    machinery = [box(9773, 2600, 10530, 3050), box(9958, 3053, 10488, 3647)]
    for chair in seats:
        assert sight.disjoint(chair) and all(chair.disjoint(p) for p in machinery)
        assert all(
            chair.disjoint(objs[k]) for k in ("dining", "worktop", "media", "sofa", "screen")
        )
    assert objs["dining"].distance(objs["worktop"]) == 1070
    assert min(p.distance(objs["worktop"]) for p in seats) == 660
    assert all(g.disjoint(objs["dining"]) for g in machinery)
    assert all(
        items[k]["room"] == K and rooms[K].covers(objs[k])
        for k in (
            "fridge",
            "fridge-unit",
            "hood",
            "fridge-front",
            "microwave",
            "tower",
            "oven",
            "dishwasher",
            "hob",
            "sink",
            "waste",
        )
    )
    # Drop the window panel below the pipe, then move the two upper panels sideways.
    removable = ("screen-pipe", "screen", "screen-return")
    for i, key in enumerate(removable):
        for p in items[key]["parts"]:
            x, y, z, w, d, h = p["q"]
            if key == "screen-pipe":
                travel = rect(p["q"])
                z, h = z - 300, h + 300
            else:
                if key in ("screen", "screen-return") and z >= 874:
                    # Check a 12 mm drop before sideways removal.
                    for other, q in solids:
                        if other not in removable[: i + 1] and min(q[2] + q[5], z + h) > max(
                            q[2], z - 12
                        ):
                            assert rect(p["q"]).intersection(rect(q)).area < 0.1, (key, other)
                    z -= 12
                travel = box(9740, y, x + w, y + d)
            for other, q in solids:
                if other not in removable[: i + 1] and min(q[2] + q[5], z + h) > max(q[2], z):
                    assert travel.intersection(rect(q)).area < 0.1, (key, other)
    # No fixed furniture in the service gap.
    for k, q in solids:
        if k not in ("screen", "screen-return", "boiler", "meter", "pipe", "serving-cart"):
            assert rect(q).intersection(box(10600, 0, 11130, 650)).area < 0.1
            if q[2] + q[5] > 1400 and k != "kettle-light" and k != "led-К4":
                assert rect(q).intersection(box(10600, 0, 11116, 810)).area < 0.1, k
    assert min(p["q"][1] for p in items["upper-hob"]["parts"]) == 950
    assert all(p["q"][1] == 627 for p in items["screen-return"]["parts"])
    # Closed envelopes plus orthogonal travel of the residential appliances.
    from lower import DRY_TRAVEL, WASTE_TRAVEL

    door_paths = {
        "waste": box(10530 - WASTE_TRAVEL, 2152, 10530, 2598),
        "dryer-front": box(10530 - DRY_TRAVEL, 1552, 10530, 2148),
        "dish-door": machinery[0],
        "oven": machinery[1],
        "microwave": box(10035, 3160, 10520, 3640),
        "fridge-front": box(9936, 3664, 10520, 4248),
    }
    levels = {
        "waste": (115, 840),
        "dryer-front": (490, 864),
        "dish-door": (115, 868),
        "oven": (380, 925),
        "microwave": (1004, 1364),
        "fridge-front": (115, 1891),
    }
    for i, (key, g) in enumerate(door_paths.items()):
        lo, hi = levels[key]
        for other, h in list(door_paths.items())[:i]:
            if max(lo, levels[other][0]) < min(hi, levels[other][1]):
                assert g.disjoint(h), (key, other)
        for k, q in solids:
            if k != key and q[2] < hi and q[2] + q[5] > lo:
                assert g.intersection(rect(q)).area < 0.1, (key, k)
        assert all(g.disjoint(seat) for seat in seats)
    # Sweep rectangular envelopes from the closed positions to the proposed open positions.
    # Hinges, mounting cups, cord slack and handles require the chosen supplier details.
    for i, key in enumerate(modules.UPPERS, 2):
        y0, y1 = modules.EDGES[i + 1] + 2, modules.EDGES[i] - 2
        sweep = box(10778 - (y1 - y0), y0, 10778, y1)
        for k, q in solids:
            if k != key and q[2] < 2448 and q[2] + q[5] > 1593:
                assert sweep.intersection(rect(q)).area < 0.01, (key, k)
    for i, key in [(4, "dry-base"), (5, "prep"), (6, "prep-window")]:
        g = box(10030, modules.EDGES[i + 1] + 2, 10530, modules.EDGES[i] - 2)
        assert all(g.disjoint(seat) for seat in seats)
        for k, q in solids:
            if k != key and q[2] < (465 if i == 4 else 840) and q[2] + q[5] > 115:
                assert g.intersection(rect(q)).area < 0.01, (key, k)
    extended = box(10625, 951, 10790, 1549)
    for k, q in solids:
        if k not in ("hood", "led-К7") and q[2] < 1593 and q[2] + q[5] > 1552:
            assert extended.intersection(rect(q)).area < 0.01, ("hood", k)
    landing = box(10530, 2667, 11030, 3047)
    assert objs["worktop"].covers(landing)
    assert door_paths["microwave"].disjoint(landing)
    from shapely.geometry import LineString

    path = LineString([(10760, 3395), (10340, 3395), (10340, 2855), (10730, 2855)]).buffer(110)
    for k, q in solids:
        if k != "microwave" and q[2] < 1210 and q[2] + q[5] > 1070:
            assert path.intersection(rect(q)).area < 0.01, k
    assert path.disjoint(box(10035, 3620, 10520, 3640))
    assert abs(objs["worktop"].area - ((620 * 2400) - (400 * 340) - (490 * 270) + 4 * 36**2)) < 0.1
    assert objs["worktop"].covers(objs["kettle"])
    assert objs["kettle"].distance(objs["hob"]) >= 208
    assert objs["kettle"].distance(objs["backsplash"]) >= 100
    assert objs["worktop"].covers(box(10510, 1403, 11130, 2195))
    # The kettle is entirely in front of the upper cupboard, with an unobstructed lift.
    for k, q in solids:
        if k != "kettle" and q[2] + q[5] > 900 and q[2] < 1625:
            assert objs["kettle"].intersection(rect(q)).area < 0.01, k
    assert objs["kettle"].bounds[2] < 10778
    # Check the entire drawer travel for each part, including loaded plates.
    for key in (*lower.PULLOUT, "waste"):
        travel = DRY_TRAVEL if key != "waste" else WASTE_TRAVEL
        for p in items[key]["parts"]:
            x, y, z, w, d, h = p["q"]
            swept = box(x - travel, y, x + w, y + d)
            for other, q in solids:
                if other == key or (key in lower.PULLOUT and other in lower.PULLOUT):
                    continue
                if min(z + h, q[2] + q[5]) > max(z, q[2]):
                    assert swept.intersection(rect(q)).area < 0.01, (key, other, q)
    assert objs["dry-base"].bounds[3] == objs["sink"].bounds[1]
    assert objs["dishwasher"].bounds[1] == objs["sink"].bounds[3] + 1
    assert objs["dry-plates"].bounds[2] - DRY_TRAVEL <= objs["worktop"].bounds[0]
    assert door_paths["dryer-front"].distance(door_paths["dish-door"]) >= 450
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
    assert box(*det.RECESS).union(box(*det.SERVICE)).covers(objs["pipe"])
    assert canvas.intersection(objs["screen-pipe"]).area < 0.001
    assert canvas.boundary.intersection(LineString([(9050, 140), (10600, 140)])).length == 1550
    assert objs["screen-pipe"].bounds == det.RECESS
    assert min(p["q"][2] for p in items["screen-pipe"]["parts"]) == 2460 > 810 + 1640
    assert max(p["q"][2] + p["q"][5] for p in items["screen"]["parts"]) == det.HEIGHT
    for key, item in items.items():
        if key.startswith("led-") and item["room"] == K:
            for p in item["parts"]:
                if p["q"][2] > 2400:
                    assert canvas.covers(rect(p["q"])), key
    out = {
        "wet_zone": wetzone.check(items, rect, solids, add),
        "landing_clear_mm": [380, 500],
        "bowl_test_mm": 220,
        "appliance_sweep_mm": {key: list(g.bounds) for key, g in door_paths.items()},
        "panel_mm": [1550, 140, 140],
        "panel_visible_mm": det.HEIGHT - 2460,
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
        "stool_to_open_oven_mm": round(min(p.distance(machinery[1]) for p in seats)),
        "tv_and_table_separate_in_plan": True,
        "prep_mm": objs["sink"].bounds[1] + 45 - objs["hob"].bounds[3],
        "kettle_to_glass_mm": objs["kettle"].distance(objs["hob"]),
        "kettle_to_screen_mm": objs["kettle"].distance(
            objs["screen-return"].intersection(box(10602, 627, 11130, 639))
        ),
        "worktop_mm": 2400,
        "dryer_mm": 600,
        "drawer_to_table_mm": 590,
        "dryer_to_table_mm": 640,
        "modules": modules.verify(items),
        "dry_travel_mm": DRY_TRAVEL,
        "accessories": counterfit.verify(items, solids, rect),
        "worktop_left_mm": 515,
        "kitchen_only": True,
        "table_clear_of_oven_and_dishwasher_with_stools_pulled": True,
    }
    print(out)
    return out


if __name__ == "__main__":
    validate()
