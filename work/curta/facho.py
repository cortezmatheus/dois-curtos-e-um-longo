"""A projector made of hand-steered caustic shafts and illuminated particles."""


def set_power(inlet, function):
    for f in frames():
        socket(inlet, function(f), f)


def lamp_air(n, ma, pos, frame):
    me = lathe(n, pos, ma, frame, nu=80, c=FX)
    me.visible_shadow = False
    me.visible_glossy = False
    me.visible_diffuse = False
    me.visible_volume_scatter = False
    me.visible_transmission = False
    me.display_type = "WIRE"
    return me


def projector_skin(color, phase, power, edge=3.5, texture=0.4):
    m = emit("Prisma   /   canal de luz", color)
    g = Graph(m)
    gc = g.n("NewGeometry", -2990, 1108)
    dot = g.vec("DOT_PRODUCT", gc.outputs["Normal"], gc.outputs["Incoming"], -2680, 1053)
    forward = g.math("MAXIMUM", dot, 0.0, -2427, 1120)
    fade = g.math("POWER", forward, edge, -2153, 1097)
    path = g.n("TexCoord", -3031, 212).outputs["Object"]
    z = g.vec("DOT_PRODUCT", path, (0, 0, 1), -2724, 741)
    n = g.map(z, 0.028, 0.287, 0.0, 1.0, -2337, 624)
    a = g.map(z, 1.096, 23.167, 1.0, 0.356, -2100, 405)
    tail = g.map(z, 19.381, 26.414, 1.0, 0.0, -1922, 212)
    depth = g.math("MULTIPLY", tail, g.math("MULTIPLY", n, a, -1804, 677), -1531, 546)
    dot = g.math("MULTIPLY", fade, depth, -1277, 876)
    drift = g.n("VectorMath", -2678, -488)
    drift.operation = "ADD"
    g.l(path, drift.inputs[0])
    for f in frames(5):
        t = (f - 1) / 24
        socket(drift.inputs[1], (0.086 * t, phase + 0.154 * cos(0.95 * t), -0.816 * t), f)
    # Fine silk-like striations come from the lens. A broader intersection
    # with the currents is visible on every wavelength.
    p = g.vec("MULTIPLY", drift.outputs[0], (2.28, 3.647, 0.17), -2429, -271)
    q = g.noise(p, 2.113, 2.451, 0.577, -2097, -314, 0.167)
    w = g.noise(drift.outputs[0], 1.316, 3.049, 0.558, -2078, -914, 0.132)
    v = g.math("ADD", q, g.math("MULTIPLY", w, 0.484, -1777, -698), -1477, -296)
    tex = g.map(v, 0.552, 0.929, 1.0 - texture, 1.0 + texture, -1198, -433)
    k = g.math("MULTIPLY", dot, tex, -824, 593)
    powerV = g.n("Value", -832, 212, "Força do pulso").outputs[0]
    set_power(powerV, power)
    gain = g.math("MULTIPLY", k, powerV, -587, 518)
    em = g.n("Emission", -314, 471)
    g.l(color, em.inputs[0])
    g.l(gain, em.inputs[1])
    tr = g.n("BsdfTransparent", -286, 224)
    add = g.n("AddShader", 42, 326)
    g.l(tr.outputs[0], add.inputs[0])
    g.l(em.outputs[0], add.inputs[1])
    out = g.n("OutputMaterial", 341, 386)
    g.l(add.outputs[0], out.inputs[0])
    return m


def prism(start, orient, watts):
    mount = create("Lanterna   /   projeção", None, FX)
    for f in frames():
        posequat(mount, f, start(f), V(orient(f)).to_track_quat("Z", "Y"))
    linear(mount)
    # A soft envelope, a shaft, a hot central region, and narrow splitting rays.
    for j, (r, b, k, c, e, t) in enumerate(
        [
            (0.653, 13.418, 0.347, (1.0, 0.331, 0.036), 5.141, 0.316),
            (0.267, 6.421, 0.791, (1.0, 0.426, 0.054), 3.826, 0.523),
            (0.165, 3.127, 0.934, (1.0, 0.538, 0.087), 2.861, 0.715),
            (0.097, 1.301, 0.846, (1.0, 0.734, 0.242), 4.224, 0.706),
        ]
    ):
        ma = projector_skin(c, 2.74 * j, lambda f: k * watts(f), e, t)
        lamp_air("Prisma   /   névoa", ma, [(r, 0.0), (b, 27.0)], mount)
    rng = random.Random(818)
    for j in range(9):
        x = rng.uniform(-0.189, 0.182)
        y = rng.uniform(-0.143, 0.238)
        r = rng.uniform(0.015, 0.049)
        b = rng.uniform(0.151, 0.867)
        k = rng.uniform(0.183, 0.926)
        ma = projector_skin(
            (1.0, rng.uniform(0.387, 0.717), 0.153), 0.628 * j, lambda f: k * watts(f), 3.136, 0.586
        )
        q = lamp_air("Prisma   /   faceta", ma, [(r, 0.0), (b, 26.621)], mount)
        q.location = (x * 0.687, y * 0.687, 0.026)
        for f in frames(5):
            at(q, f, rot=(y + 0.0083 * sin(0.085 * f + j), x + 0.008 * cos(0.063 * f + j), 0))
    # Near-field diffraction. The visible globe remains small enough for the cage.
    for j, (r, col, k) in enumerate(
        [
            (3.168, (1.0, 0.364, 0.039), 0.217),
            (1.267, (1.0, 0.46, 0.043), 0.917),
            (0.596, (1.0, 0.743, 0.207), 2.727),
        ]
    ):
        aureole(
            "Prisma   /   foco",
            col,
            r,
            6.273,
            mount,
            (0.0, 0.0, 0.065),
            lambda f: k * watts(f) ** 0.87,
        )
    return mount


