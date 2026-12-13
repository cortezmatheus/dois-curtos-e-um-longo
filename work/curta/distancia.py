from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("chassi")
src("palco")
base(60, "06   /   Do outro lado")
marks(
    (1, "Sobre o ombro"),
    (9, "Lume acelera"),
    (20, "Três ao longe"),
    (32, "A última olha para trás"),
    (53, "Atrás da pedra"),
)
SET = collection("11    /    Passagem")
button()
bulb()
back_panel()
arms = {1: Hand(), -1: Hand(True)}
legs = {i: Leg(i) for i in [1, -1]}
eyes(lambda f, j: (-0.112, 0.167, 0.166, 0.947, 0.0, -0.028 * j, 1.082))
ll = Track(
    (-16, -0.154, -2.312, 2.012),
    (0, 0.131, -1.601, 2.667),
    (8, 0.425, -1.342, 3.082),
    (15, 0.731, -0.673, 3.263),
    (25, 0.864, -0.444, 3.281),
    (39, 1.027, -0.066, 3.518),
    (51, 1.106, 0.114, 3.476),
    (60, 1.26, 0.163, 3.611),
    (72, 1.309, 0.189, 3.624),
)
lr = Track(
    (-22, 0.142, -0.449, 0.192),
    (-9, -0.051, 0.041, 0.083),
    (0, -0.289, 0.517, -0.063),
    (11, -0.61, 0.673, -0.164),
    (21, -0.446, 0.832, 0.032),
    (33, -0.379, 0.57, 0.129),
    (47, -0.539, 0.69, 0.166),
    (59, -0.361, 0.52, -0.249),
)
phase = Track(
    (-13, -0.424),
    (0, 0.017),
    (9, 0.331),
    (21, 0.624),
    (26, 0.976),
    (34, 1.353),
    (45, 1.569),
    (52, 2.096),
    (65, 2.264),
)


def col(f, n):
    w = 0.96 - 0.583 * step(f, 7, 54)
    return w * (1 + 0.17 * sin(phase(f) * tau))


swim(ll, lr, phase, col, 0.504)
anchor = V((-0.687, -1.121, 0.0))
for f in frames():
    turn = step(f, -6, 30)
    upbeat = step(f, 7, 31)
    br = V(
        (0.022 - 0.083 * turn, -0.023 + 0.059 * turn, 1.951 + 0.331 * turn - 0.018 * sin(0.103 * f))
    )
    bc = V((-1.57 + 0.064 * turn, 0.018, 0.531 + 0.045 * upbeat + 0.014 * sin(0.184 * f)))
    hr = V(
        (
            -0.106 - 0.285 * upbeat + 0.036 * step(f, 44, 60),
            -0.028 - 0.113 * step(f, 1, 16) + 0.193 * step(f, 24, 53),
            1.859 + 0.729 * turn - 0.187 * step(f, 43, 63),
        )
    )
    hl = V(
        (
            -1.492 + 0.085 * turn,
            -0.017 + 0.147 * turn,
            1.92 + 0.063 * upbeat + 0.023 * sin(0.138 * f),
        )
    )
    pose(f, hl, hr, body=(anchor, None), chest=(bc, br))
    cm = chestM(bc, br)
    boots_station(legs, f, cm, (-1.57, 0, 0), 2.109, -1.712)
    for j, a in arms.items():
        if j == 1:
            restlimb(a, f, cm, br.z)
        else:
            fw, sd = forward_axis(br.z)
            delay = step(f, 3, 40)
            loc = (
                bc
                + fw * (0.971 - 0.544 * delay)
                - sd * (0.857 + 0.396 * delay)
                + Z3 * (0.727 - 1.434 * delay)
            )
            q = (
                Euler((0, 0, br.z)).to_quaternion()
                @ Euler(
                    (0.296 - 0.474 * delay, -0.437 - 1.376 * delay, 1.046 - 0.749 * delay)
                ).to_quaternion()
            )
            a.curl(f, 0.171 + 0.345 * delay, 0.039)
            a.arm(
                f, shoulder(cm, j), loc, q, -0.394 * sd - 0.561 * fw - Z3, sd * j, mirror=(-1, 1, 1)
            )
    change_lamp(
        f, 0.774 - 0.413 * step(f, 12, 54) + 0.051 * sin(0.32 * f) + 0.14 * hit(f, 52, 1.972)
    )
    t = step(f, -25, 94)
    lift = step(f, -4, 51)
    position = (1.924 - 1.749 * t, -9.418 - 0.807 * t, 1.569 + 1.331 * t)
    target = (0.356 + 0.322 * t, 0.21, 2.833 + 0.896 * lift)
    focal = 9.072 + 1.338 * lift + 6.431 * step(f, 12, 41) - 5.957 * step(f, 45, 61)
    camera(
        f,
        position,
        target,
        29.21 + 1.931 * t,
        focus=focal,
        stop=0.481 + 0.391 * lift,
        roll=-0.026 + 0.048 * t,
    )
