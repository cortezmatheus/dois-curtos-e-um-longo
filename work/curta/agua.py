"""Light shafts, depth and attenuation. No camera-facing cards in reflections."""


def tie_rig(pos, scale=1.0, energy=0.42, near_extra=True):
    """Keep the same color and reflections in long shots, compensate for the character's mark."""
    for a in list(s.objects):
        if (
            a.type != "LIGHT"
            or a.hide_render
            or a.name
            in {"Lume", "Lanterna", "Contato", "Cintilação no latão", "Luminescência   /   luva"}
        ):
            continue
        if a.parent:
            continue
        m = a.light_linking.receiver_collection
        if (m and m.name.startswith("Luz   /   oficina")) or (
            near_extra
            and a.name
            in [
                "Sol filtrado",
                "Cromo",
                "Placa dourada",
                "Maré",
                "Reflexo do sol",
                "Rebatimento",
                "Palma",
                "Reação",
            ]
        ):
            a.parent = pos
            if not m or not m.name.startswith("Luz   /   oficina"):
                a.light_linking.receiver_collection = bpy.data.collections.get(
                    "Luz   /   oficina submarina"
                )
            a.data.animation_data_clear()
            a.data.energy *= energy
            if scale != 1:
                a.data.energy *= scale * scale
        else:
            hide(a)


def fog_material(m, near=19.0, far=48.0, color=(0.008, 0.057, 0.108), maxmix=0.914, height=12.0):
    if not m.node_tree:
        return
    g = Graph.__new__(Graph)
    g.g = m.node_tree
    out = find(m, "OUTPUT_MATERIAL")
    if not out.inputs[0].links:
        return
    n = out.inputs[0].links[0].from_socket
    x, y = out.location[:]
    ray = g.n("CameraData", x - 263, y + 1018)
    opacity = g.map(ray.outputs["View Distance"], near, far, 0.0, maxmix, x + 4, y + 897)
    geo = g.n("NewGeometry", x - 221, y + 573)
    h = g.vec("DOT_PRODUCT", geo.outputs["Position"], (0, 0, 1), x + 71, y + 411)
    t = g.map(h, -4.6, height, 0.438, 1.0, x + 291, y + 555)
    e = g.n("Emission", x + 542, y + 247)
    g.l(color, e.inputs[0])
    g.l(t, e.inputs[1])
    mix = g.n("MixShader", x + 782, y + 314)
    g.l(opacity, mix.inputs[0])
    g.l(n, mix.inputs[1])
    g.l(e.outputs[0], mix.inputs[2])
    out.location = (x + 1061, y + 333)
    g.l(mix.outputs[0], out.inputs[0])


def depth_set(d=17.85, end=47.0, strength=0.96, color=(0.009, 0.062, 0.102)):
    for m in list(bpy.data.materials):
        if m.name.startswith(("Recife  /", "Alga   /", "Restinga   /", "Abismo   /")):
            fog_material(m, d, end, color, strength)


def shaft_material(color, seed, edge=2.7):
    m = emit("Coluna   /   água suspensa", color)
    g = Graph(m)
    tc = g.n("TexCoord", -2870, -391)
    pos = tc.outputs["Object"]
    gc = g.n("NewGeometry", -2662, 1022)
    dot = g.vec("DOT_PRODUCT", gc.outputs["Normal"], gc.outputs["Incoming"], -2317, 1003)
    z = g.vec("DOT_PRODUCT", pos, (0, 0, 1), -2463, 409)
    inward = g.math("MAXIMUM", dot, 0.0, -2103, 1094)
    curve = g.math("POWER", inward, edge, -1903, 1178)
    outward = g.math("SUBTRACT", 1.0, gc.outputs["Backfacing"], -1708, 1541)
    a = g.math("MULTIPLY", curve, outward, -1503, 1195)
    # The field is soft at both ends and is disturbed slowly across the ray, not along it.
    fadein = g.map(z, 0, 0.241, 0.0, 1.0, -2170, 611)
    fadeout = g.map(z, 0.764, 1.051, 1.0, 0.0, -1918, 536)
    sky = g.map(z, 0.016, 0.883, 0.135, 0.992, -1964, 152)
    stripe = g.vec("MULTIPLY", pos, (1.821, 0.994, 0.513), -2408, -387)
    drift = g.n("VectorMath", -2158, -314)
    drift.operation = "ADD"
    g.l(stripe, drift.inputs[0])
    for f in frames(8):
        t = f / 24
        socket(drift.inputs[1], (seed + 0.153 * t, 0.061 * sin(t * 1.63 + seed), -0.074 * t), f)
    q = g.noise(drift.outputs[0], 2.716, 2.21, 0.527, -1903, -614, 0.082)
    field = g.map(q, 0.284, 0.722, 0.477, 1.0, -1653, -478)
    c = g.math("MULTIPLY", fadein, fadeout, -1476, 486)
    h = g.math("MULTIPLY", sky, field, -1493, -101)
    c2 = g.math("MULTIPLY", c, h, -1264, 399)
    p = g.math("MULTIPLY", a, c2, -1065, 884)
    power = g.n("Value", -815, 434, "Penetração de luz")
    power.outputs[0].default_value = 1.0
    pow2 = g.math("MULTIPLY", p, power.outputs[0], -543, 683)
    tr = g.n("BsdfTransparent", -176, 97)
    em = g.n("Emission", -143, 393)
    g.l(color, em.inputs[0])
    g.l(pow2, em.inputs[1])
    ad = g.n("AddShader", 73, 237)
    g.l(tr.outputs[0], ad.inputs[0])
    g.l(em.outputs[0], ad.inputs[1])
    out = g.n("OutputMaterial", 379, 231)
    g.l(ad.outputs[0], out.inputs[0])
    return m, power.outputs[0]


