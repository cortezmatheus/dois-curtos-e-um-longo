coll = chest
belly = obj("Globo    /    tronco", B, (-1.57, 0, 0.535), (0.04, 0.045, 0.525))
lat(
    "Chapa",
    belly,
    yellow,
    [
        (0, -0.72),
        (0.66, -0.718),
        (0.842, -0.58),
        (0.968, -0.29),
        (0.967, 0.13),
        (0.91, 0.32),
        (0.864, 0.409),
        (0.712, 0.513),
        (0.53, 0.588),
        (0, 0.588),
    ],
)
drum("Pescoço", belly, oxide, 0.782, 0.203, (0, 0, 0.526), 0.037)
ring("Gola", belly, edge, 0.846, 0.048, 0.451)
ring("Junta", belly, dark, 0.84, 0.043, 0.493)
drum("Faixa", belly, brass, 0.99, 0.157, (0, 0, -0.243), 0.014)
bolts(belly, 24, 0.99, -0.242, 0.026, edge, 0, pi / 2)
for e in (-1, 1):
    a = e * 0.56
    path(
        "Junta",
        belly,
        oxide,
        [
            (r * sin(a), -r * cos(a), z)
            for r, z in [(0.97, -0.29), (0.97, 0.13), (0.915, 0.32), (0.87, 0.409)]
        ],
        0.019,
    )
    for z in (0.32, 0.23, -0.179):
        ball("Rebite", belly, edge, 0.032, (0.959 * sin(a), -0.959 * cos(a), z), N=22)
    ctrl = np.array(
        [
            [e * 0.70, -0.412, 0.492],
            [e * 1.09, -0.725, 0.452],
            [e * 0.829, -0.931, -0.12],
            [e * 0.724, -0.55, -0.094],
        ]
    )
    pts = []
    for t in np.linspace(0, 1, 101):
        pts.append(
            Vector(
                (1 - t) ** 3 * ctrl[0]
                + 3 * (1 - t) ** 2 * t * ctrl[1]
                + 3 * (1 - t) * t * t * ctrl[2]
                + t**3 * ctrl[3]
            )
        )
    path("Respiro", belly, dark, pts, 0.127)
    for j in range(1, 99, 4):
        angle = (pts[j + 1] - pts[j - 1]).to_track_quat("Z", "X").to_euler()
        ring("Fole", belly, dark, 0.121, 0.019, N=40, loc=pts[j], rot=angle)
    z = obj("Conexão", belly, pts[2], angle)
    drum("Colar", z, brass, 0.174, 0.167, b=0.018)
arm = obj("Ombro esquerdo", belly, (-0.845, 0, 0.13), (0.54, -2.13, 0.02))
drum("Suporte", arm, brass, 0.383, 0.244, (0, 0, 0.13), 0.07)
drum("Manga", arm, oxide, 0.373, 0.143, (0, 0, 0.253), 0.05)
drum("Proteção", arm, yellow, 0.301, 0.533, (0, 0, 0.52), 0.053)
ring("Bainha", arm, edge, 0.297, 0.029, 0.748)
drum("Válvula", arm, dark, 0.228, 0.318, (0, 0, 0.836))
dial = obj("Bateria", belly, (0, -0.928, 0.115), (pi / 2 - 0.168, 0, 0))
drum("Carcaça", dial, oxide, 0.286, 0.113, (0, 0, 0.049), 0.018)
ring("Moldura", dial, edge, 0.255, 0.028, 0.101)
bolts(dial, 8, 0.259, 0.127, 0.014, edge)
drum("Louça", dial, ivory, 0.238, 0.015, (0, 0, 0.105))
cap("Cristal", dial, clear, 0.234, 0.11, 0.053)
for i, a in enumerate(np.linspace(-0.17, pi + 0.17, 37)):
    size = 0.0062 if i % 6 == 0 else 0.0021
    path(
        "Escala",
        dial,
        black,
        [(r * cos(a), r * sin(a) - 0.035, 0.114) for r in [0.129 if i % 6 == 0 else 0.151, 0.196]],
        size,
    )
