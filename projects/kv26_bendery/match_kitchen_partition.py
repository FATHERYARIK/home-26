"""Применить равенство двух кухонных перегородок без полной пересборки проекта.

Расширяет перегородку в столовую и обновляет её зону, размеры и подписи.
Расхождение площади столовой с БТИ сохраняется явно в geometry.py.
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))

import geometry as g
from ac import AC
from build import GENERAL_HEIGHT, Builder, offset_along, poly, pt


def successful(result):
    for row in result.get("executionResults", result.get("elements", [])):
        if "error" in row or row.get("success") is False:
            raise RuntimeError(result)
    return result


def main():
    ac = AC()
    path = Path(ac.tapir("GetProjectInfo")["projectPath"])
    if path.resolve() != (HERE / "kv26.pln").resolve():
        raise RuntimeError("Откройте kv26.pln")
    ac.tapir("SaveProject")
    shutil.copy2(path, "/tmp/kv26_before_partition_fix.pln")
    builder = Builder(ac)

    def elements(kind):
        ids = ac.tapir("GetElementsByType", {"elementType": kind})["elements"]
        details = ac.tapir("GetDetailsOfElements", {"elements": ids})["detailsOfElements"]
        return list(zip(ids, details, strict=True))

    wall = next(w for w in g.WALLS if w.key == "dining_kitchen")
    candidates = [
        (e, r)
        for e, r in elements("Wall")
        if abs(r["details"]["begCoordinate"]["y"] - 4.28) < 0.00001
        and abs(r["details"]["endCoordinate"]["y"]) < 0.00001
        and 7 < r["details"]["begCoordinate"]["x"] < 8
    ]
    if len(candidates) != 1:
        raise RuntimeError("Не удалось однозначно определить перегородку")
    host, _ = candidates[0]
    openings = [
        (e, r) for e, r in elements("Door") if r["details"]["ownerElementId"] == host["elementId"]
    ]
    if len(openings) != 1:
        raise RuntimeError("Ожидался единственный проём между кухней и столовой")
    zone = [(e, r) for e, r in elements("Zone") if r["details"]["numberStr"] == "26-34"]
    if len(zone) != 1:
        raise RuntimeError("Ожидалась одна зона столовой")
    successful(
        ac.tapir(
            "ModifyWalls",
            {
                "wallsWithDetails": [
                    {
                        "elementId": host["elementId"],
                        "geometryType": "Straight",
                        "begCoordinate": pt(wall.p1),
                        "endCoordinate": pt(wall.p2),
                        "thickness": g.T_DINING_KITCHEN * 0.001,
                    }
                ]
            },
        )
    )
    opening = next(d for d in g.DOORS if d.mark == "П2")
    center, width = offset_along(wall, opening.a, opening.b)
    successful(
        ac.tapir(
            "ModifyDoors",
            {
                "doorsWithDetails": [
                    {
                        "elementId": openings[0][0]["elementId"],
                        "centerOffset": center * 0.001,
                        "width": width * 0.001,
                    }
                ]
            },
        )
    )
    old_zone, old_row = zone[0]
    room = g.ROOMS["26-34"]
    created = successful(
        ac.tapir(
            "CreateZones",
            {
                "zonesData": [
                    {
                        "name": room["name"],
                        "numberStr": "26-34",
                        "floorIndex": 0,
                        "categoryAttributeId": old_row["details"]["categoryAttributeId"],
                        "stampPosition": old_row["details"]["stampPosition"],
                        "geometry": {"polygonCoordinates": poly(room["poly"])},
                    }
                ]
            },
        )
    )["elements"][0]
    builder.set_layer([created["elementId"]], "zone")
    prop = ac.api(
        "GetPropertyIds",
        {
            "properties": [
                {
                    "type": "BuiltIn",
                    "nonLocalizedName": GENERAL_HEIGHT,
                }
            ]
        },
    )["properties"][0]["propertyId"]
    ac.api(
        "SetPropertyValuesOfElements",
        {
            "elementPropertyValues": [
                {
                    "elementId": created["elementId"],
                    "propertyId": prop,
                    "propertyValue": {
                        "type": "length",
                        "status": "normal",
                        "value": g.CEILING * 0.001,
                    },
                }
            ]
        },
    )
    successful(ac.tapir("DeleteElements", {"elements": [old_zone]}))
    for kind, layer in (("Dimension", "dimension"), ("Hotspot", "hotspot"), ("Text", "tag")):
        index = builder.layer_index(layer)
        selected = [e for e, r in elements(kind) if r["layerIndex"] == index]
        if selected:
            successful(ac.tapir("DeleteElements", {"elements": selected}))
    builder.dimensions()
    builder.tags()
    ac.tapir("UpdateZones")
    ac.tapir("RebuildView")
    ac.tapir("SaveProject")
    print("Перегородка: 170 мм. Столовая: 9,5 м²; БТИ: 10,0 м². Проект сохранён.")


if __name__ == "__main__":
    main()
