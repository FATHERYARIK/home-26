"""Reflection geometry, selected shadow points and night wayfinding checks."""

from estimate import *

views = [
    ("Кабинет", O, 0, 5355, 464, 1178, 907, 1310, 6145, 815, 1200),
    ("Спальня", B, 1, 298, 309, 841, 900, 1210, 1040, 610, 1200),
    ("ТВ кухни", K, 1, 416, 7290, 8950, 658, 1592, 3330, 8290, 1130),
    ("ТВ кабинета", O, 0, 5204, 2118, 3032, 1120, 1630, 6750, 2680, 1100),
]


def glare(rows):
    reports = []
    for name, room, axis, face, left, right, bot, top, eye, centre, h in views:
        risks = {}
        for r in rows:
            if r["room"] != room:
                continue
            S, u, _, _ = source(r)
            S = S[S[:, axis] > face]
            if not len(S):
                continue
            for z in (h - 100, h, h + 100):
                for t in (centre - 120, centre, centre + 120):
                    eye_m = np.array([face * 2 - eye, t, z], float)
                    if axis:
                        eye_m = eye_m[[1, 0, 2]]
                    proj = (
                        eye_m + (S - eye_m) * ((eye - face) / (S[:, axis] - eye_m[axis]))[:, None]
                    )
                    hits = (
                        (proj[:, 1 - axis] >= left)
                        & (proj[:, 1 - axis] <= right)
                        & (proj[:, 2] >= bot)
                        & (proj[:, 2] <= top)
                    )
                    delta = proj - S
                    cos = (delta @ u) / np.linalg.norm(delta, axis=1)
                    hits &= cos > (math.cos(math.radians(r["beam"] / 2)) if r.get("spot") else 0.0)
                    if hits.any():
                        risks[r["code"]] = [NAMES[i] for i, x in enumerate(r["scenes"]) if x]
        reports.append(dict(label=name, reflection=risks))
    return reports


def diagnostic(rows):
    geo = blocks(items)

    def task(room, name, a, b, scene):
        ss = [r for r in rows if r["room"] == room]
        E = matrix(make_points(a, b), np.array([0, 0, 1]), ss, geo[room]) @ np.array(
            [r["scenes"][scene] / 100 for r in ss]
        )
        return dict(
            title=name,
            mode=NAMES[scene],
            min=round(E.min(), 1),
            avg=round(E.mean(), 1),
            max=round(E.max(), 1),
            grid=[a, b],
        )

    return [
        task(K, "Задняя кромка под лотком", [10967, 2476, 902], [10980, 2510, 902], 1),
        task(B, "Сбоку от кровати", [3470, 3310, 14], [4030, 3750, 14], 3),
        task(B, "К двери спальни", [3500, 3790, 14], [4060, 4430, 14], 3),
        task("36", "У стиральной машины", [3580, 4880, 14], [4210, 5570, 14], 3),
        task(H, "Подход к уборной", [5240, 5000, 14], [5990, 5620, 14], 3),
        task("37", "Перед унитазом", [5560, 6120, 14], [5980, 6670, 14], 3),
        task("38", "У тумбы ванной", [6960, 6300, 14], [7330, 7000, 14], 3),
        task(O, "Клавиатура вечером", [5540, 543, 790], [5686, 969, 790], 6),
    ]


if __name__ == "__main__":
    print(glare(lights))
    print(diagnostic(lights))
