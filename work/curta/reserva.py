from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("palco")
base(36, "08   /   A reserva")
marks(
    (1, "A última carga"),
    (5, "O ponteiro recua"),
    (12, "Na reserva"),
    (21, "Um toque no visor"),
    (27, "Ele decide"),
    (34, "Tira a mão"),
)
button()
bulb()
arm = Hand()
eyes(lambda f, j: (0.08, -0.16, 0.171, 0.91, 0.0, j * 0.083, 1.0))
boxdial = get("Bateria")
panel = boxdial.users_collection[0]
localM = Xform(boxdial.location, boxdial.rotation_euler)


def chest08(f):
    breathe = step(f, 2, 30)
    t = hit(f, 21.966, 1.917)
    bc = V(
        (
            -1.57 + 0.017 * breathe,
            0.015 + 0.013 * t,
            0.516 + 0.015 * sin(0.113 * f) + 0.061 * step(f, 21, 40),
        )
    )
    br = V(
        (
            0.042 - 0.034 * step(f, 19, 38) - 0.014 * t,
            0.034 - 0.014 * breathe,
            0.453 - 0.038 * breathe + 0.012 * step(f, 25, 39),
        )
    )
    return bc, br


def dialM(f):
    return chestM(*chest08(f)) @ localM


def jellypos(f):
    return dialM(f) @ V(
        (
            0.253 + 0.297 * step(f, 1, 32),
            0.628 - 0.227 * step(f, 2, 34),
            1.747 + 0.154 * cos(0.131 * f),
        )
    )


def jellyrot(f):
    return (0.197, 0.428 + 0.24 * sin(0.12 * f), -0.157)


def jellyamp(f, n):
    return (0.19, 0.614, 0.952) if not ("Roseta" in n or "Rendas" in n) else (0.624, 0.515, 0.463)


swim(jellypos, jellyrot, lambda f: 0.824 + 0.826 * f / 36, jellyamp, 0.398)
needle = get("Ponteiro")
pivot = V((0.0, -0.035, 0.127))
for p in needle.data.splines[0].points:
    p.co = (*(V(p.co[:3]) - pivot), 1.0)
needle.location = pivot
tip = needle.data.splines[0].points[-1]
tip.co.x += 0.002
# Slim black enamel backing and a red, convex spine catch the side light.
needle.data.bevel_depth = 0.0099
basepin = needle.copy()
basepin.data = needle.data.copy()
basepin.name = "Ponteiro   /   esmalte preto"
panel.objects.link(basepin)
basepin.parent = needle
basepin.location = (0.0, 0.0, -0.0038)
basepin.data.materials[0] = darkmetal
basepin.data.bevel_depth = 0.012
basepin.data.splines[0].points[-1].radius = 0.333
pin_mat = solid("Ponteiro   /   esmalte rubi", (0.729, 0.029, 0.007), 0.264, 0.332)
needle.data.materials[0] = pin_mat
duration = Track(
    (-11, -0.055),
    (1, -0.037),
    (5, -0.179),
    (9, 0.11),
    (11, 0.054),
    (14, 0.161),
    (15.5, 0.114),
    (19, 0.157),
    (20, 0.143),
    (22, -0.134),
    (23, -0.104),
    (26, 0.159),
    (28, 0.201),
    (30, 0.119),
    (32, 0.187),
    (36, 0.211),
)
# Tapered red zone beneath the arc of the moving needle.
red = get("Limite").active_material
hide(get("Limite"))
a = np.linspace(pi - 0.103, pi + 0.25, 49)
vs = [(r * cos(t), r * sin(t) - 0.035, 0.1142) for t in a for r in (0.142, 0.1974)]
make_mesh("Aviso   /   vermelho", vs, quadstrip(49, 2, False), red, boxdial, panel)
for ob in list(boxdial.children):
    if ob.name.startswith("Escala"):
        ob.data.bevel_depth *= 0.708
for rr in [0.1265, 0.1985]:
    a = np.linspace(-0.171, pi + 0.207, 154)
    vs = [(r * cos(t), r * sin(t) - 0.035, 0.114) for t in a for r in (rr - 0.00071, rr + 0.00071)]
    make_mesh("Impressão   /   arco", vs, quadstrip(len(a), 2, False), black, boxdial, panel)
