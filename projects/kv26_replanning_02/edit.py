"""Operate solely on the measured layout 02 copy saved in Archicad."""

import json
import math
import re
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import variant as v
from ac import AC
from build import GENERAL_HEIGHT, LAYER, ZONE_CATEGORY, Builder, poly, pt
from shapely.geometry import Point, Polygon
from variant import HERE, ceiling, chains, dims, names, openings, rooms, tags, target

ac = AC()
call = ac.tapir


def guard():
    if Path(call("GetProjectInfo")["projectPath"]).resolve() != target:
        raise RuntimeError("Wrong Archicad document")


guard()
b = Builder(ac)


def checked(cmd, args):
    result = call(cmd, args)
    errors = [r for r in result.get("executionResults", []) if not r.get("success")]
    if errors:
        raise RuntimeError((cmd, errors))
    return result


def get(kind):
    return call("GetElementsByType", {"elementType": kind})["elements"]


def read(es):
    if not es:
        return []
    return call("GetDetailsOfElements", {"elements": es})["detailsOfElements"]


def items(kind):
    es = get(kind)
    return [(e, r["details"]) for e, r in zip(es, read(es), strict=True)]


def layer(names, hide):
    call(
        "CreateLayers",
        {
            "layerDataArray": [{"name": n, "isHidden": hide} for n in names],
            "overwriteExisting": True,
        },
    )


def mm(v):
    return tuple(round(v[k] * 1000, 3) for k in "xy")


def mapping():
    return json.loads((HERE / "ids.json").read_text())


def sync_d7():
    kind, selected = "doors", ["Д7"]
    parts = openings
    if selected is not None:
        parts = {key: parts[key] for key in selected}
    suffix = "Door" if kind == "doors" else "Window"
    guard()
    ids = mapping()
    # A and B can differ from the dimensions used by the library object's wallhole script.
    # Synchronize project parts, then remove temporary favourites.
    with tempfile.TemporaryDirectory(prefix="kv26-") as directory:
        folder = Path(directory)
        names = {k: "KV26_" + folder.name[-6:] + "_" + k[1:] for k in parts}
        rows = [dict(ids[kind][k], favorite=n) for k, n in names.items()]
        checked("CreateFavoritesFromElements", {"favoritesFromElements": rows})
        try:
            call("ExportFavorites", {"path": directory, "names": list(names.values())})
            for k, n in names.items():
                (file,) = (folder / "AddPars").glob("*" + n + " - *" + suffix + ".gsm.xml")
                root = ET.parse(file)
                vals = {
                    x.get("Name"): float(x.findtext("Value"))
                    for x in root.iter("Length")
                    if x.findtext("Value")
                }
                _, a, c, h = parts[k]
                assert abs(vals["A"] - (c - a) / 1000) < 1e-5 and abs(vals["B"] - h / 1000) < 1e-5
                content = file.read_text()
                for axis, field in [("A", "width"), ("B", "height")]:
                    delta = vals[axis] - vals["ac_wallhole_" + field]
                    params = [
                        "ac_" + p + "_" + field
                        for p in ("wallhole", "reveal", "unit", "leaf", "egress")
                    ]
                    if axis == "A":
                        params += ["gs_leaf_panel_width"]
                    for name in params:
                        if name not in vals or vals[name] <= 0:
                            continue
                        new = f"{vals[name] + delta:.8f}"
                        content, count = re.subn(
                            r'(<Length Name="' + name + r'">.*?<Value>)([.0-9]+)',
                            lambda m, new=new: m[1] + new,
                            content,
                            flags=re.DOTALL,
                        )
                        assert count == 1
                file.write_text(content)
                print(
                    k,
                    vals["ac_wallhole_width"],
                    vals["ac_wallhole_height"],
                    "->",
                    vals["A"],
                    vals["B"],
                )
            call("ImportFavorites", {"path": directory, "conflictPolicy": "Overwrite"})
            checked("ApplyFavoritesToElements", {"favoritesToApply": rows})
        finally:
            checked("DeleteFavorites", {"favorites": list(names.values())})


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


