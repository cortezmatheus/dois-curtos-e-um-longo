def anatomy(res, period, phase, seed):
    rg = np.random.default_rng(seed)
    meshes = []
    main = res == 0
    mid = res == 1

    def choose(a, b, c):
        return (a, b, c)[res]

    def rr(lo, hi):
        return rg.uniform(lo, hi, (N, 1, 1)).astype("f")

    def surface(name, fn, mat, uv=None, attr=None):
        m = animate(
            ("A", "B", "C")[res] + "   /   " + name,
            fn,
            mat,
            grid(N, J, K),
            steps,
            period,
            phase,
            uv,
            attr,
        )
        meshes.append(m)

    steps = choose(18, 13, 10)
    N, J, K = 1, choose(100, 60, 39), choose(385, 193, 129)
    v, u = lin(J)[None, :, None], lin(K)[None, None, :]
    a = u * tau

    def bulb(p):
        r, z = wave(a, v, p)
        return radial(a, r, z)

    surface("Umbrela", bulb, bell, np.stack(np.broadcast_arrays(u, v), -1))
    N, J, K = choose(6, 4, 3), choose(721, 385, 225), choose(7, 5, 4)
    vv = np.array([1, 0.995, 0.975, 0.95, 0.89, 0.77], dtype="f")[:N, None, None]
    w = np.array([0.011, 0.005, 0.004, 0.002, 0.003, 0.0017], dtype="f")[:N, None, None]
    a = lin(J)[None, :, None] * tau
    u = lin(K)[None, None, :] * tau

    def border(p):
        r, z = wave(a, vv, p)
        return radial(a, r + w * cos(u), z + w * sin(u))

    pal = color(
        [
            (1.57, 0.54, 0.20),
            (2.43, 1.64, 0.84),
            (0.42, 1.18, 1.63),
            (0.23, 0.52, 0.89),
            (0.25, 0.41, 0.47),
            (0.17, 0.32, 0.46),
        ]
    )[:N, None, None, :]
    val = (0.85 + 0.53 * cos(32 * a + 0.5) ** 6 + 0.4 * cos(128 * a) ** 8) * (1 + u * 0)
    surface("Bordas de luz", border, light, attr=val[..., None] * pal)
    N, J, K = choose(48, 32, 16), choose(68, 34, 23), choose(6, 4, 3)
    v, u = lin(J)[None, :, None], lin(K)[None, None, :] * tau
    aa = (np.arange(N, dtype="f")[:, None, None] + 0.5) * tau / N
    w = rr(0.0011, 0.0037) * (1 + 0.65 * cos(aa * 8) ** 6)

    def canals(p):
        ang = aa + 0.028 * sin(v * 8 + aa * 3) + 0.009 * sin(v * 22 + aa * 2 + p)
        r, z = wave(ang, 0.05 + 0.91 * v, p)
        return radial(
            ang + w * cos(u) / (r + 0.001), r * 0.987 + w * sin(u), z - 0.018 + w * sin(u) * 0.3
        )

    val = (1 + u * 0) * (0.14 + 0.55 * v + 0.06 * sin(v * 58)) * (0.41 + 1.76 * cos(aa * 4) ** 8)
    surface("Meridianos", canals, light, attr=val[..., None] * color((0.39, 0.53, 0.58)))
    # Curled gonads and folded oral lobes visible through the clear bell.
    N, J, K = 8, choose(125, 69, 43), choose(21, 11, 7)
    t = lin(J)[None, :, None] * tau
    u = lin(K)[None, None, :] * tau
    aa = np.arange(N, dtype="f")[:, None, None] * tau / N

    def stomach(p):
        b = pulse(p - 0.29)
        rad = 0.44 + 0.223 * cos(t)
        ang = aa + 0.255 * sin(t) + 0.03 * sin(6 * t)
        w = (0.078 + 0.017 * sin(13 * t + 2 * u + p) + 0.014 * cos(9 * t - 3 * u)) * (
            1 - 0.22 * cos(t)
        )
        r = (rad + cos(u) * w * cos(t)) * (1 - 0.137 * b)
        ang = ang + cos(u) * w * sin(t) / (rad + 0.01)
        z = 0.41 - 0.19 * cos(t) + 0.053 * sin(3 * t + aa) + w * sin(u) + 0.125 * b
        return radial(ang, r, z)

    val = (
        0.23 + 0.59 * sin(1.5 * u + 0.26 * cos(t * 12)) ** 4 + 0.27 * cos(13 * t + 2 * u) ** 8
    ) * (1.0 + 0.35 * cos(4 * aa))
    surface("Roseta", stomach, organ, attr=val[..., None] * color((1.44, 0.184, 0.017)))
    N, J, K = choose(16, 12, 8), choose(175, 108, 60), choose(26, 14, 9)
    v, u = lin(J)[None, :, None], lin(K)[None, None, :] * 2 - 1
    aa = np.arange(N, dtype="f")[:, None, None] * tau / N + 0.17
    outer = np.arange(N)[:, None, None] >= N // 2
    leng = rr(1.79, 3.11) * np.where(outer, 0.64, 1.0)
    delay = rr(0, tau)
    curly = rr(0.7, 1.42)

    def current(d, p):
        return (
            -0.17 * d * sin(0.86 * d + 0.9) + 0.135 * d * sin(1.64 * d - 1.0 * p + 0.18),
            0.13 * d * sin(d * 1.87 - p + 0.3),
        )

    def silk(p):
        d = v * leng
        b = pulse(p - 0.56 - d * 1.8)
        x, y = current(d, p)
        drift = delay + d * 3.31 - p
        twist = aa + 0.45 * sin(0.96 * d - 1.0 * p + delay) + 0.52 * d * curly
        rot = (
            twist + d * 3.42 * curly + 0.32 * cos(5 * d - p) + 0.32 * sin(18 * v + delay - 1.0 * p)
        )
        r = (np.where(outer, 0.325, 0.157) + 0.07 * sin(d * 4.9 + delay - p) + 0.094 * v) * (
            1 - 0.2 * b
        )
        w = (
            (np.where(outer, 0.104, 0.149) * (0.73 + 0.31 * sin(10 * v + delay - p)) + 0.025)
            * (0.4 + 0.6 * smooth(v * 6))
            * (1 - v**3) ** 0.62
        )
        edge = np.abs(u) ** 2.35
        fold = sin(v * 130 * curly + u * 3 + 0.6 * sin(v * 43 + delay) + delay - p)
        folds = (
            w
            * edge
            * (
                0.48 * fold
                + 0.24 * cos(278 * v + u * 5 + delay - p)
                + 0.085 * sin(518 * v + u * 9 - p)
            )
        )
        s = w * u * (1 + 0.18 * cos(37 * v + delay - p)) + 0.027 * sin(v * 43 + delay - p)
        return geo3(
            x + r * cos(twist) + s * cos(rot) - folds * sin(rot),
            y + r * sin(twist) + s * sin(rot) + folds * cos(rot),
            0.425 - d + 0.104 * b + 0.075 * sin(d * 5 - p + delay) * v + 0.025 * edge * fold,
        )

    borderfac = np.abs(u) ** 4.2
    pulseval = (
        0.64
        + 0.16 * sin(v * 66 + u * 2 + delay)
        + 0.2 * cos(u * 8 + v * 48 + delay) ** 6
        + 0.07 * cos(156 * v + delay)
    )
    hot = gaussian((v - 0.22) / 0.34) * (0.85 + 0.55 * cos(aa * 2) ** 4)
    val = (1 - v * 0.74) * pulseval * (0.17 + 1.07 * borderfac) + 0.07 * np.abs(u) ** 12
    pal = hot[..., None] * color((1.36, 0.168, 0.032)) + (1 - 0.62 * hot[..., None]) * color(
        (0.04, 0.28, 0.54)
    )
    pal = pal + np.abs(u[..., None]) ** 12 * color((0.25, 0.41, 0.45)) * (0.35 + v[..., None])
    surface("Rendas", silk, flesh, attr=val[..., None] * pal)
    # Fine tendrils are tapered tubes, with a delayed inward contraction.
    N, J, K = choose(96, 54, 36), choose(145, 83, 51), choose(5, 4, 3)
    v, u = lin(J)[None, :, None], lin(K)[None, None, :] * tau
    aa = np.arange(N, dtype="f")[:, None, None] * tau / N + rr(-0.032, 0.032)
    index = np.arange(N)[:, None, None]
    leng = rr(1.05, 3.56)
    leng = np.where(index % 7 == 0, rr(3.63, 4.76), leng)
    leng = np.where(index % 3 == 0, leng * 0.55, leng)
    delay = rr(-pi, pi)
    turn = rr(-0.4, 0.55)
    curl = rr(0.3, 1.14)
    wiggle = rr(0.4, 1.12)
    strands = rr(0.00135, 0.0051) * np.where(index % 7 == 0, 1.34, 1)

    def tendrils(p):
        d = v * leng
        x, y = current(d, p)
        t = aa + d * turn * 0.34
        wavep = p - d * 2.8
        r, z = wave(aa, 1.0, wavep)
        coiling = wiggle * 7.55 * d + delay - p
        r = r * (0.54 + 0.46 * exp(-0.73 * d)) + 0.13 * d * curl + 0.054 * d * cos(wavep + delay)
        s = (
            0.081 * d * sin(coiling * 0.72 + delay)
            + 0.051 * sin(d * 13 + delay - p) * smooth(d * 3) * curl
        )
        s += 0.0097 * curl * sin(59 * d + delay - p) * smooth(d * 3)
        bend = 0.062 * d * sin(3.8 * d + delay - 1.0 * p) + 0.041 * d * cos(5 * d + aa - p)
        width = strands * (1 - 0.82 * v) * (0.9 + 0.28 * cos(89 * v + delay) ** 6)
        return geo3(
            x + r * cos(t) + s * sin(t) + width * cos(u),
            y + r * sin(t) - s * cos(t) + width * sin(u),
            z - d + 0.072 * sin(coiling) * smooth(d * 3) + bend * 0.35,
        )

    hot = (0.33 + 1.03 * gaussian(v / 0.42)) * np.where(index % 3 == 0, 0.14, 0.90)
    pal = hot[..., None] * color((1.17, 0.154, 0.015)) + (1 - 0.68 * hot[..., None]) * color(
        (0.072, 0.407, 0.675)
    )
    val = (1 - 0.65 * v) * rr(0.36, 1.33) * (0.82 + 0.31 * cos(v * 105 + delay) ** 12) * (1 + 0 * u)
    surface("Filamentos", tendrils, thread, attr=val[..., None] * pal)
    N, J, K = choose(256, 128, 64), choose(7, 5, 4), choose(8, 6, 5)
    aa = np.arange(N, dtype="f")[:, None, None] * tau / N
    w = rr(0.0034, 0.012)
    w[np.arange(N) % 4 == 0] *= 1.41
    v, u = lin(J)[None, :, None] * pi, lin(K)[None, None, :] * tau

    def pearl(p):
        r, z = wave(aa, 1.0, p)
        return geo3(
            r * cos(aa) + w * sin(v) * cos(u),
            r * sin(aa) + w * sin(v) * sin(u),
            z - 0.008 + 1.43 * w * cos(v),
        )

    val = (1.0 + cos(8 * aa) ** 6 * 1.55) * rr(0.18, 1.75) * (1 + 0 * u + 0 * v)
    surface("Pontos de luz", pearl, light, attr=val[..., None] * color((1.92, 0.84, 0.41)))
    return meshes
