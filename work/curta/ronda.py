from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("chassi")
src("palco")
src("fundo")
base(96, "01   /   A ronda")
marks(
    (1, "A floresta de laminárias"),
    (16, "Bota direita"),
    (43, "Bota esquerda"),
    (62, "O fio oscila"),
    (70, "Bota direita"),
    (82, "A lanterna falha"),
    (95, "A mão sobe"),
)
offlume()
SET = collection("11    /    Caminho do cabo")
button()
bulb()
back_panel()
legs = {i: Leg(i) for i in [1, -1]}
arms = {1: Hand(), -1: Hand(True)}
yaw = 1.187
fore, side = forward_axis(yaw)
start = V((-6.338, 0.738, 0.0))
stride = 1.241
C = {-2: -37.176, -1: -10.366, 0: 16.312, 1: 42.616, 2: 70.504, 3: 97.432, 4: 124.418, 5: 151.22}


def phase(f):
    i = max(j for j, v in C.items() if v <= f)
    u = (f - C[i]) / (C[i + 1] - C[i])
    return i + u


def step_pos(j):
    i = 1 if j % 2 == 0 else -1
    travel = 2 * stride - 0.136 if j >= 3 else j * stride + (0.271 if j == 1 else 0)
    return start + fore * travel + side * (i * 0.485)


def root(f):
    a = phase(f)
    u = a % 1.0
    # The weight shifts onto the planted leg, just after the heel meets the sand.
    x = (a - 0.513) * stride - 0.052 * sin(tau * a + 0.121)
    y = 0.129 * cos(pi * (a - 0.427))
    z = -0.082 * cos(tau * (a - 0.094)) - 0.031 * hit(u, 0.089, 0.067)
    x = remap(step(a, 2.067, 3.034), x, 2 * stride - 0.07)
    return start + fore * x + side * y + V((0.0, 0.0, z))


def stance(j, f):
    prev = max(k for k in C if C[k] <= f and (1 if k % 2 == 0 else -1) == j)
    t = C[prev]
    nxt = C[prev + 2]
    toe = C[prev + 1] + 0.62
    u = clamp((f - toe) / (nxt - toe))
    # Heel first. Rotate through the toe as it pushes off the floor.
    pos = step_pos(prev).lerp(step_pos(prev + 2), ss(u))
    pos += side * (j * 0.079 * sin(pi * u) ** 2)
    phi = (
        0.318 * hit(u, 0.307, 0.236) * step(u, 0.0, 0.219)
        - 0.163 * hit(u, 0.881, 0.157) * step(u, 1.0, 0.998)
        - 0.14 * hit(f, t, 2.197)
    )
    if not u:
        phi = -0.138 * hit(f, t, 2.197)
    z = relief(pos.x, pos.y) - 0.025 + 0.276 * sin(u * pi) ** 1.743
    z += sin(phi) * (0.576 if phi > 0 else -0.372)
    pos.z = z
    return pos, (phi, -0.041 * j * sin(pi * u), yaw + j * (0.094 + 0.084 * sin(pi * u)))


def shut(f):
    return 0.997 - 0.886 * hit(f, 33.14, 1.6) - 0.893 * hit(f, 81, 1.47)


def glances(f, sg):
    return (
        -0.113 + 0.092 * step(f, 44, 54),
        -0.077 + 0.231 * step(f, 76, 86),
        0.172,
        shut(f + 0.18 * sg),
        0.0,
        0.011,
        1.13,
    )


