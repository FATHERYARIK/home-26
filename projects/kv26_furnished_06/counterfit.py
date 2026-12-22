"""Kitchen accessory envelopes in project millimetres. No alterations to gas equipment."""

from atelier import mesh
from math import sin, cos, pi
from shapely.geometry import box


def build(new, add, items, K):
    # Unfixed upright rack, with a shallow removable tray and two supports.
    dock = new("board-stand", "Опора для доски • съёмный лоток 440 × 75", K)
    add(dock, 11035, 2600, 900, 75, 440, 5, "iron", "rounded")
    for x in (11035, 11106):
        add(dock, x, 2600, 905, 4, 440, 8, "iron")
    for y in (2600, 3036):
        add(dock, 11039, y, 905, 67, 4, 8, "iron")
    for y in (2660, 2940):
        add(dock, 11040, y, 905, 63, 37, 11, "graphite")
        add(dock, 11040, y, 916, 7, 37, 44, "graphite", "rounded")
        add(dock, 11087, y, 916, 12, 37, 149, "graphite", "rounded")
    a = new("board-upright", "Доска 390 × 400 × 22 • снять вверх и на себя", K)
    # Same rounded outline and feet as wetzone.board, turned into the vertical plane.
    ring = [
        (cy + 52 * cos(i * pi / 8), cz + 52 * sin(i * pi / 8))
        for j, (cy, cz) in enumerate([(2968, 1254), (2672, 1254), (2672, 968), (2968, 968)])
        for i in range(4 * j, 4 * j + 5)
    ]
    mesh(a, [[(x, y, z) for y, z in ring] for x in (11056, 11078)], "kitchen-oak")
    for y in (2622, 3003):
        add(a, 11078, y, 961, 3, 14, 300, "dark")
    add(a, 11055, 2961, 1116, 1, 17, 120, "plinth")
    m = new("kettle-light", "Свет над чайником • настенная планка", K)
    add(m, 11024, 663, 1550, 94, 274, 20, "silk", "rounded")
    add(m, 11101, 663, 1570, 17, 274, 58, "silk")
    # Lidded removable bin in the dry drawer, outside the boiler bay.
    a = new("bread-bin", "Хлебница в верхнем ящике • 186 × 386 × 172", K)
    add(a, 10582, 707, 538, 386, 186, 8, "silk", "rounded")
    for x in (10582, 10961):
        add(a, x, 707, 546, 7, 186, 143, "silk")
    for y in (707, 886):
        add(a, 10589, y, 546, 372, 7, 143, "silk")
    add(a, 10582, 707, 689, 386, 186, 13, "kitchen-oak", "rounded")
    add(a, 10742, 788, 702, 66, 24, 8, "graphite", "rounded")
    # Optional rolling surface. Omitted from normal views pending an on-site check.
    a = new("serving-cart", "Вариант • подкатной столик 400 × 400 • проверить сети", K)
    add(a, 10510, 240, 868, 400, 400, 32, "porcelain", "rounded")
    for x in (10539, 10851):
        for y in (269, 581):
            add(a, x - 10, y + 4, 1, 50, 22, 50, "graphite", "frontRound")
            add(a, x + 4, y + 4, 46, 22, 22, 24, "iron")
            add(a, x, y, 70, 30, 30, 798, "kitchen-oak", "round")
    for z in (174, 830):
        for x in (10545, 10857):
            add(a, x, 284, z, 18, 312, 38, "kitchen-oak")
        for y in (275, 587):
            add(a, 10560, y, z, 302, 18, 38, "kitchen-oak")
    for p in items["kettle"]["parts"]:
        p["q"][1] -= 110


def verify(items, solids, rect):
    # Lift the board 55 mm above both front stops and pull it straight forward.
    for q2, lo, hi, omit in [
        (box(11055, 2620, 11081, 3020), 916, 1361, {"board-upright"}),
        (box(10100, 2620, 11081, 3020), 971, 1361, {"board-upright"}),
        (box(10082, 707, 10968, 893), 538, 710, {"bread-bin", "prep-window"}),
        (box(10082, 707, 10468, 893), 538, 1050, {"bread-bin", "prep-window"}),
        (box(9650, 240, 10910, 640), 1, 900, {"serving-cart"}),
    ]:
        for k, q in solids:
            if k not in omit and min(q[2] + q[5], hi) > max(q[2], lo):
                assert q2.intersection(rect(q)).area < 0.01, ("access", k, q)
    return dict(
        board_lift_mm=55,
        bread_bin_mm=[186, 386, 172],
        cart_optional_mm=[400, 400, 900],
        cart_wall_spaces_mm=[220, 240],
    )
