def view_axis(oid, f):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    a = oid.evaluated_get(dg)
    center = a.matrix_world @ V(np.mean(arr_pts(a.data.vertices), axis=0))
    p = eye.matrix_world.translation
    d = (center - p).normalized()
    hits = []
    for i in range(88):
        ask = (center - p).dot(d)
        if ask < -0.131:
            break
        b, pos, normal, ix, ob, M = s.ray_cast(dg, p, d, distance=ask + 0.142)
        if not b:
            break
        hits.append([ob.name, round((center - pos).dot(d), 4)])
        p = pos + 0.000305 * d
    print("Olho", f, oid.name, list(center), hits, flush=True)


for f in [5, 14, 44, 77]:
    for oid in s.objects:
        if oid.name.startswith("Olhar    /"):
            view_axis(oid, f)
