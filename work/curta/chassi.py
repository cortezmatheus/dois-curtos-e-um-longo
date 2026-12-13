"""Walk-cycle mechanisms for the wider angles. All rig links use baked transforms."""


def box(n, center, half, rad, ma, p=None, c=None, rot=(0, 0, 0)):
    pts = [
        (x * half[0], y * half[1], z * half[2]) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)
    ]
    quads = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    g = make_mesh(n, pts, quads, ma, p, c)
    g.location = center
    g.rotation_euler = rot
    g.data.polygons.foreach_set("use_smooth", [False] * 6)
    if rad:
        m = g.modifiers.new("Curvatura", "BEVEL")
        m.width = rad
        m.segments = 4
        m.harden_normals = True
    return g


def pike(n, pts, r, ma, p=None, c=None, segments=6):
    cr = bpy.data.curves.new(n, "CURVE")
    cr.dimensions = "3D"
    cr.bevel_depth = r
    cr.bevel_resolution = 3
    cr.resolution_u = segments
    cr.use_fill_caps = True
    sp = cr.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for v, u in zip(sp.bezier_points, pts):
        v.co = u[:3]
        v.handle_left_type = "AUTO"
        v.handle_right_type = "AUTO"
        if len(u) > 3:
            v.radius = u[3]
    cr.materials.append(ma)
    return create(n, cr, c, p)


def back_panel():
    c = collection("10    /    Bento   •   lastro")
    panel = create("Compressor   /   tampa", None, c, belly, (0, 0.899, -0.018), (-pi / 2, 0, 0))
    drum("Compressor   /   borracha", 0.413, 0.163, dark, panel, (0, 0, 0.031), bevel=0.052, c=c)
    drum("Compressor   /   bronze", 0.358, 0.179, brass, panel, (0, 0, 0.064), bevel=0.044, c=c)
    drum("Compressor   /   escuro", 0.269, 0.156, darkmetal, panel, (0, 0, 0.113), bevel=0.048, c=c)
    ring("Compressor   /   cobre", 0.285, 0.012, edge, panel, (0, 0, 0.167), c=c)
    for j in range(9):
        ang = j * tau / 9
        drum(
            "Fenda",
            0.021,
            0.026,
            edge,
            panel,
            (0.322 * cos(ang), 0.322 * sin(ang), 0.149),
            bevel=0.006,
            nu=24,
            c=c,
        )
    for j in range(-2, 3):
        L = sqrt(0.199**2 - (0.072 * j) ** 2)
        box("Veneziana", (0, 0.072 * j, 0.19), (L, 0.016, 0.012), 0.011, black, panel, c)
        box(
            "Veneziana   /   aba",
            (0, 0.072 * j - 0.013, 0.204),
            (L, 0.012, 0.013),
            0.009,
            brass,
            panel,
            c,
        )
    for i in (-1, 1):
        for j in range(3):
            drum(
                "Abraçadeira",
                0.058,
                0.041,
                brass,
                belly,
                (i * 0.602, 0.774, 0.337 - 0.247 * j),
                (-pi / 2, 0, -i * 0.682),
                bevel=0.01,
                nu=32,
                c=c,
            )
        lines = [
            (i * 0.548, 0.555, 0.461),
            (i * 0.82, 0.72, 0.445),
            (i * 0.714, 1.009, 0.053),
            (i * 0.454, 1.112, -0.42),
            (i * 0.21, 0.919, -0.46),
            (i * 0.35, 0.681, -0.288),
        ]
        pike("Duto   /   respiro", lines, 0.069, dark, belly, c)
        ring("Pega", 0.106, 0.022, edge, belly, (i * 0.548, 0.558, 0.439), c=c)
    drum("Lastro   /   chumbo", 0.691, 0.128, dark, belly, (0, 0, -0.699), bevel=0.038, c=c)
    ring("Lastro   /   cinta", 0.691, 0.038, brass, belly, (0, 0, -0.666), c=c)
    return c


