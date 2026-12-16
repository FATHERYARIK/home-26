"""Regenerate changed zones, dimension chains and plan text on the surveyed copy."""

import math
import time

from plan import (
    HERE,
    ceiling,
    chains,
    dims,
    duct_front,
    duct_left,
    duct_right,
    g,
    rooms,
    top,
    xx,
    yk,
    yt,
)

# isort: split
# The local plan module sets up the paths of the Archicad client and original builder.
from build import GENERAL_HEIGHT, LAYER, ZONE_CATEGORY, poly, pt
from revise import ac, b, call, checked, get, guard, items, layer, mapping, mm, read
from shapely.geometry import Point, Polygon


def zones(selected=None):
    targets = rooms if selected is None else {k: rooms[k] for k in selected}
    guard()
    cat = b.attribute("ZoneCategory", ZONE_CATEGORY)["attributeId"]
    old = [e for e, v in items("Zone") if v["numberStr"] in targets]
    assert len(old) == len(targets)
    data = []
    for k, p in targets.items():
        assert Polygon(p).contains(Point(g.TAGS[k]))
        data.append(
            {
                "name": g.ROOMS[k]["name"],
                "numberStr": k,
                "categoryAttributeId": cat,
                "floorIndex": 0,
                "stampPosition": pt(g.TAGS[k]),
                "geometry": {"polygonCoordinates": poly(p)},
            }
        )
    created = call("CreateZones", {"zonesData": data})["elements"]
    assert len(created) == len(data) and all("elementId" in x for x in created)
    b.set_layer([r["elementId"] for r in created], "zone")
    prop = ac.api(
        "GetPropertyIds", {"properties": [{"type": "BuiltIn", "nonLocalizedName": GENERAL_HEIGHT}]}
    )["properties"][0]["propertyId"]
    ac.api(
        "SetPropertyValuesOfElements",
        {
            "elementPropertyValues": [
                dict(
                    z,
                    propertyId=prop,
                    propertyValue={"type": "length", "status": "normal", "value": ceiling / 1000},
                )
                for z in created
            ]
        },
    )
    # Archicad's zone default can add a floor offset above the story elevation.
    boxes = call("Get3DBoundingBoxes", {"elements": created})["boundingBoxes3D"]
    moves = [
        dict(z, moveVector={"x": 0, "y": 0, "z": -bb["boundingBox3D"]["zMin"]})
        for z, bb in zip(created, boxes, strict=True)
        if abs(bb["boundingBox3D"]["zMin"]) > 1e-6
    ]
    if moves:
        checked("MoveElements", {"elementsWithMoveVectors": moves})
    checked("DeleteElements", {"elements": old})
    call("UpdateZones", {})
    labels = []
    for e, v in items("Text"):
        for k, p in targets.items():
            if "м²" in v["text"] and mm(v["position"])[0] == g.TAGS[k][0]:
                labels.append(
                    dict(e, text=f"{Polygon(p).area / 1e6:.1f}".replace(".", ",") + " м²")
                )
    assert len(labels) == len(targets)
    checked("ModifyTexts", {"textsWithDetails": labels})
    lines = {"26-33": ((duct_left, duct_front), (duct_right, yk)), "38": ((5120, top), (xx, yt))}
    updated = [lines[k] for k in targets if k in lines]
    if not updated:
        return
    oldlines = [
        e for e, v in items("Line") if any(mm(v["endCoordinate"])[1] == q[1] for p, q in updated)
    ]
    assert len(oldlines) == len(updated)
    checked("DeleteElements", {"elements": oldlines})
    call(
        "CreateLineElements",
        {
            "linesData": [
                {
                    "begCoordinate": pt(p),
                    "endCoordinate": pt(q),
                    "floorInd": 0,
                    "layerIndex": b.layer_index("annotation"),
                }
                for p, q in updated
            ]
        },
    )


def dimensions():
    guard()
    layer([LAYER["dimension"], LAYER["hotspot"]], False)
    old = {}
    for kind, layerkey in [("Dimension", "dimension"), ("Hotspot", "hotspot")]:
        es = get(kind)
        old[kind] = [
            e
            for e, r in zip(es, read(es), strict=True)
            if r["layerIndex"] == b.layer_index(layerkey)
        ]
    all_dims = [([p, q], off) for p, q, off in dims] + chains
    points = sorted({p for points, _ in all_dims for p in points})
    created = call(
        "CreateHotspots",
        {
            "hotspotsData": [
                {"position": pt(p), "floorInd": 0, "layerIndex": b.layer_index("hotspot")}
                for p in points
            ]
        },
    )["elements"]
    refs = dict(zip(points, created, strict=True))
    data = []
    for pts, off in all_dims:
        (x, y), (x2, y2) = pts[0], pts[-1]
        length = math.dist(pts[0], pts[-1])
        dx, dy = (x2 - x) / length, (y2 - y) / length
        data.append(
            {
                "referencePoint": pt((x - off * dy, y + off * dx)),
                "direction": {"x": dx, "y": dy},
                "floorIndex": 0,
                "witnessPoints": [refs[p] for p in pts],
            }
        )
    result = call("CreateAssociativeDimensions", {"dimensionsData": data})["elements"]
    assert len(result) == len(data) and all("elementId" in r for r in result)
    b.set_layer([r["elementId"] for r in result], "dimension")
    for es in old.values():
        if es:
            checked("DeleteElements", {"elements": es})
    print("Dimensions", len(result))


def preview():
    guard()
    layer([LAYER["ceiling"], LAYER["zone"], LAYER["hotspot"]], True)
    ids = mapping()["walls"]
    for name, es in [
        ("plan", get("Wall")),
        ("hall", [ids[k] for k in ["entry", "wet_s", "kitchen_n", "hall_n"]]),
        (
            "bath_wc",
            [ids[k] for k in ["bath_n", "wet_s", "wc_bath"]]
            + [e for e, v in items("Wall") if mm(v["begCoordinate"]) == (4630, 8500)],
        ),
        (
            "revised",
            [ids[k] for k in ["right", "entry", "kitchen_n"]]
            + [e for e, v in items("Wall") if mm(v["begCoordinate"]) == (4630, 8500)],
        ),
    ]:
        call("FitInWindow", {"elements": es})
        call("RebuildView")
        time.sleep(0.6)
        call("SaveCurrentWindowAsImage", {"imageFilePath": str(HERE / (name + ".png"))})


if __name__ == "__main__":
    import sys

    for arg in sys.argv[1:]:
        {"zones": zones, "dims": dimensions, "preview": preview}[arg]()
