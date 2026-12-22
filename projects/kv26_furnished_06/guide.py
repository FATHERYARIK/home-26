"""Standalone lighting review and schedule (coordinates in model millimetres)."""

import csv
import json
from collections import defaultdict

from estimate import estimates, lights, names
from lightplan import NAMES
from visual_checks import diagnostic, glare
from layout import HERE, det, items, rect, v
from shapely.geometry import box
from shapely.ops import unary_union


def path(geom):
    if geom.is_empty:
        return ""
    if geom.geom_type != "Polygon":
        return "".join(path(p) for p in geom.geoms)
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in geom.exterior.coords) + "Z"


def svg():
    parts = [
        '<svg role="img" aria-label="Освещение квартиры в плане" viewBox="-400 -8950 12000 9820"><defs><filter id="soft" x="-90%" y="-90%" width="280%" height="280%"><feGaussianBlur stdDeviation="128"/></filter></defs><g transform="scale(1,-1)">'
    ]
    add = parts.append
    for k, room in v.rooms.items():
        p = det.Polygon(room)
        add(f'<path d="{path(p)}" fill="#283738" stroke="#101e22" stroke-width="87"/>')
    for a in [
        (3400, 4510, 4365, 4680),
        (4630, 4755, 5120, 5785),
        (6130, 4280, 6910, 4365),
        (5370, 5785, 6050, 5960),
        (6920, 5785, 7720, 5960),
        (9170, 4290, 10545, 4365),
        (9960, 8565, 10940, 8740),
    ]:
        add(f'<path d="{path(box(*a).buffer(45, join_style=2))}" fill="#283738"/>')
    for k, o in items.items():
        if k.startswith(
            (
                "serving-cart",
                "guide-",
                "canvas",
                "accent-",
                "pendant-",
                "bedroom-rug",
                "led",
                "upper",
                "quartz",
                "pipe",
                "screen",
                "monitor-bar",
            )
        ):
            continue
        g = unary_union([rect(p["q"]) for p in o["parts"] if p["q"][2] < 1300])
        if g.area < 50000:
            continue
        add(f'<path d="{path(g)}" fill="#435051" stroke="#738082" stroke-width="10"/>')
    for a, b in [(870, 1980), (3070, 4180), (5810, 6920), (9490, 10600)]:
        add(f'<path d="M{a} -35H{b}M{a} -99H{b}" stroke="#91adad" stroke-width="17"/>')
    add('<path d="M-36 760V1870M-98 760V1870" stroke="#91adad" stroke-width="17"/>')
    add(
        f'<path d="{path(box(*det.RECESS).union(box(*det.SERVICE)))}" fill="#ffa36a" fill-opacity=".16" stroke="#ecac75" stroke-width="16" stroke-dasharray="55 30"/>'
    )
    add(
        '<path d="M9120 50H10640L10805 110H10865M10975 110V50" stroke="#9fb4ba" stroke-dasharray="42 38" stroke-width="24"/>'
    )
    add('<circle cx="9120" cy="50" r="44" fill="#283738" stroke="#ecac75" stroke-width="18"/>')
    positions = {
        "П6": (3700, 6090),
        "П7": (5550, 4560),
        "В3": (6840, 6460),
        "Т2": (5960, 6150),
        "Р9": (5750, 645),
        "С12": (3080, 4230),
        "С13": (3700, 3370),
        "С14": (4360, 4000),
        "К1": (10100, 3250),
        "К2": (8850, 2360),
        "К3": (10565, 2130),
        "К4": (10600, 795),
        "К5": (8060, 915),
        "К6": (8930, 1260),
        "К7": (10570, 1280),
        "К8": (10820, 3200),
        "К9": (9990, 2540),
        "В1": (7540, 6550),
        "В2": (6720, 7120),
        "С1": (2350, 2900),
        "С2": (1040, 3140),
        "С3": (2870, 2270),
        "С4": (4250, 600),
        "С5": (4290, 1550),
        "С6": (4290, 3050),
        "С7": (590, 177),
        "С8": (1050, 852),
        "Т1": (5920, 6690),
        "П1": (10050, 5630),
        "П2": (4010, 5180),
        "П3": (10770, 5790),
        "Р3": (6260, 3710),
        "Р4": (6640, 1550),
        "Р5": (6090, 1160),
        "Р6": (5530, 3920),
        "Р7": (5520, 2680),
        "Р8": (5560, 165),
        "С9": (3670, 2500),
        "С10": (1570, 2620),
        "С11": (65, 565),
        "К10": (9730, 1450),
        "П4": (8610, 5540),
        "П5": (10540, 7150),
        "Р1": (6080, 3170),
        "Р2": (5550, 980),
    }
    for row in lights:
        x, y, z, w, d, _h = row["rect"]
        col = {2200: "#ff834c", 2700: "#ffae59", 3000: "#ffe399", 3500: "#e3f7f9"}[row["kelvin"]]
        if row.get("spot"):
            tx, ty, _ = row["target"]
            u, vv, _ = row["origin"]
            add(
                f'<g data-code="{row["code"]}" stroke="{col}" fill="none"><path d="M{u} {vv} L{tx} {ty}" stroke-width="20" stroke-dasharray="45 35"/><circle cx="{u}" cy="{vv}" r="62" stroke-width="24"/><circle cx="{tx}" cy="{ty}" r="40" fill="{col}"/></g>'
            )
            continue
        if not row["wall"]:
            line = f"M{x + w / 2 if w < d else x} {y if w < d else y + d / 2}" + (
                f"v{d}" if w < d else f"h{w}"
            )
        else:
            line = f"M{x} {y - 25}v75"
        add(
            f'<g data-code="{row["code"]}" stroke="{col}" fill="none" stroke-linecap="round"><path d="{line}" stroke-width="260" opacity=".42" filter="url(#soft)"/><path d="{line}" stroke-width="{46 if z > 2400 else 33}"/></g>'
        )
    add("</g>")
    for k, (x, y) in positions.items():
        add(
            f'<text x="{x}" y="{-y + 54}" font-size="189" fill="#f9f6e9" stroke="#283738" stroke-width="37" paint-order="stroke">{k}</text>'
        )
    for title, x, y in [
        ("Спальня", 1175, 2000),
        ("Кабинет", 6170, 2190),
        ("Кухня", 9630, 2130),
        ("Прихожая", 7910, 5450),
        ("Ванная", 8340, 6790),
        ("Вход", 10490, 8660),
    ]:
        add(f'<text x="{x}" y="{-y}" font-size="196" fill="#b5cbcb">{title}</text>')
    return "".join(parts) + "</svg>"


