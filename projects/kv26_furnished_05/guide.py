"""Standalone lighting review and schedule (coordinates in model millimetres)."""

import csv
import json
from collections import defaultdict

from estimate import estimates, lights, names
from layout import HERE, det, items, rect, v
from shapely.geometry import Polygon, box
from shapely.ops import unary_union


def path(geom):
    if geom.is_empty:
        return ""
    if geom.geom_type != "Polygon":
        return "".join(path(p) for p in geom.geoms)
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in geom.exterior.coords) + "Z"


def svg():
    parts = [
        '<svg role="img" aria-label="Световые линии квартиры в плане" viewBox="-400 -8950 12000 9820"><defs><filter id="soft" x="-90%" y="-90%" width="280%" height="280%"><feGaussianBlur stdDeviation="128"/></filter></defs><g transform="scale(1,-1)">'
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
        if k.startswith(("canvas", "led", "upper", "quartz", "pipe", "screen", "monitor-bar")):
            continue
        g = unary_union([rect(p["q"]) for p in o["parts"] if p["q"][2] < 1300])
        if g.area < 50000:
            continue
        add(f'<path d="{path(g)}" fill="#435051" stroke="#738082" stroke-width="10"/>')
    for a, b in [(870, 1980), (3070, 4180), (5810, 6920), (9490, 10600)]:
        add(f'<path d="M{a} -35H{b}M{a} -99H{b}" stroke="#91adad" stroke-width="17"/>')
    add('<path d="M-36 760V1870M-98 760V1870" stroke="#91adad" stroke-width="17"/>')
    add(
        f'<path d="{path(box(*det.RECESS).intersection(Polygon(v.rooms["26-33"])))}" fill="#ffa36a" fill-opacity=".16" stroke="#ecac75" stroke-width="16" stroke-dasharray="55 30"/>'
    )
    add(
        '<path d="M8770 395H8830L10805 265H10865M10975 265V205" stroke="#9fb4ba" stroke-dasharray="42 38" stroke-width="24"/>'
    )
    add('<circle cx="8770" cy="395" r="44" fill="#283738" stroke="#ecac75" stroke-width="18"/>')
    positions = {
        "К1": (10100, 3130),
        "К2": (8850, 2360),
        "К3": (10565, 2130),
        "К4": (10532, 1215),
        "К5": (8060, 915),
        "К6": (8930, 1260),
        "К7": (10570, 1550),
        "К8": (10820, 3830),
        "К9": (9960, 2770),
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
        "Р1": (6080, 3170),
        "Р2": (5550, 980),
    }
    for row in lights:
        x, y, z, w, d, _h = row["rect"]
        col = {2700: "#ffae59", 3000: "#ffe399", 3500: "#e3f7f9"}[row["kelvin"]]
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
        ("Кабинет", 6360, 1900),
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
            "Центр X, мм",
            "Центр Y, мм",
            "Центр Z, мм",
            "Длина, мм",
            "К",
            "Эскиз, лм/м",
            "День, %",
            "Работа, %",
            "Вечер, %",
            "Ночь, %",
            "Ужин, %",
            "Разогрев, %",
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
                x + a / 2,
                y + b / 2,
                z + h / 2,
                row["length"],
                row["kelvin"],
                row["flux_per_m"],
                *row["scenes"],
                row["elementId"]["guid"],
            ]
        )
table = ""
for code, lights0 in sorted(rows.items(), key=lambda x: (x[1][0]["room"], x[0])):
    r = lights0[0]
    length = " + ".join(str(round(t["length"])) for t in lights0)
    if r["wall"] and len(lights0) == 2:
        length = "2 × " + str(round(r["length"]))
    table += (
        "<tr>"
        + "".join(
            f"<td>{x}</td>"
            for x in [
                code,
                names[r["room"]],
                r["title"],
                length,
                r["kelvin"],
                r["flux_per_m"],
                *r["scenes"],
            ]
        )
        + "</tr>"
    )
total = sum(r["length"] for r in lights if r["rect"][2] > 2400) / 1000
data = (
    (HERE / "guide.tpl")
    .read_text()
    .replace("@SVG@", svg())
    .replace("@ROWS@", table)
    .replace("@TOTAL@", str(round(total, 3)).replace(".", ","))
    .replace("@LIGHTS@", json.dumps({k: v1[0]["scenes"] for k, v1 in rows.items()}))
    .replace("@LUX@", json.dumps(tests, ensure_ascii=False))
)
(HERE / "lighting.html").write_text(data)
