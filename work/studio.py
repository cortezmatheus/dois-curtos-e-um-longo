import bpy, sys, os, math, random, time
from math import pi, tau
from mathutils import Vector, Euler
import numpy as np
from numpy import sin, cos, exp, sqrt
from pathlib import Path

D = Path(__file__).resolve().parent
os.chdir(D)
OUT = D.parent / "outputs"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "MARÉ DE LUZ  •  Oceano"
sc.render.engine = "CYCLES"
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.color_depth = "8"
sc.render.image_settings.compression = 15
sc.render.filepath = "//frames/mare_"
sc.render.use_persistent_data = True
sc.cycles.samples = 8
sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.denoising_use_gpu = False
sc.cycles.denoising_input_passes = "RGB"
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.34
sc.cycles.max_bounces = 1
sc.cycles.transparent_max_bounces = 20
sc.cycles.min_transparent_bounces = 18
sc.cycles.sample_clamp_direct = 0
sc.cycles.use_animated_seed = False
sc.cycles.preview_samples = 12
sc.cycles.device = "CPU"
sc.render.film_transparent = False
sc.render.filter_size = 1.4
sc.frame_start = 1
sc.frame_end = 240
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -0.87
sc.world = bpy.data.worlds.new("Zona mesopelágica")
sc.world.color = (0.001, 0.006, 0.016)
sc.world.cycles.sampling_method = "NONE"
bpy.context.preferences.filepaths.save_version = 0


def collection(name):
    co = bpy.data.collections.new(name)
    sc.collection.children.link(co)
    return co


ocean = collection("01    /    Coluna d'água")
hero = collection("02    /    Aurélia")
school = collection("03    /    Corrente")
back = collection("04    /    Profundezas")


def obj(n, m=None, parent=None, c=hero):
    o = bpy.data.objects.new(n, m)
    c.objects.link(o)
    if parent:
        o.parent = parent
    if m is None:
        o.empty_display_size = 0.15
    return o


def key(o, f, channel):
    o.keyframe_insert(data_path=channel, frame=f)


def mesh(name, points, quads, material, uv=None, glow=None):
    me = bpy.data.meshes.new(name)
    coords = np.array(points, dtype="f").reshape(-1, 3)
    me.vertices.add(len(coords))
    me.vertices.foreach_set("co", coords.ravel())
    qs = np.ascontiguousarray(quads, dtype=np.int32)
    count = qs.shape[0]
    k = qs.shape[1]
    me.loops.add(count * k)
    me.loops.foreach_set("vertex_index", qs.ravel())
    me.polygons.add(count)
    me.polygons.foreach_set("loop_start", np.arange(0, count * k, k, dtype="i"))
    me.polygons.foreach_set("use_smooth", np.ones(count, dtype=bool))
    me.update()
    me.materials.append(material)
    if uv is not None:
        layer = me.uv_layers.new(name="Polar")
        data = np.ascontiguousarray(uv, dtype="f").reshape(-1, 2)[qs.ravel()]
        layer.uv.foreach_set("vector", data.ravel())
    if glow is not None:
        at = me.attributes.new(name="Lume", type="FLOAT_VECTOR", domain="POINT")
        at.data.foreach_set("vector", np.ascontiguousarray(glow, dtype="f").ravel())
    return me


def material(name, rgb):
    global nt, nodes, links, base
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.cycles.emission_sampling = "NONE"
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()
    base = node("OutputMaterial", 0, 0)
    return mat


def node(kind, x=0, y=0, label=""):
    n = nodes.new("ShaderNode" + kind)
    n.location = (x, y)
    if label:
        n.label = label
    return n


def plug(v, s):
    if isinstance(v, bpy.types.NodeSocket):
        links.new(v, s)
    else:
        s.default_value = v


def mathn(op, a, b, x, y):
    n = node("Math", x, y)
    n.operation = op
    plug(a, n.inputs[0])
    plug(b, n.inputs[1])
    return n.outputs[0]


def vm(op, a, b, x, y):
    n = node("VectorMath", x, y)
    n.operation = op
    plug(a, n.inputs[0])
    plug(b, n.inputs[3 if op == "SCALE" else 1])
    return n.outputs[1 if op == "DOT_PRODUCT" else 0]


def mult(a, b, x, y):
    return vm("MULTIPLY", a, b, x, y)


def scale(a, b, x, y):
    return vm("SCALE", a, b, x, y)


def add(a, b, x, y):
    return vm("ADD", a, b, x, y)


