"""Detailed Foley recorded as parametric motion on the 42 s clock, separate from the score."""

from pathlib import Path
import numpy as np, wave, math
from numpy import sin, cos, exp, pi, maximum

D = Path(__file__).resolve().parent
import sys

sys.path.insert(0, str(D.parent))
from synthesis import (
    sr,
    N,
    un,
    dry,
    space,
    hall,
    t0,
    ease,
    shape,
    phase,
    put,
    noise,
    current,
    bubbles,
    note,
    click,
)


def read(path):
    with wave.open(str(path), "rb") as a:
        assert a.getnchannels() == 2 and a.getframerate() == sr and a.getsampwidth() == 2
        return np.frombuffer(a.readframes(N), dtype="<i2").reshape(-1, 2).astype("f") / 32768.0


def write(path, a):
    print(path.name, round(np.amax(np.abs(a)), 4), round(20 * np.log10(np.std(a)), 2))
    with wave.open(str(path), "wb") as w:
        w.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
        w.writeframes(np.int16(np.round(np.clip(a, -0.999, 0.999) * 32767)).tobytes())


def servo(st, d, g, p, n):
    t = t0(d)
    motion = np.sin(pi * t / d) ** 1.38
    z = phase(n * (0.49 + 0.683 * motion + 0.042 * sin(11 * t) + 0.013 * sin(79 * t)))
    buzz = 0.64 * sin(z) + 0.29 * sin(2 * z) + 0.18 * sin(4 * z + 0.41) + 0.063 * sin(6 * z + 0.072)
    hum = noise(t, n * 0.41, n * 3.4) * 0.301 + noise(t, 661, 1531) * 0.126
    x = g * (hum * (0.51 + 0.49 * sin(z * 0.088) ** 4) + buzz) * motion
    put(st, x, p, 0.41, 0.34)
    click(st + d * 0.917, g * 0.775, p)
    click(st + d * 0.993, g * 0.418, p)


def palm(st):
    for i in range(4):
        click(st + i * 0.037, 0.027 * (1 - 0.14 * i), 0.117 + i * 0.044)
        note(st + i * 0.037, 53 + i * 5, 0.0081, 0.107, 0.13, 3, 0.14)


def hydro(st, g, p, frequency=96, d=0.6):
    t = t0(d)
    f = frequency * exp(-2.9 * t)
    y = g * (sin(phase(f)) + 0.173 * noise(t, 110, 1184)) * exp(-t * 16) * shape(t, 0.019, 0.038)
    put(st, y, p, 0.27, 0.37)


# Primeros mecanismos. Servo, cierre y roce de la mano.
servo(16.126, 0.421, 0.027, -0.443, 363)
servo(16.64, 0.614, 0.034, 0.041, 186)
palm(17.21)
current(16.341, 0.731, 0.018, 0.54, 0.084)
bubbles(16.77, 0.37, 7, 0.019, 0.278, 0.137)
hydro(17.597, 0.051, 0.006, 151)
note(17.603, 93, 0.041, 0.657, 0.002, 3, 0.26)
for k in range(7):
    st = 17.65 + 0.053 * k
    p = -0.09 + k * 0.064
    note(st, 88 + (k % 3) * 5, 0.0121 * (1 - 0.062 * k), 0.174, p, 1, 0.42)
current(17.639, 0.656, 0.021, -0.21, 0.416)
hydro(18.095, 0.04, 0.246, 112)
servo(18.128, 0.616, 0.022, -0.21, 243)
click(18.434, 0.017, -0.11)
bubbles(18.3, 0.719, 9, 0.016, 0.15)
note(18.572, 78, 0.032, 1.26, 0.36, 1, 0.61)
note(18.59, 69, 0.021, 1.225, -0.31, 2, 0.73)
current(18.819, 0.952, 0.023, 0.186, 0.674)
servo(19.427, 0.49, 0.021, -0.26, 288)
# All new mechanical sounds go through a dark, short early-reflection field.
wet = np.zeros_like(dry)
for n in range(2):
    for k in range(27):
        ix = int(un(0.011, 0.373) * sr)
        v = un(-0.167, 0.167) * np.exp(-9 * ix / sr)
        wet[ix:, n] += space[:-ix, n] * v
    t = t0(1.221)
    ir = (
        (0.36 * noise(t, 462, 1793) + 0.87 * noise(t, 133, 859))
        * exp(-6 * t)
        * ease((t - 0.017) / 0.013)
    )
    ir *= 0.584 / (np.linalg.norm(ir) + 1e-8)
    wet[:, n] += np.fft.irfft(np.fft.rfft(hall[:, n], 2**21) * np.fft.rfft(ir, 2**21), n=2**21)[:N]
added = dry + wet
orig = read(D.parent / "farol_som.wav")
full = (orig + added * 0.958).clip(-0.946, 0.946)
write(D / "som-42.wav", full)
t = t0(4.0)
clip = full[sr * 16 : sr * 20] * shape(t, 0.097, 0.362)[:, None]
write(D / "som-05.wav", clip)
