from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("palco")
src("fio")
base(96, "10   /   No escuro")
offlume()
marks(
    (1, "Rompe"),
    (4, "Último estalo"),
    (13, "A brasa"),
    (37, "O vazio"),
    (55, "Um som distante"),
    (78, "Lá embaixo"),
    (94, "Azul no vidro"),
)
eyes(lambda f, i: (0, -0.08, 0.176, 0.45, 0.0, 0.0, 1.0))
button()
bulb()


def portrait(f):
    t = (f - 1.0) / 24.0
    kick = sin(1.46 * t * 24) * exp(-t * 9.382)
    slow = step(f, 6, 56)
    return (
        V((-1.521 + 0.023 * slow, 0.047 - 0.029 * slow, 1.935 - 0.052 * slow - 0.016 * kick)),
        V((-0.083 + 0.119 * slow + 0.038 * kick, 0.036 + 0.036 * slow, 0.443 - 0.039 * slow)),
    )


def echo_blue(f):
    return (
        0.038 * hit(f, 55.314, 3.473)
        + 0.106 * hit(f, 78.328, 4.516)
        + 0.61 * step(f, 75, 103)
        + 0.102 * hit(f, 93.728, 2.652)
    )


reference = lampM(*portrait(19))
for f in frames():
    p, r = portrait(f)
    pose(f, p, r, chest=((-1.57, 0.0, 0.535), (0.037, 0.064, 0.469)))
    gesture(f, (0.071, 0.792, -0.098), (-0.189, -0.215, 0.024), 0.696)
    change_lamp(f, 2.34 * flash(f) + 0.206 * heatfield(-1, f) ** 1.477 + 0.0021)
    u = step(f, -29, 114)
    t = step(f, 5, 88)
    hit1 = sin(f * 1.631) * exp(-0.267 * (f - 1))
    near = lampM(p, r)
    # An inertial camera settles into a slow retreat. The focus follows
    # the incandescent coil, then the glint on the outer protective glass.
    m = reference.lerp(near, 0.361 + 0.306 * t)
    eyept = (0.174 - 0.333 * u + 0.006 * hit1, -1.479 - 0.616 * u, 0.107 + 0.068 * u + 0.007 * hit1)
    aim = (0.018 + 0.004 * t + 0.002 * hit1, -0.084, 0.415 - 0.045 * u - 0.017 * t)
    point = V((0.044, -0.124 - 0.207 * step(f, 52, 91), 0.334 + 0.036 * step(f, 59, 93)))
    camera(
        f,
        m @ V(eyept),
        m @ V(aim),
        75.264 - 11.124 * u,
        focus=near @ point,
        stop=2.11 - 0.544 * u,
        roll=-0.08 + 0.098 * t - 0.012 * hit1,
    )
package_ocean()
src("macro")
src("luzes")
src("agua")
marcoblend()
remove_bubbles()
reefclear()
hide(get("Suspensão"))
background(
    reference @ V((0.0, -1.873, 0.123)),
    reference @ V((0.011, -0.084, 0.367)),
    57.58,
    sx=0.777,
    sy=1.304,
    brightness=0.027,
    zoom=0.836,
    distance=67.0,
)
# Keep a readable edge against the water during four seconds of darkness.
for a in list(s.objects):
    if a.type != "LIGHT" or a.hide_render or a.name in ("Lanterna", "Lume"):
        continue
    a.data.animation_data_clear()
    k = (
        0.011
        if a.name.startswith(("Fio   /   superfície", "Véu   /   azul", "Topo   /   vidro"))
        else 0.0036
    )
    a.data.energy *= k
    if a.data.energy < 0.000071:
        hide(a)
for n in s.world.node_tree.nodes:
    if n.type == "BACKGROUND":
        n.inputs[1].default_value *= 0.127
a = light(
    "Noite   /   silhueta",
    (0.095, 0.451, 0.836),
    0.172,
    1.329,
    (0.26, 0.561, 0.72),
    (0, 0, 0.412),
    p=lamp,
    sy=0.089,
)
b = light(
    "Noite   /   brilho no metal",
    (0.158, 0.427, 0.726),
    0.109,
    0.933,
    (-0.636, -0.21, 0.75),
    (0.0, 0.0, 0.391),
    p=lamp,
    sy=0.146,
)
b.light_linking.receiver_collection = bpy.data.collections.get("Luz   /   oficina submarina")
back = light(
    "Resposta   /   difusão",
    (0.064, 0.572, 1.0),
    1.0,
    0.614,
    (0.526, -0.227, 0.814),
    (0, 0, 0.383),
    p=lamp,
    sy=0.319,
    reflection=False,
)
cold = light(
    "Resposta   /   arco",
    (0.081, 0.675, 1.0),
    0.313,
    0.156,
    (0.541, -0.247, 0.672),
    (0.0, 0.0, 0.31),
    p=lamp,
    sy=0.582,
)
ringlight = light(
    "Resposta   /   refração",
    (0.087, 0.567, 0.921),
    0.043,
    0.047,
    (0.47, -0.537, 0.564),
    (0.0, 0.0, 0.41),
    p=lamp,
    sy=0.501,
)
for f in frames(2):
    t = step(f, 44, 101)
    at(cold, f, loc=(0.791 - 0.223 * t, -0.622 + 0.296 * t, 0.383 + 0.223 * t))
    for obj, magnitude in [(back, 1.672), (cold, 0.773), (ringlight, 0.056)]:
        put(obj.data, "energy", magnitude * echo_blue(f), f)
light(
    "Lampejo   /   esquerda",
    (0.121, 0.568, 0.881),
    0.074,
    0.144,
    (-0.584, 0.186, 0.419),
    (0, 0, 0.341),
    p=lamp,
    sy=0.558,
)
lampedge = light(
    "Lampejo   /   distante",
    (0.071, 0.518, 1.0),
    0.031,
    0.163,
    (0.351, 0.73, 0.529),
    (0.0, 0.0, 0.406),
    p=lamp,
    sy=0.719,
)
for f in frames(2):
    put(lampedge.data, "energy", 0.097 + 2.172 * echo_blue(f), f)
aureole(
    "Reflexo   /   a resposta",
    (0.075, 0.524, 1.0),
    1.481,
    5.61,
    lamp,
    (0.916, 1.966, 0.981),
    lambda f: 0.0026 + 0.429 * echo_blue(f),
)
aureole(
    "Lampejo   /   véu",
    (0.046, 0.55, 1.0),
    0.685,
    4.63,
    lamp,
    (0.541, -1.291, 0.422),
    lambda f: 0.124 * echo_blue(f),
)
snapped(True)
droplet_field(
    11, "Suspensão do ar", (-1.091, 0.22, 2.815), (0.138, 0.193, 0.371), (0.003, 0.019), 9
)
droplet_field(
    85, "Suspensão do ar", (-1.977, 0.094, 2.633), (0.143, 0.199, 0.256), (0.004, 0.013), 8
)
s.cycles.samples = 52
s.render.motion_blur_shutter = 0.414
finish(8)
render_list()
