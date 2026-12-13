"""An ordinary Blender VSE timeline, cut on the 24 fps frame grid.
It remains usable without add-ons, a running script or any private paths."""

import bpy, sys, os
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from midia import specs, shots, clip, dest, orders

test = "teste" in sys.argv
assembly = ["05"] if test else orders
target = D / "mesa-teste.blend" if test else dest / "Montagem.blend"
assert test or not target.exists(), "Preservando o projeto de montagem existente."
s = bpy.context.scene
s.name = "Dois Curtos e Um Longo"
s.frame_start = 1
s.frame_end = sum(shots[q] for q in assembly)
s.sync_mode = "AUDIO_SYNC"
s.view_settings.view_transform = "Standard"
s.view_settings.look = "None"
s.view_settings.exposure = 0.0
s.view_settings.gamma = 1.0
s.sequencer_colorspace_settings.name = "sRGB"
r = s.render
r.resolution_percentage = 100
r.resolution_x = 1920
r.resolution_y = 1080
r.fps = 24
r.fps_base = 1.0
r.use_sequencer = True
r.use_compositing = False
r.threads_mode = "FIXED"
r.threads = 6
r.use_file_extension = True
if hasattr(r, "media_type"):
    r.media_type = "VIDEO"
if hasattr(r.image_settings, "media_type"):
    r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"
r.ffmpeg.codec = "H264"
r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
r.ffmpeg.audio_codec = "AAC"
r.ffmpeg.audio_mixrate = 48000
r.ffmpeg.audio_bitrate = 320
r.ffmpeg.audio_channels = "STEREO"
r.filepath = "//Exportacao/Dois-Curtos-e-Um-Longo"
s.timeline_markers.clear()
v = s.sequence_editor_create()
assert not list(v.strips)
n = 1
soundfile = D / "som-05.wav" if test else dest / "Trilha.wav"
a = v.strips.new_sound("Trilha   /   música e efeitos", str(soundfile), channel=1, frame_start=1)
a.sound.pack()
a.sound.filepath = "//" + soundfile.name
a.sound.name = "Trilha   /   estéreo, 48 kHz"
a.show_waveform = True
assert a.frame_final_duration == s.frame_end
v.channels[1].name = "Trilha"
v.channels[2].name = "Câmera"
strips = []
for i, k in enumerate(assembly):
    title = specs[k][0]
    path = clip(k)
    assert path.is_file(), str(path)
    o = v.strips.new_movie(k + "    /    " + title, str(path), channel=2, frame_start=n)
    assert o.frame_final_duration == shots[k] and o.fps == 24.0, k
    o.blend_type = "ALPHA_OVER"
    o.color_tag = (
        {
            "01": "COLOR_05",
            "02": "COLOR_02",
            "02b": "COLOR_02",
            "03": "COLOR_06",
            "04": "COLOR_06",
            "05": "COLOR_04",
            "06": "COLOR_05",
            "07": "COLOR_05",
            "08": "COLOR_01",
            "09": "COLOR_02",
            "10": "COLOR_08",
            "11": "COLOR_06",
            "12": "COLOR_04",
        }
    )[k]
    o.filepath = ("//../../outputs/Filme/" if test else "//") + "Planos/" + path.name
    s.timeline_markers.new(k + "   " + title, frame=n)
    strips.append(o)
    n += shots[k]
assert n == s.frame_end + 1


def key(obj, n, k, f):
    setattr(obj, n, k)
    obj.keyframe_insert(data_path=n, frame=f)


for obj, attr in [(a, "volume"), (strips[0], "blend_alpha")]:
    key(obj, attr, 0.0, 1)
    key(obj, attr, 1.0, 9)
for obj, attr in [(a, "volume"), (strips[-1], "blend_alpha")]:
    key(obj, attr, 1.0, s.frame_end - 14)
    key(obj, attr, 0.0, s.frame_end + 1)
if s.animation_data and s.animation_data.action:
    for lay in s.animation_data.action.layers:
        for strip in lay.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:
                        p.interpolation = "LINEAR"
info = bpy.data.texts.new("O corte")
info.write(
    "Dois Curtos e Um Longo\n\nMontagem em 24 fps. O canal de cima traz os planos com cortes secos. O de baixo tem a trilha completa, empacotada no projeto. Deixe a pasta Planos ao lado deste arquivo. Para editar um personagem, abra o arquivo do plano na pasta Blender.\n\nUse a barra de espaço para assistir. Os marcadores indicam o início de cada plano. A exportação vai para uma pasta separada chamada Exportacao.\n"
)
for q in v.strips:
    q.select = False
v.active_strip = strips[0]
s.frame_set(40 if test else 24)
for area in bpy.context.screen.areas:
    if area.type != "SEQUENCE_EDITOR":
        continue
    sp = area.spaces.active
    if hasattr(sp, "show_region_ui"):
        sp.show_region_ui = False
    if sp.view_type == "SEQUENCER":
        reg = next(x for x in area.regions if x.type == "WINDOW")
        with bpy.context.temp_override(area=area, region=reg):
            if bpy.ops.sequencer.view_all.poll():
                bpy.ops.sequencer.view_all()
bpy.context.workspace.name = "Montagem"
bpy.context.preferences.filepaths.save_version = 0
print(
    "MESA",
    s.frame_end,
    len(strips),
    r.image_settings.file_format,
    r.ffmpeg.audio_codec,
    a.sound.packed_file.size,
    flush=True,
)
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)
with target.open("r+b") as f:
    os.fsync(f.fileno())
