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


def views(projection, meal=False):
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
    from layout import add

    soup_cam = ((10.57, 3.65, 1.08), (8.93, 3.03, 1.48), 63)
    hall_cam = ((10.49, 4.37, 1.24), (8.64, 5.16, 1.50), 79)
    if meal:
        projection("soup_closed", *soup_cam)
        projection("entry_closed", *hall_cam)
        omit = ("fridge-front", "microwave")
        stock = []
        # A static 90-degree opening study with a 220 mm bowl on the clear counter.
        for p in deepcopy(items["fridge-front"]["parts"]):
            x, y, z, w, d, h = p["q"]
            if z == 874:
                p["q"] = [9954, 4968, z, 596, 20, h]
            stock.append(p)
        add(stock, 10564, 4393, 874, 6, 594, 1110, "cream")
        for z in (1000, 1290, 1580, 1870):
            add(stock, 10554, 4410, z, 10, 558, 15, "metal")
        add(stock, 10555, 3653, 918, 15, 107, 382, "graphite")
        add(stock, 10550, 3678, 1170, 5, 55, 44, "screen")
        for z in (918, 1254):
            add(stock, 10555, 3760, z, 300, 487, 46, "graphite")
        for y in (3760, 4204):
            add(stock, 10555, y, 964, 300, 43, 290, "graphite")
        add(stock, 10855, 3803, 964, 10, 401, 290, "iron")
        add(stock, 10590, 3875, 964, 255, 255, 10, "white", "round")
        add(stock, 10070, 4220, 931, 480, 20, 360, "graphite")
        add(stock, 10104, 4217, 980, 410, 3, 260, "glass-black")
        add(stock, 10654, 3354, 900, 152, 152, 18, "cream", "round")
        add(stock, 10634, 3334, 918, 192, 192, 30, "cream", "round")
        add(stock, 10620, 3320, 948, 220, 220, 34, "cream", "round")
        add(stock, 10629, 3329, 982, 202, 202, 1, "clay", "round")
    else:
        projection("sink_closed", *cam)
        omit = ("waste", "dish-door")
    # Temporarily display an ungrouped copy on a visible layer. The saved groups stay intact.
    for key, obj in items.items():
        if category(key) == "K" and key not in omit:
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
        if meal:
            projection("soup_open", *soup_cam)
            projection("entry_open", *hall_cam)
            switch([layers[k] for k in "TIJ"] + ["КВ26 - Потолок (скрыть для 3D)"], True)
            projection("clearance", (9.87, 3.85, 1.00), (9.85, 3.84, 6.40), 48)
            switch([layers[k] for k in "TIJ"] + ["КВ26 - Потолок (скрыть для 3D)"], False)
        else:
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
    name = "soup" if meal else "sink"
    assert (manifest.parent / (name + "_open.png")).read_bytes() != (
        manifest.parent / (name + "_closed.png")
    ).read_bytes()
