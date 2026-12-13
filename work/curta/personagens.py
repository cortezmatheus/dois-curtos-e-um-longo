# Expressive eye capsules sit on a curved substrate under the sapphire.
def eyes(expression, ma=None):
    # x, y, half spacing, height multiplier, arch 0..1, slant, width multiplier
    ar = np.linspace(-pi / 2, pi / 2, 25)

    def make(f, side):
        x, y, sp, h, bow, slant, w = expression(f, side)
        x += side * sp
        sqr = lambda x: np.sign(x) * np.abs(x) ** 0.675
        rx = 0.025 * w * (0.941 if side > 0 else 1.02)
        ry = max(0.006, 0.095 * h) * (0.94 if side > 0 else 1)
        R = (0.75 * 0.75 + 0.405 * 0.405) / 0.81
        nu = 28
        a = tau * np.arange(nu)[None, :] / nu
        u = sqr(np.cos(ar[:, None]) * np.cos(a))
        v = sqr(np.sin(ar[:, None])) + a * 0.0
        xx = x + rx * u + slant * ry * v
        yy = y + ry * v - slant * rx * u + bow * (0.41 - u * u)
        z = (
            0.87
            + 0.405
            - R
            + np.sqrt(R * R - xx * xx - yy * yy)
            + 0.022
            + 0.008 * np.cos(ar[:, None]) * np.sin(a)
        )
        return np.stack((xx, yy, z), -1).reshape(-1, 3)

    result = []
    for side in [-1, 1]:
        func = lambda f: make(f, side)
        o = make_strip(
            "Olhar    /    " + ("E" if side < 0 else "D"),
            func,
            25,
            28,
            ma or eye_ma,
            port,
            port.users_collection[0],
        )
        result.append(o)
    return result


def pose(f, hl, hr, body=None, chest=None):
    at(head, f, hl, hr)
    if body:
        at(B, f, *body)
    if chest:
        at(belly, f, *chest)


def gesture(f, arm, hand, bend, spread=0, thumb=None):
    at(elbow, f, rot=arm)
    at(wrist, f, rot=hand)
    for dg, parts in enumerate(digits):
        for k, p in enumerate(parts):
            a = bend(f, dg, k) if callable(bend) else bend
            if dg == 3 and thumb is not None:
                a = thumb
            v = a * (1.0 - 0.121 * dg) * (0.58 if k == 0 else 1.0)
            roll = spread * (dg - 1) if not k and dg != 3 else -0.13 * spread if dg == 3 else 0.0
            at(p, f, rot=(0, -v, roll))


def hinge(locs, rots):
    # A delayed curvature along the trailing threads, expressed in the bell's moving frame.
    M = 11
    arm = bpy.data.armatures.new("Lume   /   advecção")
    rig = create("Lume   /   correnteza", arm, FX, lume)
    rig.show_in_front = False
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    prev = None
    names = []
    for i in range(M):
        name = "Âncora" if i == 0 else "Arrasto %02d" % i
        names.append(name)
        bone = arm.edit_bones.new(name)
        bone.head = (0, 0, 1.21 if not i else -0.30 - 0.51 * (i - 1))
        bone.tail = (0, 0, -0.30 - 0.51 * i)
        if prev:
            bone.parent = prev
            bone.use_connect = True
        prev = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.select_set(False)
    for o in lume_parts:
        if not ("Filamentos" in o.name or "Rendas" in o.name):
            continue
        z = arr_pts(o.data.vertices)[:, 2]
        steps = np.clip(np.rint(((-z - 0.30) / 0.51 + 0.5) * 40), 0, (M - 1) * 40).astype("i")
        for i, n in enumerate(names):
            g = o.vertex_groups.new(name=n)
            w = 40 - np.abs(steps - i * 40)
            for q in range(1, 41):
                idx = np.flatnonzero(w == q).tolist()
                if idx:
                    g.add(idx, q / 40, "REPLACE")
        md = o.modifiers.new("Inércia da água", "ARMATURE")
        md.object = rig
        md.use_deform_preserve_volume = True
    for f in frames(2):
        base_rot = Euler(rots(f)).to_quaternion()
        prior = Quaternion((1, 0, 0, 0))
        for i, n in enumerate(names[1:], 1):
            when = f - (1.5 * i + 0.093 * i * i) * globals().get("lag_scale", lambda t: 1.0)(f)
            sample = Euler(rots(when)).to_quaternion()
            vel = (V(locs(when + 1.8)) - V(locs(when - 1.8))) * 0.26
            drift = V(
                (
                    0.023 * sin(f * 0.087 - i * 0.393),
                    0.021 * cos(f * 0.126 + i * 0.78),
                    0.008 * cos(f * 0.11),
                )
            ) * min(i, 4)
            to = sample @ V((0, 0, -1)) - vel * 3.3 + drift
            if "tail_steer" in globals():
                to = tail_steer(f, i, to)
            local = base_rot.inverted() @ to.normalized()
            q = V((0, 0, -1)).rotation_difference(local)
            q = q.slerp(Quaternion((1, 0, 0, 0)), 0.13 + 0.27 * exp(-i))
            p = rig.pose.bones[n]
            p.rotation_mode = "QUATERNION"
            b = arm.bones[n].matrix_local.to_quaternion()
            turn = b.inverted() @ prior.inverted() @ q @ b
            put(p, "rotation_quaternion", turn, f)
            prior = q
    linear(rig)
    return rig


