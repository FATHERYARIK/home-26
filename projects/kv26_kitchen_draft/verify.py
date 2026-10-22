"""Проверки варианта 01: исходник сохранён, кабинет до края окна, кухня расширена."""

import hashlib
import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path

import geometry as g
from build import quad
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).parent
SOURCE = HERE.parent / "kv26_bendery"


def main():
    clean=HERE.parent / "kv26_replanning"
    saved=json.loads((clean / "BASELINE.json").read_text())
    assert hashlib.sha256((clean / saved["project"]).read_bytes()).hexdigest()==saved["sha256"]
    baseline = json.loads((SOURCE / "BASELINE.json").read_text())
    with (SOURCE / "kv26.pln").open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == baseline["sha256"]
    spec = importlib.util.spec_from_file_location("kv26_existing_geometry", SOURCE / "geometry.py")
    existing = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = existing
    spec.loader.exec_module(existing)
    assert g.PARTITION_SHIFT_MM == 460
    assert g.DINING_RIGHT[0][0] - g.X_DINING_LEFT == 1860
    assert g.DINING_RIGHT[1][0] - g.X_DINING_LEFT == 1880
    assert g.ROOMS["26-34"]["name"] == "Кабинет"
    assert g.ROOMS["26-34"]["area"] == 8.0
    assert g.ROOMS["26-33"]["area"] == 16.5
    assert not any(d.wall == "dining_kitchen" for d in g.DOORS)
    entry = [d for d in g.DOORS if d.wall == "dining_n"]
    assert len(entry) == 1 and entry[0].leaf and entry[0].b - entry[0].a == 800
    assert entry[0].b == g.DINING_RIGHT[1][0] - 200
    assert entry[0].hinge == "high" and entry[0].swing == "low"
    assert g.X_DINING_LEFT < entry[0].a < entry[0].b < g.DINING_RIGHT[1][0]
    assert g.DUCTS == existing.DUCTS
    assert g.SHAFT == existing.SHAFT
    assert g.OUTLINE == existing.OUTLINE
    assert [asdict(w) for w in g.WINDOWS if w.mark!="ОК4"] == [asdict(w) for w in existing.WINDOWS if w.mark!="ОК4"]
    kitchen_window=next(w for w in g.WINDOWS if w.mark=="ОК4")
    assert g.X_KITCHEN_RIGHT-kitchen_window.b==550
    assert kitchen_window.b-kitchen_window.a==900
    windows = [w for w in g.WINDOWS if w.room == "Столовая"]
    assert len(windows) == 1 and g.DINING_RIGHT[0][0] == windows[0].b
    for key, room in g.ROOMS.items():
        assert round(Polygon(room["poly"]).area / 1e6, 1) == room["area"]
        if key not in ("26-32", "26-33", "26-34"):
            assert room["poly"] == existing.ROOMS[key]["poly"]
    rooms = unary_union([Polygon(r["poly"]) for r in g.ROOMS.values()])
    walls = unary_union(
        [Polygon(quad(w)) for w in g.WALLS]
        + [box(*rect) for _, rect in g.DUCTS.values()]
        + [box(*g.SHAFT[1])]
    )
    target = Polygon(g.OUTLINE).difference(rooms)
    assert target.difference(walls).area < 1000
    assert walls.intersection(rooms).area < 1000
    assert round(rooms.area / 1e6, 1) == g.FLAT_AREA == 68.1
    assert not any(d.mark == "Д4" or d.wall.startswith("kitchen_n") for d in g.DOORS)
    assert g.KITCHEN_SCREEN_START == 10360
    assert g.X_KITCHEN_RIGHT - g.KITCHEN_SCREEN_START == 825
    assert g.KITCHEN_SCREEN_START - g.KITCHEN_OPENING_START == 1275
    wall_map = {w.key: w for w in g.WALLS}
    left = wall_map["kitchen_n_left"]
    assert left.p1[1] == left.p2[1] == g.DUCTS["duct_top"][1][1]
    assert left.far == 105
    opening = box(g.KITCHEN_OPENING_START + 1, 4261, g.KITCHEN_SCREEN_START - 1, g.Y_HALL - 1)
    assert walls.intersection(opening).is_empty
    assert opening.difference(rooms).is_empty
    assert Polygon(g.ROOMS["26-32"]["poly"]).covers(box(7200, 4100, 8000, 4365))
    print("Verified: unchanged baseline, office 1.86–1.88 m / 8.0 m², kitchen 16.5 m²;")
    print("office partition solid; open kitchen 1275 mm, screen 825 mm, hall niche; ducts unchanged.")


if __name__ == "__main__":
    main()
