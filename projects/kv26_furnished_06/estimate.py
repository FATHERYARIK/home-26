"""Direct illuminance screening. Coordinates mm, luminous flux lm. Not a compliance report."""

import json, math
import numpy as np
from layout import HERE, items, v
from lightplan import NAMES

lights = json.loads((HERE / "lights.json").read_text())
names = v.names | {"26-35": "Спальня", "26-33": "Кухня-гостиная", "36": "Коридор"}
# Optical task grids, not room averages. A horizontal grid is just above the active surface.
# area: x,y,z to x,y,z. 9 x 9 incl. edges. vertical normal into room from the observer.
K, O, B, H = "26-33", "26-34", "26-35", "26-32"
zones = []


def hor(room, label, z, a, b, x, y, target, u=0.4, mode=1):
    zones.append((room, label, [a, b, z], [x, y, z], [0, 0, 1], target, u, mode))


def vert(room, label, x, y, z, y2, z2, sign, target, u=0.4):
    zones.append((room, label, [x, y, z], [x, y2, z2], [sign, 0, 0], target, u, 1))


hor(K, "Нарезка", 902, 10570, 1460, 10980, 2140, 500, 0.6)
hor(K, "Мойка", 902, 10625, 2205, 10940, 2525, 500, 0.6)
hor(K, "У СВЧ", 902, 10560, 2667, 11025, 3020, 500, 0.6)
hor(K, "Индукция", 910, 10600, 1115, 11000, 1385, 500, 0.6)
hor(K, "Обеденный стол", 752, 9020, 770, 9410, 2070, 200, 0.4, 4)
hor(O, "Стол в кабинете", 812, 5425, 455, 5795, 1195, 500, 0.6)
hor(B, "Стол в спальне", 812, 290, 340, 925, 640, 500, 0.6)
hor(O, "Кофейная зона", 902, 5310, 3710, 5700, 3850, 300)
hor(B, "Перед шкафом", 14, 230, 3280, 2450, 3770, 150)
hor(H, "Вход", 12, 9930, 6100, 10740, 8020, 100)
hor(H, "Проход", 12, 5270, 4800, 9700, 5460, 100)
hor("36", "Перед стиркой", 12, 3420, 4960, 4510, 5720, 100)
zones.append(
    ("36", "Панель стирки", [3350, 5900, 770], [3880, 5900, 1650], [0, -1, 0], 150, 0.4, 1)
)
hor("38", "Раковина", 855, 6545, 6130, 6780, 7240, 300)
hor("38", "Пол ванной", 12, 6950, 6100, 7960, 7220, 150)
hor("37", "Пол уборной", 12, 5545, 6050, 6090, 6650, 100)
vert("38", "Лицо у зеркала", 7010, 6570, 1400, 6800, 1770, -1, 300, 0.6)
vert(B, "Лицо у консоли", 4140, 595, 1120, 765, 1440, 1, 300, 0.6)
vert(H, "Лицо у входа", 10470, 5320, 1420, 5560, 1750, 1, 200, 0.5)
# eye-position samples looking at screens, never treated as melanopic units
eyes = [
    (O, "Монитор кабинета", [6145, 815, 1200], [-1, 0, 0]),
    (B, "Монитор спальни", [610, 1040, 1200], [0, -1, 0]),
    (K, "Диван", [8280, 3330, 1130], [0, -1, 0]),
    (B, "Изголовье", [4070, 1970, 930], [-1, 0, 0]),
    (O, "Кресло", [6750, 2670, 1100], [-1, 0, 0]),
]
for room, label, p, n in eyes:
    zones.append((room, label, p, p, n, None, None, 1))


def make_points(a, b):
    return (
        np.array(
            np.meshgrid(
                *[np.linspace(x, y, 9) if x != y else [x] for x, y in zip(a, b)], indexing="ij"
            )
        )
        .reshape(3, -1)
        .T.astype(float)
    )


def source(r):
    """Composite midpoint quadrature along the long axis, cosine-power lobe normalized over hemisphere."""
    o = np.array(r["origin"], float)
    if r.get("spot"):
        ax = r["target"] - o
        return o[None, :], ax / np.linalg.norm(ax), r["lumens"], r["beam"]
    axis = 2 if r["wall"] else (0 if r["rect"][3] > r["rect"][4] else 1)
    length = r["length"]
    count = max(3, math.ceil(length / 35))
    pts = o + (((np.arange(count) + 0.5) / count - 0.5) * length)[:, None] * np.eye(3)[axis]
    normal = [1 if r["code"] == "В2" else -1, 0, 0] if r["wall"] else [0, 0, -1]
    return pts, np.array(normal), r["flux_per_m"] * length / 1000, r.get("beam_fwhm", 120)


