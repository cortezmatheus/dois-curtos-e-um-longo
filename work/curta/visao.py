from bpy_extras.object_utils import world_to_camera_view


def diagnose(f, points):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for a in points:
        start = eye.matrix_world.translation.copy()
        center = a.matrix_world.translation.copy() if hasattr(a, "matrix_world") else V(a)
        screen = world_to_camera_view(s, eye, center)
        d = (center - start).normalized()
        p = start
        names = []
        for j in range(30):
            limit = (center - p).dot(d)
            if limit < 0:
                break
            result, where, normal, ix, o, m = s.ray_cast(dg, p, d, distance=limit)
            if not result:
                break
            if o.name not in names:
                names.append(o.name)
            p = where + d * 0.001
        print(
            "trajeto",
            f,
            getattr(a, "name", "--"),
            str(center),
            round(screen.x, 3),
            round(1.0 - screen.y, 3),
            names,
            flush=True,
        )


for f in [12, 64, 114]:
    diagnose(f, [lamp, head, belly, arms[1].h, legs[1].boot, lume])
