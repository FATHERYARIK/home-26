"""Render the saved furniture and light schedule. Run with bpy 4.5 and NumPy."""

import bpy as B, math, json, os, sys
from mathutils import Vector
from pathlib import Path

H = Path(__file__).resolve().parent
items = json.loads((H / "furniture.json").read_text())["items"]
lights = json.loads((H / "lights.json").read_text())
D = B.data
colors = dict(
    chalk="e8decb",
    clove="835539",
    moss="657756",
    flax="cdbc9f",
    tobacco="ac6538",
    copper="c4935d",
    cloud="faf3e8",
    olive="8e997e",
    night="203434",
    paprika="b55535",
    paper="e5d8c0",
    rug="b6a18c",
    felt="464849",
    opal="ffe8bc",
    graphite="29282a",
    screen="111820",
    dark="161414",
    mirror="f8f8f8",
    metal="b6afa2",
    oak="956c4f",
    iron="433e3c",
    white="fffcf0",
    cream="f3dec9",
    porcelain="f6f1e5",
    glass="17222b",
    plaster="e7ded1",
    floor="d9b88f",
    sky="2c466b",
    canvas="fff9f0",
)
colors.update({"glass-black": "151919", "kitchen-oak": "b88357"})


def link(a):
    S.collection.objects.link(a)
    return a


def pos(q):
    return Vector(q) * 0.001


