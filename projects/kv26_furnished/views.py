"""Снимки модели кв. 26 из Archicad: план этажа и 3D-виды без потолка.

Слой потолка («КВ26 - Потолок (скрыть для 3D)») скрывается, чтобы в 3D была видна
планировка; в Archicad его можно включить в Документ → Слои.
Запуск:  uv run python projects/kv26_bendery/views.py
"""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))

from ac import AC
from build import LAYER, plan_view

TARGET = (5.6, 3.6, 0.3)  # центр квартиры, м
CAMERAS = {
    "3d_south": (-3.0, -10.5, 15.0),  # со стороны фасада, сверху
    "3d_north": (15.5, 17.0, 14.0),  # со стороны входа, сверху
}


def camera(ac: AC, pos: tuple[float, float, float]) -> None:
    """Проверено вживую: Archicad берёт положения камеры и цели, а distance (в плане) и
    азимут (в градусах, от цели на камеру) пересчитывает сам; viewCone — в градусах."""
    dx, dy = pos[0] - TARGET[0], pos[1] - TARGET[1]
    ac.tapir(
        "Set3DProjectionSettings",
        {
            "perspective": {
                "cameraPosition": dict(zip("xyz", pos)),
                "targetPosition": dict(zip("xyz", TARGET)),
                "distance": math.hypot(dx, dy),
                "azimuth": math.degrees(math.atan2(dy, dx)),
                "viewCone": 45,
                "rollAngle": 0,
                "isTwoPointPersp": False,
            }
        },
    )


def main() -> None:
    ac = AC()
    ac.tapir(
        "CreateLayers",
        {
            "layerDataArray": [{"name": LAYER["ceiling"], "isHidden": True}],
            "overwriteExisting": True,
        },
    )
    ac.tapir("ChangeWindow", {"navigatorItemId": plan_view(ac)})  # 1:50, размеры в мм
    # Saved navigator views can hide newly created furniture layers.
    ac.tapir("CreateLayers", {"layerDataArray": [
        {"name": "КВ26 - Мебель (эскиз)", "isHidden": False},
        {"name": "КВ26 - Потолочные короба (эскиз)", "isHidden": False},
    ], "overwriteExisting": True})
    zones = ac.tapir("GetElementsByType", {"elementType": "Zone"})["elements"]
    ac.tapir("FitInWindow", {"elements": zones})
    time.sleep(1)
    ac.tapir("SaveCurrentWindowAsImage", {"imageFilePath": str(HERE / "preview_plan.png")})
    for name, pos in CAMERAS.items():
        ac.tapir("ChangeWindow", {"windowType": "3DModel"})
        camera(ac, pos)
        # Окно 3D перерисовывается после ответа API — иначе снимок покажет прошлую камеру.
        ac.tapir("RebuildView", {})
        time.sleep(2)
        ac.tapir("SaveCurrentWindowAsImage", {"imageFilePath": str(HERE / f"preview_{name}.png")})
        print(name)
    ac.tapir("ChangeWindow", {"windowType": "FloorPlan"})


if __name__ == "__main__":
    main()
