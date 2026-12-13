from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("chassi")
src("palco")
src("fio")
base(120, "11   /   A resposta")
marks(
    (1, "Um sopro na água"),
    (12, "Uma a uma"),
    (28, "Toda a família"),
    (42, "A grande migração"),
    (67, "Curto"),
    (79, "Curto"),
    (90, "Longo"),
    (105, "De volta a Bento"),
)
SET = collection("11    /    A varanda")
button()
bulb()
back_panel()
arms = {1: Hand(), -1: Hand(True)}
legs = {i: Leg(i) for i in [1, -1]}
eyes(lambda f, j: (0.026, 0.17, 0.177, 0.709, 0.0, 0.0, 1.11))
origin = V((-11.774, 0.0, 0.0))
centre = V((-1.57, 0.0, 0.0))
yaw = 2.764
ll = Track(
    (-24, -11.161, 1.446, 0.148),
    (1, -10.663, 0.46, 0.573),
    (13, -10.434, 0.312, 0.851),
    (26, -10.174, 0.151, 1.574),
    (42, -9.511, 0.548, 1.612),
    (56, -9.143, 0.768, 2.271),
    (69, -9.197, 0.849, 1.962),
    (78, -9.427, 0.524, 2.119),
    (92, -10.174, 0.139, 2.289),
    (98, -10.801, -0.026, 2.573),
    (110, -11.765, -0.15, 3.529),
    (124, -12.672, -0.031, 4.655),
)
lr = Track(
    (-12, -0.26, 0.376, 0.097),
    (8, -0.281, 0.61, 0.213),
    (28, -0.216, 0.413, 0.143),
    (42, -0.231, 0.914, 0.263),
    (61, -0.377, 0.181, 0.141),
    (73, -0.177, -0.216, 0.068),
    (86, -0.123, -0.939, 0.017),
    (99, 0.073, -0.851, 0.096),
    (113, 0.062, -0.677, -0.051),
    (122, 0.023, -0.351, 0.014),
)
phase = Track(
    (1, 0.164),
    (14, 0.729),
    (27, 1.068),
    (42, 1.349),
    (52, 1.804),
    (69, 2.267),
    (81, 2.686),
    (93, 3.169),
    (105, 3.94),
    (120, 4.43),
)


def hue(f, n):
    return (
        0.222
        + 0.823 * step(f, 3, 43)
        + 0.132 * sin(0.231 * f)
        + 0.437 * lumen(f - 67.0, 0.0, 1.0, 0.047)
    )


first_arc = ll


def ll(f):
    return first_arc(f) - V((0.874, 0.0, 0.739)) * env(f, 1, 21, 85, 111)


swim(ll, lr, phase, hue, 0.589)
for f in frames():
    up = step(f, 4, 37)
    ret = step(f, 91, 116)
    bc = centre + V(
        (0.003 + 0.097 * up - 0.165 * ret, 0.131 * up, 0.46 + 0.088 * up + 0.025 * sin(f * 0.149))
    )
    br = (
        0.119 - 0.165 * up + 0.094 * ret,
        0.019 - 0.055 * up + 0.078 * ret,
        2.753 - 0.211 * up + 0.294 * ret,
    )
    hl = bc + V(
        (
            0.022 + 0.032 * up,
            0.073 + 0.037 * up - 0.126 * ret,
            1.344 + 0.055 * up + 0.032 * sin(0.153 * f) + 0.093 * ret,
        )
    )
    hr = (
        0.077 - 0.286 * step(f, 3, 30) - 0.117 * ret,
        0.154 * sin(f * 0.041 - 0.831),
        2.256 + 0.583 * step(f, 9, 53) - 0.617 * step(f, 75, 103) + 0.264 * ret,
    )
    pose(f, hl, hr, body=(origin, None), chest=(bc, br))
    cm = chestM(bc, br)
    boots_station(legs, f, cm, centre, yaw, -1.681, 0.588, 0.171)
    for j, h in arms.items():
        rt = 0.364 * step(f, 17, 42) + 0.079 * sin(0.117 * f + j)
        restlimb(
            h,
            f,
            cm,
            br[2] + 0.011 * j,
            height=-0.311 + 0.849 * rt + 0.243 * ret,
            forward=0.117 + 0.681 * rt,
            open=0.666 - 0.376 * up + 0.063 * sin(f * 0.133 + j),
        )
    change_lamp(f, 0.0)
    t = step(f, -27, 157)
    pos = (1.78 - 3.36 * t, -39.177 - 5.218 * t, 5.427 + 2.467 * t)
    aim = (-1.041 + 1.761 * t, 0.0, 6.008 + 1.416 * t)
    camera(
        f,
        pos,
        aim,
        31.243 - 0.912 * t,
        focus=41.833 + 2.55 * t,
        stop=0.37 + 0.113 * t,
        roll=-0.021 + 0.032 * t,
    )
