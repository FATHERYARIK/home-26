from rev import *
import native as n
from native import guard, c, attr, elements, mesh, xyz, surfs, idx, switch, check
from presentation import visibility, furn
import views

views.HERE = root
names = dict(
    C="Полотно с вырезами",
    T="Чёрная шина",
    A="Адаптеры и споты",
    H="Опоры до плиты",
    L="Профили световых линий",
    F="Съёмные экраны • согласовать",
    G="Экран коллектора и трубы",
    B="Переход к кухне",
    D="Фасад узкой секции",
    U="Вкладыш для чашек",
    W="Сервировка у окна",
    V="Сервировка в углу",
    X="Предыдущие детали • скрыто",
)
lv = {k: "КВ26 • 07 • " + name for k, name in names.items()}
manifest = root / "new.json"


def body(g, q):
    x, y, z, w, d, h = q
    coords = {}
    faces = []

    def vid(p, t):
        key = (p[0] - x, p[1] - y, t)
        if key not in coords:
            coords[key] = len(coords)
        return coords[key]

    for part in sh.constrained_delaunay_triangles(g).geoms:
        pts = list(sh.orient_polygons(part).exterior.coords)[:-1]
        faces.extend([[vid(a, h) for a in pts], [vid(a, 0) for a in reversed(pts)]])
    for ring in [g.exterior, *g.interiors]:
        pts = list(ring.coords)
        for a, b in zip(pts, pts[1:]):
            faces.append([vid(a, 0), vid(b, 0), vid(b, h), vid(a, h)])
    edges = Counter((a, b) for face in faces for a, b in zip(face, face[1:] + face[:1]))
    assert all(edges[a, b] == edges[b, a] == 1 for a, b in edges)
    return dict(
        bodyType="Solid",
        vertices=[xyz(k) for k in coords],
        polygons=[dict(vertexIds=f) for f in faces],
        edgeDefault="HardHidden",
    )


def payload(a):
    q = a["q"]
    m = a["mat"]
    mat = surfs[n.ac.materials.get(m, n.colors["black"])]
    obj = n.solid(dict(q=q, c="white", axis=a.get("axis", "")))
    if "rings" in a:
        obj["body"] = mesh(a["rings"])
    if "poly" in a:
        obj["body"] = body(a["poly"], q)
    obj["surfaceId"] = mat
    if "body" in obj:
        obj.pop("size", None)
        for face in obj["body"]["polygons"]:
            face["surfaceId"] = mat
    return obj


def assign(rows):
    ids = idx()
    for i in range(0, len(rows), 60):
        check(
            c(
                "SetDetailsOfElements",
                {
                    "elementsWithDetails": [
                        dict(**e, details={"layerIndex": ids[lv[t]]}) for e, t in rows[i : i + 60]
                    ]
                },
            )
        )


def install():
    guard()
    assert not manifest.exists()
    assert not audit()
    records = [(k, payload(a)) for k, g in groups.items() for a in g]
    c("ChangeWindow", {"windowType": "FloorPlan"})
    switch(list(n.layers.values()) + list(el.layerset.values()), False)
    c(
        "CreateLayers",
        dict(
            layerDataArray=[
                dict(name=l, isHidden=False, intersectionGroupNr=0) for l in lv.values()
            ],
            overwriteExisting=True,
        ),
    )
    prior = [(e, "X") for k in old_keys for e in lib[k]]
    was = c("GetSuspendGroupsMode")["suspendGroups"]
    try:
        c("SetSuspendGroupsMode", {"suspendGroups": True})
        assign(prior)
    finally:
        c("SetSuspendGroupsMode", {"suspendGroups": was})
    arr = defaultdict(list)
    for start in range(0, len(records), 28):
        rows = records[start : start + 28]
        result = c("CreateMorphs", dict(morphsData=[r for _, r in rows]))
        es = result["elements"]
        for (k, p), e in zip(rows, es, strict=True):
            if "elementId" in e:
                arr[k].append(e)
        manifest.write_text(json.dumps(arr, indent=1))
        assert all("elementId" in e for e in es), [
            (k, e) for (k, p), e in zip(rows, es) if "elementId" not in e
        ]
        assign([(e, classes[k]) for (k, p), e in zip(rows, es)])
        print("Created", start + len(rows))
    print(
        str(
            c(
                "CreateGroups",
                dict(elementGroups=[dict(elements=v) for v in arr.values() if len(v) > 1]),
            )
        )[:100]
    )
    select("Интерьер")
    print(c("SaveProject"))


