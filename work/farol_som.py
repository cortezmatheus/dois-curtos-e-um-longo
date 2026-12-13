"""Farol • dois breves e um longo. Maquete sonora e partitura, estéreo, 42 segundos."""

from pathlib import Path
import wave, math
import numpy as np
from numpy import sin, cos, exp, pi, maximum

D = Path(__file__).resolve().parent
from synthesis import (
    sr,
    N,
    un,
    dt,
    dry,
    space,
    hall,
    t0,
    ease,
    shape,
    phase,
    put,
    noise,
    curve,
    current,
    bubbles,
    bellows,
    deep,
    strings,
    note,
    beam,
    sign,
    click,
    gear,
    foot,
)

T = t0(42)
# Hydrophone bed with long troughs of almost silence between the replies.
sea = curve(
    T,
    [
        (0, 0.65),
        (2, 1),
        (4.8, 0.54),
        (7, 0.64),
        (9.4, 0.88),
        (11, 0.4),
        (14, 0.64),
        (16, 0.53),
        (17.6, 0.3),
        (18.2, 0.66),
        (20.9, 1.2),
        (22, 0.8),
        (24, 0.99),
        (25, 1.13),
        (26, 0.71),
        (28, 1.23),
        (29, 0.41),
        (30, 0.16),
        (31.8, 0.11),
        (32.91, 0.23),
        (35, 1.28),
        (37, 0.86),
        (38.5, 0.29),
        (41, 0.42),
        (42, 0.1),
    ],
)
for p in (-0.86, 0.86):
    n = 0.0
    for center, duration in [
        (1.7, 7.7),
        (6.9, 6.9),
        (11.3, 6.5),
        (15.9, 8.5),
        (21.4, 8.6),
        (26, 6.8),
        (29.4, 5.2),
        (32.2, 4.1),
        (35.2, 6.5),
        (39.9, 7.8),
    ]:
        t = t0(duration)
        st = center - duration * 0.5
        amp = sea[np.clip(np.arange(len(t)) + round(st * sr), 0, N - 1)]
        swell = sin(pi * t / duration) ** 1.4
        w = (
            0.025 * noise(t, 27, 104)
            + 0.014 * noise(t, 114, 382)
            + 0.0047 * noise(t, 451, 1442)
            + 0.0015 * noise(t, 1540, 3618)
        )
        put(st, w * amp * swell, p, 0.21, 0.04)
for a, d, n, g, p in [
    (0, 4.4, 30, 0.021, -0.14),
    (5.9, 3.5, 19, 0.013, 0.31),
    (10.1, 3, 21, 0.013, 0.45),
    (13.2, 3.3, 29, 0.028, 0.09),
    (17, 2.3, 14, 0.021, -0.17),
    (20.5, 5.8, 25, 0.018, 0.13),
    (26, 2.9, 66, 0.039, -0.11),
    (31.25, 0.4, 3, 0.009, 0.12),
    (33.4, 3.2, 67, 0.022, 0.25),
    (37.1, 3.88, 17, 0.017, -0.14),
]:
    bubbles(a, d, n, g, p)
for st, p, g in [
    (0.638, -0.459, 0.67),
    (1.734, -0.316, 0.79),
    (2.896, -0.21, 0.88),
    (4.018, -0.072, 0.84),
]:
    foot(st, p, g)
