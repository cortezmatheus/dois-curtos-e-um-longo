# Small-scale details shared by the two macro shots and the new beacon.
def button():
    ctrl = get("Botão")
    hide(ctrl)
    c = lamp.users_collection[0]
    xy = (0.385, -0.056)
    drum("Botão   /   bucha", 0.0605, 0.061, darkmetal, lamp, (*xy, 0.118), bevel=0.011, nu=68, c=c)
    ring("Botão   /   friso", 0.0548, 0.003, edge, lamp, (*xy, 0.145), nu=72, c=c)
    drum("Botão   /   junta", 0.047, 0.011, dark, lamp, (*xy, 0.1531), bevel=0.002, nu=64, c=c)
    stem = create("Botão   /   curso", None, c, lamp, (*xy, 0.202))
    drum("Haste", 0.038, 0.067, brass, stem, (0, 0, -0.045), bevel=0.005, nu=64, c=c)
    ring("Protetor", 0.038, 0.00194, edge, stem, (0, 0, -0.029), nu=64, c=c)
    lathe(
        "Chapéu",
        [
            (0, -0.019),
            (0.04, -0.019),
            (0.049, -0.018),
            (0.052, -0.015),
            (0.052, -0.006),
            (0.049, -0.0025),
            (0.043, -0.0012),
            (0.027, -0.00035),
            (0, 0),
        ],
        edge,
        stem,
        nu=92,
        c=c,
    )
    ring("Rebaixo", 0.036, 0.0011, darkmetal, stem, (0, 0, -0.0011), nu=64, c=c)
    return stem


def bulb():
    c = lamp.users_collection[0]
    # Fasteners supporting the floating coil. Rear return electrode and ceramic bushings.
    drum(
        "Contato   /   isolante",
        0.115,
        0.028,
        darkmetal,
        lamp,
        (0, 0, 0.189),
        bevel=0.004,
        nu=64,
        c=c,
    )
    ring("Contato   /   contato central", 0.078, 0.007, edge, lamp, (0, 0, 0.207), nu=68, c=c)

    def line(n, pts, r, ma):
        data = bpy.data.curves.new(n, "CURVE")
        data.dimensions = "3D"
        data.bevel_resolution = 4
        data.bevel_depth = r
        data.resolution_u = 8
        a = data.splines.new("BEZIER")
        a.bezier_points.add(len(pts) - 1)
        for p, xyz in zip(a.bezier_points, pts):
            p.co = xyz
            p.handle_left_type = "AUTO"
            p.handle_right_type = "AUTO"
        data.materials.append(ma)
        create(n, data, c, lamp)

    start = V((0, 0.125, 0.193))
    end = V((0.125 * sin(17.524), 0.125 * cos(17.524), 0.518))
    line(
        "Retorno",
        [
            (-0.054, 0.042, 0.193),
            (-0.06, 0.151, 0.228),
            (-0.087, 0.17, 0.486),
            (-0.108, 0.147, 0.517),
            end,
        ],
        0.0046,
        brass,
    )
    line("Condutor", [(0.06, 0.042, 0.194), (0.043, 0.084, 0.203), start], 0.0066, darkmetal)
    ball("Solda   /   retorno", 0.009, edge, lamp, end, nu=22, c=c)
    for x in (-0.054, 0.06):
        drum(
            "Contato   /   cerâmica",
            0.019,
            0.048,
            mat("Porcelana"),
            lamp,
            (x, 0.039, 0.203),
            bevel=0.004,
            c=c,
        )
        ring("Contato   /   cerâmica", 0.018, 0.0021, brass, lamp, (x, 0.039, 0.221), c=c)
    ring("Selo   /   borracha", 0.33, 0.006, dark, lamp, (0, 0, 0.118), nu=132, c=c)
    ring("Selo   /   cristal", 0.333, 0.003, edge, lamp, (0, 0, 0.127), nu=144, c=c)
    for j in range(4):
        t = j * pi / 2 + 0.45
        xx = 0.35 * cos(t)
        yy = 0.35 * sin(t)
        drum(
            "Grampo   /   gaiola",
            0.031,
            0.037,
            brass,
            lamp,
            (xx, yy, 0.137),
            bevel=0.005,
            nu=56,
            c=c,
        )
        drum(
            "Grampo   /   estribo",
            0.033,
            0.01,
            edge,
            lamp,
            (xx, yy, 0.154),
            bevel=0.0025,
            nu=56,
            c=c,
        )
        ring("Grampo   /   cintilha", 0.021, 0.0023, edge, lamp, (xx, yy, 0.185), nu=44, c=c)
        a = drum(
            "Rebite   /   trópico",
            0.021,
            0.026,
            brass,
            lamp,
            (xx * 1.03, yy * 1.03, 0.388),
            (0, pi / 2, t),
            0.004,
            nu=44,
            c=c,
        )
        drum("Rebite   /   ponta", 0.012, 0.005, edge, a, (0, 0, 0.013), bevel=0.002, nu=32, c=c)
    # A sparse field of surface defects in the outer quartz.
    rng = random.Random(1696)
    m = solid("Quartzo   /   sal fóssil", (0.136, 0.181, 0.164), 0.281, 0.32)
    pts = []
    faces = []
    for j in range(514):
        a = rng.uniform(-pi, pi)
        frac = rng.random() ** 2.0
        k = frac * (0.0002 + 0.00173 * rng.random() ** 2)
        if k < 0.00026:
            continue
        h = rng.uniform(0.139, 0.601)
        if h > 0.36:
            z = 0.36 + 0.304 * sin((h - 0.36) / 0.242 * 1.16)
            r = 0.332 * cos((h - 0.36) / 0.242 * 1.16)
        else:
            r = 0.332
            z = h
        ctr = V(((r + 0.0004) * cos(a), (r + 0.0004) * sin(a), z))
        i = len(pts)
        pts.extend([ctr + v * k for v in (X3, Y3, -X3, -Y3, Z3, -Z3)])
        for j in range(4):
            faces.extend([(i + j, i + (j + 1) % 4, i + 4), (i + j, i + 5, i + (j + 1) % 4)])
    make_mesh("Sal   /   gotículas no quartzo", pts, faces, m, lamp, c)