for a in [*arms.values(), *legs.values()]:
    a.finish()
package_ocean()
src("macro")
src("luzes")
src("agua")
src("fundo")
src("alga")
src("colonia")
src("escarpa")
crystal_glass()
wire_metal()
tie_rig(B, energy=0.167)
remove_bubbles()
reefclear()
hide(get("Suspensão"))
background(
    (1.063, -9.725, 2.275),
    (0.483, 0.21, 3.443),
    28.67,
    sx=0.861,
    sy=1.147,
    brightness=0.304,
    zoom=0.816,
    distance=91.0,
)
stone = basalt()
rng = random.Random(161)


def bank(x, y, z, q):
    global rng
    for i in range(11):
        xx = x + q * rng.uniform(-0.81, 0.826)
        yy = y + rng.uniform(-1.62, 2.2) * q
        r = rng.uniform(0.64, 1.071) * q
        ledge(
            "Desfiladeiro   /   paredão",
            (xx, yy, z - q * rng.uniform(0.463, 1.271)),
            (r, r * 1.23, q * 1.539),
            stone,
            rng.randrange(9932),
            resolution=52,
            scale=0.197,
            angle=0.262 * i,
        )


bank(-11.31, 7.72, 6.6, 3.321)
bank(-12.05, 2.68, 3.434, 3.164)
bank(10.434, 5.558, 2.208, 3.04)
bank(16.67, 17.254, 5.316, 4.21)
bank(23.934, 28.475, 6.518, 4.3)
rock_garden((0.067, -2.731, -0.454), (1.517, 1.385, 1.284), -0.176, False)
rock_garden((-0.541, -5.698, -1.019), (1.34, 1.517, 1.986), 0.121, False)
grove((-5.393, 0.422, -0.83), (1.675, 1.486, 2.046), 2, -0.391, -1)
grove((8.869, 3.964, 0.523), (1.783, 1.761, 1.167), 0, -0.312, 1)
grove((-8.138, 6.377, 0.826), (1.916, 1.88, 2.578), 2, -0.88, 1)
grove((16.66, 13.301, 0.826), (1.916, 1.88, 1.673), 1, -0.869, -1)
for j in range(4):
    ledge(
        "Passagem   /   saliência",
        (7.49 + j * 0.77, 1.146 + j * 2.0, -0.368 + j * 0.858),
        (2.176, 2.119, 1.06),
        stone,
        1351 + j,
        angle=0.093,
    )
    fans(
        (5.33 + 0.88 * j, 0.036 + j * 2.03, 0.017 + 0.879 * j),
        0.186,
        1.92 if j == 0 else 2.174,
        124 + j,
        -0.24,
        -1,
    )
aureole(
    "Oceano   /   horizonte",
    (0.073, 0.426, 0.754),
    (23.53, 12.264, 20.28),
    3.933,
    None,
    (3.18, 37.75, 13.372),
    0.086,
)
aureole(
    "Oceano   /   vale",
    (0.093, 0.491, 0.854),
    (16.53, 9.218, 12.872),
    4.973,
    None,
    (4.316, 23.733, 6.639),
    0.049,
)
for j in range(8):
    h = rng.uniform(6.0, 11.0)
    x = rng.uniform(-10.041, -7.891)
    ribbon(
        "Alga   /   berçário",
        (x, -0.188, -1.084),
        (x + 2.518 + rng.uniform(-1.0, 1.0), -0.745, h),
        rng.uniform(0.219, 0.412),
        0.722 * j,
        j % 3,
        0.473,
        -1.0,
        nz=62,
        nu=12,
    )
