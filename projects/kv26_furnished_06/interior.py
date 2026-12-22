"""Presentation finishes and saved layer combinations for the furniture copy."""

from furnish import attr, c, guard, json, layers, verify
from layout import HERE, TARGET, v


def combos():
    guard()
    current = c(
        "GetLayers", {"attributeIds": [{"attributeId": a["attributeId"]} for a in attr("Layer")]}
    )["layers"]
    visibility = {"attributeId", "isHidden", "isLocked", "isWireframe", "intersectionGroupNr"}
    outfits = []
    for name in (
        "Мебель",
        "Обзор сверху",
        "Интерьер со светом",
        "План света",
        "Котёл без экрана",
        "Сушка без фасада",
        "Размеры без мебели",
        "Источники 3D",
        "Примерка столика",
    ):
        out = []
        for layer in current:
            info = {k: layer[k] for k in visibility}
            n = layer["name"]
            if n in ("Аннотации - Тексты", "Размеры - Общий"):
                info["isHidden"] = name != "Размеры без мебели"
            if n in layers.values():
                info["isHidden"] = name == "Размеры без мебели"
            if n == "КВ26 - Потолок (скрыть для 3D)":
                info["isHidden"] = name not in (
                    "Интерьер со светом",
                    "Примерка столика",
                    "Котёл без экрана",
                    "Сушка без фасада",
                )
            if n in (layers["T"], layers["Q"], layers["I"], layers["J"], layers["N"]):
                mode = {
                    "Мебель": "",
                    "Обзор сверху": "Q",
                    "Примерка столика": "TQIJN",
                    "Интерьер со светом": "TQIJN",
                    "План света": "IJ",
                    "Котёл без экрана": "TQIJN",
                    "Сушка без фасада": "TQIJN",
                    "Размеры без мебели": "",
                    "Источники 3D": "N",
                }
                info["isHidden"] = n not in [layers[k] for k in mode[name]]
            if n == layers["V"]:
                info["isHidden"] = name != "Примерка столика"
            if n == layers["R"] and name == "Сушка без фасада":
                info["isHidden"] = True
            if n == layers["F"] and name == "Котёл без экрана":
                info["isHidden"] = True
            out.append(info)
        outfits.append({"name": "КВ26 • 06 • " + name, "layers": out})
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
