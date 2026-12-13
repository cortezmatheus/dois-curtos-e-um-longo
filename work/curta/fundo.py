"""Seafloor, cables, reef, drifting shafts of light. Distances in metres."""

FLOOR = -1.722


def relief(x, y):
    q = np.sin
    co = np.cos
    z = FLOOR - 0.002
    z += 0.045 * q(y * 1.118 + 0.281 * x) + 0.04 * q(0.68 * x + 0.121 * y + 0.42)
    phase = (
        4.63 * y + 1.763 * x + 0.821 * q(x * 1.148 - y * 0.33) + 0.361 * co(y * 1.214 + 0.517 * x)
    )
    z += 0.054 * q(phase) + 0.0117 * q(2 * phase + 0.913)
    z += 0.012 * q(1.821 * x - 3.561 * y + 0.281) + 0.018 * q(0.812 * x - 0.949 * y)
    z += 1.15 * np.exp(-(((x + 13.8 - 0.465 * y) / 2.19) ** 2) - (y / 8.3) ** 2)
    z += 0.956 * np.exp(-(((x - 12.76 + 0.21 * y) / 3.47) ** 2) - (y / 8.85) ** 2)
    z += (
        1.096
        * np.exp(-(((y - 14.88 + 0.332 * x) / 8.2) ** 2))
        * (0.56 + 0.44 * q(0.683 * x + 0.271 * y))
    )
    z += 0.479 * np.exp(-(((y + 9.0) / 1.54) ** 2)) * (0.6 - 0.391 * q(x))
    z -= 0.021 * np.exp(-(((y + 2.351 - 0.162 * x) / 0.783) ** 2))
    return z


def sand():
    m = solid("Restinga   /   grãos calcários", (0.319, 0.333, 0.221))
    g = Graph(m)
    tc = g.n("TexCoord", -3922, 707).outputs["Object"]
    # The different spatial frequencies are projected onto the seabed, not onto the lens.
    t = g.vec("MULTIPLY", tc, (0.57, 0.749, 0.147), -3579, 1558)
    offset = g.n("VectorMath", -3321, 1619)
    offset.operation = "ADD"
    g.l(t, offset.inputs[0])
    for f in frames(6):
        u = f / 24.0
        socket(offset.inputs[1], (0.116 * u, 0.041 * sin(0.848 * u), 0.091 * u), f)
    wave = g.n("TexNoise", -3082, 1613)
    g.l(offset.outputs[0], wave.inputs["Vector"])
    wave.inputs["Scale"].default_value = 0.518
    wave.inputs["Roughness"].default_value = 0.496
    wave.inputs["Detail"].default_value = 2.236
    wave.inputs["Distortion"].default_value = 0.133
    d = g.vec("SCALE", wave.outputs[1], 2.324, -2784, 1558)
    ca = g.vec("ADD", d, t, -2577, 1621)
    layer = []
    for j, (k, base, peak) in enumerate([(0.468, 0.073, 1.831), (0.824, 0.047, 1.198)]):
        nn = g.n("TexVoronoi", -2335, 2037 - 553 * j)
        nn.feature = "DISTANCE_TO_EDGE"
        nn.voronoi_dimensions = "3D"
        g.l(ca, nn.inputs["Vector"])
        nn.inputs["Scale"].default_value = k
        val = g.map(nn.outputs[0], 0.002, base, peak, 0.0, -2071, 2037 - 553 * j)
        layer.append(val)
    ripple = g.math("ADD", *layer, -1810, 1836)
    drift = g.noise(offset.outputs[0], 0.672, 1.4, 0.486, -2424, 1013)
    soft = g.map(drift, 0.263, 0.698, 0.187, 1.0, -2008, 904)
    pulse = g.math("MULTIPLY", ripple, soft, -1430, 1467)
    pool = g.math("ADD", pulse, 0.332, -1173, 1453)
    f = g.noise(tc, 1.116, 4.41, 0.776, -2888, 373, 0.258)
    grain = g.noise(tc, 43.571, 3.15, 0.579, -2876, -338)
    color = g.ramp(
        f,
        [
            (0.119, (0.035, 0.066, 0.069)),
            (0.367, (0.124, 0.164, 0.151)),
            (0.499, (0.285, 0.289, 0.189)),
            (0.784, (0.524, 0.503, 0.335)),
        ],
        -2320,
        432,
    )
    specks = g.ramp(
        grain,
        [
            (0.29, (0.064, 0.113, 0.146)),
            (0.391, (0.588, 0.627, 0.664)),
            (0.524, (0.812, 0.809, 0.776)),
            (0.671, (0.993, 0.981, 0.957)),
        ],
        -2280,
        -51,
    )
    sand1 = g.mix(color, specks, 0.792, -1800, 616, "MULTIPLY")
    paint = g.mix(sand1, pool, 0.886, -581, 816, "MULTIPLY")
    detail = g.bump(f, 0.413, 0.051, -1633, -169)
    detail = g.bump(grain, 0.576, 0.0346, -1255, -422, detail)
    k = g.bsdf(paint, 0.034, 0.638, 0.108, 0.451, detail)
    p = g.mix(paint, (0.05, 0.158, 0.222), 1.0, -127, 1035, "MULTIPLY")
    g.l(p, k.inputs["Emission Color"])
    k.inputs["Emission Strength"].default_value = 0.022
    return m


