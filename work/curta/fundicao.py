def screw_head(name, ma, r=0.049):
    # Rolled rim by circular extrusion, milled straight slot with chamfered lips.
    # Each half is made separately, preserving a straight edge under a rounded cap.
    vs = []
    polys = []
    for direction in (1, -1):
        n = 37
        start = len(vs)
        for h, rad, gap in [
            (0.0005, 0.996, 0.095),
            (0.004, 0.996, 0.095),
            (0.008, 0.979, 0.096),
            (0.010, 0.953, 0.103),
            (0.0113, 0.924, 0.122),
            (0.0121, 0.887, 0.157),
            (0.013, 0.795, 0.157),
            (0.0139, 0.608, 0.157),
            (0.0147, 0.301, 0.157),
            (0.0149, 0.177, 0.157),
        ]:
            a = math.asin(gap / rad)
            for ang in np.linspace(a, pi - a, n):
                vs.append((direction * r * rad * cos(ang), direction * r * rad * sin(ang), h))
            if len(vs) - start > n:
                i = len(vs) - 2 * n
                for j in range(i, i + n - 1):
                    polys.append((j, j + 1, j + n + 1, j + n))
        k = len(vs) - n
        polys.append(tuple(range(k, k + n)))
        for j in range(5):
            i = start + j * n
            polys.append((i + n - 1, i, i + n, i + 2 * n - 1))
        polys.append(
            tuple(
                [start + j * n for j in range(5, 10)]
                + [start + j * n + n - 1 for j in range(9, 4, -1)]
            )
        )
    m = bpy.data.meshes.new(name)
    m.from_pydata(vs, [], polys)
    m.update()
    for p in m.polygons:
        p.use_smooth = len(p.vertices) == 4
    m.materials.append(ma)
    return m


def cast():
    casing = port.users_collection[0]
    # A continuous turned bevel replaces the old outline and its coplanar lip.
    for n in ("Vigia   /   cobre fundido", "Aresta externa", "Aresta interna"):
        hide(get(n))
    lathe(
        "Aro   /   bronze naval",
        [
            (0.759, 0.57),
            (0.941, 0.571),
            (0.952, 0.581),
            (0.965, 0.601),
            (0.971, 0.622),
            (0.971, 0.661),
            (0.968, 0.680),
            (0.951, 0.723),
            (0.935, 0.767),
            (0.927, 0.809),
            (0.924, 0.844),
            (0.922, 0.858),
            (0.917, 0.871),
            (0.907, 0.889),
            (0.902, 0.899),
            (0.896, 0.907),
            (0.889, 0.913),
            (0.879, 0.9165),
            (0.874, 0.9177),
            (0.857, 0.918),
            (0.804, 0.918),
            (0.784, 0.917),
            (0.778, 0.9158),
            (0.771, 0.9122),
            (0.764, 0.905),
            (0.754, 0.889),
            (0.749, 0.862),
            (0.749, 0.651),
            (0.759, 0.57),
        ],
        brass,
        port,
        nu=224,
        c=casing,
    )
    ring(
        "Contorno   /   polimento fino", 0.916, 0.0091, edge, port, (0, 0, 0.862), nu=224, c=casing
    )
    ring("Canal de sal", 0.9218, 0.0043, darkmetal, port, (0, 0, 0.838), nu=224, c=casing)
    ring("Marca do torno", 0.9246, 0.0025, edge, port, (0, 0, 0.821), nu=224, c=casing)
    ring("Vigia   /   filete", 0.773, 0.0097, edge, port, (0, 0, 0.911), nu=224, c=casing)
    ring("Vigia   /   junção", 0.759, 0.0051, darkmetal, port, (0, 0, 0.904), nu=224, c=casing)
    ring(
        "Escotilha   /   sombra do aro",
        0.959,
        0.0095,
        darkmetal,
        port,
        (0, 0, 0.700),
        nu=224,
        c=casing,
    )
    # Tapered cylindrical screws retain individual alignment.
    cap = screw_head("Fixadores   /   fenda chanfrada", edge, 0.048)
    for i, x in enumerate(
        [o for o in port.children if o.name.startswith("Fenda") and o.location.z > 0.9]
    ):
        hide(x)
        c = next(iter(x.children))
        hide(c)
        dx, dy = c.data.splines[0].points[1].co[:2]
        rad = math.atan2(dy, dx) + x.rotation_euler[2]
        p = create(
            "Fixador   %02d" % (i + 1),
            None,
            casing,
            port,
            (x.location.x, x.location.y, 0.9176),
            (0, 0, rad),
        )
        drum(
            "Anilha   /   base",
            0.061,
            0.0085,
            darkmetal,
            p,
            (0, 0, 0.0015),
            bevel=0.0028,
            nu=56,
            c=casing,
        )
        ring("Anilha   /   aba", 0.056, 0.0035, brass, p, (0, 0, 0.004), nu=56, c=casing)
        drum(
            "Fundo da fenda", 0.0479, 0.0064, dark, p, (0, 0, 0.0084), bevel=0.0012, nu=52, c=casing
        )
        create("Parafuso   /   fenda", cap, casing, p, (0, 0, 0.0100))
    # A matched pair of stops on the back panel. The pin is now centered in each mount.
    for f in ("Fixador", "Fixador.001"):
        x = get(f)
        ring("Assento", 0.0475, 0.0048, darkmetal, x, (0, 0, 0.007), nu=48, c=casing)
        drum("Pino de bronze", 0.022, 0.0045, edge, x, (0, 0, 0.032), bevel=0.002, nu=40, c=casing)
    for n in [x for x in s.objects if x.name.startswith("Abraçadeira")]:
        for a in n.children:
            if not a.name.startswith("Parafuso"):
                continue
            drum(
                "Grampo   /   roldana",
                0.021,
                0.006,
                edge,
                a,
                (0, 0, 0.020),
                bevel=0.002,
                nu=32,
                c=casing,
            )
    # Beveled waterproof eyelet where the dark ear used to vanish in shadow.
    ear = get("Comunicador")
    ring("Fone   /   junta do encaixe", 0.458, 0.022, dark, ear, (0, 0, -0.054), nu=92, c=casing)
    ring("Fone   /   friso", 0.43, 0.009, edge, ear, (0, 0, 0.06), nu=92, c=casing)
    drum("Fone   /   latão", 0.23, 0.017, brass, ear, (0, 0, 0.161), bevel=0.007, nu=84, c=casing)
    ring("Fone   /   sulco", 0.195, 0.006, darkmetal, ear, (0, 0, 0.169), nu=80, c=casing)
    ring("Fone   /   segundo sulco", 0.180, 0.003, edge, ear, (0, 0, 0.169), nu=80, c=casing)
    # Metallic bolt on every phalange is readable at half size.
    for x in list(s.objects):
        if x.name.startswith("Eixo polido"):
            x.data.materials[0] = edge


