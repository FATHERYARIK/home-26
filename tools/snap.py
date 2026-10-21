"""Снимки окон Archicad для визуальной проверки.

uv run python tools/snap.py plan out.png            # весь план
uv run python tools/snap.py plan out.png GUID ...   # крупно — по элементам
uv run python tools/snap.py 3d out.png              # текущий 3D-вид
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ac import AC


def snap(ac: AC, window: str, path: str, guids: list[str] | None = None) -> dict:
    wtype = {"plan": "FloorPlan", "3d": "3DModel"}[window]
    ac.tapir("ChangeWindow", {"windowType": wtype})
    if window == "plan":
        els = (
            [{"elementId": {"guid": g}} for g in guids]
            if guids
            else ac.api("GetAllElements")["elements"]
        )
        ac.tapir("FitInWindow", {"elements": els})
    else:
        ac.tapir("FitInWindow", {})
    return ac.tapir("SaveCurrentWindowAsImage", {"imageFilePath": str(Path(path).resolve())})


if __name__ == "__main__":
    print(snap(AC(), sys.argv[1], sys.argv[2], sys.argv[3:]))
