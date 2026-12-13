from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("palco")
base(36, "07   /   Um fio de luz")
marks(
    (1, "Ela toma fôlego"),
    (4, "Chama"),
    (15, "Outra vez"),
    (26, "A última nota"),
    (30, "O fôlego se vai"),
)
button()
bulb()


def blink(f, j):
    low = step(f, 21, 40)
    return (
        -0.008 + 0.099 * step(f, 2, 13),
        0.195 - 0.202 * low,
        0.172,
        0.932 - 0.187 * low - 0.754 * hit(f, 22.0 + 0.116 * j, 1.641),
        0.0,
        j * 0.147 * low,
        0.991,
    )


eyes(blink)
ll = Track(
    (-22, -0.023, 0.187, 2.181),
    (-7, 0.353, -0.086, 2.396),
    (1, 0.451, -0.228, 2.396),
    (4, 0.429, -0.224, 2.384),
    (9, 0.573, -0.219, 2.515),
    (13, 0.592, -0.213, 2.469),
    (16, 0.587, -0.21, 2.459),
    (20, 0.658, -0.228, 2.493),
    (26, 0.636, -0.244, 2.364),
    (29, 0.656, -0.255, 2.384),
    (33, 0.623, -0.257, 2.301),
    (42, 0.453, -0.293, 2.076),
)
lr = Track(
    (-24, -0.21, 0.551, -0.033),
    (-1, -0.268, 0.782, 0.122),
    (7, -0.186, 0.926, 0.178),
    (14, -0.213, 0.889, 0.162),
    (20, -0.082, 0.796, 0.106),
    (25, -0.142, 0.926, 0.049),
    (28, -0.048, 0.922, 0.071),
    (37, 0.017, 0.582, 0.162),
    (44, 0.147, 0.431, 0.204),
)
phase = Track(
    (-14, -0.266),
    (1, 0.134),
    (5, 0.547),
    (9, 0.974),
    (13, 1.186),
    (17, 1.618),
    (22, 2.019),
    (25, 2.147),
    (29, 2.633),
    (32, 2.799),
    (40, 2.977),
)


def beat(f):
    return (
        0.961 * hit(f, 4.69, 2.164)
        + 0.535 * hit(f, 15.55, 1.946)
        + 0.321 * hit(f, 26.047, 1.774)
        + 0.123 * hit(f, 30.17, 1.026)
    )


def hue(f, n):
    surface = 0.316 - 0.109 * step(f, 2, 9) - 0.063 * step(f, 12, 21) - 0.083 * step(f, 27, 35)
    q = beat(f)
    if "Roseta" in n or "Rendas" in n:
        w = beat(f - 0.157)
        return (0.088 + surface * 0.961 + w * 1.41, surface + 0.617 * w, surface + 0.509 * w)
    if "Filamentos" in n:
        return surface + 0.821 * beat(f - 2.39)
    return (surface + q * 0.66, surface + q * 1.087, surface * 1.214 + 1.48 * q)


# A cross-current draws the threads down the far side of the porthole.
trajectory = ll


def ll(f):
    return trajectory(f) + V((0.144 + 0.018 * step(f, 9, 1), 0.131, 0.014))


def tail_steer(f, i, to):
    return to.normalized().lerp(V((-0.131, 0.476, -0.879)), 0.874 * step(i, -0.265, 2.588))


swim(ll, lr, phase, hue, 0.488)
for f in frames():
    low = step(f, 17, 40)
    aim = step(f, 2, 14)
    hl = (-1.516 + 0.101 * low, -0.081 - 0.04 * low, 1.984 + 0.043 * aim - 0.051 * low)
    hr = (
        -0.254 - 0.057 * aim + 0.263 * low,
        0.003 - 0.052 * low,
        1.034 + 0.037 * aim - 0.188 * low,
    )
    pose(
        f,
        hl,
        hr,
        body=((-0.209, -0.376, 0.0), None),
        chest=((-1.57, 0.0, 0.535), (-0.038, 0.022, 0.873)),
    )
    change_lamp(f, 0.317 + 0.071 * sin(0.296 * f))
    gesture(f, (0.117, 0.573, -0.131), (-0.184, -0.257, 0.125), 0.479)
    t = step(f, -14, 56)
    eyept = V((0.314 - 0.44 * t, -4.747 + 0.248 * t, 2.257 - 0.019 * t))
    target = V((0.027 + 0.095 * t, 0.05, 2.262 + 0.073 * aim - 0.116 * low))
    depth = (ll(f) - eyept).dot((target - eyept).normalized())
    camera(
        f,
        eyept,
        target,
        49.036 + 1.933 * t,
        focus=depth - 0.046,
        stop=0.876 - 0.147 * t,
        roll=-0.036 + 0.036 * t,
    )
package_ocean()
src("macro")
src("luzes")
src("agua")
crystal_glass()
wire_metal()
tie_rig(B, energy=0.334)
remove_bubbles()
reefclear()
hide(get("Suspensão"))
background(
    (0.1, -4.392, 2.26), (0.07, 0.05, 2.339), 48.2, sx=0.763, sy=1.271, brightness=0.133, zoom=0.836
)
aureole(
    "A criança   /   força",
    (0.064, 0.451, 0.95),
    lambda f: 1.614 + 0.826 * beat(f),
    6.36,
    lume,
    (0, 0, 0.121),
    lambda f: 0.017 + 0.328 * beat(f),
)
aureole(
    "A criança   /   coração",
    (1.0, 0.239, 0.05),
    lambda f: 0.62 + 0.53 * beat(f),
    5.13,
    lume,
    (0, 0, 0.366),
    lambda f: 0.064 + 0.56 * beat(f),
)
# The glass keeps a little moonlit contour even as her photophores die out.
arc = light(
    "Mar   /   unha de luz",
    (0.092, 0.643, 1.0),
    45.0,
    1.431,
    (0.357, 1.835, 3.238),
    (-1.316, -0.117, 1.978),
    sy=0.267,
)
arc.light_linking.receiver_collection = bpy.data.collections.get("Luz   /   oficina submarina")
twinkles(
    "Partícula   /   último fôlego",
    lambda f: ll(f) + V((-0.486, 0.085, -0.451)),
    (0.126, 0.587, 1.0),
    15,
    (2, 23),
    0.647,
    seed=37,
)
fill_dust(322, (0.733, 2.446, 2.272), (3.163, 3.793, 2.461), 1556, 0.828, 0.572)
droplet_field(
    65, "Lume   /   corrente", (1.348, 0.083, 2.385), (0.194, 0.583, 0.739), (0.002, 0.023), 9
)
droplet_field(
    97, "Lume   /   tentativa", (-0.277, 0.284, 1.996), (0.251, 0.493, 0.638), (0.003, 0.016), 11
)
s.cycles.samples = 56
if "margem" in args:
    src("margens")
    clearance(1)
finish(15)
render_list()
