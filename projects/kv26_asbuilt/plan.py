"""Measured revision 10, coordinates in mm. Existing model is only read."""

import itertools
import json
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "kv26_bendery"
sys.path[:0] = [str(BASE), str(HERE.parents[1] / "tools")]

import geometry as g
from build import thickness

source = json.loads((HERE / "survey.json").read_text())
m = {
    r["id"]: r["value_mm"]
    for group in source.values()
    for r in group
    if r.get("value_mm") is not None
}
assert m["Д2-Т"] == m["Д3-Т"] and m["С35.2"] == m["С07.2"]
x0, xr, y0 = g.X_B2, g.X_RIGHT, g.Y_WET
xn = xr - sum(m[f"С03.{i}"] for i in (1, 2, 3))
xe = xn - m["С05"]
ys = y0 + m["С06"]
ye = ys + m["С04"]
yw = y0 + m["Д2-Т"]
xc = x0 + sum(m[f"С31.{i}"] for i in (1, 2, 3))
wb = sum(m[f"С35.{i}"] for i in (1, 2, 3))
# Neither side partition was measured. Split the residual equally at the doors.
part = (xe - xc - wb) / 2
xl = xc + part
xb = xl + wb
yt = yw + m["С34"]
assert m["С40"] == m["С34"]
xx = xl + m["С39"]
yn = yt + m["С38"]
# Find NE corner by circle intersection, choosing the point to the right of the step.
dx, dy = xb - xx, yw - yn
length = math.hypot(dx, dy)
u = (m["С37"] ** 2 - m["С36"] ** 2 + length**2) / (2 * length)
v = math.sqrt(m["С37"] ** 2 - u**2)
corner = (xx + (u * dx - v * dy) / length, yn + (u * dy + v * dx) / length)
yk = g.Y_HALL - m["Д4-Т"]
ceiling, screed = m["Н"], m["СТ"]
kitchen_left = g.KITCHEN_LEFT[1][0]
# Two measured returns have different widths and alignment.
partition_x = kitchen_left - m["П2-Т"]
edge_y = yk - m["С18.1"]
dining_start = x0 + m["С19.1"]
dining_end = dining_start + m["С19.2"]
window_x = dining_end + m["С19.3"]
kitchen_x = window_x + m["П2-Т2"]
passage_end = m["С20.1"]
projection_y = m["С10"]
projection_x = kitchen_x + m["С09"]
assert passage_end - projection_y == m["С18.3"]
window_end = (window_x, passage_end)
window_face = (kitchen_x, passage_end)
kitchen_start = projection_x + m["С11.1"]
# Preserve both measured returns and the outer facade. Its inner face is derived.
kitchen_end = kitchen_start + m["С11.2"]
xt = kitchen_end + m["С11.3"]
assert m["С11.2"] == m["ОК4-Ш"] and m["С19.2"] == m["ОК3-Ш"]
bed_start = m["С23.1"]
bed_end = bed_start + m["ОК2-Ш"]
balcony_start = bed_end + m["С23.3"]
balcony_end = balcony_start + m["С23.4"]
assert balcony_end + m["С23.5"] == g.X_BEAR
assert m["С23.2"] == m["ОК2-Ш"] and m["С26.2"] == m["ОК1-Ш"]
side_start = m["С26.3"]
side_end = side_start + m["ОК1-Ш"]
windows = {
    "ОК1": ("end", side_start, side_end, m["ОК1-В"]),
    "ОК2": ("facade", bed_start, bed_end, m["ОК2-В"]),
    "ОК3": ("facade", dining_start, dining_end, m["ОК3-В"]),
    "ОК4": ("facade", kitchen_start, kitchen_end, m["ОК4-В"]),
}


def window_offset(key):
    owner, left, right, _ = windows[key]
    mid = (left + right) / 2
    return mid if owner == "end" else g.X_FACADE_END - mid