for o in [*legs.values(), *arms.values()]:
    o.finish()
package_ocean()
src("macro")
src("luzes")
src("agua")
src("fundo")
src("alga")
src("escarpa")
src("colonia")
src("corrente")
crystal_glass()
wire_metal()
snapped()
tie_rig(B, energy=0.014)
remove_bubbles()
reefclear()
hide(get("Suspensão"))
sky = background(
    (0.0, -42.0, 6.864),
    (0.0, 0.0, 6.864),
    27.834,
    sx=0.781,
    sy=1.19,
    brightness=0.419,
    zoom=0.814,
    distance=145.0,
)
for f in frames(4):
    socket(sky, 0.031 + 0.361 * tide(f), f)
stone = basalt()
rng = random.Random(526)
ledge(
    "Varanda   /   paredão",
    (-19.717, -1.648, -10.355),
    (8.825, 6.811, 8.318),
    stone,
    63,
    resolution=111,
    scale=0.148,
    angle=0.13,
)
ledge(
    "Varanda   /   laje",
    (-16.321, 1.259, -4.854),
    (5.414, 3.61, 2.727),
    stone,
    413,
    resolution=102,
    scale=0.137,
    angle=0.522,
)
ledge(
    "Varanda   /   borda",
    (-15.231, -0.161, -3.156),
    (4.162, 2.904, 1.367),
    stone,
    259,
    resolution=94,
    scale=0.074,
    angle=0.261,
)
for i in range(37):
    x = rng.uniform(-23.0, -11.381)
    y = rng.uniform(-3.12, 2.18)
    r = rng.uniform(0.223, 0.971)
    z = -2.313 + rng.uniform(-0.345, 0.176)
    if x > -15 and y >= -1.46:
        r = 0.57
        z = -2.169
    ledge(
        "Varanda   /   sedimentos",
        (x, y, z),
        (1.132 * r, r, 0.77 * r),
        stone,
        i + 1,
        resolution=26,
        angle=2.487 * i,
    )
for j in range(8):
    x = -21.211 + 1.025 * j
    z = -1.721 - 0.0213 * j
    fans((x, -1.35 + 0.174 * sin(2.3 * x), z), 0.236, 1.331 - 0.108 * j, 29 + j, 0.045, 1)
rock_garden((-23.48, -8.31, -2.996), (1.421, 1.452, 1.246), 0.233, False)
rock_garden((-25.31, -11.15, -3.248), (1.821, 1.649, 1.377), 0.104, False)
for side in [-1, 1]:
    for j in range(21):
        W = rng.uniform(2.67, 6.436)
        H = rng.uniform(5.63, 13.957)
        y = -3.741 + j * 2.123 + rng.uniform(-1.2, 1.52)
        x = side * (19.2 + y * 0.446 + rng.uniform(-3.21, 3.71)) - (
            7.733 * step(y, 15.141, -0.188) if side < 0 else 1.65 * step(y, 15.0, 0.0)
        )
        height = -1.6 - 0.191 * y + rng.uniform(-4.63, 3.941)
        ledge(
            "Abismo   /   fenda",
            (x, y, height - H),
            (W, W * 1.327, H),
            stone,
            342 + side * j,
            resolution=44,
            angle=0.991 * j,
        )
        if j % 3 == 0:
            grove((x, y, height - 4.112), (1.04, 0.79, 0.61), 2, 0.16 * j, side)
for j in range(13):
    x = -24.164 + rng.uniform(-4.291, 1.817)
    h = rng.uniform(18.1, 30.941)
    ribbon(
        "Sarago   /   cortina",
        (x, -0.931, -3.16),
        (x + 3.412 + rng.uniform(-3.0, 4.0), -3.1, h),
        rng.uniform(0.532, 1.311),
        0.68 * j,
        j % 3,
        0.513,
        -0.611,
        nz=68,
        nu=12,
    )
depth_set(40.628, 88.137, 0.983, (0.009, 0.101, 0.149))
elapsed("O abismo")
if "trace" in args:
    src("visao")
