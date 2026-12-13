from pathlib import Path
import bpy, sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from midia import specs, shots, orders

test = "teste" in sys.argv
assembly = ["05"] if test else orders
s = bpy.context.scene
v = s.sequence_editor
assert s.render.image_settings.file_format == "FFMPEG"
assert s.render.ffmpeg.audio_codec == "AAC" and s.render.fps == 24
assert len(v.strips) == len(assembly) + 1
assert s.frame_end == sum(shots[k] for k in assembly)
audio = next(q for q in v.strips if q.type == "SOUND")
assert (
    audio.sound.packed_file.size >= 8000 * s.frame_end and audio.frame_final_duration == s.frame_end
)
assert len(s.timeline_markers) == len(assembly)
clips = sorted([o for o in v.strips if o.type == "MOVIE"], key=lambda x: x.frame_start)
print("Montagem", s.frame_end, len(clips), "áudio", audio.sound.packed_file.size)
r = s.render
if hasattr(r, "media_type"):
    r.media_type = "IMAGE"
if hasattr(r.image_settings, "media_type"):
    r.image_settings.media_type = "IMAGE"
r.image_settings.file_format = "PNG"
r.resolution_percentage = 25
start = 1
for o, k in zip(clips, assembly):
    media = o.filepath.replace(chr(92), "/")
    assert media.startswith("//") and media.endswith("Planos/" + k + ".mp4"), o.filepath
    assert Path(bpy.path.abspath(o.filepath)).is_file(), o.filepath
    assert o.frame_start == start and o.frame_final_duration == shots[k] and o.channel == 2
    f = start + specs[k][2] - 1
    s.frame_set(f)
    assert o.blend_alpha > 0.999 and audio.volume > 0.999
    print(o.filepath, start, shots[k], o.colorspace_settings.name, flush=True)
    r.filepath = str(D / ("vse-" + k + ".png"))
    bpy.ops.render.render(write_still=True)
    start += shots[k]
print("MONTAGEM VERIFICADA", flush=True)
