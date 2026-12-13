"""Twelve. A lamp that never needs winding.
The shot holds just long enough for a second reading of the two-short-one-long song."""

from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("chassi")
src("palco")
src("fio")
base(96, "12   /   Um farol novo")
marks(
    (1, "Aqui em cima"),
    (14, "Freio"),
    (20, "Pouso"),
    (25, "Curto"),
    (36, "Curto"),
    (47, "Longo"),
    (55, "Entendeu"),
    (72, "Aconchego"),
)
button()
bulb()
arms = {1: Hand(), -1: Hand(True)}


def beat(f):
    return lumen(f - 24.56, 0.0, 1.0, 0.097)


def joy(f):
    return step(f, 44.0, 56.0)


def head12(f):
    x = step(f, 1.0, 19.0)
    down = hit(f, 21.59, 3.24) - 0.496 * hit(f, 26.5, 4.92)
    smile = joy(f)
    settle = step(f, 52, 81)
    z = (
        1.907
        + 0.068 * step(f, -2, 15)
        - 0.113 * down
        - 0.103 * step(f, 46, 59)
        + 0.049 * settle
        + 0.012 * sin(f * 0.166 - 0.174)
    )
    hl = V(
        (
            -1.524 + 0.078 * cos(0.067 * f - 0.412) - 0.024 * smile,
            0.046 + 0.037 * sin(0.111 * f) + 0.039 * down,
            z,
        )
    )
    hr = (
        -0.179 + 0.221 * x + 0.12 * down - 0.203 * step(f, 23, 36) + 0.237 * smile - 0.039 * settle,
        0.104
        - 0.121 * step(f, 6, 21)
        + 0.033 * down
        - 0.073 * step(f, 41, 63)
        + 0.056 * settle
        + 0.011 * sin(f * 0.177),
        0.252
        - 0.272 * step(f, -4.0, 23.0)
        + 0.046 * sin(f * 0.103 + 0.281)
        - 0.041 * smile
        + 0.037 * settle,
    )
    return hl, hr


def show(f, j):
    smile = joy(f + 0.88 * j)
    shut = step(f + 0.51 * j, 44.0, 49.36)
    arch = step(f + 0.66 * j, 47.88, 55.97)
    wince = hit(f, 20.48, 0.996) + 0.621 * hit(f, 19.43, 1.0) + 0.474 * hit(f, 21.684, 1.29)
    wince = min(1.0, wince)
    amaze = env(f, 21.0, 25.0, 38.0, 48.0)
    x = (0.122 - 0.116 * step(f, 1, 13) + 0.013 * sin(0.124 * f) + 0.008 * beat(f)) * (1 - smile)
    y = (
        0.123
        + 0.049 * step(f, -9.0, 8.0)
        - 0.118 * wince
        - 0.051 * hit(f, 27.0, 2.44)
        + 0.021 * amaze
        - 0.181 * smile
    )
    h = 0.849 + 0.193 * amaze - 0.711 * wince + 0.014 * sin(f * 0.139) - 0.103 * hit(f, 38.3, 2.119)
    h = h * (1 - shut) + shut * (0.104 + 0.105 * arch + 0.038 * hit(f, 56.24, 4.17))
    return (
        x,
        y,
        0.173 + 0.042 * smile - 0.018 * amaze,
        h,
        -0.017 * wince + 0.067 * arch,
        j * (0.172 * wince - 0.056 * arch),
        1.0 + 1.656 * wince + 1.219 * shut + 1.978 * arch,
    )