bellows(0.06, 3.49, 0.047, 0.65, 52, 2.54)
deep(-0.7, 35, 5.86, 0.078)
strings(-0.71, 6.43, [47, 54, 61], 0.058, 1.675, 1.94, air=0.471)
note(1.179, 66, 0.064, 2.259, 0.382, 2)
note(2.36, 61, 0.039, 2.18, -0.271, 2)
gear(4.296, 0.042, -0.21, 0.461)
click(4.879, 0.116, -0.26)
sign(5.0, 69, 0.183, -0.199)
strings(5.86, 4.754, [43, 54, 59, 62], 0.048, 0.989, 1.43, air=0.477)
deep(5.76, 31, 4.21, 0.097)
bellows(6.187, 3.611, 0.033, -0.407, 62, -3.0)
note(8.15, 66, 0.068, 1.573, 0.161, 2)
note(8.83, 64, 0.046, 1.466, 0.21, 2)
current(9.33, 1.8, 0.055, 0.93, 0.25)
bubbles(10.339, 0.417, 16, 0.04, 0.537)
sign(11.0, 81, 0.118, 0.37, True)
deep(11.81, 38, 4.16, 0.115)
strings(11.629, 4.419, [45, 54, 61, 64, 69], 0.058, 0.84, 1.311, air=0.61)
bellows(12.424, 2.67, 0.047, 0.386, 69, 1.86)
for st, n, p, g in [
    (13.43, 57, -0.33, 0.125),
    (13.913, 62, -0.16, 0.097),
    (14.36, 66, 0.087, 0.139),
    (14.59, 69, 0.41, 0.094),
    (15.059, 76, 0.612, 0.071),
    (15.518, 74, 0.341, 0.1),
    (16.01, 71, 0.07, 0.102),
    (16.47, 69, -0.11, 0.115),
    (16.924, 66, -0.24, 0.137),
]:
    note(st, n, g, 1.19, p, 2 if n < 74 else 1, 0.656)
strings(14.686, 3.506, [47, 55, 62, 66], 0.048, 0.84, 1.019, air=0.531)
gear(15.327, 0.033, -0.29, 0.318)
current(15.43, 1.619, 0.049, 0.19, -0.61)
bubbles(16.944, 0.533, 14, 0.044, -0.13)
click(17.599, 0.144, -0.142)
note(17.6, 86, 0.108, 1.086, -0.114, 1, 0.79)
note(17.606, 74, 0.081, 0.672, -0.094, 3, 0.66)
for i, nt in enumerate([81, 83, 88, 86]):
    st = 17.846 + i * 0.141
    beam(st, nt, 0.081 - i * 0.0081, 0.126, 0.08 + 0.098 * i, True)
note(18.568, 66, 0.121, 1.65, -0.218, 2)
note(19.09, 62, 0.113, 1.62, 0.174, 2)
gear(19.49, 0.021, -0.08, 0.427)
# The lights recede above the two characters, then the reply from the little bell cracks.
strings(19.573, 4.639, [46, 53, 60, 62], 0.051, 1.198, 1.235, air=0.477)
deep(19.97, 34, 4.11, 0.095)
bellows(19.789, 3.389, 0.039, 0.562, 72, 4.4)
for i, n in enumerate([86, 88, 89]):
    note(20.459 + 0.619 * i, n, 0.093 * 0.677**i, 1.584, 0.26 + 0.263 * i, 1, 1.41)
for st, n, g, d in [
    (22.647, 81, 0.106, 0.239),
    (23.106, 88, 0.057, 0.139),
    (23.548, 86, 0.038, 0.113),
    (23.717, 85.33, 0.025, 0.064),
]:
    beam(st, n, g, d, 0.16, True)
current(22.917, 1.61, 0.042, 0.61, -0.41)
note(23.807, 49, 0.177, 1.916, -0.12, 2)
deep(23.641, 33, 4.469, 0.062)
bellows(23.65, 2.526, 0.054, -0.37, 61, -2.39)
gear(24.169, 0.044, -0.22, 0.512)
click(24.832, 0.13, -0.168)
gear(24.936, 0.05, -0.24, 0.554)
current(24.5, 2.66, 0.08, -0.38, 0.35)


def charge(st, d):
    t = t0(d)
    ph = phase(110 * (1 + ease(t / d)) * (1 + 0.004 * sin(t * 37)))
    y = (sin(ph) + 0.49 * sin(3 * ph) + 0.16 * sin(7 * ph) + 0.079 * noise(t, 712, 1921)) * shape(
        t, d * 0.84, 0.139
    )
    put(st, y * 0.061, -0.129, 0.38, 0.61)


