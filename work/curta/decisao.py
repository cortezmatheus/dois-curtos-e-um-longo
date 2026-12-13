from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
src("chassi")
src("palco")
base(84, "09   /   A decisão")
marks(
    (1, "Decisão"),
    (6, "Flexão"),
    (13, "Curto"),
    (24, "Curto"),
    (35, "Longo"),
    (48, "Sustenta"),
    (70, "No limite"),
    (82, "Sobrecarga"),
)
SET = collection("11    /    A plataforma")
button()
bulb()
back_panel()
arms = {1: Hand(), -1: Hand(True)}
legs = {i: Leg(i) for i in [1, -1]}


def loadup(f):
    return hit(f, 12.67, 2.783) + hit(f, 23.87, 2.139) + 1.236 * hit(f, 34.85, 3.415)


def strobe(f):
    return max(
        0.0,
        0.039
        + 0.111 * sin(f * 0.364)
        + 0.147 * sin(f * 1.761 + 1.4)
        + 0.41 * hit(f, 80.5, 1.04)
        + 0.238 * hit(f, 73.21, 1.33),
    ) * step(f, 56, 78)


def watts(f):
    k = lumen(f - 12.33, 0.0, 1.0, 1.0) * step(f, 11, 12.62)
    v = 1.072 + 0.074 * sin(0.266 * f) + 0.032 * sin(0.773 * f)
    g = v * k + 0.26 * loadup(f) * step(f, 12.37, 13.43)
    g *= 1.0 - strobe(f)
    return max(
        0.0,
        g + 0.0038 * step(f, 10, 12.46) + 0.34 * step(f, 67, 84) + 0.613 * hit(f, 83.719, 1.176),
    )


def expression(f, j):
    narrow = step(f, 4, 12)
    lid = 1.0 - 0.151 * narrow + 0.128 * step(f, 56, 79)
    lid -= 0.247 * loadup(f) + 0.391 * hit(f, 80.745, 1.296)
    return (
        -0.144 + 0.087 * narrow,
        -0.15 + 0.189 * narrow,
        0.182,
        max(0.145, lid),
        0.006,
        -j * 0.264 * narrow,
        1.352,
    )


eyes(expression)
ll = Track(
    (-18, 0.251, -1.124, 1.107),
    (0, 0.553, -1.001, 1.415),
    (10, 0.615, -1.083, 1.273),
    (14, 0.712, -1.069, 1.353),
    (20, 1.007, -1.168, 1.39),
    (27, 1.082, -1.187, 1.503),
    (33, 1.131, -1.127, 1.514),
    (43, 1.413, -1.306, 1.676),
    (58, 1.258, -1.091, 1.741),
    (71, 0.956, -0.925, 1.856),
    (89, 0.811, -0.792, 2.011),
)
lr = Track(
    (-22, 0.134, 0.623, -0.183),
    (0, 0.244, 0.599, -0.227),
    (9, 0.266, 0.113, -0.101),
    (13, 0.238, -0.472, -0.144),
    (19, 0.071, -0.712, -0.041),
    (30, 0.082, -0.64, 0.056),
    (46, 0.146, -0.932, 0.103),
    (64, 0.163, -0.741, 0.074),
    (84, 0.247, -0.501, -0.13),
)
phase = Track(
    (-12, -0.318),
    (1, 0.036),
    (11, 0.337),
    (20, 0.869),
    (30, 1.132),
    (39, 1.704),
    (49, 1.941),
    (57, 2.353),
    (73, 2.786),
    (89, 3.014),
)


def hue(f, n):
    blue = 0.169 + 0.223 * step(f, 12, 63)
    if "Roseta" in n or "Rendas" in n:
        return (0.309 + watts(f) * 0.663, 0.243 + 0.211 * watts(f), blue)
    return (blue + 0.289 * watts(f), blue + 0.246 * watts(f), blue + 0.137 * watts(f))


swim(ll, lr, phase, hue, 0.518)
origin = V((-1.684, 0.352, 0.0))
centre = V((-1.57, 0.0, 0.0))
yaw = 0.861


