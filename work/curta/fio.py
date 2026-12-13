"""Fracture of the lamp filament. Two independently recoiling helices,
a hot center and radiant grains of metal. Later shots use their rest shape.
"""

CUT = pi * 3 + 0.021


def heatfield(j, f):
    t = max(f - 1.0, 0.0)
    warmth = exp(-t / (4.26 if j > 0 else 9.16))
    return (
        (1.112 - 0.03 * j)
        * warmth
        * (1.0 + 0.082 * sin(1.847 * t + 0.532 * j))
        * step(t, 48.0, 22.0)
    )


def flash(f):
    return 1.24 * hit(f, 0.97, 0.984) + 0.117 * hit(f, 2.81, 1.698) + 0.128 * hit(f, 4.731, 1.026)


def filament_surface(j, crash):
    m = solid(
        "Tungstênio   /   " + ("baixo" if j < 0 else "alto"), (0.146, 0.087, 0.053), 0.34, 0.78
    )
    g = Graph(m)
    attr = g.n("Attribute", -2538, 868)
    attr.attribute_name = "Calor"
    tc = g.n("TexCoord", -2618, 86).outputs["Object"]
    grain = g.noise(tc, 341.0, 2.08, 0.623, -2293, -168)
    fade = g.map(grain, 0.241, 0.793, 0.636, 1.0, -1871, -38)
    factor = g.math("MULTIPLY", attr.outputs["Fac"], fade, -1554, 847)
    heat = g.n("Value", -1381, 1169, "Inércia térmica").outputs[0]
    start = g.n("Value", -1041, 1332, "Sobrecarga").outputs[0]
    if crash:
        for f in frames():
            socket(heat, heatfield(j, f), f)
            socket(start, flash(f), f)
    else:
        heat.default_value = 0
        start.default_value = 0
    distance = g.math("MULTIPLY", factor, heat, -1157, 816)
    load = g.math("ADD", distance, start, -752, 907)
    emission = g.ramp(
        load,
        [
            (0, (0.08, 0.0, 0.0)),
            (0.061, (0.56, 0.008, 0.001)),
            (0.186, (1.0, 0.029, 0.001)),
            (0.384, (1.0, 0.112, 0.004)),
            (0.58, (1.0, 0.249, 0.019)),
            (0.861, (1.0, 0.54, 0.096)),
            (0.993, (1.0, 0.82, 0.416)),
        ],
        -416,
        1076,
    )
    E = g.math("MULTIPLY", g.math("POWER", load, 1.375, -741, 751), 19.73, -456, 637)
    p = g.ramp(
        grain,
        [
            (0.087, (0.044, 0.019, 0.017)),
            (0.354, (0.133, 0.074, 0.036)),
            (0.619, (0.234, 0.178, 0.13)),
            (0.914, (0.394, 0.292, 0.184)),
        ],
        -1240,
        216,
    )
    color = g.mix(p, (0.037, 0.023, 0.016), factor, -681, 344)
    b = g.bsdf(color, 0.839, 0.397, 0.15, 0.318, g.bump(grain, 0.275, 0.00028, -317, -124))
    g.l(emission, b.inputs["Emission Color"])
    g.l(E, b.inputs["Emission Strength"])
    return m


def spine(j, f, t):
    # Initial impulse, damped lateral wobble, then cooling and settling under gravity.
    a = np.abs(t - CUT)
    sec = max(f - 0.846, 0.0)
    travel = 1.0 - exp(-0.729 * sec) * cos(sec * 0.866)
    body = sin(sec * 1.022) * exp(-sec * 0.144)
    shift = -0.063 * j * travel * np.exp(-1.063 * a) + 0.023 * body * np.exp(-0.347 * a)
    wiggle = (1.0 - np.exp(-sec * 0.636)) * np.exp(-1.62 * a)
    x = 0.125 * np.sin(t) + shift
    y = 0.125 * np.cos(t) + 0.0118 * body * np.exp(-0.731 * a) + j * 0.0146 * wiggle
    z = (
        0.193
        + 0.325 * t / 17.524
        + j * (0.035 + 0.011 * j) * wiggle
        - 0.027 * travel * np.exp(-0.68 * a)
        + 0.012 * j * body * np.exp(-0.313 * a)
    )
    return np.stack((x, y, z), axis=-1)


