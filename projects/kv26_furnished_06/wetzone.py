"""Sink accessories. Nominal dimensions in mm, no drilling or plumbing specifications."""

import math

from lower import SHIFT
from shapely.geometry import box

BOARD = (10550, 2285 + SHIFT, 903, 390, 400, 22)
BOWL = (10594, 2315 + SHIFT, 10994, 2655 + SHIFT)


def board(add):
    pieces = []
    x, y, z, w, d, h = BOARD
    add(pieces, x, y, z, w, d, h, "kitchen-oak", "rounded")
    for a in (2287 + SHIFT, 2668 + SHIFT):
        add(pieces, x + 45, a, 900, w - 90, 14, 3, "dark")
    add(pieces, x + 70, 2626 + SHIFT, z + h, 120, 17, 1, "plinth", "rounded")
    return pieces


def fit(new, add, items, room):
    # Rounded inner bowl returns and flush lip. The sink template is supplier-specific.
    s = items["sink"]["parts"]
    for x, sx in [(10594, 1), (10994, -1)]:
        for y, sy in [(2315, 1), (2655, -1)]:
            r = 36
            ring = [(x, y)] + [
                (
                    x + sx * r * (1 - math.cos(i * math.pi / 16)),
                    y + sy * r * (1 - math.sin(i * math.pi / 16)),
                )
                for i in range(9)
            ]
            if sx * sy == 1:
                ring.reverse()
            a, b = min(t[0] for t in ring), min(t[1] for t in ring)
            add(s, a, b, 680, r, r, 188, "metal", "prism")
            s[-1]["polygon"] = [[round(u - a, 5), round(v - b, 5)] for u, v in ring]
            top = items["worktop"]["parts"]
            add(top, a, b + SHIFT, 868, r, r, 32, "porcelain", "prism")
            top[-1]["polygon"] = s[-1]["polygon"]
    for j in range(10):
        a = math.tau * j / 10
        add(s, 10900 + 24 * math.cos(a), 2481 + 24 * math.sin(a), 685, 8, 8, 1, "dark", "round")
    add(s, 10895, 2476, 685, 18, 18, 6, "metal", "round")

    # Reference bottle and pump end at the counter faces. Real holes await templates.
    d = new("wet-soap", "Fairy • Franke Active 300 мл", room)
    add(d, 11033, 2315, 578, 54, 54, 175, "stone", "round")
    add(d, 11048, 2330, 753, 24, 24, 115, "iron", "round")
    add(d, 11035, 2317, 900, 50, 50, 6, "graphite", "round")
    add(d, 11051, 2333, 906, 18, 18, 48, "metal", "round")
    add(d, 11043, 2325, 954, 34, 34, 46, "graphite", "round")
    add(d, 10955, 2337, 975, 105, 10, 10, "graphite", "rounded")
    add(d, 10955, 2337, 970, 10, 10, 5, "graphite", "round")

    for piece in d:
        piece["q"][1] -= 8

    # Sloping removable tray. Its low edge is over the open rear channel of the bowl.
    t = new("wet-tray", "Наклонный лоток со сливом в чашу", room)
    add(t, 10960, 2530, 915, 132, 126, 17, "metal", "runoff")
    add(t, 10960, 2530, 918, 132, 13, 23, "iron", "drain-right")
    add(t, 10960, 2577, 918, 132, 79, 23, "iron", "drain-left")
    for x in (11002, 11083):
        add(t, x, 2533, 941, 4, 120, 3, "graphite")
        for y in (2546, 2634):
            base = 919 + (x - 10960) * 13 / 132
            add(t, x, y, base, 4, 4, 941 - base, "graphite")
    add(t, 11089, 2531, 931, 3, 124, 12, "iron")
    for x in (11007, 11076):
        for y in (2537, 2635):
            add(t, x, y, 900, 13, 13, 15 + (x - 10960 + 6.5) * 13 / 132, "graphite", "round")
    # Lift-out basket on four supports. No fastenings through the splashback.
    t = new("wet-rack", "Две открытые секции • съёмная решётка", room)
    for x in (11002, 11083):
        for y in (2533, 2649):
            level = 944
            add(t, x, y, level, 4, 4, 987 - level, "iron", "round")
        add(t, x, 2533, 944, 4, 120, 4, "graphite")
        add(t, x, 2533, 983, 4, 120, 4, "graphite")
    for y in (2533, 2603, 2649):
        for z in (944, 983):
            add(t, 11006, y, z, 77, 4, 4, "graphite")
        if y == 2603:
            for x in (11002, 11083):
                add(t, x, y, 948, 4, 4, 35, "iron")
    for i in range(7):
        add(t, 11011 + 11 * i, 2537, 945, 3, 112, 3, "metal")
    # Sage sponge on narrow edge. A replaceable scrubber rests in the separate bay.
    s = new("wet-tools", "Губка и отдельная мочалка для посуды", room)
    add(s, 11009, 2612, 948, 70, 26, 100, "sage", "rounded")
    add(s, 11009, 2638, 948, 70, 6, 100, "dark", "rounded")
    add(s, 11013, 2540, 948, 62, 62, 51, "metal", "scourer")

    # Move the caddy clear of the drinking water lever, narrow its discharge.
    for key in ("wet-tray", "wet-tools", "wet-rack"):
        for piece in items[key]["parts"]:
            piece["q"][1] += 60
    # Service behind removable waste bins. Keep the central drain corridor free.
    f = new("wet-filter", "Место под проточный фильтр • Кристалл Соло Ø90 × 345", room)
    add(f, 10920, 2575, 194, 90, 90, 34, "white", "round")
    add(f, 10920, 2575, 228, 90, 90, 245, "cream", "round")
    add(f, 10920, 2575, 473, 90, 90, 18, "sage", "round")
    add(f, 10920, 2575, 491, 90, 90, 48, "white", "round")
    add(f, 11010, 2595, 495, 120, 50, 40, "metal")
    t = new("wet-refill", "Запас Fairy • съёмный лоток 90 × 110", room)
    add(t, 10910, 2305, 121, 90, 110, 7, "graphite", "rounded")
    for y in (2305, 2411):
        add(t, 10910, y, 128, 90, 4, 20, "graphite")
    for x in (10910, 10996):
        add(t, x, 2309, 128, 4, 102, 20, "graphite")
    add(t, 10920, 2315, 128, 70, 90, 180, "sage", "rounded")
    add(t, 10929, 2325, 308, 52, 70, 30, "sage", "rounded")
    add(t, 10935, 2340, 338, 40, 40, 20, "clay", "round")
    add(t, 10918, 2325, 175, 2, 70, 92, "white", "rounded")

    t = new("wet-liner", "Поддон на дне тумбы • с бортиками", room)
    add(t, 10556, 2292, 118, 542, 406, 3, "iron")
    for x in (10556, 11095):
        add(t, x, 2292, 121, 3, 406, 22, "metal")
    for y in (2292, 2695):
        add(t, 10559, y, 121, 536, 3, 22, "metal")


