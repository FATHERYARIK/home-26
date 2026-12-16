"""Apply the measured geometry to one named working copy only."""

import re
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from plan import (
    HERE,
    door_offset,
    edge_y,
    g,
    json,
    openings,
    outline,
    p1_end,
    p1_top,
    passage_end,
    sills,
    spans,
    walls,
    window_offset,
    windows,
    yk,
)

# isort: split
# The local plan module sets up the paths of the Archicad client and original builder.
from ac import AC
from build import LAYER, Builder, plan_view, poly, pt

target = HERE / "kv26_asbuilt.pln"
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


def capture():
    guard()
    f = HERE / "ids.json"
    if f.exists():
        raise RuntimeError("Already mapped")
    wallids = {}
    refs = {w.key: w.p1 for w in g.WALLS}
    refs.update(
        shaft=(5120, 7405),
        duct_top=(8075, 3970),
        duct_bottom=(7545, 0),
        kitchen_partition=(7460, 4280),
    )
    ws = items("Wall")
    for key in walls:
        if key == "kitchen_window_side":
            continue
        (w,) = [e for e, r in ws if mm(r["begCoordinate"]) == refs[key]]
        wallids[key] = w
    ds = items("Door")
    dids = {}
    for k, (owner, *_) in openings.items():
        door = next(z for z in g.DOORS if z.mark == k)
        (entry,) = [
            e
            for e, r in ds
            if r["ownerElementId"] == wallids[owner]["elementId"]
            and abs(r["centerOffset"] * 1000 - abs((door.a + door.b) / 2 - refs[owner][0])) < 0.01
        ]
        dids[k] = entry
    (dids["П2"],) = [
        e for e, r in ds if r["ownerElementId"] == wallids["kitchen_partition"]["elementId"]
    ]
    winids = {
        k: next(e for e, v in items("Window") if v["centerOffset"] == offset)
        for k, offset in [("ОК1", 1.16), ("ОК2", 11.16), ("ОК3", 6.2075), ("ОК4", 2.625)]
    }
    f.write_text(
        json.dumps(
            {"walls": wallids, "windows": winids, "doors": dids}, indent=2, ensure_ascii=False
        )
    )


def mapping():
    return json.loads((HERE / "ids.json").read_text())


def prep():
    guard()
    call("ChangeWindow", {"navigatorItemId": plan_view(ac)})
    attrs = call("GetAttributesByType", {"attributeType": "Layer"})["attributes"]
    survey = [v for v in attrs if v["name"].startswith("КВ26 - Обмер ")]
    assert len(survey) == 7
    layer(
        [v["name"] for v in survey]
        + [LAYER[k] for k in ("dimension", "hotspot", "ceiling", "zone")],
        False,
    )
    # Only generated survey overlays in this copy. Old PLN keeps them with original GUIDs.
    indices = {x["index"] for x in survey}
    for kind in ("Dimension", "Hotspot", "Text", "PolyLine"):
        es = get(kind)
        old = [e for e, r in zip(es, read(es), strict=True) if r["layerIndex"] in indices]
        if old:
            checked("DeleteElements", {"elements": old})
    layer([v["name"] for v in survey], True)


def modify():
    guard()
    ids = mapping()
    if "kitchen_window_side" not in ids["walls"]:
        p, q, _ = walls["kitchen_window_side"]
        (new,) = call(
            "CreateWalls",
            {"wallsData": [b.wall_data(p, q, spans["kitchen_window_side"][0], "partition")]},
        )["elements"]
        b.set_layer([new["elementId"]], "partition")
        ids["walls"]["kitchen_window_side"] = new
        (HERE / "ids.json").write_text(json.dumps(ids, ensure_ascii=False, indent=2))
    changes = []
    for k, (p, q, _) in walls.items():
        t1, t2 = spans[k]
        row = dict(ids["walls"][k], begCoordinate=pt(p), endCoordinate=pt(q), thickness=t1 / 1000)
        if abs(t1 - t2) > 0.001:
            row["geometryType"] = "Trapezoid"
        if k in {"kitchen_partition", "kitchen_window_side"}:
            row["geometryType"] = "Straight"
        changes.append(row)
    checked("ModifyWalls", {"wallsWithDetails": changes})
    setts = [
        dict(
            ids["walls"][k],
            details={"typeSpecificDetails": {"begThickness": t1 / 1000, "endThickness": t2 / 1000}},
        )
        for k, (t1, t2) in spans.items()
        if abs(t1 - t2) > 0.001
    ]
    checked("SetDetailsOfElements", {"elementsWithDetails": setts})
    slab = [
        dict(e, polygonOutline=poly(outline))
        for e, v in items("Slab")
        if len(v["polygonOutline"]) > 10 and not v["holes"]
    ]
    assert len(slab) == 2 + int("screed" in ids)
    checked("ModifySlabs", {"slabsWithDetails": slab})
    doors = [
        dict(
            ids["doors"]["П1"],
            centerOffset=(walls["bear"][0][1] - (p1_end + p1_top) / 2) / 1000,
            width=(p1_top - p1_end) / 1000,
        ),
        dict(
            ids["doors"]["П2"],
            centerOffset=(yk - (edge_y + passage_end) / 2) / 1000,
            width=(edge_y - passage_end) / 1000,
        ),
    ]
    for k, (key, a, c, h) in openings.items():
        doors.append(
            dict(
                ids["doors"][k],
                centerOffset=door_offset(key, a, c) / 1000,
                width=(c - a) / 1000,
                height=h / 1000,
            )
        )
    checked("ModifyDoors", {"doorsWithDetails": doors})
    print("Updated wall, slab and door parameters")