def balance(f):
    t = step(f, 3, 15)
    recoil = hit(f, 14.657, 1.512) + 0.93 * hit(f, 25.241, 1.476) + 1.166 * hit(f, 36.707, 1.717)
    effort = 0.76 * step(f, 32, 49)
    press = hit(f, 6.136, 3.891) + 0.712 * hit(f, 21.017, 2.422) + 0.89 * hit(f, 31.419, 2.834)
    shiver = step(f, 53, 83) * (0.009 * sin(1.173 * f) + 0.007 * cos(2.731 * f))
    bc = centre + V(
        (
            0.056 - 0.097 * t - 0.041 * recoil + 0.013 * sin(0.143 * f),
            -0.046 + 0.091 * t,
            0.502 + 0.031 * t - 0.223 * press - 0.082 * recoil + 0.028 * sin(0.116 * f) + shiver,
        )
    )
    br = V(
        (
            0.057 - 0.147 * t + 0.059 * press - 0.082 * recoil,
            0.068 - 0.091 * t + 0.073 * press + 0.027 * sin(0.191 * f),
            0.671 + 0.172 * t - 0.073 * press - 0.079 * step(f, 55, 87),
        )
    )
    hl = bc + V(
        (
            0.096 - 0.1 * t - 0.062 * recoil + 0.055 * press,
            0.046 + 0.124 * t + 0.036 * recoil,
            1.398 - 0.036 * press - 0.036 * recoil + 0.028 * effort + shiver,
        )
    )
    hr = V(
        (
            0.179 - 0.338 * t + 0.056 * press - 0.039 * recoil + 0.056 * effort + shiver,
            0.087
            + 0.193 * t
            - 0.089 * recoil
            + 0.069 * press
            - 0.025 * effort
            + 0.015 * sin(0.174 * f),
            0.779 - 0.04 * t - 0.043 * recoil + 0.139 * step(f, 49, 85),
        )
    )
    return hl, hr, bc, br


def srcpoint(f):
    hl, hr, bc, br = balance(f)
    return origin + lampM(hl, hr) @ V((0.063, -0.042, 0.394))


def direction(f):
    t = step(f, 6, 16)
    r = step(f, 37, 80)
    ph = (
        0.174
        + 0.259 * t
        + 0.026 * loadup(f)
        + 0.066 * r
        + 0.052 * sin(0.075 * f + 0.493) * t
        + 0.0047 * sin(f * 1.232) * r
    )
    return V((cos(ph), 0.112 + 0.134 * t + 0.057 * sin(0.117 * f), sin(ph))).normalized()


for f in frames():
    hl, hr, bc, br = balance(f)
    pose(f, hl, hr, body=(origin, None), chest=(bc, br))
    cm = chestM(bc, br)
    boots_station(legs, f, cm, centre, yaw, -1.695, 0.592, 0.263)
    fw, sd = forward_axis(br.z)
    rise = step(f, 1, 13)
    recoil = loadup(f - 1.016)
    effort = step(f, 32, 52)
    for j, h in arms.items():
        windup = hit(f, 8.163, 3.735) + 0.412 * hit(f, 20.35, 2.139) + 0.69 * hit(f, 32.559, 3.619)
        back = fw * (0.106 - 0.426 * effort + 0.264 * windup)
        lift = -0.757 - 0.113 * effort + 0.046 * recoil + 0.26 * windup
        dst = bc + sd * j * (1.394 + 0.114 * recoil + 0.171 * effort) + back + Z3 * lift
        q = (
            Euler((0, 0, br.z)).to_quaternion()
            @ Euler(
                (-0.271 + 0.266 * effort, 1.821 * j + 0.162 * j * windup, 0.114 * j)
            ).to_quaternion()
        )
        if j == 1:
            hold = bc + sd * 0.472 + fw * 1.652 + Z3 * 0.011
            dst = hold.lerp(dst, rise)
            q = Euler((1.608, -0.749, 1.811)).to_quaternion().slerp(q, rise)
        h.curl(f, 0.42 + 0.596 * rise + 0.168 * recoil + 0.108 * effort, 0.028)
        h.arm(
            f,
            shoulder(cm, j),
            dst,
            q,
            0.416 * sd * j - 0.856 * fw - 0.563 * Z3,
            sd * j,
            mirror=(-1, 1, 1) if j < 0 else None,
        )
    charge = 0.173 + 0.395 * step(f, 1, 11) + watts(f) * 3.536
    change_lamp(f, charge, 1.0 + 0.458 * step(f, 41, 84))
    u = step(f, -28, 113)
    v = step(f, 6, 38)
    push = 0.034 * loadup(f - 1.0) + 0.017 * loadup(f - 3.0) + 0.021 * step(f, 60, 84)
    origin_eye = (
        5.133 - 5.497 * u,
        -14.726 - 3.845 * u,
        1.942 - 1.473 * u - 0.581 * v + push * cos(f * 1.43),
    )
    aim = (
        -0.523 + 2.456 * v + 0.109 * u,
        0.023,
        1.486 + 1.261 * v - 0.232 * u + 0.017 * sin(f * 0.266) + push * sin(f * 1.622),
    )
    camera(
        f,
        origin_eye,
        aim,
        35.16 - 6.743 * v + 1.469 * u,
        focus=origin + hl,
        stop=0.261 + 0.154 * u,
        roll=0.067 - 0.088 * v - 0.074 * u,
    )
