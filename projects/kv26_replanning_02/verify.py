"""Read back the saved design geometry, dimensions, openings and zones."""

import itertools
import json
import math

import variant as v
from edit import call, get, guard, items, mapping, mm, read
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from variant import HERE
from variant import measured as src


def verify():
    guard()
    v.check_sources()
    ids = mapping()
    old = json.loads((v.SOURCE / "ids.json").read_text())
    passed = []

    def check(label, ok):
        if not ok:
            raise RuntimeError(label)
        passed.append(label)

    for key, n in {
        "Wall": 29,
        "Door": 8,
        "Window": 4,
        "Zone": 8,
        "Dimension": len(v.dims) + len(v.chains),
        "Slab": 4,
    }.items():
        check(key, len(get(key)) == n)
    check("P2 removed", old["doors"]["П2"] not in get("Door"))
    check("1150 × 75 removed", old["walls"][v.removed] not in get("Wall"))
    check("Д4 removed", old["doors"]["Д4"] not in get("Door"))
    check(
        "П3 empty passage",
        read([ids["doors"]["П3"]])[0]["details"]["libPart"]["name"] == "Простой Проем Двери",
    )

    def shape(el):
        return unary_union(
            [Polygon(list(map(mm, p["coordinates"]))).buffer(0) for p in el["floorPlanPolygons"]]
        )

    def vertices(el):
        geom = call("Get3DGeometryOfElements", {"elements": [el]})["geometries3D"][0]
        return {
            tuple(round(p[t] * 1000, 3) for t in "xyz")
            for body in geom["bodies"]
            for p in body["vertices"]
        }

    for k, (p, q, _) in v.walls.items():
        d = read([ids["walls"][k]])[0]["details"]
        check(
            k + " location",
            math.dist(mm(d["begCoordinate"]), p) < 0.01
            and math.dist(mm(d["endCoordinate"]), q) < 0.01,
        )
        check(
            k + " thickness",
            math.dist([1000 * d[t] for t in ("begThickness", "endThickness")], v.spans[k]) < 0.01,
        )
    e = ids["walls"][v.wall_key]
    wall = read([e])[0]
    check(
        "solid wall in plan",
        shape(wall).symmetric_difference(box(v.west, 0, v.east, v.front)).area < 0.01,
    )
    check(
        "solid wall to ceiling",
        vertices(e) == set(itertools.product((v.west, v.east), (0, v.front), (0, v.ceiling))),
    )
    check(
        "closed and continuous", not wall["details"]["hasDoor"] and not wall["details"]["hasWindow"]
    )
    check("office width", v.west - v.x0 == 2000 and v.west - src.dining_end == 200)
    check("kitchen width", v.xt - v.east == 3890)
    check("D7 clearance", v.west - v.d7_right == 200 and v.d7_right - v.d7_left == 800)
    for k, (host, a, c, h) in v.openings.items():
        door = read([ids["doors"][k]])[0]["details"]
        w = ids["walls"][host]
        check(k + " owner", door["ownerElementId"] == w["elementId"])
        check(
            k + " opening",
            math.dist(
                (door["width"] * 1000, door["height"] * 1000, door["centerOffset"] * 1000),
                (c - a, h, abs((a + c) / 2 - v.walls[host][0][0])),
            )
            < 0.01,
        )
        if k == "Д7":
            check(k + " hinge and swing", all(door[f] == value for f, value in v.d7_flags.items()))
        ys = src.door_faces(host)
        if k == "П3":
            verts = vertices(w)
            check(
                "П3 clear from floor and header retained",
                min(x for x, y, z in verts) == a
                and set(itertools.product((a,), ys, (h, v.ceiling)))
                | set(itertools.product((c,), ys, (0, h)))
                <= verts
                and all(z >= h or x >= c for x, y, z in verts),
            )
            check(
                "600 mm return in plan",
                shape(read([w])[0]).symmetric_difference(box(c, v.yk, src.xr, v.front)).area < 0.01
                and src.xr - c == 600,
            )
        else:
            check(k + " eight corners", set(itertools.product((a, c), ys, (0, h))) <= vertices(w))
        check(k + " plan cut", shape(read([w])[0]).intersection(box(a, ys[0], c, ys[1])).area < 0.1)
    for k, (owner, a, c, h) in src.windows.items():
        window = read([ids["windows"][k]])[0]["details"]
        check(
            k + " retained",
            ids["windows"][k] == old["windows"][k]
            and math.dist(
                [window[t] * 1000 for t in ("width", "height", "sillHeight", "centerOffset")],
                [c - a, h, src.sills[k], src.window_offset(k)],
            )
            < 0.01,
        )
        vs = vertices({"elementId": window["ownerElementId"]})
        end = owner == "end"
        check(
            k + " cut",
            all(
                ((y, x, z) if end else (x, y, z)) in vs
                for x in (a, c)
                for y in (0, -v.g.T_END if end else -v.g.T_FACADE)
                for z in (src.sills[k], src.sills[k] + h)
            ),
        )
    solid = unary_union([shape(r) for r in read(get("Wall")) if r["details"]["height"] > 1.0])
    check(
        "1385 mm clear in plan",
        solid.intersection(box(v.cut_start, v.yk, v.passage_end, v.front)).area < 0.01
        and v.passage_end - v.cut_start == 1385,
    )
    check(
        "685 mm to ceiling",
        vertices(ids["walls"]["kitchen_n_left"])
        == set(itertools.product((v.east, v.cut_start), (v.yk, v.front), (0, v.ceiling)))
        and v.cut_end - v.cut_start == 685,
    )
    check(
        "1120 x 275 projection",
        vertices(ids["walls"]["duct_top"])
        == set(
            itertools.product((v.cut_start - 1120, v.cut_start), (v.yk - 275, v.yk), (0, v.ceiling))
        ),
    )
    zones = {}
    for e, d in items("Zone"):
        k = d["numberStr"]
        if not k:
            continue
        poly = Polygon(list(map(mm, d["polygonOutline"])))
        zones[k] = poly
        check(k + " name", d["name"] == v.names[k])
        check(k + " area and boundary", poly.symmetric_difference(Polygon(v.rooms[k])).area < 5)
        check(k + " walls", solid.intersection(poly).area < 5)
        bb = call("Get3DBoundingBoxes", {"elements": [e]})["boundingBoxes3D"][0]["boundingBox3D"]
        check(k + " levels", math.dist([bb["zMin"], bb["zMax"]], [0, 2.6]) < 1e-5)
    check("all rooms", zones.keys() == v.rooms.keys())
    check(
        "zones do not overlap",
        abs(sum(p.area for p in zones.values()) - unary_union(list(zones.values())).area) < 0.01,
    )
    covered = unary_union(
        [
            solid,
            *zones.values(),
            *[
                box(left, v.walls[host][0][1], right, v.front)
                for host, left, right, h in [v.openings["Д7"]]
            ],
        ]
    )
    check(
        "office and kitchen coverage",
        box(v.x0, 0, v.xt, v.front).difference(covered.buffer(0.01)).is_empty,
    )
    dims = call("GetDimensionData", {"elements": get("Dimension")})["dimensionsData"]
    actual = {
        tuple(mm(p["coordinate"]) for p in d["witnessPoints"]): [
            1000 * p["dimensionValue"] for p in d["witnessPoints"][1:]
        ]
        for d in dims
    }
    for coords, _ in [([a, b], off) for a, b, off in v.dims] + v.chains:
        points = tuple(tuple(round(z, 3) for z in pair) for pair in coords)
        expect = [math.dist(a, b) for a, b in itertools.pairwise(coords)]
        check(
            "dimensions " + str(points),
            points in actual and math.dist(actual[points], expect) < 0.05,
        )
    before = Polygon(src.rooms[v.kitchen]).area / 1e6
    report = {
        "project": v.target.name,
        "checks": len(passed),
        "areas_m2": v.areas,
        "office_clear_mm": [v.width, v.depth],
        "wall_mm": v.thickness,
        "offset_mm": src.window_x - v.west,
        "door_mm": [v.d7_right - v.d7_left, v.openings["Д7"][3]],
        "kitchen_increase_m2": round(v.areas[v.kitchen] - before, 5),
        "kitchen_passage_width_mm": v.passage_end - v.cut_start,
        "kitchen_passage_sections_width_height_mm": [
            [v.cut_end - v.cut_start, v.ceiling],
            [v.passage_end - v.cut_end, v.passage_h],
        ],
        "verified": passed,
    }
    (HERE / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(len(passed), "checks. Office", v.areas[v.office], "kitchen", v.areas[v.kitchen])


if __name__ == "__main__":
    verify()
