import functools
import math
import operator
import time

from furnish import HERE, c, elements, guard, json, layers, switch


def snap(name):
    c("RebuildView")
    time.sleep(2 if "plan" not in name else 0.6)
    print(c("SaveCurrentWindowAsImage", {"imageFilePath": str(HERE / (name + ".png"))}))


def projection(name, look, cam, angle):
    dx, dy = cam[0] - look[0], cam[1] - look[1]
    c(
        "Set3DProjectionSettings",
        {
            "perspective": {
                "cameraPosition": dict(zip("xyz", cam)),
                "targetPosition": dict(zip("xyz", look)),
                "distance": math.hypot(dx, dy),
                "azimuth": math.degrees(math.atan2(dy, dx)),
                "viewCone": angle,
                "rollAngle": 0,
                "isTwoPointPersp": False,
            }
        },
    )
    snap(name)


def plan():
    guard()
    groups = json.loads((HERE / "groups.json").read_text())
    for name, es in [
        (
            "kitchen_plan",
            functools.reduce(
                operator.iadd,
                [
                    groups[k]
                    for k in [
                        "fridge",
                        "tv-niche-library",
                        "sofa",
                        "meter",
                        "office-desk",
                        "office-pouf",
                    ]
                ],
                [],
            ),
        ),
        ("plan", elements("Wall")),
    ]:
        c("FitInWindow", {"elements": es})
        snap(name)


def views():
    guard()
    ceiling = "КВ26 - Потолок (скрыть для 3D)"
    c("ChangeWindow", {"windowType": "3DModel"})
    try:
        switch([ceiling, layers["L"]], True)
        projection("overview", (5.7, 3.7, 0.9), (5.8, -6, 29), 41)
        projection("kitchen_top", (9.15, 2.15, 1.1), (9.15, 4.0, 11.4), 37)
        projection("office_top", (6.14, 2.1, 1.1), (7, 4, 9), 43)
        switch([ceiling, layers["L"]], False)
        projection("counter", (10.82, 2.37, 1.34), (7.5, 2.37, 1.54), 86)
        projection("kitchen", (10.33, 1.15, 1.20), (8.36, 3.9, 1.60), 87)
        projection("lounge", (7.7, 2.45, 1.16), (10.4, 0.62, 1.62), 85)
        projection("office", (5.95, 0.9, 1.15), (6.55, 4.10, 1.6), 72)
        projection("bedroom", (3.5, 1.64, 1.20), (0.43, 3.52, 1.6), 82)
    finally:
        switch([ceiling, layers["L"]], True)
        c("ChangeWindow", {"windowType": "FloorPlan"})
    plan()
    print(c("SaveProject"))


if __name__ == "__main__":
    views()