def studio_lighting(metalgroup, r=1.0, co=0.8):
    parts = [o for o in s.objects if o.type == "LIGHT"]

    def bank(n, pt, aim, power, width, height, color):
        a = light(n, color, power, width, pt, aim, sy=height)
        a.light_linking.receiver_collection = metalgroup
        return a

    for name, energy in [
        ("Céu   /   abertura", 44),
        ("Água   /   contraluz", 77),
        ("Luz de areia", 10),
        ("Poço   /   luz do leste", 24),
        ("Rebatimento   /   rufo do mar", 6.5),
        ("Mãos   /   guarda-sol", 4.3),
    ]:
        get(name).data.energy = energy
    # Link the legacy warm cards only to the set. This preserves the water, kelp and glass.
    old = bpy.data.collections.new("Luz   /   recife, vigia e redoma")
    exclude = {o for o in metalgroup.objects}
    for q in list(s.objects):
        if q.type in ("CURVE", "MESH") and q not in exclude:
            old.objects.link(q)
    for n in (
        "Placa dourada",
        "Rebatimento",
        "Cromo",
        "Palma",
        "Fio de ouro",
        "Rebordo",
        "Gume",
        "Reação",
        "Lateral   /   safira",
        "Aro   /   rebote",
    ):
        get(n).light_linking.receiver_collection = old
    north = bank(
        "Janela submarina",
        (-3.583, -3.102, 5.42),
        (-1.574, -0.648, 1.759),
        68 * r,
        3.26,
        2.932,
        (0.96, 0.711, 0.474),
    )
    bank(
        "Mar revolto",
        (-3.35, -0.461, 3.56),
        (-1.574, -0.648, 1.759),
        4.8,
        1.18,
        0.421,
        (0.29, 0.703, 1.0),
    )
    bank(
        "Sombra de bronze",
        (-3.919, -2.58, 0.229),
        (-1.574, -0.648, 1.759),
        9.51 * r,
        3.65,
        0.554,
        (0.742, 0.378, 0.163),
    )
    bank(
        "Fresta   /   direita",
        (1.529, -1.126, 3.461),
        (-0.771, -0.409, 2.047),
        34 * co,
        0.613,
        2.763,
        (0.617, 0.897, 1.0),
    )
    bank(
        "Luz do mostrador",
        (-0.87, -3.68, 0.472),
        (-1.28, -0.844, 0.455),
        11 * r,
        2.88,
        2.4,
        (1.0, 0.603, 0.354),
    )
    bank(
        "Abertura   /   leste",
        (0.497, 0.45, 2.14),
        (0.38, -0.476, 1.067),
        9 * co,
        0.681,
        0.202,
        (0.325, 0.723, 1.0),
    )
    bank(
        "Pulso   /   negativo",
        (0.457, -1.875, 1.753),
        (0.314, -0.427, 0.872),
        4.4,
        1.218,
        0.298,
        (0.92, 0.57, 0.25),
    )
    # Smooth radial pool on the copper. The reflected colour follows the animated bell.
    if not get("Lume").hide_render:
        leak = get("Luminescência   /   luva")
        leak.data.color = (0.083, 0.524, 1.0)
        leak.data.shadow_soft_size = 0.388
        leak.visible_glossy = False
        splash = light(
            "Cintilação no latão",
            (0.057, 0.656, 1.0),
            0.88,
            0.88,
            (0, 0, 0),
            (-1, -0.252, -0.454),
            p=lume,
            sy=1.28,
        )
        splash.light_linking.receiver_collection = metalgroup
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
            put(leak.data, "energy", 1.43 * energy, f)
            put(splash.data, "energy", 0.39 * energy, f)


def finish_bento(style):
    cast()
    foundry(style, 2.12 if style == 4 else 1.856)
    b = find(edge, "BSDF_PRINCIPLED")
    b.inputs["Coat Weight"].default_value = 0.23
    b.inputs["Coat Roughness"].default_value = 0.259
    if style == 4:
        metalgroup = bento_lights()
        studio_lighting(metalgroup, 0.83, 1.22)
    elif style == 5:
        metalgroup = bento_lights()
        studio_lighting(metalgroup, 1.113, 1.0)
    elif style == 6:
        pass
    else:
        metalgroup = bento_lights()
        studio_lighting(metalgroup, 0.96, 1.09)
