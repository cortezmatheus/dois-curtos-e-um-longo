"""Bento's reaching pose. All positions in the rest frame of B. The forearm can telescope."""

Z3 = V((0, 0, 1))
X3 = V((1, 0, 0))
Y3 = V((0, 1, 0))


def posequat(ob, f, location, q):
    if ob.rotation_mode != "QUATERNION":
        ob.rotation_mode = "QUATERNION"
    if q.dot(ob.rotation_quaternion) < 0:
        q = -q
    at(ob, f, location)
    put(ob, "rotation_quaternion", q, f)


def z_align(d, front=V((0, -1, 0))):
    z = V(d).normalized()
    x = (V(front) - z * z.dot(V(front))).normalized()
    if x.length < 0.01:
        x = z.cross(Y3).normalized()
    return Matrix((x, z.cross(x), z)).transposed().to_quaternion()


def echo(original, par, prefix, coll):
    out = {}

    def rr(source, destination):
        n = source.copy()
        n.name = prefix + "   /   " + n.name
        coll.objects.link(n)
        n.parent = destination
        n.animation_data_clear()
        out[source] = n
        for q in source.children:
            rr(q, n)
        return n

    return rr(original, par), out


class Hand:
    def __init__(self, left=False):
        self.left = left
        self.side = -1 if left else 1
        self.tag = "Esquerda" if left else "Direita"
        self.c = c = collection("09    /    Braço   •   " + self.tag)
        if left:
            hide_tree(get("Ombro esquerdo"))
            self.h, map0 = echo(wrist, B, "E", c)
            self.ds = [[map0[d] for d in dd] for dd in digits]
            self.e, map1 = echo(elbow, B, "E", c)
        else:
            wrist.parent = B
            self.h = wrist
            self.ds = digits
            self.e = elbow
            for o in list(group("Fole   •   Manga").objects):
                if o.parent == B and o != elbow:
                    hide(o)
            ball("Cotovelo   /   centro", 0.185, dark, elbow, c=c)
        self.tip = next(o for o in self.ds[2][2].children if "Falange" in o.name)
        self.tipp = arr_pts(self.tip.data.vertices)
        self.rest = V((0.365, -0.25, 0.675))
        self.orient = z_align(self.rest)
        self.s = create("Ombro   /   " + self.tag, None, c, B)
        self.u = create("Extensão   /   braço", None, c, self.s)
        self.l = create("Extensão   /   punho", None, c, B)
        self.p = create("Guia   /   pistão", None, c, B)
        ball("Ligação", 0.288, darkmetal, self.s, c=c)
        drum("Ombreira", 0.318, 0.226, brass, self.s, (0, 0, 0.128), bevel=0.035, nu=44, c=c)
        ring("Resguardo", 0.305, 0.016, edge, self.s, (0, 0, 0.194), nu=44, c=c)
        drum(
            "Proteção   /   ocre",
            0.267,
            0.304,
            yellow,
            self.s,
            (0, 0, 0.302),
            bevel=0.048,
            nu=48,
            c=c,
        )
        drum("Proteção   /   aro", 0.259, 0.035, brass, self.s, (0, 0, 0.425), bevel=0.006, c=c)
        ring("Fio", 0.257, 0.009, edge, self.s, (0, 0, 0.412), nu=44, c=c)
        pr = [(0.126, 0.0)]
        for t in np.linspace(0.0, 1.0, 161):
            pr.append((0.137 + 0.03 * (0.5 + 0.5 * cos(t * tau * 17)) ** 0.683, t))
        lathe("Fole   /   borracha", pr, dark, self.u, nu=36, c=c)
        for i in [2, 8, 14]:
            drum(
                "Faixa articulada",
                0.172,
                0.023,
                brass,
                self.u,
                (0, 0, i / 17),
                bevel=0.006,
                nu=36,
                c=c,
            )
        drum(
            "Haste   /   deslizante",
            0.101,
            1.0,
            edge,
            self.l,
            (0, 0, 0.49),
            bevel=0.015,
            nu=36,
            c=c,
        )
        for z in (0.27, 0.59, 0.88):
            drum(
                "Junta   /   extensível",
                0.116,
                0.044,
                darkmetal,
                self.l,
                (0, 0, z),
                bevel=0.006,
                nu=36,
                c=c,
            )
        drum(
            "Junta   /   punho de bronze",
            0.128,
            0.1,
            brass,
            self.p,
            (0, 0, -0.094),
            bevel=0.012,
            nu=36,
            c=c,
        )
        drum(
            "Junta   /   punho de borracha",
            0.126,
            0.04,
            dark,
            self.p,
            (0, 0, -0.039),
            bevel=0.009,
            nu=36,
            c=c,
        )

    def curl(self, f, bend, spread=0.0):
        for j, dd in enumerate(self.ds):
            for k, obj in enumerate(dd):
                v = (
                    bend(f, j, k)
                    if callable(bend)
                    else bend[j] if type(bend) in (list, tuple) else bend
                )
                a = v * (1.0 - 0.121 * j) * (0.58 if k == 0 else 1.0)
                at(obj, f, rot=(0, -a, spread * (j - 1) if not k and j != 3 else 0.0))

    def arm(self, f, shoulder, W, q, pole, front=(0, -1, 0), L1=0.928, L2=0.852, mirror=None):
        shoulder = V(shoulder)
        W = V(W)
        toward = W - shoulder
        d = toward.length
        to = toward.normalized()
        rt = (V(pole) - to * to.dot(V(pole))).normalized()
        ext = max(0, d - (L1 + L2) * 0.86)
        a = L1 + ext * 0.59
        b = L2 + ext * 0.41
        offset = (d * d + a * a - b * b) / (2 * d)
        J = shoulder + to * offset + rt * sqrt(max(0.003, a * a - offset * offset))
        upper = (J - shoulder).normalized()
        lower = (W - J).normalized()
        qu = z_align(upper, front)
        ql = z_align(lower, front)
        posequat(self.s, f, shoulder, qu)
        at(self.u, f, loc=(0, 0, 0.323), scale=(1.0, 1.0, max(0.015, a - 0.39)))
        posequat(self.e, f, J, ql @ self.orient.inverted())
        posequat(self.p, f, W, ql)
        posequat(self.l, f, J + 0.647 * lower, ql)
        at(self.l, f, scale=(1.0, 1.0, max(0.01, b - 0.643)))
        posequat(self.h, f, W, q)
        if mirror is not None:
            at(self.h, f, scale=mirror)

    def local(self, o):
        m = Matrix.Identity(4)
        while o != self.h:
            R = o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler
            m = Matrix.LocRotScale(o.location, R, o.scale) @ m
            o = o.parent
        return m

    def grip(self, q, pts=None, axis=2):
        # Lowest vertex of the rigid fingertip pad, in contact frame.
        m = np.array(q.to_matrix().to_4x4() @ self.local(self.tip))
        p = self.tipp @ m[:3, :3].T + m[:3, 3]
        on = p[:, axis] < p[:, axis].min() + 0.00017
        return V(p[on].mean(axis=0))

    def finish(self):
        for o in [self.h, self.s, self.u, self.e, self.p, self.l] + sum(self.ds, []):
            linear(o)