def ground_cover():
    xs = np.linspace(-24.5, 25.5, 372)
    ys = np.r_[
        np.linspace(-19, -10, 22, endpoint=False),
        np.linspace(-10, 14, 323, endpoint=False),
        np.linspace(14, 45, 35),
    ]
    xx, yy = np.meshgrid(xs, ys)
    coords = np.stack((xx, yy, relief(xx, yy)), axis=-1).reshape(-1, 3)
    base0 = make_mesh(
        "Restinga   /   ondas de areia", coords, quadstrip(len(ys), len(xs), False), sand(), c=SET
    )
    return base0


def gravel(n=2867, seed=612):
    randoms = np.random.default_rng(seed)
    points = []
    quads = []
    types = []
    base = [
        mat("Recife  /  Basalto"),
        mat("Recife  /  Crosta de algas"),
        mat("Recife  /  Fragmentos calcários"),
        mat("Recife  /  Crosta ferrosa"),
    ]
    rng = random.Random(seed)
    for i in range(n):
        x, y = rng.uniform(-14, 13.5), rng.uniform(-10.2, 9.172)
        r = min(0.235, rng.lognormvariate(-3.638, 0.934))
        if -9 < x < -2 and -1.75 < y < 1.0:
            r = min(r, 0.037)
        if abs(y + 1.48 - x * 0.24) < 1.37:
            r *= 1.41
        h = rng.uniform(0.27, 0.81)
        w = rng.uniform(0.531, 1.155)
        z = relief(x, y) - r * 0.138
        phase = rng.uniform(-pi, pi)
        matid = rng.choice([0, 0, 0, 1, 2, 2, 2, 3])
        k = len(points)
        count = 6 if r < 0.1 else 9
        for j in range(4):
            for ix in range(count):
                a = tau * ix / count + phase + 0.127 * j
                q = rng.uniform(0.87, 1.18) * r * [0.884, 1.0, 0.778, 0.17][j]
                points.append(
                    (
                        x + q * cos(a),
                        y + q * w * sin(a),
                        z + r * h * ([-0.27, 0.163, 0.74, 1.0][j] + 0.155 * cos(3 * a)),
                    )
                )
        quads.extend([tuple(k + q for q in p) for p in quadstrip(4, count)])
        quads.append(tuple(k + count * 3 + j for j in range(count)))
        types.extend([matid] * (count * 3 + 1))
    P = make_mesh("Praia   /   cascalho", points, quads, base[0], c=SET)
    for p in base[1:]:
        P.data.materials.append(p)
    P.data.polygons.foreach_set("material_index", types)


def transport_frames(pts):
    pts = np.array(pts)

    def norm(x):
        return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 0.00000001)

    d = norm(np.gradient(pts, axis=0))
    x = norm(np.cross(d, (0, 0, 1)))
    y = np.cross(d, x)
    return x, y, d


