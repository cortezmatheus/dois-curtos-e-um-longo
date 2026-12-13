# Small-scale optics of the glass envelope. Back reflections are faint and diffused.
def crystal_glass(age=0.5):
    shell = get("Vidro de sílica")
    m = shell.active_material.copy()
    m.name = "Sílica   /   lente envelhecida"
    shell.data.materials[0] = m
    g = Graph.__new__(Graph)
    g.g = m.node_tree
    refl = find(m, "BSDF_GLOSSY")
    fres = find(m, "FRESNEL")
    fres.inputs["IOR"].default_value = 1.365
    mix = find(m, "MIX_SHADER")
    a = find(m, "MATH")
    a.inputs[1].default_value = 0.066
    tc = g.n("TexCoord", -1920, -63).outputs["Object"]
    geo = g.n("NewGeometry", -1654, 1065)
    p = g.map(geo.outputs["Backfacing"], 0, 1, 1.0, 0.37, -1184, 956)
    fac = g.math("MULTIPLY", p, a.outputs[0], 284, 800)
    g.l(fac, mix.inputs[0])
    wave = g.noise(tc, 6.452, 3.17, 0.562, -1601, 186)
    grains = g.noise(tc, 93.05, 1.571, 0.593, -1601, -334)
    wear = g.math("ADD", grains, g.math("MULTIPLY", wave, 0.47, -1375, 51), -1170, -172)
    grain = g.map(wear, 0.684, 1.047, 0.043, 0.15, -907, -191)
    normal = g.bump(wave, 0.287, 0.00153, -1120, 221)
    normal = g.bump(grains, 0.115, 0.00054, -846, 31, normal)
    g.l(normal, refl.inputs["Normal"])
    g.l(grain, refl.inputs["Roughness"])
    dust = g.ramp(
        wear,
        [
            (0.532, (0.998, 0.996, 0.993)),
            (0.811, (0.956, 0.929, 0.91)),
            (0.924, (0.81, 0.704, 0.614)),
            (1.016, (0.272, 0.222, 0.17)),
        ],
        -675,
        -474,
    )
    tr = find(m, "BSDF_TRANSPARENT")
    g.l(dust, tr.inputs[0])
    get("Lanterna").visible_glossy = False
    hide(pref("Filamento   /   ar quente"))


def droplet_field(seed, sideloc, ctr, extent, r=(0.002, 0.032), count=16):
    rng = random.Random(seed)
    ma = mat("Microbolhas")
    for i in range(count):
        radius = rng.uniform(*r) * (0.4 + 0.6 * rng.random())
        start = V(ctr) + V(tuple(rng.uniform(-v, v) for v in extent))
        pos = ball("Oxigênio   /   " + sideloc, radius, ma, None, start, nu=24, c=FX)
        velocity = 0.136 + radius * 8.7 + rng.uniform(0.0, 0.198)
        phase = rng.uniform(-pi, pi)
        for f in frames(4):
            t = (f - 1) / 24.0
            loc = start + V(
                (
                    0.037 * t + 0.036 * sin(t * 3.33 + phase),
                    0.029 * sin(t * 5.086 + phase),
                    velocity * t + 0.018 * cos(6.61 * t),
                )
            )
            scale = 1 + 0.05 * cos(14 * t + phase)
            at(
                pos,
                f,
                loc=loc,
                scale=(scale, scale, 1.008 - 0.132 * scale + 0.042 * sin(14 * t + phase)),
            )


def sparkline():
    # Handblown glass shows very faint arcs just outside the central viewing zone.
    lampcol = lamp.users_collection[0]
    r = random.Random(903)
    frost = mat("Quartzo   /   abrasão")
    pts = []
    faces = []
    for _ in range(56):
        a = r.uniform(-2.83, -0.25)
        h = r.uniform(0.146, 0.339)
        if -2.32 < a < -0.78 and h > 0.185 and r.random() > 0.164:
            continue
        da = r.uniform(0.015, 0.237)
        dh = r.uniform(-0.031, 0.044)
        K = 0.00043 * r.random() ** 1.39 + 0.000068
        z0 = len(pts)
        for j in range(11):
            v = j / 10.0
            t = a + v * da
            z = h + dh * v + 0.00023 * sin(29 * v)
            k = K * (sin(pi * v) ** 0.68 + 0.011)
            for l in (-1, 1):
                pts.append((0.33214 * cos(t), 0.33214 * sin(t), z + l * k))
            if j == 10:
                continue
            u = z0 + j * 2
            faces.append((u, u + 1, u + 3, u + 2))
    make_mesh("Riscos   /   cúpula", pts, faces, frost, lamp, lampcol)


def wire_metal():
    # Specular winding visible under the orange incandescence.
    bs = find(shine, "EMISSION")
    g = Graph.__new__(Graph)
    g.g = shine.node_tree
    pr = g.n("BsdfPrincipled", -283, -203)
    pr.inputs["Base Color"].default_value = (0.215, 0.069, 0.021, 1.0)
    pr.inputs["Metallic"].default_value = 0.82
    pr.inputs["Roughness"].default_value = 0.333
    both = g.n("AddShader", 512, 111)
    out = find(shine, "OUTPUT_MATERIAL")
    g.l(bs.outputs[0], both.inputs[0])
    g.l(pr.outputs[0], both.inputs[1])
    g.l(both.outputs[0], out.inputs[0])
    w = get("Tungstênio")
    w.data.bevel_resolution = 5


def marcoblend():
    crystal_glass()
    sparkline()
    wire_metal()
    G = bpy.data.collections.get("Luz   /   oficina submarina")
    # A narrow, broad-edged reflection of the distant blue water on one side of the glass.
    only = bpy.data.collections.new("Luz   /   sílica")
    only.objects.link(get("Vidro de sílica"))
    for n, pt, co, powe, w, h in [
        ("Fio   /   superfície", (-0.973, 0.213, 0.894), (0.137, 0.603, 1.0), 1.25, 0.124, 0.617),
        ("Véu   /   azul", (0.74, 0.719, 0.602), (0.37, 0.72, 0.918), 0.861, 0.094, 0.287),
        ("Topo   /   vidro", (0.171, -0.492, 1.32), (0.319, 0.72, 0.865), 0.343, 0.536, 0.174),
    ]:
        q = light(n, co, powe, w, pt, (0, 0, 0.33), p=lamp, sy=h)
        q.light_linking.receiver_collection = only


def bulb_power(k):
    return max(0.006, k)
