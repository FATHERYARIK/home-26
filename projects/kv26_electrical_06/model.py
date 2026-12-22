from design import *
import math
from collections import defaultdict
from shapely.geometry import LineString
from shapely.ops import unary_union

layerset = {
    **kinds,
    "M": "Коллектор • примерка",
    "G": "Экран • только вариант",
    "Z": "Подписи • план",
}
layerset = {k: "КВ26 • Э06 • " + s for k, s in layerset.items()}
shapes = defaultdict(list)


def part(k, q, c="white", axis=""):
    assert min(q[3:]) > 0
    shapes[k].append(dict(q=q, c=c, axis=axis))


def block(p):
    k = p["code"]
    nx, ny = normals[p["n"]]
    w = p["w"]
    b = p["b"]

    def plate(u, v, width, height, start, depth, col, disc=False):
        x = p["x"] + ny * u + nx * (start + depth / 2)
        y = p["y"] - nx * u + ny * (start + depth / 2)
        a, c = (depth, width) if nx else (width, depth)
        part(
            k,
            [x - a / 2, y - c / 2, p["h"] + v - height / 2, a, c, height],
            col,
            ("x" if nx else "y") if disc else "",
        )

    if p["kind"] == "R":
        plate(0, 0, w, b, 0, 3, "gold")
        plate(0, 0, w - 10, b - 10, 3, 1, "light")
        plate(0, 0, 12, 12, 4, 1, "gold", True)
        return
    if p["mods"] == "i":
        plate(0, 0, w, b, 0, 14, "white")
        plate(0, 13, 115, 97, 14, 2, "black")
        plate(0, -61, 25, 5, 14, 2, "grey")
        return
    trim = (
        "dark" if p["code"] in ("K01", "K09", "K14", "K15", "O08", "O09", "O10", "O11") else "light"
    )
    plate(0, 0, w, b, 0, 8, trim)
    for i, m in enumerate(p["mods"]):
        u = (i - (len(p["mods"]) - 1) / 2) * 71
        plate(u, 0, 65, 65, 8, 2, "grey" if trim == "light" else "black")
        face = "white" if trim == "light" else "dark"
        plate(u, 0, 63, 63, 10, 2, face)
        if m == "p":
            plate(u, 0, 46, 46, 12, 1, "grey" if trim == "light" else "black", True)
            plate(u, 0, 41, 41, 13, 1, face, True)
            for side in [-1, 1]:
                plate(u + 9.5 * side, 0, 5, 5, 14, 1, "black", True)
                plate(u, 18 * side, 6, 5, 14, 1, "steel")
        elif m == "d":
            for a in [-16, 16]:
                plate(u + a, 0, 30, 60, 12, 3, face)
            plate(u, 0, 1.5, 60, 12, 1, "grey")
        elif m in "sb":
            plate(u, 0, 59, 59, 12, 3, face)
        elif m == "n":
            plate(u, 0, 17, 15, 12, 2, "black")
        elif m == "u":
            for y in (-9, 9):
                plate(u, y, 14, 5, 12, 2, "black")
        elif m in "at":
            plate(u, 6, 55, 38, 12, 1, "black")
            plate(u, -22, 12, 2, 12, 1, "grey")


for p in ps:
    block(p)


# Freestanding clearance study. No embedment, pipe sizes, connections or fixings specified.
def tube(k, x, y, z, d, length, axis, col):
    q = [x - d / 2, y - d / 2, z - d / 2, d, d, d]
    i = "xyz".index(axis)
    q[i] += d / 2
    q[i + 3] = length
    part(k, q, col, axis)


