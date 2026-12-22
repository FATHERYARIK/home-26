"""Build native, independently movable furniture groups in the new document."""

import math
from collections import defaultdict

from atelier import PALETTE
from layout import HERE, TARGET, items, json, sources, sys, validate

sys.path.insert(0, str(HERE.parents[1] / "tools"))
from ac import AC

ac = AC()
c = ac.tapir


def guard():
    assert c("GetProjectInfo")["projectPath"] == str(TARGET)
    sources()


guard()


def attr(t):
    return c("GetAttributesByType", {"attributeType": t})["attributes"]


def elements(t):
    return c("GetElementsByType", {"elementType": t})["elements"]


names = {
    "K": "Кухня и техника",
    "M": "Мебель",
    "P": "Сантехника",
    "B": "Котёл и счётчик • эскиз",
    "Z": "Зефирчик",
    "L": "Свет",
    "D": "Декор",
    "F": "Съёмный фасад котла • согласовать",
}
layers = {k: "КВ26 • 02 • " + s for k, s in names.items()}


layers["F"] = "КВ26 • 03 • Фасад котла (эскиз)"


layers.update(
    R="КВ26 • 06 • Фасад нижней сушки",
    T="КВ26 • 04 • Полотно потолка",
    Q="КВ26 • 04 • Кварцевая плитка",
    Y="КВ26 • 04 • Труба над окном",
    I="КВ26 • 04 • Линии потолка",
    J="КВ26 • 04 • Локальный свет",
    N="КВ26 • 04 • Источники света 3D",
)


layers["V"] = "КВ26 • 06 • Столик у окна • только для проверки"
layers["U"] = "КВ26 • 06 • Доска у фартука"


def category(k):
    if k == "light-detail" or k.startswith("guide-"):
        return "J"
    if k == "serving-cart":
        return "V"
    if k == "board-upright":
        return "U"
    if k in ("bread-bin", "board-stand", "kettle-light"):
        return "K"
    if k.startswith(("accent-", "pendant-")):
        return "J"
    if k == "dryer-front":
        return "R"
    if k.startswith("wet-"):
        return "K"
    if k.startswith("canvas-"):
        return "T"
    if k == "quartz":
        return "Q"
    if k == "pipe":
        return "Y"
    if k.startswith("led-"):
        return "I" if items[k]["parts"][0]["q"][2] > 2400 else "J"

    if k.startswith("screen"):
        return "F"
    if k in ("meter", "boiler"):
        return "B"
    if k.startswith("cat-"):
        return "Z"
    if k.startswith("linear-") or k == "kitchen-pendant":
        return "L"
    if k.startswith("bath") or k in ("wc-basin", "toilet", "laundry"):
        return "P"
    if k in (
        "kettle",
        "plinth-dw",
        "dry-cups",
        "dry-base",
        "dry-rack",
        "dry-tray",
        "dry-plates",
        "backsplash",
        "waste",
        "hob",
        "tap",
        "microwave",
        "dish-door",
        "oven-base",
        "prep-window",
        "worktop",
        "prep",
        "oven",
        "landing",
        "dishwasher",
        "sink",
        "fridge",
        "fridge-unit",
        "hood",
        "tower",
        "fridge-front",
    ) or k.startswith("upper-"):
        return "K"
    if k.endswith(("lamp", "plant", "-art")):
        return "D"
    return "M"


materials = {
    "oak": "Дерево - Дуб Светлый",
    "dark": "Краска - Антрацит",
    "white": "Керамика - Фарфор",
    "metal": "Металл - Сталь Нержавеющая",
    "linen": "Ткань - 01",
    "blue": "Стекло - Голубое",
    "mirror": "Стекло - Зеркало",
    "sage": "Краска - Селадон",
    "stone": "Камень - Мрамор Каррарский Белый",
    "clay": "Краска - Песок Сиенна",
    "sand": "Краска - Песочно-Бежевая",
    "iron": "Металл - Железо",
    "screen": "Краска - Черная Слоновая Кость",
    "cream": "Краска - Белила Титановые",
}
surfs = {r["name"]: r["attributeId"] for r in attr("Surface")}


def xyz(vals):
    return dict(zip("xyz", [round(v / 1000, 8) for v in vals]))


