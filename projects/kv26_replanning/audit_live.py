"""Read-only comparison of the open Archicad model with geometry.py.

Checks model parameters; library drawing geometry needs a separate visual check.
Run with the project open: .venv/bin/python projects/kv26_replanning/audit_live.py
"""

import json
import sys
from pathlib import Path

from shapely.geometry import Polygon

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))

import geometry as g
from ac import AC
from build import MATERIAL, door_flags, offset_along, thickness


def main():
    ac = AC()
    info = ac.tapir("GetProjectInfo")
    if Path(info["projectPath"]).resolve() != (HERE / "kv26_replanning.pln").resolve():
        raise RuntimeError("Open kv26_replanning.pln before auditing")
    data = {}
    for kind in ("Wall", "Door", "Window", "Zone", "Slab"):
        elements = ac.tapir("GetElementsByType", {"elementType": kind})["elements"]
        rows = ac.tapir("GetDetailsOfElements", {"elements": elements})["detailsOfElements"]
        data[kind] = list(zip(elements, rows, strict=True))
    failures = []
    checks = []

    def check(label, condition):
        checks.append({"check": label, "ok": bool(condition)})
        if not condition:
            failures.append(label)

    def close(a, b):
        return abs(a - b) < 0.000002  # 0.002 mm

    def point(actual, expected):
        return all(close(actual[k], v * 0.001) for k, v in zip("xy", expected))

    check("walls: no duplicate segments", len(data["Wall"]) == len(g.WALLS) + len(g.DUCTS) + 1 + 3)
    check("zones: one per room plus balcony", len(data["Zone"]) == len(g.ROOMS) + 1)
    materials = {
        row["name"].strip(): row["attributeId"]
        for row in ac.tapir("GetAttributesByType", {"attributeType": "BuildingMaterial"})[
            "attributes"
        ]
    }
    owners = {}
    for wall in g.WALLS:
        found = [
            (e, r["details"])
            for e, r in data["Wall"]
            if point(r["details"]["begCoordinate"], wall.p1)
            and point(r["details"]["endCoordinate"], wall.p2)
        ]
        check(f"wall {wall.key}: unique position", len(found) == 1)
        if len(found) != 1:
            continue
        element, details = found[0]
        if wall.kind == "partition":
            check(
                f"wall {wall.key}: confirmed gypsum material",
                details["buildingMaterialId"] == materials[MATERIAL["partition"]],
            )
        owners[wall.key] = element["elementId"]
        t1, t2 = thickness(wall)
        check(
            f"wall {wall.key}: thickness and height",
            close(details["begThickness"], t1 * 0.001)
            and close(details["endThickness"], t2 * 0.001)
            and close(details["height"], g.CEILING * 0.001),
        )
    walls = {w.key: w for w in g.WALLS}
    for kind, expected in (("Door", g.DOORS), ("Window", g.WINDOWS)):
        check(f"{kind}: count", len(data[kind]) == len(expected))
        for opening in expected:
            wall = walls[opening.wall]
            center, width = offset_along(wall, opening.a, opening.b)
            matches = [
                r["details"]
                for _, r in data[kind]
                if r["details"]["ownerElementId"] == owners.get(opening.wall)
                and close(r["details"]["centerOffset"], center * 0.001)
            ]
            check(f"{opening.mark}: unique position", len(matches) == 1)
            if len(matches) != 1:
                continue
            details = matches[0]
            check(
                f"{opening.mark}: size and library part",
                close(details["width"], width * 0.001)
                and close(details["height"], opening.height * 0.001)
                and details["libPart"]["name"] == opening.part,
            )
            if kind == "Door" and opening.leaf:
                check(
                    f"{opening.mark}: swing",
                    all(
                        details[k] == v
                        for k, v in door_flags(wall, opening.hinge, opening.swing).items()
                    ),
                )
            if kind == "Window":
                check(f"{opening.mark}: sill", close(details["sillHeight"], opening.sill * 0.001))
    areas = {}
    for num, room in g.ROOMS.items():
        matches = [r["details"] for _, r in data["Zone"] if r["details"]["numberStr"] == num]
        check(f"zone {num}: unique", len(matches) == 1)
        if len(matches) != 1:
            continue
        check(f"zone {num}: planned name", matches[0]["name"] == room["name"])
        outline = [(p["x"], p["y"]) for p in matches[0]["polygonOutline"]]
        actual = Polygon(outline)
        target = Polygon([(x * 0.001, y * 0.001) for x, y in room["poly"]])
        areas[num] = {
            "model_m2": actual.area,
            "planned_m2": room["area"],
            "baseline_m2": room["baseline_area"],
        }
        check(
            f"zone {num}: outline and planned area",
            actual.symmetric_difference(target).area < 0.00001
            and round(actual.area, 1) == room["area"],
        )
    check("slabs: floor, ceiling, balcony", len(data["Slab"]) == 3)
    flat_area = sum(values["model_m2"] for values in areas.values())
    balcony = [r["details"] for _, r in data["Zone"] if r["details"]["numberStr"] == ""]
    check("balcony: unique zone", len(balcony) == 1)
    balcony_area = (
        Polygon([(p["x"], p["y"]) for p in balcony[0]["polygonOutline"]]).area
        if len(balcony) == 1
        else 0
    )
    check(
        "flat: total area matches planned geometry",
        len(areas) == len(g.ROOMS) and round(flat_area, 1) == g.FLAT_AREA,
    )
    check("balcony: area matches BTI", round(balcony_area, 1) == g.BALCONY_AREA)
    check(
        "flat with balcony: total area matches planned geometry",
        round(flat_area + balcony_area * 0.3, 1) == g.TOTAL_AREA,
    )
    report = {
        "project": info,
        "checks": checks,
        "areas": areas,
        "totals": {
            "flat_m2": flat_area,
            "balcony_m2": balcony_area,
            "with_balcony_m2": flat_area + balcony_area * 0.3,
            "bti_flat_m2": g.BTI_FLAT_AREA,
            "planned_flat_m2": g.FLAT_AREA,
            "bti_with_balcony_m2": g.BTI_TOTAL_AREA,
            "planned_with_balcony_m2": g.TOTAL_AREA,
        },
        "comparison_precision_m2": 0.1,
        "limitations": [
            "Kitchen partitions set to approximately 105 mm, based on owner clarification.",
            "Kitchen right interior face offset 35 mm and outer-wall thickness 465 mm are calculated, not measured.",
            "Passing checks validates stored geometry and areas, not survey accuracy.",
        ],
        "planned_area_discrepancies": {
            num: values
            for num, values in areas.items()
            if round(values["model_m2"], 1) != values["planned_m2"]
        },
        "failures": failures,
        "scope": "Element parameters, not GDL symbol or wall-hole dimensions",
    }
    (HERE / "audit_result.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"{len(checks) - len(failures)}/{len(checks)} checks passed")
    print("Kitchen partitions: approx. 105 mm per owner; right-wall alignment remains calculated.")
    for num, values in report["planned_area_discrepancies"].items():
        print(
            f"PLANNED AREA MISMATCH {num}: model {values['model_m2']:.3f}, BTI {values['planned_m2']} m2"
        )
    for failure in failures:
        print("FAIL", failure)
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
