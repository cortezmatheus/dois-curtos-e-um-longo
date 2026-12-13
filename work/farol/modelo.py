from pathlib import Path
import sys, os, math, bpy, random

home = Path(__file__).resolve().parent
sys.path.insert(0, str(home))
from mathutils import Vector, Euler
import mao, recife

env = {"__file__": str(home.parent / "studio.py")}
exec((home.parent / "studio.py").read_text(encoding="utf8"), env)
exec((home.parent / "anatomy.py").read_text(encoding="utf8"), env)
from math import pi, tau, sin, cos, sqrt, radians
import numpy as np

dest = home.parent.parent / "outputs" / "Dois-Curtos"
sc = bpy.context.scene
options = sys.argv[sys.argv.index("--") + 1 :]
res, samples, tag = int(options[0]), int(options[1]), options[2]
random.seed(81023)
sc.name = "Dois Curtos e Um Longo    •    Encontro"
sc.frame_end = 65
sc.render.use_motion_blur = False
sc.render.resolution_x = res
sc.render.resolution_y = res * 9 // 16
sc.cycles.samples = samples
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 4
sc.cycles.transmission_bounces = 5
sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
sc.cycles.sample_clamp_indirect = 8.0
sc.cycles.use_adaptive_sampling = samples > 36
sc.cycles.adaptive_threshold = 0.012
sc.cycles.adaptive_min_samples = 12
sc.cycles.use_light_tree = True
sc.render.filter_size = 1.22
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -0.48
sc.cycles.device = "CPU"
print("Backend", sc.cycles.device, flush=True)
sc.world.color = (0.009, 0.035, 0.062)
env["hero"].name = "02    /    Lume"
env["school"].name = "03    /    Bento   •   Casco"
env["back"].name = "04    /    Bento   •   Lanterna"
body = env["school"]
lamp = env["back"]
ocean = env["ocean"]
face = env["collection"]("05    /    Bento   •   Vigia")
chest = env["collection"]("06    /    Bento   •   Painel")
lighting = env["collection"]("07    /    Fotografia")
sky = env["sky"]
sky.location = (5.55, 0, 0.69)
sky.scale = (-0.485, 1, 0.52)
for node in env["deep"].node_tree.nodes:
    if node.type == "EMISSION":
        node.inputs[1].default_value = 0.49
sky.visible_shadow = False


