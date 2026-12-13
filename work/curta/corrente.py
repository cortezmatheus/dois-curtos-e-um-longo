"""The night procession. Every point and trail lives in one volume.
Marks are specified in a reference lens at 42 m, then projected INTO 3D.
The real camera moves independently, creating parallax through the procession.
"""


def field(u, height, distance):
    w = distance * (36 / 30.88)
    return V(((u - 0.5) * w, distance - 42.0, 6.864 + (0.5 - height) * w * 9 / 16))


def school_period(cohort, level, p):
    if level == 0:
        return 99.0
    if level == 1:
        return 63.0 + (cohort % 3) * 5.0
    if level == 2:
        return 43.0 + (cohort % 4) * 3.3
    return p * 1.17


def school_color(o, level):
    name = o.name.split("   •   ")[1]
    return {
        "Umbrela": (0.041, 0.507, 0.957),
        "Roseta": (0.628, 0.987, 1.327),
        "Rendas": (0.375, 1.05, 1.197),
        "Meridianos": (0.389, 0.789, 1.0),
        "Bordas de luz": (0.115, 0.546, 1.07),
        "Pontos de luz": (0.272, 0.863, 1.0),
        "Filamentos": (0.146, 0.649, 1.272),
    }[name]


def school_shade(part, level, f, amp, a):
    name = part.name
    if "Filamentos" in name:
        return amp * 1.26, a * 0.384
    if "Rendas" in name:
        return amp * (0.774 if level < 2 else 1.08), a * 0.461
    if "Umbrela" in name:
        return amp * 0.681, a * 1.134
    if "Roseta" in name:
        return amp * 0.871, a * 0.731
    return amp * 0.919, a * 0.793


def school_warp(title, p, phase, level):
    # adult bells are flatter than Lume. The current bends the tentacles in the
    # same direction, but the join remains attached at every pulse of each bell.
    co = p.copy()
    x, y, z = (p[..., q] for q in range(3))
    d = np.maximum(0.0, -z - 0.219)
    a = np.maximum(0.0, -z - 0.076)
    w = np.exp(-0.594 * d)
    lean = 1.0 - np.exp(-0.974 * a)
    dx = 0.389 if level == 0 else 0.621
    co[..., 0] = (
        x * (0.521 + 0.479 * w) - dx * a * lean + 0.089 * a * np.sin(2.497 * a - phase + 0.3 * x)
    )
    co[..., 1] = (
        y * (0.617 + 0.383 * w) + 0.294 * a * lean + 0.053 * a * np.sin(3.31 * a - phase + 0.33 * y)
    )
    # preserve detail at the firing rim and avoid lengthening the tips vertically
    co[..., 2] = z * (0.687 if level < 2 else 0.784) + d * (1.0 - w) * (
        0.369 if level == 0 else 0.213
    )
    co[..., 2] += 0.056 * a * np.cos(0.11 + 3.12 * a - phase + 0.473 * x)
    return co


def tide(f):
    return (
        0.011
        + 0.093 * step(f, -4, 12)
        + 0.442 * step(f, 6, 35)
        + 0.443 * step(f, 19, 48)
        + 0.144 * hit(f, 41.0, 14.378)
        + 0.118 * hit(f, 72, 11.03)
        - 0.168 * step(f, 89, 121)
    )


def school_relay(f, delay=0.0):
    t = f - delay
    return (0.0007 + 0.697 * step(t, -3, 8) + 0.247 * step(t, 5, 26)) * (
        1.0 + 0.344 * hit(t, 11.163, 4.63) + 0.069 * cos(0.147 * t)
    )


def voice(f, offset=0.0):
    t = f - 67.49 - offset
    return lumen(t, 0.0, 1.0, 0.01) * step(f, 62, 68)


def adult(j, level, X, H, D, radius, ang, spin, yaw, delay, fac, shift, lift, bloom=0.149):
    base = field(X, H, D)
    width = D * 36.0 / 30.88
    origin = V(base)
    if level == 0:
        cohort = 0
    elif level == 1:
        cohort = j % 2
    elif level == 2:
        cohort = j % 4
    else:
        cohort = j % 6
    angular = (2 * pi) / school_period(cohort, level, 34.0)
    seed = j * 0.725

    def turn(f):
        a = angular * (f - 61) + seed
        return (
            ang + 0.053 * sin(0.673 * a),
            spin + 0.086 * cos(a + 0.465),
            yaw + 0.039 * sin(a + 0.122),
        )

    # Position determined by acceleration and slip of each swimming bell.
    def pos(f):
        a = angular * (f - 61) + seed
        u = (f - 61.0) / 120.0
        velocity = u - 0.04 * cos(a)
        return origin + V(
            (
                width * shift * velocity,
                0.16 * radius * sin(a * 0.741) - u * radius * 0.354,
                width * lift * velocity + 0.082 * radius * cos(a + 0.913),
            )
        )

    def power(f):
        w = school_relay(f, delay)
        return (
            fac
            * w
            * (1.0 + 0.092 * sin(f * angular + seed) + 0.176 * voice(f, delay * 0.217 - 3.179))
            * (0.988 - 0.147 * step(f, 97, 124))
        )

    def alpha(f):
        return (0.651 if level < 3 else 0.578) * step(f, delay - 7.3, delay + 8.3)

    tint = (1.0 + 0.113 * sin(seed), 0.974 + 0.089 * sin(seed), 1.033 + 0.046 * cos(seed))
    q = nautilus(
        "Em família   /   %02d" % (j + 1),
        level,
        cohort,
        pos,
        turn,
        radius,
        power,
        tint=tint,
        alpha=alpha,
        interval=4,
        energy_interval=3,
    )
    if bloom:
        aureole(
            "Migração   /   dispersão",
            (0.018, 0.423, 1.0),
            (1.773, 1.06, 1.69),
            4.482,
            q,
            (0, 0, 0.116),
            lambda f: bloom * power(f),
        )
        if level < 2:
            aureole(
                "Migração   /   âmbar",
                (1.0, 0.244, 0.049),
                0.874,
                5.62,
                q,
                (0, 0, 0.053),
                lambda f: 0.525 * power(f),
            )
            aureole(
                "Migração   /   luz da renda",
                (0.019, 0.518, 1.0),
                0.918,
                5.712,
                q,
                (-0.434, 0.204, -0.711),
                lambda f: 0.219 * power(f),
            )
    return q