depth_set(11.449, 44.141, 0.968, (0.0026, 0.029, 0.057))
light(
    "Mar   /   passagem",
    (0.214, 0.687, 1.0),
    1312.0,
    6.34,
    (5.409, 2.319, 10.621),
    (-1.687, -1.353, 1.319),
    sy=4.279,
    reflection=False,
)
light(
    "Desfiladeiro   /   borda",
    (0.294, 0.662, 0.967),
    981.0,
    4.616,
    (3.373, 0.326, 6.41),
    (6.581, 0.342, 1.03),
    sy=1.476,
    reflection=False,
)
light(
    "Desfiladeiro   /   esquerda",
    (0.081, 0.535, 0.96),
    1763.0,
    4.81,
    (-5.662, 3.483, 10.31),
    (-8.497, 3.289, 1.816),
    sy=2.6,
    reflection=False,
)
light(
    "Desfiladeiro   /   fundo",
    (0.074, 0.612, 1.0),
    6886.0,
    7.0,
    (13.621, 17.829, 17.431),
    (15.947, 18.857, 4.473),
    sy=1.857,
    reflection=False,
)
arco = light(
    "Bento   /   remate de luz",
    (0.314, 0.719, 1.0),
    131.0,
    3.661,
    (0.244, 0.843, 4.424),
    (-2.395, -1.493, 1.218),
    sy=0.547,
)
arco.light_linking.receiver_collection = bpy.data.collections.get("Luz   /   oficina submarina")
fill_dust(12, (0.023, -0.337, 3.13), (5.547, 5.398, 3.098), 1878, 1.734, 1.319)
fill_dust(810, (1.877, 7.776, 5.146), (12.613, 8.237, 8.221), 2984, 1.773, 0.496)
droplet_field(
    247, "Uma resposta", (-0.83, -1.683, 1.318), (0.741, 0.272, 2.241), (0.003, 0.041), 21
)
droplet_field(476, "Ao fundo", (2.24, 1.0, 0.43), (0.466, 0.183, 2.963), (0.004, 0.029), 16)
aureole(
    "A chama",
    (1.0, 0.334, 0.072),
    0.886,
    6.176,
    lamp,
    (0, 0, 0.361),
    lambda f: 0.345 - 0.171 * step(f, 1, 48),
)
aureole(
    "A filha",
    (0.063, 0.467, 0.914),
    2.096,
    5.97,
    lume,
    (0, 0, 0.223),
    lambda f: 0.197 - 0.119 * step(f, 4, 46),
)
for j in range(6):
    x = 5.671 + 1.637 * j
    ray_column(
        "Alto-mar   /   incidência",
        (-3.966 + j * 3.261, 13.366 + 0.976 * j, -2.468),
        (13.227 + 1.211 * j, 18.937 + 1.114 * j, 23.164),
        [2.473, 1.184, 6.267, 1.137, 3.248, 0.523][j],
        1.317,
        (0.095, 0.579, 0.954),
        (0.136 + 0.026 * (j % 2)) * (1.0 if j != 2 else 1.67),
        0.67 * j + 0.641,
        4.314,
    )
for i, (org, sz, speed) in enumerate(
    [
        ((6.16, 24.51, 8.52), 0.853, 1.13),
        ((10.743, 27.9, 10.613), 1.032, 1.0),
        ((13.862, 25.931, 11.518), 0.83, 1.345),
    ]
):

    def move(f):
        t = (f - 1.0) / 24
        v = t * speed + 0.097 * sin(4.01 * t + i * 1.67)
        away = step(f, 18 - 3 * i, 74.0 - 3 * i)
        return V(org) + V(
            (
                1.821 * v + 5.027 * away,
                0.678 * t + 9.813 * away,
                1.168 * v + 0.093 * cos(2.93 * t + i) + 5.335 * away,
            )
        )

    def tilt(f):
        return (
            -0.118 + 0.078 * cos(0.117 * f),
            0.946 + 0.132 * sin(0.123 * f + i),
            -0.069 + 0.269 * cos(0.053 * f + i),
        )

    def pulse(f):
        return (
            0.689 + 0.271 * sin(0.175 * f - i * 0.38) ** 2 + 1.217 * hit(f, 29.0 - 5.513 * i, 4.216)
        ) * (1.0 - step(f, 42 - i * 5.0, 58.0 - 5 * i))

    def fading(f):
        return 0.818 * (1.0 - step(f, 39 - i * 4.0, 59.0 - i * 4.0))

    root = nautilus(
        "Ao longe   /   %02d" % (i + 1),
        3,
        i,
        move,
        tilt,
        sz,
        pulse,
        tint=(0.631, 1.163, 1.464),
        alpha=fading,
        energy_interval=2,
    )
    for obj in root.children:
        visible_at(obj, True, 1)
        visible_at(obj, False, 58 - 5 * i)
    aureole(
        "Refração   /   ao longe",
        (0.074, 0.536, 1.0),
        3.031,
        4.753,
        root,
        (0, 0, 0.076),
        lambda f: 0.216 * pulse(f),
    )
    twinkles(
        "Rastro",
        lambda f: move(f) - V((1.292, 0.051, 0.81)),
        (0.069, 1.0, 2.647),
        17,
        (1, 57),
        3.83,
        seed=456 + i,
    )
s.cycles.samples = 40
s.cycles.transparent_max_bounces = 55
s.cycles.min_transparent_bounces = 24
if "margem" in args:
    src("margens")
    clearance(4)
finish(27)
render_list()