class Leg:
    H = 0.365

    def __init__(self, i):
        self.i = i
        name = "Direita" if i > 0 else "Esquerda"
        self.c = c = collection("10    /    Perna   •   " + name)
        self.thigh = u = create("Quadril   /   " + name, None, c, B)
        self.shin = v = create("Joelho   /   " + name, None, c, B)
        self.boot = w = create("Bota   /   " + name, None, c, B)
        self.J = ball("Fêmur   /   mancal", 0.242, darkmetal, u, c=c)
        # Along positive local z, with local x toward the side.
        drum("Fêmur   /   eixo", 0.173, 0.697, dark, u, (0, 0, 0.354), bevel=0.049, nu=42, c=c)
        drum("Fêmur   /   latão", 0.228, 0.226, brass, u, (0, 0, 0.186), bevel=0.04, nu=42, c=c)
        drum(
            "Fêmur   /   carenagem", 0.228, 0.205, yellow, u, (0, 0, 0.293), bevel=0.04, nu=42, c=c
        )
        ring("Fêmur   /   anel", 0.223, 0.018, edge, u, (0, 0, 0.33), nu=42, c=c)
        for j in range(7):
            ring("Fole   /   perna", 0.175, 0.022, dark, u, (0, 0, 0.398 + 0.043 * j), nu=38, c=c)
        drum(
            "Articulação   /   joelho",
            0.211,
            0.449,
            brass,
            v,
            rot=(0, pi / 2, 0),
            bevel=0.042,
            nu=48,
            c=c,
        )
        drum(
            "Articulação   /   bucha",
            0.158,
            0.502,
            dark,
            v,
            rot=(0, pi / 2, 0),
            bevel=0.017,
            nu=40,
            c=c,
        )
        for e in [-1, 1]:
            drum(
                "Articulação   /   rolamento",
                0.112,
                0.054,
                edge,
                v,
                (0.242 * e, 0, 0),
                (0, e * pi / 2, 0),
                0.016,
                36,
                c,
            )
            drum(
                "Articulação   /   parafuso",
                0.061,
                0.019,
                darkmetal,
                v,
                (0.273 * e, 0, 0),
                (0, e * pi / 2, 0),
                0.006,
                6,
                c,
            )
        lathe(
            "Canela   /   esmalte",
            [
                (0.105, 0.058),
                (0.17, 0.104),
                (0.203, 0.171),
                (0.218, 0.209),
                (0.244, 0.467),
                (0.241, 0.529),
                (0.211, 0.599),
                (0.118, 0.637),
            ],
            yellow,
            v,
            nu=54,
            c=c,
        )
        ring("Canela   /   cobre", 0.221, 0.019, brass, v, (0, 0, 0.224), nu=52, c=c)
        ring("Canela   /   borracha", 0.23, 0.017, darkmetal, v, (0, 0, 0.427), nu=52, c=c)
        drum("Canela   /   trava", 0.258, 0.058, brass, v, (0, 0, 0.506), bevel=0.012, nu=54, c=c)
        drum("Canela   /   pistão", 0.165, 0.256, dark, v, (0, 0, 0.638), bevel=0.018, nu=48, c=c)
        for j in range(3):
            ring(
                "Canela   /   condutor",
                0.174,
                0.014,
                edge if j == 0 else darkmetal,
                v,
                (0, 0, 0.58 + j * 0.051),
                nu=44,
                c=c,
            )
        cup = create("Bota   /   corpo", None, c, w, (0, -0.093, 0))

        def shell(n, pr, ma):
            vs = []
            nu = 56
            for z, r, h, dy in pr:
                for j in range(nu):
                    a = j * tau / nu
                    x, y = cos(a), sin(a)
                    vs.append(
                        (
                            r * math.copysign(abs(x) ** 0.729, x) * (1 - 0.083 * y),
                            h * math.copysign(abs(y) ** 0.737, y) + dy,
                            z,
                        )
                    )
            ps = quadstrip(len(pr), nu) + [
                tuple(reversed(range(nu))),
                tuple(range(nu * (len(pr) - 1), nu * len(pr))),
            ]
            return make_mesh(n, vs, ps, ma, cup, c)

        shell(
            "Bota   /   sola",
            [
                (0.038, 0.306, 0.473, 0),
                (0.052, 0.336, 0.499, 0),
                (0.099, 0.341, 0.51, 0),
                (0.167, 0.338, 0.507, 0),
                (0.182, 0.317, 0.492, 0),
            ],
            dark,
        )
        for j in range(7):
            y = j * 0.136 - 0.416
            box(
                "Bota   /   ranhura",
                (0, y, 0.037),
                (0.286 - 0.057 * (abs(y) / 0.43) ** 2, 0.05, 0.035),
                0.015,
                dark,
                cup,
                c,
            )
        shell(
            "Bota   /   proteção",
            [
                (0.133, 0.334, 0.501, 0),
                (0.145, 0.345, 0.519, 0),
                (0.184, 0.339, 0.511, 0),
                (0.199, 0.322, 0.487, 0),
            ],
            brass,
        )
        shell(
            "Bota   /   biqueira",
            [
                (0.168, 0.31, 0.482, 0),
                (0.241, 0.303, 0.478, 0.002),
                (0.304, 0.291, 0.441, 0.019),
                (0.342, 0.274, 0.393, 0.047),
                (0.392, 0.236, 0.299, 0.088),
                (0.421, 0.219, 0.226, 0.099),
                (0.423, 0.167, 0.21, 0.107),
            ],
            yellow,
        )
        ball("Bota   /   junta", 0.196, dark, w, (0, 0, self.H + 0.024), c=c)
        ring("Bota   /   malha", 0.203, 0.019, edge, w, (0, 0, 0.434), c=c)
        for j in (-1, 1):
            for k in [-0.279, -0.046, 0.171]:
                x = 0.289 if k < 0 else 0.277
                drum(
                    "Bota   /   rebite",
                    0.028,
                    0.047,
                    edge,
                    cup,
                    (x * j, k, 0.236),
                    rot=(0, pi / 2 * j, 0),
                    bevel=0.004,
                    nu=24,
                    c=c,
                )
        box(
            "Bota   /   trava frontal",
            (0, -0.465, 0.241),
            (0.106, 0.026, 0.029),
            0.014,
            edge,
            cup,
            c,
        )

    def pose(self, f, hip, foot, angle, forward, outside):
        hip = V(hip)
        foot = V(foot)
        ankle = foot + Euler(angle).to_quaternion() @ V((0, 0, self.H))
        direction = ankle - hip
        d = direction.length
        ori = direction.normalized()
        pole = (V(forward) + self.i * 0.128 * V(outside)).normalized()
        pole = (pole - ori * pole.dot(ori)).normalized()
        a = 0.743
        b = 0.759
        q = (d * d + a * a - b * b) / (2 * d)
        center = hip + q * ori + sqrt(max(0.005, a * a - q * q)) * pole
        for ob, p, q, L in [(self.thigh, hip, center, 0.745), (self.shin, center, ankle, 0.757)]:
            posequat(ob, f, p, z_align(q - p, outside))
            at(ob, f, scale=(1, 1, (q - p).length / L))
        at(self.boot, f, loc=foot, rot=angle)

    def finish(self):
        for o in (self.thigh, self.shin, self.boot):
            linear(o)


