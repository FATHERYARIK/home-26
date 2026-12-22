"""Room fittings and aimed luminaires. Planner units are millimetres."""

import math
import numpy as np
import coffee

OFF = "26-34"
BED = "26-35"
PALETTE = {
    "chalk": ("Известковая штукатурка", (230, 221, 202)),
    "clove": ("Копчёный дуб", (113, 76, 55)),
    "moss": ("Мох • шерсть", (96, 109, 86)),
    "flax": ("Лён • овсяный", (211, 192, 163)),
    "tobacco": ("Кожа • табак", (156, 94, 56)),
    "copper": ("Сатинированная латунь", (184, 137, 80)),
    "cloud": ("Ткань • молочный", (246, 237, 218)),
    "olive": ("Шалфей • стена", (136, 143, 119)),
    "night": ("Чернила", (33, 51, 53)),
    "paprika": ("Керамика • терракота", (179, 91, 59)),
    "paper": ("Страницы", (236, 222, 195)),
    "rug": ("Шерсть • песок", (183, 161, 137)),
    "felt": ("Графитовый фетр", (78, 76, 71)),
    "opal": ("Матовое стекло", (255, 222, 172)),
}


def mesh(s, rings, mat):
    a = np.asarray(rings).round(3)
    lo = a.min(axis=(0, 1))
    hi = a.max(axis=(0, 1))
    s.append(
        dict(
            q=[*lo.tolist(), *(hi - lo).round(3).tolist()],
            mat=mat,
            form="loft",
            rings=(a - lo).round(3).tolist(),
        )
    )


