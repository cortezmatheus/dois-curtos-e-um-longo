def add_vignette():
    # Soft internal reflections that fall away toward the porthole's center.
    tr = visor.node_tree

    def nn(kind, x, y):
        node = tr.nodes.new("ShaderNode" + kind)
        node.location = (x, y)
        return node

    tc = nn("TexCoord", -1650, 0)
    lf = nn("LayerWeight", -1650, 320)
    lf.inputs["Blend"].default_value = 0.52
    l = tr.links.new
    noise = nn("TexNoise", -1420, 18)
    noise.inputs["Scale"].default_value = 147
    noise.inputs["Detail"].default_value = 4
    l(tc.outputs["Object"], noise.inputs["Vector"])
    flecks = nn("ValToRGB", -1170, 8)
    l(noise.outputs[0], flecks.inputs[0])
    a, b = flecks.color_ramp.elements
    a.position = 0.619
    a.color = (0.022, 0.058, 0.087, 1)
    b.position = 0.75
    b.color = (0.254, 0.725, 0.89, 1)
    power = nn("Math", -1060, 379)
    power.operation = "MULTIPLY_ADD"
    power.inputs[1].default_value = 0.313
    power.inputs[2].default_value = 0.081
    l(lf.outputs["Facing"], power.inputs[0])
    bs = find(visor, "BSDF_PRINCIPLED")
    l(flecks.outputs[0], bs.inputs["Emission Color"])
    l(power.outputs[0], bs.inputs["Emission Strength"])
    bs.inputs["Base Color"].default_value = (0.0012, 0.013, 0.018, 1)
    bs.inputs["Roughness"].default_value = 0.46
    # Keep a little blue scattered light on the glass itself.
    n = glass.node_tree
    g = next(a for a in n.nodes if a.type == "BSDF_GLOSSY")
    g.inputs["Roughness"].default_value = 0.058


def water_motion(duration, seed=81):
    rnd = random.Random(seed)
    sea = get("Luz do dia")
    start = sea.location.copy()
    water = mat("Reflexos   /")
    noise = find(water, "TEX_NOISE")
    noise.noise_dimensions = "4D"
    for f in frames(4):
        t = (f - 1) / 24.0
        at(sea, f, start + V((0.641 * sin(0.362 * t), 0, 0.19 * sin(0.42 * t))))
        socket(noise.inputs["W"], 0.175 + 0.285 * t + 0.012 * sin(0.815 * t), f)
    # Individual blades retain their own phase and lag toward the top.
    for i, o in enumerate(list(group("02  •  Lam").objects)):
        vs = arr_pts(o.data.vertices)
        ph = rnd.random() * tau
        g = np.clip((vs[:, 2] - vs[:, 2].min()) / (vs[:, 2].max() - vs[:, 2].min()), 0, 1)
        a = 1.0 if i < 8 else 0.7
        ori = o.shape_key_add(name="Repouso")
        for k in range(4):
            h = o.shape_key_add(name="Correnteza " + str(k + 1), from_mix=False)
            h.slider_min = -1.0
            cycle = (
                vs[:, 2] * (1.165 if k < 2 else 2.848)
                + ph
                + vs[:, 0] * 0.273
                + vs[:, 1] * 0.375
                + (pi / 2) * (k % 2)
            )
            K = 0.21 if k < 2 else 0.049
            mov = K * g**0.95 * (np.sin(cycle))
            axes = np.stack((mov, 0.41 * g * K * np.cos(cycle), 0.108 * mov), axis=1)
            put_pts(h, vs + axes * a)
            for f in frames(5):
                t = (f - 1) / 24.0
                put(h, "value", cos(t * (1.17 if k < 2 else 1.893) + (k % 2) * pi / 2), f)
    # Marine snow follows the water, with foreground and background moving at different speeds.
    dust = get("Suspensão")
    vs = arr_pts(dust.data.vertices)
    centroid = vs.reshape((-1, 6, 3)).mean(1)
    rg = np.random.default_rng(seed)
    dust.shape_key_add(name="Origem")
    ph = rg.uniform(-pi, pi, len(centroid))
    drift = np.stack(
        [
            rg.uniform(0.014, 0.092, len(ph)),
            rg.uniform(-0.052, 0.059, len(ph)),
            rg.uniform(-0.076, 0.044, len(ph)),
        ],
        -1,
    )
    for j in range(3):
        h = dust.shape_key_add(name=["Fluxo", "Deriva", "Suspensão"][j], from_mix=False)
        if j == 0:
            delta = drift * (N / 24.0)
        else:
            a = ph + j * pi / 2
            delta = np.stack(
                (0.049 * np.sin(a), 0.037 * np.cos(a), 0.031 * np.cos(a - 0.3)), axis=-1
            )
        put_pts(h, vs + np.repeat(delta, 6, axis=0))
        h.slider_min = -1.0
        for f in frames(4):
            val = f / N if not j else cos(0.85 * f / 24 - j * pi / 2)
            put(h, "value", val, f)
    for i, o in enumerate([x for x in s.objects if x.name.startswith("Bolha")]):
        pos = o.location.copy()
        p = rnd.uniform(-pi, pi)
        velocity = rnd.uniform(0.175, 0.371) + o.dimensions.x * 3.5
        tstart = rnd.uniform(-0.335, 1.971)
        scatter = rnd.uniform(0.012, 0.057)
        for f in frames(5):
            t = (f - 1) / 24.0 - tstart
            dis = (
                0.077 * t + scatter * sin(4 * t + p),
                scatter * 0.7 * cos(5 * t + p),
                velocity * t + 0.014 * sin(6 * t + p),
            )
            at(
                o,
                f,
                pos + V(dis),
                scale=(1 + 0.032 * sin(13 * t + p), 1, 0.918 + 0.04 * cos(13 * t + p)),
            )