lights = []
for n, pt, aim, pw, w, h, co in [
    (
        "Beiral   /   cobre",
        (-10.53, 5.518, 6.786),
        (-13.426, 0.268, 0.066),
        3238.0,
        4.148,
        1.733,
        (0.227, 0.755, 1.0),
    ),
    (
        "Beiral   /   corais",
        (-17.351, -1.319, 5.218),
        (-18.642, -0.286, -1.716),
        578.0,
        7.361,
        0.957,
        (0.175, 0.788, 0.968),
    ),
    (
        "Beiral   /   céu",
        (-0.171, 6.427, 13.75),
        (-14.693, -2.681, -0.218),
        6734.0,
        11.67,
        2.241,
        (0.096, 0.683, 1.0),
    ),
    (
        "Fenda   /   leste",
        (14.471, 16.523, 10.84),
        (25.147, 12.138, -8.996),
        12922.0,
        15.643,
        5.771,
        (0.054, 0.643, 0.968),
    ),
    (
        "Fenda   /   oeste",
        (-19.324, 19.612, 7.166),
        (-24.373, 11.138, -6.317),
        9356.0,
        10.18,
        3.923,
        (0.047, 0.617, 0.984),
    ),
]:
    l = light(n, co, pw, w, pt, aim, sy=h, reflection=False)
    for f in frames(4):
        put(l.data, "energy", (0.073 + 0.966 * tide(f)) * pw, f)
    lights.append(l)
fill_dust(57, (1.566, -3.452, 6.718), (26.131, 20.642, 16.87), 6618, 4.117, 0.968, 2.751)
fill_dust(53, (1.184, 29.144, 7.034), (49.22, 12.307, 26.91), 16617, 6.368, 1.326, 2.41)
aureole(
    "Mar   /   turquesa",
    (0.041, 0.56, 1.0),
    (40.871, 15.74, 24.66),
    5.582,
    None,
    (-15.242, 29.81, 0.398),
    lambda f: 0.022 + 0.082 * tide(f),
)
aureole(
    "Mar   /   horizonte",
    (0.016, 0.421, 1.0),
    (61.323, 32.271, 52.181),
    5.383,
    None,
    (22.713, 52.621, 15.187),
    lambda f: 0.017 + 0.076 * tide(f),
)
aureole(
    "Lume   /   encontro",
    (0.116, 0.556, 1.0),
    2.361,
    6.231,
    lume,
    (0, 0, 0.043),
    lambda f: 0.13 + 0.224 * tide(f) + 0.481 * voice(f),
)
arc = light(
    "Bento   /   noite",
    (0.205, 0.718, 1.0),
    462.0,
    3.551,
    (-12.371, 3.791, 2.556),
    (-13.137, 0.0, 1.151),
    sy=0.729,
)
arc.light_linking.receiver_collection = bpy.data.collections.get("Luz   /   oficina submarina")
for f in frames(4):
    put(arc.data, "energy", 479.0 * tide(f) + 11.0, f)
for j in range(8):
    x = -22.947 + 0.931 * j
    z = -2.617 + 0.249 * cos(1.534 * j)
    fans((x, -3.592, z), 0.589, 1.618 - 0.061 * j, 246 + j, 0.174, 1)
corals = light(
    "Fenda   /   corais",
    (0.149, 0.641, 0.919),
    1183.0,
    5.118,
    (-15.278, -0.972, 4.476),
    (-20.031, -3.218, -2.677),
    sy=2.481,
    reflection=False,
)
corals.light_linking.receiver_collection = SET
for f in frames(5):
    put(corals.data, "energy", 1791.0 * tide(f) + 39.0, f)
for j in range(4):
    ray_column(
        "Mar   /   claridade",
        (-22.824 + j * 8.194, 19.724, -10.471),
        (22.61 + 2.451 * j, 31.418, 25.196),
        [2.72, 12.781, 5.417, 2.831][j],
        2.748,
        (0.073, 0.651, 0.931),
        lambda f: (0.017 + 0.156 * tide(f)),
        j * 0.39,
        3.476,
    )
leading = giant_group()
elapsed("As guias")
if (HERE / "esteira.py").exists():
    src("esteira")
    night_river()
    src("profundezas")
    continental()
    plankton_star()
    coat(317, leading[0])
    elapsed("Névoas e fotóforos")
s.cycles.samples = 48
s.cycles.transparent_max_bounces = 87
s.cycles.min_transparent_bounces = 27
finish(64)
render_list()
