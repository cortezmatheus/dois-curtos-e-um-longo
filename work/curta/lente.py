def repair_suit():
    # The outer shell used to extend behind the gasket and into the inner lens.
    # Trim only the hidden faces under the opening and add a dark seal at its edge.
    import bmesh

    shell = get("Carcaça   /   escafandro")
    bm = bmesh.new()
    bm.from_mesh(shell.data)
    trim = []
    for face in bm.faces:
        p = face.calc_center_median()
        if p.y < -0.59 and p.x * p.x + p.z * p.z < 0.85**2:
            trim.append(face)
    bmesh.ops.delete(bm, geom=trim, context="FACES")
    bm.to_mesh(shell.data)
    bm.free()
    shell.data.update()
    for name in ["Fixador.002", "Fixador.003"]:
        hide(get(name))
    ring(
        "Vedação interna",
        0.744,
        0.019,
        dark,
        port,
        (0, 0, 0.894),
        nu=156,
        c=port.users_collection[0],
    )
    # Broadening the key softens the small hot spots on the painted metal.
    for n, power, width, height in [
        ("Fio de ouro", 7.0, 0.661, 0.431),
        ("Sal", 69.0, 1.10, 0.329),
        ("Borda do visor", 46.0, 1.846, 0.38),
        ("Água", 32, 0.496, 0.25),
        ("Dourado", 10, 0.515, 0.219),
        ("Rebordo", 4, 0.388, 0.141),
    ]:
        if not bpy.data.objects.get(n):
            continue
        q = get(n)
        m = q.data
        m.energy = power
        m.size = width
        if m.shape == "RECTANGLE":
            m.size_y = height
    get("Fio de ouro").visible_glossy = False
    get("Rebordo").visible_glossy = False
    metal_node = find(yellow, "BSDF_PRINCIPLED")
    metal_node.inputs["Coat Roughness"].default_value = 0.273
    metal_node.inputs["Coat Weight"].default_value = 0.136
    # Replace the finite opaque reflector, including its black unlit corners.
    hide(get("Superfície   /   reflexo"))
    get("Luz do dia").visible_glossy = False
    g = find(glass, "BSDF_GLOSSY")
    g.inputs["Roughness"].default_value = 0.047
    find(glass, "FRESNEL").inputs["IOR"].default_value = 1.29
    find(glass, "MATH").inputs[1].default_value = 0.159
    bs = find(visor, "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (0.0017, 0.012, 0.017, 1)
    bs.inputs["Roughness"].default_value = 0.565
    # The jellyfish reflection comes from its 3D geometry. Compensate gently for polarization.
    for k in (
        "01   •   Mesogleia",
        "02   •   Brocado",
        "03   •   Âmbar",
        "04   •   Cílios",
        "05   •   Fotóforos",
    ):
        tree = mat(k).node_tree
        em = find(mat(k), "EMISSION")
        if em.inputs[1].is_linked:
            a = em.inputs[1].links[0].from_node
            if a.type == "MATH":
                a.inputs[1].default_value = 3.01
    elapsed("Recorte da escotilha " + str(len(trim)))


def water_dome(scale=1.0, waves=0.55):
    # A seam-free underwater dome, only for glossy rays. Radiance falls smoothly to the horizon.
    m = emit("Água distante   /   cúpula difusa", (0.1, 0.7, 0.75))
    nt = m.node_tree

    def nn(typ, x, y):
        o = nt.nodes.new("ShaderNode" + typ)
        o.location = (x, y)
        return o

    def link(a, b):
        if hasattr(a, "is_linked"):
            nt.links.new(a, b)
        else:
            b.default_value = a

    def math_op(op, a, b, x, y):
        q = nn("Math", x, y)
        q.operation = op
        link(a, q.inputs[0])
        link(b, q.inputs[1])
        return q.outputs[0]

    def vector(op, a, b, x, y):
        q = nn("VectorMath", x, y)
        q.operation = op
        link(a, q.inputs[0])
        link(b, q.inputs[3 if op == "SCALE" else 1])
        return q.outputs[1] if op == "DOT_PRODUCT" else q.outputs[0]

    def ramp(a, start, end, x, y):
        q = nn("MapRange", x, y)
        q.interpolation_type = "SMOOTHERSTEP"
        link(a, q.inputs[0])
        q.inputs[1].default_value = start
        q.inputs[2].default_value = end
        return q.outputs[0]

    def tex(a, scale, detail, x, y, dist=0):
        q = nn("TexNoise", x, y)
        link(a, q.inputs["Vector"])
        q.inputs["Scale"].default_value = scale
        q.inputs["Detail"].default_value = detail
        q.inputs["Roughness"].default_value = 0.618
        q.inputs["Distortion"].default_value = dist
        return q

    tc = nn("TexCoord", -2850, 0)
    normal = vector("NORMALIZE", tc.outputs["Object"], (0, 0, 0), -2620, 0)
    z = vector("DOT_PRODUCT", normal, (0, 0, 1), -2390, 570)
    up = ramp(z, 0.32, 0.986, -2090, 570)
    sky = ramp(z, -0.62, 0.89, -2090, 870)
    sun = vector("DOT_PRODUCT", normal, (0.632, -0.101, 0.768), -2400, 1260)
    broad = ramp(sun, 0.40, 0.956, -2120, 1240)
    spot = ramp(sun, 0.893, 1.0, -1830, 1290)
    field = vector("MULTIPLY", normal, (1.34, 1.6, 4.1), -2310, 30)
    moving = nn("VectorMath", -2090, 10)
    moving.operation = "ADD"
    link(field, moving.inputs[0])
    for f in frames(6):
        t = f / 24
        socket(moving.inputs[1], (0.026 * t, 0.023 * cos(0.66 * t), -0.039 * t), f)
    tide = tex(moving.outputs[0], 2.29, 3.2, -1870, 80, 0.166)
    water = vector("SCALE", tide.outputs[1], 0.176, -1630, 15)
    swell = vector("ADD", moving.outputs[0], water, -1410, 5)
    grain = tex(swell, 8.169, 2.35, -1190, -120, 0.052)
    wash = ramp(tide.outputs[0], 0.238, 0.726, -1350, 364)
    fleck = ramp(grain.outputs[0], 0.542, 0.735, -913, -92)
    streaks = math_op("MULTIPLY", fleck, waves, -661, -81)
    foil = math_op("ADD", streaks, math_op("MULTIPLY", wash, 0.37, -843, 159), -472, 59)
    halo = math_op("ADD", 0.34, math_op("MULTIPLY", broad, 1.3, -941, 861), -713, 817)
    w = math_op("MULTIPLY", math_op("MULTIPLY", up, halo, -463, 718), foil, -232, 394)
    base = vector("SCALE", (0.011, 0.068, 0.126), sky, -176, 1102)
    lit = vector("SCALE", (0.16, 0.61, 0.875), w, 4, 512)
    disc = vector("SCALE", (0.064, 0.123, 0.173), spot, -273, 1360)
    col = vector("ADD", vector("ADD", base, disc, 82, 1020), lit, 321, 672)
    em = find(m, "EMISSION")
    em.location = (650, 661)
    link(col, em.inputs[0])
    em.inputs[1].default_value = scale
    find(m, "OUTPUT_MATERIAL").location = (912, 661)
    o = lathe(
        "Horizonte   /   ouro e água",
        [(28 * sin(t), -28 * cos(t)) for t in np.linspace(0, pi, 80)],
        m,
        loc=(0, 0, 1.78),
        nu=172,
        c=LIGHTS,
    )
    o.visible_camera = False
    o.visible_shadow = False
    o.visible_diffuse = False
    o.visible_transmission = False
    o.visible_volume_scatter = False
    o.hide_viewport = True
    return m


def refine():
    repair_suit()
    water_dome(0.59, 0.421)
    dust = get("Suspensão")
    vs = arr_pts(dust.data.vertices)
    pt = vs.reshape((-1, 6, 3)).mean(1)
    # Dim out-of-focus particles in the narrow foreground sightline to the eyes.
    dist = 7 / (pt[:, 1] + 7)
    r2 = ((pt[:, 0] * dist + 0.946) / 1.23) ** 2 + ((pt[:, 2] - 2) * dist / 0.921) ** 2
    front = np.where(pt[:, 1] < -0.65, 1.0 - 0.923 * np.exp(-r2 * r2), 1.0)
    attr = dust.data.attributes.get("Lume").data
    energy = np.empty(len(vs) * 3, dtype="f")
    attr.foreach_get("vector", energy)
    energy *= np.repeat(front, 18)
    attr.foreach_set("vector", energy)
    refl = bpy.data.collections.get("Máscara   /   luz nas ferragens")
    if refl:
        q = light(
            "Casco   /   luz devolvida",
            (0.24, 0.58, 0.95),
            36.0,
            2.47,
            (-3.62, -2.952, 4.67),
            (-1.46, -0.23, 1.86),
            sy=0.957,
        )
        q.light_linking.receiver_collection = refl
        q = light(
            "Latão   /   reflexo largo",
            (0.97, 0.58, 0.239),
            6.0,
            1.265,
            (-2.348, -2.11, 1.815),
            (-2.0, -0.73, 1.45),
            sy=0.682,
        )
        q.light_linking.receiver_collection = refl
