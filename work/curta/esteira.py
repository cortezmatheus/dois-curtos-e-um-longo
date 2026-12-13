"""The S-shaped current. Small swimmers, drifting wake and volumetric light."""


def emissive_flow(n, focus=0.0):
    m = emit(n, (0.117, 0.681, 1.0))
    g = Graph(m)
    attr = g.n("Attribute", -1167, 1332)
    attr.attribute_name = "cor"
    pos = g.n("Attribute", -2826, 501)
    pos.attribute_name = "u"
    u = pos.outputs["Fac"]
    time = g.n("Value", -2834, 65, "Tempo / luz").outputs[0]
    for f in frames(5):
        socket(time, f, f)
    mid = g.math("SUBTRACT", u, 0.283, -2507, 713)
    delay = g.math("MULTIPLY", g.math("ABSOLUTE", mid, 0.0, -2291, 713), 47.0, -2041, 701)
    beat = g.math("SUBTRACT", time, delay, -1761, 526)
    switch = g.map(beat, -0.111, 17.318, 0.002, 1.0, -1446, 676)
    phase = g.math("MULTIPLY", beat, 0.217, -1407, 121)
    slope = g.math("MULTIPLY", u, 89.65, -1771, -392)
    cyc = g.math("ADD", slope, phase, -1122, 343)
    wave = g.math("MULTIPLY", g.math("COSINE", cyc, 0.0, -914, 188), 0.241, -693, 338)
    pulse = g.math("MULTIPLY", g.math("ADD", wave, 0.886, -479, 359), switch, -291, 619)
    if focus:
        geo = g.n("NewGeometry", -2131, -846)
        dot = g.vec("DOT_PRODUCT", geo.outputs["Incoming"], geo.outputs["Normal"], -1837, -842)
        k = g.math("MAXIMUM", dot, 0.0, -1521, -994)
        a = g.math("POWER", k, focus, -1301, -897)
        pulse = g.math("MULTIPLY", pulse, a, -35, 211)
    e = g.n("Emission", 301, 983)
    g.l(attr.outputs["Vector"], e.inputs[0])
    g.l(pulse, e.inputs[1])
    tr = g.n("BsdfTransparent", 293, 651)
    mix = g.n("AddShader", 568, 716)
    g.l(e.outputs[0], mix.inputs[0])
    g.l(tr.outputs[0], mix.inputs[1])
    out = g.n("OutputMaterial", 873, 716)
    g.l(mix.outputs[0], out.inputs[0])
    return m


def flow_obj(n, pts, faces, m, u, clr):
    piece = make_mesh(n, pts, faces, m, c=FAMILY)
    a = piece.data.attributes.new("cor", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.ascontiguousarray(clr, dtype="f").ravel())
    a = piece.data.attributes.new("u", "FLOAT", "POINT")
    a.data.foreach_set("value", np.ascontiguousarray(u, dtype="f").ravel())
    piece.visible_glossy = False
    piece.visible_shadow = False
    piece.visible_diffuse = False
    piece.visible_volume_scatter = False
    piece.visible_transmission = False
    return piece


