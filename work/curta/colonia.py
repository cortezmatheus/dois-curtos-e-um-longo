"""Medusae of the same species in the distance.
Use the actual topology of Lume at four levels of detail. Each cohort keeps a
different contraction and wake. Linked meshes keep the polyps inexpensive.
"""

FAMILY = collection("13    /    Constelação")
_topology = {
    "Umbrela": ((1, 100, 385), (1, 55, 193), (1, 27, 97), (1, 14, 49), (1, 9, 25)),
    "Roseta": ((8, 125, 21), (8, 61, 10), (8, 26, 6), (8, 13, 5), (4, 10, 4)),
    "Rendas": ((16, 175, 26), (16, 106, 12), (12, 67, 9), (9, 31, 6), (6, 21, 4)),
    "Bordas de luz": ((6, 721, 7), (6, 481, 6), (4, 193, 5), (2, 97, 4), (1, 49, 4)),
    "Meridianos": ((48, 68, 6), (32, 34, 5), (24, 24, 4), (12, 14, 4), None),
    "Filamentos": ((96, 145, 5), (68, 106, 5), (40, 69, 5), (20, 42, 4), (11, 27, 4)),
    "Pontos de luz": ((256, 7, 8), (184, 6, 6), (64, 4, 5), None, None),
}
_BELL_CACHE = {}
_BLUE = {}


def sampling(n, h):
    return np.rint(np.linspace(0, n - 1, h)).astype("i")


def polyps(n, j, k):
    idx = np.arange(n * j * k, dtype="i").reshape((n, j, k))[:, :-1, :-1].ravel()
    return idx[:, None] + np.array([0, 1, k + 1, k], dtype="i")