c = get("Centro.001")
ring(
    "Instrumento   /   sede",
    0.0304,
    0.00271,
    darkmetal,
    boxdial,
    (0, -0.035, 0.1302),
    nu=76,
    c=panel,
)
drum(
    "Instrumento   /   pino",
    0.0146,
    0.0068,
    darkmetal,
    boxdial,
    (0, -0.035, 0.1481),
    bevel=0.0024,
    nu=68,
    c=panel,
)
ball("Instrumento   /   reflexo", 0.0072, edge, boxdial, (0, -0.035, 0.149), nu=32, c=panel)
ring("Instrumento   /   borracha", 0.2289, 0.0064, dark, boxdial, (0, 0, 0.109), nu=176, c=panel)
ring("Instrumento   /   filete", 0.2212, 0.0017, edge, boxdial, (0, 0, 0.113), nu=176, c=panel)
# Extra fine stops, threaded into the enamel.
for z in (-1, 1):
    p = (z * 0.163, -0.102, 0.115)
    drum("Mostrador   /   trava", 0.008, 0.008, brass, boxdial, p, bevel=0.0021, nu=28, c=panel)
    ring("Mostrador   /   olhal", 0.0086, 0.0018, darkmetal, boxdial, p, nu=38, c=panel)
# Fingertip motion in the basis of the domed crystal. The support point is
# solved on the actual pad, in the tangent plane, including the knuckle angle.
radius = (0.234**2 + 0.053**2) / 0.106
center = V((0, 0, 0.163 - radius))
tap = Track(
    (0, 0.528),
    (5, 0.392),
    (11, 0.133),
    (14, 0.051),
    (17, 0.046),
    (19, 0.031),
    (20, 0.013),
    (21, -0.001),
    (22, -0.0005),
    (24, 0.001),
    (26, 0.003),
    (28, 0.032),
    (31, 0.086),
    (33, 0.173),
    (37, 0.401),
)
for f in frames():
    bc, br = chest08(f)
    cm = chestM(bc, br)
    M = cm @ localM
    pose(f, (-1.514, 0.096, 1.971), (0.144 - 0.269 * step(f, 18, 42), 0.057, 0.66), chest=(bc, br))
    change_lamp(f, 0.266 - 0.088 * step(f, 14, 22))
    at(needle, f, rot=(0.0, 0.0, duration(f) + 0.007 * sin(f * 2.786)))
    rise = step(f, 24, 39)
    leaving = step(f, 29, 38)
    x, y = 0.154 - 0.011 * step(f, 8, 19), -0.041 + 0.008 * step(f, 17, 21)
    norm = V((x, y, sqrt(radius**2 - x * x - y * y))).normalized()
    U = norm.to_track_quat("Z", "Y")
    contact = center + norm * (radius + tap(f))
    contact += V(
        (0.114 * step(f, 15, 4) + 0.113 * rise, -0.177 * step(f, 15, 1) + 0.271 * leaving, 0.0)
    )
    arm.curl(
        f,
        [
            0.713 + 0.16 * rise,
            0.512 + 0.146 * rise,
            0.073 + 0.027 * sin(f * 0.239) + 0.241 * rise,
            0.399,
        ],
        spread=0.053,
    )
    q = (
        U
        @ Euler(
            (
                0.109 + 0.066 * sin(f * 0.111),
                -2.916 - 0.231 * step(f, 9, 21) + 0.281 * rise,
                -0.274 + 0.274 * rise,
            )
        ).to_quaternion()
    )
    W = M @ (contact - U @ arm.grip(U.inverted() @ q))
    arm.arm(
        f, shoulder(cm), W, M.to_quaternion() @ q, (0.914, -0.143, -0.893), (0.533, -0.658, 0.143)
    )
    t = step(f, -12, 48)
    camera_pos = (0.402 - 0.278 * t, -0.238 + 0.286 * t, 1.715 - 0.163 * t)
    find_pos = (0.061 - 0.043 * t, 0.029 - 0.017 * t, 0.131)
    focus = (0.072 - 0.201 * step(f, 18, 31), -0.018, 0.132)
    lensPose(
        f,
        M,
        camera_pos,
        find_pos,
        focus,
        55.423 + 2.014 * t,
        3.33 + 0.42 * t,
        roll=0.096 - 0.047 * t,
    )
