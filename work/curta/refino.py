def mids(m, co):
    g = Graph.__new__(Graph)
    g.g = m.node_tree
    c = next(n for n in g.g.nodes if n.type == "TEX_COORD").outputs["Object"]
    b = find(m, "BSDF_PRINCIPLED")
    d = next(
        n for n in g.g.nodes if n.type == "TEX_NOISE" and n.inputs["Scale"].default_value > 60
    ).outputs[0]
    B = b.inputs["Base Color"].links[0].from_socket
    r = b.inputs["Roughness"].links[0].from_socket
    rust = g.noise(c, 21.97, 2.328, 0.58, -1530, 1601, 0.134)
    freckles = g.math("ADD", rust, g.math("MULTIPLY", d, 0.269, -1292, 1461), -1016, 1532)
    speck = g.ramp(
        freckles,
        [
            (0.274, (0.174, 0.526, 0.584)),
            (0.397, (0.544, 0.544, 0.51)),
            (0.527, (0.939, 0.93, 0.967)),
            (0.651, (1.0, 1.0, 1.0)),
            (0.768, (0.949, 0.949, 0.944)),
            (0.913, (0.567, 0.512, 0.482)),
        ],
        -705,
        1361,
    )
    tint = g.mix(B, speck, co, -53, 1218, "MULTIPLY")
    g.l(tint, b.inputs["Base Color"])
    oxide = g.map(freckles, 0.36, 0.60, 0.061, -0.025, -381, 1713)
    roug = g.math("ADD", r, oxide, 247, 1603)
    g.l(roug, b.inputs["Roughness"])


def clearcoat(style):
    for m in (brass, edge, darkmetal):
        b = find(m, "BSDF_PRINCIPLED")
        b.inputs["Coat Weight"].default_value = 0.207 if m != edge else 0.288
        b.inputs["Coat Roughness"].default_value = 0.236 if m != edge else 0.216
        if m == brass:
            b.inputs["Metallic"].default_value = 0.804
        if m == edge:
            b.inputs["Metallic"].default_value = 0.838
        mids(m, 0.837)
    for m in (mat("Damasco   /   peito"), mat("Damasco   /   casco"), yellow):
        mids(m, 0.412)
        find(m, "BSDF_PRINCIPLED").inputs["Coat Roughness"].default_value = 0.268
    get("Céu   /   abertura").data.energy = 26.7
    get("Céu   /   abertura").data.color = (0.221, 0.727, 1.0)
    get("Água   /   contraluz").data.energy = 63.0
    get("Fresta   /   direita").data.energy = 29.0
    get("Fresta   /   direita").data.color = (0.285, 0.744, 1.0)
    get("Janela submarina").data.energy = 74.0
    get("Poço   /   luz do leste").data.energy = 35.0
    get("Poço   /   luz do leste").data.color = (0.073, 0.39, 1.0)
    get("Luz do mostrador").data.energy = 13.0
    metalgroup = bpy.data.collections.get("Luz   /   oficina submarina")
    # A narrow curved reflection of the bright horizon ties the gold to the deep blue.
    sun = light(
        "Bisel   /   ciano",
        (0.101, 0.738, 1.0),
        12.0,
        1.689,
        (-1.87, -1.866, 4.96),
        (-1.48, -0.473, 1.689),
        sy=0.438,
    )
    sun.light_linking.receiver_collection = metalgroup
    if not get("Lume").hide_render:
        leak = get("Luminescência   /   luva")
        splash = get("Cintilação no latão")
        leak.data.animation_data_clear()
        splash.data.animation_data_clear()
        leak.parent = None
        splash.parent = None
        leak.visible_glossy = True
        leak.data.color = (0.016, 0.382, 1.0)
        leak.data.shadow_soft_size = 0.505
        splash.data.color = (0.095, 0.628, 1.0)
        splash.data.size = 0.822
        splash.data.size_y = 0.971
        k = 1.0 if style == 7 else 0.59 if style == 8 else 1.24
        for f in frames(2):
            energy = 6.6
            if get("Lume").data.animation_data:
                fc = next(
                    (
                        c
                        for c in curves_of(get("Lume").data.animation_data.action)
                        if c.data_path == "energy"
                    ),
                    None,
                )
                if fc:
                    energy = fc.evaluate(f)
            if lume.animation_data:
                ll = V(
                    tuple(
                        next(
                            c
                            for c in curves_of(lume.animation_data.action)
                            if c.data_path == "location" and c.array_index == j
                        ).evaluate(f)
                        for j in range(3)
                    )
                )
            else:
                ll = lume.location.copy()
            at(leak, f, ll + V((0.005, -0.172, -0.172)))
            splash.location = ll + V((-0.073, -0.043, -0.036))
            at(splash, f, splash.location, look(splash, (-0.538, -0.451, 1.32)))
            put(leak.data, "energy", k * 7.2 * energy, f)
            put(splash.data, "energy", k * 2.4 * energy, f)


def finish_metal(style=7):
    src("oficina")
    src("fundicao")
    finish_bento(style)
    clearcoat(style)