def image_node(fn, x, y):
    n = node("TexImage", x, y)
    im = bpy.data.images.load(str(D / fn), check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    im.pack()
    n.image = im
    return n.outputs[0]


def glow(color, trans=None, x=1900):
    e = node("Emission", x, 0, "Luz própria")
    plug(color, e.inputs[0])
    op = e.outputs[0]
    if trans is not None:
        tr = node("BsdfTransparent", x, -220, "Luz transmitida")
        plug(trans, tr.inputs[0])
        ads = node("AddShader", x + 200, 0)
        plug(tr.outputs[0], ads.inputs[0])
        plug(op, ads.inputs[1])
        op = ads.outputs[0]
    base.location = (x + 420, 0)
    plug(op, base.inputs[0])


def veil(rgb, trans, x=1300):
    info = node("ObjectInfo", x - 250, 560, "Atenuação por profundidade")
    tint = info.outputs["Color"]
    a = info.outputs["Alpha"]
    out = mult(rgb, tint, x, 190)
    if type(trans) in (int, float):
        trans = (float(trans),) * 3
    loss = vm("SUBTRACT", (1, 1, 1), trans, x, -80)
    opacity = scale(loss, a, x + 190, -80)
    glow(out, vm("SUBTRACT", (1, 1, 1), opacity, x + 380, -80), x + 560)


def facing(x, y, power=2.4):
    geo = node("NewGeometry", x, y)
    dot = vm("DOT_PRODUCT", geo.outputs["Normal"], geo.outputs["Incoming"], x + 185, y)
    ab = mathn("ABSOLUTE", dot, 0, x + 365, y)
    inv = mathn("SUBTRACT", 1, ab, x + 545, y)
    return mathn("POWER", inv, power, x + 730, y)


deep = material("Água    /    Luz filtrada", (0.005, 0.072, 0.17))
q = image_node("Abismo.png", -460, 120)
q.node.extension = "EXTEND"
pool = mult(q, q, -120, 120)
glow(mult(pool, (1.24, 1.65, 2.38), 90, 120), None, 310)
sky = obj(
    "Luz do dia",
    mesh(
        "Janela oceânica",
        [(-79.2, 55, -35.2), (79.2, 55, -35.2), (79.2, 55, 44.0), (-79.2, 55, 44.0)],
        [[0, 1, 2, 3]],
        deep,
        [(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)],
    ),
    c=ocean,
)
bell = material("01   •   Mesogleia   /   Canais e plancton", (0.18, 0.65, 0.87))
q = image_node("Corais.png", -960, 430)
ch = node("SeparateXYZ", -640, 380)
plug(q, ch.inputs[0])
f = facing(-900, -240, 2.65)


def signal(a, b, x, y):
    return mathn("MULTIPLY", a, b, x, y)


h = scale((0.033, 0.27, 0.42), mathn("POWER", ch.outputs[0], 1.55, -350, 610), -85, 675)
v = scale((0.10, 1.08, 1.89), ch.outputs[1], -85, 400)
p = scale((2.17, 0.34, 0.085), ch.outputs[2], -85, 135)
rim = scale((0.098, 0.72, 1.20), f, 120, -210)
a = add(add(h, v, 160, 570), add(p, rim, 350, 190), 570, 450)
# A directional reflection along the wet canopy
geo = node("NewGeometry", -880, -760)
r = vm("REFLECT", scale(geo.outputs["Incoming"], -1, -620, -805), geo.outputs["Normal"], -430, -740)
spec = vm("DOT_PRODUCT", r, (-0.44, -0.14, 0.887), -220, -750)
spec = mathn("MAXIMUM", spec, 0, -20, -750)
spec = mathn("POWER", spec, 29, 180, -720)
a = add(a, scale((0.63, 1.84, 2.3), spec, 420, -660), 820, 400)
absorb = mathn(
    "ADD", signal(ch.outputs[0], 0.48, 230, -1040), signal(f, 0.38, 230, -1200), 470, -1090
)
trans = vm("SUBTRACT", (0.82, 0.936, 0.956), scale((1, 0.79, 0.72), absorb, 685, -1020), 970, -570)
veil(a, trans, 1340)


def luminous(name, tint, t, edge, shade=0.0):
    mat = material(name, tint)
    col = node("Attribute", -200, 480)
    col.attribute_name = "Lume"
    rgb = col.outputs["Vector"]
    if edge:
        f = facing(-820, -20, 1.85)
        val = mathn("ADD", 1.0, signal(f, edge, 150, -15), 350, -15)
        rgb = scale(rgb, val, 540, 300)
    if shade:
        nc = node("TexNoise", 140, 880)
        nc.inputs["Scale"].default_value = 35
        nc.inputs["Detail"].default_value = 3
        val = mathn("POWER", nc.outputs[0], 1.7, 370, 880)
        rgb = scale(rgb, mathn("ADD", 0.32, signal(val, shade, 580, 840), 770, 820), 950, 400)
    if mat.name.startswith(("02", "03", "04", "05")):
        local = node("TexCoord", -500, -590, "Coordenada vertical")
        split = node("SeparateXYZ", -260, -590)
        plug(local.outputs["Generated"], split.inputs[0])
        w = node("Value", -260, -780, "Onda bioluminescente")
        rate = {"02": 3.8, "03": 0.68, "04": 6.8, "05": 0.23}[mat.name[:2]]
        offset = {"02": 0.32, "03": 0.23, "04": -0.26, "05": 0.04}[mat.name[:2]]
        for f0 in (-2, 244):
            w.outputs[0].default_value = (f0 - 1) * tau / 65 - 1.86 + offset - rate
            w.outputs[0].keyframe_insert(data_path="default_value", frame=f0)
        for lay in nt.animation_data.action.layers:
            for strip in lay.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = "LINEAR"
        phi = mathn("ADD", w.outputs[0], signal(split.outputs[2], rate, -10, -590), 185, -570)
        intensity = mathn(
            "POWER",
            mathn("MAXIMUM", mathn("COSINE", phi, 0, 371, -540), 0, 551, -540),
            6,
            733,
            -536,
        )
        rgb = scale(
            rgb, mathn("ADD", 0.65, signal(intensity, 1.10, 901, -538), 1090, -540), 1280, 270
        )
    veil(rgb, t, 1610)
    return mat


flesh = luminous(
    "02   •   Brocado   /   Braços orais", (0.69, 0.21, 0.12), (0.33, 0.49, 0.59), 1.75, 2.3
)
organ = luminous(
    "03   •   Âmbar   /   Cavidade radial", (1, 0.39, 0.09), (0.48, 0.34, 0.34), 1.4, 2.5
)
thread = luminous(
    "04   •   Cílios   /   Fibras elásticas", (0.3, 0.69, 0.94), (0.69, 0.77, 0.82), 0.49
)
light = luminous("05   •   Fotóforos   /   Margem", (1, 0.74, 0.3), (0.77, 0.73, 0.66), 0.24)
particle = luminous("06   •   Neve marinha", (0.6, 0.86, 0.99), (0.84, 0.9, 0.92), 0)


def grid(n, a, b):
    idx = np.arange(n * a * b, dtype="i").reshape(n, a, b)[:, :-1, :-1].ravel()
    return idx[:, None] + np.array([0, 1, b + 1, b])


def geo3(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def radial(a, r, z):
    return geo3(r * cos(a), r * sin(a), z)


def lin(n):
    return np.linspace(0.0, 1.0, n, dtype="f")


def color(v):
    return np.array(v, dtype="f")


def gaussian(x):
    return exp(-x * x)


def smooth(x):
    return np.clip(x, 0, 1) ** 2 * (3.0 - 2.0 * np.clip(x, 0, 1))


def pulse(p):
    return (0.5 + 0.5 * cos(p + 0.43 * sin(p))) ** 1.25


def wave(theta, v, p):
    # Volume redistribution from the margin towards the apex
    b = pulse(p - 0.89 * v)
    fl = v**3
    t = (
        1.787 * v
        + 0.089 * fl * cos(16 * theta + 0.37 * sin(3 * theta + p))
        + 0.022 * fl * cos(32 * theta)
    )
    r = (
        sin(t)
        * (1.0 - (0.085 + 0.225 * v**4) * b)
        * (
            1
            + 0.017 * v * sin(8 * theta + 0.4 * sin(4 * v))
            + 0.022 * fl * cos(16 * theta)
            + 0.012 * sin(theta * 3 + p + 4 * v) * v
            + 0.005 * fl * sin(64 * theta + p)
        )
    )
    z = (
        0.83 * (cos(t) * (0.97 + 0.15 * b))
        + 0.099 * b
        - 0.075 * b * fl
        + 0.026 * sin(theta * 4 + p) * v**2
        + 0.007 * sin(64 * theta - 2 * p) * fl
    )
    return r, z


def animate(name, fn, material, faces, n, period, phase, uv=None, attr=None):
    start = time.time()
    me = mesh(name, fn(phase), faces, material, uv, attr)
    temp = obj("Molde", me)
    ref = temp.shape_key_add(name="Repouso", from_mix=False)
    # Cubic B-spline interpolation. Neighboring poses always sum to one.
    for i in range(n):
        k = temp.shape_key_add(name="Pulso %02d" % (i + 1), from_mix=False)
        if i:
            k.data.foreach_set("co", np.asarray(fn(phase + tau * i / n), dtype="f").ravel())
        for j in range(-2, int(n * (sc.frame_end + 2) / period) + 3):
            d = min((j - i) % n, (i - j) % n)
            if d > 2:
                continue
            k.value = [2 / 3, 1 / 6, 0][d]
            key(k, 1.0 + period * j / n, "value")
    action = me.shape_keys.animation_data.action
    for lay in action.layers:
        for strip in lay.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        x, y = k.co
                        j = round((x - 1) * n / period)
                        i = int(fc.data_path.split("Pulso ")[1][:2]) - 1
                        slope = 0.5 if (j - i) % n == n - 1 else (-0.5 if (j - i) % n == 1 else 0.0)
                        k.handle_left_type = "FREE"
                        k.handle_right_type = "FREE"
                        k.handle_left = (x - period / n / 3, y - slope / 3)
                        k.handle_right = (x + period / n / 3, y + slope / 3)
    bpy.data.objects.remove(temp, do_unlink=True)
    print("Model", name, len(me.vertices), round(time.time() - start, 2), flush=True)
    return me