rows = defaultdict(list)
for r in lights:
    rows[r["code"]].append(r)
tests = estimates()
(HERE / "estimate.json").write_text(json.dumps(tests, indent=1, ensure_ascii=False))
with (HERE / "lighting.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(
        [
            "Свет",
            "Помещение",
            "Назначение",
            "Источник X, мм",
            "Источник Y, мм",
            "Источник Z, мм",
            "Длина, мм",
            "К",
            "Эскиз, лм/м",
            "День, %",
            "Работа, %",
            "Вечер, %",
            "Ночь, %",
            "Ужин, %",
            "Разогрев, %",
            "Поздняя работа, %",
            "Сон, %",
            "Поток одного прибора, лм",
            "Угол на полусиле, °",
            "Внешний угол спота, °",
            "Поток спота, лм",
            "Цель X, мм",
            "Цель Y, мм",
            "Цель Z, мм",
            "Archicad GUID",
        ]
    )
    for row in lights:
        x, y, z, a, b, h = row["rect"]
        w.writerow(
            [
                row["code"],
                names[row["room"]],
                row["title"],
                *[round(t, 2) for t in row["origin"]],
                row["length"],
                row["kelvin"],
                row["flux_per_m"],
                *row["scenes"],
                row["rated_lm"],
                row.get("beam_fwhm") or "",
                row.get("beam", ""),
                row.get("lumens", ""),
                *row.get("target", ["", "", ""]),
                row["elementId"]["guid"],
            ]
        )


def render_table(keys):
    table = ""
    for code in keys:
        entries = rows[code]
        r = entries[0]
        size = " + ".join(str(round(t["length"])) for t in entries)
        if r["wall"]:
            size = "2 × " + str(round(r["length"]))
        if r.get("spot"):
            size = ("2 × " if len(entries) > 1 else "") + str(r["beam"]) + "°"
        fields = [
            code,
            "Пара над столом" if code == "К10" else r["title"],
            size,
            r["kelvin"],
            round(sum(e["rated_lm"] for e in entries)),
            r.get("beam_fwhm") or "—",
            *r["scenes"],
        ]
        table += "<tr>" + "".join(f"<td>{x}</td>" for x in fields) + "</tr>"
    return table


keys = sorted(rows, key=lambda s: ("КРСПВТ".index(s[0]), int(s[1:])))
details = dict(zones=tests, route=diagnostic(lights), screens=glare(lights), modes=NAMES)
assert all(t["passed"] for t in tests if t["target"])
assert all(len(r["scenes"]) == len(NAMES) and r["scenes"][-1] == 0 for r in lights)
(HERE / "light_checks.json").write_text(json.dumps(details, indent=1, ensure_ascii=False))
with (HERE / "light_points.csv").open("w", encoding="utf-8-sig", newline="") as f:
    import numpy as np
    from estimate import make_points

    w = csv.writer(f, delimiter=";")
    w.writerow(
        [
            "Зона",
            "X мм",
            "Y мм",
            "Z мм",
            "Нормаль",
            "Коэффициент эксплуатации",
            *[s + " лк" for s in NAMES],
        ]
    )
    for z in tests:
        for pt, levels in zip(make_points(*z["grid"]), np.array(z["values"]).T, strict=True):
            w.writerow([z["title"], *pt, z["normal"], z["mf"], *levels])
from base64 import b64encode

data = (HERE / "guide.tpl").read_text()
for name in ["work", "late"]:
    data = data.replace(
        "@" + name.upper() + "@",
        "data:image/png;base64,"
        + b64encode((HERE / ("study_" + name + ".png")).read_bytes()).decode(),
    )
for a, b in dict(
    SVG=svg(),
    DATA=json.dumps(details, ensure_ascii=False),
    LIGHTS=json.dumps({k: rows[k][0]["scenes"] for k in rows}, ensure_ascii=False),
    TABLE1=render_table(keys[:19]),
    TABLE2=render_table(keys[19:]),
    COUNT=str(len(lights)),
    GROUPS=str(len(rows)),
).items():
    data = data.replace("@" + a + "@", b)
(HERE / "lighting.html").write_text(data)