def pole(s, start, end, r, mat, tip=None, n=16):
    a, b = np.array(start), np.array(end)
    ax = b - a
    ax = ax / np.linalg.norm(ax)
    u = np.cross(ax, [0, 0, 1] if abs(ax[2]) < 0.9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    ring = np.array([u * math.cos(t) + v * math.sin(t) for t in np.arange(n) * math.tau / n])
    mesh(s, [a + r * ring, b + (tip or r) * ring], mat)


def soft(s, x, y, z, w, d, h, mat, p=0.42):
    # Superellipsoids with closed, slightly flat poles.
    def f(v):
        return math.copysign(abs(v) ** p, v)

    rings = []
    for j in [-0.977, -0.85, -0.55, 0, 0.55, 0.85, 0.977]:
        t = j * math.pi / 2
        rings.append(
            [
                (
                    x + w / 2 * (1 + f(math.cos(t)) * f(math.cos(a))),
                    y + d / 2 * (1 + f(math.cos(t)) * f(math.sin(a))),
                    z + h / 2 * (1 + f(math.sin(t))),
                )
                for a in np.arange(24) * math.tau / 24
            ]
        )
    mesh(s, rings, mat)


def fold(s, x, y, z, w, d, h, mat):
    # Pillow-soft surface with modest creases along the hem.
    rows = []
    for j in range(23):
        t = j / 22
        v = 0.86 + 0.14 * math.sin(math.pi * t) ** 0.5
        rows.append(
            [
                (
                    x + w * t,
                    y + d / 2 * (1 + math.copysign(abs(math.cos(a)) ** 0.27, math.cos(a)) * v),
                    z
                    + h
                    / 2
                    * (
                        1
                        + math.copysign(abs(math.sin(a)) ** 0.44, math.sin(a))
                        * (0.82 + 0.12 * math.sin(30 * t) + 0.06 * math.sin(53 * t + 2 * a))
                    ),
                )
                for a in np.arange(20) * math.tau / 20
            ]
        )
    mesh(s, rows, mat)


def plant(s, x, y, z, r):
    pole(s, (x, y, z), (x, y, z + r * 1.5), r * 0.69, "flax", r)
    pole(s, (x, y, z + r * 1.5), (x, y, z + r * 1.54), r * 0.88, "clove")
    for j in range(11):
        a = 2.4 * j
        h = z + r * (3.3 + 1.5 * math.sin(a * 6) ** 2)
        pt = [x + r * (1 + j % 3 * 0.42) * math.cos(a), y + r * (1 + j % 3 * 0.42) * math.sin(a), h]
        pole(s, (x, y, z + r * 1.5), pt, 2.1, "moss", n=8)
        pole(
            s,
            pt,
            (pt[0] + r * 0.68 * math.cos(a), pt[1] + r * 0.68 * math.sin(a), h + r * 1.42),
            r * 0.34,
            "olive" if j % 2 else "moss",
            1.4,
            10,
        )


def framed(s, add, y, z, w, h):
    # Wall relief facing -X. Three overlapping round and rectangular colour fields.
    add(s, 7072 if w == 800 else 4570, y, z, 38, w, h, "clove")
    x = 7072 if w == 800 else 4570
    add(s, x - 5, y + 14, z + 14, 6, w - 28, h - 28, "paper")

    def disc(yc, zc, r, offset, mat):
        pole(
            s,
            (x - offset, y + yc * w, z + zc * h),
            (x - offset - 3, y + yc * w, z + zc * h),
            r,
            mat,
            n=40,
        )

    disc(0.36, 0.65, min(w, h) * 0.19, 6, "paprika")
    disc(0.64, 0.45, min(w, h) * 0.295, 9, "olive")
    add(s, x - 15, y + 0.16 * w, z + 0.14 * h, 3, 0.68 * w, 0.23 * h, "night")
    disc(0.35, 0.34, min(w, h) * 0.16, 15, "clove")
    add(s, x - 20, y + 0.53 * w, z + 0.18 * h, 2, 7, 0.65 * h, "copper")


def deskchair(s, cx, cy, turn=False):
    def pos(x, y, z):
        return (cx - y, cy + x, z) if turn else (cx + x, cy + y, z)

    for i in range(5):
        a = i * math.tau / 5
        x, y = 278 * math.cos(a), 278 * math.sin(a)
        pole(s, pos(0, 0, 140), pos(x, y, 67), 24, "graphite", 14)
        pole(s, pos(x, y - 22, 32), pos(x, y + 22, 32), 31, "graphite")
    pole(s, pos(0, 0, 74), pos(0, 0, 435), 46, "graphite", 28)

    def pad(x, y, z, w, d, h, m):
        a, b, _ = pos(x, y, z)
        if turn:
            w, d = d, w
        soft(s, a - w / 2, b - d / 2, z, w, d, h, m, 0.62)

    pad(0, 0, 401, 492, 505, 93, "tobacco" if not turn else "flax")
    pad(220, 0, 466, 95, 489, 490, "felt" if not turn else "flax")
    pad(179, 0, 572, 82, 464, 312, "moss" if not turn else "flax")
    for y in (-254, 254):
        pole(s, pos(64, y, 433), pos(48, y, 634), 15, "graphite")
        pad(12, y, 620, 216, 54, 34, "graphite")


def books(s, add, x, y, z, n):
    for j in range(n):
        add(
            s,
            x + (j % 3) * 7,
            y + 34 * j,
            z,
            163,
            30,
            202 + (j * 31) % 78,
            ["cloud", "tobacco", "moss", "paper", "night"][j % 5],
        )
        add(s, x + 163 + (j % 3) * 7, y + 34 * j + 3, z + 42, 2, 24, 6, "copper")


def rooms(items, new, add):
    def office(k, name):
        return new("office-" + k, name, OFF)

    def bed(k, name):
        return new("bedroom-" + k, name, BED)

    # Office desk along left wall, low console, then a dedicated coffee bar at entry.
    s = office("desk", "Стол 1500 × 700 • два ящика и кабельный канал")
    add(s, 5130, 120, 720, 700, 1500, 40, "kitchen-oak", "rounded")
    add(s, 5140, 1298, 65, 620, 310, 655, "clove")
    add(s, 5190, 1315, 0, 520, 270, 65, "graphite")
    for z in (70, 392):
        add(s, 5760, 1302, z, 20, 302, 317, "clove")
        add(s, 5780, 1388, z + 260, 16, 130, 9, "copper")
    for x in (5200, 5730):
        pole(s, (x, 195, 0), (x, 195, 720), 24, "graphite")
    add(s, 5180, 222, 635, 72, 996, 85, "graphite")
    add(s, 5360, 416, 760, 402, 805, 4, "felt", "rounded")
    add(s, 5540, 543, 764, 146, 426, 19, "graphite", "rounded")
    for i in range(6):
        add(s, 5550 + i * 22, 552, 783, 14, 408, 2, "iron")
    soft(s, 5560, 1044, 764, 108, 70, 35, "cloud")
    s = office("monitor", "Экран • вылет консоли")
    add(s, 5180, 803, 760, 68, 56, 425, "graphite", "rounded")
    add(s, 5248, 803, 1070, 75, 50, 45, "graphite")
    add(s, 5323, 456, 898, 29, 730, 420, "graphite", "rounded")
    add(s, 5352, 464, 907, 3, 714, 403, "night")
    add(s, 5355, 465, 917, 1, 712, 3, "copper")
    deskchair(office("chair", "Рабочее кресло • табачная кожа"), 6145, 812)
    s = office("shelf", "Парящие полки с подсветкой")
    add(s, 5121, 270, 1750, 250, 1220, 36, "clove")
    add(s, 5121, 270, 2120, 250, 1220, 36, "clove")
    books(s, add, 5160, 408, 1786, 8)
    books(s, add, 5160, 1040, 2156, 6)
    for i in range(3):
        add(s, 5180, 590, 2156 + i * 29, 152, 268, 28, ("moss", "paper", "flax")[i])
    soft(s, 5175, 1152, 1786, 148, 148, 176, "paprika", 0.94)
    pole(s, (5249, 1226, 1934), (5249, 1226, 2004), 28, "paprika")
    s = office("wall", "Фон рабочего места • дуб и шалфей")
    add(s, 5120, 145, 807, 18, 1506, 930, "olive")
    for i in range(14):
        add(s, 5120, 1667 + i * 24, 0, 27, 15, 2528, "clove")
    s = office("plant", "Зелень в кашпо")
    plant(s, 5480, 1451, 760, 59)
    s = office("lamp", "Настольный светильник")
    pole(s, (5470, 276, 760), (5470, 276, 775), 77, "copper")
    pole(s, (5470, 276, 775), (5470, 276, 1060), 10, "graphite")
    soft(s, 5355, 161, 1025, 230, 230, 92, "copper", 0.86)
    pole(s, (5470, 276, 1020), (5470, 276, 1028), 93, "opal")
    s = office("media", "Медиа • подвесная тумба")
    add(s, 5120, 2020, 190, 360, 1130, 300, "clove")
    for i in range(3):
        add(s, 5480, 2022 + i * 376, 194, 19, 372, 292, "clove")
    add(s, 5120, 2020, 490, 383, 1130, 17, "flax")
    add(s, 5120, 2013, 529, 9, 1160, 1988, "chalk")
    s = office("console", "Приставка и контроллер")
    add(s, 5190, 2380, 507, 244, 332, 52, "graphite", "rounded")
    add(s, 5186, 2377, 559, 252, 338, 10, "cloud", "rounded")
    soft(s, 5250, 2470, 569, 120, 155, 46, "graphite")
    s = office("pouf", "Кресло для отдыха • олива")
    pole(s, (6760, 2690, 0), (6760, 2690, 140), 248, "clove")
    soft(s, 6420, 2360, 118, 658, 656, 341, "moss", 0.56)
    soft(s, 6910, 2370, 379, 193, 640, 405, "moss", 0.65)
    soft(s, 6800, 2465, 444, 155, 431, 311, "flax", 0.6)
    s = office("art", "Рельеф • закат")
    framed(s, add, 1430, 1140, 800, 1000)
    s = office("bookcase", "Кофейный бар 980 × 620 • ящики и посуда")
    add(s, 5178, 3228, 0, 470, 874, 90, "graphite")
    add(s, 5122, 3200, 90, 585, 980, 780, "clove")
    for j in range(2):
        for i in range(2):
            add(s, 5707, 3202 + i * 490, 94 + j * 390, 20, 485, 382, "clove")
            add(s, 5727, 3357 + i * 490, 420 + j * 390, 13, 175, 10, "copper")
    add(s, 5122, 3200, 870, 620, 980, 30, "porcelain", "rounded")
    add(s, 5121, 3200, 900, 14, 980, 822, "flax")
    add(s, 5121, 3200, 1722, 290, 980, 36, "clove")
    add(s, 5121, 3200, 2090, 290, 980, 36, "clove")
    books(s, add, 5174, 3790, 1758, 7)
    for y in (3310, 3460, 3610):
        pole(s, (5292, y, 1758), (5292, y, 1840), 38, "cloud", 44)
        pole(s, (5292, y, 1840), (5292, y, 1842), 38, "clove")
    plant(s, 5280, 3930, 2126, 65)
    pole(s, (5440, 3995, 900), (5440, 3995, 923), 123, "kitchen-oak")
    for y in (3936, 4050):
        pole(s, (5440, y, 923), (5440, y, 1079), 47, "tobacco", 50)
        pole(s, (5440, y, 1079), (5440, y, 1095), 50, "clove")
    coffee.fit(new, add, OFF)
    m = items.pop("coffee")
    for part in m["parts"]:
        x, y, z, w, d, h = part["q"]
        part["q"][0] = 5696 - (x - 10550) - w
        part["q"][1] = 3480 + 950 - y - d
    m["name"] = "Кабинет • Melitta Purista • 200 × 460 × 334"
    items["office-coffee"] = m
    # Roman shade over the office window, outside the opening itself.
    s = office("shade", "Льняная римская штора")
    for i in range(5):
        add(s, 5770, 8 + i * 7, 2254 + 54 * i, 1190, 35, 58, "flax", "rounded")
    bedroom(items, add, bed, new)


def bedroom(items, add, bed, new):
    b = items["bed"]["parts"]
    # Retain the confirmed mattress width and the 2000 mm length allowance.
    b[:] = b[:3]
    b[0]["q"][2] = 10
    b[0]["q"][5] -= 10
    b[1]["mat"] = "clove"
    b[2]["mat"] = "cloud"
    for i in range(6):
        soft(b, 4540, 1391 + 303 * i, 130, 80, 300, 995, "flax", 0.3)
    fold(b, 2535, 1395, 545, 1555, 1810, 130, "cloud")
    fold(b, 2630, 1388, 672, 491, 1824, 54, "moss")
    for y in (1450, 2325):
        soft(b, 4030, y, 550, 495, 817, 183, "cloud", 0.62)
        soft(b, 4285, y + 25, 653, 237, 770, 364, "cloud", 0.67)
        soft(b, 4120, y + 57, 652, 208, 696, 316, "flax", 0.62)
    soft(b, 3945, 1930, 665, 201, 740, 219, "moss", 0.78)
    s = bed("rug", "Ковёр 2300 × 2060")
    add(s, 1790, 1130, 1, 2300, 2060, 9, "rug", "rounded")
    for x in (1835, 1855):
        add(s, x, 1157, 10, 8, 2006, 1, "clove")
    s = bed("panels", "Тёплая стена у изголовья")
    for i in range(5):
        add(s, 4620, 1060 + i * 498, 1, 10, 495, 2526, "olive" if i in (1, 2, 3) else "clove")
    s = bed("art", "Триптих • мягкая геометрия")
    framed(s, add, 1640, 1330, 1320, 770)
    s = new("bedside", "Две подвесные тумбы • дуб", BED)
    for y in (1050, 3225):
        add(s, 4370, y, 286, 250, 278, 207, "clove", "rounded")
        add(s, 4362, y + 12, 305, 16, 254, 164, "kitchen-oak")
        add(s, 4350, y + 86, 420, 12, 105, 9, "copper")
        add(s, 4360, y, 493, 260, 278, 20, "flax", "rounded")
    for i in range(2):
        add(s, 4380, 3255, 513 + i * 29, 161, 228, 29, "paper" if i else "night")
    soft(s, 4425, 1100, 513, 139, 139, 141, "paprika", 0.86)
    pole(s, (4494, 1169, 620), (4494, 1169, 706), 33, "paprika", 23)
    # Vanity at the balcony pier.
    s = new("vanity", "Подвесная консоль • камень", BED)
    add(s, 4330, 320, 653, 290, 720, 108, "clove", "rounded")
    add(s, 4319, 320, 761, 301, 720, 22, "porcelain", "rounded")
    add(s, 4319, 337, 661, 13, 687, 94, "kitchen-oak", "rounded")
    pole(s, (4480, 840, 783), (4480, 840, 802), 74, "clove")
    for y in (807, 870):
        pole(s, (4480, y, 802), (4480, y, 895), 24, "flax")
        pole(s, (4480, y, 895), (4480, y, 914), 15, "copper")
    s = new("vanity-chair", "Пуф • букле", BED)
    pole(s, (4475, 668, 0), (4475, 668, 65), 128, "copper")
    soft(s, 4327, 488, 65, 296, 360, 387, "flax", 0.67)
    s = new("vanity-mirror", "Капсульное зеркало в раме", BED)
    for x, r, m in [(4594, 258, "copper"), (4580, 247, "mirror")]:
        outline = [
            (680 + r * math.cos(t), z + r * math.sin(t))
            for z, offset in [(1693, 0), (1220, math.pi)]
            for t in np.linspace(offset, offset + math.pi, 25)
        ]
        mesh(s, [[(u, y, z) for y, z in outline] for u in (x, x + 14)], m)
    s = new("vanity-tower", "Витрина у зеркала", BED)
    add(s, 4600, 10, 1, 20, 295, 2510, "clove")
    for y in (10, 287):
        add(s, 4320, y, 1, 280, 18, 2510, "clove")
    for z in (74, 763, 1140, 1500, 1860, 2220, 2493):
        add(s, 4320, 28, z, 280, 259, 18, "clove")
    add(s, 4314, 24, 94, 18, 264, 665, "kitchen-oak")
    for y, z in [(143, 781), (195, 1518), (142, 1878)]:
        soft(s, 4460, y - 59, z, 132, 118, 169, "paper", 0.93)
    s = bed("wardrobe", "Дубовый шкаф • 2750 мм, три раздвижных полотна")
    add(s, 10, 3910, 0, 2750, 565, 2520, "clove")
    for j in range(3):
        x = 12 + j * 916
        y = 3865 if j == 1 else 3886
        add(s, x, y, 50, 913, 20, 2410, "chalk" if j != 1 else "clove")
        add(s, x + 15, y - 3, 86, 11, 3, 2310, "copper")
        if j == 1:
            for k in range(28):
                add(s, x + 38 + k * 31, y - 2, 73, 12, 2, 2356, "kitchen-oak")
    # Keep the clear width at the bedroom approach.
    s = bed("desk", "Стол у окна • 1450 × 680")
    add(s, 25, 20, 724, 1450, 680, 36, "kitchen-oak", "rounded")
    for y in (90, 609):
        pole(s, (99, y, 0), (99, y, 724), 23, "graphite")
    add(s, 1125, 62, 70, 315, 590, 654, "clove")
    add(s, 1160, 95, 0, 245, 506, 70, "graphite")
    for z in (75, 294, 513):
        add(s, 1129, 652, z, 307, 20, 206, "clove")
        add(s, 1223, 672, z + 154, 117, 10, 9, "copper")
    add(s, 344, 435, 760, 430, 144, 19, "graphite", "rounded")
    soft(s, 856, 444, 760, 69, 109, 42, "graphite")
    deskchair(bed("chair", "Кресло у окна"), 615, 1041, True)
    s = bed("lamp", "Лампа у окна")
    pole(s, (154, 332, 760), (154, 332, 780), 68, "clove")
    pole(s, (154, 332, 780), (154, 332, 1042), 10, "copper")
    soft(s, 48, 226, 1004, 212, 212, 146, "opal", 0.88)
    s = bed("shade", "Римские шторы • лён")
    for i in range(5):
        add(s, 812, 4 + i * 8, 2250 + i * 54, 1220, 27, 60, "flax", "rounded")
        add(s, 4 + i * 8, 698, 2250 + i * 54, 27, 1230, 60, "flax", "rounded")
    # Two sliding curtain stacks clear of the balcony swing.
    for x, w in [(2265, 530), (4207, 87)]:
        for j in range(w // 40):
            add(
                s,
                x + j * 40,
                15 + (j % 2) * 28,
                27,
                39,
                87,
                2495,
                "flax" if j % 2 else "cloud",
                "rounded",
            )
    s = new("cat-scratcher", "Когтеточка • сизаль и две лежанки", BED)
    soft(s, 10, 2450, 0, 520, 520, 79, "flax")
    pole(s, (270, 2710, 79), (270, 2710, 882), 80, "rug")
    for i in range(14):
        pole(s, (270, 2710, 87 + 56 * i), (270, 2710, 92 + 56 * i), 81, "flax")
    soft(s, 26, 2466, 882, 488, 488, 126, "flax")
    soft(s, 45, 2485, 1000, 450, 450, 37, "moss", 0.8)


# Point of suspension, aiming point, beam diameter in degrees, nominal lumens,
# daylight / focus / evening / night / dinner / quick meal, by independent circuit.
SPOTS = [
    (
        "Р3",
        OFF,
        "Кофейная ниша",
        (5940, 3680, 2539),
        (5420, 3670, 1030),
        36,
        480,
        [45, 70, 48, 0, 40, 35],
    ),
    (
        "Р4",
        OFF,
        "Рельеф у кресла",
        (6440, 1810, 2539),
        (7083, 1830, 1610),
        42,
        400,
        [38, 45, 65, 0, 60, 40],
    ),
    (
        "Р5",
        OFF,
        "Полки у стола",
        (5940, 1100, 2539),
        (5175, 1020, 1890),
        44,
        370,
        [45, 30, 42, 0, 38, 35],
    ),
    (
        "С9",
        BED,
        "Панно над кроватью",
        (3880, 2300, 2539),
        (4560, 2300, 1680),
        54,
        420,
        [35, 45, 40, 0, 35, 25],
    ),
    (
        "С10",
        BED,
        "Фасад шкафа",
        (1640, 2860, 2539),
        (1570, 3850, 1330),
        46,
        510,
        [55, 80, 28, 0, 24, 25],
    ),
    (
        "К10",
        "26-33",
        "Стол • у окна",
        (9690, 1190, 2539),
        (9215, 1170, 751),
        28,
        360,
        [25, 25, 16, 0, 60, 10],
    ),
    (
        "К10",
        "26-33",
        "Стол • у прохода",
        (9690, 1700, 2539),
        (9215, 1710, 751),
        28,
        360,
        [25, 25, 16, 0, 60, 10],
    ),
    (
        "П4",
        "26-32",
        "Ниша у входа",
        (8540, 5310, 2539),
        (8460, 4480, 1010),
        38,
        425,
        [60, 85, 45, 5, 35, 25],
    ),
    (
        "П5",
        "26-32",
        "Дверцы гардероба",
        (10550, 6900, 2539),
        (9815, 6840, 1430),
        42,
        460,
        [60, 85, 35, 0, 28, 30],
    ),
]


def fixtures(new, add):
    for i, (code, room, title, at, aim, *_) in enumerate(SPOTS):
        p = new("accent-" + str(i), code + " • " + title, room)
        x, y, z = at
        pole(p, at, (x, y, z - 23), 44, "graphite")
        pole(p, (x, y, z - 23), (x, y, z - 60), 10, "copper")
        a = np.asarray([x, y, z - 59])
        direction = (np.asarray(aim) - a) / np.linalg.norm(np.asarray(aim) - a)
        pole(p, a, a + direction * 93, 34, "graphite")
        pole(p, a + direction * 93, a + direction * 100, 34, "copper")
        pole(p, a + direction * 100, a + direction * 103, 28, "opal")
    for i, y in enumerate((1220, 3380)):
        p = new("pendant-" + str(i), "Опал • у изголовья", BED)
        pole(p, (4460, y, 2517), (4460, y, 2539), 44, "copper")
        pole(p, (4460, y, 1160), (4460, y, 2517), 3, "graphite", n=8)
        pole(p, (4460, y, 1126), (4460, y, 1220), 29, "copper")
        soft(p, 4368, y - 92, 957, 184, 184, 184, "opal", 1)
