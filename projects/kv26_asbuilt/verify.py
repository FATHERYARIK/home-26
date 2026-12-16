"""Compare live 2D/3D data, including the edges of the actual door cuts, against the survey."""

import itertools
import json
import math
from hashlib import sha256

from plan import (
    HERE,
    ceiling,
    chains,
    dims,
    door_faces,
    door_offset,
    duct_left,
    edge_y,
    g,
    kitchen_left,
    kitchen_x,
    lip_x,
    living_y,
    m,
    openings,
    outline,
    p1_base,
    p1_end,
    p1_top,
    partition_x,
    passage_end,
    projection_x,
    projection_y,
    rooms,
    screed,
    sills,
    spans,
    upper_x,
    walls,
    window_offset,
    window_x,
    windows,
    x0,
    xn,
    xt,
    yk,
)

# isort: split
# The local plan module sets up the paths of the Archicad client and original builder.
from build import door_flags
from revise import call, get, guard, items, mapping, mm, read, target
from shapely.geometry import Polygon, box
from shapely.ops import unary_union


def verify():
    guard()
    ids = mapping()
    checks = []

    def check(title, passed):
        if not passed:
            raise RuntimeError(title)
        checks.append(title)

    orig = HERE.parent / "kv26_bendery"
    check(
        "Original PLN checksum",
        sha256((orig / "kv26.pln").read_bytes()).hexdigest()
        == json.loads((orig / "BASELINE.json").read_text())["sha256"],
    )
    for k, n in {
        "Door": 8,
        "Window": 4,
        "Zone": 8,
        "Wall": 29,
        "Slab": 4,
        "Dimension": len(dims) + len(chains),
    }.items():
        check(k + " count", len(get(k)) == n)
    for key, (a, b1, _) in walls.items():
        w = read([ids["walls"][key]])[0]["details"]
        check(
            "line " + key,
            math.dist(mm(w["begCoordinate"]), a) < 0.01
            and math.dist(mm(w["endCoordinate"]), b1) < 0.01,
        )
        check(
            "thickness " + key,
            math.dist([1000 * w[k] for k in ("begThickness", "endThickness")], spans[key]) < 0.01,
        )
    lip = ids["walls"]["corr_lip"]
    lip_face = unary_union(
        [Polygon([mm(v) for v in p["coordinates"]]) for p in read([lip])[0]["floorPlanPolygons"]]
    )
    check(
        "П1 projection plan",
        lip_face.symmetric_difference(box(lip_x, p1_base, x0, p1_end)).area < 0.1,
    )
    dining_face = unary_union(
        [
            Polygon([mm(v) for v in p["coordinates"]])
            for p in read([ids["walls"]["dining_n"]])[0]["floorPlanPolygons"]
        ]
    )
    dining_gap = dining_face.distance(lip_face)
    dining_total = lip_face.bounds[3] - dining_face.bounds[3]
    check("П1 includes the return", abs(dining_total - m["П1-Г"]) < 0.01)
    check("П1 wall below return", abs(dining_gap + m["П1-Т"] - dining_total) < 0.01)
    for key, expected in [
        (
            "corr_lip",
            {(x, y, z) for x in (lip_x, x0) for y in (p1_base, p1_end) for z in (0, ceiling)},
        ),
        (
            "bear",
            {
                (x, y, z)
                for x in (upper_x, x0)
                for y, z in [(p1_top, 0), (p1_top, 2100), (p1_end, 2100)]
            },
        ),
    ]:
        geometry = call("Get3DGeometryOfElements", {"elements": [ids["walls"][key]]})[
            "geometries3D"
        ][0]
        xyz = {
            tuple(round(v[t] * 1000, 2) for t in "xyz")
            for body in geometry["bodies"]
            for v in body["vertices"]
        }
        check(key + " П1 3D", expected <= xyz)
    p1 = read([ids["doors"]["П1"]])[0]["details"]
    check(
        "П1 clearance",
        p1["ownerElementId"] == ids["walls"]["bear"]["elementId"]
        and abs(1000 * p1["width"] - (p1_top - p1_end)) < 0.01,
    )
    part = ids["walls"]["kitchen_partition"]
    passage = read([ids["doors"]["П2"]])[0]["details"]
    check("П2 on partition", passage["ownerElementId"] == part["elementId"])
    face = unary_union(
        [Polygon([mm(v) for v in p["coordinates"]]) for p in read([part])[0]["floorPlanPolygons"]]
    )
    check(
        "Kitchen return in plan",
        face.symmetric_difference(box(partition_x, edge_y, kitchen_left, yk)).area < 0.1,
    )
    vertices = {
        mm(v)
        for body in call("Get3DGeometryOfElements", {"elements": [part]})["geometries3D"][0][
            "bodies"
        ]
        for v in body["vertices"]
        if abs(v["z"]) < 0.001
    }
    check(
        "Kitchen return in 3D",
        vertices == {(x, y) for x in (partition_x, kitchen_left) for y in (edge_y, yk)},
    )
    check(
        "Kitchen survey",
        (yk - edge_y, kitchen_left - partition_x, duct_left - kitchen_left)
        == (m["С18.1"], m["П2-Т"], m["С17"]),
    )
    check("П2 width", abs(passage["width"] * 1000 - (edge_y - passage_end)) < 0.01)
    for key, expected in [
        ("kitchen_window_side", box(window_x, 0, kitchen_x, passage_end)),
        ("duct_bottom", box(kitchen_x, 0, projection_x, projection_y)),
    ]:
        elem = ids["walls"][key]
        lower = read([elem])[0]["floorPlanPolygons"]
        footprint = unary_union([Polygon([mm(v) for v in p["coordinates"]]) for p in lower])
        check(key + " in 2D", footprint.symmetric_difference(expected).area < 0.1)
        coords = {
            mm(v)
            for body in call("Get3DGeometryOfElements", {"elements": [elem]})["geometries3D"][0][
                "bodies"
            ]
            for v in body["vertices"]
            if v["z"] == 0
        }
        check(key + " in 3D", coords == set(expected.exterior.coords))
    check("Kitchen window span", xt - projection_x == m["С11.1"] + m["ОК4-Ш"] + m["С11.3"])
    for key, (owner, left, right, h) in windows.items():
        end_wall = owner == "end"
        sill = sills[key]
        win = read([ids["windows"][key]])[0]["details"]
        check(
            key + " width and location",
            abs(win["width"] * 1000 - (right - left)) < 0.01
            and abs(win["centerOffset"] * 1000 - window_offset(key)) < 0.01,
        )
        check(
            key + " sill and height",
            abs(win["sillHeight"] * 1000 - sill) < 0.01 and abs(win["height"] * 1000 - h) < 0.01,
        )
        facade = {"elementId": win["ownerElementId"]}
        vertices = {
            (mm(v), round(v["z"] * 1000))
            for body in call("Get3DGeometryOfElements", {"elements": [facade]})["geometries3D"][0][
                "bodies"
            ]
            for v in body["vertices"]
        }
        check(
            key + " 3D cut",
            all(
                ((y, x) if end_wall else (x, y), z) in vertices
                for x in (left, right)
                for y in (0, -g.T_END if end_wall else -g.T_FACADE)
                for z in (sill, sill + h)
            ),
        )
        footprint = unary_union(
            [
                Polygon([mm(v) for v in p["coordinates"]])
                for p in read([facade])[0]["floorPlanPolygons"]
            ]
        )
        check(
            key + " 2D cut",
            footprint.intersection(
                box(-g.T_END, left, 0, right) if end_wall else box(left, -g.T_FACADE, right, 0)
            ).area
            < 0.1,
        )
    details = {}
    for k, (key, a, c, h) in openings.items():
        door = read([ids["doors"][k]])[0]["details"]
        origdoor = next(dr for dr in g.DOORS if dr.mark == k)
        flags = door_flags(next(w for w in g.WALLS if w.key == key), origdoor.hinge, origdoor.swing)
        check(k + " swing", all(door[flag] == v for flag, v in flags.items()))
        check(
            k + " parameters",
            door["ownerElementId"] == ids["walls"][key]["elementId"]
            and abs(1000 * door["width"] - (c - a)) < 0.01
            and abs(1000 * door["height"] - h) < 0.01
            and abs(1000 * door["centerOffset"] - door_offset(key, a, c)) < 0.01,
        )
        bodies = call("Get3DGeometryOfElements", {"elements": [ids["walls"][key]]})["geometries3D"][
            0
        ]["bodies"]
        verts = {
            tuple(round(v[p] * 1000, 3) for p in "xyz") for body in bodies for v in body["vertices"]
        }
        y, far_y = door_faces(key)
        check(
            k + " eight 3D corners",
            all((x, y1, z) in verts for x in (a, c) for y1 in (y, far_y) for z in (0, h)),
        )
        cuts = read([ids["walls"][key]])[0]["floorPlanPolygons"]
        face = unary_union([Polygon([mm(v) for v in p["coordinates"]]) for p in cuts])
        check(k + " clear 2D cut", face.intersection(box(a, y, c, far_y)).area < 0.1)
        details[k] = {
            "width_mm": c - a,
            "height_mm": h,
            "wall_mm": spans[key][0],
            "edges_x_mm": [a, c],
        }

    def levels(rows):
        boxes = call("Get3DBoundingBoxes", {"elements": [e for e, _ in rows]})["boundingBoxes3D"]
        for (e, v), bb in zip(rows, boxes, strict=True):
            yield e, v, tuple(1000 * bb["boundingBox3D"][z] for z in ("zMin", "zMax"))

    areas = {}
    zones = items("Zone")
    for e, v, z in levels(zones):
        name = v["numberStr"]
        if name:
            check("zone levels " + name, math.dist(z, (0, ceiling)) < 0.05)
        poly1 = Polygon([mm(p) for p in v["polygonOutline"]])
        if name in rooms:
            check("zone " + name, poly1.symmetric_difference(Polygon(rooms[name])).area < 5)
        areas[name or "balcony"] = round(poly1.area / 1e6, 6)
    expected_levels = {
        "floor": (-screed - 220, -screed),
        "screed": (-screed, 0),
        "ceiling": (ceiling, ceiling + 220),
    }
    slab_levels = {}
    for e, s, z in levels(items("Slab")):
        if len(s["polygonOutline"]) > 10:
            role = "screed" if e == ids["screed"] else ("floor" if s["level"] < 0 else "ceiling")
            check(role + " levels", math.dist(z, expected_levels[role]) < 0.05)
            slab_levels[role] = [round(value, 2) for value in z]
            check(
                "slab " + str(s["level"]),
                Polygon([mm(v) for v in s["polygonOutline"]])
                .symmetric_difference(Polygon(outline))
                .area
                < 1,
            )
    check("all apartment slabs", slab_levels.keys() == expected_levels.keys())
    wp = [
        Polygon([mm(v) for v in x["coordinates"]]).buffer(0)
        for r in read(get("Wall"))
        for x in r.get("floorPlanPolygons", [])
    ]
    solid = unary_union(wp)
    check("П1 clear passage", solid.intersection(box(g.X_BEAR, p1_end, x0, p1_top)).area < 1)
    check(
        "П1 return and Д5 corner",
        solid.intersection(box(openings["Д5"][2], living_y, x0, p1_base)).area
        >= (x0 - openings["Д5"][2]) * (p1_base - living_y) - 1,
    )
    for name, points in rooms.items():
        check(name + " no wall intrusion", Polygon(points).intersection(solid).area < 5)
    fill = unary_union(
        [solid]
        + [Polygon(coords) for coords in rooms.values()]
        + [box(a, door_faces(k)[0], c, door_faces(k)[1]) for k, a, c, h in openings.values()]
    )
    region = box(5120, 3970, 11150, 8100).union(
        box(xn - g.T_ENTRY_W, 8100, 11150, 8565 + g.T_ENTRY)
    )
    check(
        "walls, rooms and cuts cover revised region within 0.1 mm",
        region.difference(fill.buffer(0.1)).is_empty,
    )
    values = [
        [round(p["dimensionValue"] * 1000, 2) for p in row["witnessPoints"][1:]]
        for row in call("GetDimensionData", {"elements": get("Dimension")})["dimensionsData"]
    ]
    for pts, off in [([p, q], o) for p, q, o in dims] + chains:
        expected = [math.dist(a, b1) for a, b1 in itertools.pairwise(pts)]
        match = next(
            (v for v in values if len(v) == len(expected) and math.dist(expected, v) < 0.05), None
        )
        check("dimension " + str(expected), match is not None)
        values.remove(match)
    report = {
        "checked": len(checks),
        "checks": checks,
        "doors": details,
        "slab_levels_mm": slab_levels,
        "kitchen_wall_mm": spans["right_kitchen"][0],
        "windows": {
            k: {"edges_mm": [a, c], "width_mm": c - a, "height_mm": h, "sill_mm": sills[k]}
            for k, (_, a, c, h) in windows.items()
        },
        "passage_mm": edge_y - passage_end,
        "corridor": {
            "dining_to_return_base_mm": dining_gap,
            "dining_to_return_inclusive_mm": dining_total,
            "return_mm": [x0 - lip_x, p1_end - p1_base, ceiling],
            "clear_mm": p1_top - p1_end,
            "d5_width_source": "расчётная, требуется обмер",
        },
        "zones_m2": areas,
        "flat_m2": round(sum(areas.values()) - areas["balcony"], 4),
        "project": str(target.name),
    }
    (HERE / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(len(checks), report["flat_m2"], details)


if __name__ == "__main__":
    verify()
