"""Замеры по выпрямленному фото БТИ (source/bti_rectified.png): центры линий в мм.

    vlines(y1, y2, x1, x2)  — вертикальные линии (их X) в полосе Y = y1..y2
    hlines(x1, x2, y1, y2)  — горизонтальные линии (их Y) в полосе X = x1..x2
Центр линии — центр тяжести «темноты» пика профиля, шаг изображения 5 мм (1 px).
Это разрешение растрового изображения, а не подтверждённая точность обмера стен.
"""

from __future__ import annotations

import numpy as np
from PIL import Image
from rectify import EXTENT, MM_PER_PX, OUT

_img = None


def img() -> np.ndarray:
    global _img
    if _img is None:
        _img = 255.0 - np.asarray(Image.open(OUT).convert("L"), float)  # темнота
    return _img


def _ix(x: float) -> int:
    return round((x - EXTENT[0]) / MM_PER_PX)


def _iy(y: float) -> int:
    return round((EXTENT[3] - y) / MM_PER_PX)


def _peaks(profile: np.ndarray, start_mm: float, step_mm: float, thr: float) -> list[float]:
    p = np.convolve(profile, np.ones(3) / 3, mode="same")
    base = np.percentile(p, 30)
    above = p > base + thr
    out, i = [], 0
    while i < len(p):
        if above[i]:
            j = i
            while j < len(p) and above[j]:
                j += 1
            w = p[i:j] - base
            c = (np.arange(i, j) * w).sum() / w.sum()
            out.append(round(start_mm + c * step_mm, 1))
            i = j
        else:
            i += 1
    return out


def vlines(y1: float, y2: float, x1: float, x2: float, thr: float = 60) -> list[float]:
    a = img()[_iy(max(y1, y2)) : _iy(min(y1, y2)) + 1, _ix(x1) : _ix(x2) + 1]
    return _peaks(a.mean(axis=0), x1, MM_PER_PX, thr)


def hlines(x1: float, x2: float, y1: float, y2: float, thr: float = 60) -> list[float]:
    a = img()[_iy(y2) : _iy(y1) + 1, _ix(x1) : _ix(x2) + 1]
    return [round(v, 1) for v in _peaks(a.mean(axis=1), y2, -MM_PER_PX, thr)]
