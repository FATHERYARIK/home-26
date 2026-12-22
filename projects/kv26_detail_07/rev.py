from pathlib import Path
import sys, json, hashlib, math
from collections import defaultdict, Counter
import shapely as sh
from shapely.geometry import Polygon, box, Point
from shapely.affinity import translate

root = Path(__file__).resolve().parent
old = root.parent / "kv26_electrical_06"
sys.path.insert(0, str(old))
import design as base

src = base.target
dest = root / "kv26_detail_07.pln"
base.layout.TARGET = dest
assert hashlib.sha256(src.read_bytes()).hexdigest() == (root / "source.sha256").read_text()
import model as el

F = base.F
items = base.items
lib = json.loads((F / "groups.json").read_text())
lights = json.loads((F / "lights.json").read_text())
groups = defaultdict(list)
classes = {}


def put(key, cl, q, mat, **kw):
    assert min(q[3:]) > 0, (key, q)
    assert cl == classes.setdefault(key, cl)
    groups[key].append(dict(q=q, mat=mat, **kw))


def plate(k, cl, poly, z, h, m):
    for g in sh.get_parts(poly):
        if g.area < 0.1:
            continue
        x, y, u, v = g.bounds
        put(k, cl, [x, y, z, u - x, v - y, h], m, poly=sh.orient_polygons(g))


def plan(q):
    x, y, z, w, d, h = q
    return box(x, y, x + w, y + d)


old_keys = [k for k in items if k.startswith(("canvas-", "accent-")) and k != "canvas-edge"] + [
    "screen-return",
    "screen",
]
surfaces = {}
holes = defaultdict(list)
for key in old_keys:
    if key.startswith("canvas-"):
        a = items[key]["parts"][0]
        x, y = a["q"][:2]
        surfaces[key[7:]] = translate(Polygon(a["polygon"]), x, y)
# T slots in finished membrane, actual section by supplier.
tracks = [
    ("T1", "26-33", 9690, 975, 1000, "Y", [5, 6]),
    ("T2", "26-34", 5640, 3680, 600, "X", [0]),
    ("T3", "26-34", 6440, 1510, 600, "Y", [1]),
    ("T4", "26-34", 5940, 800, 600, "Y", [2]),
    ("T5", "26-35", 3880, 1700, 1200, "Y", [3]),
    ("T6", "26-35", 1640, 2350, 1000, "Y", [4]),
    ("T7", "26-32", 8040, 5310, 1000, "X", [7]),
    ("T8", "26-32", 10550, 6400, 1000, "Y", [8]),
]
rails = {}
strips = {}
marks = {}


def rect(x, y, direction, along, trans, sz, w, z, h):
    return (
        [x + along, y + trans - w / 2, z, sz, w, h]
        if direction == "X"
        else [x + trans - w / 2, y + along, z, w, sz, h]
    )


def supports(k, x, y, direction, L, top, width):
    # Symbolic bearing pads with adjustable part, not a drilling layout.
    n = max(2, math.ceil(L / 620) + 1)
    for i in range(n):
        a = (L - 120) * i / (n - 1) + 60
        for z, h, w, l in [
            (2596, 4, width, 72),
            (top + 4, 2592 - top, 22, 28),
            (top, 4, width, 55),
        ]:
            put("hang-" + k, "H", rect(x, y, direction, a - l / 2, 0, l, w, z, h), "metal")