def make(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.cycles.emission_sampling = "NONE"
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    out = node("OutputMaterial", 750, 160)
    return mat, node, tree.links.new, out


def emit(n, rgb, w):
    ma, N, L, out = make(n, rgb)
    e = N("Emission", 440, 80)
    e.inputs[0].default_value = (*rgb, 1)
    e.inputs[1].default_value = w
    L(e.outputs[0], out.inputs[0])
    return ma


def solid(n, rgb, r=0.38, m=0.1):
    ma, N, L, out = make(n, rgb)
    s = N("BsdfPrincipled", 360, 160)
    for i, v in [("Metallic", m), ("Base Color", (*rgb, 1)), ("Roughness", r)]:
        s.inputs[i].default_value = v
    L(s.outputs[0], out.inputs[0])
    return ma


def metal(n, rgb, paint=False, light=1.0, scal=1.0):
    ma, N, L, out = make(n, rgb)
    p = N("BsdfPrincipled", 360, 320)
    L(p.outputs[0], out.inputs[0])
    p.inputs["Coat Weight"].default_value = 0.22 if paint else 0.10
    p.inputs["Coat Roughness"].default_value = 0.19
    p.inputs["Metallic"].default_value = 0.86
    tc = N("TexCoord", -1600, 100)

    def noise(s, d, r, x, y):
        f = N("TexNoise", x, y)
        for i, v in [("Scale", scal * s), ("Detail", d), ("Roughness", r)]:
            f.inputs[i].default_value = v
        L(tc.outputs["Object"], f.inputs[0])
        return f.outputs[0]

    def ramp(s, pairs, x, y):
        r = N("ValToRGB", x, y)
        r.color_ramp.elements.remove(r.color_ramp.elements[-1])
        L(s, r.inputs[0])
        for j, (v, c) in enumerate(pairs):
            e = r.color_ramp.elements.new(v) if j else r.color_ramp.elements[0]
            e.position = v
            e.color = (*((c, c, c) if type(c) == float else c), 1)
        return r.outputs[0]

    def op(op, a, b, x, y):
        t = N("Math", x, y)
        t.operation = op
        L(a, t.inputs[0])
        if isinstance(b, float):
            t.inputs[1].default_value = b
        else:
            L(b, t.inputs[1])
        return t.outputs[0]

    macro = noise(4.9, 8, 0.695, -1340, 610)
    micro = noise(86, 3, 0.65, -1340, 210)
    speck = noise(305, 2, 0.58, -1340, -230)
    chips = op("ADD", macro, op("MULTIPLY", micro, 0.275, -1080, 220), -870, 480)

    def tint(g):
        return tuple(v * g for v in rgb)

    if paint:
        pat = [
            (0.27, (0.008, 0.024, 0.022)),
            (0.46, (0.04, 0.16, 0.145)),
            (0.475, (0.018, 0.052, 0.05)),
            (0.50, (0.071, 0.024, 0.009)),
            (0.535, (0.19, 0.06, 0.021)),
            (0.54, (0.035, 0.021, 0.017)),
            (0.558, (0.19, 0.155, 0.092)),
            (0.562, tint(0.64)),
            (0.67, rgb),
            (0.82, tint(0.71)),
            (0.858, (0.15, 0.042, 0.008)),
            (0.87, (0.04, 0.05, 0.04)),
        ]
        met = ramp(chips, [(0.52, 0.67), (0.56, 0.92), (0.565, 0.18), (0.81, 0.22)], -500, 855)
        L(met, p.inputs["Metallic"])
    else:
        pat = [
            (0.32, (0.025, 0.07, 0.049)),
            (0.442, (0.036, 0.146, 0.122)),
            (0.485, (0.019, 0.035, 0.032)),
            (0.52, tint(0.19)),
            (0.582, tint(0.48)),
            (0.626, tint(0.91)),
            (0.712, tint(0.51)),
            (0.787, tint(1.16)),
            (0.889, tint(0.58)),
        ]
    rgbdata = ramp(chips, pat, -490, 530)
    pits = ramp(
        micro, [(0.30, 0.11), (0.36, 0.35), (0.42, 0.7), (0.56, 0.98), (0.72, 0.85)], -500, 225
    )
    mix = N("MixRGB", -38, 390)
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.93
    L(rgbdata, mix.inputs[1])
    L(pits, mix.inputs[2])
    L(mix.outputs[0], p.inputs["Base Color"])
    rough = ramp(
        chips,
        [(0.382, 0.65), (0.514, 0.52), (0.58, 0.31), (0.72, 0.228), (0.782, 0.43), (0.925, 0.57)],
        -485,
        -75,
    )
    L(rough, p.inputs["Roughness"])
    bump = ramp(
        chips,
        [(0.39, 0.08), (0.536, 0.15), (0.556, 0.32), (0.565, 0.83), (0.8, 0.88), (0.852, 0.92)],
        -512,
        -365,
    )
    start = None
    for j, (src, val, strength) in enumerate(
        [(speck, 0.0016, 0.48), (micro, 0.004, 0.47), (bump, 0.0075 if paint else 0.003, 0.66)]
    ):
        z = N("Bump", -442 + j * 208, -735)
        L(src, z.inputs["Height"])
        z.inputs["Strength"].default_value = strength
        z.inputs["Distance"].default_value = val
        if start:
            L(start, z.inputs["Normal"])
        start = z.outputs[0]
    L(start, p.inputs["Normal"])
    return ma


def crystal(n, fac=0.12, rough=0.04, idx=1.22):
    mat, N, L, out = make(n, (0.017, 0.055, 0.073))
    mix = N("MixShader", 440, 135)
    tr = N("BsdfTransparent", -52, 380)
    tr.inputs[0].default_value = (0.958, 0.986, 0.995, 1)
    refl = N("BsdfAnisotropic", -52, 80)
    refl.inputs["Roughness"].default_value = rough
    fres = N("Fresnel", -590, 440)
    fres.inputs["IOR"].default_value = idx
    r = N("Math", 60, 600)
    r.operation = "ADD"
    r.inputs[1].default_value = fac
    L(fres.outputs[0], r.inputs[0])
    L(r.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(refl.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs[0])
    return mat


brass = metal("Cobre   /   bronze naval", (0.49, 0.217, 0.063))
edge = metal("Latão   /   arestas polidas", (0.74, 0.422, 0.175), False, scal=1.8)
oxide = metal("Óxido   /   encaixes", (0.21, 0.086, 0.036))
yellow = metal("Ocre   /   duas mãos de esmalte", (0.753, 0.283, 0.024), True)
dark = solid("Borracha   /   grafite", (0.022, 0.023, 0.026), 0.43, 0.14)
black = solid("Vão   /   sombra", (0.002, 0.002, 0.003), 0.76, 0.01)
seat = solid("Eclipse   /   anteparo", (0.002, 0.009, 0.014), 0.49, 0.16)
ivory = solid("Porcelana   /   amperímetro", (0.83, 0.67, 0.40), 0.37, 0.08)
red = solid("Reserva   /   escarlate", (0.67, 0.021, 0.005), 0.35, 0.21)
glass = crystal("Vigia   /   safira", 0.193, 0.049, 1.50)
clear = crystal("Quartzo   /   vapor", 0.14, 0.07)
shine = emit("Âmbar   /   tungstênio", (1.0, 0.285, 0.022), 13.0)
eyes = emit("Bento   /   olhar", (1.0, 0.48, 0.122), 4.25)
blue = emit("Lume   /   ponta dos cílios", (0.22, 0.59, 1.0), 2.18)
kiss = emit("Lume   /   contato", (0.81, 0.94, 1.0), 15.0)
coll = body
Z = (0, 0, 0)


def obj(n, p=None, loc=Z, rot=Z, me=None):
    o = env["obj"](n, me, p, coll)
    o.location = loc
    o.rotation_euler = rot
    return o


def geometry(n, p, mat, vs, fs, loc=Z, rot=Z):
    m = bpy.data.meshes.new(n)
    m.from_pydata(vs, [], fs)
    m.update()
    m.polygons.foreach_set("use_smooth", [True] * len(fs))
    m.materials.append(mat)
    return obj(n, p, loc, rot, m)


def lat(n, p, mat, profile, loc=Z, rot=Z, N=112):
    v = [(r * cos(tau * i / N), r * sin(tau * i / N), z) for r, z in profile for i in range(N)]
    f = [
        (j * N + i, j * N + (i + 1) % N, j * N + (i + 1) % N + N, j * N + i + N)
        for j in range(len(profile) - 1)
        for i in range(N)
    ]
    return geometry(n, p, mat, v, f, loc, rot)


def drum(n, p, m, r, h, loc=Z, b=0.008, N=80, rot=Z):
    b = min(b, r * 0.44, h * 0.46)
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
    return lat(n, p, m, pr, loc, rot, N)


def ring(n, p, m, r, t, z=0, N=100, loc=None, rot=Z):
    return lat(
        n,
        p,
        m,
        [(r + t * cos(tau * i / 16), t * sin(tau * i / 16)) for i in range(17)],
        loc or (0, 0, z),
        rot,
        N,
    )


def ball(n, p, m, r, loc, scale=(1, 1, 1), N=32):
    o = lat(
        n, p, m, [(r * sin(pi * i / 24.0), -r * cos(pi * i / 24.0)) for i in range(25)], loc, N=N
    )
    o.scale = scale
    return o


def path(n, p, m, pts, r, bezier=False, closed=False, radii=None):
    cr = bpy.data.curves.new(n, "CURVE")
    cr.dimensions = "3D"
    cr.resolution_u = 16
    cr.bevel_resolution = 4
    cr.bevel_depth = r
    cr.use_fill_caps = True
    s = cr.splines.new("BEZIER" if bezier else "POLY")
    ps = s.bezier_points if bezier else s.points
    ps.add(len(pts) - 1)
    for i, pt in enumerate(pts):
        a = ps[i]
        if bezier:
            a.co = pt
            a.handle_left_type = "AUTO"
            a.handle_right_type = "AUTO"
        else:
            a.co = (*pt, 1)
        if radii:
            a.radius = radii[i]
    s.use_cyclic_u = closed
    cr.materials.append(m)
    return obj(n, p, me=cr)


def bolts(p, num, r, z, sz=0.045, m=edge, off=0, axis=0, slot=True):
    for i in range(num):
        a = tau * i / num + off
        o = drum(
            "Fenda   /   %02d" % (i + 1),
            p,
            m,
            sz,
            sz * 0.56,
            (r * cos(a), r * sin(a), z),
            sz * 0.14,
            28,
            (0, axis, a),
        )
        if slot:
            ang = random.uniform(0, pi)
            x = sz * 0.88 * cos(ang)
            y = sz * 0.88 * sin(ang)
            path("Corte", o, black, [(-x, -y, sz * 0.263), (x, y, sz * 0.263)], sz * 0.105)


def cap(n, p, ma, r, base, h):
    rad = (r * r + h * h) / (2 * h)
    return lat(
        n,
        p,
        ma,
        [
            (r * i / 54, base + h - rad + sqrt(rad * rad - (r * i / 54) ** 2))
            for i in range(54, -1, -1)
        ],
        N=168,
    )


B = obj("BENTO    /    raiz")
head = obj("Capacete    /    inclinação", B, (-1.50, 0.018, 1.915), (-0.035, 0.112, 0.762))
lat(
    "Carcaça   /   escafandro",
    head,
    yellow,
    [(0, -0.865), (0.72, -0.865), (0.865, -0.83), (0.916, -0.752), (0.995, -0.61)]
    + [(1.185 * cos(t), 1.131 * sin(t)) for t in np.linspace(-0.515, pi / 2, 50)],
    N=160,
)
ring("Cinta inferior", head, oxide, 0.868, 0.04, -0.827)
ear = obj("Comunicador", head, (-1.139, 0.015, -0.047), (0, -pi / 2, 0))
drum("Flange", ear, brass, 0.457, 0.116, b=0.026)
ring("Arruela", ear, oxide, 0.435, 0.017, 0.052)
drum("Fone", ear, oxide, 0.355, 0.168, (0, 0, 0.082), 0.042)
ring("Borda", ear, edge, 0.317, 0.029, 0.147)
drum("Centro", ear, brass, 0.296, 0.031, (0, 0, 0.146), 0.014)
bolts(ear, 10, 0.395, 0.064, 0.03, edge, slot=False)
bolts(ear, 6, 0.264, 0.168, 0.014, oxide, 0.2, slot=False)
for i in range(4):
    a = -2.95 + 0.365 * i
    drum(
        "Fixador",
        head,
        brass,
        0.047,
        0.065,
        (1.174 * cos(a), 1.174 * sin(a), -0.06),
        0.01,
        36,
        (0, pi / 2, a),
    )
for a in (0, pi):
    q = [
        (1.1855 * cos(t) * cos(0.13 + a), 1.1855 * cos(t) * sin(0.13 + a), 1.133 * sin(t))
        for t in np.linspace(-0.7, 1.35, 110)
    ]
    path("Solda", head, oxide, q, 0.009)
port = obj("Vigia   /   aro", head, rot=(pi / 2, 0, 0))
coll = face
lat(
    "Vigia   /   cobre fundido",
    port,
    brass,
    [
        (0.774, 0.56),
        (0.942, 0.574),
        (0.971, 0.625),
        (0.969, 0.688),
        (0.929, 0.799),
        (0.915, 0.862),
        (0.898, 0.902),
        (0.874, 0.918),
        (0.785, 0.918),
        (0.775, 0.916),
        (0.765, 0.898),
        (0.749, 0.852),
        (0.749, 0.6),
        (0.774, 0.56),
    ],
    N=168,
)
ring("Aresta externa", port, edge, 0.919, 0.011, 0.853)
ring("Aresta interna", port, edge, 0.773, 0.014, 0.912)
ring("Gaxeta", port, dark, 0.751, 0.027, 0.889)
bolts(port, 12, 0.837, 0.929, 0.056, edge, 0.009)
bolts(port, 12, 0.985, 0.651, 0.036, brass, 0.224, 1.08, False)
cap("Vigia   /   céu refletido", port, glass, 0.767, 0.879, 0.449)
cap("Fundo opalino", port, seat, 0.75, 0.87, 0.405)
for i, x in enumerate([-0.377, -0.026]):
    z = 0.87 + 0.405 - (0.75 * 0.75 + 0.405 * 0.405) / (2 * 0.405)
    z += sqrt(((0.75 * 0.75 + 0.405 * 0.405) / (2 * 0.405)) ** 2 - x * x) + 0.019
    h = 0.077 - i * 0.01
    w = 0.026 - i * 0.002
    profile = [(w * cos(t), h + w * sin(t)) for t in np.linspace(0, pi / 2, 10)]
    lat(
        "Olhar   " + str(i + 1),
        port,
        eyes,
        [(r, -y) for r, y in reversed(profile)] + profile,
        (x, -0.003, z),
        (-pi / 2, -0.113, 0.024),
        N=40,
    )
coll = lamp
signal = obj("Lanterna    /    base", head, (0, 0, 1.065))
drum("Veda-luz", signal, dark, 0.422, 0.077, (0, 0, 0.003), 0.015)
drum("Rodapé", signal, brass, 0.417, 0.104, (0, 0, 0.061), 0.017)
ring("Selo", signal, edge, 0.387, 0.016, 0.112)
bolts(signal, 10, 0.414, 0.069, 0.028, edge, 0, pi / 2)
drum("Botão", signal, edge, 0.055, 0.071, (0.367, -0.052, 0.134))
drum("Fibra", signal, dark, 0.277, 0.042, (0, 0, 0.126))
drum("Reator", signal, edge, 0.145, 0.056, (0, 0, 0.164))
lat(
    "Vidro de sílica",
    signal,
    clear,
    [(0.332, 0.111)]
    + [(0.332 * cos(t), 0.36 + 0.304 * sin(t)) for t in np.linspace(0, pi / 2, 36)],
    N=124,
)
for j in range(4):
    a = j * pi / 2 + 0.45
    path(
        "Gaiola",
        signal,
        brass,
        [(0.348 * cos(a), 0.348 * sin(a), 0.099)]
        + [
            (0.348 * cos(a) * cos(t), 0.348 * sin(a) * cos(t), 0.36 + 0.318 * sin(t))
            for t in np.linspace(0, pi / 2, 36)
        ],
        0.02,
    )
ring("Gaiola   /   trópico", signal, edge, 0.349, 0.012, 0.388)
drum("Respiro", signal, brass, 0.063, 0.043, (0, 0, 0.685))
ball("Tampa", signal, edge, 0.059, (0, 0, 0.696), (1, 1, 0.57))
path(
    "Tungstênio",
    signal,
    shine,
    [
        (0.125 * sin(t), 0.125 * cos(t), 0.193 + 0.325 * t / 17.524)
        for t in np.linspace(0, 17.524, 205)
    ],
    0.008,
)
exec(compile((home / "plano.py").read_text(encoding="utf8"), str(home / "plano.py"), "exec"))
