"""Shared non-destructive shot tools. The source is the uncompacted contact plate."""

import math, random, os, time, sys, bpy
from pathlib import Path
from math import sin, cos, sqrt, pi, tau, exp, atan2, atan, radians
from mathutils import Vector as V, Euler, Matrix, Quaternion
import numpy as np

s = bpy.context.scene
args = sys.argv[sys.argv.index("--") + 1 :]
NAME = args[0]
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "outputs" / "Dois-Curtos"
PROD = ROOT / "outputs" / "Filme"
PROD.mkdir(parents=True, exist_ok=True)
frame0 = 1
N = 96
FPS = 24
VERBOSE = False
t0 = time.time()
bpy.context.preferences.filepaths.save_version = 0


def elapsed(info):
    print("%6.2f" % (time.time() - t0), info, flush=True)


def persist(path):
    with Path(path).open("r+b") as f:
        os.fsync(f.fileno())


def src(rel):
    p = HERE / (rel + ".py")
    exec(compile(p.read_text(encoding="utf8"), str(p), "exec"), globals())


def get(name):
    return bpy.data.objects[name]


def pref(k):
    return next(o for o in s.objects if o.name.startswith(k))


def group(k):
    return next(c for c in bpy.data.collections if c.name.startswith(k))


def collection(n):
    c = bpy.data.collections.new(n)
    s.collection.children.link(c)
    return c


def mat(k):
    return next(m for m in bpy.data.materials if m.name.startswith(k))


def find(m, t):
    return next(n for n in m.node_tree.nodes if n.type == t)


def shader_arg(m, t, inp):
    return find(m, t).inputs[inp]


def say(what):
    print(what, flush=True)


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ss(t):
    a = clamp(t)
    return a * a * (3 - 2 * a)


def step(f, a, b):
    return ss((f - a) / (b - a))


def hit(f, at, sigma):
    return exp(-(((f - at) / sigma) ** 2))


def env(f, a, b, c, d):
    return step(f, a, b) * step(f, d, c)


def remap(v, lo, hi):
    return lo + (hi - lo) * v


def ft(x):
    return tuple(map(float, x))


def v3(q):
    if type(q) in (float, int):
        return V((q, q, q))
    return V(q)


def interp(knots, x):
    """Shape-preserving C1 cubic Hermite, no unwanted overshoot at extremal keys."""
    a = knots[0]
    z = knots[-1]
    if x <= a[0]:
        return a[1]
    if x >= z[0]:
        return z[1]

    def slope(p, q):
        return (q[1] - p[1]) / (q[0] - p[0])

    def rate(p, q, r):
        if p is None or r is None:
            return 0
        a = slope(p, q)
        b = slope(q, r)
        if a * b <= 0:
            return 0
        h1 = q[0] - p[0]
        h2 = r[0] - q[0]
        return (3.0 * (h1 + h2)) / ((2 * h2 + h1) / a + (h2 + 2 * h1) / b)

    for j, q in enumerate(knots[1:]):
        if q[0] < x:
            continue
        p = knots[j]
        m0 = rate(knots[j - 1] if j > 0 else None, p, q)
        m1 = rate(p, q, knots[j + 2] if j + 2 < len(knots) else None)
        h = q[0] - p[0]
        u = (x - p[0]) / h
        return p[1] + (q[1] - p[1]) * ss(u) + u * (1.0 - u) * h * ((1.0 - u) * m0 - u * m1)


class Track:
    def __init__(self, *knots):
        self.l = [[(p[0], p[j]) for p in knots] for j in range(1, len(knots[0]))]

    def __call__(self, x):
        if len(self.l) == 1:
            return interp(self.l[0], x)
        return V(tuple(interp(k, x) for k in self.l))


def key(ob, k, f):
    ob.keyframe_insert(data_path=k, frame=f)


def put(ob, k, v, f):
    setattr(ob, k, v)
    key(ob, k, f)


def socket(arg, v, f):
    put(arg, "default_value", v, f)


