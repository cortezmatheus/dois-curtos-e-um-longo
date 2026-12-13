"""Paint, cast bronze & fasteners. Shared by the close and distant shots."""


class Graph:
    def __init__(self, m):
        self.g = m.node_tree
        self.g.nodes.clear()
        self.startx = -2600
        self.sy = {}

    def n(self, t, x, y, label=""):
        q = self.g.nodes.new("ShaderNode" + t)
        q.location = (x, y)
        q.label = label
        return q

    def l(self, a, b):
        if hasattr(a, "is_output"):
            self.g.links.new(a, b)
        else:
            if isinstance(a, (list, tuple)) and len(a) == 3 and b.type == "RGBA":
                a = (*a, 1)
            b.default_value = a

    def noise(self, v, s, d, r, x, y, dist=0):
        q = self.n("TexNoise", x, y)
        for a, k in (
            (v, "Vector"),
            (s, "Scale"),
            (d, "Detail"),
            (r, "Roughness"),
            (dist, "Distortion"),
        ):
            self.l(a, q.inputs[k])
        return q.outputs[0]

    def math(self, op, a, b, x, y):
        q = self.n("Math", x, y)
        q.operation = op
        self.l(a, q.inputs[0])
        self.l(b, q.inputs[1])
        return q.outputs[0]

    def vec(self, op, a, b, x, y):
        q = self.n("VectorMath", x, y)
        q.operation = op
        self.l(a, q.inputs[0])
        self.l(b, q.inputs[3 if op == "SCALE" else 1])
        return q.outputs[1 if op in ("LENGTH", "DISTANCE", "DOT_PRODUCT") else 0]

    def ramp(self, a, colors, x, y):
        q = self.n("ValToRGB", x, y)
        self.l(a, q.inputs[0])
        r = q.color_ramp
        r.interpolation = "EASE"
        r.elements.remove(r.elements[1])
        for j, (v, rgb) in enumerate(colors):
            e = r.elements.new(v) if j else r.elements[0]
            e.position = v
            e.color = (*((rgb,) * 3 if isinstance(rgb, (float, int)) else rgb), 1)
        return q.outputs[0]

    def map(self, a, lo, hi, p, q, x, y):
        r = self.n("MapRange", x, y)
        r.interpolation_type = "SMOOTHERSTEP"
        for i, v in enumerate((a, lo, hi, p, q)):
            self.l(v, r.inputs[i])
        return r.outputs[0]

    def mix(self, a, b, f, x, y, mode="MIX"):
        r = self.n("MixRGB", x, y)
        r.blend_type = mode
        self.l(f, r.inputs[0])
        self.l(a, r.inputs[1])
        self.l(b, r.inputs[2])
        return r.outputs[0]

    def bump(self, h, w, d, x, y, prev=None):
        z = self.n("Bump", x, y)
        self.l(h, z.inputs["Height"])
        self.l(d, z.inputs["Distance"])
        self.l(w, z.inputs["Strength"])
        if prev is not None:
            self.l(prev, z.inputs["Normal"])
        return z.outputs[0]

    def bsdf(self, base, metal, rgh, coat, cr, n=None):
        b = self.n("BsdfPrincipled", 340, 470)
        for k, v in [
            ("Base Color", base),
            ("Roughness", rgh),
            ("Metallic", metal),
            ("Coat Weight", coat),
            ("Coat Roughness", cr),
        ]:
            self.l(v, b.inputs[k])
        if n is not None:
            self.l(n, b.inputs["Normal"])
        out = self.n("OutputMaterial", 729, 475)
        self.l(b.outputs[0], out.inputs[0])
        return b


