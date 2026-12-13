def sand_steps():
    m = solid("Areia   /   conchas soltas", (0.38, 0.356, 0.219), 0.589, 0.065)
    b = find(m, "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (0.192, 0.306, 0.382, 1)
    b.inputs["Emission Strength"].default_value = 0.185
    for j in (-1, 0, 1, 2):
        foot = step_pos(j)
        origin = foot.copy()
        origin.z = relief(origin.x, origin.y)
        contact = C[j]
        rng = np.random.default_rng(1155 + j)
        count = 232
        a = rng.uniform(-pi, pi, count)
        rr = rng.uniform(0.29, 0.511, count)
        center = (
            np.array(origin)
            + np.outer(rr * np.sin(a), np.array(side))
            + np.outer(1.188 * rr * np.cos(a), np.array(fore))
        )
        center[:, 2] = relief(center[:, 0], center[:, 1]) + 0.011
        start = rng.uniform(0.0, 4.0, count) + contact - 0.5
        drag = rng.uniform(1.456, 3.72, count)
        speed = rng.uniform(0.278, 0.878, count)
        height = rng.uniform(0.087, 0.622, count) * rng.uniform(0.31, 1.0, count)
        scale = rng.uniform(0.0033, 0.0176, count)
        dur = rng.uniform(0.65, 1.678, count)
        vec = np.array([[0, 0, 1], [0, 0, -1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]])
        te = np.array(
            [[0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 2], [1, 3, 2], [1, 4, 3], [1, 5, 4], [1, 2, 5]]
        )
        tris = (te[None] + 6 * np.arange(count)[:, None, None]).reshape(-1, 3)

        def xyz(f):
            t = np.maximum((f - start) / 24.0, 0.0)
            u = np.maximum(0, np.minimum(1.0, t / dur))
            amp = (1.0 - np.exp(-t * drag)) * speed
            p = (
                center
                + np.outer(np.sin(a) * amp, side)
                + np.outer(np.cos(a) * amp - 0.207 * t, fore)
            )
            p[:, 2] += height * (1.0 - np.exp(-6.718 * t)) * (1.0 - u * u) + 0.019 * np.sin(
                17 * t + a
            )
            sz = scale * np.minimum(1.0, t * 21.0) * (1 - u**2) + 0.000003
            return (p[:, None] + vec[None] * sz[:, None, None]).reshape(-1, 3)

        ob = make_mesh("Impacto   /   areia", xyz(1), tris, m, c=FX)
        bake_shape(ob, xyz, 2, "Passo")
        # Slow sediment is suspended long after the heavy grains have fallen.
        for k in range(3):
            ph = k * tau / 3 + j * 0.714
            drift = 0.754 * side * cos(ph) + fore * sin(ph)
            base0 = origin + drift * 0.337

            def size(f):
                t = clamp((f - contact - 0.44 * k) / 41.0)
                r = (0.026 + 1.037 * (1.0 - (1.0 - t) ** 3)) * (
                    1.0 - 0.99997 * step(f, contact + 40 + k * 0.5, contact + 47 + k * 0.5)
                )
                return (r * 1.036, r * 0.93, r * (0.611 + 0.115 * sin(ph)))

            power = lambda f: (0.277 + 0.083 * cos(ph)) * env(
                f,
                contact + 0.5 * k - 1,
                contact + 0.5 * k + 5,
                contact + 0.5 * k + 8,
                contact + 40 + 0.5 * k,
            )
            mist = aureole(
                "Passo   /   suspensão", (0.43, 0.578, 0.628), size, 4.853, None, base0, power
            )
            for f in frames(4):
                u = clamp((f - contact - k * 0.467) / 43.0)
                amt = 1.0 - (1.0 - u) ** 2
                pos = base0 + 0.534 * drift * amt - 0.621 * fore * u + 0.232 * Z3 * amt
                at(mist, f, loc=pos)
    # A small column of exhaust bubbles rises from the compressor on every second stride.
    rng = random.Random(229)
    for j in [0, 2]:
        t = C[j] - 1.24
        anchor = root(t) - 0.826 * fore + side * (-0.357) + Z3 * 0.667
        for l in range(11):
            r = 0.008 + rng.random() ** 1.689 * 0.049
            p = anchor + V(
                (rng.uniform(-0.173, 0.071), rng.uniform(-0.152, 0.098), rng.uniform(0.0, 0.197))
            )
            birth = t + 1.161 * l
            q = ball("Bolhinhas   /   respiro", r, mat("Microbolhas"), None, p, nu=13, c=FX)
            for f in frames(3):
                u = max(0.0, (f - birth) / 24.0)
                loc = p + (
                    fore * (-0.261 * u)
                    + V(
                        (
                            0.081 * sin(u * 4.2 + l),
                            0.055 * cos(u * 5.639 + l),
                            u * (0.357 + 6.754 * r),
                        )
                    )
                )
                at(q, f, loc=loc, scale=0.0001 + 0.98 * step(f, birth, birth + 4.5))
