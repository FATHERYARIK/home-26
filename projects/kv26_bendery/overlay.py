"""Наложение модели (geometry.py) на выпрямленное фото БТИ — визуальная сверка.

Красное — грани стен модели, синее — проёмы, зелёное — помещения. Результат:
source/overlay.png (весь план) и source/overlay_<n>.png (фрагменты крупно).
Запуск:  uv run python projects/kv26_bendery/overlay.py
"""

from __future__ import annotations

from PIL import Image, ImageDraw
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geometry as g
from build import frame, offset_along, quad
from rectify import OUT, mm_to_img

HERE = OUT.parent
PARTS = {
    "left": (-800, -2100, 5400, 7000),
    "middle": (4400, -800, 11900, 4800),
    "top": (4400, 4200, 11900, 9400),
}


def draw() -> Image.Image:
    im = Image.open(OUT).convert("RGB")
    d = ImageDraw.Draw(im)
    walls = unary_union(
        [Polygon(quad(w)) for w in g.WALLS]
        + [Polygon.from_bounds(*r) for _, r in g.DUCTS.values()]
        + [Polygon.from_bounds(*g.SHAFT[1])]
    )
    for p in getattr(walls, "geoms", [walls]):
        for ring in [p.exterior, *p.interiors]:
            d.line([mm_to_img(*c) for c in ring.coords], fill=(230, 0, 0), width=2)
    for r in g.ROOMS.values():
        d.line([mm_to_img(*c) for c in [*r["poly"], r["poly"][0]]], fill=(0, 170, 0), width=1)
    walls_by_key = {w.key: w for w in g.WALLS}
    for o in [*g.DOORS, *g.WINDOWS]:
        w = walls_by_key[o.wall]
        dvec, n, _ = frame(w)
        s, width = offset_along(w, o.a, o.b)
        t = Polygon(quad(w)).area / max(1, Polygon(quad(w)).length / 2)
        for k in (s - width / 2, s + width / 2):
            a = (w.p1[0] + dvec[0] * k, w.p1[1] + dvec[1] * k)
            b = (a[0] + n[0] * 600, a[1] + n[1] * 600)
            d.line([mm_to_img(*a), mm_to_img(*b)], fill=(0, 60, 255), width=2)
        del t
    return im


def main() -> None:
    im = draw()
    im.save(HERE / "overlay.png")
    for name, (x0, y0, x1, y1) in PARTS.items():
        a, b = mm_to_img(x0, y1), mm_to_img(x1, y0)
        im.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1]))).save(HERE / f"overlay_{name}.png")
    print("ok")


if __name__ == "__main__":
    main()
