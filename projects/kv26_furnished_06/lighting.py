"""Area light sources co-located with the visible flush diffusers."""

import math

from furnish import HERE, attr, c, check, elements, guard, json, layers, switch
from layout import det, items
from shapely.geometry import box

mapfile = HERE / "lights.json"


def set_level(row, index):
    light = round(row["rated_lm"] * row["scenes"][index] / 100, 3)
    row["params"].update(
        gs_light_intensity=100 if light else 0,
        c4dGenIntensity=100 if light else 0,
        photoIntensityLumen=light,
    )


def schedule(index=1):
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
                "gs_color_green": {2200: 0.61, 2700: 0.75, 3000: 0.815, 3500: 0.885}[k],
                "gs_color_blue": {2200: 0.30, 2700: 0.48, 3000: 0.60, 3500: 0.73}[k],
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
    from atelier import SPOTS

    for code, room, title, at, aim, deg, lm, scenes in SPOTS:
        a = [*at[:2], at[2] - 59]
        origin = [pos + 107 * (dest - pos) / math.dist(a, aim) for pos, dest in zip(a, aim)]
        x, y, z = origin
        params = dict(
            targetPosX=(aim[0] - x) / 1000,
            targetPosY=(aim[1] - y) / 1000,
            targetPosZ=(aim[2] - z) / 1000,
            c4dDetOuterAngle=math.radians(deg),
            c4dDetInnerAngle=math.radians(deg * 0.55),
            bShow3D=False,
            bShowIllumination2D=False,
            bDetShowFalloff=False,
            gs_color_green=0.75,
            gs_color_blue=0.48,
            gs_light_intensity=round(lm / 12),
        )
        rows.append(
            dict(
                code=code,
                room=room,
                title=title,
                spot=True,
                origin=origin,
                target=list(aim),
                beam=deg,
                lumens=lm,
                params=params,
                length=0,
                kelvin=2700,
                flux_per_m=0,
                scenes=scenes,
                rect=[x - 16, y - 16, z, 32, 32, 0],
                wall=False,
            )
        )
    from lightplan import PLAN

    for row in rows:
        row["beam_fwhm"] = PLAN[row["code"]][1] if not row.get("spot") else None
        row["rated_lm"] = round(row.get("lumens", row["flux_per_m"] * row["length"] / 1000), 3)
        row["params"].update(
            c4dPhoPhotometric=True,
            iC4dPhoUnit=1,
            gs_light_intensity=100,
            c4dGenIntensity=100,
            photoIntensityLumen=row["rated_lm"],
        )
        set_level(row, index)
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
    assert all(r["code"] in {p["code"] for p in full} for r in pending)
    print("Renewing", len(pending), "from previous file. New and changed", len(rows))
    switch([layers["N"]], False)
    es = c(
        "CreateLamps",
        {
            "lampsData": [
                {
                    "libraryPartName": "Точечный Источник Света"
                    if row.get("spot")
                    else "Светящаяся Поверхность",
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
                                or key in {"c4dDetOuterAngle", "c4dDetInnerAngle"}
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


def preset(index=1, save=False):
    from lightplan import NAMES

    guard()
    rows = json.loads(mapfile.read_text())
    assert 0 <= index < len(NAMES)
    assert {r["elementId"]["guid"] for r in rows} == {
        e["elementId"]["guid"] for e in elements("Lamp")
    }
    for r in rows:
        set_level(r, index)
    lid = next(a["attributeId"] for a in attr("Layer") if a["name"] == layers["N"])
    hidden = c("GetLayers", {"attributeIds": [{"attributeId": lid}]})["layers"][0]["isHidden"]
    if hidden:
        switch([layers["N"]], False)
    try:
        check(
            c(
                "SetGDLParametersOfElements",
                {
                    "elementsWithGDLParameters": [
                        {
                            "elementId": r["elementId"],
                            "gdlParameters": [
                                {"name": key, "value": r["params"][key]}
                                for key in (
                                    "photoIntensityLumen",
                                    "gs_light_intensity",
                                    "c4dGenIntensity",
                                )
                            ],
                        }
                        for r in rows
                    ]
                },
            )
        )
        test(index)
    finally:
        if hidden:
            switch([layers["N"]], True)
    if save:
        print(c("SaveProject"))
    print(NAMES[index])


def test(index=1):
    guard()
    rows = json.loads(mapfile.read_text())
    es = [{"elementId": r["elementId"]} for r in rows]
    assert len(es) == len(elements("Lamp")) == len(schedule())
    assert all(
        a == {**b, "elementId": a["elementId"]} for a, b in zip(rows, schedule(), strict=True)
    )
    for row in rows:
        set_level(row, index)
    info = c("GetDetailsOfElements", {"elements": es})["detailsOfElements"]
    gdl = c("GetGDLParametersOfElements", {"elements": es})["gdlParametersOfElements"]
    errors = []
    for row, d, p in zip(rows, info, gdl, strict=True):
        a = d["details"]
        assert (
            d["type"] == "Lamp"
            and (a["lightIsOn"] or row["params"]["photoIntensityLumen"] == 0)
            and a["libPart"]["name"]
            == ("Точечный Источник Света" if row.get("spot") else "Светящаяся Поверхность")
        )
        assert math.dist([a["origin"][k] * 1000 for k in "xyz"], row["origin"]) < 0.1
        actual = {v["name"]: v["value"] for v in p["parameters"]}
        assert actual["c4dPhoUnit"] == "люмен" and actual["c4dPhoPhotometric"]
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
            assert branches[0].intersection(branches[1]).length == 60, code
    print("Line joints checked")


if __name__ == "__main__":
    if not mapfile.exists():
        generate()
    test()
