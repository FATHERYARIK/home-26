"""Two matched views. Only temporary copies appear open during the second capture."""

from copy import deepcopy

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
from lower import DRY_TRAVEL, PULLOUT, WASTE_TRAVEL


def set_layer(es, index):
    check(
        c(
            "SetDetailsOfElements",
            {"elementsWithDetails": [dict(**e, details={"layerIndex": index}) for e in es]},
        )
    )


def views(projection, meal=False, dry=False):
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
        p["q"] = [10530 - (z + h - 115), y, 115 + (x - 10530), h, d, w]
        stock.append(p)
    cam = ((10.56, 2.46, 0.88), (8.47, 2.13, 1.84), 61)
    from layout import add

    soup_cam = ((10.57, 3.03, 1.09), (8.62, 2.40, 1.44), 63)
    hall_cam = ((10.57, 3.53, 1.26), (8.61, 2.95, 1.41), 79)
    drycam = ((10.44, 1.84, 0.71), (9.08, 2.08, 1.83), 63)
    if dry:
        projection("dry_closed", *drycam)
        stock = []
        for key in PULLOUT:
            for p in deepcopy(items[key]["parts"]):
                p["q"][0] -= DRY_TRAVEL
                stock.append(p)
        omit = (*PULLOUT, "prep-window", "bread-bin")
        for key in ("prep-window", "bread-bin"):
            for index, p in enumerate(deepcopy(items[key]["parts"])):
                if key == "bread-bin" or 20 <= index < 25:
                    p["q"][0] -= 500
                stock.append(p)
    elif meal:
        projection("soup_closed", *soup_cam)
        projection("entry_closed", *hall_cam)
        omit = ("fridge-front", "microwave")
        stock = []
        # A static 90-degree opening study with a 220 mm bowl on the clear counter.
        for p in deepcopy(items["fridge-front"]["parts"]):
            x, y, z, w, d, h = p["q"]
            if z == 842:
                p["q"] = [9936, 4229, z, 584, 19, h]
            stock.append(p)
        add(stock, 10534, 3680, 842, 6, 540, 1048, "cream")
        for z in (980, 1260, 1560, 1850):
            add(stock, 10524, 3680, z, 10, 545, 15, "metal")
        start = len(stock)
        add(stock, 10555, 3053, 990, 15, 107, 382, "graphite")
        for z in (1130, 1250):
            add(stock, 10540, 3086, z - 21, 15, 42, 42, "metal", "dial")
        for z in (990, 1326):
            add(stock, 10555, 3160, z, 300, 487, 46, "graphite")
        for y in (3160, 3604):
            add(stock, 10555, y, 1036, 300, 43, 290, "graphite")
        add(stock, 10855, 3203, 1036, 10, 401, 290, "iron")
        add(stock, 10590, 3275, 1036, 255, 255, 10, "white", "round")
        add(stock, 10070, 3620, 1003, 480, 20, 360, "graphite")
        add(stock, 10104, 3617, 1052, 410, 3, 260, "glass-black")
        for p in stock[start:]:
            p["q"][0] -= 35
            p["q"][2] += 1
        add(stock, 10654, 2779, 900, 152, 152, 18, "cream", "round")
        add(stock, 10634, 2759, 918, 192, 192, 30, "cream", "round")
        add(stock, 10620, 2745, 948, 220, 220, 34, "cream", "round")
        add(stock, 10629, 2754, 982, 202, 202, 1, "clay", "round")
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
        if dry:
            switch([layers["R"]], True)
            projection("dry_open", *drycam)
            projection("bread_open", (10.37, 0.831, 0.657), (9.76, 1.22, 1.57), 56)
            projection("rack", (10.32, 1.85, 0.68), (9.67, 2.21, 1.48), 55)
            projection("kitchen_use", (10.69, 1.98, 1.13), (8.16, 2.26, 1.65), 76)
            projection("dry_hero", (10.57, 2.03, 0.86), (9.31, 2.5, 1.77), 68)
        elif meal:
            projection("soup_open", *soup_cam)
            projection("entry_open", *hall_cam)
            switch([layers[k] for k in "TIJ"] + ["КВ26 - Потолок (скрыть для 3D)"], True)
            projection("clearance", (9.87, 3.50, 1.00), (9.87, 3.49, 6.40), 48)
            switch([layers[k] for k in "TIJ"] + ["КВ26 - Потолок (скрыть для 3D)"], False)
        else:
            projection("sink_open", *cam)
            projection("filter", (10.97, 2.375, 0.352), (10.535, 2.375, 0.471), 68)
            projection("bins", (10.41, 2.38, 0.50), (9.36, 2.15, 1.54), 60)
    finally:
        c("ChangeWindow", {"windowType": "FloorPlan"})
        switch([layers["K"], layers["R"]], False)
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
        switch([layers["K"], layers["R"]], False)
        switch([layers["N"]], True)
    name = "dry" if dry else "soup" if meal else "sink"
    assert (manifest.parent / (name + "_open.png")).read_bytes() != (
        manifest.parent / (name + "_closed.png")
    ).read_bytes()


def board(projection):
    from layout import add

    guard()
    cam = ((10.80, 2.34, 0.985), (9.32, 2.01, 2.12), 67)
    switch([layers["U"]], False)
    projection("prep_clear", *cam)
    projection("board_rack", (10.92, 2.70, 1.066), (9.93, 2.155, 1.365), 57)
    from wetzone import board as cutting_board

    stock = cutting_board(add)
    before = {e["elementId"]["guid"] for e in elements("Morph")}
    temporary = []
    try:
        c("ChangeWindow", {"windowType": "FloorPlan"})
        switch([layers["N"]], False)
        es = c("CreateMorphs", {"morphsData": [morph(p) for p in stock]})["elements"]
        temporary = [e for e in es if "elementId" in e and e["elementId"]["guid"] not in before]
        assert len(temporary) == len(stock)
        set_layer(temporary, next(a["index"] for a in attr("Layer") if a["name"] == layers["N"]))
        c("ChangeWindow", {"windowType": "3DModel"})
        switch([layers["N"]], False)
        switch([layers["U"]], True)
        projection("prep_board", *cam)
        projection("wet_board", (10.85, 2.36, 0.935), (10.28, 2.48, 1.50), 57)
    finally:
        c("ChangeWindow", {"windowType": "FloorPlan"})
        if temporary:
            check(c("DeleteElements", {"elements": temporary}))
        switch([layers["U"]], False)
        switch([layers["N"]], True)
        assert before == {e["elementId"]["guid"] for e in elements("Morph")}
        c("ChangeWindow", {"windowType": "3DModel"})
        switch([layers["U"]], False)
        switch([layers["N"]], True)