eyes(glances)
for f in frames():
    a = phase(f)
    mid = root(f)
    body = mid + V((1.57, 0, 0))
    b = cos(pi * (a - 0.062))
    sway = sin(pi * (a - 0.21))
    bc = V((-1.57, 0.0, 0.535))
    br = V(
        (
            0.054 + 0.021 * cos(a * tau),
            -0.073 * sway,
            yaw - 0.107 - 0.151 * b - 0.78 * step(f, 77, 101),
        )
    )
    cm = chestM(bc, br)
    hr = (
        0.04 + 0.048 * cos(tau * (a - 0.238)) - 0.183 * step(f, 74, 88),
        0.059 * sin(pi * (a - 0.24)) + 0.124 * step(f, 78, 94),
        yaw - 0.225 - 0.074 * cos(pi * (a - 0.125)) - 0.65 * step(f, 75, 99),
    )
    hl = (
        V((-1.472, -0.051, 1.924))
        + 0.041 * side * sin(pi * (a - 0.125))
        + 0.034 * fore * cos(pi * (a - 0.034))
    )
    hl.z += 0.026 * cos(tau * (a - 0.044))
    pose(f, hl, hr, body=(body, None), chest=(bc, br))
    for i in (-1, 1):
        foot, angles = stance(i, f)
        legs[i].pose(f, hip(cm, i), foot - body, angles, fore, side)
        hand = arms[i]
        swing = -0.601 * i * cos(pi * (a - 0.136))
        advance = 0.048 + swing
        rise = step(f, 85, 100.5) if i == 1 else 0.0
        af, as0 = forward_axis(yaw - 0.754 * step(f, 78, 99))
        W = bc + as0 * i * (1.314 + 0.062 * abs(swing)) + (advance + 0.456 * rise) * af
        W.z = -0.421 + 0.19 * abs(swing) + 0.067 * (swing > 0) * swing + 1.846 * rise
        W = W.lerp(V((0.217, -0.372, 1.469)), rise * 0.658)
        hand.curl(
            f,
            lambda t, d, k: 0.467
            + 0.098 * sin(pi * (a - 0.285) - 0.278 * k)
            + 0.126 * hit(f, 82, 2.757)
            - 0.131 * rise,
            spread=0.013,
        )
        q = (
            Euler((0, 0, yaw)).to_quaternion()
            @ Euler(
                (-0.391 * swing, i * (1.991 - 0.316 * swing - 1.371 * rise), -0.37 * swing * i)
            ).to_quaternion()
        )
        if i > 0:
            q = q.slerp(Euler((0.24, -0.747, 0.183)).to_quaternion(), rise)
        hand.arm(
            f,
            shoulder(cm, i),
            W,
            q,
            0.265 * as0 * i
            - 0.853 * af
            - (0.323 + 0.42 * swing) * Z3
            + rise * (as0 - 0.667 * Z3 + af),
            as0 * i,
            mirror=(-1.0, 1.0, 1.0) if i < 0 else None,
        )
    out = step(f, 69, 85)
    k = (
        0.955
        + 0.047 * sin(0.361 * f)
        + 0.067 * sin(0.67 * f)
        - 0.621 * hit(f, 61.6, 1.946)
        - 0.817 * hit(f, 73.124, 1.621)
        - 0.903 * out
        + 0.41 * hit(f, 84.8, 1.06)
        - 0.044 * step(f, 86, 92)
    )
    change_lamp(f, max(0.021, k * 1.426))
    u = step(f, -40, 136)
    d = step(f, 52, 111)
    camloc = (-2.399 + 3.411 * u, -25.31 + 6.428 * u, 3.049 - 1.326 * u + 0.121 * sin(0.031 * f))
    aim = (0.53 - 1.711 * u - 0.749 * d, 0.0, 3.657 - 1.971 * u + 0.246 * d)
    camera(
        f,
        camloc,
        aim,
        29.978 + 1.987 * u,
        focus=mid + V((0, 0, 1.87)),
        stop=0.142 + 0.019 * d,
        roll=-0.013 + 0.019 * u,
    )
for ob in list(legs.values()) + list(arms.values()):
    ob.finish()
elapsed("Mecânica   /   quatro apoios")
package_ocean()
src("macro")
src("luzes")
src("alga")
src("agua")
crystal_glass()
wire_metal()
tie_rig(B, energy=0.333)
background(
    (-0.761, -22.36, 2.481),
    (-0.482, 0, 2.66),
    28.777,
    sx=0.287,
    sy=1.037,
    brightness=0.737,
    zoom=0.828,
    flip=False,
    distance=80.0,
)
remove_bubbles()
hide(get("Suspensão"))
dust = fill_dust(147, (-2.2, 0.643, 4.11), (15.289, 12.861, 7.856), 6701, 2.776, 0.621, 0.992)
dust2 = fill_dust(914, (-3.47, -4.801, 2.71), (10.471, 8.67, 5.481), 1706, 1.936, 1.117, 1.027)
droplet_field(
    344, "Bolhas do vale", (-3.84, 3.111, 1.674), (0.196, 0.348, 3.011), (0.015, 0.089), 17
)
droplet_field(
    261, "Frio da manhã", (-9.44, -2.736, 0.617), (0.314, 0.517, 2.739), (0.021, 0.111), 12
)
ground_cover()
gravel()
umbilical()
elapsed("A praia")
reef()
elapsed("O recife")
depth_set(21.28, 42.272, 0.984, (0.0082, 0.071, 0.136))
sun_banks()
openings()
for q in list(s.objects):
    if q.type == "LIGHT" and q.name.startswith(("Vidraça   /", "Oceano   /")):
        q.data.energy *= 0.548