core = furn + "QIYNJ"
main = "CTAH LFBUDG".replace(" ", "")
settings = {
    "Интерьер": ("PSNTM", core, True, main + "W"),
    "Тележка под котлом • примерка": ("PSNTM", core, True, main + "V"),
    "Доступ к коллектору": ("M", core, True, main.replace("G", "")),
    "Обслуживание котла": ("M", core.replace("F", ""), True, "CTAHL"),
    "Чашки": ("PSNTM", core, True, main.replace("D", "") + "W"),
    "Каркас без полотна": ("", core, True, "TAHLFBUDW"),
    "Потолок сверху": ("", "I", False, "TAHL"),
    "План с марками": ("PSNTRMZ", furn, False, "FBUDGW"),
    "Клавиши и регуляторы": ("ST", furn + "IJ", False, "BUDT"),
    "Розетки и сеть": ("PN", furn, False, "BUDW"),
}


def state(key):
    e, f, ceiling, post = settings[key]
    return {**visibility((e, f, ceiling)), **{v: k not in post for k, v in lv.items()}}


def select(key):
    v = state(key)
    for hide in (True, False):
        switch([k for k, vv in v.items() if vv == hide], hide)


def combos():
    current = c(
        "GetLayers", {"attributeIds": [{"attributeId": a["attributeId"]} for a in attr("Layer")]}
    )["layers"]
    sets = []
    for key in settings:
        hide = state(key)
        ls = []
        for a in current:
            l = {
                i: a[i]
                for i in [
                    "attributeId",
                    "isHidden",
                    "isLocked",
                    "isWireframe",
                    "intersectionGroupNr",
                ]
            }
            l["isHidden"] = hide.get(a["name"], l["isHidden"])
            ls.append(l)
        sets.append(dict(name="КВ26 • 07 • " + key, layers=ls))
    r = c("CreateLayerCombinations", dict(layerCombinationDataArray=sets, overwriteExisting=True))
    assert len(r["attributeIds"]) == len(sets)


def verify():
    guard()
    assert not audit()
    arr = json.loads(manifest.read_text())
    ids = idx()
    baseline = json.loads((old / "native.json").read_text())
    assert {e["elementId"]["guid"] for e in elements("Morph")} == {
        e["elementId"]["guid"]
        for g in [*lib.values(), *arr.values(), *baseline.values()]
        for e in g
    }
    for k in old_keys:
        assert all(
            r["layerIndex"] == ids[lv["X"]]
            for r in c("GetDetailsOfElements", {"elements": lib[k]})["detailsOfElements"]
        ), k
    rows = [
        (k, e, p) for k, items07 in groups.items() for e, p in zip(arr[k], items07, strict=True)
    ]
    for i in range(0, len(rows), 32):
        chunk = rows[i : i + 32]
        reply = c("GetDetailsOfElements", {"elements": [e for k, e, p in chunk]})[
            "detailsOfElements"
        ]
        for (k, e, p), a in zip(chunk, reply, strict=True):
            assert a["layerIndex"] == ids[lv[classes[k]]]
            d = a["details"]
            assert d["body"].get("isClosed", True), k
            for j, ax in enumerate("xyz"):
                vs = [v[ax] for v in d["body"]["vertices"]]
                assert abs((min(vs) + d["origin"][ax]) * 1000 - p["q"][j]) < 0.12, (
                    k,
                    j,
                    p["q"],
                    min(vs),
                )
                assert abs((max(vs) - min(vs)) * 1000 - p["q"][j + 3]) < 0.12, (k, j, p["q"])
    n.test()
    print("verified", len(rows))


if __name__ == "__main__":
    if "--create" in sys.argv:
        install()
    combos()
    verify()
    print(c("SaveProject"))