def headM(hl, hr):
    return Xform(hl, hr)


def chestM(bc, br):
    return Xform(bc, br)


def lampM(hl, hr):
    return headM(hl, hr) @ Matrix.Translation((0, 0, 1.065))


def shoulder(m, sd=1):
    return m @ V((sd * 0.902, 0, 0.126))


def lensPose(f, M, pos, aim, focus, lens, stop, roll=0):
    camera(f, M @ V(pos), M @ V(aim), lens, focus=M @ V(focus), stop=stop, roll=roll)


def offlume():
    hide_tree(lume)
    hide(get("Lume"))


def package_ocean(style=7):
    src("ambiente")
    ocean(N)
    src("refino")
    finish_metal(style)
    if s.name.startswith("02"):
        return
    # The reverse angle exposes the second earpiece.
    q, parts = echo(get("Comunicador"), head, "Receptor", head.users_collection[0])
    q.location.x *= -1.0
    q.rotation_euler.y = pi / 2
    for name in ("Luz   /   oficina submarina", "Máscara   /   luz nas ferragens"):
        grp = bpy.data.collections.get(name)
        if grp:
            for orig, dup in parts.items():
                if orig.name in grp.objects:
                    grp.objects.link(dup)


def lumen(t, low=0.0, high=1, after=0.0):
    a = Track(
        (-18, 0),
        (0, 0.013),
        (0.74, 0.878),
        (2, 1),
        (4, 0.866),
        (6.72, 0.033),
        (8, 0.015),
        (10, 0),
        (10.83, 0.092),
        (11.67, 0.951),
        (13, 1),
        (15.36, 0.817),
        (17.82, 0.014),
        (20, 0),
        (21.75, 0.062),
        (22.7, 0.919),
        (23.76, 1.094),
        (26.74, 0.961),
        (38.24, 1.013),
        (42.96, 0.866),
        (47, after),
        (55, after),
    )
    return low + (high - low) * a(t)