def body(w, d, h, shape):
    front = shape == "frontRound"
    if front:
        d, h = h, d
    vertices = []
    faces = []
    if shape == "rounded":
        r = min(w * 0.18, d * 0.18, 52)
        ring = [
            (x + r * math.cos(i * math.pi / 8), y + r * math.sin(i * math.pi / 8))
            for j, (x, y) in enumerate([(w - r, d - r), (r, d - r), (r, r), (w - r, r)])
            for i in range(4 * j, 4 * j + 5)
        ]
    else:
        ring = [
            (w * (1 + math.cos(i * math.pi / 12)) / 2, d * (1 + math.sin(i * math.pi / 12)) / 2)
            for i in range(24)
        ]
    n = len(ring)
    for z in [0, h]:
        vertices.extend([xyz([x, h - z, y] if front else [x, y, z]) for x, y in ring])
    faces = [list(range(n - 1, -1, -1)), list(range(n, n * 2))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    return {
        "bodyType": "Solid",
        "vertices": vertices,
        "polygons": [{"vertexIds": f} for f in faces],
        "edgeDefault": "HardHidden",
    }


finishes = {
    **PALETTE,
    "glass-black": ("Техника • дымчатое стекло", (51, 56, 61)),
    "kitchen-oak": ("Дуб тёплый • фасады", (180, 123, 80)),
    "silk": ("Матовый белый • кухня", (253, 251, 246)),
    "plinth": ("Цоколь • тёмная бронза", (77, 60, 51)),
    "graphite": ("Графит • профиль", (31, 30, 31)),
    "porcelain": ("Столешница • тёплый белый", (247, 242, 232)),
    "tile0": ("Светлый мёд 1", (240, 204, 160)),
    "tile1": ("Светлый мёд 2", (246, 212, 171)),
    "tile2": ("Светлый мёд 3", (240, 207, 166)),
    "canvas": ("Белое матовое полотно", (246, 245, 242)),
    "glow2200": ("Рассеиватель ночной", (255, 173, 109)),
    "glow2700": ("Рассеиватель вечер", (255, 205, 150)),
    "glow3000": ("Рассеиватель тёплый", (255, 228, 184)),
    "glow3500": ("Рассеиватель рабочий", (255, 242, 218)),
    "seam": ("Стык плитки", (174, 141, 103)),
}
materials.update({k: "КВ26 • 04 • " + a for k, (a, t) in finishes.items()})


def create_materials():
    guard()
    data = []
    for k, (_, values) in finishes.items():
        color = dict(zip(("red", "green", "blue"), [n / 255 for n in values]))
        spec = {
            "name": materials[k],
            "surfaceColor": color,
            "materialType": "Matte",
            "ambientReflection": 81,
            "diffuseReflection": 80,
            "specularReflection": 1,
            "shine": 0,
        }
        if k.startswith("glow") or k == "opal":
            spec.update(materialType="Glowing", emissionColor=color, emissionAttenuation=1)
        if k in ("kitchen-oak", "clove"):
            spec.update(
                ambientReflection=66,
                diffuseReflection=65,
                materialType="General",
                texture={
                    "name": "Дерево - Дуб Светлый -opt",
                    "xSize": 2.85,
                    "ySize": 1.35,
                    "useAlphaChannel": False,
                    "alphaChannelChangesSurfaceColor": False,
                    "alphaChannelChangesAmbientColor": False,
                    "rotationAngle": 90,
                },
            )
        if k.startswith("tile"):
            spec.update(
                materialType="General",
                texture={
                    "name": "Дерево - Дуб Светлый -opt",
                    "xSize": [1.88, 2.35, 2.56][int(k[-1])],
                    "ySize": [1.8, 2.02, 2.3][int(k[-1])],
                    "rotationAngle": math.pi / 2,
                },
            )
        data.append(spec)
    print(str(c("CreateSurfaces", {"surfaceDataArray": data, "overwriteExisting": True}))[:120])
    surfs.update({r["name"]: r["attributeId"] for r in attr("Surface")})
    assert all(materials[k] in surfs for k in finishes)
    slab = json.loads((HERE.parent / "kv26_replanning_02" / "ids.json").read_text())["screed"]
    check(
        c(
            "ModifySlabs",
            {
                "slabsWithDetails": [
                    dict(
                        **slab,
                        topMaterial={"overridden": True, "attributeId": surfs[materials["seam"]]},
                    )
                ]
            },
        )
    )


def mesh(rings):
    n = len(rings[0])
    faces = [list(range(n - 1, -1, -1)), list(range(len(rings) * n - n, len(rings) * n))]
    for t in range(len(rings) - 1):
        for i in range(n):
            a, b = t * n + i, t * n + (i + 1) % n
            faces.append([a, b, b + n, a + n])
    return {
        "bodyType": "Solid",
        "vertices": [xyz(pt) for ring in rings for pt in ring],
        "polygons": [{"vertexIds": f} for f in faces],
        "edgeDefault": "HardHidden",
    }


def special(p):
    _x, _y, _z, w, d, h = p["q"]
    if p["form"] == "loft":
        result = mesh(p["rings"])
        fs = result["polygons"]
        result["polygons"] = fs[:2] + [
            {"vertexIds": [v[0], v[j], v[j + 1]]}
            for f in fs[2:]
            for v in [f["vertexIds"]]
            for j in (1, 2)
        ]
        return result
    if p["form"] == "prism":
        return mesh([[(a, b, c) for a, b in p["polygon"]] for c in [0, h]])
    circle = [a * math.pi / 12 for a in range(24)]
    if p["form"] == "barrel":
        return mesh(
            [
                [(w / 2 * (1 + math.cos(a)), v, h / 2 * (1 - math.sin(a))) for a in circle]
                for v in (0, d)
            ]
        )
    if p["form"] in ("grip", "pour"):
        outline = (
            [
                (64, 0),
                (30, 0),
                (11, 8),
                (0, 31),
                (0, 171),
                (11, 190),
                (30, 198),
                (64, 198),
                (64, 176),
                (34, 176),
                (22, 164),
                (22, 34),
                (34, 22),
                (64, 22),
            ]
            if p["form"] == "grip"
            else [(0, 0), (0, 79), (32, 79), (27, 42)]
        )
        return mesh([[(u, v, t) for v, t in reversed(outline)] for u in (0, w)])
    if p["form"] in ("runoff", "drain-left", "drain-right"):
        # Rails converge over the bowl at the discharge end.
        ya, yb, back0, back1 = {
            "runoff": (10, d - 76, 0, d),
            "drain-right": (10, d, 0, 3),
            "drain-left": (0, 3, d - 3, d),
        }[p["form"]]
        # Full-width collector under all four feet of the basket. Only the
        # 39 mm lip over the sink tapers to the narrow slot behind the board.
        pts = [(0, ya), (39, back0), (w, back0), (w, back1), (39, back1), (0, yb)]
        return mesh([[(x, y, z + 13 * x / w) for x, y in pts] for z in (0, h - 13)])
    if p["form"] == "scourer":
        return mesh(
            [
                [(w / 2 * (1 + r * math.cos(t)), d / 2 * (1 + r * math.sin(t)), z) for t in circle]
                for z, r in [
                    (0, 0.53),
                    (5, 0.74),
                    (9, 0.82),
                    (13, 0.94),
                    (17, 0.89),
                    (21, 0.97),
                    (24, 0.92),
                    (28, 1),
                    (32, 0.9),
                    (37, 0.93),
                    (41, 0.78),
                    (45, 0.81),
                    (48, 0.64),
                    (51, 0.4),
                ]
            ]
        )
    if p["form"] == "dial":
        return mesh(
            [
                [(u, d / 2 * (1 + math.cos(t)), h / 2 * (1 + math.sin(t))) for t in circle]
                for u in (0, w)
            ]
        )
    if p["form"] == "arch":
        r = d / 2
        R = w / 2 - r
        return mesh(
            [
                [
                    (
                        w / 2 + (R + r * math.cos(a)) * math.cos(t),
                        r + r * math.sin(a),
                        (R + r * math.cos(a)) * math.sin(t),
                    )
                    for a in circle
                ]
                for t in (i * math.pi / 32 for i in range(33))
            ]
        )
    if p["form"] in ("pipe-slant", "pipe-return"):
        r = h / 2
        return mesh(
            [
                [(x, cy + r * math.cos(a), r + r * math.sin(a)) for a in circle]
                for x, cy in (
                    ((0, d - r), (w, r)) if p["form"] == "pipe-slant" else ((0, r), (w, d - r))
                )
            ]
        )
    if p["form"] in ("elbow", "elbow-back", "elbow-up"):

        def orient_turn(x, y, z):
            if p["form"] == "elbow-up":
                return w - x, y, h - z
            if p["form"] == "elbow-back":
                return w - y, x, z
            return x, y, z

        return mesh(
            [
                [
                    orient_turn(
                        (60 + 40 * math.cos(a)) * math.cos(b),
                        40 + 40 * math.sin(a),
                        (60 + 40 * math.cos(a)) * math.sin(b),
                    )
                    for a in circle
                ]
                for b in [i * math.pi / 24 for i in range(13)]
            ]
        )
    return body(w, d, h, p["form"])


def morph(p):
    x, y, z, w, d, h = p["q"]
    result = {
        "basePoint": xyz([x, y, z]),
        "surfaceId": surfs[materials[p["mat"]]],
        "floorIndex": 0,
        "uncutLinePen": 1,
        "cutLinePen": 1,
    }
    if p["mat"].startswith("glow"):
        result["body"] = mesh([[(0, 0, c), (w, 0, c), (w, d, c), (0, d, c)] for c in (0, h)])
        for face in result["body"]["polygons"]:
            face["surfaceId"] = result["surfaceId"]
    elif p["form"] in ("box", "light"):
        result["size"] = xyz([w, d, h])
    else:
        result["body"] = special(p)
        for face in result["body"]["polygons"]:
            face["surfaceId"] = result["surfaceId"]
    return result


def switch(names, hide):
    c(
        "CreateLayers",
        {
            "layerDataArray": [{"name": n, "isHidden": hide} for n in names],
            "overwriteExisting": True,
        },
    )


def check(res):
    for r in res.get("executionResults", []):
        assert r.get("success"), r
    return res


manifest = HERE / "groups.json"


def create(working=None):
    validate()
    guard()
    source = working or HERE.parent / "kv26_furnished_03"
    assert not manifest.exists() or (
        working and (working / "groups.json").read_bytes() == manifest.read_bytes()
    )
    previous = json.loads((source / "furniture.json").read_text())["items"]
    saved = json.loads((source / "groups.json").read_text())
    assert {e["elementId"]["guid"] for es in saved.values() for e in es} == {
        e["elementId"]["guid"] for e in elements("Morph")
    }
    updated = {key for key in set(previous) | set(items) if previous.get(key) != items.get(key)}
    create_materials()

    print("Changed:", sorted(updated))
    remove = [e for key in updated for e in saved.get(key, [])]
    c(
        "CreateLayers",
        {
            "layerDataArray": [
                {"name": s, "isHidden": False, "intersectionGroupNr": 0} for s in layers.values()
            ],
            "overwriteExisting": True,
        },
    )
    idx = {a["name"]: a["index"] for a in attr("Layer")}
    data = [(key, morph(p)) for key, i in items.items() if key in updated for p in i["parts"]]
    groups = defaultdict(list, {key: es for key, es in saved.items() if key not in updated})
    check(c("DeleteElements", {"elements": remove}))
    assert len(elements("Morph")) == sum(map(len, groups.values()))
    for i in range(0, len(data), 32):
        batch = data[i : i + 32]
        es = c("CreateMorphs", {"morphsData": [p for k, p in batch]})["elements"]
        assert len(es) == len(batch)
        for (key, _), e in zip(batch, es, strict=True):
            if "elementId" in e:
                groups[key].append(e)
        manifest.write_text(json.dumps(groups, indent=1))
        assert all("elementId" in e for e in es), [e for e in es if "elementId" not in e]
        check(
            c(
                "SetDetailsOfElements",
                {
                    "elementsWithDetails": [
                        dict(**e, details={"layerIndex": idx[layers[category(k)]]})
                        for e, (k, _) in zip(es, batch, strict=True)
                    ]
                },
            )
        )
        print(i + len(es))
    (HERE / "furniture.json").write_text(
        json.dumps({"units": "mm", "items": items}, ensure_ascii=False, indent=1)
    )
    result = c(
        "CreateGroups",
        {
            "elementGroups": [
                {"elements": es} for k, es in groups.items() if k in updated and len(es) > 1
            ]
        },
    )
    print(str(result)[:260])
    switch(
        [
            "Аннотации - Тексты",
            "Размеры - Общий",
            layers["I"],
            layers["T"],
            layers["Q"],
            layers["N"],
            layers["V"],
        ],
        True,
    )
    print(c("SaveProject"))


def verify():
    guard()
    audit = validate()
    idx = {a["name"]: a["index"] for a in attr("Layer")}
    groups = json.loads(manifest.read_text())
    parts = [
        (k, e, p) for k, i in items.items() for e, p in zip(groups[k], i["parts"], strict=True)
    ]
    assert len(parts) == len(elements("Morph"))
    for start in range(0, len(parts), 32):
        batch = parts[start : start + 32]
        rows = c("GetDetailsOfElements", {"elements": [e for k, e, p in batch]})[
            "detailsOfElements"
        ]
        for row, (k, e, p) in zip(rows, batch, strict=True):
            assert row["type"] == "Morph" and row["layerIndex"] == idx[layers[category(k)]], k
            d = row["details"]
            for i, a in enumerate("xyz"):
                vs = [v[a] for v in d["body"]["vertices"]]
                assert abs(1000 * (d["origin"][a] + min(vs)) - p["q"][i]) < 0.1, (
                    k,
                    a,
                    d["origin"],
                    min(vs),
                    p["q"],
                )
                assert abs(1000 * (max(vs) - min(vs)) - p["q"][i + 3]) < 0.1, (
                    k,
                    a,
                    min(vs),
                    max(vs),
                    p["q"],
                )
            assert d["body"].get("isClosed", True), k
    audit.update(native_parts=len(parts), sources_unchanged=True)
    (HERE / "audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2))
    print(audit)


if __name__ == "__main__":
    if "--create" in sys.argv:
        create()
    verify()