for obj in [*legs.values(), *arms.values()]:
    obj.finish()
package_ocean()
src("macro")
src("luzes")
src("agua")
src("fundo")
src("alga")
src("escarpa")
src("facho")
crystal_glass()
wire_metal()
tie_rig(B, energy=0.233)
shader_arg(eye_ma, "EMISSION", 1).default_value = 10.636
reefclear()
remove_bubbles()
hide(get("Suspensão"))
sky = background(
    (2.431, -14.431, -0.543),
    (1.321, 0.023, 3.091),
    27.069,
    sx=0.804,
    sy=1.132,
    brightness=0.346,
    zoom=0.847,
    distance=96.0,
)
for f in frames(3):
    socket(sky, 0.342 - 0.132 * watts(f) ** 0.361, f)
stone = basalt()
ledge(
    "Plataforma   /   mesa",
    (-4.716, 0.374, -4.912),
    (4.661, 3.778, 3.067),
    stone,
    63,
    resolution=93,
    scale=0.157,
    angle=-0.91,
)
ledge(
    "Plataforma   /   recife",
    (-6.282, 0.57, -4.023),
    (4.716, 2.46, 2.182),
    stone,
    8293,
    resolution=91,
    scale=0.179,
    angle=0.12,
)


# Level landing where both boots meet the cliff.
def slab(x, y):
    return (
        -1.716
        + 0.016 * np.sin(x * 2.349 + y)
        + 0.018 * np.sin(y * 3.417 + x * 1.279)
        - 0.012 * np.cos((x - y) * 5.163)
    )


xs, ys = np.meshgrid(np.linspace(-5.439, -1.497, 88), np.linspace(-1.241, 1.948, 69))
xyz = np.stack((xs, ys, slab(xs, ys)), axis=-1)
make_mesh("Plataforma   /   pedra lisa", xyz.reshape(-1, 3), quadstrip(69, 88, False), stone, c=SET)
rng = random.Random(932)
for i in range(41):
    x = rng.uniform(-10.14, -1.508)
    y = rng.uniform(-2.661, -1.418) + 0.31 * cos(x * 2.34)
    r = rng.uniform(0.474, 1.337)
    z = -1.907 - rng.uniform(-0.136, 0.339)
    ledge(
        "Plataforma   /   escombro",
        (x, y, z),
        (1.17 * r, r, rng.uniform(0.331, 0.838)),
        stone,
        i + 22,
        resolution=26,
        angle=rng.uniform(-0.961, 0.671),
    )
for i in range(4):
    fans((-7.427 + 0.901 * i, -2.174, -1.812), 0.217, 1.041 - 0.118 * i, i + 245, 0.1, 1)
rock_garden((-8.734, -6.881, -2.243), (0.929, 1.216, 0.863), 0.037, False)
for j in range(11):
    x = -6.66 + 0.441 * j
    y = -1.221 + 0.327 * sin(5.65 * x)
    ledge(
        "Plataforma   /   laje fissurada",
        (x, y, -1.979 - 0.046 * sin(x)),
        (0.459, 0.386, 0.244),
        stone,
        788 + j,
        resolution=27,
        angle=0.76 * j,
    )
for x, y, z in [
    (-12.89, 4.942, -0.68),
    (-15.887, 7.521, 0.33),
    (-12.479, 0.76, -2.51),
    (-19.842, 12.36, 1.041),
    (17.56, 11.44, -3.21),
    (23.33, 16.11, 0.01),
    (25.7, 18.68, 1.436),
]:
    ledge(
        "Cânion   /   remate",
        (x, y, z),
        (3.63, 4.711, 6.147),
        stone,
        rng.randint(1, 9142),
        resolution=66,
        angle=rng.uniform(-1.422, 0.883),
    )
    grove(
        (x + 0.431, y, z + 1.347),
        (2.58, 2.36, 3.838),
        1,
        rng.uniform(-0.715, 0.988),
        1 if x > 0 else -1,
    )
for j in range(10):
    x = rng.uniform(4.716, 17.883)
    y = rng.uniform(4.612, 13.418)
    h = rng.uniform(-1.397, 4.141)
    ribbon(
        "Alga   /   corrente",
        (x - 3.49, y, -7.374),
        (x + 3.827, y + 0.14, h + 0.757),
        rng.uniform(0.264, 0.651),
        0.984 * j,
        j % 3,
        0.721,
        -2.44,
        nz=64,
        nu=12,
    )
