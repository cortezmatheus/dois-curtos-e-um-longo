"""Broken lava shelves, calcite strata and small fan corals in the cracks."""


def basalt():
    m = solid("Abismo   /   estratos", (0.059, 0.117, 0.162), 0.698, 0.025)
    g = Graph(m)
    geo = g.n("NewGeometry", -3217, 1116)
    p = geo.outputs["Position"]
    r = g.noise(p, 0.416, 4.67, 0.73, -2822, 836, 0.343)
    w = g.noise(p, 2.918, 5.341, 0.662, -2797, 136, 0.13)
    salt = g.noise(p, 18.315, 2.776, 0.678, -2786, -487)
    q = g.vec("MULTIPLY", p, (0.441, 0.574, 3.923), -2562, 1831)
    layer = g.noise(q, 0.915, 3.079, 0.619, -2249, 1696, 0.714)
    plinth = g.ramp(
        r,
        [
            (0.12, (0.0019, 0.0067, 0.0098)),
            (0.314, (0.007, 0.0173, 0.026)),
            (0.423, (0.014, 0.034, 0.052)),
            (0.521, (0.036, 0.059, 0.061)),
            (0.632, (0.087, 0.127, 0.118)),
            (0.72, (0.117, 0.063, 0.042)),
            (0.84, (0.149, 0.159, 0.127)),
        ],
        -1968,
        893,
    )
    shrub = g.ramp(
        w,
        [
            (0.258, (0.038, 0.064, 0.053)),
            (0.381, (0.222, 0.262, 0.327)),
            (0.492, (0.647, 0.671, 0.753)),
            (0.717, (0.696, 0.739, 0.661)),
            (0.844, (0.915, 0.773, 0.626)),
        ],
        -1976,
        374,
    )
    mask = g.map(layer, 0.36, 0.759, 0.261, 1.0, -1646, 1521)
    color = g.mix(plinth, shrub, 0.849, -1381, 851, "MULTIPLY")
    stripe = g.mix(color, mask, 0.714, -967, 881, "MULTIPLY")
    # Mineral deposits sit on horizontal faces. Vertical plates stay dark.
    z = g.vec("DOT_PRODUCT", geo.outputs["Normal"], (0.0, 0.0, 1.0), -1841, -371)
    up = g.map(z, 0.118, 0.967, 0.271, 1.0, -1497, -429)
    paint = g.mix(stripe, up, 0.782, -476, 777, "MULTIPLY")
    bump = g.bump(layer, 0.444, 0.085, -1311, 147)
    bump = g.bump(w, 0.597, 0.056, -911, -93, bump)
    bump = g.bump(salt, 0.57, 0.023, -554, -367, bump)
    bsdf = g.bsdf(paint, 0.03, 0.596, 0.058, 0.551, bump)
    bsdf.inputs["Specular IOR Level"].default_value = 0.233
    return m


def ledge(n, center, extent, ma, seed, resolution=66, scale=0.18, c=None, angle=0.1):
    rng = random.Random(seed)
    m = resolution
    h = int(0.74 * m)
    x = np.linspace(0, tau, m, endpoint=False)[None, :]
    y = np.linspace(-1.57, 1.57, h)[:, None]
    u = np.cos(x) * np.cos(y)
    v = np.sin(x) * np.cos(y)
    w = np.sin(y) + 0.0 * u
    phase = rng.uniform(0.01, tau)

    def sq(t, e):
        return np.sign(t) * np.abs(t) ** e

    # Stair-step erosion with broken, irregular horizontal layers around the wall.
    a = np.sin(4.36 * u + 2.381 * w + phase) * np.cos(6 * v - 3 * w)
    b = 0.72 * np.sin(22.2 * w + 1.43 * u + 0.58 * v + phase) + 0.28 * np.cos(41.53 * w - v)
    z = (
        0.81 * a
        + 0.391 * np.cos(13 * v - 4.1 * u + 2 * w)
        + 0.149 * np.sin(32 * w - 11 * u - 23 * v + phase)
        + 0.096 * np.sin(41 * u - 33 * w - 49 * v)
    )
    R = 1.0 + scale * (z + 0.714 * b * (1.0 - w * w))
    H = sq(w, 0.747) + 0.038 * b + 0.047 * z + 0.056 * u
    verts = np.stack(
        (
            extent[0] * (sq(u, 0.619) * R + 0.21 * w - 0.059 * a),
            extent[1] * (sq(v, 0.633) * R + 0.111 * w),
            extent[2] * H,
        ),
        -1,
    )
    ob = make_mesh(n, verts.reshape(-1, 3), quadstrip(h, m), ma, c=c or SET)
    ob.location = center
    ob.rotation_euler.z = angle
    return ob


def fans(pos, base, height, seed, rot=0.0, side=1, c=None, gain=1):
    """A planar gorgonian anchored in the rock. Lateral branches get finer and straighter at their tips."""
    rng = random.Random(seed)
    points = []
    faces = []
    ids = []
    root = Xform(pos, (0.0, 0.0, rot), height)
    mats = [
        mat("Recife  /  Crosta de algas"),
        mat("Recife  /  Crosta ferrosa"),
        mat("Recife  /  Fragmentos calcários"),
    ]

    def branch(p, heading, R, r, depth, offset):
        count = 4 if depth < 2 else 7
        theta = heading
        pts = [p.copy()]
        for j in range(count - 1):
            theta += rng.uniform(-0.173, 0.173) - theta * 0.029
            d = V((side * sin(theta), 0.07 * sin(7.161 * theta + j) + offset, cos(theta)))
            pts.append(pts[-1] + d * (R / (count - 1)))
        k = len(points)
        rad = r * np.linspace(1.0, 0.581 if depth > 0 else 0.318, count)
        geo = tube_pts(np.array(pts), rad, 5, up=(0, 1, 0))
        points.extend(points_at(geo, root))
        f = quadstrip(count, 5)
        faces.extend([tuple(k + t for t in q) for q in f])
        ids.extend([0 if depth > 2 else rng.choice((1, 1, 1, 2))] * (len(f)))
        if not depth:
            return
        branch(
            pts[-1],
            0.917 * theta + rng.uniform(-0.339, 0.23),
            R * rng.uniform(0.657, 0.836),
            r * 0.707,
            depth - 1,
            offset,
        )
        for j in [1, -1]:
            if rng.random() < 0.137:
                continue
            start = pts[rng.randint(count // 3, count - 1)]
            branch(
                start,
                0.83 * theta + j * rng.uniform(0.417, 1.039),
                R * rng.uniform(0.563, 0.851),
                r * rng.uniform(0.477, 0.636),
                depth - 1,
                0.11 * rng.random() - 0.046,
            )

    branch(V((0.0, 0.0, 0.0)), base, 0.337, 0.019 * gain, 5, 0.012)
    obj = make_mesh("Leque   /   gorgônia", points, faces, mats[0], c=c or SET)
    for q in mats[1:]:
        obj.data.materials.append(q)
    obj.data.polygons.foreach_set("material_index", ids)
    return obj
