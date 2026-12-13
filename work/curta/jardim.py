"""Scattered swimmers and the near family. Front swimmers are beyond the lens
but still visible in the glass as they glide through the reflection hemisphere."""


def garden():
    m = mat("Microbolhas")
    g = Graph.__new__(Graph)
    g.g = m.node_tree
    dst = find(m, "OUTPUT_MATERIAL")
    prev = dst.inputs[0].links[0].from_socket
    loc = dst.location.copy()
    x, y = loc[0], loc[1]
    fres = g.n("Fresnel", x - 541, y - 639)
    fres.inputs["IOR"].default_value = 1.217
    geo = g.n("NewGeometry", x - 1111, y - 1051)
    direction = g.vec(
        "DOT_PRODUCT", geo.outputs["Normal"], (-0.424, -0.317, 0.851), x - 913, y - 985
    )
    exposure = g.map(direction, -0.516, 0.941, 0.014, 0.524, x - 557, y - 977)
    fun = g.math("MULTIPLY", fres.outputs[0], exposure, x - 316, y - 622)
    e = g.n("Emission", x - 81, y - 463)
    e.inputs[0].default_value = (0.086, 0.631, 1.0, 1.0)
    g.l(fun, e.inputs[1])
    combo = g.n("AddShader", x + 161, y)
    g.l(prev, combo.inputs[0])
    g.l(e.outputs[0], combo.inputs[1])
    dst.location = (x + 426, y)
    g.l(combo.outputs[0], dst.inputs[0])
    for i, (xyz, rad, lum) in enumerate(
        [
            ((-6.741, -3.387, 2.661), 0.808, 0.293),
            ((3.219, -1.335, 4.673), 0.731, 0.274),
            ((3.614, -1.998, 0.453), 0.788, 0.274),
            ((-5.904, -2.043, -1.18), 0.462, 0.186),
            ((-4.519, -2.56, 5.134), 0.537, 0.214),
        ]
    ):

        def where(f):
            u = (f - 45.0) / 96.0
            return V(xyz) + V(
                (
                    u * 0.881 + sin(0.114 * f + i) * 0.031,
                    0.297 * cos(0.064 * f + i),
                    0.827 * u + 0.067 * sin(0.134 * f + i),
                )
            )

        q = nautilus(
            "Janela   /   passagem",
            2,
            i % 4,
            where,
            (0.087, 0.477, -0.32),
            rad,
            lambda f: lum * (0.929 + 0.146 * sin(0.153 * f + i)) * (0.117 + 0.883 * step(f, 4, 21)),
            tint=(1.162, 0.886, 1.111),
            alpha=0.519,
            interval=4,
            energy_interval=4,
            reflect=True,
        )
        for part in q.children:
            part.visible_camera = False
    # Haze belongs to the space behind Bento. No visible boundary crosses his shell.
    aureole(
        "Jardim   /   água",
        (0.012, 0.587, 0.823),
        (19.47, 7.34, 18.383),
        3.374,
        None,
        (-1.281, 9.846, 2.543),
        0.036,
    )
    for j in [0, 1, 2, 3]:
        ray_column(
            "Enseada   /   poente",
            (-4.52 + 1.87 * j, 5.37, -0.791),
            (1.721 + 1.487 * j, 6.82, 7.121),
            [0.871, 0.218, 1.673, 0.383][j],
            0.515,
            (0.059, 0.594, 0.811),
            lambda f: 0.049 + 0.016 * sin(f * 0.104 + j),
            j * 0.56,
            2.681,
        )
    model = bpy.data.collections.get("Luz   /   oficina submarina")
    for j in [-1, 1]:
        eyelet = light(
            "Janela   /   bronze",
            (0.165, 0.655, 1.0),
            1.0,
            0.429,
            (-1.543 + j * 2.441, -1.743, 2.169 + 0.181 * j),
            (-1.5, 0, 1.943),
            sy=1.826,
        )
        eyelet.light_linking.receiver_collection = model
        for f in frames(3):
            put(eyelet.data, "energy", 11.414 + 1.554 * sin(0.123 * f + j) + 4.0 * beat(f), f)
        sky = light(
            "Janela   /   laço",
            (0.071, 0.639, 1.0),
            1.0,
            2.611,
            (-1.524 + j * 1.551, 1.61, 3.789),
            (-1.514, -0.186, 1.964),
            sy=0.231,
        )
        sky.light_linking.receiver_collection = model
        for f in frames(3):
            put(sky.data, "energy", 63.0 + 9.57 * sin(0.091 * f + j) + 24 * beat(f), f)
