"""Interior details for variant 04, in mm. The floor geometry is a finish overlay."""

import itertools

from equipment import UPPER
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HEIGHT = 2540
RECESS = (9050, 0, 10600, 140)
SERVICE = (10600, 0, 11130, 627)
LENGTH = 2000
PANEL = (600, 1200)
SEAM = 2.5


def boundary(rooms):
    # The area of П3 already belongs to the kitchen.
    doors = [
        (3385.082, 4510, 4380, 4680),
        (5360, 5785, 6060, 5960),
        (6910, 5785, 7730, 5960),
        (6120, 4280, 6920, 4365),
        (9950, 8565, 10950, 8715),
        (3070, -545, 4180, 0),
    ]
    return unary_union(
        [
            *[Polygon(r) for r in rooms.values()],
            *[box(*p) for p in doors],
            Polygon([(4630 + 35 * 75 / 1105, 4755), (5120, 4755), (5120, 5785), (4665, 5785)]),
        ]
    )


def modules(rooms):
    outline = boundary(rooms)
    for i in range(20):
        x = -195 + i * PANEL[0]
        for j in range(-2, 9):
            y = -55 + j * PANEL[1] + (i % 3) * 400
            geom = box(
                x + SEAM / 2, y + SEAM / 2, x + 600 - SEAM / 2, y + 1200 - SEAM / 2
            ).intersection(outline)
            for part in getattr(geom, "geoms", [geom]):
                if part.area < 50:
                    continue
                yield orient(part, sign=1), f"tile{(i + j * 2) % 3}"


def prism(o, p, z, h, mat):
    a, b, c, d = p.bounds
    o.append(
        {
            "q": [a, b, z, c - a, d - b, h],
            "mat": mat,
            "form": "prism",
            "polygon": [
                [round(x - a, 5), round(y - b, 5)]
                for x, y in list(orient(p, sign=1).exterior.coords)[:-1]
            ],
        }
    )


def finish(items, new, add, v):
    # Keep the existing structural slab and the 100 mm screed intact.
    for key, obj in items.items():
        if key in ("screen", "screen-return"):
            continue
        for p in obj["parts"]:
            q = p["q"]
            if q[2] + q[5] > HEIGHT - 12:
                if q[2] > 2410:
                    q[2] -= 2600 - HEIGHT + 12
                else:
                    q[5] = HEIGHT - 12 - q[2]
    # Actual sleeping area. Headboard and base are independent of the mattress.
    b = new("bed", f"Матрас 1800 × {LENGTH}, длина условная", "26-35")
    foot = 4540 - LENGTH
    add(b, foot + 90, 1500, 0, LENGTH - 180, 1600, 175, "dark")
    add(b, foot - 10, 1390, 175, LENGTH + 10, 1820, 140, "oak", "rounded")
    add(b, foot, 1400, 315, LENGTH, 1800, 230, "white", "rounded")
    add(b, 4540, 1390, 110, 80, 1820, 900, "sand", "rounded")
    add(b, foot, 1410, 545, LENGTH - 490, 1780, 75, "linen", "rounded")
    add(b, foot + 55, 1410, 620, 440, 1780, 35, "sage", "rounded")
    for y in [1490, 2390]:
        add(b, 4070, y, 545, 440, 720, 155, "cream", "rounded")
    # Remove protruding handles across the foot-end approach, use sliding panels.
    o = new("bedroom-wardrobe", "Шкаф-купе 2750, три секции", "26-35")
    add(o, 10, 3910, 0, 2750, 565, 2400, "oak")
    for j in range(3):
        add(
            o,
            12 + j * 916,
            3865 if j == 1 else 3886,
            50,
            913,
            20,
            2320,
            "cream" if j != 1 else "sand",
        )
    # Desk stays on the balcony wall. The screen moves against the solid pier.
    for key, x in [
        ("bedroom-desk", 25),
        ("bedroom-monitor", 295),
        ("bedroom-chair", 330),
        ("bedroom-lamp", 60),
    ]:
        ps = items[key]["parts"]
        dx = x - min(p["q"][0] for p in ps)
        for p in ps:
            p["q"][0] += dx
    stand = new("monitor-bar", "Опора подсветки экрана", "26-35")
    add(stand, 556, 246, 1220, 38, 40, 37, "dark")
    add(stand, 556, 286, 1240, 38, 92, 17, "dark")
    add(stand, 310, 379, 1240, 530, 20, 17, "dark")
    # Two working lights at face height replace the vanity lamp.
    del items["vanity-lamp"]
    # Photo study only. Stop at the slab face and the visible rear elbow.
    o = new("pipe", "Труба над окном • видимая часть по фото", "26-33")
    add(o, 10800, 45, 2250, 130, 130, 34, "cream", "round")
    add(o, 10797, 45, 2284, 246, 130, 56, "cream", "rounded")
    for x in (10865, 10975):
        add(o, x - 40, 70, 2340, 80, 80, 115, "cream", "round")
        add(o, x - 45, 65, 2374, 90, 90, 25, "cream", "round")
    add(o, 10935, 50, 2455, 80, 100, 100, "cream", "elbow-back")
    add(o, 10805, 70, 2455, 100, 80, 100, "cream", "elbow")
    # Photo approximation. Only the adapter inside the screen changes depth.
    add(o, 10640, 10, 2475, 165, 140, 80, "cream", "pipe-return")
    add(o, 9180, 10, 2475, 1460, 80, 80, "cream", "pipe-slant")
    for x in (9210, 10530):
        add(o, x, 6, 2471, 22, 88, 88, "cream", "pipe-slant")
    add(o, 9080, 10, 2475, 100, 80, 100, "cream", "elbow-up")
    add(o, 9080, 10, 2575, 80, 80, 25, "cream", "round")
    add(o, 9076, 6, 2577, 88, 88, 20, "cream", "round")
    # Separate the fixed edge above the canvas from the removable L-shaped facing.
    x, _, end, side = RECESS
    bottom = 2600 - side
    lip = new("canvas-edge", "Примыкание полотна над окном", "26-33")
    add(lip, x, side - 6, HEIGHT, end - x, 6, 2600 - HEIGHT, "canvas")
    casing = new("screen-pipe", "Съёмная панель над окном • эскиз", "26-33")
    add(casing, x, 0, bottom, end - x, side, 6, "canvas")
    add(casing, x, side - 6, bottom + 6, end - x, 6, HEIGHT - bottom - 6, "canvas")
    for key, poly in v.rooms.items():
        o = new("canvas-" + key, "Матовое полотно • " + v.names[key], key)
        p = Polygon(poly)
        if key == "26-33":
            # End at the header of the existing 2 m portal, not inside the wall.
            p = p.difference(box(v.cut_end, v.yk, v.passage_end, v.front))
            p = p.difference(box(*RECESS).union(box(*SERVICE)))
        prism(o, p, HEIGHT, 3, "canvas")
    tile = new("quartz", "Кварцевая плитка под светлый дуб • эскиз раскладки", "26-32")
    for p, mat in modules(v.rooms):
        prism(tile, p, 0.1, 0.7, mat)