for k, room, x, y, L, d, heads in tracks:

    def bar(a, t, l, w, z, h, m="graphite"):
        put(k, "T", rect(x, y, d, a, t, l, w, z, h), m)

    zone = plan(rect(x, y, d, 0, 0, L, 60, 2540, 42))
    assert surfaces[room].covers(zone)
    rails[k] = zone
    holes[room].append(plan(rect(x, y, d, 0, 0, L, 26, 2540, 42)))
    # black housing, flanges, lips, backplate, module carrier
    bar(0, 0, L, 60, 2579, 3)
    bar(0, 0, L, 22, 2556, 23, "black")
    for s in (-1, 1):
        bar(0, s * 12, L, 2, 2540, 39, "black")
        bar(0, s * 21.5, L, 17, 2545, 2)
        bar(0, s * 29, L, 2, 2547, 32)
        bar(0, s * 10, L, 2, 2540, 2)
    for a in [0, L - 3]:
        bar(a, 0, 3, 22, 2542, 14)
    supports(k, x, y, d, L, 2582, 60)
    marks[k] = []
    for i in heads:
        key = "accent-" + str(i)
        r = items[key]["parts"]
        u, v, z, w, b, h = r[0]["q"]
        u += w / 2
        v += b / 2
        t = u - x if d == "X" else v - y
        assert (v == y if d == "X" else u == x) and 76 < t < L - 76
        marks[k].append((u, v, base.layout.atelier.SPOTS[i][0]))
        put(key, "A", rect(x, y, d, t - 68, 0, 136, 17, 2539, 17), "black")
        put(key, "A", rect(x, y, d, t - 71, 0, 142, 26, 2527, 12), "graphite")
        put(key, "A", [u - 12, v - 12, 2516, 24, 24, 11], "graphite", axis="z")
        for part in r[1:]:
            put(key, "A", part["q"], part["mat"], rings=part["rings"])
for key, ob in items.items():
    if not key.startswith("led-") or ob["parts"][0]["q"][2] != 2537:
        continue
    geo = sh.union_all([plan(p["q"]) for p in ob["parts"]])
    room = ob["room"]
    strips[key] = geo
    assert surfaces[room].covers(geo), key
    holes[room].append(geo.buffer(3, join_style=2))
    # Frame as a continuous L when the diffuser has two arms.
    for a, b, z, h, mat in [
        (3, 0, 2540, 30, "canvas"),
        (12, 3, 2545, 3, "metal"),
        (12, 10, 2548, 22, "metal"),
    ]:
        pa = geo.buffer(a, join_style=2)
        pb = geo.buffer(b, join_style=2) if b else geo
        plate("line-" + key, "L", pa - pb, z, h, mat)
    plate("line-" + key, "L", geo.buffer(12, join_style=2), 2570, 3, "metal")
    for i, p in enumerate(ob["parts"]):
        x, y, z, w, b, h = p["q"]
        d = "X" if w > b else "Y"
        x += 0 if w > b else w / 2
        y += b / 2 if w > b else 0
        size = max(w, b)
        supports(key + str(i), x, y, d, size, 2573, 80)
        put("line-" + key, "L", rect(x, y, d, 8, 0, size - 16, 14, 2568, 2), "cream")
for i, y in enumerate((1220, 3380)):
    x = 4460
    k = "mount-" + str(i)
    holes["26-35"].append(Point(x, y).buffer(19.2, quad_segs=8))
    for diam, z, h, mat in [
        (38, 2539, 5, "graphite"),
        (95, 2544, 9, "white"),
        (40, 2553, 43, "metal"),
        (100, 2596, 4, "metal"),
    ]:
        put(k, "H", [x - diam / 2, y - diam / 2, z, diam, diam, h], mat, axis="z")
for room, geo in surfaces.items():
    slots = sh.union_all(holes[room])
    assert abs(sum(p.area for p in holes[room]) - slots.area) < 0.1
    plate("fabric-" + room, "C", geo - slots, 2540, 3, "canvas")


# Kitchen. Door over a stepped storage insert, with provision for removal.
def panel(k, cl, x, y, z, w, d, h, m="silk"):
    put(k, cl, [x, y, z, w, d, h], m)


# Adjacent 311 gap from 639 to 950, narrow removable blind leaves the return free.
panel("filler", "B", 10778, 642, 1593, 20, 149, 855)
panel("filler", "B", 10778, 642, 2452, 20, 306, 76)
panel("filler", "B", 10778, 642, 1552, 20, 306, 41)
panel("cup-door", "D", 10778, 795, 1593, 20, 153, 855)
for y in [797, 932]:
    panel("cup", "U", 10798, y, 1593, 290, 16, 855)
panel("cup", "U", 11088, 797, 1593, 12, 151, 855)
for z in (1593, 1790, 1987, 2184, 2432):
    panel("cup", "U", 10798, 813, z, 290, 119, 16)