def corridor():
    """Update the corridor and its adjoining walls, including existing returns."""
    guard()
    ids = mapping()
    new = {
        "living_outer": "bearing",
        "bear_cap": "bearing",
        "bear_living": "bearing",
        "corr_lip": "partition",
    }
    prior = ["corr_n", "corr_w", "bear", "living_n"]
    a, c = openings["Д5"][1:3]
    moves = [
        dict(
            ids["doors"]["Д5"],
            centerOffset=((a + c) / 2 - walls["living_n"][0][0]) / 1000,
            width=(c - a) / 1000,
        ),
        dict(
            ids["doors"]["П1"],
            centerOffset=(walls["bear"][0][1] - (p1_end + p1_top) / 2) / 1000,
            width=(p1_top - p1_end) / 1000,
        ),
    ]
    # Keep hosted parts within the wall segment when shortening the hosts.
    host = read([ids["walls"]["bear"]])[0]["details"]
    if mm(host["endCoordinate"])[1] <= p1_end:
        checked("ModifyDoors", {"doorsWithDetails": moves})
    changes = []
    for k in prior + [name for name in new if name in ids["walls"] and name != "bear_cap"]:
        p, q, _ = walls[k]
        row = dict(
            ids["walls"][k], begCoordinate=pt(p), endCoordinate=pt(q), thickness=spans[k][0] / 1000
        )
        if abs(spans[k][0] - spans[k][1]) > 0.001:
            row["geometryType"] = "Trapezoid"
        changes.append(row)
    checked("ModifyWalls", {"wallsWithDetails": changes})
    checked("ModifyDoors", {"doorsWithDetails": moves})
    for k, kind in new.items():
        if k in ids["walls"]:
            continue
        p, q, _ = walls[k]
        data = b.wall_data(p, q, spans[k][0], kind)
        (element,) = call("CreateWalls", {"wallsData": [data]})["elements"]
        b.set_layer([element["elementId"]], kind)
        ids["walls"][k] = element
        (HERE / "ids.json").write_text(json.dumps(ids, ensure_ascii=False, indent=2) + "\n")
        if abs(spans[k][0] - spans[k][1]) > 0.001:
            checked("ModifyWalls", {"wallsWithDetails": [dict(element, geometryType="Trapezoid")]})
    settings = []
    for k in [*prior, *new]:
        u, v = spans[k]
        if abs(u - v) > 0.001:
            settings.append(
                dict(
                    ids["walls"][k],
                    details={
                        "typeSpecificDetails": {"begThickness": u / 1000, "endThickness": v / 1000}
                    },
                )
            )
    checked("SetDetailsOfElements", {"elementsWithDetails": settings})
    library("doors", ["Д5"])
    if "d5_note" in ids:
        checked(
            "ModifyTexts",
            {"textsWithDetails": [dict(ids["d5_note"], text=f"Д5 ≈ {c - a:.0f} мм по расчёту")]},
        )


def bedroom():
    guard()
    ids = mapping()
    window_update(["ОК1", "ОК2"])
    key, left, right, height = openings["Д6"]
    update = dict(
        ids["doors"]["Д6"],
        centerOffset=door_offset(key, left, right) / 1000,
        width=(right - left) / 1000,
        height=height / 1000,
    )
    checked("ModifyDoors", {"doorsWithDetails": [update]})
    library("doors", ["Д6"])


def window_update(selected=None):
    guard()
    ids = mapping()
    updates = [
        dict(
            ids["windows"][k],
            centerOffset=window_offset(k) / 1000,
            height=h / 1000,
            sillHeight=sills[k] / 1000,
            width=(x2 - x1) / 1000,
        )
        for k, (_, x1, x2, h) in windows.items()
        if selected is None or k in selected
    ]
    checked("ModifyWindows", {"windowsWithDetails": updates})
    library("windows", selected)


def library(kind="doors", selected=None):
    parts = openings if kind == "doors" else windows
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


def live_holes():
    ids = mapping()
    for k in ["entry", "wet_s", "kitchen_n"]:
        bodies = call("Get3DGeometryOfElements", {"elements": [ids["walls"][k]]})["geometries3D"][
            0
        ]["bodies"]
        coords = {
            tuple(round(v[p] * 1000, 3) for p in "xyz") for body in bodies for v in body["vertices"]
        }
        print(k, sorted(coords)[:34])


if __name__ == "__main__":
    import sys

    for arg in sys.argv[1:]:
        {
            "capture": capture,
            "prep": prep,
            "modify": modify,
            "corridor": corridor,
            "bedroom": bedroom,
            "library": library,
            "windows": window_update,
            "holes": live_holes,
        }[arg]()
