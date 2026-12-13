# Transparent light envelopes fall to zero with the length of the chord through the water.
def aureole(n, co, r, exponent=5.0, parent=None, pos=(0, 0, 0), intensity=1.0, color=None, c=None):
    m = emit("Névoa   /   " + n, co)
    g = Graph(m)
    geo = g.n("NewGeometry", -1684, 398)
    dot = g.vec("DOT_PRODUCT", geo.outputs["Incoming"], geo.outputs["Normal"], -1439, 441)
    sat = g.math("MAXIMUM", dot, 0.0, -1210, 342)
    power = g.math("POWER", sat, exponent, -998, 309)
    adjust = g.math("SUBTRACT", 1.0, geo.outputs["Backfacing"], -741, 798)
    k = g.math("MULTIPLY", power, adjust, -538, 521)
    strength = g.n("Value", -646, 169, "Energia do clarão")
    strength.outputs[0].default_value = 1.0
    gain = g.math("MULTIPLY", k, strength.outputs[0], -316, 348)
    tr = g.n("BsdfTransparent", -90, -64)
    em = g.n("Emission", -42, 336)
    g.l(co, em.inputs[0])
    g.l(gain, em.inputs[1])
    mix = g.n("AddShader", 224, 213)
    g.l(tr.outputs[0], mix.inputs[0])
    g.l(em.outputs[0], mix.inputs[1])
    o = g.n("OutputMaterial", 488, 232)
    g.l(mix.outputs[0], o.inputs[0])
    shell = lathe(
        n, [(sin(a), -cos(a)) for a in np.linspace(0, pi, 42)], m, parent, pos, nu=84, c=c
    )
    shell.visible_glossy = False
    shell.visible_shadow = False
    shell.visible_diffuse = False
    shell.visible_volume_scatter = False
    shell.visible_transmission = False
    shell.display_type = "WIRE"
    if not callable(r):
        shell.scale = v3(r)
    if not callable(intensity):
        strength.outputs[0].default_value = intensity
    if callable(r) or callable(intensity) or color:
        for f in frames():
            if callable(r):
                at(shell, f, scale=r(f))
            if callable(intensity):
                socket(strength.outputs[0], intensity(f), f)
            if color:
                socket(em.inputs[0], (*color(f), 1.0), f)
    return shell


def twinkles(n, path, color, rr, spans, scale=1.0, seed=124):
    """Separate physical points left in the wake of a swimmer. No screen-space particles."""
    q = emit("Restos   /   " + n, color, 1.0)
    rng = random.Random(seed)
    for j in range(rr):
        t = rng.uniform(*spans)
        span = rng.uniform(6.5, 18.1)
        v = V((rng.uniform(-0.28, 0.28), rng.uniform(-0.36, 0.36), rng.uniform(-0.34, 0.29)))
        drift = V(
            (rng.uniform(-0.013, 0.017), rng.uniform(-0.014, 0.014), rng.uniform(-0.016, 0.012))
        )
        loc = V(path(t)) + v
        r = rng.uniform(0.0028, 0.011) * scale
        a = ball(n, 1.0, q, nu=9)
        a.visible_glossy = False
        a.visible_shadow = False
        for factor, sc in ((-0.02, 0.0), (0.19, 1.0), (0.61, 0.667), (1.0, 0.0)):
            when = t + factor * span
            at(a, when, loc=loc + drift * (when - t), scale=max(0.000001, r * sc))