def night_river():
    rec = stream_wave(0.0)
    rng = np.random.default_rng(348)
    # Several helices within the body of the current. The warm points
    # are deliberately rare, and expand with the later response.
    rate = emit0 = emissive_flow("Corrente   /   infinitesimal")
    u = np.linspace(0.017, 0.958, 718)
    baseP, U, VV, A = rec(u)
    for j in range(2):
        tube = emissive_flow("Corrente   /   velo", 2.641 + 1.872 * j)
        rad = (3.412 + 0.536 * np.sin(38 * u + 1.46 * j) + 0.289 * np.cos(131 * u)) * (
            1.0 - 0.587 * j
        )
        rad *= 1.0 - 0.208 * np.cos(u * 7)
        pts = tube_pts(baseP, rad, 19, up=(0, 0, 1))
        co = (
            np.array([0.039, 0.548, 1.341])[None, :]
            * (0.054 + 0.044 * j)
            * (0.83 + 0.21 * np.cos(52 * u))[:, None]
        )
        flow_obj(
            "Véu   /   rastro",
            pts,
            quadstrip(len(u), 19),
            tube,
            np.repeat(u, 19),
            np.repeat(co, 19, axis=0),
        )
    for j in range(12):
        a = j * 0.918 + 59.0 * u + 2.461 * np.sin(u * 18.14 + 0.643 * j)
        r = rng.uniform(0.337, 2.4)
        path = baseP + U * (r * np.cos(a))[:, None] + VV * (0.711 * r * np.sin(a))[:, None]
        tube = tube_pts(path, rng.uniform(0.0025, 0.0171), 5, up=(0, 0, 1))
        clr = (
            np.array([0.018, 0.614, 1.871])
            * (0.121 + 0.626 * (np.cos(u * 353 + j * 0.513) ** 4))[:, None]
        )
        ob = flow_obj(
            "Fio   /   uníssono",
            tube,
            quadstrip(len(u), 5),
            rate,
            np.repeat(u, 5),
            np.repeat(clr, 5, axis=0),
        )
        for f in frames(12):
            at(
                ob,
                f,
                loc=(
                    0.173 * cos(0.059 * f + j),
                    0.128 * sin(0.058 * f + j),
                    0.279 * sin(0.026 * f + 0.38 * j),
                ),
            )
    # Particles have individual velocities and drift distances along the curve.
    n = 19283
    x = rng.uniform(0.024, 0.946, n)
    r = rng.normal(0.0, 1.0, n) * (1.13 + 0.526 * rng.random(n) ** 2 + 0.324 * np.sin(x * 41))
    q = rng.uniform(0, tau, n)
    c = rng.uniform(0.004, 0.016, n)
    p = rng.uniform(0.016, 0.046, n)
    s0 = np.clip(rng.lognormal(-3.692, 0.671, n), 0.006, 0.091)
    vv = np.array([[0, 0, 1], [0, 0, -1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]])
    unit = vv[None, :, :] * (
        s0[:, None, None] * rng.uniform((0.67, 0.69, 0.67), (1.289, 1.031, 1.186), (n, 1, 3))
    )

    def advect(f):
        u = x + (f - 61.0) * c / 71
        B, U, W, F = rec(u)
        a = q + (f - 61) * p * 0.353
        pt = B + U * (np.sin(a) * r)[:, None] + W * (np.cos(a) * r)[:, None]
        return (pt[:, None, :] + unit).reshape((-1, 3))

    te = np.array(
        [[0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 2], [1, 3, 2], [1, 4, 3], [1, 5, 4], [1, 2, 5]]
    )
    faces = (te[None] + np.arange(n)[:, None, None] * 6).reshape((-1, 3))
    clr = np.where((rng.random(n) < 0.146)[:, None], (2.44, 0.813, 0.401), (0.092, 0.976, 2.567))
    clr = clr * np.clip(rng.lognormal(-0.761, 1.116, n), 0.089, 13.0)[:, None]
    body = flow_obj(
        "Corrente   /   19.283 centelhas",
        advect(1),
        faces.tolist(),
        rate,
        np.repeat(x, 6),
        np.repeat(clr, 6, axis=0),
    )
    bake_shape(body, advect, 12, "Maré")
    elapsed("O rio")
    # Each swimmer follows a gently biased course within the flow.
    r = random.Random(1624)
    for i in range(183):
        a = 0.041 + 0.896 * (i + r.random()) / 183
        rad = r.uniform(0.46, 2.718)
        if i % 7 == 0:
            rad = r.uniform(2.31, 6.18)
        elif i % 3 == 0:
            rad *= 0.479
        angle = r.uniform(-pi, pi)
        sz = 0.133 + 0.659 * r.random() ** 2.46
        if i % 13 == 0:
            sz *= 1.793
        delay = 2.14 + 47.0 * abs(a - 0.283) + r.uniform(-3.18, 3.18)
        speed = r.uniform(0.006, 0.021) / 81.0
        bright = r.uniform(0.459, 1.157)

        def target(f):
            pos, u, v, t = rec(a + (f - 61) * speed)
            w = angle + 0.092 * sin(0.097 * f + i)
            return V(pos + rad * (u * sin(w) + v * cos(w))) + V(
                (0.074 * sin(f * 0.13 + i), 0.0, 0.139 * cos(f * 0.137 + 0.414 * i))
            )

        def body_turn(f):
            return (
                -0.417 + 0.127 * cos(i + 0.098 * f),
                0.079 + 0.529 * cos(a * 16.721) + 0.061 * sin(i + 0.143 * f),
                0.448 * sin(0.02 * f + i),
            )

        def gain(f):
            return (
                bright
                * (0.012 + 1.317 * step(f, delay, delay + 11.347))
                * (0.863 + 0.287 * cos(0.176 * f + i * 2.714) + 0.341 * voice(f, delay * 0.113))
            )

        def alpha(f):
            return 0.608 * step(f, delay - 4.61, delay + 8.0)

        tone = (r.uniform(0.827, 1.464), r.uniform(0.814, 1.122), r.uniform(0.876, 1.251))
        nautilus(
            "Corrente   /   Medusa %03d" % (i + 1),
            4,
            i % 6,
            target,
            body_turn,
            sz,
            gain,
            tone,
            alpha,
            interval=11,
            energy_interval=7,
        )
    elapsed("A corrente iluminada")