def giant_group():
    # Depth, silhouette and course set individually for the leading family.
    rows = [
        (0, 0.737, 0.209, 32.71, 7.619, -0.034, 0.153, 0.071, 17.12, 0.628, 0.105, 0.097, 0.29),
        (1, 0.896, 0.413, 40.156, 3.018, -0.207, 0.365, 0.101, 21.0, 0.689, 0.118, 0.085, 0.213),
        (1, 0.747, 0.65, 49.638, 3.446, 0.088, 0.164, 0.032, 7.7, 0.686, 0.127, 0.079, 0.231),
        (2, 0.335, 0.404, 52.74, 2.781, -0.115, 0.294, 0.064, 11.6, 0.768, 0.088, 0.088, 0.245),
        (2, 0.405, 0.282, 63.43, 2.026, -0.273, 0.491, 0.223, 19.2, 0.667, 0.107, 0.082, 0.226),
        (2, 0.412, 0.111, 56.74, 2.657, -0.238, 0.268, 0.131, 21.0, 0.542, 0.067, 0.089, 0.194),
        (2, 0.632, 0.716, 62.181, 1.984, -0.332, 0.368, 0.217, 19.6, 0.812, 0.087, 0.071, 0.212),
        (2, 0.49, 0.628, 56.49, 1.862, 0.102, 0.244, 0.251, 9.313, 0.628, 0.122, 0.104, 0.191),
        (2, 0.966, 0.302, 61.99, 2.814, -0.262, 0.246, 0.126, 22.7, 0.692, 0.146, 0.176, 0.249),
        (2, 0.564, 0.026, 48.66, 2.639, -0.247, 0.626, 0.153, 18.8, 0.749, 0.112, 0.071, 0.224),
        (3, 0.293, 0.103, 74.14, 1.227, -0.156, 0.413, 0.144, 19.3, 0.51, 0.08, 0.077, 0.211),
        (3, 0.151, 0.237, 65.21, 1.583, -0.318, 0.306, -0.041, 11.0, 0.614, 0.061, 0.066, 0.191),
        (3, 0.478, 0.802, 79.16, 1.511, -0.368, 0.312, 0.116, 15.0, 0.636, 0.074, 0.058, 0.191),
        (3, 0.871, 0.635, 54.61, 1.363, -0.294, 0.346, -0.016, 12.8, 0.686, 0.135, 0.067, 0.204),
        (3, 0.45, 0.461, 72.29, 1.191, -0.183, 0.172, 0.066, 5.12, 0.624, 0.091, 0.09, 0.222),
        (3, 0.932, 0.572, 78.18, 1.756, -0.21, 0.437, 0.024, 19.61, 0.56, 0.114, 0.058, 0.184),
    ]
    result = []
    for j, row in enumerate(rows):
        result.append(adult(j, *row))
    return result


def stream_curve(q):
    # Parameter q follows the path from the far, low curve to the upper surface.
    X = Track(
        (-2, 0.03),
        (-0.6, 0.158),
        (0.1, 0.394),
        (1, 0.571),
        (1.28, 0.566),
        (2.245, 0.333),
        (2.771, 0.299),
        (3.203, 0.354),
        (4.146, 0.692),
        (4.53, 0.717),
        (4.99, 0.601),
        (6.19, 0.214),
        (6.776, 0.118),
        (7.19, 0.122),
        (8.431, 0.386),
        (9, 0.54),
        (10.57, 0.771),
    )
    Y = Track(
        (-2, 1.615),
        (-1.0, 1.266),
        (0.12, 1.022),
        (1.01, 0.93),
        (1.41, 0.888),
        (2.43, 0.727),
        (2.82, 0.629),
        (3.23, 0.546),
        (3.974, 0.448),
        (4.54, 0.412),
        (5.15, 0.364),
        (6.378, 0.213),
        (6.89, 0.139),
        (7.32, 0.067),
        (8.087, -0.0),
        (10.0, -0.131),
    )
    D = Track(
        (-2, 117.0),
        (0.21, 109.0),
        (1.19, 92.0),
        (2.761, 73.0),
        (3.556, 86.0),
        (5.172, 105.0),
        (6.914, 89.0),
        (8.216, 73.0),
        (10.0, 92.0),
    )
    x = (
        X(q)
        + 0.061 * exp(-(((q - 2.71) / 0.792) ** 2))
        - 0.054 * exp(-(((q - 4.631) / 0.685) ** 2))
    )
    return field(x, Y(q), D(q))


def stream_wave(origin, steps=1241):
    path = np.array([stream_curve(t) for t in np.linspace(-0.68, 9.113, steps)])
    U, W, D = transport_frames(path)
    # Reparameterise by arc length to keep even density on the bends.
    dist = np.cumsum(np.linalg.norm(np.gradient(path, axis=0), axis=1))
    dist = (dist - dist[0]) / (dist[-1] - dist[0])

    def along(x, points=path):
        x = np.asarray(x)
        return np.stack([np.interp(x, dist, P) for P in points.T], axis=-1)

    return lambda q: (along(q), along(q, U), along(q, W), along(q, D))
