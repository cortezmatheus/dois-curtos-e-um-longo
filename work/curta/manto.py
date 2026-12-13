"""The closing embrace. The jelly settles upon the lamp, the oral arms slide
over the glass and the threads stream around Bento's ears.
The slow currents are baked as native shape keys. No dependency at playback."""


def ease_np(x, a=0.0, b=1.0):
    u = np.clip((x - a) / (b - a), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def loop_pos(poses, cycle):
    k = cycle * len(poses)
    i = math.floor(k)
    b = k - i
    return (
        poses[(i - 1) % len(poses)] * ((1.0 - b) ** 3 / 6)
        + poses[i % len(poses)] * ((3 * b**3 - 6 * b**2 + 4) / 6)
        + poses[(i + 1) % len(poses)] * ((3 * b * b + 3 * b + 1 - 3 * b**3) / 6)
        + poses[(i + 2) % len(poses)] * (b**3 / 6)
    )


def veil_frames():
    return list(range(1, 36)) + list(range(36, N + 1, 2))


def veil_keys(obj, shape, name):
    keylist = []
    for frame in veil_frames():
        block = obj.shape_key_add(name="%s %03d" % (name, frame), from_mix=False)
        put_pts(block, shape(frame))
        block.interpolation = "KEY_LINEAR"
        keylist.append((frame, block))
    keys = obj.data.shape_keys
    keys.use_relative = False
    for f, block in keylist:
        put(keys, "eval_time", block.frame, f)
    linear(keys)


def over_lamp(obj, n, j, k, filament=True):
    # Original shape keys encode the hydrodynamic contraction of each bell.
    keys = list(obj.data.shape_keys.key_blocks)[1:]
    poses = [arr_pts(q.data).reshape((n, j, k, 3)) for q in keys]
    del keys
    obj.shape_key_clear()
    obj.data.update()
    u = np.linspace(0.0, 1.0, j, dtype="f")[None, :, None]
    first = poses[0][:, :1].mean(axis=2, keepdims=True)
    angle = np.arctan2(first[..., 1], first[..., 0])
    sign = np.where(np.cos(angle) > 0.0, 1.0, -1.0)
    ph = np.arange(n, dtype="f")[:, None, None] * 1.912
    rng = np.random.default_rng(5917)
    drag = rng.uniform(0.71, 1.36, (n, 1, 1))
    stroke = (
        rng.uniform(1.071, 2.461, (n, 1, 1)) if filament else rng.uniform(0.87, 1.373, (n, 1, 1))
    )

    def warp(f):
        original = loop_pos(poses, pulse12(f))
        spin = np.array(Euler(tilt12(f)).to_matrix(), dtype="f")
        origin = np.array(cap12(f), dtype="f")
        size = float(width12(f))
        points = original @ spin.T * size + origin
        rest = points.mean(axis=2, keepdims=True)
        # Independent currents run over either shoulder. Delay increases with the
        # length of the strand, leaving a little lag after the landing.
        progress = ease_np(f, 3.61 + 6.6 * u, 20.67 + 10.91 * u)
        angle0 = angle + 0.113 * np.sin(f * 0.107 + ph - 4.018 * u)
        up = rest[:, :1, :, 2]
        x, y, z = (rest[..., t] for t in range(3))
        wx, wy, wz = (points[..., t] - rest[..., t] for t in range(3))
        stream = u**0.89
        wave = ph + u * 6.176 * drag - 0.088 * f
        h = up - stream * stroke + 0.114 * u * np.sin(wave)
        h += 0.116 * u * np.sin(f * 0.077 + ph * 0.716)
        after = ease_np(u, 0.06, 0.43)
        h += after * (0.057 if filament else 0.034) * np.cos(u * 19.118 - f * 0.137 + ph)
        attach = ease_np(u, 0.0, 0.397 if filament else 0.278)
        z = z + progress * attach * (h - z)
        # The trailing shape conforms to the dome, bends at the gasket, then
        # fans across the enameled cheeks. The root keeps the original wave.
        a = ease_np(z, 0.552, -0.864)
        side = np.sin(angle0)
        s = sign
        spread = (0.482 + 0.871 * a) * (0.913 - 0.212 * side * side)
        spread += (
            0.181 * u + 0.173 * u * np.cos(wave) + 0.241 * u * np.sin(f * 0.105 + u * 11.437 + ph)
        )
        if filament:
            spread += (
                0.192 * u * np.cos(0.138 * f - 18 * u + ph)
                + 0.159 * np.sin(angle0 * 17.0)
                + 0.057 * a
            )
            tendril = np.where((np.arange(n)[:, None, None] % 5) == 1, 1.0, 0.0) * ease_np(
                u, 0.226, 0.677
            )
            whirl = (u - 0.451) * 9.588 + 1.431 * np.sin(ph) + 0.581 * np.cos(0.081 * f + ph)
            arc = (
                1.629 + 0.324 * np.sin(whirl) + 0.341 * (u - 0.45) + 0.112 * np.sin(0.061 * f + ph)
            )
            arc_z = (
                up
                - stroke * (0.403 + 0.462 * u)
                + 0.287 * np.cos(whirl)
                + 0.095 * np.cos(0.067 * f + ph)
            )
            spread += tendril * (arc - spread)
            z += tendril * progress * (arc_z - z)
        else:
            spread -= 0.083
        desiredX = s * spread + u * 0.072 * np.cos(8.17 * u + 0.089 * f + ph)
        desiredY = (
            side * (0.533 + 0.436 * a)
            + 0.133 * u * np.sin(wave + 0.264)
            - 0.164
            + 0.212 * np.sin(u * 10.46 - 0.05 * f + ph) * u
        )
        lo = ease_np(u, 0.0, 0.356 if filament else 0.367) * progress
        x = x + (desiredX - x) * lo
        y = y + (desiredY - y) * lo
        knot = 1.0 - tendril if filament else 1.0
        x += 0.043 * lo * np.sin(wave * 3.14 - ph) * knot
        z += 0.014 * lo * np.sin(0.217 * f + u * 17.113 + ph) * knot
        # Early in the descent the threads drift outboard, clearing the glass.
        x += 0.393 * ease_np(u, 0.05, 0.66) * ease_np(f, 19.0, 0.0)
        # During the turn, first hoist any strand sweeping across the front.
        # Let the roots come down the sides before the tips reach the glass.
        sweep = ease_np(abs(x), 1.48, 0.178) * ease_np(z, 0.453, -0.338) * ease_np(u, 0.052, 0.377)
        sweep *= ease_np(f, -4.0, 9.2) * ease_np(f, 31.0, 19.0)
        if filament:
            current = 0.981 * np.cos(ph * 0.453)
            rise = ease_np(f, 1.0 + 3.0 * u + current, 9.81 + 1.783 * u + current)
            sink = ease_np(f, 22.23 + 7.12 * u + current, 13.61 + 5.824 * u + current)
            transit = (s < 0.0) * rise * sink * ease_np(u, 0.034, 0.614) * ease_np(z, 0.431, -0.058)
            sweep = np.maximum(sweep, transit)
        z += sweep * (0.171 - z)
        lens = np.sqrt(np.maximum(0.0, 1.252**2 - ((z + 1.065) * 1.018) ** 2))
        lamp_r = np.maximum(0.391 * ease_np(z, 0.834, 0.438), 0.122 * ease_np(z, 0.811, 0.718))
        lamp_r = np.maximum(lamp_r, 0.463 * ease_np(z, 0.264, 0.108))
        lamp_r = np.maximum(
            lamp_r, np.sqrt(np.maximum(0.0, 0.379**2 - (np.maximum(z - 0.361, 0.0)) ** 2))
        )
        ear = ease_np(z, 0.001, -0.636) * ease_np(z, -2.18, -1.52)
        rad = np.maximum(lamp_r, lens + 0.18 * ear)
        # Keep a continuous route round the cylinder on the same side as
        # the attachment. Radial projection alone can flip at the axis.
        across = ease_np(abs(x) / np.maximum(0.011, rad), 0.942, 0.157) * ease_np(rad, 0.024, 0.218)
        forward = np.where(np.sin(angle) < 0.0, -1.0, 1.0)
        y += across * (forward * rad - y)
        mag = np.maximum(0.0002, np.sqrt(x * x + y * y))
        widen = 1.0 + np.maximum(0.0, (rad - mag) / mag)
        xx = x * widen
        yy = y * widen
        # A sliding path to the side of the circular viewport.
        shield = ease_np(z, 0.031, -0.466) * ease_np(yy, -0.21, -0.769)
        xx = xx + s * np.maximum(0.0, 1.167 - np.abs(xx)) * shield * ease_np(s * xx, 0.0, 0.406)
        if filament:
            center = np.stack((xx, yy, z), axis=-1)
            for _ in range(4):
                center[:, 1:-1] = 0.25 * (center[:, :-2] + center[:, 2:]) + 0.5 * center[:, 1:-1]
            xx, yy, z = (center[..., q] for q in range(3))
        cooked = np.stack((xx + wx, yy + wy, z + wz), axis=-1).reshape(-1, 3)
        return (cooked - origin) @ spin / size

    # Damp the rapid part of the descent in the coordinate system of the lamp.
    # Keep the attachment points live and the diameter of each filament intact.
    cache = {}
    for frame in range(1, 39):
        rot = np.asarray(Euler(tilt12(frame)).to_matrix(), dtype="f")
        lamp_pts = warp(frame).reshape((n, j, k, 3)) @ rot.T * width12(frame) + np.asarray(
            cap12(frame)
        )
        cache[frame] = lamp_pts.astype("f")
    centers = np.asarray([points.mean(axis=2, keepdims=True) for points in cache.values()])
    # Interpolate tangential motion around the obstacle, not through it.
    # Adjacent sections share the same phase branch from their point of origin.
    polar = centers.copy()
    polar[..., 0] = np.hypot(centers[..., 0], centers[..., 1])
    angles = np.unwrap(np.arctan2(centers[..., 1], centers[..., 0]), axis=2)
    roots = angles[:, :, :1]
    polar[..., 1] = angles + (np.unwrap(roots, axis=0) - roots)

    def wet(f):
        if f > 33:
            return warp(f)
        weights = np.exp(-0.5 * ((np.arange(1, 39) - f) / (1.841 if filament else 1.375)) ** 2)
        weights = (weights / weights.sum()).astype("f")
        active = weights > 1.0e-4
        average = (polar[active] * weights[active, None, None, None, None]).sum(axis=0)
        alpha = ease_np(u, 0.018, 0.283) * ease_np(f, 34.0, 29.0)
        center = centers[f - 1]
        route = polar[f - 1] + alpha[..., None] * (average - polar[f - 1])
        new = np.stack(
            (
                route[..., 0] * np.cos(route[..., 1]),
                route[..., 0] * np.sin(route[..., 1]),
                route[..., 2],
            ),
            axis=-1,
        )
        x, y, z = (new[..., i] for i in range(3))
        lens = np.sqrt(np.maximum(0.0, 1.236**2 - ((z + 1.065) * 1.012) ** 2))
        dome = np.sqrt(np.maximum(0.0, 0.392**2 - (np.maximum(z - 0.361, 0.0)) ** 2))
        lamp_r = np.maximum(0.462 * ease_np(z, 0.264, 0.108), dome)
        lamp_r = np.maximum(lamp_r, 0.124 * ease_np(z, 0.843, 0.703))
        ear = ease_np(z, 0.001, -0.636) * ease_np(z, -2.18, -1.52)
        radial = np.maximum(lamp_r, lens + 0.174 * ear)
        mag = np.maximum(0.0001, np.hypot(x, y))
        fac = np.maximum(radial / mag, 1.0) - 1.0
        new[..., 0] += x * fac
        new[..., 1] += y * fac
        lamp_pts = cache[f] + (new - center)
        rot = np.asarray(Euler(tilt12(f)).to_matrix(), dtype="f")
        return ((lamp_pts.reshape((-1, 3)) - np.asarray(cap12(f))) @ rot) / width12(f)

    veil_keys(obj, wet, "Acomodação")
    if filament:
        # Light organs use the same vertices and the same interpolation times
        # as their parent. Even subframe motion blur keeps them on the thread.
        r = np.random.default_rng(679)
        sel = np.arange(1, n, 5)
        ix = r.choice(sel, 176)
        q = r.integers(39, j, size=len(ix))
        rr = r.uniform(0.004, 0.0112, size=(len(ix), 1, 1))
        sparkle = r.uniform(0.0, 6.28, size=(len(ix), 1, 1))
        dirs = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, -1]])[
            None, :, :
        ]
        faces = np.array(
            [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]]
        )
        faces = (faces[None, :, :] + 6 * np.arange(len(ix))[:, None, None]).reshape(-1, 3)
        seq = veil_frames()
        blocks = dict(zip(seq, obj.data.shape_keys.key_blocks))

        def body(f):
            p = arr_pts(blocks[f].data).reshape(n, j, k, 3)[ix, q].mean(axis=1, keepdims=True)
            return (p + dirs * rr * (0.789 + 0.319 * np.cos(f * 0.138 + sparkle))).reshape(-1, 3)

        glow = emit("Lume   /   orvalho", (0.332, 0.688, 1.0), 1.0)
        for f in frames(2):
            socket(
                shader_arg(glow, "EMISSION", 1),
                0.145 + step(f, 14, 27) * (2.471 + beat(f) * 2.493),
                f,
            )
        pts = make_mesh("Lume   /   orvalho", body(1), faces.tolist(), glow, lume, FX)
        veil_keys(pts, body, "Orvalho")
        pts.visible_shadow = False
        pts.visible_diffuse = False


