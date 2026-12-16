#!/usr/bin/env python3
"""
Manuscript paper for the Score film: Warm White #F4F1EB with the tooth of a real sheet.

Three layers, all very low contrast and deterministic (seeded): a fine grain (the pulp), a soft "cloud" at
~60 px (formation: how fibres clump in cotton paper; not a gradient, it has no direction), and a few hundred
short pale fibres. Mean colour stays exactly Warm White so the brand ground is unchanged.

  python3 tools/paper.py paper.jpg 2048 2048
"""
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

out = sys.argv[1]
W = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
H = int(sys.argv[3]) if len(sys.argv) > 3 else 2048
rng = np.random.default_rng(1810)  # fixed seed: the same sheet every render

base = np.array([0xF4, 0xF1, 0xEB], dtype=np.float64)

grain = gaussian_filter(rng.standard_normal((H, W)), 0.7)
grain /= grain.std()
cloud = gaussian_filter(rng.standard_normal((H, W)), 22)
cloud /= cloud.std()
tooth = gaussian_filter(rng.standard_normal((H, W)), 3.0)
tooth /= tooth.std()

lum = 2.1 * grain + 1.3 * cloud + 0.9 * tooth

# fibres: short, gently curved, a touch lighter or darker than the sheet
fib = np.zeros((H, W))
for _ in range(900):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    a = rng.uniform(0, np.pi)
    L = rng.uniform(14, 60)
    bend = rng.normal(0, 0.03)
    s = 1 if rng.random() < 0.55 else -1
    amp = rng.uniform(0.6, 1.6) * s
    for i in range(int(L)):
        a += bend
        x += np.cos(a)
        y += np.sin(a)
        xi, yi = int(x) % W, int(y) % H
        fib[yi, xi] += amp
fib = gaussian_filter(fib, 0.6) * 2.2
lum += fib

lum -= lum.mean()
# warm the shadows a hair (paper darkens toward sand, not grey)
img = base[None, None, :] + lum[..., None] * np.array([1.0, 1.0, 1.12])[None, None, :]
img = np.clip(np.round(img), 0, 255).astype(np.uint8)
Image.fromarray(img).save(out, quality=93, subsampling=0)
print(out, img.reshape(-1, 3).mean(0), img.reshape(-1, 3).std(0))