def hydro():
    k = "UF"
    for y in [35, 601]:
        part(k, [10819, y, 45, 14, 14, 760], "steel")
        part(k, [10635, y, 10, 198, 14, 35], "steel")
    for z in (340, 733):
        part(k, [10819, 35, z, 14, 580, 18], "steel")
    for y in [232, 482]:
        part(k, [10681, y, 356, 138, 18, 19], "steel")
        part(k, [10747, y, 568, 72, 18, 19], "steel")
    for x, z, y, col in [(10760, 619, 57, "red"), (10695, 406, 109, "blue")]:
        tube(k, x, 166, z, 36, 411, "y", "steel")
        tube(k, x, y, z, 23, 166 - y, "y", col)
        tube(k, x, y, z, 23, 1350 - z, "z", col)
        tube(k, x, 577, z, 26, 26, "y", "steel")
        for i in range(8):
            t = 216 + 50 * i
            tube(k, x, t, 1, 16, z - 27, "z", col)
            tube(k, x, t, z - 39, 26, 26, "z", "steel")
            tube(k, x, t, z + 13, 28, 17, "z", "steel")
            tube(k, x, t, z + 30, 22 if col == "red" else 35, 51, "z", "white")
            tube(k, x, t, z + 75, 22 if col == "red" else 35, 6, "z", col)
    # optional independent screen, no returns
    for j in range(2):
        part("UFC", [10604, 24 + 303 * j, 12, 14, 300, 812], "oak")
        part("UFC", [10601, 135 + 303 * j, 776, 3, 76, 5], "dark")


hydro()


def checks():
    assert len(ps) == len(index) and not list(collisions()), list(collisions())
    assert set(lights) == set(
        t for p in ps if p["kind"] == "S" and p["code"] != "H15" for t in p["ctrl"]
    )
    assert len([p for p in ps if p["kind"] == "T"]) == 6
    assert hashlib.sha256(src.read_bytes()).hexdigest() == (D / "source.sha256").read_text()
    allparts = [(k, r["q"]) for k, v in items.items() if k != "serving-cart" for r in v["parts"]]

    def conflict(q):
        return {k for k, z in allparts if cross(q, z)}

    conflicts = []
    for p in ps:
        if p["kind"] != "R":
            assert not conflict(bbox(p, 150)), p
        for a in shapes[p["code"]]:
            assert not conflict(a["q"]), p["code"]
    for k in ["UF", "UFC"]:
        for r in shapes[k]:
            q = r["q"]
            assert not conflict(q), conflict(q)
            assert (
                q[0] >= 10600
                and q[1] >= 0
                and q[0] + q[3] <= 11130
                and q[1] + q[4] <= 650
                and q[2] + q[5] <= 1350
            )
    aisle = [9750, 12, 2, 850, 618, 1348]
    assert not conflict(aisle), conflict(aisle)
    # Door leaf sweep in plan, model hinges. Includes balcony and the full width of the opening.
    arcs = []
    for x, y, r, a, b in [
        (4380, 4510, 995, 180, 270),
        (6920, 4280, 800, 180, 270),
        (5360, 5785, 700, -90, 0),
        (7730, 5785, 820, 180, 270),
        (4180, 0, 1110, 90, 180),
        (10950, 8715, 1000, 90, 180),
    ]:
        arcs.append(
            Polygon(
                [(x, y)]
                + [
                    (x + r * math.cos(math.radians(i)), y + r * math.sin(math.radians(i)))
                    for i in range(a, b + 1)
                ]
            )
        )
    for p in ps:
        x, y, z, w, d, h = bbox(p, 20)
        if z > 2110:
            continue
        assert not any(a.intersection(box(x, y, x + w, y + d)).area > 0.001 for a in arcs), p
    counts = Counter("".join(p["mods"] for p in ps if p["kind"] != "R"))
    return dict(
        points=len(ps),
        main=sum(p["kind"] != "R" for p in ps),
        modules=counts,
        layers=Counter(p["kind"] for p in ps),
        groups=len(lights),
        door_sectors=len(arcs),
        clear_test_mm=150,
        uf_aisle_mm=aisle,
        room_count=7,
        model_parts=sum(map(len, shapes.values())),
        limits="Проверка габаритов видимой мебели и полотен. Исключена тележка. Трассы, газ, основание, выдвижение фасадов, струи воды, глубина коробок и сервисные нормы не проверены.",
    )


if __name__ == "__main__":
    print(checks())
