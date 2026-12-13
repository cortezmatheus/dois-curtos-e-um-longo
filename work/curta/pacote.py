"""Pack the editable shot with corresponding section of score and a native hero plate."""

from pathlib import Path
import wave, sys, os, bpy

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from monta import shots, validate

s = bpy.context.scene
tag = sys.argv[sys.argv.index("--") + 1][2:]
folder = D.parent.parent / "outputs" / "Filme" / "Blender"
folder.mkdir(parents=True, exist_ok=True)
titles = {
    "01": "A ronda",
    "02": "Mau contato",
    "02b": "Escuta",
    "03": "O eco azul",
    "04": "Esconde-esconde",
    "05": "O primeiro toque",
    "06": "Lá em cima",
    "07": "Um fio de luz",
    "08": "A reserva",
    "09": "A decisão",
    "10": "No escuro",
    "11": "A resposta",
    "12": "Um farol novo",
}
titles["05"] = "O primeiro toque - Bronze"
title = titles[tag]
frames = shots[tag]
start = sum(list(shots.values())[: list(shots).index(tag)])
assert frames == s.frame_end
base = D / ("t" + tag)
s.render.fps = 24
s.render.resolution_x = 1920
s.render.resolution_y = 1080
s.render.resolution_percentage = 100
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "16"
s.render.filepath = "//render/" + tag + "/"
s.render.use_motion_blur = True
s.render.use_sequencer = False
s.render.use_persistent_data = True
s.render.use_lock_interface = False
s.sync_mode = "AUDIO_SYNC"
s.cycles.device = "CPU"
s.render.threads_mode = "FIXED"
s.render.threads = 8
bpy.context.preferences.filepaths.save_version = 0
sound = D / ("som-" + tag + ".wav")
if tag != "05":
    with wave.open(str(D / "som-42.wav"), "rb") as data:
        data.setpos(start * 2000)
        buf = data.readframes(frames * 2000)
        with wave.open(str(sound), "wb") as target:
            target.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
            target.writeframes(buf)
v = s.sequence_editor_create()
strip = v.strips.new_sound("Trilha e efeitos   •   " + title, str(sound), channel=1, frame_start=1)
strip.sound.name = title + "   /   48 kHz"
strip.sound.pack()
strip.sound.filepath = "//Som/" + sound.name
strip.volume = 1.61 if tag == "05" else 1.0
strip.show_waveform = True
herof = int(sys.argv[-1])
imfile = base / ("%04d.png" % herof)
assert validate(imfile, 1920, 1080)[2] >= 8
im = bpy.data.images.load(str(imfile))
im.name = title + "   •   Cycles   /   " + str(herof)
im.colorspace_settings.name = "sRGB"
im.pack()
im.filepath = "//Fotograma/" + imfile.name
im.use_fake_user = True
# The default workspace is the live camera. The 'Fotograma' tab gives a full-quality reference quickly.
workspace = bpy.data.workspaces
workspace["Layout"].name = "Cena 3D"
stage = workspace["Rendering"]
stage.name = "Fotograma"
for a in stage.screens[0].areas:
    if a.type == "IMAGE_EDITOR":
        sp = a.spaces.active
        sp.image = im
        for prop in ("show_region_ui", "show_region_toolbar", "show_region_tool_header"):
            if hasattr(sp, prop):
                setattr(sp, prop, False)
        sp.display_channels = "COLOR"
workspace["Animation"].name = "Animação"
s.frame_set(1)
if s.sequence_editor:
    s.sequence_editor.active_strip = strip
info = bpy.data.texts.new("LEIA-ME    /    " + title)
info.write(
    "Dois Curtos e Um Longo    |    "
    + title
    + "\n\nPlano "
    + tag
    + "   •   "
    + str(s.frame_end)
    + " quadros a 24 fps\n\nA aba Cena 3D abre com a câmera e a animação editável. Em Fotograma há um quadro de referência do Cycles. A visualização sólida usa cores de trabalho. Para ver os materiais e reflexos da cena, use a renderização.\n\nO som e as texturas usadas por este plano estão empacotados. Os marcadores identificam os tempos dos principais gestos.\n"
)
print(tag, frames, strip.frame_final_duration, strip.sound.packed_file is not None)
path = folder / (tag + " - " + title + ".blend")
if path.exists() and "overwrite" not in sys.argv:
    print("Pacote já foi criado e verificado. Preservando edições locais.")
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    with path.open("r+b") as f:
        os.fsync(f.fileno())
