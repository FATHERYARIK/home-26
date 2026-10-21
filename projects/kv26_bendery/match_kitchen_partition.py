"""Применить равенство двух кухонных перегородок без полной пересборки проекта.

Сохраняет ширины и площадь столовой по БТИ, исправляя её левую привязку.
Кухонная перегородка остаётся той же толщины, что кухня/прихожая.
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))

import geometry as g
from ac import AC
from build import GENERAL_HEIGHT, Builder, offset_along, poly, pt, thickness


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
    shutil.copy2(path, "/tmp/kv26_before_bti_area_restore.pln")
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
    live_walls = elements("Wall")
    additional = {}
    for key in ("bear", "dining_n"):
        expected = next(w for w in g.WALLS if w.key == key)
        matches = (
            [
                e
                for e, r in live_walls
                if abs(r["details"]["begCoordinate"]["y"] - expected.p1[1] * 0.001) < 0.00001
                and abs(r["details"]["endCoordinate"]["y"] - expected.p2[1] * 0.001) < 0.00001
                and abs(r["details"]["endCoordinate"]["x"] - expected.p2[0] * 0.001) < 0.00001
            ]
            if key == "dining_n"
            else [
                e
                for e, r in live_walls
                if abs(r["details"]["begCoordinate"]["x"] - g.X_BEAR * 0.001) < 0.00001
                and abs(r["details"]["begCoordinate"]["y"] - g.Y_BREAK_BEAR * 0.001) < 0.00001
            ]
        )
        if len(matches) != 1:
            raise RuntimeError(f"Не удалось однозначно определить стену {key}")
        additional[key] = matches[0]["elementId"]
    lower = next(w for w in g.WALLS if w.key == "bear_dining")
    lower_matches = [
        e
        for e, r in live_walls
        if abs(r["details"]["begCoordinate"]["x"] - lower.p1[0] * 0.001) < 0.00001
        and abs(r["details"]["begCoordinate"]["y"] - lower.p1[1] * 0.001) < 0.00001
        and abs(r["details"]["endCoordinate"]["y"]) < 0.00001
    ]
    if len(lower_matches) > 1:
        raise RuntimeError("Найдены дубликаты нижней толстой стены")
    wall_changes = []
    for key in ("bear", "dining_n"):
        expected = next(w for w in g.WALLS if w.key == key)
        wall_changes.append(
            {
                "elementId": additional[key],
                "begCoordinate": pt(expected.p1),
                "endCoordinate": pt(expected.p2),
                "thickness": thickness(expected)[0] * 0.001,
            }
        )
    successful(ac.tapir("ModifyWalls", {"wallsWithDetails": wall_changes}))
    if not lower_matches:
        result = successful(
            ac.tapir(
                "CreateWalls",
                {
                    "wallsData": [
                        builder.wall_data(lower.p1, lower.p2, g.T_BEARING_DINING, lower.kind),
                    ]
                },
            )
        )
        builder.set_layer([result["elements"][0]["elementId"]], "bearing")
    successful(
        ac.tapir(
            "ModifyWalls",
            {
                "wallsWithDetails": [
                    {
                        "elementId": host["elementId"],
                        "geometryType": "Trapezoid",
                        "begCoordinate": pt(wall.p1),
                        "endCoordinate": pt(wall.p2),
                        "thickness": g.T_DINING_KITCHEN * 0.001,
                    }
                ]
            },
        )
    )
    t1, t2 = thickness(wall)
    successful(
        ac.tapir(
            "SetDetailsOfElements",
            {
                "elementsWithDetails": [
                    {
                        "elementId": host["elementId"],
                        "details": {
                            "typeSpecificDetails": {
                                "begThickness": t1 * 0.001,
                                "endThickness": t2 * 0.001,
                            }
                        },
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
    print("Перегородка: около 170 мм. Столовая: 2,32/2,34 м, 10,0 м² по точности БТИ.")


if __name__ == "__main__":
    main()
