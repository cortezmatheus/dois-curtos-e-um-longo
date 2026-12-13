from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
src("personagens")
src("mecanica")
src("lanterna")
base(90, "02   /   Mau contato")
offlume()
marks(
    (1, "Em repouso"),
    (15, "Procura o botão"),
    (25, "Curto"),
    (36, "Curto"),
    (47, "Longo"),
    (70, "Solta a mola"),
    (80, "Escuta"),
)
arm = Hand()
stem = button()
bulb()
eyes(lambda f, i: (0.09, 0.142, 0.18, 0.75 - 0.41 * hit(f, 47, 4), 0, 0, 1.1))
camM = lampM(*head02(30))
for f in frames():
    hl, hr = head02(f)
    bc, br = chest02(f)
    M = lampM(hl, hr)
    pose(f, hl, hr, chest=(bc, br))
    cm = chestM(bc, br)
    W, R = keytap(arm, stem, f, M, cm, f)
    power = lumen(f - 24.56, 0.015, 1.52, 0.565) * (
        0.99 + 0.025 * cos(0.882 * f) + 0.046 * cos(0.543 * f)
    )
    change_lamp(f, power, 0.79 + 0.16 * min(power, 1))
    w = step(f, -39, 97)
    press = hit(f, 25.66, 1.97) + hit(f, 36.81, 1.78) + hit(f, 47.85, 2.08)
    fade = step(f, 56, 102)
    q = step(f, 6, 27) - 0.83 * step(f, 45, 67)
    p = (
        -0.48 + 0.584 * w,
        -2.809 + 0.295 * w,
        0.594 - 0.206 * w + 0.015 * sin(0.06 * f) + 0.004 * press,
    )
    aim = (
        0.173 - 0.039 * w + 0.051 * fade,
        -0.013,
        0.332 + 0.008 * w - 0.007 * press + 0.065 * fade - 0.015 * hit(f, 3, 3.61),
    )
    focus = (0.134 + 0.11 * step(f, 6, 22), -0.151 - 0.042 * q, 0.319)
    lensPose(f, camM, p, aim, focus, 57.86 + 2.546 * w, 1.614 - 0.299 * fade, 0.018 - 0.031 * w)
arm.finish()
package_ocean()
G = bpy.data.collections.get("Luz   /   oficina submarina")
for n, xyz, col, pow, sx, sy in [
    ("Manete", (0.723, -0.186, 0.807), (0.956, 0.655, 0.447), 1.5, 0.365, 0.305),
    ("Desenho do cobre", (0.91, 0.74, 0.47), (0.183, 0.797, 1.0), 4.1, 0.565, 0.071),
]:
    a = light(n, col, pow, sx, xyz, (0.281, -0.02, 0.125), p=lamp, sy=sy)
    a.light_linking.receiver_collection = G
# Faint bubbles slide up the sides of the lens, not across the filament.
for o in s.objects:
    if o.name.startswith("Bolha") and o.location.y < -0.02:
        hide(o)
src("macro")
marcoblend()
droplet_field(239, "E", (-2.272, 0.311, 2.661), (0.083, 0.25, 0.387), (0.005, 0.03), 10)
droplet_field(72, "D", (-0.417, 0.873, 2.41), (0.055, 0.15, 0.531), (0.004, 0.021), 15)
if "corte" in args:
    hide(pref("Filamento   /   ar quente"))
    get("Lanterna").visible_glossy = False
if "semvidro" in args:
    hide(get("Vidro de sílica"))
s.cycles.samples = 52
next(n for n in s.compositing_node_group.nodes if n.bl_idname == "CompositorNodeGlare").inputs[
    "Strength"
].default_value = 0.946
finish(28)
render_list()
