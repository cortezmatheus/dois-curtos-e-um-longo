# Sky geometry and placements relative to the camera axis. Respect the baked gradient in the source.
def extend_sky(fac=2.4):
    sky = get("Luz do dia")
    me = sky.data
    for p in me.vertices:
        p.co.x *= fac
        p.co.z = (p.co.z - 4.4) * fac + 4.4
    uv = me.uv_layers.active
    for p in uv.data:
        p.uv = (p.uv - V((0.5, 0.5))) * fac + V((0.5, 0.5))
    me.update()
    return sky


def axes(eyept, target):
    d = (V(target) - V(eyept)).normalized()
    side = d.cross(V((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    return side, d, up


def background(
    pt, aim, lens=40, sx=0.642, sy=1.017, brightness=0.39, zoom=0.85, flip=True, distance=56
):
    obj = get("Luz do dia")
    obj.animation_data_clear()
    U, D, H = axes(pt, aim)
    W = distance * 36 / lens
    h = W * 9 / 16.0
    width = (-1 if flip else 1) * W / (132 * zoom)
    height = h / (66 * zoom)
    obj.scale = (width, 1, height)
    Q = Matrix((U, D, H)).transposed().to_quaternion()
    obj.rotation_euler = Q.to_euler()
    center = (
        V(pt)
        + D * distance
        + U * ((sx - 0.5) * W + 0.157 * 132 * width)
        + H * ((sy - 0.5) * h - 0.459 * 66 * height)
    )
    orig = center - D * 55 - H * 4.4 * height
    for f in frames(5):
        t = (f - 1) / 24
        at(obj, f, orig + U * 0.691 * sin(0.512 * t) + H * 0.177 * cos(0.88 * t))
    e = find(obj.active_material, "EMISSION")
    e.inputs[1].default_value = brightness
    extend_sky(2.54)
    return e.inputs[1]


def sethide(prefix, state=True):
    for ob in group(prefix).all_objects:
        hide(ob, state)


def points_at(v, matr):
    return np.array(v) @ np.array(matr)[:3, :3].T + np.array(matr)[:3, 3]


def reefclear():
    for n in ("01  •  Afl", "02  •  Lam", "03  •  Col"):
        sethide(n)


def duplicate_mesh(o, name, coll, tf=None):
    q = o.copy()
    q.name = name
    coll.objects.link(q)
    q.animation_data_clear()
    q.hide_render = False
    q.hide_viewport = False
    if tf is not None:
        q.matrix_world = tf @ o.matrix_world.copy()
    return q


def remove_bubbles():
    for o in s.objects:
        if o.name.startswith("Bolha"):
            hide(o)


def clean_dust(subtract):
    # Remove a few near-lens motes in a specified moving space. Preserve all particle paths.
    dust = get("Suspensão")
    xyz = arr_pts(dust.data.vertices)
    p = xyz.reshape(-1, 6, 3).mean(axis=1)
    v = dust.data.attributes.get("Lume").data
    buf = np.empty(len(xyz) * 3, dtype="f")
    v.foreach_get("vector", buf)
    buf *= np.repeat(subtract(p), 18)
    v.foreach_set("vector", buf)


def fill_dust(
    seed,
    o,
    extent,
    num,
    scale=1.0,
    intensity=1.0,
    motion=1.0,
    ma=None,
    fall=(0.03, 0.015, -0.016),
    col=None,
):
    """Marine snow in three dimensions with independent streaming and eddies."""
    r = np.random.default_rng(seed)
    mid = r.uniform(-1, 1, (num, 1, 3)) * np.asarray(extent) + np.array(o)
    size = np.clip(r.lognormal(-6.124, 0.523, (num, 1, 1)), 0.0009, 0.0127) * scale
    vv = np.array([[0, 0, 1], [0, 0, -1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]])
    xyz = (
        mid + size * vv[None] * r.uniform((0.54, 0.68, 0.75), (1.47, 1.282, 1.701), (num, 1, 3))
    ).reshape(-1, 3)
    te = np.array(
        [[0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 2], [1, 3, 2], [1, 4, 3], [1, 5, 4], [1, 2, 5]]
    )
    tris = (np.arange(num)[:, None, None] * 6 + te[None]).reshape(-1, 3)
    glow = r.lognormal(-2.33, 1.31, (num, 1, 1)).clip(0.003, 2.012)
    typ = np.where(
        r.random((num, 1, 1)) < 0.079, (0.82, 0.451, 0.153), col or (0.191, 0.559, 0.843)
    )
    obj = make_mesh("Mar   /   plâncton", xyz, tris, ma or get("Suspensão").active_material)
    attr = obj.data.attributes.new("Lume", "FLOAT_VECTOR", "POINT")
    att = np.repeat(glow * typ * intensity, 6, axis=1).astype("f").ravel()
    attr.data.foreach_set("vector", att)
    obj.color = (1, 1, 1, 1)
    obj.visible_shadow = False
    if motion:
        obj.shape_key_add(name="Origem")
        phase = r.uniform(0, tau, num)
        drift = r.normal(fall, (0.031, 0.017, 0.04), (num, 3))
        for i, title in enumerate(("Corrente", "Deriva", "Onda")):
            q = obj.shape_key_add(name=title, from_mix=False)
            q.slider_min = -1
            a = phase + i * pi / 2
            delta = (
                drift * N / 24
                if not i
                else np.c_[0.074 * np.sin(a), 0.04 * np.cos(a), 0.045 * np.sin(a - 0.254)]
            )
            put_pts(q, xyz + np.repeat(delta, 6, axis=0) * motion)
            for f in frames(7):
                put(q, "value", f / N if i == 0 else cos(1.143 * f / 24 - i * pi / 2), f)
    return obj