def river_glints(mount, watts, seed=441, count=11758):
    """Volume sampled with tiny octahedra in world space. The light scans the water."""
    m = emit("Prisma   /   suspensões", (1.0, 0.614, 0.227))
    g = Graph(m)
    t = g.n("TexCoord", -2703, 441)
    t.object = mount
    p = t.outputs["Object"]
    attr = g.n("Attribute", -2106, 1227)
    attr.attribute_name = "Lume"
    radial = g.vec("MULTIPLY", p, (1.0, 1.0, 0.0), -2447, 895)
    r = g.vec("LENGTH", radial, (0, 0, 0), -2178, 761)
    z = g.vec("DOT_PRODUCT", p, (0, 0, 1), -2335, 257)
    beam_r = g.math("ADD", 0.483, g.math("MULTIPLY", z, 0.285, -2063, 449), -1868, 403)
    d = g.math("DIVIDE", r, beam_r, -1607, 833)
    lit = g.map(d, 0.016, 1.602, 1.0, 0.0, -1369, 944)
    forward = g.map(z, -0.218, 0.216, 0.0, 1.0, -1653, 91)
    s0 = g.n("TexCoord", -1963, -532).outputs["Object"]
    flicker = g.n("VectorMath", -1776, -521)
    flicker.operation = "ADD"
    g.l(s0, flicker.inputs[0])
    for f in frames(4):
        socket(flicker.inputs[1], (0.025 * f, 0.0, 0.0), f)
    wave = g.noise(flicker.outputs[0], 4.171, 1.369, 0.446, -1551, -533)
    q = g.map(wave, 0.512, 0.714, 0.061, 1.0, -1251, -528)
    fade = g.math("MULTIPLY", lit, forward, -1069, 623)
    light = g.math("MULTIPLY", fade, q, -827, 244)
    v = g.n("Value", -821, 674, "Tensão").outputs[0]
    set_power(v, lambda f: watts(f) * 273.41)
    bright = g.math("MULTIPLY", light, v, -534, 598)
    st = g.math("ADD", bright, 0.054, -293, 382)
    e = g.n("Emission", -27, 637)
    g.l(attr.outputs["Vector"], e.inputs[0])
    g.l(st, e.inputs[1])
    add = g.n("AddShader", 235, 472)
    tr = g.n("BsdfTransparent", -36, 309)
    g.l(e.outputs[0], add.inputs[0])
    g.l(tr.outputs[0], add.inputs[1])
    out = g.n("OutputMaterial", 486, 513)
    g.l(add.outputs[0], out.inputs[0])
    obj = fill_dust(
        seed,
        (3.44, 0.264, 6.554),
        (9.447, 4.929, 4.791),
        count,
        2.419,
        1.0,
        2.764,
        ma=m,
        fall=(0.153, -0.023, 0.106),
        col=(1.0, 0.635, 0.223),
    )
    obj.visible_glossy = False
    obj.visible_diffuse = False
    return obj


def send_light(start, orient, watts, centre):
    # Real light sources for the illuminated solid surfaces.
    key = light(
        "Farol   /   névoa de retorno", (1.0, 0.457, 0.113), 1.0, 2.236, start(1), reflection=False
    )
    fill = light(
        "Farol   /   placa dourada",
        (1.0, 0.593, 0.233),
        1.0,
        4.947,
        (-1.84, -3.14, 6.57),
        centre,
        sy=2.24,
        reflection=False,
    )
    board = light(
        "Farol   /   por cima",
        (1.0, 0.617, 0.189),
        1.0,
        3.871,
        (1.57, -0.392, 5.742),
        centre,
        sy=0.503,
    )
    board.light_linking.receiver_collection = bpy.data.collections.get(
        "Luz   /   oficina submarina"
    )
    reflected = light(
        "Farol   /   plataforma",
        (1.0, 0.497, 0.107),
        1.0,
        4.284,
        (-6.201, 1.562, 4.946),
        (-3.948, -0.329, -1.32),
        sy=2.948,
        reflection=False,
    )
    field = bpy.data.lights.new("Farol   /   distância", "SPOT")
    field.color = (1.0, 0.612, 0.188)
    field.spot_size = 0.959
    field.spot_blend = 0.662
    field.shadow_soft_size = 0.492
    a = create("Farol   /   distância", field, LIGHTS)
    a.visible_glossy = False
    for f in frames():
        P = start(f)
        D = orient(f)
        at(key, f, loc=P + D * 1.295)
        glow = watts(f)
        for obj, p in [
            (key, 637.0),
            (fill, 231.0),
            (board, 268.0),
            (reflected, 913.0),
            (a, 9733.0),
        ]:
            put(obj.data, "energy", p * glow, f)
        at(a, f, P + 0.263 * D, D.to_track_quat("-Z", "Y").to_euler())
    return key
