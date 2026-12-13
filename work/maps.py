# Procedural maps for a radial net of canals and a projected underwater light field.
import numpy as np, cv2, math, random, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
random.seed(802)
rng = np.random.default_rng(54627)


def noise(w, h, ni, nj):
    return cv2.resize(
        rng.standard_normal((nj, ni), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC
    )


def clamp(a):
    return np.clip(a, 0, 1)


def gauss(a):
    return np.exp(-a * a)


W, H = 4096, 1024
v, u = np.mgrid[0 : 1 : complex(H), 0 : 1 : complex(W)].astype(np.float32)
ch = np.zeros((H, W), np.uint8)
dots = ch.copy()


def canal(x, y, dist, dr, width, n, l=0):
    for i in range(n):
        x0, y0 = x, y
        dr = dr * 0.88 + random.gauss(0, 0.88 + l * 0.32)
        x += dr + random.uniform(-1.2, 1.2)
        y += dist * random.uniform(0.76, 1.21)
        w = max(1, round(width * (1 - 0.64 * (i / n))))
        cv2.line(
            ch,
            (round(x0), round(y0)),
            (round(x), round(y)),
            random.randint(158, 255),
            w,
            cv2.LINE_AA,
        )
        if random.random() < (0.125 if l == 0 else 0.09) and l < 2:
            canal(
                x,
                y,
                dist * 0.7,
                random.choice([-1, 1]) * random.uniform(3, 6),
                w * 0.52,
                random.randint(6, 23),
                l + 1,
            )
        if random.random() < 0.3:
            cv2.circle(
                dots,
                (round(x) + random.randint(-8, 8), round(y)),
                random.choice((1, 1, 2, 3)),
                random.randint(85, 255),
                -1,
                cv2.LINE_AA,
            )


for i in range(32):
    canal((i + 0.5) * W / 32, random.randint(150, 365), 6, 0, random.uniform(2.0, 3.2), 140)
for j in range(10800):
    x = random.randrange(W)
    y = int(H * random.random() ** 0.61)
    r = int(random.paretovariate(2.4) * 1.2)
    if y > 850:
        r += 1
    cv2.circle(dots, (x, y), min(9, r), random.randint(65, 245), -1, cv2.LINE_AA)
q = 2 * np.pi * u
n = (
    0.53 * noise(W, H, 35, 12)
    + 0.25 * noise(W, H, 98, 31)
    + 0.12 * noise(W, H, 375, 80)
    + 0.10 * noise(W, H, 820, 250)
)
s = q + 0.006 * np.sin(5 * q + 12 * v) + 0.0018 * n
ch = ch.astype("f") / 255
dots = dots.astype("f") / 255
vein = 0.88 * cv2.GaussianBlur(ch, (0, 0), 0.75) + 0.72 * cv2.GaussianBlur(ch, (0, 0), 4)
filament = (
    gauss(np.sin(8 * s) / 0.054) * (0.4 + 0.6 * v)
    + 0.35 * gauss(np.sin(16 * s + 0.6 * np.sin(8 * v)) / 0.12) * v
)
strip = gauss(np.sin(8 * s + 0.10 * np.sin(32 * v)) / 0.42) * (0.5 + 0.25 * np.cos(v * 21))
grooves = (0.3 + 0.7 * np.cos(16 * s) ** 16) * (0.25 + 0.55 * v)
tissue = (
    0.14
    + 0.055 * n
    + 0.075 * strip
    + 0.13 * grooves
    + 0.08 * gauss((v - 0.65) / 0.32)
    + 0.016 * np.sin(n + 160 * s)
)
line = (vein * 0.89 + filament * 0.70) * clamp((v - 0.06) * 4)
spots = cv2.GaussianBlur(dots, (0, 0), 0.67) * 0.75
ribs = gauss((v - 0.976 - 0.009 * np.cos(32 * q)) / 0.0021) + gauss((v - 0.952) / 0.005) * 0.38
amber = (
    gauss((v - 0.900 - 0.025 * np.cos(16 * q)) / 0.095)
    * (0.16 + 0.14 * n + 0.45 * np.cos(16 * s) ** 6)
    + gauss((v - 0.990) / 0.015) * 0.48
)
out = np.stack(
    [
        clamp(tissue + 0.23 * line + 0.18 * spots),
        clamp(0.76 * line + 0.47 * ribs + 0.95 * spots),
        clamp(0.72 * amber + 0.25 * line * (np.cos(q * 16) > 0) + 0.68 * spots),
    ],
    axis=2,
)
cv2.imwrite("Corais.png", np.uint16(out[::-1, :, ::-1] * 65535))
del s, q, n, u, v, out, line, vein, canal, spots, ch, dots, tissue, filament, ribs, grooves, amber
W, H = 3840, 1920
z, x = np.mgrid[-0.52 : 0.68 : complex(H), -1.20 : 1.20 : complex(W)].astype("f")
# Light shafts converging towards a patch of sunlight.
sx, sz = -0.37, 0.64
dx = x - sx
dz = sz - z
a = np.arctan2(dx, dz)


def layers(seed, octaves, decay):
    f = a * 0
    for k in range(octaves):
        f += decay**k * np.sin(a * (seed * (2.09**k)) + random.random() * 7.0)
    return f


r = layers(13, 6, 0.8) * 0.56 + layers(24, 5, 0.69) * 0.46
r = clamp(0.4 + 0.3 * r) ** 1.6
N = (
    0.40 * noise(W, H, 12, 8)
    + 0.26 * noise(W, H, 27, 13)
    + 0.14 * noise(W, H, 48, 29)
    + 0.08 * noise(W, H, 128, 64)
)
w = clamp((z + 0.44) / 1.04)
light = gauss((dx - 0.035) / (0.30 + np.abs(dz) * 0.52)) * gauss((dz + 0.03) / 0.51)
main = gauss((dx - 0.11) / 0.63) * np.exp(np.minimum(0, (z - 0.53) * 3.2))
m = clamp(1.0 - 0.76 * abs(x + 0.04))
t = (w**2.08) * (0.45 + 0.55 * m) * (0.95 + 0.13 * N)
shaft = light * (0.6 + 1.89 * r) * (0.93 + 0.10 * N) * (0.6 + 0.40 * gauss((a - 0.28) / 0.43))
p = gauss(dx / 0.21) * gauss(dz / 0.205)
surf = (
    0.30 * noise(W, H, 32, 95)
    + 0.20 * noise(W, H, 86, 196)
    + 0.1 * noise(W, H, 140, 335)
    + 0.052 * noise(W, H, 310, 620)
)
ripple = 1 + surf * clamp((z - 0.24) * 3.6) * 0.68
fall = gauss((x - 0.09) / 0.82)
L = (0.40 * main + 0.61 * shaft + 0.70 * p * ripple) * ripple
out = np.stack(
    [
        0.0009 + t * 0.007 + L * 0.023 + p * p * 0.48,
        0.004 + t * 0.084 + L * 0.33 + p * p * 0.5,
        0.012 + t * 0.161 + L * 0.51 + p * p * 0.42,
    ],
    2,
)
# Store as a linear, square-root encoded map; decode in the material.
cv2.imwrite(
    "Abismo.png", np.uint16(clamp(np.sqrt(np.maximum(0, out[::-1, :, ::-1]) * 0.48)) * 65535)
)
print("Baked optical and anatomical maps")