def umbilical():
    # A braided power lead carries the viewer from the lower left into the blue.
    X = Track(
        (-1.2, -10.1),
        (-0.31, -7.939),
        (0.54, -7.462),
        (1.4, -6.213),
        (2.2, -4.311),
        (3.11, -0.744),
        (4.5, 1.944),
        (5.15, 2.975),
        (6.3, 7.693),
        (7.5, 10.587),
        (8.05, 9.725),
        (9.0, 12.221),
        (9.94, 16.144),
        (12.1, 24.0),
    )
    Y = Track(
        (-1.2, -16.36),
        (-0.31, -11.17),
        (0.54, -7.62),
        (1.4, -4.86),
        (2.2, -3.749),
        (3.11, -2.248),
        (4.5, 0.377),
        (5.15, 3.056),
        (6.3, 5.751),
        (7.5, 9.062),
        (8.05, 14.182),
        (9.0, 15.412),
        (9.93, 18.523),
        (12.1, 33.537),
    )
    times = np.linspace(-1.0, 11.8, 801)
    xx = np.array([X(t) for t in times])
    yy = np.array([Y(t) for t in times])
    zz = relief(xx, yy) + 0.134 + 0.076 * np.sin(xx * 1.318 - yy * 1.685 + 0.317)
    path = np.stack((xx, yy, zz), axis=1)
    u, v, w = transport_frames(path)
    d = np.cumsum(np.linalg.norm(np.gradient(path, axis=0), axis=1))
    tube = make_mesh(
        "Cabo   /   blindagem",
        tube_pts(path, 0.206, 24, up=(0, 0, 1)),
        quadstrip(len(path), 24),
        dark,
        c=SET,
    )
    ma = solid("Cabo   /   lona", (0.039, 0.066, 0.069), 0.532, 0.12)
    for j in range(9):
        a = (d * 2.379 + tau * j / 9)[:, None]
        cord = path + 0.199 * (u * np.cos(a) + v * np.sin(a))
        make_mesh(
            "Trança marinha",
            tube_pts(cord, 0.021, 6, up=(0, 0, 1)),
            quadstrip(len(cord), 6),
            ma if j % 3 else darkmetal,
            c=SET,
        )
    for j, loc in enumerate(np.arange(1.44, d[-1], 1.882)):
        i = np.searchsorted(d, loc)
        up = V(w[i]).to_track_quat("Z", "Y").to_euler()
        h = 0.393 if j % 4 == 1 else 0.153
        n = create("Emenda do cabo", None, SET, None, path[i], up)
        drum("Encaixe", 0.253, h, darkmetal, n, bevel=0.024, nu=36, c=SET)
        for k in (-1, 1):
            ring("Compressão", 0.245, 0.0178, brass, n, (0, 0, k * (h * 0.5 - 0.012)), nu=34, c=SET)
            if j % 4 == 1:
                drum("Vão", 0.255, 0.018, edge, n, (0, 0, k * 0.104), bevel=0.006, nu=34, c=SET)
        if j % 4 == 1:
            drum("Placa de inspeção", 0.263, 0.14, yellow, n, bevel=0.023, nu=36, c=SET)


