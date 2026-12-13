import bpy, sys, os, math
from pathlib import Path

s = bpy.context.scene
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from monta import shots

tag = Path(bpy.data.filepath).name.split("-")[0].strip()
print(
    "Plano",
    tag,
    "Frames",
    s.frame_end,
    "Taxa",
    s.render.fps,
    s.render.resolution_x,
    s.render.resolution_y,
    "cycles",
    s.cycles.samples,
    flush=True,
)
assert s.frame_start == 1 and s.frame_end == shots[tag] and s.render.fps == 24
assert (s.render.resolution_x, s.render.resolution_y) == (1920, 1080)
audio = s.sequence_editor.strips[0].sound
assert audio.packed_file and audio.packed_file.size >= s.frame_end * 8000
missing = []
for i in bpy.data.images:
    if i.source in ("FILE", "SEQUENCE", "MOVIE") and not i.packed_file and i.users > 0:
        missing.append(i.name)
print("Mídias externas", missing, "Som", audio.packed_file.size, flush=True)
assert not missing
imgs = [
    a.spaces.active.image
    for a in bpy.data.workspaces["Fotograma"].screens[0].areas
    if a.type == "IMAGE_EDITOR"
]
assert any(i and i.packed_file and i.size[0] == 1920 for i in imgs)
for q in ["Superfície   /   reflexo"]:
    assert bpy.data.objects[q].hide_render
poses = []
for f in sorted({1, 2, round(s.frame_end * 0.38), s.frame_end // 2, s.frame_end - 1, s.frame_end}):
    s.frame_set(f)
    poses.append(tuple(round(x, 5) for x in s.camera.location))
    assert s.camera.data.dof.focus_distance > 0
print(
    "Câmera",
    len(set(poses)),
    "posições. Objetos",
    len(s.objects),
    "Ações",
    len(bpy.data.actions),
    "Marcadores",
    [k.name for k in s.timeline_markers],
)
assert len(bpy.data.actions) > 10 and len(set(poses)) > 1
print("VERIFICADO", tag, flush=True)
