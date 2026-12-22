"""Exploratory direct-only, diffuse line-source model. Values are not certified illuminance."""

import json
import math

import numpy as np
from layout import HERE, v

lights = json.loads((HERE / "lights.json").read_text())
names = v.names | {"26-35": "Спальня", "26-33": "Кухня-гостиная"}
tests = [
    ("26-33", "Подготовка", 900, 10570, 1900, 10980, 2720),
    ("26-33", "Мойка", 900, 10625, 2810, 10975, 3190),
    ("26-33", "У СВЧ", 900, 10560, 3240, 10980, 3620),
    ("26-33", "Варочная панель", 908, 10600, 1300, 11000, 1800),
    ("26-33", "Обеденный стол", 750, 9010, 760, 9420, 2090),
    ("26-34", "Стол в кабинете", 760, 5150, 175, 5810, 1470),
    ("26-35", "Стол в спальне", 760, 80, 60, 1410, 640),
    ("26-35", "Перед шкафом", 0, 170, 3290, 2480, 3800),
    ("26-32", "У входа", 0, 9930, 6110, 10750, 8000),
    ("38", "Умывальник", 840, 6450, 6100, 6790, 7270),
    ("37", "Центр уборной", 0, 5500, 6100, 5920, 6870),
    ("36", "Перед стиркой", 0, 3410, 5030, 4570, 5820),
]


def sample(room, points):
    out = np.zeros((6, len(points)))
    for r in lights:
        if r["room"] != room or r["wall"]:
            continue
        x, y, z, w, d, _h = np.array(r["rect"]) / 1000
        if z < 1.2:
            continue
        m = math.ceil(max(w, d) / 0.055)
        t = (np.arange(m) + 0.5) / m
        u = x + w * (t if w > d else 0.5)
        v = y + d * (t if d > w else 0.5)
        flux = r["flux_per_m"] * max(w, d) / m
        X, Y, Z = points.T[:, :, None] / 1000
        if any((z - Z) <= 0):
            continue
        D = (X - u) ** 2 + (Y - v) ** 2 + (z - Z) ** 2
        contribution = flux * (z - Z) ** 2 / (math.pi * D**2)
        out += np.array(r["scenes"])[:, None] / 100 * contribution.sum(axis=-1)
    return out


def estimates():
    results = []
    for k, n, h, a, b, c, d in tests:
        pts = np.array([(x, y, h) for x in np.linspace(a, c, 9) for y in np.linspace(b, d, 9)])
        lux = sample(k, pts)
        results.append(
            {
                "room": k,
                "title": n,
                "height": h,
                "avg": np.mean(lux, axis=1).round().astype(int).tolist(),
                "low": np.min(lux, axis=1).round().astype(int).tolist(),
            }
        )
    return results


if __name__ == "__main__":
    print([(k["title"], k["avg"], k["low"][1]) for k in estimates()])