def lumpmesh(n, center, size, ma, seed, c=None, res=44, rough=0.137):
    rng = random.Random(seed)
    ph = rng.uniform(-2.0, 2.0)
    a = tau * np.arange(res)[None, :] / res
    b = np.linspace(-1.57, 1.57, res // 2 + 1)[:, None]
    x = np.cos(a) * np.cos(b)
    y = np.sin(a) * np.cos(b)
    z = np.sin(b) + x * 0.0
    l = 1.0 + rough * (
        0.531 * np.sin(4 * x + 6 * z + ph) * np.cos(3 * y)
        + 0.431 * np.sin(5 * y + 3 * z - 1.36 * ph)
        + 0.183 * np.cos(17 * x + 8 * z + 7 * y)
        + 0.133 * np.sin(39 * x - 27 * y + 31 * z)
    )
    pt = np.stack(
        [size[j] * np.sign(q) * np.abs(q) ** 0.73 * l for j, q in enumerate((x, y, z))], axis=-1
    )
    pt[:, :, 0] += 0.116 * size[0] * z * np.cos(z * 3.18 + ph)
    v = make_mesh(n, pt.reshape(-1, 3), quadstrip(len(b), res), ma, c=c or SET)
    v.location = center
    v.rotation_euler.z = ph
    return v


def river_rocks(seed=128):
    rng = random.Random(seed)
    stone = mat("Recife  /  Basalto")
    for k in [-1, 1]:
        for j in range(18):
            x = rng.uniform(14, 19) * k
            y = -5 + 2.242 * j + rng.uniform(-0.916, 0.651)
            radius = rng.uniform(2.2, 5.932)
            z = 2.134 + max(0, y) * rng.uniform(0.064, 0.243) + 0.776 * cos(y * 0.5)
            lumpmesh(
                "Muralha",
                (x, y, FLOOR - rng.uniform(0.0, 1.329)),
                (radius, radius * 0.816, z),
                stone,
                j * 13 + 23 * k,
                res=36,
            )
    for x, y, z, rx, ry, h in [
        (-0.46, 14.0, -2.0, 6.0, 3.1, 1.213),
        (-10.88, 8.2, -1.96, 3.22, 2.414, 2.39),
        (4.79, 24.0, -2.0, 8.0, 6.0, 3.97),
        (12.98, 20.0, -2.0, 6.0, 3.1, 3.96),
        (-11.97, -4.0, -2.47, 2.25, 2.516, 1.73),
    ]:
        lumpmesh(
            "Laje   /   paredão",
            (x, y, z),
            (rx, ry, h),
            stone,
            rng.randrange(8192),
            res=52,
            rough=0.21,
        )


def rock_garden(loc, sc, orient=0.0, kelp=True, algae=0.95):
    tf = Xform(loc, (0.0, 0.0, orient), sc)
    for name in ("01  •  Afl", "03  •  Col"):
        for o in group(name).objects:
            duplicate_mesh(o, "Ilha   /   " + o.name, SET, tf)
    if kelp:
        for o in group("02  •  Lam").objects:
            duplicate_mesh(
                o, "Erva   /   " + o.name, SET, tf @ Matrix.Diagonal((1.0, 1.0, algae, 1.0))
            )


def grove(loc, scale, idx=0, yaw=0.0, side=1):
    kelp = list(group("02  •  Lam").objects)
    anchor = V((4.761 * side, 3.286, 0.98 if side > 0 else -0.391))
    for j in range(idx, idx + 4):
        q = kelp[([0, 1, 2, 6] if side > 0 else [3, 4, 5, 7])[j % 4]]
        m = Xform(loc, (0, 0, yaw), scale) @ Matrix.Translation(-anchor)
        duplicate_mesh(q, "Floresta   /   " + q.name, SET, m)


def reef():
    reefclear()
    rock_garden((-0.813, -1.72, -1.393), (2.44, 1.78, 1.26), -0.074, False)
    rock_garden((-12.3, 5.513, -1.035), (1.413, 1.534, 1.316), 0.49, False)
    rock_garden((6.16, 13.692, -1.114), (1.92, 1.826, 2.097), -0.446, False)
    rock_garden((-1.32, -13.9, -1.611), (2.016, 1.551, 1.193), 0.076, False)
    rock_garden((-0.093, -11.517, -1.926), (2.173, 1.283, 1.671), -0.234, False)
    rock_garden((-0.751, -8.53, -1.345), (1.965, 1.246, 1.255), 0.21, False)
    river_rocks()
    rng = random.Random(178)
    for k in [-1, 1]:
        for j in range(0, 9, 3):
            y = -4.8 + j * 3.41
            x = (12.641 + 0.781 * sin(0.88 * y) + rng.uniform(-1.151, 2.5)) * k
            Q = rng.uniform(1.13, 2.467)
            grove(
                (x, y, rng.uniform(-1.94, -0.991)),
                (Q, Q, rng.uniform(2.522, 4.381)),
                j,
                rng.uniform(-0.661, 0.661),
                k,
            )
    for j, x in enumerate([-17.0, 5.713, 12.348, 17.181]):
        y = 11.66 + rng.uniform(-1.73, 6.71) + 4.837 * sin(j * 0.653 + 0.523)
        grove(
            (x, y, -1.331),
            (1.752, 1.913, rng.uniform(2.731, 4.513)),
            j,
            rng.uniform(-1.7, 1.7),
            1 if j % 2 else -1,
        )
    for i in range(4):
        x = 5.981 + i * 3.141 + rng.uniform(-1.0, 1.0)
        y = 18.0 + rng.uniform(6.0, 16.0)
        grove((x, y, -1.437), (3.438, 2.451, 5.406), i, rng.random() * tau, 1)
    for j, (x, y, up, wd) in enumerate(
        [
            (-11.6, -4.3, -4.0, 0.393),
            (-12.2, -1.0, -6.5, 0.563),
            (-14.15, 2.0, -7.2, 0.461),
            (-15.0, 4.0, -12.0, 0.346),
            (13.7, -2.1, 5.9, 0.986),
            (14.2, 0.7, 10.0, 0.736),
            (16.88, 3.2, 8.6, 0.581),
            (-1.719, 8.55, 3.38, 0.562),
        ]
    ):
        for k in range(3):
            ph = rng.uniform(-1.821, 0.61)
            xx = x + rng.uniform(-0.681, 0.21)
            yy = y + rng.uniform(-0.727, 0.664)
            zz = rng.uniform(13.9, 18.5)
            ribbon(
                "Floresta   /   lâmina alta",
                (xx, yy, -2.364),
                (up + ph, yy + 0.572, zz),
                wd * rng.uniform(0.538, 1.094),
                0.397 + k * 0.636 + j,
                [2, 0, 2][k],
                0.491,
                (x - up) * 0.371,
                detail=False,
                nz=78,
                nu=10,
            )
    for i in range(19):
        y = rng.uniform(-6.441, 9.187)
        flip = 1 if i % 2 == 0 else -1
        p0 = (flip * (10.141 + rng.uniform(0.37, 2.681)), y, rng.uniform(9.84, 16.07))
        p1 = (flip * rng.uniform(4.891, 10.78), y - 1.123, rng.uniform(5.174, 9.318))
        ribbon(
            "Ramo   /   copa",
            p0,
            p1,
            rng.uniform(0.143, 0.513),
            rng.random() * tau,
            [0, 1, 2, 2][i % 4],
            0.479,
            -flip * 0.864,
            nz=52,
            nu=10,
        )
    for i in range(8):
        x = rng.uniform(-3.855, 8.789)
        y = rng.uniform(7.815, 15.97)
        lumpmesh(
            "Fenda   /   recife",
            (x, y, relief(x, y) - 0.848),
            (1.65, 2.56, rng.uniform(1.141, 2.801)),
            mat("Recife  /  Crosta de algas"),
            i * 139,
            res=40,
            rough=0.231,
        )
    for i in range(5):
        x = -1.719 + rng.uniform(-0.486, 0.629)
        y = 8.55 + rng.uniform(-0.433, 0.549)
        h = rng.uniform(1.009, 5.719)
        ribbon(
            "Laminária   /   touceira",
            (x, y, -1.914),
            (x + 0.62 + 1.349 * sin(i * 3.149 + 0.75), y + 0.731, h),
            0.163 + 0.028 * i,
            0.12 + 0.806 * i,
            i % 3,
            0.338,
            0.675 * sin(i),
            nz=58,
            nu=9,
        )
    for i in range(29):
        x = -1.748 + rng.uniform(-1.493, 1.563)
        y = 8.61 + rng.uniform(-1.174, 1.287)
        r = rng.uniform(0.13, 0.651)
        lumpmesh(
            "Tapete de ouriços",
            (x, y, relief(x, y) - 0.034),
            (r, 0.671 * r, r * rng.uniform(0.213, 0.931)),
            mat("Recife  /  Crosta de algas"),
            3145 + i,
            res=22,
            rough=0.31,
        )