def ray_column(n, p1, p2, r0, r1, co, energy, seed, edge=2.75, animated=True):
    m, param = shaft_material(co, seed, edge)
    g = lathe(n, [(r0, 0.0), (r1, 1.0)], m, nu=48, c=FX)
    g.visible_shadow = False
    g.visible_diffuse = False
    g.visible_glossy = False
    g.visible_transmission = False
    g.visible_volume_scatter = False
    g.display_type = "WIRE"
    for f in frames(6 if animated else N + 1):
        a = V(p1(f) if callable(p1) else p1)
        b = V(p2(f) if callable(p2) else p2)
        direction = b - a
        at(g, f, a, direction.to_track_quat("Z", "Y").to_euler(), (1.0, 1.0, direction.length))
        socket(param, energy(f) if callable(energy) else energy, f)
    return g, param


def openings():
    # Thin ribbons of light diverge from a single broken patch of surface.
    rng = random.Random(326)
    for j, (x, y, r, gain) in enumerate(
        [
            (-2.6, 2.375, 4.77, 0.195),
            (-4.88, -1.92, 2.617, 0.126),
            (1.163, -1.141, 2.891, 0.104),
            (-11.94, 3.441, 1.847, 0.083),
            (-6.347, 7.563, 2.563, 0.117),
        ]
    ):
        end = V((-6.773 + (x + 5) * 0.36, y + 3.393, 16.856))
        p = lambda f: V((x + 0.213 * sin(0.423 * f / 24 + j), y, -5.813))
        ray_column(
            "Raio   /   abertura",
            p,
            end,
            r,
            r * 0.396,
            (0.098, 0.58, 0.879),
            lambda f: gain * (1.36 + 0.076 * cos(0.51 * f / 24 + j)),
            j * 0.279,
            3.841,
        )
    for j in range(8):
        x = rng.uniform(-9.474, 2.422)
        y = rng.uniform(-3.691, 5.16)
        r = rng.uniform(0.176, 0.968)
        ph = rng.uniform(0.0, tau)
        top = V((-6.892 + x * 0.33, y + 4.158, rng.uniform(15.7, 19.1)))
        lo = V((x, y, -4.891))
        br = rng.uniform(0.074, 0.169)
        ray_column(
            "Raio   /   agulha",
            lambda f: lo + V((0.166 * sin(0.684 * f / 24 + ph), 0, 0)),
            top,
            r,
            r * 0.472,
            (0.172, 0.658, 0.888),
            lambda f: br * (0.73 + 0.273 * cos(0.94 * f / 24 + ph)),
            ph,
            3.382,
        )
    s.cycles.transparent_max_bounces = 32
    s.cycles.min_transparent_bounces = 18


def spot(n, loc, target, radius, area, pwr, co, falloff=0.639):
    l = bpy.data.lights.new(n, "SPOT")
    a = create(n, l, LIGHTS, loc=loc)
    l.color = co
    l.energy = pwr
    l.shadow_soft_size = area
    a.rotation_euler = look(a, target)
    distance = (V(target) - V(loc)).length
    l.spot_size = 2 * atan2(radius, distance)
    l.spot_blend = falloff
    a.visible_glossy = False
    return a


def sun_banks():
    spot(
        "Vidraça   /   incidência",
        (-8.174, 2.962, 12.552),
        (-3.946, -1.034, FLOOR),
        10.781,
        1.312,
        5930,
        (0.296, 0.747, 0.983),
        0.829,
    )
    spot(
        "Vidraça   /   piscina",
        (-5.533, 5.898, 11.762),
        (0.012, -1.996, FLOOR),
        6.783,
        0.45,
        3487,
        (0.627, 0.892, 1.0),
        0.786,
    )
    spot(
        "Vidraça   /   água",
        (-9.617, 8.471, 14.638),
        (-7.349, 2.271, -1.324),
        5.488,
        0.43,
        9638,
        (0.162, 0.659, 1.0),
        0.636,
    )
    spot(
        "Vidraça   /   âmbar frio",
        (-5.764, 8.315, 8.663),
        (7.85, -5.106, -1.459),
        5.841,
        1.16,
        4836,
        (0.331, 0.729, 0.914),
        0.917,
    )
    light(
        "Oceano   /   topo",
        (0.232, 0.652, 0.903),
        1422.0,
        11.71,
        (-2.197, 6.03, 11.155),
        (-4.491, -0.066, 0.221),
        sy=4.83,
        reflection=False,
    )
    light(
        "Oceano   /   fundo",
        (0.05, 0.473, 0.749),
        1173.0,
        5.0,
        (5.613, 16.183, 6.983),
        (-6.289, 16.358, 0.275),
        sy=3.931,
        reflection=False,
    )
    light(
        "Oceano   /   retorno frio",
        (0.164, 0.349, 0.554),
        248.0,
        9.194,
        (0.812, -7.398, 3.511),
        (-0.432, 1.412, 1.541),
        sy=5.891,
        reflection=False,
    )
    light(
        "Oceano   /   contraluz",
        (0.29, 0.761, 1.0),
        491.0,
        3.1,
        (-5.271, 0.937, 7.948),
        (-5.64, 0, 1.9),
        sy=0.854,
        reflection=False,
    )
    light(
        "Oceano   /   colônias",
        (0.04, 0.445, 0.812),
        709.0,
        6.83,
        (-9.174, 7.117, 4.526),
        (-14.382, 1.15, 0.513),
        sy=5.1,
        reflection=False,
    )
    light(
        "Oceano   /   colônias do leste",
        (0.071, 0.417, 0.586),
        646.0,
        5.393,
        (8.234, 5.829, 4.624),
        (13.668, -0.284, 1.233),
        sy=4.968,
        reflection=False,
    )