def head02(t):
    # Creak of his neck as he pushes against the spring. Secondary overshoot follows the clicks.
    rl = (
        hit(t, 25.8, 2.22)
        + 0.87 * hit(t, 36.75, 2.119)
        + 0.57 * hit(t, 47.79, 2.83)
        + 0.46 * env(t, 49, 51, 65, 72)
    )
    r = step(t, 64, 107)
    hl = V(
        (
            -1.531 + 0.027 * sin(t * 0.043) - 0.033 * r,
            0.008 + 0.011 * cos(0.041 * t),
            1.908 - 0.013 * rl + 0.007 * cos(t * 0.12) + 0.037 * r,
        )
    )
    hr = V(
        (
            0.047 + 0.012 * sin(t * 0.074) - 0.159 * r,
            -0.025 + 0.017 * sin(t * 0.054) + 0.009 * rl + 0.117 * r,
            0.277 + 0.025 * cos(t * 0.048) + 0.343 * r,
        )
    )
    return hl, hr


def chest02(t):
    return V((-1.57, 0.0, 0.535)), V((0.027, 0.042, 0.316 - 0.08 * step(t, 80, 103)))


def keytap(arm, stem, f, M, cm, t):
    # Signed stroke from a fingertip hovering over the sprung switch. Negative values push the cap down.
    motion = Track(
        (-30, 1.983),
        (1, 1.03),
        (9, 0.298),
        (15, 0.083),
        (19, 0.063),
        (21, 0.082),
        (23, 0.049),
        (24.92, -0.021),
        (26.3, -0.023),
        (27.97, -0.017),
        (31, 0.061),
        (32.7, 0.074),
        (34, 0.055),
        (35.96, -0.023),
        (37.21, -0.023),
        (38.651, -0.012),
        (42.066, 0.056),
        (43, 0.059),
        (44, 0.054),
        (47.0, -0.023),
        (48.32, -0.022),
        (57, -0.0179),
        (65, -0.021),
        (67.32, -0.019),
        (70, 0.008),
        (76, 0.102),
        (81, 0.087),
        (84, 0.104),
        (89, 0.265),
        (97, 1.2),
        (107, 1.89),
    )

    def act(a):
        return step(a, 6, 20) * step(a, 94, 79)

    press = motion(t)
    ctrl = V((0.385, -0.056, 0.202 + min(0, press)))
    at(stem, f, ctrl)
    fly = 1 - step(t, 0, 18)
    up = step(t, 80, 105)
    finger = ctrl + V(
        (
            0.007 + 0.688 * fly + 0.322 * fly * fly + 0.67 * up + 0.004 * cos(0.27 * t),
            -0.015 + 0.224 * fly - 0.131 * up,
            max(press, 0) * 0.24 + act(t) * max(press, 0) * 0.76,
        )
    )
    finger.z += 0.084 * fly + 0.074 * up
    q = Euler(
        (
            -0.199 + 0.086 * sin(0.104 * t),
            3.49
            + 0.27 * fly
            + 0.14 * up
            + 0.059 * sin(0.135 * t)
            + 0.454 * (motion(t - 1) - press),
            0.012 - 0.242 * fly - 0.34 * up,
        )
    ).to_quaternion()
    arm.curl(
        f,
        lambda a, j, h: [0.626, 0.555, -0.037 + 0.41 * motion(t - 0.52 * h), 0.217][j]
        + 0.03 * sin(0.24 * t + 0.32 * j),
        spread=0.066,
    )
    W = M @ (finger - arm.grip(q))
    R = M.to_quaternion() @ q
    arm.arm(f, shoulder(cm), W, R, (1, 0.36 - 0.729 * up, -0.111), (0, -1, 0.17))
    return W, R