charge(24.71, 1.291)
sign(26.0, 69, 0.221, -0.06)
strings(25.284, 3.813, [45, 52, 57, 62, 64], 0.075, 1.68, 0.409, air=0.74)
deep(26.661, 35, 2.43, 0.155)
bellows(26.575, 2.362, 0.121, 0.172, 74, -7)
current(26.555, 2.443, 0.108, -0.19, 0.44)
current(26.618, 2.319, 0.091, 0.13, -0.45)
note(26.92, 86, 0.091, 2.12, 0.521, 1, 1.05)
note(27.321, 81, 0.047, 1.47, -0.42, 1, 0.912)
# Wick fracture: a short, tight copper-wire snap and a very quiet halo.
t = t0(0.771)
whine = phase(2349 - 1677 * ease(t / 0.43))
put(
    28.774,
    (sin(whine) + 0.33 * sin(whine * 1.52)) * 0.029 * shape(t, 0.149, 0.468) * exp(-2.89 * t),
    -0.16,
    0.2,
    0.21,
)
t = t0(0.238)
snap = (noise(t, 1316, 6137) * exp(-68 * t) + 0.625 * noise(t, 450, 1230) * exp(-39 * t)) * shape(
    t, 0.0005, 0.03
)
put(29, snap * 0.169, -0.123, 0.18, 0.086)
click(29.016, 0.158, -0.127)
note(29.017, 79.5, 0.096, 0.589, -0.129, 3, 0.285)
for i in range(7):
    note(
        29.05 + un(0.005, 0.273),
        un(82, 104),
        un(0.013, 0.037),
        un(0.054, 0.219),
        un(-0.4, 0.26),
        1,
        0.26,
    )
gear(29.277, 0.019, -0.15, 0.27)
note(31.278, 66, 0.015, 0.641, 0.241, 2, 0.37)
# The response appears first on the far edges; the orchestra opens on its sustained third light.
current(32.23, 1.67, 0.036, -0.72, 0.52)
for i, nt in enumerate([69, 76, 74]):
    a = 33 + i * 0.46
    d = 0.297 if i < 2 else 1.73
    for octave, pan, g in [
        (-24, 0.0, 0.169),
        (-12, -0.37, 0.131),
        (0, 0.48, 0.123),
        (12, 0.26, 0.061),
    ]:
        beam(a, nt + octave, g, d, pan, octave > 0)
    for k in range(5):
        note(
            a + un(0.022, 0.103),
            nt + (12 if k % 2 else 0) + un(-0.04, 0.047),
            un(0.011, 0.028),
            d,
            un(-0.93, 0.93),
            1,
            1.13,
        )
deep(33.527, 31, 3.521, 0.221)
strings(33.21, 3.756, [43, 50, 54, 59, 62, 69], 0.084, 0.951, 1.087, players=4, air=0.863)
strings(33.633, 4.23, [55, 62, 66, 71, 74, 81], 0.069, 1.381, 1.403, players=4, air=0.79)
bellows(33.429, 3.76, 0.11, -0.488, 62, -6.93)
bellows(33.774, 3.28, 0.064, 0.61, 74, -1.92)
current(33.17, 3.675, 0.081, -0.84, 0.82)
current(33.394, 3.842, 0.051, 0.74, -0.73)
for i, n in enumerate([55, 62, 66, 69, 74, 78, 81, 86, 90]):
    note(
        33.882 + 0.148 * i,
        n,
        0.105 * 0.898**i,
        2.353,
        0.611 * sin(i * 1.514),
        2 if i < 5 else 1,
        0.864,
    )
deep(35.842, 38, 3.629, 0.136)
strings(35.78, 3.747, [45, 50, 54, 57, 64, 69], 0.065, 0.885, 1.721, players=4, air=0.628)
for i, n in enumerate([78, 76, 74, 69]):
    note(35.756 + i * 0.466, n, [0.123, 0.111, 0.117, 0.091][i], 1.954, 0.358 - i * 0.21, 2, 0.811)