arm.finish()
package_ocean()
src("macro")
src("luzes")
src("agua")
crystal_glass()
wire_metal()
remove_bubbles()
reefclear()
hide(get("Suspensão"))
# A fine crackle near the rim where the ivory has aged.
m = get("Louça").active_material.copy()
get("Louça").data.materials[0] = m
g = Graph(m)
tc = g.n("TexCoord", -2601, 321).outputs["Object"]
large = g.noise(tc, 8.711, 4.93, 0.663, -2222, 687, 0.386)
tiny = g.noise(tc, 113.281, 2.16, 0.527, -2202, 36, 0.122)
r = g.vec("LENGTH", tc, (0.0, 0.0, 0.0), -2251, 1171)
edgecolor = g.map(r, 0.131, 0.253, 0.778, 1.172, -1986, 1108)
mix = g.math("MULTIPLY", edgecolor, large, -1681, 877)
paint = g.ramp(
    mix,
    [
        (0.19, (0.891, 0.811, 0.637)),
        (0.423, (0.781, 0.63, 0.456)),
        (0.56, (0.683, 0.489, 0.287)),
        (0.691, (0.381, 0.231, 0.133)),
        (0.783, (0.144, 0.09, 0.052)),
    ],
    -1388,
    983,
)
speck = g.ramp(
    tiny,
    [(0.207, 0.08), (0.291, 0.292), (0.351, 0.787), (0.539, 0.967), (0.703, 0.996)],
    -1651,
    189,
)
oil = g.mix(paint, speck, 0.831, -867, 637, "MULTIPLY")
normal = g.bump(large, 0.28, 0.0011, -1333, -127)
normal = g.bump(tiny, 0.38, 0.00049, -824, -232, normal)
g.bsdf(oil, 0.039, 0.469, 0.146, 0.308, normal)
# Keep the high, blue reflection of the jelly on the crystal.
v = get("Cristal")
m = v.active_material.copy()
m.name = "Cristal   /   bateria"
v.data.materials[0] = m
find(m, "MATH").inputs[1].default_value = 0.221
find(m, "BSDF_GLOSSY").inputs["Roughness"].default_value = 0.029
g = Graph.__new__(Graph)
g.g = m.node_tree
tex = g.n("TexCoord", -2345, -622)
grit = g.noise(tex.outputs["Object"], 108.0, 2.0, 0.554, -2083, -516)
fine = g.bump(grit, 0.064, 0.000123, -1494, -411)
g.l(fine, find(m, "BSDF_GLOSSY").inputs["Normal"])
get("Lume").visible_glossy = False
get("Lume").visible_diffuse = False
for j in lume_parts:
    j.visible_camera = False
d = light(
    "Instrumento   /   reflexo do metal",
    (0.737, 0.897, 1.0),
    1.62,
    0.283,
    (-0.226, 0.378, 0.539),
    (0, 0, 0.101),
    p=boxdial,
    sy=0.166,
)
d.light_linking.receiver_collection = bpy.data.collections.get("Luz   /   oficina submarina")
light(
    "Instrumento   /   luz rasante",
    (1.0, 0.71, 0.432),
    0.743,
    0.631,
    (-0.352, 0.073, 0.593),
    (0, 0, 0.141),
    p=boxdial,
    sy=0.315,
    reflection=False,
)
rim = bpy.data.collections.new("Cristal   /   relógio")
rim.objects.link(v)
for pt, w, h, en in [
    ((-0.521, 0.473, 0.619), 0.282, 0.036, 0.053),
    ((-0.442, 0.354, 0.517), 0.187, 0.011, 0.014),
]:
    a = light(
        "Cristal   /   reflexo",
        (0.127, 0.531, 0.973),
        en,
        w,
        pt,
        (0.0, 0.0, 0.113),
        p=boxdial,
        sy=h,
    )
    a.light_linking.receiver_collection = rim
    a.data.shape = "ELLIPSE"
P = light(
    "Agulha   /   respiro",
    (0.914, 0.761, 0.522),
    0.329,
    0.127,
    (-0.141, 0.285, 0.441),
    (0.0, 0.0, 0.133),
    p=boxdial,
    sy=0.091,
    reflection=False,
)
s.cycles.samples = 56
finish(21)
render_list()