path(
    "Limite",
    dial,
    red,
    [(0.18 * cos(a), 0.18 * sin(a) - 0.035, 0.117) for a in np.linspace(pi - 0.07, pi + 0.19, 14)],
    0.016,
)
path(
    "Ponteiro", dial, red, [(0.024, -0.044, 0.127), (-0.18, -0.022, 0.127)], 0.013, radii=[1, 0.19]
)
drum("Centro", dial, brass, 0.028, 0.025, (0, -0.035, 0.135))
path(
    "Carga",
    dial,
    black,
    [
        (0.011, -0.074, 0.112),
        (-0.019, -0.122, 0.112),
        (0.012, -0.117, 0.112),
        (-0.005, -0.162, 0.112),
    ],
    0.007,
)
wrist = mao.build(sc, B, brass, yellow, dark, edge)
recife.build(sc)
print("Bento e fundo", flush=True)
coll = env["hero"]
ms = env["anatomy"](0, 65, -1.86, 740)
lume = obj("LUME    /    pulso", None, (0.871, -0.298, 2.22), (0.133, -0.801, -0.116))
lume.scale = (0.501,) * 3
for m, rgb in zip(
    ms,
    [
        (0.218, 0.48, 0.83),
        (0.115, 0.47, 0.98),
        (0.44, 0.79, 1.0),
        (0.482, 0.85, 1.0),
        (0.36, 0.89, 1.0),
        (0.134, 0.53, 0.99),
        (0.33, 0.89, 1.0),
    ],
):
    ob = obj("Lume   •   " + m.name.split("/   ")[1], lume, me=m)
    ob.color = (*rgb, 0.83)
sc.frame_set(1)
bpy.context.view_layer.update()
x = 0.521
y = 0.043
R = (0.767**2 + 0.449**2) / 0.898
pin = port.matrix_world @ Vector((x, y, 0.879 + 0.449 - R + sqrt(R * R - x * x - y * y) + 0.009))
print("Contato", pin, flush=True)
v = lume.children[0]
edge_pts = [lume.matrix_world @ v.co for v in ms[0].vertices[-385:]]
tip = min(edge_pts, key=lambda pt: (pt - Vector((0.601, -0.443, 1.977))).length)
print("tip", tip, flush=True)
path(
    "Fio   /   contato",
    None,
    blue,
    [pin, pin + Vector((0.15, -0.022, 0.017)), (0.253, -0.399, 1.808), tip],
    0.00265,
    True,
    radii=[0.69, 0.41, 0.76, 1.0],
)
for j in (1, 2, 4, 6, 10):
    t = j * 0.093
    ball(
        "Cílios",
        None,
        blue,
        0.0038 + 0.0015 * sin(80 * t),
        pin.lerp(pin + Vector((0.15, -0.022, 0.017)), t),
    )
for mat in [env[k] for k in ("bell", "flesh", "organ", "thread", "light")]:
    tr = mat.node_tree
    em = next(n for n in tr.nodes if n.type == "EMISSION")
    ray = tr.nodes.new("ShaderNodeLightPath")
    ray.location = em.location + Vector((-458, -545))
    rate = tr.nodes.new("ShaderNodeMath")
    rate.operation = "MULTIPLY_ADD"
    rate.location = em.location + Vector((-213, -411))
    rate.inputs[1].default_value = 2.6
    rate.inputs[2].default_value = 1
    tr.links.new(ray.outputs["Is Glossy Ray"], rate.inputs[0])
    tr.links.new(rate.outputs[0], em.inputs[1])
ball("Reflexo", None, kiss, 0.010, pin)
coll = ocean
air = crystal("Microbolhas", 0.08, 0.026, 1.5)
rng = np.random.default_rng(151)
for x0, y0, z0, k in [
    (-0.99, 0.46, 2.91, 22),
    (-2.503, 0.164, 2.69, 11),
    (0.955, 0.14, 2.783, 11),
    (2.0, -0.28, 1.916, 8),
    (-2.95, 1, 2.4, 11),
]:
    for i in range(k):
        r = 0.006 + 0.041 * rng.random() ** 3
        ball(
            "Bolha",
            None,
            air,
            r,
            (x0 + rng.normal() * 0.149, y0 + rng.normal() * 0.178, z0 + rng.uniform(0, 1.41)),
            (1, 1, 0.931),
            N=18,
        )


