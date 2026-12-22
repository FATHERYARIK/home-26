"""Run from this directory with kv26_electrical_06 open."""

from model import *
import furnish as ac
from furnish import attr, guard, elements, c, switch, check, xyz, mesh, surfs, layers
from lighting import test

guard()
colors = dict(
    white="Краска - Белила Титановые",
    light="Краска - Светло-Серая",
    steel="Металл - Сталь Нержавеющая",
    grey="Краска - Темно-Серая",
    black="Краска - Черная Слоновая Кость",
    dark="Краска - Антрацит",
    oak="Дерево - Дуб Светлый",
    red="Краска - Киноварь",
    blue="Краска - Кобальт Синий",
    gold="Краска - Золотисто-Охристая",
)


def solid(a):
    q = a["q"]
    dims = q[3:]
    r = dict(
        basePoint=xyz(q[:3]),
        surfaceId=surfs[colors[a["c"]]],
        floorIndex=0,
        cutLinePen=1,
        uncutLinePen=1,
    )
    if not a["axis"]:
        r["size"] = xyz(dims)
    else:
        axis = "xyz".index(a["axis"])

        def pt(j, t):
            u = math.pi * j / 8
            vs = [t, (1 + math.cos(u)) / 2, (1 + math.sin(u)) / 2]
            return [vs[(i - axis) % 3] * d for i, d in enumerate(dims)]

        r["body"] = mesh([[pt(i, t) for i in range(16)] for t in (0, 1)])
        for f in r["body"]["polygons"]:
            f["surfaceId"] = r["surfaceId"]
    return r


def lay(k):
    return layerset[{"UF": "M", "UFC": "G"}.get(k) or index[k]["kind"]]


def idx():
    return {a["name"]: a["index"] for a in attr("Layer")}


manifest = D / "native.json"


def add():
    checks()
    assert not manifest.exists()
    assert {
        e["elementId"]["guid"]
        for g in json.loads((F / "groups.json").read_text()).values()
        for e in g
    } == {e["elementId"]["guid"] for e in elements("Morph")}
    c("ChangeWindow", {"windowType": "FloorPlan"})
    c(
        "CreateLayers",
        {
            "layerDataArray": [
                dict(name=n, isHidden=False, intersectionGroupNr=0) for n in layerset.values()
            ],
            "overwriteExisting": True,
        },
    )
    layersi = idx()
    rows = [(k, solid(p)) for k, g in shapes.items() for p in g]
    groups = defaultdict(list)
    for i in range(0, len(rows), 32):
        batch = rows[i : i + 32]
        es = c("CreateMorphs", {"morphsData": [p for k, p in batch]})["elements"]
        for e, (k, p) in zip(es, batch, strict=True):
            if "elementId" in e:
                groups[k].append(e)
        manifest.write_text(json.dumps(groups, indent=1))
        assert all("elementId" in e for e in es), es
        check(
            c(
                "SetDetailsOfElements",
                {
                    "elementsWithDetails": [
                        dict(**e, details={"layerIndex": layersi[lay(k)]})
                        for e, (k, _) in zip(es, batch)
                    ]
                },
            )
        )
        if i % 128 == 0:
            print(i + len(es))
    print(
        str(
            c(
                "CreateGroups",
                {"elementGroups": [{"elements": es} for es in groups.values() if len(es) > 1]},
            )
        )[:180]
    )
    switch([layerset[k] for k in "GZ"] + [layers["V"]], True)
    print(c("SaveProject"))


def verify():
    out = checks()
    layersi = idx()
    groups = json.loads(manifest.read_text())
    allrows = [(k, e, p) for k, g in shapes.items() for e, p in zip(groups[k], g, strict=True)]
    old = json.loads((F / "groups.json").read_text())
    assert {e["elementId"]["guid"] for e in elements("Morph")} == {
        e["elementId"]["guid"] for g in [*old.values(), *groups.values()] for e in g
    }
    seen = set()
    for k, g in groups.items():
        if len(g) < 2:
            continue
        ids = {
            e["groupId"]["guid"] for e in c("GetGroupsOfElements", {"elements": g})["groupGuids"]
        }
        assert len(ids) == 1 and not seen.intersection(ids), k
        seen.update(ids)
    for i in range(0, len(allrows), 40):
        batch = allrows[i : i + 40]
        a = c("GetDetailsOfElements", {"elements": [e for k, e, p in batch]})["detailsOfElements"]
        for r, (k, e, p) in zip(a, batch, strict=True):
            assert r["type"] == "Morph" and r["layerIndex"] == layersi[lay(k)], k
            d = r["details"]
            assert d["body"].get("isClosed", True)
            for j, axis in enumerate("xyz"):
                vs = [v[axis] for v in d["body"]["vertices"]]
                assert abs(1000 * (d["origin"][axis] + min(vs)) - p["q"][j]) < 0.1, (k, p, axis)
                assert abs(1000 * (max(vs) - min(vs)) - p["q"][j + 3]) < 0.1, (k, p, axis)
    test()
    out.update(
        native_groups=len(seen),
        source_morphs=sum(map(len, old.values())),
        source_sha256=(D / "source.sha256").read_text(),
        lights=len(elements("Lamp")),
    )
    (D / "audit.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(out)


if __name__ == "__main__":
    if "--create" in sys.argv:
        add()
    verify()