sills = {key: m[key + "-П"] for key in windows}
duct_left = kitchen_left + m["С17"]
duct_right = duct_left + m["С15"]
duct_front = yk - m["С14"]
assert m["С14"] == m["С16"] and kitchen_left < duct_left < duct_right < xt
top = g.Y_TOP
end = g.lerp_x((xb, yw), corner, top)
# Corridor. Keep the living room and WC faces fixed. The upper and lower
# jambs of P1 have different depths. The return projects into the opening.
p1_top = y0
# П1-Г includes the full projection, measured to the face on the passage side.
p1_end = g.Y_HALL + m["П1-Г"]
p1_base = p1_end - m["П1-Т"]
assert g.Y_HALL < p1_base < p1_end < p1_top
lip_x = x0 - m["П1-Д"]
upper_x = x0 + m["С31.1"] - m["П1-Д2"]
upper_y = p1_top + m["С28.3"]
left_y = p1_base + m["С30"]
left_x = round(upper_x - math.sqrt(m["С29"] ** 2 - (upper_y - left_y) ** 2), 3)
living_y = p1_base - m["Д5-Т"]
d5_left = left_x + m["С27.1"]
d5_right = g.X_BEAR - m["С25.1"]
assert g.X_BEAR <= lip_x < x0 and d5_left < d5_right
outer_left, outer_top, outer_bottom, outer_living = g.OUTLINE[14:18]
seam = (outer_bottom[0], living_y)
corr_bl = (left_x, p1_base)
corr_tl = (left_x, left_y)
corr_tr = (upper_x, upper_y)
cap_y = outer_left[1]
walls = {
    "facade": ((g.X_FACADE_END, 0), (-g.T_END, 0), g.T_FACADE),
    "living_outer": (g.LIVING_TOP[0], seam, (outer_living, outer_bottom)),
    "living_n": (seam, (g.X_BEAR, living_y), m["Д5-Т"]),
    "corr_w": (corr_bl, (left_x, outer_top[1]), (outer_bottom, outer_top)),
    "corr_n": (corr_tl, corr_tr, (outer_top, (upper_x, cap_y))),
    "bear_cap": ((g.X_BEAR, g.Y_BREAK_BEAR), (g.X_BEAR, cap_y), g.T_BEARING),
    "bear": ((upper_x, cap_y), (upper_x, p1_end), x0 - upper_x),
    "bear_living": ((g.X_BEAR, p1_base), (g.X_BEAR, 0), g.T_BEARING),
    "corr_lip": ((lip_x, p1_base), (x0, p1_base), m["П1-Т"]),
    "wet_s": ((x0, y0), (xe, y0), m["Д2-Т"]),
    "wc_bath": ((xc, yt), (xc, yw), part),
    "bath_e": ((xe, yw), (xe, top), ((xb, yw), corner)),
    "bath_n": ((end, top), (xx, top), ((xx, yn), corner)),
    "hall_n": ((xe, ys), (xn - g.T_ENTRY_W, ys), top - ys),
    "entry_w": ((xn, ys), (xn, g.Y_BREAK_TOP), g.T_ENTRY_W),
    "entry": ((xn, ye), (xr, ye), g.T_ENTRY),
    "kitchen_n": ((partition_x, yk), (max(xt, xr), yk), m["Д4-Т"]),
    "dining_n": ((x0, 4280), (partition_x, 4280), g.T_DINING_N),
    "kitchen_partition": ((partition_x, yk), (partition_x, passage_end), m["П2-Т"]),
    "kitchen_window_side": (window_end, (window_x, 0), m["П2-Т2"]),
    "duct_bottom": ((kitchen_x, 0), (projection_x, 0), projection_y),
    "right": ((xr, g.Y_BREAK_TOP), (xr, yk), g.T_RIGHT),
    "right_kitchen": ((xt, yk), (xt, 0), xr + g.T_RIGHT - xt),
    "duct_top": ((duct_left, duct_front), (duct_right, duct_front), m["С14"]),
    "shaft": ((x0, yt), (xx, yt), top - yt),
}
spans = {}
for key, (a, b, t) in walls.items():
    w = g.Wall(key, key, a, b, t)
    spans[key] = thickness(w)
    assert min(spans[key]) > 0


def door_offset(key, left, right):
    """Offsets are measured from the start of the host, including the reversed facade."""
    return abs((left + right) / 2 - walls[key][0][0])


def door_faces(key):
    (x, y), (x2, _), _ = walls[key]
    return y, y + math.copysign(spans[key][0], x2 - x)


# Left and right edges in apartment coordinates. Height is unchanged if not measured.
openings = {
    "Д6": ("facade", balcony_start, balcony_end, m["Д6-В"]),
    "Д5": ("living_n", d5_left, d5_right, 2100),
    "Д1": ("entry", xn + m["С03.3"], xr - m["С03.1"], m["Д1-В"]),
    "Д2": ("wet_s", x0 + m["С31.1"], xc - m["С31.3"], 2100),
    "Д3": ("wet_s", xl + m["С35.1"], xb - m["С35.3"], 2100),
    "Д4": ("kitchen_n", xr - m["С01.3"] - m["С01.2"], xr - m["С01.3"], m["Д4-В"]),
}
outline = list(g.OUTLINE)
outline[6:11] = [
    (xr, ye + g.T_ENTRY),
    (xn, ye + g.T_ENTRY),
    (xn, g.Y_BREAK_TOP),
    (xn - g.T_ENTRY_W, g.Y_BREAK_TOP),
    (xn - g.T_ENTRY_W, top),
]
rooms = {
    "26-35": [(0, 0), (g.X_BEAR, 0), (g.X_BEAR, living_y), seam, g.LIVING_TOP[0]],
    "36": [corr_bl, (g.X_BEAR, p1_base), (upper_x, p1_top), corr_tr, corr_tl],
    "26-32": [
        (x0, g.Y_HALL),
        (xr, g.Y_HALL),
        (xr, ye),
        (xn, ye),
        (xn, ys),
        (xe, ys),
        (xe, y0),
        (x0, y0),
    ],
    "26-33": [
        (kitchen_x, projection_y),
        (projection_x, projection_y),
        (projection_x, 0),
        (xt, 0),
        (xt, yk),
        (duct_right, yk),
        (duct_right, duct_front),
        (duct_left, duct_front),
        (duct_left, yk),
        (kitchen_left, yk),
        (kitchen_left, edge_y),
        window_face,
    ],
    "26-34": [
        (x0, 0),
        (window_x, 0),
        window_end,
        (partition_x, edge_y),
        (partition_x, 4280),
        (x0, 4280),
    ],
    "37": [(x0, yw), (xc, yw), (xc, yt), (x0, yt)],
    "38": [(xl, yw), (xb, yw), corner, (xx, yn), (xx, yt), (xl, yt)],
}
for k, p in rooms.items():
    assert Polygon(p).is_valid
