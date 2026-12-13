"""Seeded stereo instruments and shared 48 kHz buffers for the score and the Foley pass.
Each pass runs in its own interpreter so both begin with the original noise seed.
"""

import numpy as np, math
from numpy import sin, cos, exp, pi, maximum

sr = 48000
N = 42 * sr
rng = np.random.default_rng(44907)
un = rng.uniform
dt = np.float32
tau = 2 * pi
dry = np.zeros((N, 2), dt)
space = np.zeros_like(dry)
hall = np.zeros_like(dry)


def t0(d):
    return np.arange(round(sr * d), dtype=dt) / sr


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def shape(t, a=0.016, r=0.26):
    return ease(t / a) * ease((t[-1] - t) / r)


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def phase(f):
    return (np.cumsum(f, dtype=np.float64) * (tau / sr)).astype(dt)


def put(st, x, p=0, s=0.24, h=0.23):
    i = round(st * sr)
    a = max(i, 0)
    b = min(N, i + len(x))
    if b <= a:
        return
    z = x[a - i : b - i]
    angle = (1 + p) * pi / 4
    if np.ndim(p):
        phi = angle[a - i : b - i]
        y = np.stack([z * cos(phi), z * sin(phi)], 1)
    else:
        y = z[:, None] * np.array([cos(angle), sin(angle)], dt)
    dry[a:b] += y
    if s:
        space[a:b] += s * y
    if h:
        hall[a:b] += h * y


def noise(t, lo, hi, order=3):
    n = len(t)
    f = np.fft.rfftfreq(n, 1 / sr).astype(dt)
    rr = np.fft.rfft(rng.standard_normal(n, dtype=dt))
    eq = ((1 + (lo / (f + 0.42)) ** (2 * order)) * (1 + (f / hi) ** (2 * order))) ** (-0.5)
    y = np.fft.irfft(rr * eq, n=n)
    return y / (np.std(y) + 1e-8)


def curve(t, pts):
    return np.interp(t, [a[0] for a in pts], [a[1] for a in pts]).astype(dt)


def current(st, d, g, p=0, q=None):
    t = t0(d)
    w = 0.65 * noise(t, 42, 225) + 0.36 * noise(t, 286, 671) + 0.118 * noise(t, 690, 2817)
    v = sin(pi * t / d) ** 1.7
    put(st, g * v * w, p if q is None else p + (q - p) * ease(t / d), 0.46, 0.32)


def bubbles(st, d, n, g, p=0.0, w=0.38):
    for _ in range(n):
        t = t0(un(0.12, 0.34))
        f = un(411, 1651)
        z = phase(f * (1.0 + un(0.04, 0.26) * ease(t / un(0.037, 0.146))))
        y = (
            (sin(z) + 0.21 * sin(2 * z) + 0.06 * sin(z * 3))
            * exp(-t * un(22, 59))
            * shape(t, 0.004, 0.044)
        )
        put(st + un(0, d), g * un(0.21, 1) * y, np.clip(p + un(-w, w), -0.99, 0.99), 0.48, 0.49)


def bellows(st, d, g, p, n, slide=4):
    t = t0(d)
    ph = phase(
        hz(n)
        * (
            2
            ** (
                ((1 - ease(t / (d * 0.8))) * slide + 0.169 * sin(3.18 * t) + 0.072 * sin(t * 26))
                / 12
            )
        )
    )
    v = (0.8 + 0.15 * sin(t * 4.2)) * (
        sin(ph)
        + 0.31 * sin(ph * 2)
        + 0.13 * sin(ph * 3)
        + 0.073 * sin(ph * 4)
        + 0.09 * noise(t, 350, 800)
    )
    put(st, g * v * sin(pi * t / d) ** 1.7, p, 0.76, 1.17)


def deep(st, n, d, amp):
    t = t0(d)
    ph = phase(hz(n) * (1 - 0.013 * exp(-t * 3.1) + 0.0013 * sin(t * 4.7)))
    y = (sin(ph) + 0.42 * sin(ph * 2) + 0.127 * sin(ph * 3) + 0.076 * sin(ph * 4)) * shape(
        t, min(0.68, d * 0.18), min(1.49, 0.52 * d)
    )
    put(st, amp * y, 0, 0.14, 0.085)


def strings(st, d, notes, g, at=0.94, rel=1.2, players=3, air=1.0):
    for k, n in enumerate(notes):
        t = t0(d + un(-0.12, 0.12))
        for j in range(players):
            speed = un(3.67, 5.18)
            am = (
                0.831
                + 0.123 * cos(t * un(1.0, 2.4) + un(0, tau))
                + 0.023 * sin(t * 27 + un(0, tau))
            )
            v = 0.0019 * sin(t * tau * speed + un(0, tau)) + 0.00187 * sin(
                t * un(0.9, 2.1) + un(0, tau)
            )
            ph = phase(hz(n) * (1 + un(-0.0048, 0.0048) + v)) + un(0, tau)
            y = 0.0
            H = [1.0, 0.42, 0.27, 0.164, 0.107, 0.087, 0.061, 0.032, 0.027, 0.019, 0.014]
            for i, w in enumerate(H):
                h = i + 1
                envelope = 0.78 + 0.216 * cos(un(0.7, 2.17) * t + un(0, tau))
                y += (
                    w
                    * (air if i >= 2 else 1)
                    * sin(h * ph + 0.02 * sin(h * 2.7 * t))
                    * envelope
                    * math.exp(-((hz(n) * h / 2253) ** 2))
                )
            z = y * shape(t, at * un(0.79, 1.19), rel * un(0.83, 1.06)) * am
            pan = 0.93 * ((j + 0.5) * 2.0 / players - 1) + un(-0.15, 0.15)
            put(st + un(-0.061, 0.071), z * (g * (0.981**k) / players**0.55), pan, 0.30, 0.931)


