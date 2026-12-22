"""Kitchen study. All coordinates in millimetres, front faces point to -X."""

ROOM = "26-33"
UPPER = 1410
WASTE_TRAVEL = 510


def fit(new, add):
    def part(key, name):
        return new(key, name, ROOM)

    def knob(group, x, y, z, diameter, depth):
        add(
            group,
            x - depth,
            y - diameter / 2,
            z - diameter / 2,
            depth,
            diameter,
            diameter,
            "metal",
            "dial",
        )
        add(
            group,
            x - depth - 1,
            y - diameter / 2 + 3,
            z - diameter / 2 + 3,
            1,
            diameter - 6,
            diameter - 6,
            "graphite",
            "dial",
        )
        add(group, x - depth - 2, y - 1, z + diameter / 4, 1, 2, diameter / 6, "white")

    def clock(group, x, y, z):
        add(group, x, y - 36, z - 14, 3, 72, 28, "screen")
        for j, num in enumerate(("1", "2", "0", "0")):
            a = y - 26 + j * 13 + (j >= 2) * 4
            for i, (u, v, w, h) in enumerate(
                [
                    (0, 0, 9, 1),
                    (0, 8, 9, 1),
                    (0, 16, 9, 1),
                    (0, 0, 1, 8),
                    (0, 8, 1, 8),
                    (8, 0, 1, 8),
                    (8, 8, 1, 8),
                ]
            ):
                if i in {"1": [5, 6], "2": [0, 1, 2, 3, 6], "0": [0, 2, 3, 4, 5, 6]}[num]:
                    add(group, x - 1, a + u, z - 8 + v, 1, w, h, "white")
        for b in [-4, 4]:
            add(group, x - 1, y - 1, z + b, 1, 2, 2, "white")

    # Housing, low drawer and separate oven below the cooktop.
    s = part("oven-base", "Секция духовки • нижний ящик")
    add(s, 10600, 1350, 0, 500, 600, 100, "plinth")
    add(s, 10550, 1350, 100, 560, 600, 122, "kitchen-oak")
    add(s, 10530, 1352, 103, 20, 596, 98, "kitchen-oak")
    add(s, 10542, 1350, 201, 8, 600, 18, "graphite")
    for y in (1350, 1932):
        add(s, 10550, y, 222, 560, 18, 581, "kitchen-oak")
    s = part("oven", "Духовой шкаф • модуль 600")
    add(s, 10550, 1371, 223, 552, 558, 578, "dark")
    add(s, 10530, 1353, 219, 20, 594, 594, "graphite")
    add(s, 10525, 1398, 276, 5, 504, 360, "screen")
    add(s, 10524, 1414, 293, 1, 472, 326, "glass-black")
    for y in (1426, 1854):
        add(s, 10506, y, 668, 24, 20, 16, "metal")
    add(s, 10498, 1402, 666, 10, 496, 20, "metal")
    add(s, 10526, 1353, 709, 4, 594, 3, "metal")
    for y in (1455, 1845):
        knob(s, 10530, y, 762, 43, 16)
    clock(s, 10527, 1650, 762)
    s = part("hob", "Индукционная панель • четыре зоны")
    add(s, 10565, 1370, 814, 510, 560, 86, "dark")
    add(s, 10565, 1370, 900, 510, 560, 6, "screen", "rounded")
    for x, y, r in [(10704, 1519, 97), (10936, 1519, 84), (10704, 1783, 84), (10936, 1783, 103)]:
        add(s, x - r, y - r, 906, 2 * r, 2 * r, 1, "metal", "round")
        add(s, x - r + 2, y - r + 2, 907, 2 * r - 4, 2 * r - 4, 1, "glass-black", "round")
        add(s, x - 9, y - 1, 908, 18, 2, 1, "iron")
        add(s, x - 1, y - 9, 908, 2, 18, 1, "iron")
    for i in range(9):
        add(s, 10582, 1560 + i * 20, 906, 4, 12, 1, "metal")

    # Sink carcass and bowl have an actual open top. The tap is a separate element.
    s = part("sink", "Мойка • чаша и тумба 500")
    add(s, 10600, 2850, 0, 500, 500, 100, "plinth")
    for y in (2850, 3332):
        add(s, 10550, y, 100, 560, 18, 768, "kitchen-oak")
    add(s, 10550, 2868, 100, 560, 464, 18, "kitchen-oak")
    add(s, 10530, 2852, 103, 20, 496, 737, "kitchen-oak")
    add(s, 10542, 2850, 840, 8, 500, 28, "graphite")
    for x in (10605, 10981):
        add(s, x, 2890, 716, 14, 420, 186, "metal")
    for y in (2890, 3296):
        add(s, 10619, y, 716, 362, 14, 186, "metal")
    add(s, 10619, 2904, 716, 362, 392, 8, "metal")
    add(s, 10824, 3058, 724, 84, 84, 3, "dark", "round")
    add(s, 10830, 3064, 727, 72, 72, 2, "metal", "round")
    s = part("tap", "Смеситель • поворотный излив над чашей")
    add(s, 11026, 3074, 900, 52, 52, 9, "graphite", "round")
    add(s, 11036, 3084, 909, 32, 32, 200, "graphite", "round")
    add(s, 10839, 3087, 1109, 226, 26, 113, "graphite", "arch")
    add(s, 10839, 3087, 1060, 26, 26, 49, "graphite", "round")
    add(s, 10838, 3086, 1054, 28, 28, 6, "metal", "round")
    add(s, 11034, 3082, 944, 36, 36, 72, "graphite", "round")
    add(s, 11046, 3032, 967, 12, 56, 12, "graphite")
    add(s, 11046, 3032, 979, 12, 12, 65, "graphite")

    # Integrated dishwasher and its front. Two simplified racks visible in the open study.
    s = part("dishwasher", "Посудомоечная машина • встройка 600")
    add(s, 10600, 2250, 0, 500, 600, 100, "plinth")
    add(s, 10605, 2252, 100, 502, 596, 89, "dark")
    for y in (2252, 2828):
        add(s, 10605, y, 189, 502, 20, 652, "metal")
    add(s, 11090, 2272, 189, 17, 556, 652, "metal")
    add(s, 10605, 2272, 821, 485, 556, 20, "metal")
    for z in (220, 535):
        add(s, 10614, 2290, z, 457, 520, 12, "iron")
        for y in (2290, 2800):
            add(s, 10614, y, z + 12, 457, 10, 112, "iron")
        for h in (25, 108):
            add(s, 10614, 2290, z + h, 6, 520, 6, "metal")
        for j in range(12):
            add(s, 10614, 2308 + 43 * j, z + 12, 6, 5, 100, "metal")
        add(s, 10608, 2480, z + 95, 16, 140, 30, "graphite")
    s = part("dish-door", "Фасад посудомойки • скрытая панель управления")
    add(s, 10530, 2252, 103, 20, 596, 737, "kitchen-oak")
    add(s, 10550, 2254, 137, 55, 592, 703, "iron")
    add(s, 10542, 2250, 840, 63, 600, 20, "graphite")
    # 300 mm pullout beside the sink. Two open buckets on a common moving tray.
    s = part("landing", "Секция сортировки • корпус 300")
    add(s, 10600, 3350, 0, 500, 300, 100, "plinth")
    for y in (3350, 3632):
        add(s, 10550, y, 100, 560, 18, 768, "kitchen-oak")
    add(s, 10550, 3368, 100, 560, 264, 18, "kitchen-oak")
    add(s, 10542, 3350, 840, 8, 300, 28, "graphite")
    add(s, 11090, 3368, 118, 20, 264, 750, "kitchen-oak")
    for y in (3368, 3620):
        add(s, 10562, y, 130, 510, 12, 42, "metal")
    s = part("waste", "Выдвижной фасад • два контейнера")
    add(s, 10530, 3352, 103, 20, 296, 737, "kitchen-oak")
    add(s, 10550, 3380, 145, 502, 240, 26, "graphite")
    for x, mat in [(10561, "iron"), (10804, "sage")]:
        add(s, x, 3387, 171, 232, 226, 10, mat)
        for xx in (x, x + 224):
            add(s, xx, 3387, 181, 8, 226, 347, mat)
        for y in (3387, 3605):
            add(s, x + 8, y, 181, 216, 8, 347, mat)
        for xx in (x - 2, x + 218):
            add(s, xx, 3383, 528, 16, 234, 12, "graphite")
        for y in (3383, 3601):
            add(s, x + 14, y, 528, 204, 16, 12, "graphite")

    # Wall unit based on the shallow Bosch BFL520 envelope, subject to final selection.
    s = part("upper-dishwasher", "Шкаф над СВЧ • ниша 564 × 363 × 310")
    add(s, 10798, 2250, UPPER, 310, 600, 18, "silk")
    for y in (2250, 2832):
        add(s, 10798, y, UPPER + 18, 310, 18, 363, "silk")
    add(s, 10798, 2250, UPPER + 381, 330, 600, 2528 - UPPER - 381, "silk")
    add(s, 10778, 2252, UPPER + 386, 20, 596, 2476 - UPPER - 386, "silk")
    add(s, 10778, 2252, 2480, 20, 596, 48, "silk")
    s = part("microwave", "Встроенная СВЧ • верхний модуль 600")
    add(s, 10798, 2273, UPPER + 18, 279, 554, 346, "dark")
    add(s, 10778, 2253, UPPER, 20, 594, 382, "graphite")
    add(s, 10773, 2370, UPPER + 12, 5, 469, 358, "screen")
    add(s, 10772, 2410, UPPER + 67, 1, 390, 248, "glass-black")
    for z in (1535, 1660):
        knob(s, 10778, 2309, z, 46, 17)
    add(s, 10768, 2276, 1434, 10, 66, 37, "metal")
