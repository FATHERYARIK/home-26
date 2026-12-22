"""Area light sources co-located with the visible flush diffusers."""

import math

from furnish import HERE, attr, c, check, elements, guard, json, layers, switch
from layout import det, items
from shapely.geometry import box

mapfile = HERE / "lights.json"


def schedule():
    rows = []
    for code, room, title, k, lm, pts, *levels, scenes in det.lines + det.vertical:
        wall = code in {row[0] for row in det.vertical}
        for n, part in enumerate(items["led-" + code]["parts"]):
            if not part["mat"].startswith("glow"):
                continue
            x, y, z0, w, d, h = part["q"]
            centre = [x + w / 2, y + d / 2, z0 - 2]
            width, depth = w, d
            rx = rz = 0
            if wall:
                direction = 1 if code == "В2" else -1
                centre = [x + w / 2 + direction * 6, y + d / 2, z0 + h / 2]
                width, depth = d, h
                rx = math.pi / 2
                rz = -direction * math.pi / 2
            intensity = round(min(100, max(4, lm * max(width, depth) / 1000 / 42)))
            values = {
                "iC4dDetAreaShape": 2,
                "bLinkAreaSizes": False,
                "c4dDetAreaX": width / 1000,
                "c4dDetAreaY": depth / 1000,
                "gs_color_green": {2700: 0.75, 3000: 0.815, 3500: 0.885}[k],
                "gs_color_blue": {2700: 0.48, 3000: 0.60, 3500: 0.73}[k],
                "gs_light_intensity": intensity,
                "bShow3D": False,
                "bDetShowFalloff": False,
                "rotAngleX": rx,
                "rotAngleZ": rz,
            }
            rows.append(
                {
                    "code": code,
                    "room": room,
                    "title": title,
                    "origin": centre,
                    "params": values,
                    "length": max(width, depth),
                    "kelvin": k,
                    "flux_per_m": lm,
                    "scenes": scenes,
                    "rect": part["q"],
                    "wall": wall,
                }
            )
    return rows


def generate():
    guard()
    rows = schedule()
    existing = json.loads(mapfile.read_text()) if mapfile.exists() else []
    assert {r["elementId"]["guid"] for r in existing} == {
        r["elementId"]["guid"] for r in elements("Lamp")
    }
    pending = existing.copy()
    full = rows
    for row in full:
        match = next(
            (
                r
                for r in pending
                if {**r, "scenes": row["scenes"]} == {**row, "elementId": r["elementId"]}
            ),
            None,
        )
        if match:
            row["elementId"] = match["elementId"]
            pending.remove(match)
    rows = [r for r in full if "elementId" not in r]
    if not rows:
        mapfile.write_text(json.dumps(full, indent=1, ensure_ascii=False))
        assert not pending
        return
    assert all(r["code"].startswith("К") or r["code"] == "П3" for r in pending)
    print("Renewing", len(pending), "from previous file. New and changed", len(rows))
    switch([layers["N"]], False)
    es = c(
        "CreateLamps",
        {
            "lampsData": [
                {
                    "libraryPartName": "Светящаяся Поверхность",
                    "coordinates": dict(zip("xyz", [s / 1000 for s in row["origin"]])),
                    "lightIsOn": True,
                    "floorIndex": 0,
                }
                for row in rows
            ]
        },
    )["elements"]
    assert all("elementId" in e for e in es)
    for row, e in zip(rows, es, strict=True):
        row.update(e)

    check(
        c(
            "SetGDLParametersOfElements",
            {
                "elementsWithGDLParameters": [
                    {
                        "elementId": row["elementId"],
                        "gdlParameters": [
                            {
                                "name": key,
                                "value": math.degrees(value)
                                if key.startswith("rotAngle")
                                else value,
                            }
                            for key, value in row["params"].items()
                        ],
                    }
                    for row in rows
                ]
            },
        )
    )
    idx = next(r["index"] for r in attr("Layer") if r["name"] == layers["N"])
    check(
        c(
            "SetDetailsOfElements",
            {"elementsWithDetails": [dict(**e, details={"layerIndex": idx}) for e in es]},
        )
    )
    if pending:
        check(c("DeleteElements", {"elements": [{"elementId": r["elementId"]} for r in pending]}))
    mapfile.write_text(json.dumps(full, indent=1, ensure_ascii=False))
    switch([layers["N"]], True)
    print(c("SaveProject"))


def test():
    guard()
    rows = json.loads(mapfile.read_text())
    es = [{"elementId": r["elementId"]} for r in rows]
    assert len(es) == len(elements("Lamp")) == len(schedule())
    assert all(
        a == {**b, "elementId": a["elementId"]} for a, b in zip(rows, schedule(), strict=True)
    )
    info = c("GetDetailsOfElements", {"elements": es})["detailsOfElements"]
    gdl = c("GetGDLParametersOfElements", {"elements": es})["gdlParametersOfElements"]
    errors = []
    for row, d, p in zip(rows, info, gdl, strict=True):
        a = d["details"]
        assert (
            d["type"] == "Lamp"
            and a["lightIsOn"]
            and a["libPart"]["name"] == "Светящаяся Поверхность"
        )
        assert math.dist([a["origin"][k] * 1000 for k in "xyz"], row["origin"]) < 0.1
        actual = {v["name"]: v["value"] for v in p["parameters"]}
        for k, val in row["params"].items():
            if abs(val - actual[k]) > 0.001:
                errors.append([row["code"], k, val, actual[k]])
    print("Sources", len(rows), "GDL mismatches", len(errors), errors[:7])
    assert not errors
    for code, *_ in det.lines:
        branches = [
            box(x, y, x + w, y + d)
            for x, y, z, w, d, h in [r["rect"] for r in rows if r["code"] == code]
        ]
        if len(branches) > 1:
            assert branches[0].intersection(branches[1]).length == 42, code
    print("Line joints checked")


if __name__ == "__main__":
    if not mapfile.exists():
        generate()
    test()