# Two timbres for light: bell-like partials on a felt attack, and a higher drop of glass.
def note(st, n, g, d, p, kind=0, halo=0.62):
    t = t0(d)
    f = hz(n)
    if kind == 0:
        partials = [
            (1, 1.0),
            (2.001, 0.37),
            (3.006, 0.19),
            (3.98, 0.103),
            (5.023, 0.105),
            (6.379, 0.046),
            (8.25, 0.04),
        ]
    elif kind == 1:
        partials = [(1, 1.0), (2.012, 0.22), (2.678, 0.215), (4.06, 0.042), (5.487, 0.036)]
    elif kind == 2:
        partials = [
            (1, 1.0),
            (2.001, 0.452),
            (3.01, 0.281),
            (4.045, 0.144),
            (5.068, 0.108),
            (6.11, 0.075),
            (7.17, 0.039),
        ]
    else:
        partials = [
            (1, 1.0),
            (1.005, 0.154),
            (2.4, 0.426),
            (3.69, 0.272),
            (4.35, 0.237),
            (6.28, 0.086),
        ]
    y = 0.0
    for k, (r, w) in enumerate(partials):
        onset = [0.011, 0.0019, 0.005, 0.002][kind]
        decay = [1.59, 1.19, 1.49, 3.11][kind]
        if d < 0.53:
            decay = 4.76
        ph = tau * (f * r * t + [0.002, 0.007, 0.0001, 0.0001][kind] * exp(-49 * t) * r)
        y += (
            w
            * sin(ph + 0.026 * sin(t * 17))
            * exp(-t * (decay + 0.864 * k))
            * shape(t, onset * (1 + k * 0.05), min(d * 0.33, 0.451))
        )
    y += 0.057 * noise(t, 400, 2310) * exp(-49 * t) * shape(t, 0.004, 0.04)
    put(st, y * g, p, 0.311, halo)
    if d > 0.65:
        put(st + 0.036, y * g * 0.19, -p, 0.31, 0.57)


def beam(st, n, g, d, p, tiny=False):
    # A tiny upward scoop and a breathing, bowed-harmonic release give the flashes a living voice.
    t = t0(d)
    ramp = ease(t / (0.028 if tiny else 0.05))
    ph = phase(hz(n) * (1.0 - (0.061 if tiny else 0.026) * (1 - ramp) + 0.00234 * sin(t * 24)))
    y = (sin(ph) + 0.22 * sin(2 * ph + 0.14) + 0.058 * sin(3 * ph)) * shape(t, 0.017, 0.32 * d)
    put(st, y * g * (0.43 if tiny else 0.572), p, 0.41, 0.66)
    note(st, n, g, d, p, 1 if tiny else 0, 0.856)
    if not tiny:
        note(st, n - 12, 0.39 * g, d * 0.93, p * 0.75, 2, 0.52)


def sign(st, n, g, p, tiny=False):
    for j, iv in enumerate([0, 7, 5]):
        beam(
            st + j * 0.46,
            n + iv,
            g * [0.97, 0.85, 1.0][j],
            [0.293, 0.264, 1.416 if tiny else 1.683][j],
            p + (0.04 * j if tiny else 0),
            tiny,
        )
        if j < 2:
            current(st + j * 0.46 - 0.06, 0.289, 0.022 * g / 0.18, p)


def click(st, g, p):
    t = t0(0.18)
    ph = tau * un(531, 762) * t
    v = (sin(ph) + 0.66 * sin(1.821 * ph) + 0.51 * sin(3.1 * ph)) * 0.56 + 0.33 * noise(
        t, 650, 5260
    )
    put(st, g * v * exp(-46 * t) * shape(t, 0.00071, 0.028), p, 0.23, 0.12)


def gear(st, g, p, d=0.391):
    t = t0(d)
    ph = phase(103 + 82 * sin(pi * t / d) ** 1.151 + 19 * t)
    x = 0.57 * sin(2 * ph) + 0.29 * sin(ph * 3) + 0.14 * sin(ph * 5) + 0.65 * noise(t, 216, 1574)
    rasp = 0.54 + 0.41 * sin(2 * pi * (t * 16 + 54 * (t * t / d * 0.5 - t * t * t / d**2 / 3)))
    put(st, x * g * rasp * shape(t, d * 0.37, d * 0.42), p, 0.42, 0.271)
    click(st + d * 0.922, 1.81 * g, p)
    click(st + d * 0.999, g, p)


def foot(st, p, g):
    gear(st - 0.39, 0.031 * g, p)
    t = t0(0.85)
    ph = phase(54 + 45 * exp(-17 * t))
    y = (
        (sin(ph) + 0.483 * sin(2 * ph) + 0.114 * sin(3 * ph))
        * shape(t, 0.011, 0.13)
        * exp(-t * 6.86)
    )
    put(
        st,
        g * (y * 0.218 + 0.095 * noise(t, 67, 480) * exp(-17 * t) * shape(t, 0.004, 0.019)),
        p,
        0.331,
        0.226,
    )
    note(st + 0.012, 48.9, 0.072 * g, 0.563, p, 3, 0.426)
    note(st + 0.024, 63.7, 0.041 * g, 0.443, p, 3, 0.271)
    current(st + 0.021, 0.625, 0.048 * g, p, p + 0.169)
    bubbles(st + 0.03, 0.46, 7, 0.027 * g, p)