def swim(locs, rots, phase, glow, sc=0.50, with_tail=True):
    # phase in cycles; physical shape-key weights are periodic cubic B-splines.
    global swim_at
    first = next(o for o in lume_parts if "Umbrela" in o.name)
    count = len(first.data.shape_keys.key_blocks) - 1
    keys = [o.data.shape_keys for o in lume_parts]
    points = np.asarray(
        [arr_pts(k.data)[-385:] for k in list(first.data.shape_keys.key_blocks)[1:]], "f"
    )

    def weights(f):
        now = phase(f) * count
        k = math.floor(now)
        b = now - k
        return [
            ((k - 1) % count, (1 - b) ** 3 / 6),
            (k % count, (3 * b**3 - 6 * b**2 + 4) / 6),
            ((k + 1) % count, (1 + 3 * b + 3 * b * b - 3 * b**3) / 6),
            ((k + 2) % count, b**3 / 6),
        ]

    def rim(f, j):
        P = sum(points[k, j] * q for k, q in weights(f))
        return Xform(locs(f), rots(f), sc(f) if callable(sc) else sc) @ V(P)

    swim_at = rim
    for ks in keys:
        ks.animation_data_clear()
    animated = []
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data and m.name[:2] in ["02", "03", "04", "05"]:
            tree = m.node_tree
            node = next(z for z in tree.nodes if z.type == "VALUE" and "bioluminescente" in z.label)
            val = node.outputs[0]
            init = val.default_value
            tree.animation_data_clear()
            animated.append((val, init, tree))
    cols = [(o, np.array(o.color[:3]), o.color[3]) for o in lume_parts]
    last = set()
    for f in frames():
        at(lume, f, locs(f), rots(f), sc(f) if callable(sc) else sc)
        weightsF = dict(weights(f))
        current = set(weightsF)
        for k in current | last:
            for ks in keys:
                block = ks.key_blocks[k + 1]
                if k not in last and f > 1:
                    put(block, "value", 0.0, f - 1)
                put(block, "value", weightsF.get(k, 0), f)
        last = current
        for val, init, tree in animated:
            socket(val, init + phase(f) * tau, f)
        for o, co, a in cols:
            g = glow(f, o.name)
            if not isinstance(g, (list, tuple, np.ndarray)):
                g = (g, g, g)
            put(o, "color", (*(co * np.asarray(g)), a), f)
        L = get("Lume")
        at(L, f, V(locs(f)) + V((-0.038, -0.114, 0.034)))
        loglow = glow(f, "luz")
        intensity = sum(loglow) / 3 if isinstance(loglow, (list, tuple, np.ndarray)) else loglow
        put(L.data, "energy", 6.6 * intensity**1.8, f)
    for ks in keys:
        linear(ks)
    for val, init, tree in animated:
        linear(tree)
    if with_tail:
        hinge(locs, rots)
    elapsed("Lume")
    return rim


def warp_ring(pin, tip, radius, thickness, ma, gradient=None):
    # narrow contact halo along a slightly offset spherical cap
    R = (0.767**2 + 0.449**2) / 0.898
    v = V(pin)
    n = (v - V((0, 0, 0.879 + 0.449 - R))).normalized()
    a = n.cross(V((0, 1, 0))).normalized()
    b = n.cross(a)
    nt = 85

    def coords(f):
        r = radius(f)
        t = thickness(f)
        vs = []
        for q in np.linspace(0, tau, nt):
            for w in [-1, 1]:
                c = (r + t * w) * (a * cos(q) + b * sin(q))
                vs.append(tuple(v + c + n * (sqrt(R * R - c.length_squared) - R + 0.004)))
        return vs

    o = make_mesh("Ondulação   /   contato", coords(1), quadstrip(nt, 2, False), ma, port, FX)
    return bake_shape(o, coords, 1)


def change_lamp(f, k=1, red=1):
    socket(shader_arg(shine, "EMISSION", 1), 13.0 * k, f)
    put(get("Lanterna").data, "energy", 4.25 * k, f)
    # match the diffusion card to bulb energy
    fog = mat("Lanterna   /   névoa")
    ssock = find(fog, "MAP_RANGE").inputs[3]
    socket(ssock, 0.127 * k, f)
    socket(shader_arg(shine, "EMISSION", 0), (1.0, 0.246 * red, 0.0189 * red, 1.0), f)