def check(items, rect, solids, add):
    def bounds(p):
        x, y, z, w, d, h = p["q"]
        return x, y, z, x + w, y + d, z + h

    # Prove vertical removal up to the cupboard, including the spout at rest.
    for key, height in [("wet-rack", 180), ("wet-tray", 180), ("wet-soap", 300)]:
        for p in items[key]["parts"]:
            x, y, z, a, b, c = bounds(p)
            if z < 900:
                continue
            for name, q in solids:
                if name in (key, "wet-tools") or (name == "wet-rack" and key == "wet-tray"):
                    continue
                if q[2] + q[5] > z and q[2] < c + height:
                    assert rect(q).intersection(box(x, y, a, b)).area < 0.1, (key, name)
    for p in board(add):
        x, y, z, a, b, c = bounds(p)
        for name, q in solids:
            if q[2] + q[5] > z and q[2] < c:
                assert rect(q).intersection(box(x, y, a, b)).area < 0.1, ("board", name)
    # Both drip edges discharge into the bowl with and without the cutting board.
    rear = BOARD[0] + BOARD[3]
    x, y, _, _, b, _ = bounds(items["wet-tray"]["parts"][0])
    rounded = box(*BOWL).buffer(-36).buffer(36)
    assert rounded.contains(box(x, y + 10, x + 2, b - 76))
    # All four feet of the tray lie under its full-width part.
    feet = [p["q"] for p in items["wet-tray"]["parts"] if p["q"][2] == 900]
    assert len(feet) == 4
    collector = box(x + 39, y, x + 132, b)
    assert all(collector.covers(rect(q)) for q in feet)
    # Fill a 216 x 150 kettle with 115 mm reserved above its lid.
    # Move it forward inside the bowl before lifting, then along the aisle.
    filling = box(10847 - 75, 2358 - 121, 10847 + 75, 2358 + 95)
    assert rounded.contains(filling)
    for path, lo, hi in [
        (box(10630, 2237, 10922, 2453), 705, 1095),
        (box(10630, 2237, 10780, 2453), 705, 1340),
        (box(10200, 2237, 10780, 2453), 950, 1340),
        (box(10200, 673, 10350, 2453), 950, 1340),
        (box(10200, 673, 10755, 889), 950, 1340),
    ]:
        for name, q in solids:
            if name != "kettle" and q[2] < hi and q[2] + q[5] > lo:
                assert rect(q).intersection(path).area < 0.01, ("kettle fill", name, q)
    # 40 mm nominal drop and forward withdrawal with the waste insert removed.
    for name, q in solids:
        if name not in ("wet-filter", "waste") and q[2] < 491 and q[2] + q[5] > 154:
            assert rect(q).intersection(box(10250, 2455, 11010, 2545)).area < 0.01, name
    # Finger clearances at the tap levers.
    assert items["wet-tray"]["parts"][0]["q"][1] - 2430 >= 40
    assert 2270 - (items["wet-soap"]["parts"][2]["q"][1] + 50) >= 30
    # Outlet narrowed to the bowl's unobstructed width, inside its R36 corner.
    assert rear < x < BOWL[2]
    x0, y0, _, x1, y1, _ = bounds(items["wet-soap"]["parts"][-1])
    assert rear < x0
    assert box(*BOWL).buffer(-36).buffer(36).contains(box(x0, y0, x1, y1))
    return {
        "filter_envelope_mm": [90, 90, 345],
        "fairy_ml": 300,
        "kettle_fill_travel": True,
        "bowl_mm": [340, 400, 190],
        "board_mm": list(BOARD[3:5]),
        "rear_slot_mm": BOWL[2] - rear,
        "separate_cells": True,
        "dispenser_refill_from_top": True,
        "drip_edge_over_bowl_mm": BOWL[2] - x,
    }
