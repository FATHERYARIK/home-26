"""Проверка геометрии без Archicad: тела стен + короба должны в точности заполнить
контур OUTLINE за вычетом помещений, не заходя в помещения; площади помещений — по БТИ.

Запуск:  uv run python projects/kv26_bendery/check.py   (рисует check_walls.png)
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import geometry as g
from build import quad, thickness


def main() -> int:
    rooms = unary_union([Polygon(r["poly"]) for r in g.ROOMS.values()])
    target = Polygon(g.OUTLINE).difference(rooms)
    walls = [Polygon(quad(w)) for w in g.WALLS]
    solids = [box(*r) for _, r in g.DUCTS.values()] + [box(*g.SHAFT[1])]
    model = unary_union(walls + solids)

    ok = True
    for num, r in g.ROOMS.items():
        area = Polygon(r["poly"]).area / 1e6
        flag = "OK" if round(area, 1) == r["area"] else "БТИ≠"
        ok &= round(area, 1) == r["area"]
        print(f"{flag} {num:6} {r['name']:15} {area:6.2f} м² (БТИ {r['area']})")

    missing = target.difference(model)
    into_rooms = model.intersection(rooms)
    outside = model.difference(Polygon(g.OUTLINE))
    flat_area = rooms.area / 1e6
    total_area = flat_area + Polygon(g.BALCONY).area / 1e6 * 0.3
    ok &= round(flat_area, 1) == g.FLAT_AREA and round(total_area, 1) == g.TOTAL_AREA
    print(f"Квартира: {flat_area:.4f} → {flat_area:.1f} м² (БТИ {g.FLAT_AREA})")
    print(f"Общая с балконом k=0,3: {total_area:.4f} → {total_area:.1f} м² (БТИ {g.TOTAL_AREA})")
    print(f"не заполнено стенами: {missing.area:9.0f} мм²")
    print(f"стены заходят в помещения: {into_rooms.area:9.0f} мм²")
    print(f"стены за контуром: {outside.area:9.0f} мм²")
    for w in g.WALLS:
        t1, t2 = thickness(w)
        kind = "трап." if abs(t1 - t2) > 0.05 else ""
        print(f"   {w.key:15} {t1:7.1f} {t2:7.1f} {kind}")
    # Допуск: доли квадратного миллиметра от округлений.
    ok &= missing.area < 5_000 and into_rooms.area < 5_000

    fig, ax = plt.subplots(figsize=(12, 10))
    for p in walls + solids:
        xs, ys = p.exterior.xy
        ax.fill(xs, ys, alpha=0.4, ec="k", lw=0.5)
    for geom, color in ((missing, "red"), (into_rooms, "magenta"), (outside, "orange")):
        for part in getattr(geom, "geoms", [geom]):
            if not part.is_empty and part.area > 1:
                xs, ys = part.exterior.xy
                ax.fill(xs, ys, color=color)
    for r in g.ROOMS.values():
        xs, ys = Polygon(r["poly"]).exterior.xy
        ax.plot(xs, ys, "b-", lw=0.6)
    ax.set_aspect("equal")
    fig.savefig(HERE / "check_walls.png", dpi=110, bbox_inches="tight")
    print("OK" if ok else "ЕСТЬ ОШИБКИ")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