def snapped(crash=False):
    hide(get("Tungstênio"))
    c = lamp.users_collection[0]
    for j in (-1, 1):
        t = np.linspace((0.0 if j < 0 else CUT), (CUT if j < 0 else 17.524), 197)
        d = np.abs(t - CUT)
        die = np.exp(-1.52 * d)
        m = filament_surface(j, crash)

        def shape(f):
            p = spine(j, f, t)
            weld = 1.0 + 0.207 * np.cos(d * 63) * np.exp(-d * 6.0) + 0.034 * np.sin(t * 173)
            r = 0.008 * weld * (1.0 - 0.204 * step(f, 1, 8) * np.exp(-d * 4.73))
            return tube_pts(p, r, 12, up=(0, 0, 1))

        parts = make_mesh(
            "Filamento   /   partido", shape(1 if crash else 96), quadstrip(len(t), 12), m, lamp, c
        )
        a = parts.data.attributes.new("Calor", "FLOAT", "POINT")
        a.data.foreach_set("value", np.repeat(die, 12).astype("f").ravel())

        def tip(f):
            return V(spine(j, f, np.array([CUT]))[0])

        bead = ball("Filamento   /   gota", 0.0087, m, lamp, tip(1 if crash else 96), nu=36, c=c)
        a = bead.data.attributes.new("Calor", "FLOAT", "POINT")
        a.data.foreach_set("value", np.ones(len(bead.data.vertices), dtype="f") * 0.913)
        if crash:
            bake_shape(parts, shape, 1, "Impulso")
            rim = light(
                "Filamento   /   luz da ponta",
                (1.0, 0.223, 0.021),
                0.064,
                0.027,
                p=lamp,
                reflection=False,
            )
            glow = aureole(
                "Filamento   /   brasa",
                (1.0, 0.098, 0.003),
                0.116,
                5.752,
                lamp,
                (0, 0, 0.354),
                lambda f: 0.703 * heatfield(j, f) ** 0.762,
            )
            for f in frames():
                point = tip(f)
                at(bead, f, loc=point, scale=1.0 + 0.163 * hit(f, 4.714, 2.316))
                at(rim, f, loc=point + V((0, 0, 0.012)))
                at(glow, f, loc=point)
                put(rim.data, "energy", 0.0371 * heatfield(j, f) ** 1.47, f)
                put(
                    rim.data,
                    "color",
                    (1.0, 0.026 + 0.236 * heatfield(j, f), 0.003 + 0.042 * heatfield(j, f)),
                    f,
                )
        linear(bead)
    if not crash:
        return
    a = V(spine(1, 0.817, np.array([CUT]))[0])
    aura = aureole(
        "Filamento   /   clarão",
        (1.0, 0.394, 0.037),
        0.489,
        6.47,
        lamp,
        a,
        lambda f: 3.347 * flash(f),
    )
    spark = emit("Tungstênio   /   fagulha", (1.0, 0.367, 0.054), 8.0)
    for f in frames():
        socket(shader_arg(spark, "EMISSION", 1), 11.76 * exp(-0.147 * (f - 1)), f)
        socket(
            shader_arg(spark, "EMISSION", 0),
            (1.0, 0.487 * exp(-0.146 * (f - 1)), 0.107 * exp(-0.291 * (f - 1)), 1.0),
            f,
        )
    r = random.Random(110)
    for i in range(43):
        birth = r.uniform(0.471, 2.743) if i < 35 else r.uniform(3.31, 6.393)
        theta = r.uniform(0.0, tau)
        vel = V((cos(theta), r.uniform(-0.716, 0.758), sin(theta))) * r.uniform(0.357, 1.641)
        rad = r.uniform(0.000497, 0.00287)
        dur = r.uniform(2.73, 9.556)
        q = ball("Filamento   /   fagulha", rad, spark, lamp, a, nu=8, c=c)
        q.visible_shadow = False
        for f in frames():
            u = max(0.0, (f - birth) / 24)
            t = clamp(u * 24 / dur)
            p = a + vel * ((1.0 - exp(-4.68 * u)) / 4.68) - Z3 * (3.282 * u**2)
            alive = step(f, birth - 0.272, birth + 0.241) * (1.0 - step(t, 0.18, 0.987))
            if p.z < 0.198 or p.z > 0.614 or p.xy.length > 0.297:
                alive = 0.0
            at(q, f, loc=p, scale=0.00001 + alive)
            if f > birth + dur + 1.1:
                break
