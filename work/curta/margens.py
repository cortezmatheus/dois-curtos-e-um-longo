def clearance(step=3):
    """Evaluate geometry, including the oral arms downstream of all the bend bones."""
    for f in frames(step):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        H = head.matrix_world.inverted()
        dists = []
        for m in lume_parts:
            if not any(q in m.name for q in ["Filamentos", "Rendas", "Umbrela"]):
                continue
            a = m.evaluated_get(dg)
            points = arr_pts(a.data.vertices)
            p = points_at(points, H @ a.matrix_world)
            xyz = np.linalg.norm(p, axis=1) - 1.159
            radius = (0.767**2 + 0.449**2) / 0.898
            pos = p + np.array((0.0, 0.879 + 0.449 - radius, 0.0))
            lens = np.linalg.norm(pos, axis=1) - radius
            k = np.minimum(xyz, lens)
            dists.append("%s %.3f" % (m.name.split("   •   ")[1], np.min(k)))
        print("Livre", f, " ".join(dists), flush=True)