def blocks(furniture):
    out = {}
    for key, ob in furniture.items():
        if key.startswith(("led-", "canvas", "accent-", "pendant-")) or key in (
            "serving-cart",
            "quartz",
        ):
            continue
        dest = out.setdefault(ob["room"], [])
        for p in ob["parts"]:
            q = np.array(p["q"])
            if max(q[3:]) < 70:
                continue
            dest.append((q[:3], q[:3] + q[3:]))
    # Return walls in nonconvex hall, tiled shaft and bathroom corners.
    out[H].extend([(np.array([5100, 5786, 0]), np.array([9089, 8450, 2540]))])
    return out


def visibility(P, S, boxes):
    """Slab test all finite source/receiver segments against conservatively boxed objects."""
    lo = np.minimum(P.min(0), S.min(0))
    hi = np.maximum(P.max(0), S.max(0))
    inv = 1 / np.where(abs(S[None] - P[:, None]) < 1e-8, 1e-8, S[None] - P[:, None])
    visible = np.ones(inv.shape[:2], bool)
    for a, b in boxes:
        if (b <= lo).any() or (a >= hi).any():
            continue
        ta = (a - P)[:, None] * inv
        tb = (b - P)[:, None] * inv
        t0 = np.maximum(np.minimum(ta, tb).max(2), 1e-6)
        t1 = np.minimum(np.maximum(ta, tb).min(2), 0.999999)
        visible &= t0 >= t1
    return visible


def matrix(P, n, subset, geometry):
    cols = []
    for r in subset:
        S, ax, flux, angle = source(r)
        L = (S[None] - P[:, None]) / 1000
        D = np.maximum(np.linalg.norm(L, axis=2), 0.00001)
        incidence = np.maximum(0, L @ n / D)
        if not incidence.any():
            cols.append(np.zeros(len(P)))
            continue
        cost = np.clip(-L @ ax / D, -1, 1)
        if r.get("spot"):
            a, b = map(math.cos, [math.radians(angle * 0.5), math.radians(angle * 0.275)])
            weight = np.clip((cost - a) / (b - a), 0, 1) / (math.tau * (1 - (a + b) / 2))
        else:
            exponent = math.log(0.5) / math.log(math.cos(math.radians(angle / 2)))
            weight = np.maximum(cost, 0) ** exponent * (exponent + 1) / math.tau
        contrib = weight * incidence * flux / len(S) / D**2
        if contrib.any():
            contrib *= visibility(P, S, geometry)
        cols.append(contrib.sum(1))
    return np.array(cols).T


def compute(rows, furn=items, verbose=False):
    result = []
    obstacles = blocks(furn)
    for room, label, a, b, n, goal, u, mode in zones:
        P = make_points(a, b)
        subset = [r for r in rows if r["room"] == room]
        levels = np.array([r["scenes"] for r in subset]) / 100
        coef = matrix(P, np.array(n), subset, obstacles[room])
        factor = 0.8 if goal else 1.0
        E = coef @ levels * factor
        avg = E.mean(0)
        low = E.min(0)
        high = E.max(0)
        ratio = np.divide(low, avg, out=np.zeros_like(low), where=avg > 1e-6)
        passes = bool(avg[mode] >= goal and ratio[mode] >= u) if goal else None
        if verbose:
            shares = coef.mean(0) * levels[:, mode] * factor
            print(
                "+" if passes else "!" if goal else " ",
                label,
                round(avg[mode]),
                round(low[mode]),
                round(ratio[mode], 2),
                ",".join(
                    r["code"] + "=" + str(round(vv)) for r, vv in zip(subset, shares) if vv > 3
                ),
                "eve/late",
                round(avg[2]),
                round(avg[6]) if len(avg) > 6 else 0,
            )
        result.append(
            dict(
                room=room,
                title=label,
                height=a[2],
                avg=avg.round().astype(int).tolist(),
                low=low.round().astype(int).tolist(),
                high=high.round().astype(int).tolist(),
                u=ratio.round(3).tolist(),
                target=goal,
                min_u=u,
                mode=mode,
                passed=passes,
                grid=[a, b],
                normal=n,
                mf=factor,
                values=E.T.round(1).tolist(),
            )
        )
    return result


def estimates():
    return compute(lights)


if __name__ == "__main__":
    compute(lights, verbose=True)