def family_points(o, level):
    title = o.name.split("   •   ")[1]
    if (title, level) in _BLUE:
        return _BLUE[title, level]
    source = _topology[title][0]
    desired = _topology[title][level]
    if not desired:
        return None
    n, j, k = desired
    x, y, z = source
    selected = (np.arange(n) * x / n).astype("i")
    if title == "Bordas de luz":
        selected = np.arange(n)
    jj = sampling(y, j)
    kk = sampling(z, k)
    index = (selected[:, None, None] * y + jj[None, :, None]) * z + kk[None, None, :]
    flat = index.ravel()
    faces = polyps(n, j, k)
    # Resample the original B-spline phases. Keep the light-bearing structures
    # wide enough for subpixel life at long distance.
    step = 1 if level <= 1 else 2 if level == 2 else 3
    shapes = []
    blocks = list(o.data.shape_keys.key_blocks)[1:]
    for block in blocks[::step]:
        p = arr_pts(block.data)[flat].reshape((n, j, k, 3))
        if level and title in ("Filamentos", "Bordas de luz", "Meridianos"):
            center = p[:, :, :-1, :].mean(axis=2, keepdims=True)
            p = center + (p - center) * ([0.0, 1.113, 1.321, 1.787, 2.67][level])
        if title == "Rendas" and level > 1:
            avg = p.mean(axis=2, keepdims=True)
            p = avg + (p - avg) * [1.0, 1.0, 1.125, 1.346, 1.515][level]
        if "school_warp" in globals():
            p = school_warp(title, p, len(shapes) * tau / (18 // step), level)
        shapes.append(p.reshape((-1, 3)))
    if title == "Umbrela":
        att = np.stack(
            np.broadcast_arrays(kk[None, :] / (z - 1), jj[:, None] / (y - 1)), axis=-1
        ).reshape(-1, 2)
    else:
        attr = o.data.attributes["Lume"]
        data = np.empty(x * y * z * 3, "f")
        attr.data.foreach_get("vector", data)
        att = data.reshape((-1, 3))[flat]
        mult = {
            "Rendas": [1.0, 1.02, 1.21, 1.482, 1.756],
            "Bordas de luz": [1.0, 1.0, 1.15, 1.271, 1.484],
            "Roseta": [1.0, 1.0, 1.01, 1.186, 1.451],
            "Filamentos": [1.0, 1.11, 1.31, 1.822, 2.46],
        }.get(title, [1.0, 1.0, 1.0, 1.0, 1.0])
        att = att * mult[level]
    _BLUE[title, level] = (shapes, faces, att)
    return shapes, faces, att


def bell_cycle(mesh, ph, period):
    K = mesh.shape_keys
    count = len(K.key_blocks) - 1

    def weights(f):
        p = ph + (f - 1.0) / period
        p += 0.055 * sin((f - 1.0) * 0.067 + ph * tau)
        now = p * count
        k = math.floor(now)
        b = now - k
        return {
            (k - 1) % count: (1 - b) ** 3 / 6,
            k % count: (3 * b**3 - 6 * b * b + 4) / 6,
            (k + 1) % count: (-3 * b**3 + 3 * b * b + 3 * b + 1) / 6,
            (k + 2) % count: b**3 / 6,
        }

    last = set()
    for f in frames(2):
        W = weights(f)
        current = set(W)
        for k in current | last:
            block = K.key_blocks[k + 1]
            if k not in last and f > 2:
                put(block, "value", 0.0, f - 2)
            put(block, "value", W.get(k, 0.0), f)
        last = current
    linear(K)


def polyp_obj(o, level, cohort, parent):
    title = o.name.split("   •   ")[1]
    key = (level, cohort, title)
    if key in _BELL_CACHE:
        return create("Medusa   /   " + title, _BELL_CACHE[key], FAMILY, parent)
    res = family_points(o, level)
    if not res:
        return
    shapes, faces, att = res
    obj = make_mesh(
        "Medusa   /   " + title, shapes[0], faces.tolist(), o.active_material, parent, FAMILY
    )
    me = obj.data
    if title == "Umbrela":
        layer = me.uv_layers.new(name="Polar")
        layer.uv.foreach_set("vector", np.ascontiguousarray(att[faces.ravel()], dtype="f").ravel())
    else:
        attr = me.attributes.new("Lume", "FLOAT_VECTOR", "POINT")
        attr.data.foreach_set("vector", np.ascontiguousarray(att, "f").ravel())
    obj.shape_key_add(name="Repouso")
    for i, xy in enumerate(shapes):
        k = obj.shape_key_add(name="Pulso %02d" % i, from_mix=False)
        put_pts(k, xy)
    period = 28.24 + (cohort * 9.33 + level * 3.151) % 13.8
    if "school_period" in globals():
        period = school_period(cohort, level, period)
    bell_cycle(me, (cohort * 0.6180339887 + 0.271 * level) % 1.0, period)
    _BELL_CACHE[key] = me
    return obj


def nautilus(
    n,
    level,
    cohort,
    loc,
    rot,
    scale,
    watts,
    tint=(0.832, 1.035, 1.172),
    alpha=0.901,
    interval=4,
    energy_interval=4,
    reflect=False,
):
    q = create(n, None, FAMILY)
    q.empty_display_type = "PLAIN_AXES"
    q.empty_display_size = 0.371
    units = []
    for o in lume_parts:
        part = polyp_obj(o, level, cohort, q)
        if not part:
            continue
        part.visible_glossy = reflect
        part.visible_diffuse = False
        part.visible_shadow = False
        part.visible_volume_scatter = False
        part.visible_transmission = False
        if "school_color" in globals():
            co = np.array(school_color(o, level)) * tint
        else:
            co = np.array(o.color[:3]) * tint
        units.append((part, co))
    for f in frames(interval):
        at(
            q,
            f,
            loc(f) if callable(loc) else loc,
            rot(f) if callable(rot) else rot,
            scale(f) if callable(scale) else scale,
        )
    for f in frames(energy_interval):
        amp = watts(f) if callable(watts) else watts
        a = alpha(f) if callable(alpha) else alpha
        for part, co in units:
            glow, trans = (
                school_shade(part, level, f, amp, a) if "school_shade" in globals() else (amp, a)
            )
            put(part, "color", (*ft(co * glow), float(trans)), f)
    return q