def zones(selected=None):
    targets = rooms if selected is None else {k: rooms[k] for k in selected}
    guard()
    cat = b.attribute("ZoneCategory", ZONE_CATEGORY)["attributeId"]
    old = [e for e, v in items("Zone") if v["numberStr"] in targets]
    assert len(old) == len(targets)
    data = []
    for k, p in targets.items():
        assert Polygon(p).contains(Point(tags[k]))
        data.append(
            {
                "name": names[k],
                "numberStr": k,
                "categoryAttributeId": cat,
                "floorIndex": 0,
                "stampPosition": pt(tags[k]),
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
    edits = []
    for e, val in items("Text"):
        x, y = mm(val["position"])
        for key in targets:
            ox, oy = v.g.TAGS[key]
            if x not in (ox, tags[key][0]) or abs(y - oy) > 360:
                continue
            if val["text"] == key:
                text, dy = key, 212.5
            elif "м²" in val["text"]:
                text, dy = f"{v.areas[key]:.1f}".replace(".", ",") + " м²", -212.5
            elif val["text"] in (names[key], v.g.ROOMS[key]["name"]):
                text, dy = names[key], 0
            else:
                continue
            edits.append(
                dict(e, text=text, coordinate=dict(pt((tags[key][0], tags[key][1] + dy)), z=0))
            )
    assert len(edits) == 3 * len(targets)
    checked("ModifyTexts", {"textsWithDetails": edits})


def build_layout():
    guard()
    v.check_sources()
    manifest = HERE / "ids.json"
    if manifest.exists():
        raise RuntimeError("Layout already initialized")
    ids = json.loads((v.SOURCE / "ids.json").read_text())
    ws, ds = ids["walls"], ids["doors"]
    for key in [v.wall_key, "dining_n", "kitchen_n", v.removed]:
        details = read([ws[key]])[0]["details"]
        p, q, _ = v.measured.walls[key]
        assert mm(details["begCoordinate"]) == p and mm(details["endCoordinate"]) == q
    assert read([ds["П2"]])[0]["details"]["ownerElementId"] == ws[v.removed]["elementId"]
    assert len(get("Door")) == 8
    checked("DeleteElements", {"elements": [ds.pop("П2")]})
    checked("DeleteElements", {"elements": [ws.pop(v.removed)]})
    changes = [
        dict(ws[k], begCoordinate=pt(p), endCoordinate=pt(q), thickness=t / 1000)
        for k, (p, q, t) in v.changes.items()
        if k not in ("kitchen_n_left", "kitchen_n")
    ]
    checked("ModifyWalls", {"wallsWithDetails": changes})
    split_wall(ids)
    open_kitchen(ids)
    key, left, right, h = openings["Д7"]
    spec = dict(
        ownerWallId=ws[key]["elementId"],
        centerOffset=((left + right) / 2 - v.x0) / 1000,
        width=(right - left) / 1000,
        height=h / 1000,
        sillHeight=0,
        libraryPartName="Однопольная Дверь",
        **v.d7_flags,
    )
    (ds["Д7"],) = call("CreateDoors", {"doorsData": [spec]})["elements"]
    assert "elementId" in ds["Д7"]
    manifest.write_text(json.dumps(ids, ensure_ascii=False, indent=2) + "\n")
    sync_d7()


def split_wall(ids):
    """Remove only the wall from the duct face up to the reveal, keeping D4 on its host."""
    guard()
    v.check_sources()
    ws = ids["walls"]
    assert "kitchen_n_left" not in ws
    host = ws["kitchen_n"]
    door = ids["doors"]["Д4"]
    original, opening = [r["details"] for r in read([host, door])]
    assert opening["ownerElementId"] == host["elementId"]
    assert mm(original["begCoordinate"])[0] in (v.east, v.measured.partition_x)
    assert mm(original["endCoordinate"]) == (v.measured.xr, v.yk)
    assert abs(original["begThickness"] - 0.075) < 1e-6
    _, left, right, _ = v.measured.openings["Д4"]
    assert abs(opening["width"] * 1000 - (right - left)) < 0.01
    at_jamb = dict(door, centerOffset=(right - left) / 2000)
    checked("ModifyDoors", {"doorsWithDetails": [at_jamb]})
    checked("ModifyWalls", {"wallsWithDetails": [dict(host, begCoordinate=pt((left, v.yk)))]})
    checked("ModifyDoors", {"doorsWithDetails": [at_jamb]})
    start, end, width = v.changes["kitchen_n_left"]
    data = b.wall_data(start, end, width, "partition", ceiling)
    data["buildingMaterialId"] = original["buildingMaterialId"]
    (new,) = call("CreateWalls", {"wallsData": [data]})["elements"]
    b.set_layer([new["elementId"]], "partition")
    ws["kitchen_n_left"] = new
    (HERE / "ids.json").write_text(json.dumps(ids, ensure_ascii=False, indent=2) + "\n")


def annotations():
    guard()
    layer([LAYER["zone"]], False)
    try:
        zones([v.office, v.kitchen])
        dimensions()
    finally:
        layer([LAYER["zone"], LAYER["hotspot"], LAYER["ceiling"]], True)


def open_kitchen(ids):
    guard()
    v.check_sources()
    door = ids["doors"]["Д4"]
    wall = ids["walls"]["kitchen_n"]
    d, w = [r["details"] for r in read([door, wall])]
    assert d["ownerElementId"] == wall["elementId"]
    assert mm(w["begCoordinate"]) == (9850, 4290)
    assert (d["width"], d["height"], d["centerOffset"]) == (0.7, 2, 0.35)
    library = read([ids["doors"]["П1"]])[0]["details"]["libPart"]["name"]
    assert library == "Простой Проем Двери"
    checked("DeleteElements", {"elements": [door]})
    spec = dict(
        ownerWallId=wall["elementId"],
        libraryPartName=library,
        **{k: d[k] for k in ("width", "height", "centerOffset", "sillHeight")},
    )
    (passage,) = call("CreateDoors", {"doorsData": [spec]})["elements"]
    assert "elementId" in passage, passage
    ids["doors"].pop("Д4")
    ids["doors"]["П3"] = passage
    (HERE / "ids.json").write_text(json.dumps(ids, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    build_layout()
    annotations()