for z in [1609, 1806, 2003]:
    for x in (10865, 10995):
        a = Point(x, 872.5)
        plate(
            "cups", "U", a.buffer(38, quad_segs=6) - a.buffer(34, quad_segs=6), z + 4, 78, "cream"
        )
        put("cups", "U", [x - 38, 834.5, z, 76, 76, 4], "cream", axis="z")
# Facings only. Keep the space behind the screens clear. Separate top over the window.
for z, h in [(1450, 998), (2452, 88)]:
    y = 24 if z < 2400 else 140
    panel("upper", "F", 10602, y, z, 12, 619 - y, h)
    panel("upper", "F", 10602, 627, z, 173, 12, h)
# One slatted, removable middle, followed by lower oak shields
for i in range(22):
    panel("ribs", "G", 10602, 25 + 27 * i, 865, 12, 19, 579, "silk")
for z in (885, 1406):
    panel("ribs", "G", 10614, 25, z, 8, 586, 19, "silk")
panel("ribs", "G", 10602, 627, 905, 173, 12, 545)
panel("upper", "F", 10775, 627, 905, 343, 12, 645, "porcelain")
# toe, lower panels and a cap in side elevation. No shelf across the pipes.
panel("lower", "G", 10602, 24, 842, 14, 595, 20, "porcelain")
for i in range(2):
    panel("lower", "G", 10602, 24 + i * 299, 99, 14, 296, 723, "kitchen-oak")
    panel("lower", "G", 10610, 24 + i * 299, 822, 7, 296, 18, "graphite")
panel("lower", "G", 10617, 24, 19, 9, 594, 76, "plinth")
# Separate mobile serving cart. It parks under the window away from the service aisle.
for k, x, cl in [("cart", 9340, "W"), ("cart-side", 10210, "V")]:

    def unit(dx, y, z, w, d, h, mat):
        panel(k, cl, x + dx, y, z, w, d, h, mat)

    unit(0, 153, 732, 360, 460, 24, "porcelain")
    for dy in [165, 585]:
        unit(10, dy, 78, 340, 16, 654, "kitchen-oak")
    for z in (78, 390, 716):
        unit(10, 181, z, 324 if z == 390 else 340, 404, 16, "kitchen-oak")
    unit(334, 181, 94, 16, 404, 622, "kitchen-oak")
    for z in [94, 406]:
        unit(19, 181, z + 42, 9, 404, 16, "graphite")
    for i in [55, 305]:
        for j in [205, 561]:
            put(k, cl, [x + i - 27, j - 10, 1, 54, 20, 54], "graphite", axis="y")
            unit(i - 9, j - 7, 55, 18, 14, 23, "metal")
    for j in [225, 536]:
        unit(0, j, 660, 22, 10, 14, "graphite")
    unit(0, 235, 660, 10, 301, 14, "graphite")
    for j in [195, 389]:
        unit(49, j, 406, 260, 172, 14, "silk")
        for d in (0, 164):
            unit(49, j + d, 420, 260, 8, 53, "silk")
        for a in (0, 252):
            unit(49 + a, j + 8, 420, 8, 156, 53, "silk")


def audit():
    existing = [
        (k, p)
        for k, v in items.items()
        if k not in old_keys and k != "serving-cart"
        for p in v["parts"]
    ]
    existing.extend((k, p) for k, g in el.shapes.items() if k != "UFC" for p in g)
    parts = [(k, p) for k, g in groups.items() for p in g]

    def geom(p):
        if p.get("axis") == "z":
            x, y, z, w, d, h = p["q"]
            return Point(x + w / 2, y + d / 2).buffer(w / 2, quad_segs=4)
        return p["poly"] if "poly" in p else plan(p["q"])

    conflicts = set()
    for i, (k, p) in enumerate(parts):
        for n, a in existing + parts[:i]:
            if (n, k) == ("cart", "cart-side") or not el.cross(p["q"], a["q"]):
                continue
            if geom(p).intersection(geom(a)).area > 0.01:
                if k == n and k.startswith("accent-"):
                    continue
                conflicts.add((k, n))
    print("intersections", sorted(conflicts))
    print("parts", len(parts))
    return conflicts


if __name__ == "__main__":
    audit()