current(37.67, 1.319, 0.035, 0.35, -0.12)
bubbles(37.98, 0.51, 10, 0.021, 0.039)
click(38.803, 0.047, -0.093)
note(38.813, 74, 0.041, 0.649, -0.104, 3, 0.153)
sign(39.0, 81, 0.072, -0.093, True)
for st, n, g in [
    (39.009, 57, 0.051),
    (39.46, 64, 0.047),
    (39.92, 62, 0.081),
    (39.924, 50, 0.064),
    (39.95, 54, 0.038),
]:
    note(st, n, g, 1.887, 0.083, 2, 0.541)
# Two diffusers. Space is the curved copper and glass housing, hall the full width of the trench.
wet = np.zeros_like(dry)
for snd, sec, rate, low, high, predelay, g, early in [
    (
        space,
        1.034,
        5.1,
        195,
        5131,
        0.008,
        0.573,
        [(0.016, 0.28), (0.037, 0.20), (0.059, 0.167), (0.107, 0.113)],
    ),
    (
        hall,
        3.47,
        1.38,
        115,
        3125,
        0.056,
        0.689,
        [(0.089, 0.19), (0.148, 0.15), (0.19, 0.11), (0.309, 0.091)],
    ),
]:
    for j in range(2):
        tr = t0(sec)
        ir = (
            noise(tr, low, high) * exp(-tr * (rate + 1.67))
            + 0.62 * noise(tr, low, high * 0.437) * exp(-tr * rate)
        ) * ease((tr - predelay) / 0.027)
        ir = ir / max(1e-10, np.linalg.norm(ir)) * g
        for lag, amp in early:
            ir[int(sr * (lag + un(-0.003, 0.003)))] += amp
        nfft = 2**21 if sec < 1.61 else 2304000
        r = np.fft.rfft(ir, nfft) * np.fft.rfft(0.791 * snd[:, j] + 0.209 * snd[:, 1 - j], nfft)
        wet[:, j] += np.fft.irfft(r, nfft)[:N]
mix = dry + wet
for j in range(2):
    f = np.fft.rfftfreq(N, 1 / sr).astype(dt)
    eq = ((1 + (31 / (f + 0.01)) ** 6) * (1 + (f / 12000) ** 8)) ** (-0.5)
    mix[:, j] = np.fft.irfft(np.fft.rfft(mix[:, j]) * eq, n=N)
# Conservative mastering, low-frequency headroom, zero endpoints.
mix *= curve(
    T,
    [
        (0, 1.0),
        (23, 1.0),
        (25.7, 0.91),
        (28.91, 0.85),
        (29, 1.0),
        (32.95, 1.0),
        (33.1, 0.735),
        (34.5, 0.765),
        (37.2, 0.9),
        (38, 1.0),
        (42, 1.0),
    ],
)[:, None]
mix *= shape(T, 0.326, 0.748)[:, None]
mix = 0.852 * np.tanh(mix * 1.025)
arr = np.rint(mix * 32767).astype("<i2")
out = D / "farol_som.wav"
with wave.open(str(out), "wb") as w:
    w.setparams((2, 2, sr, 0, "NONE", "not compressed"))
    w.writeframes(arr.tobytes())
with wave.open(str(out), "rb") as w:
    assert w.getnframes() == 42 * sr and w.getnchannels() == 2 and w.getframerate() == 48000
    data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2)
    assert abs(data.astype("i4")).max() < 32767 and np.count_nonzero(data[[0, -1]]) == 0
    print(out, w.getparams())
    print(
        "Peak dBFS",
        20 * np.log10(abs(data.astype("i4")).max() / 32768),
        "rms dBFS",
        20 * np.log10(np.std(data) / 32768),
    )
    print(
        "A cada segundo",
        np.round(20 * np.log10(np.std(data.reshape(42, sr, 2), axis=(1, 2)) / 32768), 1),
    )