def mat(k, gl=0):
    key = (k, gl)
    if key in mats:
        return mats[key]
    m = D.materials.new(k)
    m.use_nodes = True
    mats[key] = m
    nodes = m.node_tree.nodes
    wire = m.node_tree.links.new
    p = nodes.get("Principled BSDF")
    c = tuple((a / 255) ** 2.2 for a in bytes.fromhex(colors.get(k, "f5eede")))
    p.inputs["Base Color"].default_value = (*c, 1)
    if k == "baffle":
        p.inputs["Base Color"].default_value = (0.006, 0.006, 0.006, 1)
        p.inputs["Specular IOR Level"].default_value = 0.02
    metal = k in ["copper", "mirror", "metal", "iron"]
    p.inputs["Metallic"].default_value = 0.94 if metal else 0 if k == "baffle" else 0.08
    p.inputs["Roughness"].default_value = (
        0.035
        if k == "mirror"
        else 0.24
        if metal or k in ["night", "screen", "glass-black", "porcelain"]
        else 0.62
    )
    if gl:
        p.inputs["Emission Color"].default_value = (
            *(c if k == "sky" else (1, 0.61, 0.32) if k != "glow3500" else (1, 0.8, 0.61)),
            1,
        )
        p.inputs["Emission Strength"].default_value = gl
    wood = k in ["floor", "clove", "kitchen-oak", "oak"]
    if wood or k in ("cloud", "rug", "flax", "moss", "plaster", "felt", "chalk", "olive"):
        tex = nodes.new("ShaderNodeTexNoise")
        vec = nodes.new("ShaderNodeVectorMath")
        vec.operation = "MULTIPLY"
        vec.inputs[1].default_value = (
            (36, 3, 4) if k == "floor" else (42, 42, 4) if wood else (1, 1, 1)
        )
        wire(nodes.new("ShaderNodeNewGeometry").outputs["Position"], vec.inputs[0])
        wire(vec.outputs[0], tex.inputs["Vector"])
        tex.inputs["Scale"].default_value = 2.4 if wood else 490 if k != "plaster" else 48
        tex.inputs["Detail"].default_value = 3.0
        ramp = nodes.new("ShaderNodeValToRGB")
        for el, t, f in zip(
            ramp.color_ramp.elements,
            (0.24, 0.78),
            (0.58, 1.33) if wood else (0.96, 1.02) if k == "plaster" else (0.81, 1.07),
        ):
            el.position = t
            el.color = (*[j * f for j in c], 1)
        wire(tex.outputs["Fac"], ramp.inputs[0])
        wire(ramp.outputs[0], p.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = (
            0.0001 if k == "plaster" else 0.00045 if k != "rug" else 0.002
        )
        bump.inputs["Strength"].default_value = 0.35
        wire(tex.outputs["Fac"], bump.inputs["Height"])
        wire(bump.outputs[0], p.inputs["Normal"])
    return m


def shape(q, k, form="box", rings=None, gl=0, key=""):
    x, y, z, w, d, h = q
    if not rings:
        if form == "dial":
            rings = [
                [
                    (
                        u,
                        d * 0.5 * (1 + math.cos(t * math.pi / 16)),
                        h * 0.5 * (1 + math.sin(t * math.pi / 16)),
                    )
                    for t in range(32)
                ]
                for u in (0, w)
            ]
        elif form == "round":
            rings = [
                [
                    (
                        w * 0.5 * (1 + math.cos(t * math.pi / 16)),
                        d * 0.5 * (1 + math.sin(t * math.pi / 16)),
                        u,
                    )
                    for t in range(32)
                ]
                for u in (0, h)
            ]
        elif form == "rounded":
            r = min(w * 0.18, d * 0.18, 52)
            rings = [
                [
                    (cx + r * math.cos(i * math.pi / 8), cy + r * math.sin(i * math.pi / 8), u)
                    for j, (cx, cy) in enumerate([(w - r, d - r), (r, d - r), (r, r), (w - r, r)])
                    for i in range(4 * j, 4 * j + 5)
                ]
                for u in (0, h)
            ]
        else:
            rings = [[(0, 0, u), (w, 0, u), (w, d, u), (0, d, u)] for u in (0, h)]
    n = len(rings[0])
    l = len(rings)
    faces = [list(reversed(range(n))), list(range(n * (l - 1), n * l))]
    for j in range(l - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append([a, b, b + n, a + n])
    me = D.meshes.new(k)
    me.from_pydata([pos(a) for ring in rings for a in ring], [], faces)
    me.update()
    o = link(D.objects.new(key or k, me))
    o.location = pos((x, y, z))
    me.materials.append(mat(k, gl))
    if form != "box":
        for f in list(me.polygons)[2:]:
            f.use_smooth = True
        if l > 2:
            sub = o.modifiers.new("Upholstery", "SUBSURF")
            sub.render_levels = 2
    if l == 2 and n!=3 and k not in ["plaster", "sky", "canvas"]:
        b = o.modifiers.new("Edge", "BEVEL")
        b.segments = 3
        b.width = 0.001 * min(
            min(w, d, h) * 0.18, 12 if form == "rounded" else 0.75 if k == "floor" else 2.3
        )
        b.harden_normals = True
    return o


def aim(o, target):
    o.rotation_euler = (pos(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def lamp(q, power, color=(1, 0.58, 0.31), size=0.2, target=None, angle=0, length=None):
    t = "SPOT" if angle else "AREA" if target else "POINT"
    d = D.lights.new(t, t)
    o = link(D.objects.new(t, d))
    o.location = pos(q)
    d.color = color
    d.energy = power
    if target:
        aim(o, target)
    if t == "AREA":
        d.size = size
        if length:
            d.shape = "RECTANGLE"
            d.size_y = length
    else:
        d.shadow_soft_size = size
    if angle:
        d.spot_size = math.radians(angle)
        d.spot_blend = 0.58
    return o


def window(x, w, z=810, h=1640):
    for a, b, c, d in [(x, 0, w, z), (x, z + h, w, 2540 - z - h)]:
        if d:
            shape((a, -210, b, c, 210, d), "plaster")
    shape((x, -200, z, w, 20, h), "sky", gl=0.28 if dusk else 2.8)
    for i in (x, x + w - 60, x + w / 2 - 23):
        shape((i, -155, z, 55, 74, h), "cloud")
    for j in [z, z + h - 60, z + h - 411]:
        shape((x, -155, j, w, 75, 55), "cloud")
    if z:
        shape((x - 5, -150, z - 28, w + 10, 181, 28), "porcelain")
    lamp(
        (x + w / 2, -50, z + h * 0.48),
        3.3 if dusk else 12,
        (0.38, 0.57, 1),
        w * 0.0008,
        (x + w / 2, 2500, 900),
        h * 0.00076,
    )


def room(bed):
    a, b, y = (0, 4630, 4510) if bed else (5120, 7120, 4280)
    for x in range(a, b, 600):
        offset = ((x - a) // 600 % 3) * 400
        for i in range(-offset, y, 1200):
            y0 = max(0, i)
            shape((x, y0, -20, min(600, b - x), min(i + 1200 - y0, y - y0), 20), "floor")
    shape((a, 0, 2540, b - a, y, 100), "canvas")
    shape((b, 0, 0, 120, y, 2540), "plaster")
    if bed:
        for y1, dep, z, h in [
            (0, 760, 0, 2540),
            (1870, y - 1870, 0, 2540),
            (760, 1110, 0, 810),
            (760, 1110, 2450, 90),
        ]:
            shape((-150, y1, z, 150, dep, h), "plaster")
        shape((-160, 760, 810, 30, 1110, 1640), "sky", gl=0.28 if dusk else 2.8)
        for y1 in (760, 1290, 1810):
            shape((-110, y1, 810, 65, 60, 1640), "cloud")
    else:
        shape((a - 120, 0, 0, 120, y, 2540), "plaster")
    shape((a, y, 0, b - a, 120, 2540), "plaster")
    for x, w in [(0, 870), (1980, 1090), (4180, 450)] if bed else [(5120, 690), (6920, 200)]:
        shape((x, -210, 0, w, 210, 2540), "plaster")
    window(870 if bed else 5810, 1110)
    if bed:
        window(3070, 1110, 0, 2100)
    if bed:
        lamp((30, 1360, 1610), 3.5 if dusk else 9, (0.42, 0.61, 1), 1.12, (3200, 1720, 1200))


views = {
    "study_work": (False, 1, (6980, 1970, 1330), (5380, 915, 1170), 23),
    "study_late": (False, 6, (6980, 1970, 1330), (5380, 915, 1170), 23),
    "bed_evening": (True, 2, (520, 3280, 1300), (3750, 2100, 1180), 25),
    "office_evening": (False, 2, (6510, 4080, 1410), (6030, 1200, 1270), 20),
    "office_day": (False, 1, (6510, 4080, 1410), (6030, 1200, 1270), 20),
    "coffee_evening": (False, 2, (7030, 2990, 1370), (5360, 3560, 1260), 25),
    "desk_evening": (False, 2, (6980, 1970, 1330), (5380, 915, 1170), 23),
    "bed_day": (True, 1, (520, 3280, 1300), (3750, 2100, 1180), 25),
    "chair_evening": (False, 2, (5310, 950, 1320), (6910, 2090, 1180), 23),
}


views['work']=(False,1,(6880,1165,1400),(5340,895,1168),27)
views['late']=(False,6,(6840,1620,1320),(5320,935,1135),27)
colors.update(black='191919',light='bebab6',grey='484745',steel='c5c1ba')
colors['night']='10232a'
def render(name):
    global S, mats, dusk
    B.ops.wm.read_factory_settings(use_empty=True)
    S = B.context.scene
    mats = {}
    bed, idx, cam, look, lens = views[name]
    target = "26-35" if bed else "26-34"
    dusk = idx in (2, 3, 6)
    room(bed)
    if idx == 6:
        for src in D.lights:
            src.energy *= 0.06
    levels = {}
    for r in lights:
        if r["room"] != target:
            continue
        code = r["code"]
        lv = r["scenes"][idx] / 100
        levels[code] = lv
        if not lv:
            continue
        x, y, z = r["origin"]
        if r.get("spot"):
            lamp(
                (x, y, z), r["lumens"] * lv * 0.05, size=0.008, target=r["target"], angle=r["beam"]
            )
        elif code in ("С5", "С6"):
            lamp((x, y, z - 22), lv * 2.2, size=0.054)
        elif not r["wall"]:
            w, d = r["rect"][3:5]
            bar = lamp(
                (x, y, z - 3),
                r["flux_per_m"] * r["length"] * 0.0000075 * lv,
                (1, 0.76, 0.57) if r["kelvin"] == 3500 else (1, 0.61, 0.35),
                w * 0.001,
                (x, y, z - 600),
                length=d * 0.001,
            )
            if code == "Р9":
                # Asymmetric bar, long axis along Y. Limit spill towards the rear lip.
                bar.rotation_euler = (0, -math.radians(20), 0)
                bar.data.spread = math.radians(62)
                bar.data.energy *= 0.38
    for k, v in items.items():
        if v["room"] != target or k.startswith("canvas"):
            continue
        for p in v["parts"]:
            m = p["mat"]
            gl = 0
            if m.startswith("glow"):
                gl = levels[k[4:]] * 3.1
            elif m == "opal":
                gl = (
                    3
                    if k.startswith("pendant") and idx == 2
                    else 1.2
                    if idx != 6 and (k.startswith("accent") or k.endswith("-lamp"))
                    else 0.1
                )
            if k == "light-detail" and p["q"][3] == 4:
                m = "baffle"
            shape(p["q"], m, p["form"], p.get("rings"), gl, k)
    # Diffuse ambient bounce for the open doorway outside the simplified shell.
    lamp(
        (1500, 3400, 2090) if bed else (6210, 3910, 1950),
        0.16 if idx == 6 else 2.35 if bed else 1.35,
        (1, 0.74, 0.54),
        1.55,
        look,
    )
    data = D.cameras.new("View")
    obj = link(D.objects.new("View", data))
    S.camera = obj
    obj.location = pos(cam)
    aim(obj, look)
    data.lens = lens
    data.sensor_fit = "HORIZONTAL"
    S.render.engine = "CYCLES"
    S.cycles.samples = int(os.getenv("SAMPLES", 12))
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 5
    S.cycles.diffuse_bounces = 3
    S.cycles.sample_clamp_indirect = 3
    S.render.resolution_percentage = 100
    S.render.resolution_x = int(os.getenv("WIDTH", 1080))
    S.render.resolution_y = int(S.render.resolution_x * (0.77))
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    S.view_settings.exposure = (2.45 if bed else 2.15) if idx == 2 else 1.95 if idx == 6 else 0.76
    S.render.filepath = str(H / (os.getenv("PREFIX", "") + name + ".png"))
    B.ops.render.render(write_still=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or views:
        render(name)