def mantle():
    for obj in lume_parts:
        if "Filamentos" in obj.name:
            over_lamp(obj, 96, 145, 5)
        if "Rendas" in obj.name:
            over_lamp(obj, 16, 175, 26, False)
    elapsed("Véu apoiado")


def living_heart(beat):
    # Small three-dimensional double-lobed organ, translucent skin, hot rim.
    m = emit("Coração   /   pulso", (1.0, 0.273, 0.078))
    g = Graph(m)
    gc = g.n("NewGeometry", -1713, 667)
    p = g.vec("DOT_PRODUCT", gc.outputs["Incoming"], gc.outputs["Normal"], -1381, 682)
    pl = g.math("ABSOLUTE", p, 0.0, -1176, 686)
    co = g.ramp(
        pl,
        [
            (0.03, (1.0, 0.679, 0.178)),
            (0.29, (1.0, 0.397, 0.047)),
            (0.56, (1.0, 0.147, 0.014)),
            (0.97, (1.0, 0.041, 0.008)),
        ],
        -893,
        874,
    )
    val = g.ramp(pl, [(0.0, 1.0), (0.356, 0.823), (0.786, 0.276), (0.99, 0.142)], -893, 481)
    intensity = g.n("Value", -816, 272, "Resposta de Lume").outputs[0]
    power = g.math("MULTIPLY", intensity, val, -471, 593)
    em = g.n("Emission", -237, 814)
    g.l(power, em.inputs[1])
    g.l(co, em.inputs[0])
    tr = g.n("BsdfTransparent", -254, 538)
    tr.inputs[0].default_value = (0.411, 0.174, 0.074, 1.0)
    add = g.n("AddShader", -1, 813)
    g.l(em.outputs[0], add.inputs[0])
    g.l(tr.outputs[0], add.inputs[1])
    out = g.n("OutputMaterial", 223, 812)
    g.l(add.outputs[0], out.inputs[0])
    a = np.linspace(0.0, tau, 96, endpoint=False)[None, :]
    h = np.linspace(-pi * 0.5, pi * 0.5, 31)[:, None]
    w = np.cos(h)
    x = np.sin(a) ** 3 * w
    y = np.sin(h) * (0.711 + 0.084 * np.cos(2.0 * a))
    z = (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a) + 2.814) * w / 16.0
    heart = make_mesh(
        "Lume   /   o coração",
        np.stack((x, y, z), axis=2).reshape(-1, 3),
        quadstrip(31, 96),
        m,
        lume,
        FX,
    )
    hot = light(
        "Coração   /   calor",
        (1.0, 0.272, 0.028),
        0.158,
        0.191,
        (0, 0, 0.822),
        p=lamp,
        reflection=False,
    )
    glow = aureole(
        "Cor   /   noctiluca",
        (1.0, 0.193, 0.027),
        0.867,
        5.001,
        lume,
        (0, -0.183, 0.392),
        lambda f: 0.08 + step(f, 15, 24) * 0.147 + 0.23 * beat(f),
    )
    for f in frames():
        k = step(f, 13, 26)
        w = beat(f)
        amp = 0.022 + 0.196 * k + 0.027 * w + 0.006 * cos(0.291 * f)
        at(
            heart,
            f,
            (0.012 * sin(0.138 * f), -0.397, 0.394 + 0.019 * cos(0.201 * f)),
            (0.1, 0.005, -0.027 + 0.049 * sin(0.166 * f)),
            amp,
        )
        socket(intensity, 0.194 + 4.447 * k + 6.41 * w, f)
        at(hot, f, loc=cap12(f) + V((0, -0.277, 0.137)))
        put(hot.data, "energy", 0.087 + 1.771 * k + 4.969 * w, f)
    return heart
