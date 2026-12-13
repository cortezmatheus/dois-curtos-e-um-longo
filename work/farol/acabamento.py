# Scuffs on the visor, accumulated at its edge.
coll = face
rr = random.Random(628)
frost = solid("Quartzo   /   abrasão", (0.088, 0.157, 0.166), 0.23, 0.15)
for j in range(179):
    a = rr.uniform(-pi, pi)
    r = 0.395 + 0.348 * rr.random() ** 0.43
    if -0.55 < a < 0.98:
        continue
    d = rr.uniform(0.003, 0.102) * rr.random() ** 1.45
    radial = rr.uniform(-0.12, 0.12)
    p = []
    for t in np.linspace(0, 1, 6):
        u = a + d * t
        rho = r + radial * d * t + 0.00034 * sin(4 * t)
        p.append((rho * cos(u), rho * sin(u), 0.88 + 0.449 - R + sqrt(R**2 - rho**2)))
    path(
        "Abrasão",
        port,
        frost,
        p,
        0.00028 + rr.random() * 0.00064,
        radii=[0.15, 0.69, 1, 0.82, 0.39, 0.1],
    )
coll = body
for j in range(18):
    a = -pi + 0.092 + (j * 0.158)
    t = 0.096 * sin(2 * a) + 0.881
    if -2.21 < a < -0.94:
        continue
    pos = (1.185 * cos(t) * cos(a), 1.185 * cos(t) * sin(a), 1.13 * sin(t))
    q = drum("Rebite", head, brass, 0.032, 0.036, pos, 0.009, 24, (0, pi / 2 - t, a))
    drum("Pino", q, edge, 0.018, 0.017, (0, 0, 0.018), 0.005, 24)
coll = chest
for a in [-0.53, 0.53]:
    center = Vector((0.89 * sin(a), -0.89 * cos(a), 0.316))
    pl = obj("Abraçadeira", belly, center, (pi / 2 - 0.16, 0, a))
    for x in [-0.065, 0.065]:
        drum("Parafuso", pl, edge, 0.032, 0.041, (x, 0.013, 0.067), 0.008, 24)
    v = [(i * 0.114, j * 0.056, k * 0.05 + 0.02) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    patch = geometry(
        "Placa",
        pl,
        brass,
        v,
        [(2, 3, 1, 0), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (3, 7, 5, 1)],
    )
    patch.data.polygons.foreach_set("use_smooth", [False] * 6)
    b = patch.modifiers.new("Borda", "BEVEL")
    b.width = 0.018
    b.segments = 3
coll = ocean
for j in range(26):
    radius = rr.uniform(0.006, 0.038)
    ball(
        "Bolhas finas",
        None,
        air,
        radius,
        (-0.94 + rr.gauss(0.0, 0.192), -0.234 + rr.gauss(0, 0.168), 3.09 + rr.random()),
        (1.0, 1.0, rr.uniform(0.822, 1)),
        N=24,
    )
coll = lighting
light(
    "Recorte da mão", (0.86, 0.641, 1.98), 56, (0.375, 0.83, 1.0), 0.494, (0.32, -0.25, 0.89), 0.064
)
light("Dourado", (0.30, -1.069, 1.72), 8.6, (1.0, 0.661, 0.294), 0.325, (0.42, -0.31, 0.87), 0.081)
light(
    "Reação", (-0.511, -1.43, 2.858), 4.2, (0.48, 0.903, 1.0), 0.130, (-0.648, -0.918, 2.044), 0.055
)
light(
    "Rebordo", (-2.934, -0.34, 3.104), 6.3, (1.0, 0.528, 0.212), 0.207, (-2.64, -0.466, 1.69), 0.026
)
light(
    "Sob a crista", (2.974, 1.34, 2.64), 12.0, (0.391, 0.64, 0.99), 1.0, (2.57, 0.13, 0.67), 0.127
)
# Diffusion and a subtly warm amber shaft inside the glass.
mist, N, L, outp = make("Lanterna   /   névoa", (0.28, 0.068, 0.002))
objv = N("TexCoord", -1020, 185)
vl = N("VectorMath", -780, 211)
vl.operation = "LENGTH"
L(objv.outputs["Object"], vl.inputs[0])
r = N("MapRange", -565, 164)
r.interpolation_type = "SMOOTHERSTEP"
r.inputs[1].default_value = 0.039
r.inputs[2].default_value = 0.537
r.inputs[3].default_value = 0.149
r.inputs[4].default_value = 0.0
L(vl.outputs[1], r.inputs[0])
tr = N("BsdfTransparent", -222, -155)
e = N("Emission", -214, 241)
e.inputs[0].default_value = (1.0, 0.161, 0.004, 1)
L(r.outputs[0], e.inputs[1])
ad = N("AddShader", 137, 174)
L(tr.outputs[0], ad.inputs[0])
L(e.outputs[0], ad.inputs[1])
L(ad.outputs[0], outp.inputs[0])
geometry(
    "Filamento   /   ar quente",
    signal,
    mist,
    [(-0.52, -0.52, 0), (0.52, -0.52, 0), (0.52, 0.52, 0), (-0.52, 0.52, 0)],
    [[0, 1, 2, 3]],
    (-0.202, -0.35, 0.323),
    (pi / 2, 0, -0.56),
)
