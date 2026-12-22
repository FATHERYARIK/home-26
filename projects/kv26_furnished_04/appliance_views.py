"""Two matched views. Only temporary copies appear open during the second capture."""

from copy import deepcopy

from equipment import WASTE_TRAVEL
from furnish import (
    attr,
    c,
    category,
    check,
    elements,
    guard,
    items,
    json,
    layers,
    manifest,
    morph,
    switch,
)


def set_layer(es, index):
    check(
        c(
            "SetDetailsOfElements",
            {"elementsWithDetails": [dict(**e, details={"layerIndex": index}) for e in es]},
        )
    )


def views(projection):
    guard()
    groups = json.loads(manifest.read_text())
    before = {e["elementId"]["guid"] for e in elements("Morph")}
    assert before == {e["elementId"]["guid"] for g in groups.values() for e in g}
    layer = {a["name"]: a["index"] for a in attr("Layer")}

    stock = deepcopy(items["waste"]["parts"])
    for p in stock:
        p["q"][0] -= WASTE_TRAVEL
    for p in deepcopy(items["dish-door"]["parts"]):
        x, y, z, w, d, h = p["q"]
        p["q"] = [10530 - (z + h - 103), y, 103 + (x - 10530), h, d, w]
        stock.append(p)
    cam = ((10.56, 2.95, 0.91), (8.47, 2.31, 1.94), 61)
    projection("sink_closed", *cam)
    # Temporarily display an ungrouped copy on a visible layer. The saved groups stay intact.
    for key, obj in items.items():
        if category(key) == "K" and key not in ("waste", "dish-door"):
            stock.extend(obj["parts"])
    temporary = []
    try:
        c("ChangeWindow", {"windowType": "FloorPlan"})
        switch([layers["N"]], False)
        for i in range(0, len(stock), 32):
            batch = stock[i : i + 32]
            res = c("CreateMorphs", {"morphsData": [morph(p) for p in batch]})
            es = [
                e
                for e in res["elements"]
                if "elementId" in e and e["elementId"]["guid"] not in before
            ]
            temporary.extend(es)
            assert len(es) == len(batch)
            set_layer(es, layer[layers["N"]])
        switch([layers["K"]], True)
        c("ChangeWindow", {"windowType": "3DModel"})
        switch([layers["N"]], False)
        switch([layers["K"]], True)
        projection("sink_open", *cam)
        projection("bins", (10.24, 3.15, 0.49), (9.33, 2.70, 1.53), 69)
    finally:
        c("ChangeWindow", {"windowType": "FloorPlan"})
        switch([layers["K"]], False)
        if temporary:
            check(
                c(
                    "DeleteElements",
                    {"elements": [e for e in temporary if e["elementId"]["guid"] not in before]},
                )
            )
        switch([layers["N"]], True)
        assert before == {e["elementId"]["guid"] for e in elements("Morph")}
        c("ChangeWindow", {"windowType": "3DModel"})
        switch([layers["K"]], False)
        switch([layers["N"]], True)
    assert (manifest.parent / "sink_open.png").read_bytes() != (
        manifest.parent / "sink_closed.png"
    ).read_bytes()
