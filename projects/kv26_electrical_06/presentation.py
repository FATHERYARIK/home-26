from marks import *
from native import *

sys.path.insert(0, str(F))
import views

views.HERE = D
ceil = "КВ26 - Потолок (скрыть для 3D)"
base = ["Аннотации - Тексты", "Размеры - Общий"]


def label_create():
    guard()
    assert not (D / "labels.json").exists()
    c("ChangeWindow", {"windowType": "FloorPlan"})
    switch([layerset["Z"]], False)
    li = idx()[layerset["Z"]]
    texts = []
    lines = []
    for p in ps:
        x, y = label(p)
        dx = x - p["x"]
        dy = y - p["y"]
        rad = min(112 / max(1, abs(dx)), 68 / max(1, abs(dy)))
        lines.append(
            dict(
                begCoordinate=dict(x=p["x"] / 1000, y=p["y"] / 1000),
                endCoordinate=dict(x=(x - dx * rad) / 1000, y=(y - dy * rad) / 1000),
                floorInd=0,
                layerIndex=li,
            )
        )
        texts.append(
            dict(
                coordinate=xyz((x, y, 0)),
                text=p["code"],
                style=dict(height=1.12, anchor="MiddleMiddle", fontName="Arial", penIndex=1),
                floorIndex=0,
                layerIndex=li,
            )
        )
    res = []
    for cmd, key, rows in [
        ("CreateLineElements", "linesData", lines),
        ("CreateTexts", "textsData", texts),
    ]:
        es = c(cmd, {key: rows})["elements"]
        res.extend(es)
        (D / "labels.json").write_text(json.dumps(res, indent=1))
        assert len(es) == len(ps) and all("elementId" in e for e in es), es[:2]
    print("Marks", len(res))


def visibility(mode):
    k, source, roof = mode
    return {
        **{v: t not in k for t, v in layerset.items()},
        **{v: t not in source for t, v in layers.items()},
        **{s: True for s in base},
        ceil: not roof,
    }


furn = "KMPBZLDFYRU"
modes = {
    "План с марками": ("PSNTRMZ", furn, False),
    "Розетки и сеть": ("PN", furn, False),
    "Клавиши и регуляторы": ("ST", furn + "IJ", False),
    "Согласовать": ("R", furn, False),
    "Коллектор без экранов": ("M", furn.replace("F", "") + "QJ", False),
    "Примерка фасада": ("MG", furn + "QJ", False),
    "Интерьер": ("PSNTM", furn + "QTIJN", True),
}


def combos():
    current = c(
        "GetLayers", {"attributeIds": [{"attributeId": a["attributeId"]} for a in attr("Layer")]}
    )["layers"]
    outfits = []
    for name, mode in modes.items():
        hidden = visibility(mode)
        rows = []
        for l in current:
            info = {
                k: l[k]
                for k in (
                    "attributeId",
                    "isHidden",
                    "isLocked",
                    "isWireframe",
                    "intersectionGroupNr",
                )
            }
            info["isHidden"] = hidden.get(l["name"], l["isHidden"])
            rows.append(info)
        outfits.append(dict(name="КВ26 • Э06 • " + name, layers=rows))
    r = c(
        "CreateLayerCombinations", {"layerCombinationDataArray": outfits, "overwriteExisting": True}
    )
    print(str(r)[:250])
    check(r)


def select(name):
    v = visibility(modes[name])
    for h in (True, False):
        switch([n for n, j in v.items() if j == h], h)


def captures():
    c("ChangeWindow", {"windowType": "3DModel"})
    select("Коллектор без экранов")
    views.projection("collector", (10.73, 0.32, 1.12), (8.32, 0.72, 1.13), 64)
    views.projection("loops", (10.72, 0.33, 0.59), (9.13, 0.48, 0.71), 48)
    select("Примерка фасада")
    views.projection("cover", (10.73, 0.32, 1.12), (8.32, 0.72, 1.13), 64)
    select("Интерьер")
    for k, t, eye, f in [
        ("bed", (4.60, 1.23, 0.92), (2.93, 1.58, 1.35), 65),
        ("desk", (5.12, 0.95, 0.75), (6.93, 1.28, 1.35), 75),
        ("kitchen", (11.10, 1.95, 1.13), (9.61, 2.15, 1.49), 69),
        ("front", (10.65, 8.37, 1.12), (10.48, 6.18, 1.44), 76),
    ]:
        views.projection(k, t, eye, f)


def finish():
    c("ChangeWindow", {"windowType": "FloorPlan"})
    select("План с марками")
    c("FitInWindow", {"elements": elements("Wall")})
    views.snap("plan")
    print(c("SaveProject"))


if __name__ == "__main__":
    if "--label" in sys.argv:
        label_create()
    combos()
    if "--views" in sys.argv:
        captures()
    finish()
