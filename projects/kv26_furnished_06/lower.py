"""Lower cabinet immediately right of the sink, separate sliding waste unit."""

DRY_TRAVEL = 450
WASTE_TRAVEL = 300
SHIFT = -120
DISH_SHIFT = 780


def fit(new, add, items, room):
    def part(key, label):
        return new(key, label, room)

    # Wet accessories, pump, tap and protective liner follow the bowl.
    for k, obj in items.items():
        if k.startswith("wet-") or k in ("sink", "tap", "dishwasher", "dish-door"):
            for p in obj["parts"]:
                p["q"][1] += DISH_SHIFT if k.startswith("dish") else SHIFT
    sink = items["sink"]["parts"]
    face = next(p for p in sink if p["q"][:3] == [10530, 2152, 115])
    sink.remove(face)
    # Two bins side by side, short of the rear drain zone, above the protective liner.
    s = part("waste", "Под мойкой • два выдвижных контейнера")
    s.append(face)
    add(s, 10550, 2178, 158, 270, 394, 14, "graphite")
    for y, mat in [(2184, "iron"), (2380, "sage")]:
        add(s, 10558, y, 172, 250, 186, 7, mat)
        for x in (10558, 10801):
            add(s, x, y, 179, 7, 186, 318, mat)
        for a in (y, y + 179):
            add(s, 10565, a, 179, 236, 7, 318, mat)
        for x in (10556, 10798):
            add(s, x, y - 1, 497, 12, 188, 10, "graphite")
        for a in (y - 1, y + 175):
            add(s, 10568, a, 497, 230, 12, 10, "graphite")
    from modules import EDGES, WIDTHS, base

    b = part("dry-base", "05 • Сушка и нижний ящик • 600")
    base(add, b, EDGES[5], WIDTHS[4], True)
    # Support above the lower drawer. Reserve 564 mm clear for the pull-out kit.
    add(b, 10568, 1568, 472, 542, 564, 18, "silk")
    for yy in (1568, 2116):
        add(b, 10565, yy, 490, 450, 16, 44, "iron")
    for i in range(25):
        add(b, 10541, 1552 + i * 23, 840, 9, 12, 24, "graphite")
    f = part("dryer-front", "05 • Фасад сушки 596 × 350")
    add(f, 10530, 1552, 490, 20, 596, 350, "kitchen-oak")
    # Reference envelope for an INOXA 5703EY pull-out. Keep the plates at the back.
    s = part("dry-rack", "Сушка • ориентир INOXA 5703EY-60PC")
    for y in (1586, 2107):
        add(s, 10550, y, 506, 455, 7, 32, "iron")
        add(s, 10550, y, 579, 455, 7, 6, "iron")
        for x in (10557, 10997):
            add(s, x, y, 538, 7, 7, 41, "iron")
    for x in (10554, 10996):
        add(s, x, 1593, 506, 8, 514, 11, "iron")
    for i in range(15):
        add(s, 10563 + i * 30, 1593, 542, 4, 514, 5, "metal")
    for y in (1596, 1848, 2100):
        add(s, 10555, y, 538, 440, 4, 4, "metal")
    tray = part("dry-tray", "Съёмный поддон • эскиз 425 × 510")
    add(tray, 10562, 1595, 517, 425, 510, 2, "metal")
    for y in (1595, 2102):
        add(tray, 10562, y, 519, 425, 3, 18, "iron")
    for x in (10562, 10984):
        add(tray, x, 1598, 519, 3, 504, 18, "iron")
    plates = part("dry-plates", "Двенадцать тарелок на ребре")
    for i in range(13):
        for x in (10747, 10899):
            add(s, x, 1602 + 41 * i, 547, 4, 4, 90, "metal", "round")
    for i in range(12):
        dia = 250 if i < 7 else 196
        y = 1615 + 41 * i
        add(
            plates,
            10824 - dia / 2,
            y,
            547,
            dia,
            15,
            dia,
            "white" if i < 7 else "sage",
            "frontRound",
        )
        add(plates, 10839 - dia / 2, y - 3, 562, dia - 30, 3, dia - 30, "cream", "frontRound")
    cups = part("dry-cups", "Шесть чашек впереди")
    for i in range(6):
        y = 1601 + 84 * i
        add(cups, 10575, y, 547, 78, 78, 92, "white" if i % 2 else "clay", "round")
        add(cups, 10646, y + 30, 564, 29, 14, 50, "cream", "rounded")


PULLOUT = ("dry-rack", "dry-tray", "dry-plates", "dry-cups", "dryer-front")
