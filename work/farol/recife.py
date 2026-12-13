"""Recife lateral para Dois Curtos e Um Longo. Sem dependências externas.
A câmera olha no sentido de +Y, a partir de (0,-7,2).
O relevo é parametrizado por coordenadas projetadas no plano y = 0.
"""

import bpy
from math import sin, cos, pi, tau, sqrt, exp
from mathutils import Vector
from random import Random


def build(scene):
    rnd = Random(19880421)
    U = rnd.uniform
    R = rnd.random
    V = Vector
    Z = V((0, 0, 1))
    X = V((1, 0, 0))
    Y = V((0, 1, 0))
    reef = bpy.data.collections.new("Recife  •  Floresta submarina")
    scene.collection.children.link(reef)

    def group(n):
        g = bpy.data.collections.new(n)
        reef.children.link(g)
        return g

    pedra = group("01  •  Afloramentos basálticos")
    flora = group("02  •  Laminárias")
    fauna = group("03  •  Colônias do recife")

    def mat(name, base, upper, scale, rough=0.48, coat=0.13, bump=0.12, glow=0, back=0):
        m = bpy.data.materials.new("Recife  /  " + name)
        m.diffuse_color = (*upper, 1)
        m.use_nodes = True
        node = m.node_tree.nodes
        wire = m.node_tree.links.new
        node.clear()

        def make(t, x, y):
            q = node.new("ShaderNode" + t)
            q.location = (x, y)
            return q

        if hasattr(m, "cycles"):
            m.cycles.emission_sampling = "NONE"
        b = make("BsdfPrincipled", 0, 0)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.25
        coord = make("TexCoord", -900, 0)
        noise = make("TexNoise", -675, 0)
        wire(coord.outputs["Object"], noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 4.6
        noise.inputs["Roughness"].default_value = 0.69
        ramp = make("ValToRGB", -390, 0)
        ramp.color_ramp.elements[0].position = 0.37
        ramp.color_ramp.elements[1].position = 0.66
        ramp.color_ramp.elements[0].color = (*base, 1)
        ramp.color_ramp.elements[1].color = (*upper, 1)
        wire(noise.outputs[0], ramp.inputs[0])
        wire(ramp.outputs[0], b.inputs["Base Color"])
        if glow > 0:
            wire(ramp.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = glow
        if bump:
            g = make("Bump", -272, -330)
            wire(noise.outputs[0], g.inputs["Height"])
            g.inputs["Strength"].default_value = bump
            g.inputs["Distance"].default_value = min(0.027, 0.45 / scale)
            wire(g.outputs[0], b.inputs["Normal"])
        out = make("OutputMaterial", 690, 0)
        if back:
            t = make("BsdfTranslucent", 31, -680)
            wire(ramp.outputs[0], t.inputs["Color"])
            w = make("MixShader", 395, 0)
            w.inputs[0].default_value = back
            wire(b.outputs[0], w.inputs[1])
            wire(t.outputs[0], w.inputs[2])
            wire(w.outputs[0], out.inputs[0])
        else:
            wire(b.outputs[0], out.inputs[0])
        return m

    stones = [
        mat("Basalto", (0.007, 0.013, 0.021), (0.106, 0.152, 0.135), 13, 0.52, 0.07, 0.55),
        mat("Crosta de algas", (0.013, 0.023, 0.022), (0.165, 0.134, 0.039), 9.8, 0.54, 0.06, 0.46),
        mat("Crosta ferrosa", (0.028, 0.018, 0.024), (0.173, 0.065, 0.044), 11.7, 0.49, 0.08, 0.51),
        mat(
            "Fragmentos calcários",
            (0.075, 0.071, 0.06),
            (0.425, 0.311, 0.176),
            13.2,
            0.42,
            0.19,
            0.35,
        ),
    ]
    leaves = [
        mat(
            "Laminária esmeralda",
            (0.013, 0.052, 0.032),
            (0.147, 0.241, 0.055),
            4.4,
            0.355,
            0.22,
            0.08,
            back=0.24,
        ),
        mat(
            "Laminária acobreada",
            (0.079, 0.047, 0.009),
            (0.31, 0.197, 0.021),
            3.52,
            0.30,
            0.22,
            0.065,
            back=0.29,
        ),
        mat(
            "Laminária azul",
            (0.007, 0.037, 0.038),
            (0.039, 0.124, 0.113),
            5.32,
            0.41,
            0.18,
            0.12,
            back=0.21,
        ),
        mat("Estipe", (0.07, 0.043, 0.016), (0.236, 0.142, 0.035), 7.1, 0.34, 0.19, 0.15),
    ]
    rose = mat(
        "Pólipo de seda",
        (0.235, 0.061, 0.053),
        (0.641, 0.264, 0.131),
        20.0,
        0.353,
        0.139,
        0.053,
        0.047,
        0.15,
    )
    foam = mat(
        "Ponta madrepérola",
        (0.456, 0.155, 0.078),
        (0.83, 0.506, 0.295),
        18.2,
        0.355,
        0.21,
        0.023,
        0.128,
        0.08,
    )
    crimson = mat(
        "Gorgônia vermelha",
        (0.128, 0.012, 0.009),
        (0.54, 0.087, 0.028),
        16.0,
        0.48,
        0.065,
        0.34,
        0.041,
    )
    shell = mat(
        "Esponja âmbar", (0.144, 0.051, 0.018), (0.441, 0.189, 0.048), 27, 0.62, 0.05, 0.41, 0.012
    )
    pore = mat(
        "Interior da esponja", (0.012, 0.006, 0.005), (0.063, 0.018, 0.008), 25, 0.60, 0.04, 0.35
    )
    limestone = mat(
        "Borda calcária", (0.124, 0.084, 0.053), (0.57, 0.312, 0.116), 25, 0.49, 0.066, 0.45, 0.055
    )
    grape = mat(
        "Esponja de ametista",
        (0.058, 0.024, 0.071),
        (0.254, 0.073, 0.152),
        22,
        0.46,
        0.119,
        0.26,
        0.015,
    )

    class Batch:
        def __init__(self, materials):
            self.verts = []
            self.faces = []
            self.idx = []
            self.materials = materials

        def face(self, face, idx):
            self.faces.append(face)
            self.idx.append(idx)

        def bake(self, name):
            me = bpy.data.meshes.new(name)
            me.from_pydata(self.verts, [], self.faces)
            for m in self.materials:
                me.materials.append(m)
            me.polygons.foreach_set("material_index", self.idx)
            me.polygons.foreach_set("use_smooth", [True] * len(self.faces))
            me.update()
            return me

        def tube(self, coords, radii, n, idx=0, end=None, wobble=0):
            start = len(self.verts)
            ref = X
            for j, p in enumerate(coords):
                d = (coords[min(j + 1, len(coords) - 1)] - coords[max(j - 1, 0)]).normalized()
                if abs(d.dot(ref)) > 0.94:
                    ref = Z if abs(d.z) < 0.87 else Y
                v = d.cross(ref).normalized()
                u = v.cross(d).normalized()
                ref = u
                for i in range(n):
                    a = tau * i / n
                    r = radii[j] * (1 + wobble * sin(a * 3 + j * 0.7))
                    self.verts.append(tuple(p + r * (u * cos(a) + v * sin(a))))
                    if j:
                        k = start + j * n + i
                        h = start + j * n + (i + 1) % n
                        self.face(
                            (k - n, h - n, h, k),
                            end if end is not None and j >= len(coords) - 2 else idx,
                        )
            self.face(
                tuple(start + (len(coords) - 1) * n + i for i in range(n)),
                idx if end is None else end,
            )

        def lump(self, loc, size, n, idx, rough=0.24, rot=None):
            k = len(self.verts)
            ph = U(-pi, pi)
            rings = n // 2 + 1
            for j in range(rings + 1):
                b = pi * (j + 0.005) / (rings + 0.01)
                for i in range(n):
                    a = (i + 0.12 * sin(j * 7)) * tau / n
                    x, y, z = sin(b) * cos(a), sin(b) * sin(a), -cos(b)
                    q = 1 + rough * (
                        0.46 * sin(5 * x + 4 * z + ph)
                        + 0.27 * sin(9 * y - 4 * x)
                        + 0.24 * cos(15 * x - 8 * z + 2 * y)
                        + 0.27 * cos(8 * x + 5 * z + ph)
                    )
                    pt = V((x * q * size[0], y * q * size[1], z * q * size[2]))
                    if rot:
                        pt = rot @ pt
                    self.verts.append(tuple(loc + pt))
                    if j:
                        h = k + j * n + i
                        m = k + j * n + (i + 1) % n
                        self.face((h - n, m - n, m, h), idx)

    def put(mesh, group, loc=(0, 0, 0), size=1.0, rot=(0, 0, 0)):
        o = bpy.data.objects.new(mesh.name, mesh)
        group.objects.link(o)
        o.location = loc
        o.rotation_euler = rot
        o.scale = (size,) * 3 if isinstance(size, (float, int)) else size
        return o

    def height(x, y):
        d = ((y - 2.99) / 1.03) ** 2
        hill = 1.46 * exp(-(((x - 3.46) / 1.47) ** 2)) + 0.61 * exp(-(((x + 3.443) / 0.935) ** 2))
        front = 0.02 + hill - 0.272 * min(2.57, d)
        billow = (
            0.056 * sin(3.4 * x - 2 * y)
            + 0.062 * cos(5.8 * x + 3.35 * y)
            + 0.053 * cos(9.6 * x + y * 3)
            + 0.034 * sin(14 * x - 11 * y)
            + 0.029 * sin(23 * x + 9.83 * y)
            + 0.02 * cos(19 * x - 21 * y)
        )
        return front + billow

    def proj(x, y, z):
        f = 1 + y / 7
        return V((x * f, y, 2 + (z - 2) * f))

    def ground(x, y, offset=0):
        return proj(x, y, height(x, y) + offset)

    g = Batch(stones)
    for far, nx, ny in [(False, 161, 56), (True, 72, 20)]:
        off = len(g.verts)
        for j in range(ny):
            y = (3.91 if far else 1.65) + (1.59 if far else 2.48) * j / (ny - 1)
            for i in range(nx):
                x = -3.67 + 7.34 * i / (nx - 1)
                z = height(x, y)
                if far:
                    z += min(1.0, (y - 3.91) * 1.5) * (0.422 + 0.17 * sin(3 * x - 1.4 * y))
                elif not j:
                    z -= 1.0
                g.verts.append(tuple(proj(x, y, z)))
                if i and j:
                    k = off + j * nx + i
                    self_idx = 0 if sin(x * 5.78 - 4 * y) + sin(13 * x + 2 * y) < 0.87 else 1
                    g.face((k - 1 - nx, k - nx, k, k - 1), self_idx)
    put(g.bake("Escarpas"), pedra)

    # Rock, shingle and crust collections share a small set of meshes.
    trunks = []
    for i in range(12):
        g = Batch(stones)
        idx = [0, 1, 2, 0, 0, 1][i % 6]
        g.lump(V((0, 0, 0)), (1, U(0.72, 1.14), U(0.54, 0.931)), 16, idx, U(0.16, 0.32))
        for _ in range(5):
            a = U(0, tau)
            b = U(0.2, 1.26)
            m = U(0.114, 0.28)
            g.lump(
                V((cos(a) * cos(b) * 0.87, sin(a) * cos(b) * 0.87, 0.59 * sin(b))),
                (m, m * 0.8, m * 0.94),
                7,
                rnd.choice([0, idx]),
                0.3,
            )
        trunks.append(g.bake("Basalto fissurado"))
    for i in range(67):
        x = U(1.34, 3.58) if i < 45 else U(-3.5, -2.25)
        y = U(1.9, 3.8)
        m = U(0.125, 0.435)
        put(
            rnd.choice(trunks),
            pedra,
            ground(x, y, -0.093),
            m,
            (U(-0.37, 0.37), U(-0.47, 0.47), U(-pi, pi)),
        )
    pebble = []
    for i in range(8):
        g = Batch(stones)
        for _ in range(19):
            x, y = U(-0.9, 0.9), U(-0.7, 0.7)
            k = U(0.034, 0.20)
            g.lump(
                V((x, y, 0.017)),
                (k, k * U(0.74, 1.211), k * U(0.57, 1.12)),
                6,
                rnd.choice([0, 0, 0, 1, 1, 1, 2, 3]),
                0.29,
            )
        pebble.append(g.bake("Cascalho e conchas"))
    for i in range(75):
        x = U(1.02, 3.56) if i < 57 else U(-3.56, -2.32)
        y = U(1.70, 3.1)
        put(
            rnd.choice(pebble),
            pedra,
            ground(x, y, 0.026),
            U(0.092, 0.369),
            (U(-0.1, 0.28), -0.37 if x > 0 else 0.31, U(-0.38, 0.32)),
        )

    # Drifting, corrugated kelp blades, each emerging from the nodes of a
    # serpentine stipe. The sheet converges to a very fine taper.
    def stalk(xx, yy, h, sgn, m):
        base = ground(xx, yy, -0.198)
        ph = U(-pi, pi)
        g = Batch(leaves)

        def stem(t):
            return base + V(
                (
                    0.104 * sin(t * 11 + ph) + 0.063 * sin(t * 17 + ph * 0.5) + sgn * 0.44 * t,
                    0.125 * cos(10 * t + ph),
                    h * t,
                )
            )

        g.tube(
            [stem(j / 43) for j in range(44)], [m * (1 - j / 59) * 0.026 for j in range(44)], 7, 3
        )
        for j in range(9):
            q = 0.056 + j * 0.108 + U(-0.026, 0.026)
            o = stem(q)
            side = (-1) ** j
            dirx = side * U(0.19, 0.78)
            diry = U(-0.55, 0.55)
            origin = o + V((dirx * 0.086, diry * 0.086, 0.095))
            g.tube([o, origin], [0.016 * m, 0.016 * m], 5, 3)
            m_idx = rnd.choice([0, 1])
            g.lump(origin, (0.032 * m, 0.032 * m, 0.069 * m), 7, m_idx, 0.045)
            length = U(0.91, 1.87) * m
            wide = U(0.052, 0.146) * m
            phase = U(0, tau)
            turn = U(-5, 5)
            mode = rnd.choice([m_idx, 0, 2]) if yy < 4 else 2
            st = len(g.verts)
            N = 30
            K = 8
            for l in range(N + 1):
                t = l / N
                center = origin + length * V(
                    (
                        dirx * t * (1 - 0.48 * t)
                        + 0.098 * sin(t * 9.0 + phase) * t
                        + 0.015 * sin(t * 21),
                        diry * t + 0.095 * sin(t * 9.8) * t,
                        t * (1 - 0.063 * cos(t * 6.4)),
                    )
                )
                a = phase + turn * t + 0.6 * sin(t * 8.2)
                b = (
                    wide
                    * (0.021 + sin(t * pi) ** 0.68 * (1.243 - 0.56 * t))
                    * (1 + 0.095 * cos(29 * t))
                )
                u = V((cos(a), sin(a), -0.42 * dirx * cos(a)))
                v = V((-sin(a), cos(a), 0.26 * dirx * sin(a)))
                for k in range(K + 1):
                    d = k / K * 2 - 1
                    p = (
                        center
                        + u * d * b
                        + v
                        * b
                        * (
                            0.336 * d * d
                            + 0.23 * abs(d) ** 3 * sin(t * 63 + d * 4 + phase)
                            + 0.076 * exp(-d * d * 40)
                        )
                    )
                    g.verts.append(tuple(p))
                    if l and k:
                        r = st + l * (K + 1) + k
                        g.face((r - K - 2, r - K - 1, r, r - 1), mode)
        put(g.bake("Sargaço"), flora)

    for x, y, h, d, m in [
        (3.277, 2.91, 4.57, 1, 0.89),
        (3.14, 3.78, 5.4, -1, 0.92),
        (3.59, 4.83, 5.8, -1, 1.113),
        (-3.45, 3.35, 5.9, 1, 0.927),
        (-3.04, 3.87, 5.9, -1, 0.955),
        (-2.68, 5.12, 6.89, 1, 1.071),
    ]:
        stalk(x, y, h, d, m)

    # Coral fans and bouquets of little open tubular sponges.
    fans = []
    for j in range(3):
        g = Batch([crimson, rose, limestone])

        def branch(o, ang, size, r, l):
            d = V((sin(ang), U(-0.19, 0.19), cos(ang)))
            a = o + d * size * 0.46
            p = o + d * size + V((U(-0.095, 0.095) * size, U(-0.147, 0.147) * size, 0))
            g.tube([o, a, p], [r, r * 0.78, r * 0.55], 5, 0, 1 if l == 0 else 0)
            if l:
                branch(p, ang + U(-0.44, 0.45), size * U(0.68, 0.87), r * 0.764, l - 1)
                branch(
                    a,
                    ang + rnd.choice([-1, 1]) * U(0.39, 1.0),
                    size * U(0.69, 0.81),
                    r * 0.77,
                    l - 1,
                )

        for k in [-1, 0, 1]:
            branch(V((0, 0, 0)), 0.53 * k, 0.347, 0.029, 4)
        fans.append(g.bake("Gorgônia"))
    for x, y, m in [
        (2.843, 2.79, 0.493),
        (3.124, 2.422, 0.342),
        (1.853, 2.839, 0.233),
        (-3.03, 2.24, 0.354),
        (3.284, 2.58, 0.688),
        (-2.76, 3.1, 0.369),
    ]:
        put(
            rnd.choice(fans),
            fauna,
            ground(x, y, -0.027),
            m,
            (0.11, U(-0.356, 0.36), U(-0.37, 0.37)),
        )
    sponges = []
    for j in range(4):
        g = Batch([shell, pore, limestone, grape])
        for i in range(7):
            a = i * tau / 7
            p = V((0.32 * cos(a), 0.32 * sin(a), 0))
            h = U(0.33, 1.133)
            k = U(0.107, 0.192)
            st = len(g.verts)
            profile = [
                (0.73, 0),
                (0.868, 0.52),
                (1.0, 0.933),
                (0.93, 0.998),
                (0.73, 1),
                (0.64, 0.91),
                (0.53, 0.415),
            ]
            for l, (w, t) in enumerate(profile):
                for z in range(12):
                    b = z * tau / 12
                    r = k * w * (1 + 0.095 * sin(3 * b + j + l * 0.5))
                    g.verts.append(
                        tuple(
                            p * (1 + 0.613 * t)
                            + V((r * cos(b), r * sin(b), h * t + 0.026 * sin(2 * b + 4 * a)))
                        )
                    )
                    if l:
                        v = st + l * 12 + z
                        n = st + l * 12 + (z + 1) % 12
                        g.face(
                            (v - 12, n - 12, n, v),
                            1 if l >= 5 else (2 if l >= 3 else (3 if j % 2 else 0)),
                        )
            g.face(tuple(st + 72 + ii for ii in range(12)), 1)
        sponges.append(g.bake("Jardim de esponjas"))
    for i in range(23):
        x = U(1.36, 3.54) if i < 18 else U(-3.54, -2.42)
        y = U(1.875, 3.17)
        put(
            rnd.choice(sponges),
            fauna,
            ground(x, y, -0.043),
            U(0.089, 0.249),
            (0.231, U(-0.618, 0.215), U(-0.97, 0.9)),
        )

    # Sea anemones have a skirt of long outer tentacles and a shorter inner
    # corolla, leaning with the same current as the kelp.
    polys = []
    for j in range(4):
        g = Batch([rose if j != 2 else crimson, foam if j != 3 else rose, shell])
        g.lump(V((0, 0, 0.161)), (0.38, 0.387, 0.362), 10, 2, 0.091)
        for i in range(31):
            a = i * 2.399963
            k = i / 30
            w = 0.29 * sqrt(k)
            side = V((cos(a), sin(a), 0))
            o = w * side + V((0, 0, 0.375 - 0.066 * k))
            tilt = U(-0.14, 0.126)
            curve = U(-0.115, 0.22)
            q = U(0.59, 0.914) * (1 - 0.254 * k)
            coords = []
            for h in range(8):
                t = h / 7
                p = o + q * (
                    Z * t
                    + side * (0.11 * t + k * 0.92 * t * t)
                    + V((0.15 * t * t + curve * sin(t * 6) * t, tilt * t * t, 0.019 * sin(t * 7)))
                )
                coords.append(p)
            g.tube(coords, [0.069, 0.065, 0.060, 0.048, 0.035, 0.027, 0.027, 0.007], 5, 0, 1)
        polys.append(g.bake("Anêmona"))
    for x, y, m in [
        (1.734, 2.436, 0.254),
        (1.542, 2.61, 0.134),
        (1.959, 2.592, 0.184),
        (2.584, 2.382, 0.27),
        (2.72, 2.199, 0.188),
        (2.915, 2.689, 0.178),
        (3.206, 1.913, 0.304),
        (-3.037, 2.542, 0.216),
        (-2.884, 2.414, 0.165),
    ]:
        put(
            rnd.choice(polys),
            fauna,
            ground(x, y, 0.017),
            m,
            (0.317, U(-0.44, 0.149), U(-0.74, 0.74)),
        )
    # Fine shingle softens the transition between the rock strata and the
    # clustered anemone crowns. Keep the horizon open at the centre.
    for i in range(41):
        x = U(1.25, 3.38) if i < 34 else U(-3.43, -2.54)
        y = U(1.83, 2.97)
        put(
            rnd.choice(pebble),
            pedra,
            ground(x, y, 0.029),
            U(0.099, 0.231),
            (0.319, U(-0.532, 0.003), U(-0.349, 0.812)),
        )

    # A second, looser stand of kelp. Nodes arc through the current in
    # silhouette rather than forming a straight frame on either side.
    stalk(2.699, 4.541, 5.231, 1, 0.786)
    stalk(-2.635, 4.811, 6.419, -1, 0.803)

    def trailing(x, y, z, dx, dz, phase, idx, span):
        g = Batch(leaves)
        for n in range(4):
            a = phase + 0.824 * n
            ox = x + (n - 1.5) * 0.142
            oz = z + 0.21 * sin(1.72 * n)
            L = U(0.7, 1.105)
            start = len(g.verts)
            for j in range(54):
                t = j / 53
                xx = ox + (dx * t + 0.155 * sin(8.361 * t + a) + 0.044 * sin(19 * t + phase)) * L
                zz = oz + L * dz * t + 0.046 * cos(8 * t + a)
                center = proj(xx, y + 0.2 * sin(9 * t + a), zz)
                th = a + 4.752 * t + 0.643 * cos(6.95 * t)
                u = V((cos(th), sin(th), -0.42 * cos(th) * dx / dz)).normalized()
                v = V((-sin(th), cos(th), 0.321 * dx / dz))
                width = span * (0.016 + sin(pi * t) ** 0.74) * (0.79 + 0.21 * sin(t * 16.4 + a))
                for i in range(7):
                    r = i / 3 - 1
                    p = center + width * (
                        r * u + v * (r * r * (0.43 + 0.229 * sin(74 * t + 4 * r + a)))
                    )
                    g.verts.append(tuple(p))
                    if j and i:
                        k = start + j * 7 + i
                        g.face((k - 8, k - 7, k, k - 1), idx if n % 2 else 2)
        put(g.bake("Folhas pendentes"), flora)

    trailing(-2.353, 3.401, 4.41, -0.556, -2.04, 0.398, 1, 0.129)
    trailing(3.254, 3.226, 4.319, -0.536, -1.664, 1.644, 0, 0.111)
    print(
        "Recife",
        len(reef.all_objects),
        "objetos",
        sum(sum(len(f.vertices) - 2 for f in ob.data.polygons) for ob in reef.all_objects),
        "triângulos",
        flush=True,
    )
    return reef