def animate_cable(rim, headmat, bellpos, reached, contact, peel, detach):
    target = V((0.633, -0.536, 1.891))
    idx = min(range(385), key=lambda j: (rim(contact, j) - target).length)
    R = (0.767**2 + 0.449**2) / 0.898
    x = 0.514
    y = 0.08
    pin0 = V((x, y, 0.879 + 0.449 - R + sqrt(R**2 - x * x - y * y) + 0.009))
    pin = lambda f: headmat(f) @ pin0
    say(("linhas", idx, pin(contact), rim(contact, idx)))

    def wavy(f, v):
        tip = rim(f, idx)
        # The tip unfurls, sticks to the porthole, then peels off with added drag.
        # Hold the free end away from the surface until the last seven frames.
        approach = 0.72 * step(f, reached, contact - 6) + 0.28 * step(f, contact - 6.75, contact)
        amount = approach * step(f, detach, peel)
        lag = clamp((f - peel) / (detach - peel))
        released = V((0.153 + 0.225 * sin(0.149 * f), -0.095, -0.54 + 0.103 * cos(0.181 * f)))
        if f > peel:
            u = step(f, peel, peel + 11)
            released = V(
                (0.375 + 0.148 * cos(0.171 * f), 0.04, -0.194 + 0.091 * sin(f * 0.17))
            ).lerp(V((0.003, -0.036, -0.538)), step(f, detach, detach + 25))
        p = tip + released
        stop = pin(f)
        if f >= peel:
            stop = pin(peel).lerp(stop, 0.37)
        a = p.lerp(stop, amount)
        end = tip - a
        d1 = (
            a
            + end * 0.31
            + V(
                (
                    -0.199 * (1 - amount),
                    -0.041,
                    0.143 * amount + 0.078 * cos(0.165 * f) * (1 - amount),
                )
            )
        )
        d2 = (
            a
            + end * 0.745
            + V(
                (
                    0.178 * (1 - amount),
                    0.048,
                    -0.231 * amount + 0.085 * sin(0.27 * f) * (1 - amount),
                )
            )
        )
        v = np.asarray(v).reshape(-1, 1)
        pts = (
            (1 - v) ** 3 * np.array(a)
            + 3 * (1 - v) ** 2 * v * np.array(d1)
            + 3 * (1 - v) * v**2 * np.array(d2)
            + v**3 * np.array(tip)
        )
        pts[:, 2] += (
            (0.012 + 0.021 * (1 - amount))
            * np.sin(v[:, 0] * 10.33 - f * 0.31)
            * np.sin(v[:, 0] * pi)
        )
        return pts

    v = np.linspace(0, 1, 55)
    start = mat("Lume   /   ponta")
    line = make_strip(
        "Primeiro fio",
        lambda f: tube_pts(wavy(f, v), 0.00259 * (0.66 + 0.37 * v + 0.16 * np.cos(v * 54)), 6),
        55,
        6,
        start,
    )
    spark = emit("Estalo no vidro", (0.57, 0.89, 1.0), 14.0)
    ember = ball("Estalo", 1, spark, nu=22)
    led = get("Contato")
    hide(led, False)
    pathlight = light("Pulso   /   reflexo", (0.294, 0.84, 1.0), 0.31, 0.036, reflection=False)
    halo = emit("Sinal   /   primeira onda", (0.14, 0.52, 0.91), 1.0)
    halo2 = emit("Sinal   /   eco", (0.21, 0.7, 1), 1.0)
    for j, m in enumerate((halo, halo2)):
        delay = contact + 2.77 * j
        wave = warp_ring(
            pin0,
            None,
            lambda f: 0.005 + 0.219 * (1.0 - (1.0 - clamp((f - delay) / 13)) ** 1.5),
            lambda f: 0.0018 - j * 0.00046,
            m,
        )
        wave.visible_shadow = False
        for f in frames():
            u = step(f, delay, delay + 1.7) * step(f, delay + 12.0, delay + 2.0)
            socket(shader_arg(m, "EMISSION", 1), 1.72 * u * (1.0 - 0.53 * j), f)
        visible_at(wave, False, 1)
        visible_at(wave, True, math.ceil(delay))
        visible_at(wave, False, math.ceil(delay + 12))
    for f in frames():
        join = env(f, contact - 1.15, contact + 0.7, peel, peel + 3.5)
        bang = hit(f, contact + 1, 1.44)
        at(ember, f, pin(f), scale=0.00003 + 0.012 * join + 0.008 * bang)
        at(led, f, pin(f) + V((0.031, -0.028, 0.002)))
        put(led.data, "energy", 0.037 * join + 0.32 * bang, f)
        socket(shader_arg(spark, "EMISSION", 1), 7.4 * join + 57 * bang, f)
        socket(
            shader_arg(start, "EMISSION", 1),
            0.237
            + 1.142 * env(f, reached - 2, contact - 7, peel, detach)
            + 1.305 * join
            + bang * 4,
            f,
        )
        glow = env(f, contact - 0.6, contact + 2.4, contact + 10, contact + 15)
        tip = wavy(f, [step(f, contact, contact + 13)])[0]
        at(pathlight, f, tip)
        put(pathlight.data, "energy", 0.44 * glow, f)
    for j in range(14):
        a = ball("Comunicação", 1, spark, nu=10)
        vj = 0.028 + j * 0.071
        for f in frames():
            flash = hit(f, contact + vj * 12, 1.7)
            at(
                a,
                f,
                wavy(f, [vj])[0],
                scale=0.00003 + 0.0018 * env(f, reached, contact, peel, detach) + 0.0097 * flash,
            )
    elapsed("Toque")