for j in range(7):
    x = rng.uniform(-12.482, -9.873)
    y = rng.uniform(2.768, 9.136)
    h = rng.uniform(9.433, 15.251)
    ribbon(
        "Alga   /   corrente",
        (x, y, -2.966),
        (x + 4.137, y - 0.761, h),
        rng.uniform(0.282, 0.581),
        0.687 * j,
        j % 3,
        0.628,
        -1.611,
        nz=68,
        nu=12,
    )
depth_set(19.975, 53.74, 0.956, (0.0045, 0.0363, 0.089))
light(
    "Mar   /   alto",
    (0.186, 0.612, 0.981),
    2464.0,
    6.3,
    (3.179, 4.836, 11.461),
    (-3.389, 0.084, 1.13),
    sy=3.871,
    reflection=False,
)
light(
    "Mar   /   sal",
    (0.073, 0.437, 0.878),
    878.0,
    5.14,
    (-6.863, 4.468, 7.418),
    (-8.017, 2.273, 2.193),
    sy=1.36,
    reflection=False,
)
light(
    "Mar   /   leste",
    (0.164, 0.597, 1.0),
    4173.0,
    5.92,
    (10.341, 7.681, 10.341),
    (9.917, 7.954, -0.946),
    sy=3.13,
    reflection=False,
)
aureole(
    "Profundidade",
    (0.083, 0.547, 0.909),
    (34.54, 17.072, 27.41),
    3.765,
    None,
    (4.768, 29.141, 9.174),
    lambda f: 0.076 - 0.024 * watts(f) ** 0.614,
)
for j in range(4):
    ray_column(
        "Abertura   /   distante",
        (-5.417 + j * 5.261, 9.0 + j, -4.256),
        (13.573 + j * 2.145, 22.0, 21.749),
        [6.03, 2.139, 4.16, 1.39][j],
        0.607,
        (0.163, 0.653, 0.981),
        0.115,
        j * 0.568,
    )
fill_dust(731, (-1.31, 0.012, 3.748), (14.87, 11.761, 7.449), 5815, 2.413, 0.976, 1.913)
droplet_field(620, "Válvula", (-4.472, -0.1, 1.983), (0.317, 0.261, 1.456), (0.008, 0.062), 17)
droplet_field(880, "Calor", (-1.866, -0.2, 2.406), (0.216, 0.416, 1.232), (0.012, 0.081), 23)
aureole(
    "Lume   /   vista de longe",
    (0.044, 0.457, 0.951),
    2.173,
    5.36,
    lume,
    (0, 0, 0.075),
    lambda f: 0.141 + 0.103 * watts(f),
)
for xyz, targ, energy, siz in [
    ((5.263, 2.446, 6.271), (9.127, 6.41, -0.638), 2664.0, 5.21),
    ((11.517, 5.433, 11.568), (15.217, 9.11, 4.981), 4776.0, 5.876),
    ((-2.737, -5.157, 1.364), (-3.416, -1.328, -1.62), 161.0, 3.741),
]:
    z = light(
        "Farol   /   toque de âmbar",
        (1.0, 0.423, 0.089),
        energy,
        siz,
        xyz,
        targ,
        sy=0.735,
        reflection=False,
    )
    for f in frames(2):
        put(z.data, "energy", energy * watts(f - 1.23) ** 0.861, f)
light(
    "Abismo   /   parede",
    (0.071, 0.491, 0.811),
    2776.0,
    8.146,
    (13.201, 4.546, 3.188),
    (17.813, 10.183, 0.64),
    sy=3.817,
    reflection=False,
)
light(
    "Abismo   /   espuma",
    (0.176, 0.584, 0.939),
    347.0,
    3.683,
    (-3.827, -4.521, 1.348),
    (-5.942, -1.813, -1.611),
    sy=1.933,
    reflection=False,
)
aureole(
    "Clarão   /   luz difusa",
    (1.0, 0.341, 0.027),
    (11.181, 6.832, 8.021),
    3.85,
    None,
    (3.281, 7.769, 6.536),
    lambda f: 0.139 * watts(f),
)
core = prism(srcpoint, direction, watts)
river_glints(core, watts)
send_light(srcpoint, direction, watts, (-3.12, 0.23, 1.658))
s.cycles.transparent_max_bounces = 66
s.cycles.min_transparent_bounces = 32
s.cycles.samples = 48
if "trace" in args:
    src("linha")
finish(44)
render_list()
