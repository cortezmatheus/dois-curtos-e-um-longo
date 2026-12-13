def distant_basalt():
    # A cool, weakly sunlit face, readable beneath the shelves in the foreground.
    m = emit("Paredão   /   ecos", (0.007, 0.057, 0.088))
    g = Graph(m)
    geo = g.n("NewGeometry", -2158, 833)
    p = g.vec("MULTIPLY", geo.outputs["Position"], (0.419, 0.518, 1.237), -1822, 232)
    soft = g.noise(p, 0.611, 4.371, 0.658, -1468, 232, 0.252)
    strat = g.ramp(
        soft,
        [
            (0.243, (0.0013, 0.0096, 0.018)),
            (0.513, (0.0026, 0.0193, 0.031)),
            (0.796, (0.0052, 0.0321, 0.051)),
        ],
        -1127,
        411,
    )
    direct = g.vec("DOT_PRODUCT", geo.outputs["Normal"], (0.357, -0.117, 0.899), -1507, 947)
    intensity = g.map(direct, -0.311, 0.938, 0.548, 1.212, -1134, 891)
    awake = g.n("Value", -923, 634, "A família").outputs[0]
    for f in frames(4):
        socket(awake, 0.154 + 0.791 * tide(f), f)
    power = g.math("MULTIPLY", intensity, awake, -659, 929)
    e = g.n("Emission", -387, 629)
    g.l(strat, e.inputs[0])
    g.l(power, e.inputs[1])
    out = g.n("OutputMaterial", -82, 624)
    g.l(e.outputs[0], out.inputs[0])
    return m


def continental():
    r = random.Random(3704)
    farstone = distant_basalt()
    # Smaller shelves behind the blue chasm step down into the light.
    for sgn in (-1, 1):
        for i in range(21):
            distance = r.uniform(61.8, 87.0)
            x = (i + r.uniform(-0.6, 0.55)) / 21.0
            u = 0.017 + 0.394 * x
            y = 0.623 + 0.362 * x + 0.054 * sin(x * 12.17) + r.uniform(-0.037, 0.037)
            if sgn > 0:
                y += 0.104
                u = 1.0 - u * 0.931
            else:
                u -= 0.017 + 0.097 * x * x
                y += 0.071 + 0.109 * x + 0.019 * sin(27.0 * x)
            size = distance * r.uniform(0.068, 0.127)
            alt = distance * r.uniform(0.075, 0.238)
            pt = field(u, y, distance)
            pos = pt - Z3 * alt
            rough = ledge(
                "Patamar   /   a caminho do fundo",
                pos,
                (size, size * 0.765, alt),
                farstone,
                43 + i * sgn,
                resolution=58,
                angle=r.uniform(-0.43, 0.41),
            )
            if i % 2 == 0:
                for j in range(4):
                    x0 = pt.x + r.uniform(-1.83, 1.16)
                    z0 = pt.z - r.uniform(1.11, 1.731)
                    h = r.uniform(1.141, 3.446)
                    leaf = ribbon(
                        "Algas das fendas",
                        (x0, pt.y, z0),
                        (x0 - 0.344 * sgn, pt.y + 0.23, z0 + h),
                        0.171,
                        r.uniform(0.0, 6.0),
                        j % 3,
                        0.339,
                        sgn * 0.428,
                        nz=26,
                        nu=6,
                    )
                    leaf.data.materials[0] = farstone
    for j in range(6):
        pt = field(1.11 + 0.033 * sin(j), 0.91, 0.787 * 42)
        start = pt + V((r.uniform(-2.276, 1.871), 0.286 * j, 0.817 * j - 7.1))
        tip = field(r.uniform(0.929, 1.071), r.uniform(0.213, 0.631), 31.9)
        ribbon(
            "Erva   /   moldura",
            start,
            tip,
            r.uniform(0.138, 0.483),
            0.873 * j,
            j % 3,
            0.414,
            -0.847,
            nz=41,
            nu=9,
        )
    for i in range(11):
        pos = (-19.921 + 0.78 * i, -1.551 + 0.314 * sin(0.64 * i), -2.578 + 0.524 * sin(0.27 * i))
        fans(pos, 0.113, 1.171 - 0.041 * i, 849 + i, r.uniform(-0.57, 0.419), -1 if i % 2 else 1)
    for i in range(27):
        u = r.uniform(0.025, 0.994)
        h = r.uniform(0.573, 0.936)
        d = r.uniform(49.39, 83.481)
        if 0.166 < u < 0.361 and h < 0.851:
            continue
        if abs(u - 0.746) < 0.091 and h < 0.735:
            continue
        sz = r.uniform(0.129, 0.863)
        ph = i * 1.063
        t0 = field(u, h, d)

        def asc(f):
            return t0 + V(
                (
                    0.016 * f + xoff,
                    0.12 * cos(0.042 * f + ph),
                    0.012 * f + sz * 0.129 * cos(f * 0.26 + ph),
                )
            )

        xoff = 0.718 * cos(ph)

        def wob(f):
            return (-0.193, 0.316 + 0.093 * sin(f * 0.187 + ph), 0.128 * sin(f * 0.061 + ph))

        def brightness(f):
            return 0.493 * tide(f) * (0.791 + 0.327 * sin(ph + 0.174 * f))

        nautilus(
            "Abismo   /   faísca",
            4,
            i % 4,
            asc,
            wob,
            sz,
            brightness,
            (0.846, 0.936, 1.119),
            0.673,
            interval=6,
            energy_interval=6,
        )


