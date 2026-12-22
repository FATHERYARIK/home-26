"""Kitchen study. All coordinates in millimetres, front faces point to -X."""

ROOM = "26-33"
UPPER = 1560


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

    # Oven and microwave in the same tall cabinet. Units remain independent.
    s = part("oven", "Духовой шкаф Bosch HBA534EB0")
    add(s, 10550, 1371, 223, 528, 558, 570, "dark")
    add(s, 10530, 1353, 219, 20, 594, 595, "graphite")
    add(s, 10525, 1398, 276, 5, 504, 360, "screen")
    add(s, 10524, 1414, 293, 1, 472, 326, "glass-black")
    for y in (1426, 1854):
        add(s, 10506, y, 668, 24, 20, 16, "metal")
    add(s, 10498, 1402, 666, 10, 496, 20, "metal")
    add(s, 10526, 1353, 709, 4, 594, 3, "metal")
    for y in (1455, 1845):
        knob(s, 10530, y, 762, 43, 16)
    clock(s, 10527, 1650, 762)
    for p in s:
        p["q"][0] -= 10
        p["q"][1] += 1700
        p["q"][2] += 161
    # Domino centred under the existing 598 mm hood. Cutout separate from glass.
    s = part("hob", "Индукция Bosch PIB375FB1E • две зоны")
    add(s, 10575, 1285, 854, 490, 270, 46, "dark")
    add(s, 10556.5, 1267, 900, 527, 306, 5, "screen", "rounded")
    for x, r in ((10742, 105), (10979, 72.5)):
        add(s, x - r, 1420 - r, 905, 2 * r, 2 * r, 1, "metal", "round")
        add(s, x - r + 2, 1422 - r, 906, 2 * r - 4, 2 * r - 4, 1, "glass-black", "round")
        add(s, x - 9, 1419, 907, 18, 2, 1, "iron")
        add(s, x - 1, 1411, 907, 2, 18, 1, "iron")
    for i in range(9):
        add(s, 10592, 1334 + i * 20, 905, 4, 12, 1, "metal")
    for y in (1267, 1569):
        add(s, 10565, y, 905, 510, 4, 1, "metal")
    from modules import AXIS

    for p in s:
        p["q"][1] += AXIS - 1420
    # Sink carcass and bowl have an actual open top. The tap is a separate element.
    s = part("sink", "Franke Aton ANX 110-34 • тумба 450")
    add(s, 10588, 2270, 0, 16, 450, 100, "plinth")
    for x in (10620, 11010):
        for y in (2300, 2640):
            add(s, x, y, 0, 50, 50, 100, "plinth", "round")
    for y in (2270, 2702):
        add(s, 10550, y, 100, 560, 18, 768, "kitchen-oak")
    add(s, 10550, 2288, 100, 560, 414, 18, "kitchen-oak")
    add(s, 10530, 2272, 115, 20, 446, 725, "kitchen-oak")
    add(s, 10542, 2270, 840, 8, 450, 28, "graphite")
    for x in (10579, 10994):
        add(s, x, 2300, 678, 15, 370, 190, "metal")
    for y in (2300, 2655):
        add(s, 10594, y, 678, 400, 15, 190, "metal")
    add(s, 10594, 2315, 678, 400, 340, 2, "metal")
    add(s, 10862, 2443, 680, 84, 84, 3, "dark", "round")
    add(s, 10868, 2449, 683, 72, 72, 2, "metal", "round")
    # FONTAS II, 160 wide, 300 high. Separate drinking water outlet and left lever.
    # Coordinates before the common sink translation in lower.fit.
    s = part("tap", "BLANCO FONTAS II • слева фильтр, справа обычная вода")
    add(s, 11025, 2443, 900, 54, 54, 5, "graphite", "round")
    add(s, 11031, 2449, 905, 42, 42, 128, "graphite", "round")
    add(s, 11035, 2453, 1033, 34, 34, 167, "graphite", "round")
    add(s, 10826.5, 2453, 1169, 225.5, 34, 31, "graphite", "rounded")
    for y in (2455, 2471):
        add(s, 10840, y, 1166, 14, 14, 3, "metal", "round")
    for y in (2390, 2491):
        add(s, 11032, y, 963, 40, 59, 40, "graphite", "barrel")
    for y in (2390, 2540):
        add(s, 11047, y, 983, 10, 10, 80, "graphite", "round")
        add(s, 11047, y, 1063, 10, 10, 3, "blue" if y == 2540 else "metal", "round")
    # SPV2IKX10E raised 53 mm within the 868 mm opening.
    s = part("dishwasher", "ПММ Bosch SPV2IKX10E • 448")
    for x in (10610, 11042):
        for y in (1832, 2208):
            add(s, x, y, 0, 50, 50, 53, "plinth", "round")
    add(s, 10605, 1821, 53, 495, 448, 136, "dark")
    for y in (1821, 2249):
        add(s, 10605, y, 189, 495, 20, 679, "metal")
    add(s, 11083, 1841, 189, 17, 408, 679, "metal")
    add(s, 10605, 1841, 848, 478, 408, 20, "metal")
    for z in (220, 535):
        add(s, 10614, 1860, z, 457, 370, 12, "iron")
        for y in (1860, 2220):
            add(s, 10614, y, z + 12, 457, 10, 112, "iron")
        for h in (25, 108):
            add(s, 10614, 1860, z + h, 6, 370, 6, "metal")
        for j in range(9):
            add(s, 10614, 1870 + 43 * j, z + 12, 6, 5, 100, "metal")
        add(s, 10608, 1975, z + 95, 16, 140, 30, "graphite")
    s = part("dish-door", "Фасад посудомойки 450")
    add(s, 10530, 1822, 115, 20, 446, 725, "kitchen-oak")
    add(s, 10550, 1821, 143, 55, 448, 725, "iron")
    add(s, 10542, 1821, 840, 8, 448, 28, "graphite")
    add(part("plinth-dw", "Съёмный цоколь ПММ"), 10588, 2600, 0, 16, 450, 100, "plinth")
    # Recessed toe kick, open back and symbolic grilles in genuine openings.
    for key, y, title in [
        ("tower", 3050, "Пенал • духовка и СВЧ"),
        ("fridge", 3650, "Пенал • холодильник"),
    ]:
        s = part(key, title)
        for yy in (y, y + 582):
            add(s, 10540, yy, 100, 590, 18, 2428, "kitchen-oak")
        for x, z, h in [(10520, 2452, 76), (10580, 0, 100)]:
            for yy in (y, y + 535):
                add(s, x, yy, z, 20, 65, h, "kitchen-oak")
            for zz in (z, z + h / 2 + 30):
                add(s, x, y + 65, zz, 20, 470, h / 2 - 30, "kitchen-oak")
            for i in range(5):
                add(s, x + 2, y + 65, z + h / 2 - 21 + i * 10, 14, 470, 2, "graphite")
        if key == "tower":
            add(s, 10540, 3068, 100, 540, 564, 280, "kitchen-oak")
            add(s, 10540, 3068, 975, 540, 564, 16, "dark")
            for zz in (1373, 1725, 2080, 2434):
                add(s, 10540, 3068, zz, 540, 564, 18, "kitchen-oak")
            add(s, 10520, 3053, 115, 20, 594, 235, "kitchen-oak")
            add(s, 10532, 3053, 350, 8, 594, 26, "graphite")
            add(s, 10520, 3053, 1377, 20, 594, 1071, "kitchen-oak")
        else:
            add(s, 10540, 3668, 100, 548, 564, 18, "kitchen-oak")
            for zz in (1893, 2160, 2434):
                add(s, 10540, 3668, zz, 548, 564, 18, "kitchen-oak")
            add(s, 10520, 4250, 0, 610, 40, 2528, "kitchen-oak")
            add(s, 10520, 3650, 100, 20, 13, 2352, "graphite")
            s = part("fridge-unit", "Холодильник Bosch KIN86VFE0")
            add(s, 10540, 3679.5, 118, 548, 541, 1772, "white")
            s = part("fridge-front", "Холодильник • петли со стороны входа")
            for z, h in [(115, 723), (842, 1049), (1895, 553)]:
                add(s, 10520, 3664, z, 19, 584, h, "kitchen-oak")
    s = part("microwave", "СВЧ Bosch BFL524MB0 • низ 991")
    add(s, 10540, 3073, 1009, 297, 554, 346, "dark")
    add(s, 10520, 3053, 991, 20, 594, 382, "graphite")
    add(s, 10516, 3160, 1004, 4, 480, 360, "screen")
    add(s, 10515, 3195, 1054, 1, 410, 260, "glass-black")
    for z in (1131, 1251):
        knob(s, 10520, 3107, z, 42, 15)
    add(s, 10517, 3082, 1025, 3, 52, 25, "metal")