def at(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        put(o, "location", loc, f)
    if rot is not None:
        put(o, "rotation_euler", rot, f)
    if scale is not None:
        put(o, "scale", v3(scale), f)


def hide(o, val=True):
    o.hide_render = val
    o.hide_viewport = val


def hide_tree(o, val=True):
    hide(o, val)
    for x in o.children_recursive:
        hide(x, val)


def visible_at(o, val, f):
    put(o, "hide_render", not val, f)
    put(o, "hide_viewport", not val, f)


def frames(step=1, overscan=0):
    y = N + overscan
    yield from range(1 - overscan, y, step)
    yield y


def create(name, data=None, c=None, p=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    (c or FX).objects.link(o)
    if p:
        o.parent = p
    if data is None:
        o.empty_display_size = 0.078
    o.location = loc
    o.rotation_euler = rot
    return o


def emit(name, col, strength=1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*col, 1)
    m.cycles.emission_sampling = "NONE"
    n = m.node_tree
    n.nodes.clear()
    e = n.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*col, 1)
    e.inputs[1].default_value = strength
    out = n.nodes.new("ShaderNodeOutputMaterial")
    out.location = (250, 0)
    n.links.new(e.outputs[0], out.inputs[0])
    return m


def solid(name, col, rough=0.39, metal=0.1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*col, 1)
    m.cycles.emission_sampling = "NONE"
    bs = find(m, "BSDF_PRINCIPLED")
    for k, v in [("Base Color", (*col, 1)), ("Roughness", rough), ("Metallic", metal)]:
        bs.inputs[k].default_value = v
    return m


def make_mesh(n, vs, ps, ma, p=None, c=None):
    m = bpy.data.meshes.new(n)
    m.from_pydata([tuple(v) for v in vs], [], ps)
    m.update()
    m.polygons.foreach_set("use_smooth", [True] * len(ps))
    m.materials.append(ma)
    return create(n, m, c, p)


def quadstrip(n, w, wrap=True):
    return [
        (j * w + k, j * w + (k + 1) % w, (j + 1) * w + (k + 1) % w, (j + 1) * w + k)
        for j in range(n - 1)
        for k in range(w if wrap else w - 1)
    ]


def lathe(n, profile, ma, p=None, loc=(0, 0, 0), rot=(0, 0, 0), nu=72, c=None):
    vs = [(r * cos(tau * i / nu), r * sin(tau * i / nu), h) for r, h in profile for i in range(nu)]
    o = make_mesh(n, vs, quadstrip(len(profile), nu), ma, p, c)
    o.location = loc
    o.rotation_euler = rot
    return o


def drum(n, r, h, ma, p=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.01, nu=64, c=None):
    b = min(bevel, 0.477 * r, 0.467 * h)
    z = h * 0.5
    pr = [
        (0, -z),
        (r - b, -z),
        (r - 0.29 * b, -z + 0.29 * b),
        (r, -z + b),
        (r, z - b),
        (r - 0.29 * b, z - 0.29 * b),
        (r - b, z),
        (0, z),
    ]
    return lathe(n, pr, ma, p, loc, rot, nu, c)


def ball(n, r, ma, p=None, loc=(0, 0, 0), nu=24, c=None):
    return lathe(
        n,
        [(r * sin(pi * i / 20.0), -r * cos(pi * i / 20.0)) for i in range(21)],
        ma,
        p,
        loc,
        nu=nu,
        c=c,
    )


def ring(n, r, t, ma, p=None, loc=(0, 0, 0), rot=(0, 0, 0), nu=78, c=None):
    return lathe(
        n,
        [(r + t * cos(tau * j / 12), t * sin(tau * j / 12)) for j in range(13)],
        ma,
        p,
        loc,
        rot,
        nu,
        c,
    )


def light(n, col, power, size, loc=(0, 0, 0), aim=None, p=None, sy=None, reflection=True):
    l = bpy.data.lights.new(n, "AREA" if aim is not None else "POINT")
    o = create(n, l, LIGHTS, p, loc)
    l.energy = power
    l.color = col
    if aim is not None:
        l.shape = "RECTANGLE" if sy else "DISK"
        l.size = size
        if sy:
            l.size_y = sy
        o.rotation_euler = (V(aim) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    else:
        l.shadow_soft_size = size
    o.visible_glossy = reflection
    return o


def look(o, target, roll=0):
    return (
        (V(target) - o.location).to_track_quat("-Z", "Y") @ Euler((0, 0, roll)).to_quaternion()
    ).to_euler()


def camera(f, pos, target, lens=38, focus=None, stop=0.55, roll=0):
    eye.location = pos
    key(eye, "location", f)
    put(eye, "rotation_euler", look(eye, target, roll), f)
    put(cam, "lens", lens, f)
    put(cam.dof, "aperture_fstop", stop, f)
    if focus is None:
        focus = target
    if type(focus) not in (int, float):
        direction = (V(target) - V(pos)).normalized()
        focus = (V(focus) - V(pos)).dot(direction)
    put(cam.dof, "focus_distance", focus, f)


def curves_of(action):
    for lay in action.layers:
        for strip in lay.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    yield fc


def linear(obj, kind="LINEAR"):
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in curves_of(obj.animation_data.action):
        for p in fc.keyframe_points:
            p.interpolation = kind


def arr_pts(dat):
    buf = np.empty(len(dat) * 3, dtype=np.float32)
    dat.foreach_get("co", buf)
    return buf.reshape((-1, 3))


def put_pts(k, xyz):
    k.data.foreach_set("co", np.ascontiguousarray(xyz, dtype="f").ravel())


def bake_shape(o, coords, sample=2, title="Gesto"):
    """Absolute shape keys keep generated animation editable without scripts or drivers."""
    timeline = list(frames(sample))
    keys = []
    for j, f in enumerate(timeline):
        q = o.shape_key_add(name="%s %03d" % (title, f), from_mix=False)
        put_pts(q, coords(f))
        q.interpolation = "KEY_LINEAR"
        keys.append(q)
    K = o.data.shape_keys
    K.use_relative = False
    for f, k in zip(timeline, keys):
        put(K, "eval_time", k.frame, f)
    linear(K)
    return o


def make_strip(n, coords, nr, nu, ma, p=None, c=None, sample=1):
    o = make_mesh(n, coords(1), quadstrip(nr, nu), ma, p, c)
    return bake_shape(o, coords, sample)


def tube_pts(line, width, n=7, up=(0, 1, 0)):
    pts = np.asarray(line, dtype=float).reshape(-1, 3)

    def norm(v):
        return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.0e-9)

    direction = norm(np.gradient(pts, axis=0))
    a = norm(np.cross(direction, up))
    b = np.cross(direction, a)
    angle = tau * np.arange(n)[None, :, None] / n
    return (
        pts[:, None, :]
        + np.asarray(width).reshape(-1, 1, 1)
        * (np.cos(angle) * a[:, None, :] + np.sin(angle) * b[:, None, :])
    ).reshape(-1, 3)


def from_parent(o, p):
    W = o.matrix_world.copy()
    o.parent = p
    o.matrix_world = W


def Xform(loc, rot, sc=1.0):
    return Matrix.LocRotScale(V(loc), Euler(rot), v3(sc))


def switch_visibility(o):
    for a in o.children_recursive:
        if a.type == "LIGHT":
            a.visible_glossy = False


def base(n, tag):
    global N
    N = n
    s.frame_set(1)
    s.name = tag
    s.frame_start = 1
    s.frame_end = N
    s.render.fps = FPS
    s.render.resolution_percentage = 100
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080
    s.render.image_settings.color_depth = "16"
    s.render.filepath = "//Fotogramas/" + tag[:2] + "_"
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.325
    s.render.use_persistent_data = True
    s.render.compositor_device = "CPU"
    s.render.use_sequencer = False
    s.cycles.samples = 48
    s.cycles.adaptive_min_samples = 10
    s.cycles.adaptive_threshold = 0.024
    s.cycles.use_adaptive_sampling = True
    s.cycles.denoising_use_gpu = False
    s.cycles.max_bounces = 4
    s.cycles.sample_clamp_indirect = 5.0
    s.cycles.use_animated_seed = False
    s.cycles.transparent_max_bounces = 21
    s.cycles.min_transparent_bounces = 15
    s.cycles.use_denoising = True
    for m in bpy.data.images:
        if m.packed_file:
            m.filepath = "//Texturas/" + Path(m.filepath).name
    for o in s.objects:
        if o.name.startswith(
            (
                "Vigia   /   céu",
                "Vidro de sílica",
                "Filamento   /   ar",
                "Superfície   /   reflexo",
                "Cristal",
                "Suspensão",
            )
        ):
            o.display_type = "WIRE"
    for o in [pref("Fio   /   contato"), get("Reflexo"), get("Contato")] + [
        a for a in s.objects if a.name.startswith("Cílios")
    ]:
        hide(o)
    bpy.context.view_layer.update()
    from_parent(get("Lanterna"), head)
    for o in (get("Olhar   1"), get("Olhar   2")):
        hide(o)
    for sp in bpy.data.screens:
        for a in sp.areas:
            if a.type == "VIEW_3D":
                x = a.spaces.active
                x.region_3d.view_camera_zoom = 12
                x.shading.show_cavity = False
                x.overlay.show_overlays = False
                x.region_3d.view_perspective = "CAMERA"
    elapsed("Cena " + tag)


def marks(*pairs):
    for f, k in pairs:
        s.timeline_markers.new(k, frame=f)


def finish(stand=1):
    for o in (cam, eye, head, port, lume, elbow, wrist, B, belly):
        linear(o)
    s.cycles.device = "CPU"
    s.frame_set(stand)
    if "save" in args:
        bpy.ops.wm.save_as_mainfile(filepath=str(HERE / (NAME + ".blend")), compress=True)
        persist(HERE / (NAME + ".blend"))
        elapsed("Projeto pronto")


def setup_device(cpu=False):
    if cpu:
        s.cycles.device = "CPU"
        s.render.threads_mode = "FIXED"
        s.render.threads = 2 if "leve" in args else 4 if "moderado" in args else 8
        for entry in args:
            if entry.startswith("fios="):
                s.render.threads = max(1, min(12, int(entry.split("=")[1])))
        s.render.compositor_device = "CPU"
        s.cycles.denoising_use_gpu = False
        return
    c = bpy.context.preferences.addons["cycles"].preferences
    c.compute_device_type = "CUDA"
    c.get_devices()
    for device in c.devices:
        device.use = device.type == "CUDA"
    if not any(d.use for d in c.devices):
        raise RuntimeError("No Cycles CUDA device available. Try --device cpu.")
    s.cycles.device = "GPU"
    elapsed("Dispositivo " + s.cycles.device + " " + ", ".join(d.name for d in c.devices if d.use))


def render_list():
    if "draw" not in args:
        return
    setup_device(any(p in args for p in ("cpu", "leve", "moderado")))
    j = args.index("draw") + 1
    wid, ns = int(args[j]), int(args[j + 1])
    selected = []
    for arg in args[j + 2 :]:
        if ":" in arg:
            lo, hi, st = map(int, arg.split(":"))
            selected.extend(range(lo, hi + 1, st))
        elif arg.isnumeric():
            selected.append(int(arg))
    s.render.resolution_percentage = 100
    s.render.resolution_x = wid
    s.render.resolution_y = wid * 9 // 16
    s.render.use_motion_blur = not "still" in args
    if "quick" in args:
        s.render.image_settings.color_depth = "8"
        s.cycles.max_bounces = 2
        s.cycles.transparent_max_bounces = 15
        s.cycles.min_transparent_bounces = 10
    s.cycles.samples = ns
    s.cycles.use_adaptive_sampling = ns >= 22
    for entry in args:
        if entry.startswith("amostra="):
            amin, tol, maxb = entry.split("=")[1].split(",")
            s.cycles.use_adaptive_sampling = True
            s.cycles.adaptive_min_samples = int(amin)
            s.cycles.adaptive_threshold = float(tol)
            s.cycles.max_bounces = int(maxb)
            elapsed(
                "Perfil Cycles %d/%d, limiar %.4f, %d reflexões, %d threads"
                % (
                    s.cycles.adaptive_min_samples,
                    s.cycles.samples,
                    s.cycles.adaptive_threshold,
                    s.cycles.max_bounces,
                    s.render.threads,
                )
            )
    s.render.use_stamp_filename = False
    s.render.image_settings.file_format = "PNG"
    here = HERE / NAME
    here.mkdir(exist_ok=True)
    for f in selected:
        fp = here / ("%04d.png" % f)
        if "resume" in args and fp.is_file() and fp.stat().st_size > 1500:
            sys.path.insert(0, str(HERE))
            from monta import validate

            try:
                validate(fp, wid, wid * 9 // 16, True)
            except Exception as e:
                print("Retomando quadro incompleto", f, e, flush=True)
            else:
                continue
        s.frame_set(f)
        # Publish only complete frames. A crash leaves the last valid PNG intact.
        temporary = fp.with_suffix(".partial.png")
        s.render.filepath = str(temporary)
        tick = time.time()
        bpy.ops.render.render(write_still=True)
        persist(temporary)
        os.replace(temporary, fp)
        elapsed("F %04d   %.2f s" % (f, time.time() - tick))
    elapsed("Fim")


s.frame_set(1)
B = pref("BENTO    /")
head = pref("Capacete    /")
belly = pref("Globo    /")
port = pref("Vigia   /   aro")
lume = pref("LUME    /")
lume_parts = [x for x in lume.children if x.type == "MESH"]
lamp = pref("Lanterna    /    base")
elbow = pref("Cotovelo   •")
wrist = pref("Punho   •")
digits = [
    [get(n + "   •   " + str(k)) for k in (1, 2, 3)]
    for n in ("Mínimo", "Médio", "Indicador", "Polegar")
]
eye = s.camera
cam = eye.data
glass = mat("Vigia   /   safira")
dark = mat("Borracha")
brass = mat("Cobre")
edge = mat("Latão")
yellow = mat("Ocre")
visor = mat("Eclipse")
darkmetal = mat("Óxido")
black = mat("Vão")
shine = mat("Âmbar")
eye_ma = mat("Bento   /   olhar")
Fx_ocean = group("01    /")
CHAR = group("03    /")
LIGHTS = group("07    /")
FX = collection("08    /    Movimento")