# Logical switching groups. Paths are centre lines, optional local task lights below ceiling.
# nm, room, use, colour temperature, design lumens per metre, path, height, scene settings
lines = [
    (
        "К1",
        "26-33",
        "Свет вдоль кухни",
        3000,
        1170,
        [(9690, 825), (10410, 825), (10410, 3920)],
        HEIGHT,
        [72, 100, 0, 0],
    ),
    ("К2", "26-33", "У дивана", 3000, 1060, [(7880, 2750), (9320, 2750)], HEIGHT, [68, 56, 0, 0]),
    (
        "К3",
        "26-33",
        "Нарезка и мойка",
        3500,
        590,
        [(10835, 1555), (10835, 2595)],
        UPPER - 10,
        [60, 83, 0, 0],
    ),
    (
        "К4",
        "26-33",
        "Чайник у окна",
        3500,
        810,
        [(11040, 680), (11040, 920)],
        1550,
        [50, 100, 0, 0],
    ),
    ("К5", "26-33", "Под тумбой ТВ", 2700, 240, [(7380, 659), (8860, 659)], 85, [0, 0, 45, 10]),
    (
        "К6",
        "26-33",
        "Обеденный стол",
        2700,
        1480,
        [(9215, 950), (9215, 1890)],
        HEIGHT,
        [48, 23, 0, 0],
    ),
    (
        "К7",
        "26-33",
        "Свет вытяжки",
        3500,
        850,
        [(10810, 1010), (10810, 1490)],
        1552,
        [0, 100, 0, 0],
    ),
    ("К8", "26-33", "У СВЧ", 3000, 1030, [(10835, 2605), (10835, 3045)], 1550, [55, 86, 0, 0]),
    (
        "К9",
        "26-33",
        "Ночной свет у цоколя",
        2700,
        135,
        [(10580, 2290), (10580, 3020)],
        90,
        [0, 0, 32, 16],
    ),
    (
        "С1",
        "26-35",
        "Вокруг кровати",
        3000,
        1380,
        [(4120, 975), (2100, 975), (2100, 3380)],
        HEIGHT,
        [78, 95, 0, 0],
    ),
    ("С2", "26-35", "У шкафа", 3000, 1400, [(490, 3380), (1700, 3380)], HEIGHT, [80, 100, 0, 0]),
    (
        "С3",
        "26-35",
        "Под кроватью",
        2700,
        135,
        [(4540 - LENGTH + 62, 1550), (4540 - LENGTH + 62, 3050)],
        150,
        [0, 0, 25, 10],
    ),
    (
        "Р1",
        "26-34",
        "Рабочий стол и проход",
        3500,
        1450,
        [(5660, 440), (5660, 3470), (6620, 3470)],
        HEIGHT,
        [70, 100, 0, 0],
    ),
    (
        "П1",
        "26-32",
        "От входа к коридору",
        3000,
        1080,
        [(10340, 7930), (10340, 5070), (5560, 5070)],
        HEIGHT,
        [65, 95, 18, 5],
    ),
    ("П2", "36", "Постирочная", 3000, 1750, [(3440, 5450), (4490, 5450)], HEIGHT, [60, 100, 10, 5]),
    (
        "В1",
        "38",
        "Ванная",
        3000,
        1530,
        [(7260, 6150), (7260, 7170), (7830, 7170)],
        HEIGHT,
        [85, 100, 55, 12],
    ),
    ("Т1", "37", "Уборная", 3000, 1670, [(5660, 6150), (5660, 7220)], HEIGHT, [60, 90, 40, 10]),
]
lines += [
    ("Р8", "26-34", "Лампа на столе", 2700, 1300, [(5500, 276), (5550, 276)], 1020, [0, 25, 46, 0]),
    ("С11", "26-35", "Лампа у окна", 2700, 1200, [(185, 332), (235, 332)], 1004, [0, 20, 34, 0]),
    (
        "Р6",
        "26-34",
        "Свет над кофе",
        2700,
        720,
        [(5385, 3230), (5385, 4145)],
        1722,
        [30, 65, 42, 0],
    ),
    ("Р7", "26-34", "Под медиатумбой", 2700, 210, [(5350, 2060), (5350, 3110)], 190, [0, 0, 35, 9]),
    (
        "С5",
        "26-35",
        "Матовый подвес • у зеркала",
        2700,
        2250,
        [(4410, 1220), (4510, 1220)],
        957,
        [0, 0, 47, 0],
    ),
    (
        "С6",
        "26-35",
        "Матовый подвес • у входа",
        2700,
        2250,
        [(4410, 3380), (4510, 3380)],
        957,
        [0, 0, 47, 0],
    ),
    (
        "Р2",
        "26-34",
        "Под полкой кабинета",
        3500,
        1090,
        [(5350, 304), (5350, 1324)],
        1750,
        [28, 100, 13, 0],
    ),
    ("С7", "26-35", "Над монитором", 3500, 795, [(312, 389), (838, 389)], 1240, [30, 100, 0, 0]),
    ("С8", "26-35", "Свет у окна", 3000, 1410, [(335, 630), (1435, 630)], HEIGHT, [64, 100, 0, 0]),
]
# wall-mounted diffuse lights. Position and orientation are schematic.
vertical = [
    (
        "В2",
        "38",
        "У зеркала",
        3500,
        570,
        [(6415, 6030), (6415, 7340)],
        1210,
        2020,
        [75, 100, 20, 0],
    ),
    (
        "С4",
        "26-35",
        "Туалетный столик",
        3500,
        500,
        [(4574, 405), (4574, 956)],
        1080,
        1700,
        [60, 100, 0, 0],
    ),
    (
        "П3",
        "26-32",
        "Зеркало у входа",
        3000,
        450,
        [(11072, 4810), (11072, 6090)],
        870,
        1950,
        [65, 100, 0, 0],
    ),
]


