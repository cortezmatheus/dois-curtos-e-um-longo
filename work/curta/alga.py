def ribbon(
    n,
    start,
    end,
    width,
    phase,
    shade=0,
    amp=0.434,
    bend=0.0,
    pulse=0.0,
    detail=False,
    hero=False,
    nz=86,
    nu=15,
):
    """A curled kelp blade. The midrib resists the flow and the tips roll first."""
    a = np.array(start).reshape(1, 1, 3)
    b = np.array(end).reshape(1, 1, 3)
    u = np.linspace(-1, 1, nu)[None, :, None]
    v = np.linspace(0, 1, nz)[:, None, None]

    def layout(f):
        t = 1.24 * (f - 1) / 24.0
        y = phase + v * 6.265 - t * 0.973
        swivel = (
            phase * 0.187
            + 0.636 * np.sin(phase + 0.67 * t + v * 7.76)
            + (0.193 + 0.12 * v) * np.sin(phase * 0.453 + v * 16.47 - 1.173 * t)
        )
        w = (
            width
            * (0.121 + (np.sin(v * pi) ** 0.551) * 0.906)
            * (0.892 + 0.113 * np.cos(v * 18.7 + phase + 0.341 * t))
        )
        ridge = 0.036 * w * np.exp(-u * u * 29)
        if hero:
            swivel *= 0.52
            swivel += 0.127
        else:
            swivel += 0.376 * np.sin(phase + v * 11.7)
        # First the bending, then the twist and the much faster folds along the margin.
        wave = (
            np.sin(phase + v * 73.247 - 2.19 * t + 0.89 * u)
            + np.sin(v * 118.6 + phase * 0.31 - 0.72 * t - 1.16 * u) * 0.32
        )
        x = w * u * (1.0 - 0.021 * wave * np.abs(u) ** 2)
        z = 0.046 * width * wave * np.abs(u) ** 2.6
        d = w * (
            0.116 * np.sin(u * 3.717 - v * 6.256 + phase)
            + 0.258 * u * u
            + 0.127 * wave * np.abs(u) ** 2.72
        )
        d -= ridge
        az = swivel
        dx = x * np.cos(az) - d * np.sin(az)
        dy = x * np.sin(az) + d * np.cos(az)
        offset = (0.21 + v * 0.89) * amp
        dx += offset * np.sin(y) + bend * (np.sin(pi * v) ** 1.778)
        dy += offset * 0.328 * np.sin(y * 1.291 + phase)
        if pulse:
            dx += (
                pulse
                * (hit(f, 19, 6.8) - 0.313 * hit(f, 28, 5.3) + 0.155 * hit(f, 39, 7.63))
                * np.sin(pi * v)
            )
        return (a + v * (b - a) + np.concatenate((dx, dy, z), axis=2)).reshape(-1, 3)

    ma = mat(
        "Recife  /  " + ["Laminária esmeralda", "Laminária acobreada", "Laminária azul"][shade]
    )
    if hero:
        ma = leaf_material()
    o = make_mesh(n, layout(1), quadstrip(nz, nu, False), ma, c=FX)
    if hero:
        data = o.data.attributes.new("Margem", "FLOAT", "POINT")
        data.data.foreach_set("value", np.broadcast_to(np.abs(u), (nz, nu, 1)).astype("f").ravel())
    bake_shape(o, layout, 4, "Maré")
    if detail:

        def center(f):
            pts = layout(f).reshape(nz, nu, 3)[:, nu // 2].copy()
            pts[:, 1] -= width * 0.008
            return tube_pts(pts, (0.012 + 0.009 * np.sin(v * pi)).flatten() * width, 9)

        make_strip(n + "   /   nervura", center, nz, 9, mat("Recife  /  Estipe"), sample=4)
    return o


def leaf_material():
    m = solid("Alga   /   nervuras cor de jade", (0.027, 0.16, 0.078))
    g = Graph(m)
    tc = g.n("TexCoord", -2905, 326)
    c = tc.outputs["Generated"]
    ink = g.n("Attribute", -2630, 931)
    ink.attribute_name = "Margem"
    arr = g.ramp(
        ink.outputs["Fac"],
        [
            (0.003, (0.137, 0.285, 0.061)),
            (0.046, (0.034, 0.172, 0.092)),
            (0.143, (0.007, 0.102, 0.052)),
            (0.407, (0.011, 0.153, 0.103)),
            (0.914, (0.055, 0.207, 0.062)),
            (0.991, (0.253, 0.359, 0.079)),
        ],
        -2088,
        1042,
    )
    grain = g.vec("MULTIPLY", c, (3.7, 3.714, 1.613), -2434, 456)
    v = g.noise(grain, 6.626, 3.17, 0.672, -2140, 456, 0.306)
    e = g.noise(grain, 53.0, 2.66, 0.619, -2140, -128)
    t = g.map(v, 0.283, 0.636, 0.219, 0.976, -1815, 523)
    tint = g.mix(arr, t, 0.889, -1258, 876, "MULTIPLY")
    dots = g.map(e, 0.562, 0.837, 1.0, 0.356, -1574, 274)
    coat = g.mix(tint, dots, 1.0, -944, 504, "MULTIPLY")
    n = g.bump(v, 0.292, 0.021, -1333, -79)
    n = g.bump(e, 0.154, 0.002, -903, -267, n)
    k = g.bsdf(coat, 0.012, 0.396, 0.209, 0.272, n)
    v = g.n("BsdfTranslucent", 345, -538)
    g.l(coat, v.inputs[0])
    mix = g.n("MixShader", 745, 338)
    mix.inputs[0].default_value = 0.296
    g.l(k.outputs[0], mix.inputs[1])
    g.l(v.outputs[0], mix.inputs[2])
    o = find(m, "OUTPUT_MATERIAL")
    o.location = (991, 332)
    g.l(mix.outputs[0], o.inputs[0])
    return m