for name, poly, indices in [
    ("С04", rooms["26-32"], [3, 4, 5, 6]),
    ("С36", rooms["38"], [1, 2, 3, 4, 5, 0]),
]:
    for i, (a, b) in enumerate(itertools.pairwise(indices)):
        assert abs(math.dist(poly[a], poly[b]) - m[f"С{int(name[1:]) + i:02}"]) < 0.001
# Only affected dimensions are substituted. References remain correct on original rooms.
dims = [
    ((0, 0), (g.X_BEAR, 0), 810),
    ((0, living_y), (g.X_BEAR, living_y), -450),
    ((0, 0), g.LIVING_TOP[0], -615),
    ((g.X_BEAR, 0), (g.X_BEAR, living_y), 440),
    ((x0, 0), (window_x, 0), 795),
    ((window_x, 0), window_end, 195),
    (window_end, window_face, 190),
    ((kitchen_x, projection_y), window_face, -230),
    ((kitchen_x, projection_y), (projection_x, projection_y), 585),
    ((projection_x, 0), (projection_x, projection_y), 190),
    ((kitchen_x, passage_end), (kitchen_x, edge_y), -260),
    ((kitchen_x, 0), (xt, 0), 1660),
    ((x0, 4280), (partition_x, 4280), -300),
    g.DIMS[6],
    ((kitchen_left, edge_y), (kitchen_left, yk), 250),
    ((partition_x, edge_y), (kitchen_left, edge_y), -165),
    ((kitchen_left, yk), (xt, yk), -740),
    ((xt, 0), (xt, yk), 300),
    ((duct_right, duct_front), (duct_right, yk), -180),
    ((x0, g.Y_HALL), (xr, g.Y_HALL), 85),
    ((8200, g.Y_HALL), (8200, y0), 0),
    ((x0, y0), (xe, y0), -960),
    ((xe, y0), (xe, ys), -230),
    ((xe, ys), (xn, ys), -220),
    ((xn, ys), (xn, ye), -210),
    ((xn, ye), (xr, ye), -470),
    ((xr, g.Y_HALL), (xr, ye), 225),
    (corr_tl, corr_tr, -250),
    (corr_bl, corr_tl, -225),
    ((upper_x, p1_top), corr_tr, 200),
    ((upper_x, p1_top), (x0 + m["С31.1"], p1_top), -195),
    ((lip_x, p1_end), (x0, p1_end), 140),
    ((lip_x, p1_base), (lip_x, p1_end), -205),
    ((d5_left, living_y), (d5_left, p1_base), -220),
    ((g.X_BEAR, living_y), (d5_right, living_y), 235),
    ((x0, yw), (xc, yw), 420),
    ((x0, yt), (xc, yt), -175),
    ((x0, yw), (x0, yt), -185),
    ((xl, yw), (xl, yt), -190),
    ((xl, yt), (xx, yt), -180),
    ((xx, yn), corner, -180),
    ((xx, yt), (xx, yn), -245),
    ((xb, yw), corner, 190),
    ((xl, yw), (xb, yw), 425),
    *g.DIMS[-2:],
]
chains = [
    ([(x, 0) for x in (0, bed_start, bed_end, balcony_start, balcony_end, g.X_BEAR)], 190),
    ([(0, y) for y in (0, side_start, side_end, g.LIVING_TOP[0][1])], -165),
    ([(x0, y) for y in (g.Y_HALL, p1_end, p1_top)], -195),
    ([(x, p1_base) for x in (left_x, d5_left, d5_right)], 340),
    ([(x, 0) for x in (x0, dining_start, dining_end, window_x)], 205),
    ([(x, 0) for x in (projection_x, kitchen_start, kitchen_end, xt)], 205),
    ([(kitchen_left, yk), (duct_left, yk), (duct_right, yk)], -500),
]
for k, start, finish, y, offset in [
    ("Д1", xn, xr, ye, -205),
    ("Д2", x0, xc, yw, 175),
    ("Д3", xl, xb, yw, 175),
    ("Д4", x0, xr, g.Y_HALL, 460),
]:
    _, a, b, h = openings[k]
    chains.append(
        ([(x, y) for x in ((a, b, finish) if k == "Д4" else (start, a, b, finish))], offset)
    )
dims.extend([((7870, y0), (7870, yw), -100), ((9660, yk), (9660, g.Y_HALL), 0)])
if __name__ == "__main__":
    print(corner, part, spans, openings)
    print([(n, Polygon(p).area / 1e6) for n, p in rooms.items()])
    print(list(enumerate(g.DIMS))[22:28])