def dust(n):
    loc = rng.uniform([-1.0, -3.0, -0.562], [1.0, 9.8, 0.562], (n, 1, 3))
    loc[:, :, 0] *= (7 + loc[:, :, 1]) * 0.49
    loc[:, :, 2] *= (7 + loc[:, :, 1]) * 0.50
    loc[:, :, 2] += 2
    radii = rng.lognormal(-6.12, 0.51, (n, 1, 1)).clip(0.001, 0.014)
    vec = np.array([[0, 0, 1], [0, 0, -1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]])
    pt = loc + vec * radii * rng.uniform([0.68, 0.57, 0.69], [1.14, 1.42, 1.67], (n, 1, 3))
    qs = np.array(
        [[0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 2], [1, 3, 2], [1, 4, 3], [1, 5, 4], [1, 2, 5]]
    )
    fs = (qs[None, :, :] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3)
    intensity = rng.lognormal(-2.33, 1.37, (n, 1, 1)).clip(0.009, 2.42)
    glow = (
        np.ones_like(pt)
        * intensity
        * np.where(rng.uniform(size=(n, 1, 1)) < 0.07, (0.741, 0.41, 0.089), (0.18, 0.53, 0.795))
    )
    o = obj("Suspensão", me=env["mesh"]("Neve • motas", pt, fs, env["particle"], glow=glow))
    o.color = (1, 1, 1, 1)


dust(8900)
coll = lighting


def light(n, loc, power, col, size, look=None, sy=None, gloss=1.0):
    m = bpy.data.lights.new(n, "AREA" if look is not None else "POINT")
    o = obj(n, None, loc, me=m)
    m.color = col
    m.energy = power
    if look is not None:
        o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        m.shape = "RECTANGLE" if sy else "DISK"
        m.size = size
        if sy:
            m.size_y = sy
    else:
        m.shadow_soft_size = size
    m.specular_factor = gloss
    if n in (
        "Sol filtrado",
        "Superfície",
        "Rebatimento",
        "Lume",
        "Placa dourada",
        "Gume",
        "Maré",
        "Reflexo do sol",
        "Palma",
        "Cromo",
        "Fundo",
        "Sob a crista",
        "Reação",
    ):
        o.visible_glossy = False
    return o