spot(
    "Céu   /   clareira",
    (-7.51, 3.162, 11.419),
    (-2.166, 6.743, -1.461),
    6.912,
    1.042,
    7433,
    (0.334, 0.686, 0.839),
    0.868,
)
light(
    "Beira   /   oeste",
    (0.344, 0.604, 0.806),
    504.0,
    3.163,
    (-6.411, -5.617, 5.711),
    (-10.371, -2.561, 2.458),
    sy=3.425,
    reflection=False,
)
light(
    "Beira   /   leste",
    (0.194, 0.693, 0.957),
    511.0,
    3.46,
    (3.143, -2.159, 6.6),
    (7.673, -2.973, -0.991),
    sy=4.37,
    reflection=False,
)
light(
    "Laminárias   /   brilho",
    (0.186, 0.662, 0.828),
    2367.0,
    6.221,
    (-6.812, 5.137, 12.019),
    (-0.586, 7.414, 4.986),
    sy=4.381,
    reflection=False,
)
light(
    "Céu   /   contraluz do vale",
    (0.262, 0.756, 1.0),
    4887.0,
    8.862,
    (1.768, 19.738, 12.649),
    (-4.681, 6.438, -1.697),
    sy=2.296,
    reflection=False,
)
light(
    "Céu   /   passagem lateral",
    (0.13, 0.582, 0.941),
    1721.0,
    5.61,
    (8.179, 10.415, 6.74),
    (2.664, 2.747, 0.631),
    sy=2.615,
    reflection=False,
)
light(
    "Céu   /   cabo",
    (0.696, 0.793, 0.838),
    318.0,
    3.667,
    (-0.087, -0.718, 2.051),
    (-3.714, -4.193, -1.561),
    sy=0.543,
    reflection=False,
)
light(
    "Colônias   /   visitadas pelo sol",
    (0.655, 0.795, 0.975),
    364.0,
    4.55,
    (6.611, -4.317, 3.431),
    (10.329, -2.276, -1.069),
    sy=0.867,
    reflection=False,
)
arco = light(
    "Filete   /   mar no contorno",
    (0.294, 0.717, 0.963),
    134.0,
    3.392,
    (-3.483, 2.003, 3.178),
    (-1.542, -0.036, 1.194),
    p=B,
    sy=0.628,
)
arco.light_linking.receiver_collection = bpy.data.collections.get("Luz   /   oficina submarina")
light(
    "Céu   /   brilho nas folhas",
    (0.224, 0.669, 0.918),
    2904.0,
    5.736,
    (1.786, 15.871, 11.931),
    (-3.971, 2.927, 2.446),
    sy=1.291,
).light_linking.receiver_collection = SET
ray_column(
    "Sol   /   água profunda",
    (4.638, 9.65, -4.422),
    (-5.92, 11.53, 16.913),
    5.168,
    2.761,
    (0.217, 0.724, 0.892),
    0.348,
    9.11,
    2.718,
)
ray_column(
    "Sol   /   reflexos",
    (-1.49, 8.241, -4.909),
    (-5.367, 12.846, 15.863),
    1.263,
    0.715,
    (0.312, 0.773, 1.0),
    0.212,
    9.563,
    2.36,
)
fill_dust(829, (-3.96, -1.63, 4.261), (9.373, 7.039, 6.527), 1772, 3.57, 2.521, 1.274)
for j, (x, y, h, r, g) in enumerate(
    [
        (-6.1, 4.918, -1.366, 6.42, 0.086),
        (0.716, 3.527, -1.491, 5.338, 0.113),
        (6.48, 9.948, -1.31, 9.26, 0.062),
    ]
):
    aureole(
        "Nuvem de areia",
        (0.277, 0.622, 0.841),
        (r, r * 0.462, r * 0.217),
        3.147,
        None,
        (x, y, h),
        g,
    )
# Lamp diffusion and a warm circle of light on the sand that dies before the cut.
fc = next(
    c for c in curves_of(get("Lanterna").data.animation_data.action) if c.data_path == "energy"
)
aureole(
    "Refração   /   farol",
    (1.0, 0.217, 0.022),
    1.121,
    7.0,
    lamp,
    (0, 0, 0.363),
    lambda f: 0.036 * fc.evaluate(f),
)
bootlight = light(
    "Luz devolvida   /   areia",
    (1.0, 0.428, 0.075),
    3.0,
    1.091,
    (-0.61, -0.402, 0.437),
    p=B,
    reflection=False,
)
for f in frames(3):
    put(bootlight.data, "energy", 3.561 * fc.evaluate(f), f)
s.cycles.samples = 38
if (HERE / "pegadas.py").exists():
    src("pegadas")
    sand_steps()
finish(47)
render_list()
