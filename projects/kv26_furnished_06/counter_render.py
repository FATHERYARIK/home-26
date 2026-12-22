"""Illustrative Cycles perspectives from the same cabinet bodies as the Archicad views."""

import evening as e
from evening import B, D, H, link, pos, shape, mat, lamp, aim, os, json, sys
from lower import PULLOUT

e.colors.update({"kitchen-oak": "a37656"})
e.colors.update(
    sage="8b9679",
    silk="f5f1e8",
    clay="bb7752",
    sand="d2bfae",
    plinth="392f27",
    stone="91867b",
    linen="c2b39d",
    blue="447687",
    porcelain="fffbf4",
)
profiles = json.loads((H / "counter_profiles.json").read_text())
views = {
    "front": ((7800, 2150, 1330), (10700, 2150, 1230), 21, 1.5),
    "dock": ((9520, 1920, 1500), (10860, 2550, 1060), 32, 1.28),
    "board": ((9520, 1920, 1500), (10860, 2550, 1060), 32, 1.28),
    "dishes": ((10110, 2040, 2100), (10345, 1850, 695), 41, 1.15),
    "bread": ((9400, 1430, 1570), (10350, 895, 766), 34, 1.22),
    "corner": ((8870, 2430, 1450), (10520, 630, 1200), 27, 1.05),
    "trolley": ((8870, 2430, 1450), (10520, 630, 1200), 27, 1.05),
}


def detail(p, key, q):
    body = p["body"]
    me = D.meshes.new(key)
    me.from_pydata(
        [tuple(pt[d] for d in "xyz") for pt in body["vertices"]],
        [],
        [f["vertexIds"] for f in body["polygons"]],
    )
    me.update()
    obj = link(D.objects.new(key, me))
    obj.location = pos(q[:3])
    me.materials.append(mat(p["mat"]))
    if p["form"] in ["barrel", "frontRound", "scourer"]:
        for f in list(me.polygons)[2:]:
            f.use_smooth = True


def render(name):
    B.ops.wm.read_factory_settings(use_empty=True)
    S = e.S = B.context.scene
    e.mats = {}
    e.dusk = False
    cam, look, lens, ratio = views[name]
    shape((7100, 0, -100, 4030, 4570, 100), "floor")
    shape((11130, 0, 0, 100, 4600, 2540), "plaster")
    shape((7100, 0, 2540, 4030, 4500, 100), "canvas")
    for x, w in [(7100, 2390), (10600, 530)]:
        shape((x, -220, 0, w, 220, 2540), "plaster")
    e.window(9490, 1110)
    shape((7100, 4290, 0, 525, 100, 2540), "plaster")
    shape((10580, 4290, 0, 550, 100, 2540), "plaster")
    lamp((9000, 50, 1600), 14, (0.85, 0.93, 1), 2.2, (11010, 2900, 950), 1.4)
    lamp((8170, 3000, 2100), 15, (1, 0.88, 0.73), 2.1, (11010, 2190, 960), 1.25)
    lamp((9250, 4000, 2050), 6, (1, 0.9, 0.76), 1.2, (9760, 1600, 880), 1.3)
    levels = {}
    for r in e.lights:
        if r["room"] != "26-33":
            continue
        code = r["code"]
        x, y, z = r["origin"]
        lv = levels[code] = r["scenes"][1] / 100
        if r.get("spot"):
            lamp((x, y, z), r["lumens"] * lv * 0.05, size=0.01, target=r["target"], angle=r["beam"])
        elif lv and not r["wall"]:
            w, d = r["rect"][3:5]
            lamp(
                (x, y, z - 3),
                r["flux_per_m"] * r["length"] * 0.000006 * lv,
                (1, 0.78, 0.56),
                w * 0.001,
                (x, y, z - 600),
                length=d * 0.001,
            )
    for key, parts in profiles.items():
        if (
            key.startswith("canvas")
            or key == "board-flat"
            and name != "board"
            or key == "board-upright"
            and name == "board"
            or key == "serving-cart"
            and name != "trolley"
        ):
            continue
        for j, p in enumerate(parts):
            q = p["q"].copy()
            if name == "dishes" and key in PULLOUT:
                q[0] -= 450
            if name == "bread" and (key == "bread-bin" or key == "prep-window" and 20 <= j < 25):
                q[0] -= 500
            if "body" in p:
                detail(p, key, q)
                continue
            m = p["mat"]
            if key in ("board-upright", "board-flat") and m == "kitchen-oak":
                m = "clove"
            g = levels[key[4:]] * 4 if key.startswith("led-") else 0.4 if m == "opal" else 0
            shape(q, m, p["form"], p.get("rings"), g, key)
    data = D.cameras.new("View")
    obj = link(D.objects.new("View", data))
    S.camera = obj
    obj.location = pos(cam)
    aim(obj, look)
    data.lens = lens
    data.sensor_fit = "HORIZONTAL"
    S.render.engine = "CYCLES"
    S.cycles.samples = int(os.getenv("SAMPLES", 10))
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 5
    S.cycles.diffuse_bounces = 3
    S.cycles.sample_clamp_indirect = 3
    S.render.resolution_percentage = 100
    S.render.resolution_x = int(os.getenv("WIDTH", 1060))
    S.render.resolution_y = int(S.render.resolution_x / ratio)
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    S.view_settings.exposure = 0.54
    S.render.filepath = str(H / (os.getenv("PREFIX", "k26_") + name + ".png"))
    B.ops.render.render(write_still=True)


for n in sys.argv[1:] or views:
    render(n)