light("Sol filtrado", (1.64, 1.46, 6.02), 525, (0.32, 0.81, 1.0), 2.36, (-1, 0, 1.0), 1.3)
light("Reflexo do sol", (-2.34, 2.57, 5.84), 190, (0.07, 0.48, 1.0), 2.1, (-1, 0, 1.5), 0.45)
light("Placa dourada", (-3.92, -3, 4.15), 61, (1.0, 0.636, 0.345), 2.12, (-1.47, 0, 2.0), 0.64)
light("Rebatimento", (-1.55, -4.42, 0.313), 24, (1, 0.526, 0.265), 2.13, (-1, 0, 1.23))
light("Superfície", (3.7, -1.26, 6.8), 240, (0.118, 0.673, 1.0), 3.2, (-0.7, 0, 2.0), 0.48)
light("Fundo", (4.1, 3.8, 4.2), 200, (0.046, 0.37, 0.58), 1.82, (2, 3, 0.1))
light("Lanterna", signal.matrix_world @ Vector((0, 0, 0.356)), 4.1, (1.0, 0.313, 0.064), 0.104)
light("Lume", (0.891, -0.581, 2.21), 6.7, (0.073, 0.52, 1.0), 0.38)
light("Contato", pin + Vector((0.032, -0.036, 0)), 0.062, (0.216, 0.86, 1.0), 0.022)
light("Fio de ouro", (-4.51, -2.33, 3.83), 24, (1.0, 0.60, 0.31), 0.228, (-1, 0, 2.2), 0.063)
light("Maré", (-0.25, 1.5, 5.91), 285, (0.49, 0.84, 1), 1.42, (-1, 0, 1.8), 0.229)
light("Gume", (2.1, -0.61, 3.42), 31, (0.326, 0.79, 1.0), 0.365, (-1.01, 0, 1.45), 0.062)
light("Palma", (0.83, -1.595, 2.444), 23, (0.868, 0.847, 0.66), 0.84, (0.27, -0.312, 0.73), 0.184)
light("Cromo", (-2.64, -2.97, 3.607), 43, (1.0, 0.589, 0.32), 1.674, (-2.0, 0.0, 1.711), 0.213)
light("Água", (2.213, 0.635, 2.77), 41, (0.14, 0.72, 1.0), 0.227, (0.51, -0.456, 0.91), 0.057)
light("Sal", (-2.79, 1.438, 3.245), 79, (0.096, 0.506, 1.0), 0.547, (-2.212, 0, 1.941), 0.109)
# Reflection of light broken up by the surface
waves, N, L, outp = make("Reflexos   /   marulho", (0.062, 0.33, 0.46))
uv = N("TexCoord", -1200, 160)
fold = N("VectorMath", -975, 160)
fold.operation = "MULTIPLY"
fold.inputs[1].default_value = (3, 27, 1)
L(uv.outputs["Generated"], fold.inputs[0])
ripples = N("TexNoise", -731, 160)
L(fold.outputs[0], ripples.inputs[0])
ripples.inputs["Scale"].default_value = 2.7
ripples.inputs["Detail"].default_value = 3.5
grad = N("ValToRGB", -488, 150)
L(ripples.outputs[0], grad.inputs[0])
a, b = grad.color_ramp.elements
a.position = 0.48
a.color = (0.001, 0.003, 0.004, 1)
b.position = 0.68
b.color = (0.48, 0.92, 1.0, 1)
e = grad.color_ramp.elements.new(0.597)
e.color = (0.003, 0.131, 0.33, 1)
e = N("Emission", 210, 210)
edges = N("VectorMath", -765, -220)
edges.operation = "DISTANCE"
edges.inputs[1].default_value = (0.49, 0.54, 0.5)
L(uv.outputs["Generated"], edges.inputs[0])
sf = N("MapRange", -492, -202)
sf.interpolation_type = "SMOOTHERSTEP"
sf.inputs[1].default_value = 0.167
sf.inputs[2].default_value = 0.476
sf.inputs[3].default_value = 4.9
sf.inputs[4].default_value = 0.0
L(edges.outputs[1], sf.inputs[0])
L(sf.outputs[0], e.inputs[1])
L(grad.outputs[0], e.inputs[0])
L(e.outputs[0], outp.inputs[0])
reflector = geometry(
    "Superfície   /   reflexo",
    None,
    waves,
    [(-6, -3, 5.84), (7, -3, 5.84), (7, 10, 5.84), (-6, 10, 5.84)],
    [[0, 1, 2, 3]],
)
reflector.visible_camera = False
reflector.visible_diffuse = False
reflector.visible_shadow = False
exec(
    compile(
        (home / "acabamento.py").read_text(encoding="utf8"), str(home / "acabamento.py"), "exec"
    )
)
cam = bpy.data.cameras.new("Objetiva   /   38 mm")
eye = obj("Bento e Lume", None, (0, -7, 2), (pi / 2, 0, 0), cam)
sc.camera = eye
cam.lens = 38.18
cam.sensor_width = 36
cam.passepartout_alpha = 1
cam.dof.use_dof = True
cam.dof.focus_distance = 6.39
cam.dof.aperture_blades = 9
cam.dof.aperture_fstop = 0.47
nt = bpy.data.node_groups.new("Difusão oceânica", "CompositorNodeTree")
sc.compositing_node_group = nt
nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
output = nt.nodes.new("NodeGroupOutput")
output.location = (400, 200)
layers = nt.nodes.new("CompositorNodeRLayers")
layers.location = (-460, 200)
bloom = nt.nodes.new("CompositorNodeGlare")
bloom.location = (-90, 200)
for k, v in [
    ("Type", "Fog Glow"),
    ("Quality", "High"),
    ("Size", 0.81),
    ("Strength", 0.795),
    ("Threshold", 0.84),
]:
    bloom.inputs[k].default_value = v
nt.links.new(layers.outputs[0], bloom.inputs[0])
nt.links.new(bloom.outputs[0], output.inputs[0])
sc.render.compositor_device = "CPU"
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 11
            sp.overlay.show_overlays = False
            sp.shading.color_type = "MATERIAL"
            sp.shading.light = "STUDIO"
            sp.shading.show_cavity = True
            sp.shading.cavity_type = "WORLD"
            sp.clip_end = 180
            sp.shading.background_type = "WORLD"
sc.render.image_settings.color_depth = "16"
sc.render.filepath = "//Encontro-Cycles.png"
sc.cycles.device = "CPU"
bpy.ops.wm.save_as_mainfile(filepath=str(home / "contato.blend"), compress=True)
