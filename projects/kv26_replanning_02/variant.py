"""Apartment 26, layout 02. Design coordinates in millimetres."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "kv26_asbuilt"
sys.path.insert(0, str(SOURCE))
import plan as measured
from build import door_flags

# Resolve this variant's local modules before names shared with the survey.
sys.path.insert(0, str(HERE))

g = measured.g
target = HERE / "kv26_replanning_02.pln"
ceiling = measured.ceiling


def check_sources():
    hashes = json.loads((HERE / "sources.json").read_text())
    for path, expected in hashes.items():
        if sha256((HERE.parent / path).read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Source changed: {path}")


x0, xt = measured.x0, measured.xt
width = 2000
thickness = measured.m["П2-Т2"]
west = x0 + width
east = west + thickness
depth = measured.walls["dining_n"][0][1]
yk = measured.yk
front = g.Y_HALL
d7_right = west - 200
d7_left = d7_right - 800
window_gap = west - measured.dining_end
assert width >= 2000 and window_gap > 0 and east < measured.kitchen_x
assert measured.window_x - west == 290 and thickness == 120

# The former 75 mm return and P2 are removed. Extend the full 120 mm wall
# to the hall face. Both transverse walls meet its sides, with an open passage at the former D4.
removed = "kitchen_partition"
wall_key = "kitchen_window_side"
cut_start = measured.duct_right
_, cut_end, passage_end, passage_h = measured.openings["Д4"]
assert passage_end - cut_start == 1385
assert (cut_end - cut_start, front - yk) == (685, 75)
changes = {
    wall_key: ((west, front), (west, 0), thickness),
    "dining_n": ((x0, depth), (west, depth), front - depth),
    "kitchen_n": ((cut_end, yk), (measured.xr, yk), front - yk),
    "kitchen_n_left": ((east, yk), (cut_start, yk), front - yk),
}
walls = {k: v for k, v in measured.walls.items() if k != removed} | changes
spans = {k: v for k, v in measured.spans.items() if k != removed} | {
    k: (t, t) for k, (_, _, t) in changes.items()
}
openings = (
    {k: d for k, d in measured.openings.items() if k != "Д4"}
    | {"П3": measured.openings["Д4"]}
    | {"Д7": ("dining_n", d7_left, d7_right, 2100)}
)
d7_flags = door_flags(next(w for w in g.WALLS if w.key == "dining_n"), "high", "low")
office, kitchen = "26-34", "26-33"
rooms = measured.rooms | {
    office: [(x0, 0), (west, 0), (west, depth), (x0, depth)],
    kitchen: [
        (east, 0),
        (measured.kitchen_x, 0),
        *measured.rooms[kitchen][:5],
        (passage_end, yk),
        (passage_end, front),
        (cut_start, front),
        *measured.rooms[kitchen][5:9],
        (east, yk),
    ],
}
areas = {k: Polygon(poly).area / 1e6 for k, poly in rooms.items()}
assert all(Polygon(v).is_valid for v in rooms.values())
assert abs(areas[office] - 8.56) < 1e-6
assert abs(areas[kitchen] - (15.8937 + (passage_end - cut_start) * (front - yk) / 1e6)) < 1e-6
names = {k: g.ROOMS[k]["name"] for k in rooms}
names[office] = "Кабинет"
tags = g.TAGS | {office: (x0 + width / 2, 2190), kitchen: ((east + xt) / 2, 2300)}
# Replace only the two rooms' dimensions in the survey schedule.
dims = [
    (p, q, o)
    for p, q, o in measured.dims
    if not (x0 <= p[0] < xt and p[1] <= yk and q[1] <= yk) and p != (9660, yk)
]
dims += [
    ((x0, 0), (west, 0), 785),
    ((x0, 0), (x0, depth), -250),
    ((west, 0), (west, depth), 220),
    ((west, 1450), (east, 1450), -100),
    ((east, 0), (xt, 0), 1620),
    ((measured.projection_x, 0), (measured.projection_x, measured.projection_y), 190),
    ((measured.duct_right, measured.duct_front), (measured.duct_right, yk), -180),
    ((measured.xr - 340, yk), (measured.xr - 340, front), 0),
]
chains = [
    (pts, off)
    for pts, off in measured.chains
    if pts[0] not in [(x0, 0), (measured.kitchen_left, yk), (cut_end, front)]
]
chains += [
    ([(x, 0) for x in (x0, measured.dining_start, measured.dining_end, west)], 205),
    ([(x, depth) for x in (x0, d7_left, d7_right, west)], -280),
    ([(x, measured.projection_y) for x in (east, measured.kitchen_x, measured.projection_x)], 555),
    ([(x, yk) for x in (east, measured.duct_left, cut_start, cut_end, passage_end)], -535),
    ([(x, front) for x in (cut_start, passage_end, measured.xr)], 460),
]
if __name__ == "__main__":
    check_sources()
    print(areas, d7_flags, len(dims), len(chains))