def starlight():
    # Several small emissive points and their accompanying pinprick reflections in the bubbles.
    m = emit("Luz   /   rastro", (0.331, 0.73, 1.0), 1.52)
    r = random.Random(627)
    for j in range(6):
        a = ball("Brilho em suspensão", 1.0, m, nu=9)
        x = r.uniform(-2.9, 3.1)
        y = r.uniform(0.6, 2.9)
        z = r.uniform(0.7, 3.6)
        k = r.uniform(0.002, 0.006)
        phase = r.uniform(0, pi)
        for f in frames(5):
            t = f / 24.0
            at(
                a,
                f,
                (x + 0.093 * t, y + 0.05 * sin(1.089 * t), z + 0.172 * t),
                scale=k * (0.5 + 0.45 * cos(2.178 * t + phase)),
            )


def surface_grade():
    # The barn doors of the fine edge lights keep their reflections out of the glass.
    rim = bpy.data.collections.new("Máscara   /   luz nas ferragens")
    for o in list(s.objects):
        if o.type not in ("MESH", "CURVE"):
            continue
        if o.active_material not in (dark, brass, edge, yellow, darkmetal, mat("Borracha")):
            continue
        rim.objects.link(o)
    for n in ("Recorte da mão", "Água", "Sal", "Dourado"):
        get(n).light_linking.receiver_collection = rim
        get(n).visible_glossy = True
    q = light(
        "Topo da junta",
        (0.675, 0.855, 1.0),
        24.0,
        0.454,
        (0.98, -1.01, 2.437),
        (0.46, -0.37, 0.8),
        sy=0.096,
    )
    q.light_linking.receiver_collection = rim
    q = light(
        "Borda do visor",
        (0.522, 0.795, 1.0),
        57.0,
        1.52,
        (-0.712, -0.937, 4.551),
        (-0.804, -0.843, 2.48),
        sy=0.146,
    )
    q.light_linking.receiver_collection = rim
    get("Dourado").data.energy = 13.4
    get("Cromo").data.energy = 28.0
    get("Rebatimento").data.energy = 17.5
    get("Placa dourada").data.energy = 51.0
    get("Fio de ouro").data.energy = 15.0
    get("Sol filtrado").data.energy = 592.0
    get("Palma").data.energy = 31.0
    get("Reflexo do sol").data.energy = 278.0
    get("Gume").data.energy = 41.0
    # A fine green patina around the pits in the outer enamel.
    pat = yellow.node_tree.nodes.get("Color Ramp.001")
    if pat:
        for col in pat.color_ramp.elements:
            if 0.460 <= col.position < 0.478:
                col.color = (0.042, 0.178, 0.154, 1.0)
            if 0.562 <= col.position <= 0.83:
                c = col.color
                col.color = (c[0] * 0.852, c[1] * 0.919, c[2] * 1.025, 1)
    for n in yellow.node_tree.nodes:
        if n.type == "TEX_NOISE":
            v = n.inputs["Scale"].default_value
            if abs(v - 4.9) < 0.01:
                n.inputs["Roughness"].default_value = 0.728
    light(
        "Lateral   /   safira",
        (0.14, 0.36, 1.0),
        12,
        0.462,
        (-3.45, -0.315, 2.21),
        (-2.33, -0.81, 1.99),
        sy=0.169,
        reflection=False,
    )
    light(
        "Aro   /   rebote",
        (0.953, 0.6, 0.32),
        4.6,
        0.846,
        (-0.48, -1.536, 0.717),
        (-1.047, -0.895, 1.59),
        sy=0.266,
        reflection=False,
    )
    caustic = get("Maré")
    sun = get("Sol filtrado")
    for f in frames(5):
        t = f / 24.0
        put(sun.data, "energy", 550.0 + 39 * sin(0.871 * t + 0.174) + 16 * cos(3.186 * t - 0.84), f)
        put(
            caustic.data,
            "energy",
            272.0 + 32 * cos(2.19 * t - 0.24) + 18 * sin(4.101 * t - 0.17),
            f,
        )
    # A soft blue attenuation on the cool side of the frame.
    tr = s.compositing_node_group
    gl = next(a for a in tr.nodes if a.bl_idname == "CompositorNodeGlare")
    gl.inputs["Threshold"].default_value = 0.755
    gl.inputs["Strength"].default_value = 0.729
    gl.inputs["Size"].default_value = 0.854
    s.view_settings.exposure = -0.471
    add_vignette()


def ocean(duration):
    water_motion(duration)
    starlight()
    surface_grade()
    src("lente")
    refine()
    elapsed("Oceano")
