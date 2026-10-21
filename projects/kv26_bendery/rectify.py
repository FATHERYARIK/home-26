"""Выпрямление фото плана БТИ (перспектива снимка) в систему координат модели, мм.

Проективное преобразование строится по углам помещений (центры линий на фото, px) и их
координатам по размерам БТИ. Результат — source/bti_rectified.png, 1 px = MM_PER_PX мм,
по нему меряются толщины стен и привязки проёмов (measure.py).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SRC = HERE / "source" / "bti_plan.webp"
OUT = HERE / "source" / "bti_rectified.png"
MM_PER_PX = 5.0
EXTENT = (-1500.0, -2500.0, 13500.0, 10000.0)  # x0, y0, x1, y1, мм

# Опорные точки: (px на фото) → (мм). Углы жилой комнаты 26-35 по размерам БТИ
# 4,63 × 4,50 / 4,48 (центры линий измерены при 8-кратном увеличении).
CONTROL: list[tuple[tuple[float, float], tuple[float, float]]] = [
    ((79.5, 921.5), (0.0, 0.0)),
    ((554.5, 926.0), (4630.0, 0.0)),
    ((557.5, 474.0), (4630.0, 4480.0)),
    ((84.5, 469.5), (0.0, 4500.0)),
]


def homography(src, dst) -> np.ndarray:
    """H: src → dst (DLT, наименьшие квадраты при > 4 точках)."""
    rows = []
    for (x, y), (u, v) in zip(src, dst, strict=True):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, vt = np.linalg.svd(np.asarray(rows, float))
    h = vt[-1].reshape(3, 3)
    return h / h[2, 2]


def apply(h: np.ndarray, pts) -> np.ndarray:
    p = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ h.T
    return p[:, :2] / p[:, 2:]


def px_to_mm(control=CONTROL) -> np.ndarray:
    return homography([c[0] for c in control], [c[1] for c in control])


def rectify(control=CONTROL) -> Image.Image:
    x0, y0, x1, y1 = EXTENT
    w, h = int((x1 - x0) / MM_PER_PX), int((y1 - y0) / MM_PER_PX)
    # выходной пиксель (i, j) → мм (x0 + i*s, y1 - j*s) → px фото
    mm_to_px = np.linalg.inv(px_to_mm(control))
    s = MM_PER_PX
    out_to_mm = np.array([[s, 0, x0], [0, -s, y1], [0, 0, 1]])
    m = mm_to_px @ out_to_mm
    m = m / m[2, 2]
    coeffs = (m[0, 0], m[0, 1], m[0, 2], m[1, 0], m[1, 1], m[1, 2], m[2, 0], m[2, 1])
    img = Image.open(SRC).convert("L")
    return img.transform((w, h), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=255)


def mm_to_img(x: float, y: float) -> tuple[float, float]:
    """мм модели → пиксель выпрямленного изображения."""
    x0, _, _, y1 = EXTENT
    return (x - x0) / MM_PER_PX, (y1 - y) / MM_PER_PX


if __name__ == "__main__":
    rectify().save(OUT)
    print(OUT)