def forward_axis(yaw):
    return V((sin(yaw), -cos(yaw), 0)), V((cos(yaw), sin(yaw), 0))


def hip(cm, j):
    return cm @ V((0.407 * j, 0, -0.614))


def boots_station(legs, f, cm, center, yaw, floor, spread=0.451, ahead=0.073):
    fw, sd = forward_axis(yaw)
    for i, k in legs.items():
        p = V(center) + sd * spread * i + fw * (ahead * i + 0.044)
        p.z = floor
        k.pose(f, hip(cm, i), p, (0, 0, yaw + i * 0.157), fw, sd)


def restlimb(hand, f, cm, yaw, height=-0.346, forward=0.137, open=0.469):
    i = hand.side
    fw, sd = forward_axis(yaw)
    hand.curl(f, open, 0.022)
    q = Euler((0, 0, yaw)).to_quaternion() @ Euler((0.034, 1.913 * i, 0.064 * i)).to_quaternion()
    wrist = (
        cm.translation
        + sd * (1.254 + 0.035 * sin(0.134 * f + 0.531 * i)) * i
        + forward * fw
        + V((0, 0, height - 0.537))
    )
    hand.arm(
        f,
        shoulder(cm, i),
        wrist,
        q,
        0.314 * i * sd - 0.967 * fw - 0.485 * Z3,
        sd * i,
        mirror=(-1, 1, 1) if i < 0 else None,
    )
