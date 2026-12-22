"""Presentation finishes and saved layer combinations for the furniture copy."""

from furnish import attr, c, check, elements, guard, json, layers, surfs, verify
from layout import BASE, HERE, TARGET, v


def finishes():
    guard()
    white = {"overridden": True, "attributeId": surfs["Штукатурка - Высококачественная Белая"]}
    oak = {"overridden": True, "attributeId": surfs["Паркет - 01"]}
    ws = elements("Wall")
    ids = json.loads((BASE / "ids.json").read_text())["walls"]
    data = []
    for e, r in zip(
        ws, c("GetDetailsOfElements", {"elements": ws})["detailsOfElements"], strict=True
    ):
        if r["details"]["height"] < 2:
            continue
        k = next((k for k, x in ids.items() if e == x), "end")
        update = dict(**e, materialsChained=False, sideMaterial=white)
        if k not in ("bath_n",):
            update["referenceMaterial"] = white
        if k not in (
            "facade",
            "end",
            "right",
            "right_kitchen",
            "entry",
            "corr_w",
            "corr_n",
            "living_outer",
            "hall_n",
            "entry_w",
            "shaft",
        ):
            update["oppositeMaterial"] = white
        data.append(update)
    check(c("ModifyWalls", {"wallsWithDetails": data}))
    slabs = elements("Slab")
    data = []
    for e, r in zip(
        slabs, c("GetDetailsOfElements", {"elements": slabs})["detailsOfElements"], strict=True
    ):
        if r["details"]["zCoordinate"] == 2.6:
            data.append(dict(**e, bottomMaterial=white))
        if r["details"]["thickness"] == 0.1:
            data.append(dict(**e, topMaterial=oak))
    assert len(data) == 2
    from furnish import switch

    ceiling = ["КВ26 - Потолок (скрыть для 3D)"]
    switch(ceiling, False)
    try:
        check(c("ModifySlabs", {"slabsWithDetails": data}))
    finally:
        switch(ceiling, True)


def combos():
    guard()
    current = c(
        "GetLayers", {"attributeIds": [{"attributeId": a["attributeId"]} for a in attr("Layer")]}
    )["layers"]
    visibility = {"attributeId", "isHidden", "isLocked", "isWireframe", "intersectionGroupNr"}
    outfits = []
    for name in ("Мебель", "Интерьер со светом", "Котёл без экрана", "Размеры без мебели"):
        out = []
        for layer in current:
            info = {k: layer[k] for k in visibility}
            n = layer["name"]
            if n in ("Аннотации - Тексты", "Размеры - Общий"):
                info["isHidden"] = name != "Размеры без мебели"
            if n in layers.values():
                info["isHidden"] = name == "Размеры без мебели"
            if n in (layers["L"], "КВ26 - Потолок (скрыть для 3D)"):
                info["isHidden"] = name != "Интерьер со светом"
            if n == layers["F"] and name == "Котёл без экрана":
                info["isHidden"] = True
            out.append(info)
        outfits.append({"name": "КВ26 • 03 • " + name, "layers": out})
    print(
        str(
            c(
                "CreateLayerCombinations",
                {"layerCombinationDataArray": outfits, "overwriteExisting": True},
            )
        )[:350]
    )


def audit():
    guard()
    verify()
    gs = json.loads((HERE / "groups.json").read_text())
    found = set()
    for name, es in gs.items():
        if len(es) < 2:
            continue
        ids = {
            e["groupId"]["guid"] for e in c("GetGroupsOfElements", {"elements": es})["groupGuids"]
        }
        assert len(ids) == 1 and not found.intersection(ids), name
        found.update(ids)
    print(len(found), "independent groups")
    # Reuse all the shell checks against the furniture copy in memory.
    v.target = TARGET
    import verify as shell

    shell.HERE = HERE / "shell"
    shell.HERE.mkdir(exist_ok=True)
    shell.verify()


if __name__ == "__main__":
    combos()
    audit()
    print(c("SaveProject"))