def plankton_star():
    # Water specks at a range of distances, from a few centimetres to a hundred metres.
    m = emissive_flow("Plancton   /   a neve")
    rng = np.random.default_rng(164)
    n = 12873
    d = rng.uniform(19, 83, n)
    p = np.stack(
        (rng.uniform(-0.614, 0.624, n) * d, -42.0 + d, 6.864 + rng.uniform(-0.374, 0.394, n) * d),
        axis=-1,
    )
    vv = np.array([[0, 0, 1], [0, 0, -1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]])
    width = np.minimum(rng.lognormal(-4.095, 0.628, n), 0.086) * d / 53
    body = (p[:, None, :] + vv[None, :, :] * width[:, None, None]).reshape((-1, 3))
    te = np.array(
        [[0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 2], [1, 3, 2], [1, 4, 3], [1, 5, 4], [1, 2, 5]]
    )
    tris = (np.arange(n)[:, None, None] * 6 + te[None]).reshape((-1, 3))
    hue = np.where((rng.random(n) < 0.047)[:, None], (1.337, 0.322, 0.144), (0.146, 0.789, 1.21))
    lights = np.repeat(
        hue * np.clip(rng.lognormal(-1.386, 0.991, n), 0.093, 8.51)[:, None], 6, axis=0
    )
    x = np.repeat(rng.uniform(0.011, 0.886, n), 6)
    o = flow_obj("Abismo   /   gotículas siderais", body, tris.tolist(), m, x, lights)
    phase = rng.uniform(0, 2 * pi, n)
    flow = np.repeat(rng.normal((0.437, 0.014, 0.669), (0.381, 0.131, 0.311), (n, 3)), 6, axis=0)

    def particles(f):
        a = phase + 0.061 * f
        change = np.stack(
            (0.091 * np.cos(a), 0.081 * np.sin(a), 0.041 * np.sin(1.563 * a)), axis=-1
        )
        return body + np.repeat(change, 6, axis=0) + flow * (f / 120.0)

    bake_shape(o, particles, 12, "Poeira")
    for j in range(6):
        lo = V((-20.67 + j * 9.64, -1.156 + 2.894 * j, -9.24))
        up = V((12.877 + j * 3.681, 8.611 + 1.176 * j, 32.161))
        ray_column(
            "Beiral   /   penetração",
            lo,
            up,
            [3.164, 1.247, 6.947, 3.117, 0.885, 1.955][j],
            2.417,
            (0.038, 0.514, 0.891),
            lambda f: tide(f) * 0.111,
            7.834 * j,
            5.681,
        )


def coat(seed, leader):
    """Sparkling corpuscles along the main bell. Sample the exact animated topology."""
    bell = next(p for p in leader.children if "Umbrela" in p.name)
    K = bell.data.shape_keys
    rng = np.random.default_rng(seed)
    n = 1662
    v = rng.uniform(0.092, 0.994, n)
    ids = np.minimum(np.int32((0.88 * v + 0.12 * np.sqrt(v)) * 99.0), 98) * 385 + rng.integers(
        0, 384, n
    )
    vv = np.array([[0, 0, 1], [0, 0, -1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]])
    r = np.minimum(rng.lognormal(-5.992, 0.584, n), 0.00812)
    beads = vv[None] * r[:, None, None]

    def sample(k):
        p = arr_pts(k.data)[ids] * 1.003
        return (p[:, None, :] + beads).reshape(-1, 3)

    te = np.array(
        [[0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 2], [1, 3, 2], [1, 4, 3], [1, 5, 4], [1, 2, 5]]
    )
    tris = (np.arange(n)[:, None, None] * 6 + te[None]).reshape((-1, 3))
    hue = np.where((rng.random(n) < 0.148)[:, None], (1.233, 0.536, 0.277), (0.237, 1.063, 1.684))
    lights = np.repeat(
        hue * np.clip(rng.lognormal(0.283, 0.974, n), 0.121, 7.41)[:, None], 6, axis=0
    )
    u = np.repeat(rng.uniform(0.532, 0.658, n), 6)
    m = emissive_flow("Véu   /   pontos de luz")
    o = flow_obj("Grã-medusa   /   fotóforos", sample(K.key_blocks[0]), tris.tolist(), m, u, lights)
    o.parent = leader
    o.shape_key_add(name="Repouso")
    for k in list(K.key_blocks)[1:]:
        block = o.shape_key_add(name=k.name, from_mix=False)
        put_pts(block, sample(k))
    bell_cycle(o.data, 0.0, 99.0)
