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
    switch([layers[k] for k in "QTIJN"] + ["КВ26 - Потолок (скрыть для 3D)"], True)
    switch([layers["F"], layers["R"], layers["U"]], False)
    switch([layers["V"]], True)
    c("ChangeWindow", {"windowType": "FloorPlan"})
    plan()
    switch([layers["I"], layers["J"]], False)
    snap("reflected")
    switch([layers[k] for k in "IJ"], True)
    c("ChangeWindow", {"windowType": "3DModel"})
    try:
        switch([layers[k] for k in "NTIJ"] + ["КВ26 - Потолок (скрыть для 3D)"], True)
        switch([layers["Q"]], False)
        projection("overview", (5.7, 3.7, 0.9), (5.8, -6, 29), 41)
        projection("kitchen_top", (9.15, 2.15, 1.1), (9.15, 4.0, 11.4), 37)
        switch([layers[k] for k in "TIJ"] + ["КВ26 - Потолок (скрыть для 3D)"], False)
        projection("wet_sink", (10.85, 2.365, 0.934), (10.17, 2.445, 1.49), 56)
        projection("wet_caddy", (11.01, 2.529, 0.962), (10.68, 2.634, 1.18), 46)
        projection("wet_soap", (11.001, 2.259, 0.962), (10.61, 2.144, 1.187), 45)
        projection("wet_corner", (10.86, 2.36, 0.972), (10.18, 2.688, 1.452), 56)
        projection("wet_top", (10.86, 2.365, 0.904), (10.65, 2.366, 1.53), 59)
        projection("tap_detail", (10.994, 2.36, 1.052), (10.32, 2.30, 1.282), 46)
        projection("bedroom", (3.6, 2.06, 1.24), (0.46, 3.58, 1.42), 82)
        projection("desk", (1.16, 0.78, 1.19), (2.53, 3.42, 1.48), 82)
        projection("coffee_bar", (5.44, 3.62, 1.24), (6.87, 3.07, 1.46), 72)
        projection("office_work", (5.43, 0.95, 1.16), (6.98, 1.96, 1.39), 85)
        projection("office", (5.9, 1.2, 1.38), (6.56, 4.06, 1.6), 73)
        projection("hall", (10.1, 6.75, 1.32), (9.94, 4.48, 1.49), 87)
        projection("bath", (6.38, 6.72, 1.51), (8.12, 6.17, 1.48), 90)
        projection("cabinet_run", (10.73, 2.444, 1.3), (7.53, 2.444, 1.43), 81)
        projection("window_corner", (10.81, 0.85, 1.29), (8.91, 2.51, 1.51), 68)
        projection("tea_run", (10.84, 1.87, 1.05), (8.67, 1.85, 1.85), 72)
        projection("counter", (10.82, 2.14, 1.34), (7.48, 2.14, 1.48), 93)
        import appliance_views

        projection("kettle", (10.74, 1.02, 1.16), (9.28, 1.56, 1.45), 61)
        projection("brew", (10.72, 1.09, 1.04), (9.72, 1.43, 1.40), 60)
        appliance_views.views(projection, dry=True)
        projection("towers", (10.68, 3.07, 1.23), (7.68, 2.59, 1.29), 69)
        appliance_views.views(projection, meal=True)
        appliance_views.views(projection)
        appliance_views.board(projection)
        projection("appliances", (10.72, 2.19, 1.23), (8.62, 2.82, 1.49), 77)
        projection("hob_detail", (10.78, 1.69, 0.94), (9.50, 1.20, 1.55), 68)
        projection("oak", (10.78, 1.93, 1.35), (8.72, 3.73, 1.42), 78)
        boiler_cam = ((10.43, 0.57, 1.32), (8.96, 2.88, 1.49), 70)
        projection("boiler_closed", *boiler_cam)
        switch([layers["V"]], False)
        projection("boiler_cart", *boiler_cam)
        switch([layers["V"]], True)
        panel_cam = ((9.99, 0.3, 1.80), (9.38, 3.38, 1.52), 66)
        projection("panel", *panel_cam)
        projection("sofa_view", (8.54, 0.38, 1.12), (8.15, 3.54, 1.12), 67)
        projection("window", (9.7, 0.42, 1.48), (9.6, 3.9, 1.50), 87)
        switch([layers["F"]], True)
        projection("boiler_open", *boiler_cam)
        projection("panel_open", *panel_cam)
        projection("pipe", (9.96, 0.28, 1.86), (9.93, 3.38, 1.55), 62)
        projection("pipe_detail", (9.91, 0.29, 2.11), (9.26, 3.58, 1.43), 61)
        projection("pipe_angle", (9.86, 0.26, 2.13), (8.17, 2.92, 1.32), 67)
        switch([layers["F"], layers["R"]], False)
        projection("kitchen", (9.97, 1.15, 1.30), (8.58, 3.95, 1.45), 89)
    finally:
        switch(["КВ26 - Потолок (скрыть для 3D)"], True)
        switch([layers["F"], layers["R"]], False)
        switch([layers[k] for k in "QTIJN"], True)
        c("ChangeWindow", {"windowType": "FloorPlan"})
    print(c("SaveProject"))


if __name__ == "__main__":
    views()