def foundry(v, worn=1.0, sat=1.0):
    # Broad continuous roughness. Hairlines are low contrast even at half a pixel.
    for m, col, rough, met in [
        (brass, (0.535, 0.251, 0.091), 0.399, 0.84),
        (edge, (0.735, 0.455, 0.192), 0.347, 0.86),
        (darkmetal, (0.244, 0.11, 0.055), 0.429, 0.76),
    ]:
        g = Graph(m)
        c = g.n("TexCoord", -2710, 400).outputs["Object"]
        a = g.noise(c, 3.4, 3.2, 0.624, -2370, 680)
        b = g.noise(c, 15.5, 2.65, 0.544, -2360, 211)
        grain = g.noise(c, 88.0, 1.65, 0.46, -2350, -306)
        p = g.math("ADD", a, g.math("MULTIPLY", b, 0.265, -2095, 190), -1876, 622)

        def tint(x):
            return tuple(v * x for v in col)

        pat = g.ramp(
            p,
            [
                (0.24, (0.048, 0.19, 0.165)),
                (0.348, (0.079, 0.139, 0.115)),
                (0.397, tint(0.545)),
                (0.485, tint(0.799)),
                (0.573, tint(0.928)),
                (0.73, tint(0.863)),
                (0.867, tint(1.05)),
            ],
            -1582,
            651,
        )
        ribs = g.vec("MULTIPLY", c, (0.61, 0.824, 5.25), -2057, -636)
        polish = g.noise(ribs, 21.0, 1.35, 0.489, -1778, -651)
        mottle = g.map(b, 0.20, 0.781, 0.858, 1.04, -1531, 213)
        base = g.mix(pat, mottle, 0.86, -1165, 506, "MULTIPLY")
        r = g.map(p, 0.356, 0.726, rough + 0.108, rough - 0.022, -1135, 17)
        hair = g.map(polish, 0.236, 0.812, -0.025, 0.033, -914, -492)
        r2 = g.math("ADD", r, hair, -591, 86)
        n = g.bump(grain, 0.132, 0.00093, -1460, -333)
        n = g.bump(b, 0.158, 0.0024, -878, -882, n)
        n = g.bump(polish, 0.117, 0.00056, -278, -661, n)
        sheet = g.bsdf(base, met, r2, 0.137, 0.269, n)
        sheet.inputs["IOR"].default_value = 1.46
        sheet.inputs["Coat IOR"].default_value = 1.49
    paint(yellow, 0, worn)
    for ob, idx, name in [
        (get("Carcaça   /   escafandro"), 1, "Damasco   /   casco"),
        (get("Chapa"), 2, "Damasco   /   peito"),
    ]:
        m = yellow.copy()
        m.name = name
        paint(m, idx, worn)
        ob.data.materials[0] = m
    # Woven dark joints, preserve a thin lustrous rim at grazing angles.
    b = find(dark, "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.018, 0.026, 0.032, 1)
    b.inputs["Roughness"].default_value = 0.487
    b.inputs["Metallic"].default_value = 0.068


def paint(m, part, worn):
    g = Graph(m)
    c = g.n("TexCoord", -3175, 400).outputs["Object"]
    field = g.noise(c, 3.71, 3.4, 0.543, -2887, 721, 0.095)
    mott = g.noise(c, 13.4, 2.65, 0.592, -2879, 268)
    pore = g.noise(c, 71.5, 1.75, 0.495, -2865, -156)

    def add(a, b, x, y):
        return g.math("ADD", a, b, x, y)

    def mul(a, b, x, y):
        return g.math("MULTIPLY", a, b, x, y)

    wear = 0.0
    # A rust belt at material seams. These coordinates are sewn to the object.
    if part:
        vert = g.n("SeparateXYZ", -2885, -662)
        g.l(c, vert.inputs[0])
        x, y, z = vert.outputs
        if part == 1:
            collar = g.map(z, -0.709, -0.564, 0.095, 0.0, -2349, -877)
            cap = g.map(z, 0.91, 1.056, 0.0, 0.104, -2323, -1237)
            edgewear = g.map(y, -0.98, -0.588, 0.14, 0.0, -2117, -1573)
            ear = g.map(x, -1.158, -0.992, 0.113, 0.0, -2124, -1937)
        else:
            collar = g.map(z, -0.167, -0.062, 0.096, 0.0, -2349, -877)
            cap = g.map(z, 0.276, 0.465, 0.0, 0.144, -2323, -1237)
            edgewear = g.map(y, -0.948, -0.816, 0.047, 0.0, -2117, -1573)
            ear = 0.0
        wear = add(add(collar, cap, -1931, -929), add(ear, edgewear, -1876, -1544), -1625, -1181)
    basepaint = g.ramp(
        field,
        [
            (0.21, (0.574, 0.166, 0.021)),
            (0.455, (0.786, 0.31, 0.031)),
            (0.658, (0.847, 0.377, 0.048)),
            (0.856, (0.651, 0.213, 0.019)),
        ],
        -1805,
        1137,
    )
    chips = add(field, mul(mott, 0.373, -2552, 486), -2234, 609)
    pits = add(chips, mul(pore, 0.136, -2508, 137), -1911, 462)
    cuts = g.math("SUBTRACT", pits, wear, -1397, 326)
    cuts = add(cuts, 0.078 * (1 - worn), -1126, 375)
    amt = g.map(cuts, 0.468, 0.525, 1.0, 0.0, -873, 582)
    pat = g.ramp(
        cuts,
        [
            (0.225, (0.051, 0.136, 0.124)),
            (0.348, (0.076, 0.084, 0.075)),
            (0.413, (0.16, 0.068, 0.026)),
            (0.451, (0.267, 0.117, 0.032)),
            (0.461, (0.417, 0.316, 0.174)),
            (0.496, (0.645, 0.362, 0.115)),
        ],
        -880,
        915,
    )
    hue = g.mix(basepaint, pat, amt, -461, 801)
    r = g.map(cuts, 0.417, 0.723, 0.524, 0.362, -491, 377)
    metal = g.map(cuts, 0.421, 0.509, 0.729, 0.142, -503, 7)
    n = g.bump(pore, 0.176, 0.00093, -1493, -291)
    n = g.bump(mott, 0.196, 0.0032, -1106, -374, n)
    n = g.bump(g.math("SUBTRACT", 1.0, amt, -652, -281), 0.29, 0.00211, -291, -429, n)
    bs = g.bsdf(hue, metal, r, 0.168, 0.324, n)
    bs.inputs["IOR"].default_value = 1.448


def bento_lights(style=1):
    # Only Bento's non-glass parts see these broad sources.
    metalgroup = bpy.data.collections.new("Luz   /   oficina submarina")
    for o in list(s.objects):
        if o.type not in ["MESH", "CURVE"]:
            continue
        if o.active_material in (brass, darkmetal, edge, yellow, dark) or (
            o.active_material and o.active_material.name.startswith("Damasco")
        ):
            metalgroup.objects.link(o)
    for n in (
        "Dourado",
        "Recorte da mão",
        "Topo da junta",
        "Água",
        "Sal",
        "Borda do visor",
        "Casco   /   luz devolvida",
        "Latão   /   reflexo largo",
    ):
        if bpy.data.objects.get(n):
            hide(get(n))

    def soft(n, pt, aim, power, co, h, w):
        a = light(n, co, power, h, pt, aim, sy=w)
        a.light_linking.receiver_collection = metalgroup
        return a

    # Cool skylight above and behind. Soft warm bounce from the seabed.
    soft(
        "Céu   /   abertura",
        (-1.342, 0.742, 5.56),
        (-1.21, -0.44, 1.16),
        108,
        (0.527, 0.882, 1.0),
        4.372,
        2.647,
    )
    soft(
        "Água   /   contraluz",
        (-3.947, 1.437, 3.77),
        (-1.23, -0.039, 2.041),
        98,
        (0.136, 0.652, 1.0),
        2.344,
        0.812,
    )
    soft(
        "Luz de areia",
        (-2.761, -3.79, 2.38),
        (-1.43, -0.69, 1.49),
        32,
        (1.0, 0.668, 0.402),
        3.823,
        2.63,
    )
    soft(
        "Poço   /   luz do leste",
        (2.543, -0.274, 3.416),
        (-0.936, -0.625, 1.65),
        55,
        (0.369, 0.793, 1.0),
        1.554,
        3.992,
    )
    soft(
        "Rebatimento   /   rufo do mar",
        (0.56, -2.356, -0.472),
        (-0.289, -0.312, 1.611),
        12,
        (0.251, 0.458, 0.62),
        2.831,
        0.885,
    )
    soft(
        "Mãos   /   guarda-sol",
        (0.32, 0.48, 2.32),
        (0.255, -0.263, 0.915),
        12.4,
        (0.726, 0.915, 1.0),
        1.213,
        0.651,
    )
    # This light travels with Lume and is large enough to wrap several fingers.
    if not get("Lume").hide_render:
        blue = light("Luminescência   /   luva", (0.116, 0.506, 1.0), 0.71, 0.598, p=lume)
        blue.light_linking.receiver_collection = metalgroup
        org = get("Lume")
        for f in frames(2):
            energy = 6.6
            if org.data.animation_data and org.data.animation_data.action:
                fc = next(
                    (
                        c
                        for c in curves_of(org.data.animation_data.action)
                        if c.data_path == "energy"
                    ),
                    None,
                )
                if fc:
                    energy = fc.evaluate(f)
            put(blue.data, "energy", 1.43 * energy, f)
    return metalgroup


def oficina(style=1):
    foundry(style, 1.0 if style < 3 else 0.5)
    if style != 1:
        bento_lights(style)
    elapsed("Esmalte e metal")