eyes(show)
offset = Track(
    (-17, 2.061, 0.211, 0.462),
    (1, 1.197, 0.119, 0.981),
    (7, 0.815, 0.031, 1.059),
    (13, 0.322, 0.037, 0.909),
    (17, 0.068, 0.029, 0.687),
    (20, 0.0, 0.008, 0.554),
    (25, -0.029, -0.02, 0.632),
    (32, 0.017, -0.026, 0.587),
    (40, -0.004, -0.028, 0.608),
    (52, 0.013, -0.031, 0.595),
    (68, -0.004, -0.029, 0.579),
    (74, -0.012, -0.028, 0.596),
    (93, 0.009, -0.039, 0.587),
    (111, -0.034, -0.044, 0.619),
)
tilt12 = Track(
    (-17, -0.201, -0.348, 0.146),
    (1, 0.002, -0.592, 0.052),
    (9, 0.038, -0.446, -0.083),
    (16, 0.143, -0.176, -0.037),
    (20, 0.067, -0.047, 0.036),
    (24, -0.037, 0.089, 0.041),
    (31, 0.086, -0.017, -0.034),
    (45, 0.026, 0.021, 0.019),
    (68, 0.086, -0.017, 0.011),
    (84, 0.042, 0.006, -0.019),
    (104, 0.052, -0.009, 0.037),
)
width12 = Track(
    (-15, 0.588),
    (1, 0.602),
    (9, 0.611),
    (16, 0.727),
    (21, 0.816),
    (25, 0.762),
    (34, 0.795),
    (49, 0.806),
    (67, 0.824),
    (78, 0.797),
    (104, 0.823),
)
pulse12 = Track(
    (-14, -0.27),
    (1, 0.107),
    (11, 0.417),
    (22, 0.686),
    (29, 0.737),
    (41, 0.93),
    (51, 1.263),
    (69, 1.597),
    (87, 1.708),
    (106, 1.967),
)


def cap12(f):
    return offset(f) + V((0, 0.014 * sin(f * 0.097), 0.01 * beat(f)))


def ll(f):
    return lampM(*head12(f)) @ cap12(f)


def lr(f):
    return (lampM(*head12(f)).to_quaternion() @ Euler(tilt12(f)).to_quaternion()).to_euler()


def hue(f, n):
    k = step(f, 9.0, 24.0)
    a = (0.74 + 0.075 * cos(0.199 * f)) * (1.0 - 0.106 * k) + (
        0.381 - 0.085 * step(f, 47, 62)
    ) * beat(f)
    if n == "luz":
        return 0.418 + 0.094 * k + 0.592 * beat(f)
    if "Roseta" in n:
        return 0.876 * (1.0 - 0.868 * k) + 0.117 * beat(f)
    if "Rendas" in n:
        return (0.69 - 0.284 * k) * a
    if "Filamentos" in n:
        return a * (0.884 + 0.193 * k)
    if "Umbrela" in n:
        return (0.836 * a, 1.088 * a, 1.152 * a)
    return a * 0.891


swim(ll, lr, pulse12, hue, width12, with_tail=False)
for f in frames():
    hl, hr = head12(f)
    land = hit(f, 23.0, 3.342)
    bc = V(
        (
            -1.541 + 0.057 * cos(0.061 * f - 0.523),
            0.017 + 0.041 * sin(f * 0.117),
            0.536 + 0.019 * sin(0.154 * f - 0.662) - 0.062 * land - 0.037 * joy(f),
        )
    )
    br = (
        0.031 + 0.054 * land - 0.061 * joy(f),
        0.037 * cos(f * 0.081) - 0.055 * joy(f),
        0.131 - 0.119 * step(f, 3.0, 28.0) + 0.038 * sin(0.096 * f),
    )
    pose(f, hl, hr, chest=(bc, br))
    cm = chestM(bc, br)
    for j, h in arms.items():
        lift = 0.158 * hit(f, 22.37, 5.37) + 0.213 * joy(f) + 0.026 * cos(f * 0.141 + j)
        restlimb(
            h,
            f,
            cm,
            br[2],
            height=-0.329 + lift,
            forward=0.137 + 0.212 * lift,
            open=0.543 - 0.157 * joy(f),
        )
    change_lamp(f, 0.0)
    t = step(f, -24, 112)
    early = step(f, 30, 0)
    pt = (-1.386 - 0.194 * t, -8.238 + 0.525 * t - 0.571 * early, 2.477 + 0.112 * t + 0.202 * early)
    aim = (
        -1.518 - 0.011 * t + 0.336 * early + 0.046 * cos(0.067 * f - 0.412),
        0.0,
        2.451 + 0.226 * early + 0.131 * step(f, 24, 44) - 0.102 * step(f, 50, 67),
    )
    focus = (0.882 * hl.x + 0.118 * ll(f).x, -0.437 - 0.418 * step(f, 31, 69), 2.481)
    camera(
        f,
        pt,
        aim,
        39.685 - 0.168 * t,
        focus=focus,
        stop=0.249 + 0.065 * t,
        roll=-0.039 * early + 0.012 * t,
    )
for h in arms.values():
    h.finish()
