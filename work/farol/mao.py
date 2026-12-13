"""Bento's offered hand. Authored at rest in the coordinate space of parent."""

import bpy
from math import sin, cos, pi, tau
from mathutils import Vector as V, Matrix


def build(scene, parent, brass, yellow, dark, edge):
    """Link the right mechanical arm. Return a free wrist pivot controlling the hand."""
    C = bpy.data.collections.new("Gesto   •   Braço e mão")
    scene.collection.children.link(C)
    F = bpy.data.collections.new("Falanges   •   Dedos")
    P = bpy.data.collections.new("Mancais   •   Punho e palma")
    A = bpy.data.collections.new("Fole   •   Manga")
    for sub in [A, P, F]:
        C.children.link(sub)
    sub = A
    origin = {parent: V((0, 0, 0))}
    Z = V((0, 0, 1))
    X = V((1, 0, 0))
    Y = V((0, 1, 0))

    def link(n, data, loc, par):
        o = bpy.data.objects.new(n, data)
        sub.objects.link(o)
        o.parent = par
        o.location = V(loc) - origin[par]
        return o

    def pivot(n, pos, par, size=0.052):
        o = link(n, None, pos, par)
        o.empty_display_size = size
        origin[o] = V(pos)
        return o

    def surf(n, par, pos, ma, vs, fs):
        m = bpy.data.meshes.new(n)
        m.from_pydata(vs, [], fs)
        m.materials.append(ma)
        m.update()
        m.polygons.foreach_set("use_smooth", [True] * len(fs))
        return link(n, m, pos, par)

    def linkrings(n, par, pos, ma, vs, sides):
        rings = len(vs) // sides
        fs = []
        for j in range(rings - 1):
            for i in range(sides):
                k = i + j * sides
                l = (i + 1) % sides + j * sides
                fs.append((k, l, l + sides, k + sides))
        fs.extend([tuple(reversed(range(sides))), tuple(range(len(vs) - sides, len(vs)))])
        o = surf(n, par, pos, ma, vs, fs)
        o.data.polygons[-2].use_smooth = False
        o.data.polygons[-1].use_smooth = False
        return o

    def lat(n, par, P, axis, ma, profile, sides=28):
        vs = [
            (r * cos(i * tau / sides), r * sin(i * tau / sides), z)
            for z, r in profile
            for i in range(sides)
        ]
        o = linkrings(n, par, P, ma, vs, sides)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Z.rotation_difference(V(axis).normalized())
        return o

    def drum(n, par, P, axis, R, t, ma, b=0.005, sides=24):
        t = t * 0.5
        b = min(t * 0.95, R * 0.89, b)
        profile = [
            (-t, R - b),
            (-t + 0.294 * b, R - 0.294 * b),
            (-t + b, R),
            (t - b, R),
            (t - 0.294 * b, R - 0.294 * b),
            (t, R - b),
        ]
        return lat(n, par, P, axis, ma, profile, sides)

    orb_cache = {}

    def orb(n, par, P, r, ma, small=False):
        key = (ma, small)
        if key not in orb_cache:
            j = 6 if small else 10
            profile = [
                (sin(i * pi / (2 * j)), max(0.00001, cos(i * pi / (2 * j))))
                for i in range(-j, j + 1)
            ]
            o = lat(n, par, P, Z, ma, profile, j * 2)
            orb_cache[key] = o.data
        else:
            o = link(n, orb_cache[key], P, par)
        o.scale = (r,) * 3 if type(r) in (int, float) else r
        return o

    def slotted(n, par, P, axis, r, ang=0.53, ma=None):
        # Cut a fine dark slot across the domed head.
        a = V(axis).normalized()
        drum(n, par, P, a, r, r * 0.47, ma or edge, r * 0.11, 18)
        u = a.cross(Z if abs(a.z) < 0.9 else X).normalized()
        v = a.cross(u)
        q = u * cos(ang) + v * sin(ang)
        o = orb("Rasgo", par, V(P) + a * r * 0.241, (r * 0.76, r * 0.093, r * 0.021), dark, True)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Matrix((q, a.cross(q), a)).transposed().to_quaternion()

    # A soft, curved bellows from the hidden shoulder to the knuckle of the elbow.
    shoulder = V((-0.655, 0.352, 0.685))
    elbow = V((-0.28, 0, 0.15))
    wrist = V((0.085, -0.25, 0.825))
    start = V((-0.449, 0.304, 0.543))
    end = V((-0.50, 0.063, 0.212))

    def spline(t):
        return (
            (1 - t) ** 3 * shoulder
            + 3 * (1 - t) ** 2 * t * start
            + 3 * t * t * (1 - t) * end
            + t**3 * elbow
        )

    vs = []
    for j in range(127):
        t = j / 126
        c = spline(t)
        a = (spline(t + 0.001) - spline(t - 0.001)).normalized()
        u = a.cross(Y).normalized()
        v = a.cross(u)
        radius = 0.141 + 0.023 * ((1 + cos(14 * tau * t)) * 0.5) ** 0.53
        for i in range(32):
            ang = tau * i / 32
            vs.append(c + (u * cos(ang) + v * sin(ang)) * radius - shoulder)
    linkrings("Fole   •   Borracha estriada", parent, shoulder, dark, vs, 32)
    for j in [1, 5, 9, 13]:
        t = j / 14
        a = (spline(t + 0.01) - spline(t - 0.01)).normalized()
        drum("Braçadeira", parent, spline(t), a, 0.165, 0.011, brass, 0.003, 32)
    orb("Cotovelo", parent, elbow, 0.188, dark)
    A0 = pivot("Cotovelo   •   Articulação", elbow, parent, 0.132)
    d = (wrist - elbow).normalized()
    L = (wrist - elbow).length
    # Local sleeve azimuth zero faces the camera.
    f = (-Y + d.y * d).normalized()
    y = d.cross(f)

    def az(t):
        return f * cos(t) + y * sin(t)

    def axial(v):
        return elbow + d * v

    drum("Eixo do cotovelo", A0, elbow, f, 0.151, 0.413, brass, 0.027, 40)
    drum("Coroa", A0, elbow + f * 0.212, f, 0.103, 0.022, dark, 0.005, 32)
    slotted("Pino", A0, elbow + f * 0.222, f, 0.083, 0.64)
    lat(
        "Manga   •   Esmalte torneado",
        A0,
        elbow,
        d,
        yellow,
        [
            (0.036, 0.097),
            (0.058, 0.174),
            (0.088, 0.204),
            (0.114, 0.219),
            (0.174, 0.219),
            (0.392, 0.185),
            (0.427, 0.182),
            (0.455, 0.175),
            (0.478, 0.158),
            (0.494, 0.132),
            (0.497, 0.113),
        ],
        48,
    )
    for offset, r, h, ma in [
        (0.089, 0.224, 0.056, brass),
        (0.13, 0.223, 0.017, edge),
        (0.16, 0.222, 0.009, brass),
        (0.41, 0.187, 0.009, brass),
        (0.466, 0.184, 0.057, brass),
        (0.499, 0.175, 0.012, edge),
    ]:
        drum("Cinta da manga", A0, axial(offset), d, r, h, ma, 0.007, 40)
    for j in range(9):
        a = az(j * tau / 9)
        slotted("Parafuso de cinta", A0, axial(0.463) + a * 0.185, a, 0.016, j * 1.376)
    # Narrow brass spine fastened to the enamel sleeve.
    n = az(-0.67)
    for t, r0 in [(0.19, 0.219), (0.376, 0.189)]:
        slotted("Rebite", A0, axial(t) + n * r0, n, 0.014, 1.216)
    a = axial(0.16) + n * 0.218
    b = axial(0.408) + n * 0.18
    drum("Friso", A0, (a + b) * 0.5, b - a, 0.008, (a - b).length, brass, 0.002, 14)
    drum("Cilindro hidráulico", A0, axial((0.504 + L) / 2), d, 0.105, L - 0.466, dark)
    for j in range(5):
        z = 0.531 + j * 0.044
        drum("Gomo", A0, axial(z), d, 0.148 - j * 0.004, 0.034, dark, 0.014, 36)
        if j % 2 == 0:
            drum(
                "Anel de vedação",
                A0,
                axial(z + 0.004),
                d,
                0.149 - j * 0.004,
                0.011,
                brass,
                0.004,
                32,
            )
    drum("Encaixe", A0, wrist - d * 0.052, d, 0.134, 0.079, brass, 0.013, 36)
    sub = P
    W = pivot("Punho   •   Inclinação", wrist, A0, 0.14)
    orb("Rótula", W, wrist, 0.133, dark)
    drum("Transmissão", W, wrist, -Y, 0.091, 0.276, brass, 0.013)
    drum("Junta", W, wrist - Y * 0.139, -Y, 0.072, 0.016, dark)
    slotted("Cavilha", W, wrist - Y * 0.153, -Y, 0.048, 0.93)
    # Curved palm. A slightly cambered bronze cup hugs a flexible black inner bladder.
    pc = V((0.293, -0.292, 0.901))
    a = V((1, -0.168, 0.314)).normalized()
    b = (Y - a * (Y.dot(a))).normalized()
    b = b * cos(0.203) + a.cross(b) * sin(0.203)
    c = a.cross(b)

    def hand(x, y, z):
        return pc + x * a + y * b + c * (z + 0.024 * (x / 0.19) ** 2 + 0.042 * (y / 0.19) ** 2)

    drum("Encaixe   •   Palma", W, wrist + a * 0.074, a, 0.117, 0.071, brass, 0.021, 32)
    drum("Filete de latão", W, wrist + a * 0.053, a, 0.14, 0.014, edge, 0.004, 32)

    def shell(name, ma, R, D, Z, offset):
        rings = [
            (-1, 0.05),
            (-1, 0.35),
            (-1, 0.625),
            (-1, 0.816),
            (-0.893, 0.914),
            (-0.698, 0.966),
            (-0.35, 0.997),
            (0.01, 1.0),
            (0.33, 0.99),
            (0.71, 0.966),
            (0.92, 0.91),
            (1, 0.821),
            (1, 0.625),
            (1, 0.35),
            (1, 0.05),
        ]
        vertices = []
        for h, rho in rings:
            for i in range(48):
                q = tau * i / 48
                u, v = cos(q), sin(q)
                x = R * rho * abs(u) ** 0.76 * (1 if u > 0 else -1)
                y = D * rho * abs(v) ** 0.74 * (1 if v > 0 else -1) * (0.866 + 0.159 * u)
                vertices.append(hand(x, y, h * Z + offset) - pc)
        linkrings(name, W, pc, ma, vertices, 48)

    shell("Palma   •   Junta flexível", dark, 0.2, 0.219, 0.057, 0.0)
    shell("Palma   •   Concha", brass, 0.194, 0.229, 0.041, -0.046)
    shell("Palma   •   Almofada", brass, 0.182, 0.216, 0.031, 0.047)
    for i in [-1, 0, 1]:
        xx = i * 0.058
        for j in range(9):
            start = hand(xx, (j - 4.5) * 0.022, 0.074)
            stop = hand(xx, (j - 3.5) * 0.022, 0.074)
            drum(
                "Nervura de aderência",
                W,
                (start + stop) * 0.5,
                stop - start,
                0.0116,
                (stop - start).length + 0.002,
                dark,
                0.00035,
                12,
            )
            if j == 0:
                orb("Remate", W, start, 0.0115, dark, True)
            if j == 8:
                orb("Remate", W, stop, 0.0115, dark, True)
    # Metal heels protect the soft inner lining.
    for k in [-1, 1]:
        slotted(
            "Rebite da concha",
            W,
            hand(k * 0.091, -0.158 - k * 0.018, -0.043),
            -b,
            0.019,
            0.65 + k * 0.538,
        )
    # Three fingers and an opposable thumb. The back fingers rise higher in projection.
    sub = F
    digits = [
        (
            "Mínimo",
            0.054,
            [
                (0.399, -0.43, 0.916),
                (0.509, -0.460, 0.946),
                (0.618, -0.493, 1.006),
                (0.706, -0.506, 1.12),
            ],
        ),
        (
            "Médio",
            0.058,
            [
                (0.426, -0.294, 0.949),
                (0.554, -0.30, 0.996),
                (0.648, -0.308, 1.094),
                (0.69, -0.303, 1.232),
            ],
        ),
        (
            "Indicador",
            0.054,
            [
                (0.427, -0.159, 1.004),
                (0.531, -0.108, 1.073),
                (0.598, -0.086, 1.18),
                (0.614, -0.079, 1.316),
            ],
        ),
        (
            "Polegar",
            0.066,
            [
                (0.227, -0.163, 0.93),
                (0.31, -0.084, 1.022),
                (0.355, -0.094, 1.124),
                (0.443, -0.141, 1.224),
            ],
        ),
    ]
    for k, (name, r, points) in enumerate(digits):
        p = W
        for j in range(3):
            q = V(points[j])
            end = V(points[j + 1])
            h = (end - q).length
            e = (end - q).normalized()
            n = (-Y + e.y * e).normalized()
            p = pivot(name + "   •   " + str(j + 1), q, p, 0.048)
            R = r * (1 - j * 0.05)
            orb(name + "   •   Junta", p, q, R * 0.983, dark)
            drum("Tambor", p, q, n, R * 0.744, R * 2.06, brass, R * 0.121, 20)
            drum("Arruela", p, q + n * R * 1.029, n, R * 0.527, R * 0.1, dark, R * 0.046, 20)
            slotted("Eixo polido", p, q + n * R * 1.088, n, R * 0.355, k * 0.75 + j * 0.94)
            if j == 2:
                profile = [
                    (0.30, 0.649),
                    (0.39, 0.835),
                    (0.48, 0.911),
                    (0.53, 0.923),
                    (0.64, 0.918),
                    (0.75, 0.861),
                    (0.86, 0.735),
                    (0.937, 0.512),
                    (0.987, 0.266),
                    (1, 0.033),
                ]
            else:
                profile = [
                    (0.155, 0.712),
                    (0.214, 0.876),
                    (0.28, 0.938),
                    (0.391, 0.953),
                    (0.625, 0.929),
                    (0.742, 0.884),
                    (0.83, 0.74),
                ]
            lat(name + "   •   Falange", p, q, e, brass, [(h * u, R * w) for u, w in profile], 26)
            drum(
                "Anel do dedo",
                p,
                q + e * h * (0.451 if j == 2 else 0.284),
                e,
                R * (0.938 if j == 2 else 0.951),
                0.009,
                edge,
                0.0023,
                22,
            )
    return W