import lightplan
from atelier import SPOTS

lightplan.apply(lines, vertical, SPOTS, HEIGHT)


def lighting(new, add):
    for code, room, title, k, lm, path, z, values in lines:
        o = new("led-" + code, title, room)
        for n, ((x, y), (xx, yy)) in enumerate(itertools.pairwise(path)):
            wid = (
                12
                if code == "Р9"
                else 60
                if z == HEIGHT
                else (22 if code in {"К3", "К4", "К7", "К8", "Р2", "Р6", "Р9", "С7"} else 14)
            )
            dx, dy = abs(x - xx), abs(y - yy)
            x0 = min(x, xx) - (wid / 2 if not dx else 0)
            y0 = min(y, yy) - (wid / 2 if not dy else 0)
            if len(path) == 3:
                # Miter-free butt joint shared by both segments.
                if n == 0:
                    if dx:
                        dx += wid / 2
                        if xx < x:
                            x0 -= wid / 2
                    else:
                        dy += wid / 2
                        if yy < y:
                            y0 -= wid / 2
                elif dx:
                    if xx > x:
                        x0 += wid / 2
                    dx -= wid / 2
                else:
                    if yy > y:
                        y0 += wid / 2
                    dy -= wid / 2
            add(o, x0, y0, z - 3, dx or wid, dy or wid, 3, "glow" + str(k))
    for code, room, title, k, lm, points, lo, hi, values in vertical:
        o = new("led-" + code, title, room)
        for x, y in points:
            add(o, x - 4, y - 22, lo, 8, 44, hi - lo, "glow" + str(k))
            if code in ["С5", "С6"]:
                add(o, x + 4, y - 21, lo - 8, 8, 42, hi - lo + 16, "metal")