package_ocean()
src("macro")
src("luzes")
src("agua")
src("colonia")
src("corrente")
src("alga")
crystal_glass()
wire_metal()
snapped()
sky = background(
    (-1.506, -8.0, 2.55),
    (-1.506, 0.0, 2.314),
    34.0,
    sx=0.716,
    sy=1.099,
    brightness=0.447,
    zoom=0.834,
    distance=62.0,
)
reefclear()
remove_bubbles()


def family12(i, xx, y, z, r, a, power):
    d = y + 8.0
    k = d / 8.0
    center = V((-1.523 + xx * k, y, 2.33 + (z - 2.33) * k))
    size = r * k * 0.859

    def where(f):
        u = (f - 54.0) / 96.0
        slow = 0.061 * sin(f * 0.148 + i * 2.147)
        return center + V(
            ((u + slow) * 0.67 * k, 0.18 * k * cos(f * 0.031 + i), 1.071 * k * (u + slow))
        )

    def how(f):
        return (
            -0.24 + 0.131 * cos(0.099 * f + i),
            a + 0.096 * cos(0.13 * f + i),
            0.131 * sin(f * 0.071 + i),
        )

    def pulse(f):
        return power * (0.349 + 0.101 * cos(f * 0.103 + i * 2.271) + 0.083 * beat(f))

    j = nautilus(
        "Velas   /   %02d" % (i + 1),
        2 if r > 0.337 else 3,
        i % 4,
        where,
        how,
        size,
        pulse,
        tint=(1.188, 0.781, 1.054),
        alpha=0.477,
        interval=4,
        energy_interval=4,
        reflect=i < 5,
    )
    aureole(
        "Velas   /   luar",
        (0.024, 0.423, 1.0),
        (1.887, 1.033, 1.762),
        5.62,
        j,
        (0.0, 0.0, 0.091),
        lambda f: 0.121 * pulse(f),
    )
    aureole(
        "Velas   /   centelha",
        (1.0, 0.238, 0.038),
        0.521,
        5.562,
        j,
        (0, 0, 0.048),
        lambda f: 3.321 * pulse(f),
    )


for j, data in enumerate(
    [
        (-2.049, 11.21, 3.115, 0.569, 0.772, 0.623),
        (2.444, 13.93, 2.521, 0.477, 0.582, 0.537),
        (2.647, 7.717, 3.554, 0.549, 0.691, 0.615),
        (-2.565, 8.726, 1.573, 0.339, 0.658, 0.338),
        (1.967, 11.522, 1.108, 0.264, 0.821, 0.336),
        (-2.966, 7.592, 0.437, 0.253, 0.732, 0.231),
        (3.167, 12.131, 0.886, 0.38, 0.711, 0.287),
        (-3.07, 15.914, 2.465, 0.281, 0.769, 0.284),
        (-3.437, 16.437, 3.966, 0.358, 0.684, 0.236),
        (-1.262, 23.158, 1.172, 0.126, 0.859, 0.081),
    ]
):
    family12(j, *data)
src("jardim")
garden()
src("manto")
mantle()
living_heart(beat)
aureole(
    "Lume   /   luar",
    (0.017, 0.397, 1.0),
    (1.483, 1.313, 1.368),
    4.793,
    lume,
    (0.0, 0.1, 0.236),
    lambda f: 0.133 + 0.117 * beat(f),
)
for j in [-1, 1]:
    for i in range(5):
        x = -1.521 + j * (3.325 + 0.238 * i)
        h = 5.333 + 0.38 * i
        ribbon(
            "Enseada   /   cortina",
            (x + j * 0.136, -0.738 + 0.512 * i, -1.131),
            (x - j * 0.464, -0.048 + 0.473 * i, h),
            0.131 + 0.02 * i,
            1.017 * i + j * 2.7,
            (i + 1) % 3,
            0.551,
            0.39 * j,
            nz=62,
            nu=11,
        )
    droplet_field(
        261 + j,
        "partida",
        (-1.524 + j * 1.191, 0.08, 1.901),
        (0.531, 0.673, 1.513),
        r=(0.008, 0.042),
        count=21,
    )
    droplet_field(
        371 + j,
        "passagem",
        (-1.52 + j * 2.79, 0.15, 0.543),
        (0.479, 0.694, 2.111),
        r=(0.004, 0.027),
        count=11,
    )
fill_dust(224, (-1.421, 2.634, 2.45), (5.541, 4.114, 3.013), 395, 0.816, 0.861, 0.881)
s.cycles.transparent_max_bounces = 58
s.cycles.min_transparent_bounces = 25
finish(64)
render_list()
