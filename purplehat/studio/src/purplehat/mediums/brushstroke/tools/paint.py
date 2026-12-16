#!/usr/bin/env python3
"""
Brushstroke medium: offline painter.

Builds everything the Remotion film needs to repaint a real photograph (mbse-stage.jpg, MBSE Summit 2025) as
thousands of brushstrokes in the four PhE inks on paper:

  brushes.png        sprite atlas of bristle brushstrokes (white + alpha), 12 shapes x 3 bends, 256 x 64 each
  tooth.png          paper tooth / fibre texture, multiplied over the whole sheet (neutral grey, mostly white)
  strokes-v.json     the painting for 9:16 (1080 x 1920)
  strokes-h.json     the painting for 16:9 (1920 x 1080), a recomposition from a different crop

The painter is a coarse-to-fine layered painter in the spirit of Hertzmann's "Painterly Rendering with Curved Brush
Strokes of Multiple Sizes" (SIGGRAPH 1998): for each brush size, cells whose painted colour is still far from the
(blurred) reference get a stroke; strokes follow the edge tangent of the reference (structure tensor) and stop when
the colour under them changes. What is our own: the reference is not the photo's colour but a tonal map into the
brand inks, every stroke is a semi-transparent glaze of ONE ink whose opacity is solved against what is already on
the sheet (so lights are paper showing through and darks are layered glazes, like gouache), and the sprite texture,
stroke order and timing are designed for an on-beat time-lapse.

Everything is seeded: running this twice gives identical files.

usage: python3 tools/paint.py [--preview DIR]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
MED = os.path.dirname(HERE)
STUDIO = os.path.abspath(os.path.join(MED, "../../../.."))
PHOTO = os.path.join(STUDIO, "public/purplehat/showreel/mbse-stage.jpg")

# brand inks (sRGB 0..1). Order matters: it is the ink index used by the film.
INKS = {
    "night": (0x1A, 0x10, 0x33),
    "violet": (0x2A, 0x0D, 0x6E),
    "blue": (0x25, 0x63, 0xEB),
    "paper": (0xF4, 0xF1, 0xEB),
}
INK_NAMES = list(INKS)
INK = np.array([INKS[k] for k in INK_NAMES], dtype=np.float64) / 255.0
PAPER = INK[3]

# ------------------------------------------------------------------ small noise helpers

def vnoise1(x, seed):
    """smooth 1D value noise, x any array, output 0..1"""
    rng = np.random.default_rng(seed)
    tab = rng.random(4096)
    xi = np.floor(x).astype(np.int64)
    f = x - xi
    f = f * f * (3 - 2 * f)
    a = tab[xi % 4096]
    b = tab[(xi + 1) % 4096]
    return a + (b - a) * f


def vnoise2(x, y, seed):
    rng = np.random.default_rng(seed)
    tab = rng.random((257, 257))
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    fx = x - xi
    fy = y - yi
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    def t(i, j):
        return tab[i % 257, j % 257]
    a = t(xi, yi); b = t(xi + 1, yi); c = t(xi, yi + 1); d = t(xi + 1, yi + 1)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def fbm2(x, y, seed, oct=4):
    s, amp, tot = 0.0, 1.0, 0.0
    for o in range(oct):
        s = s + amp * vnoise2(x * 2 ** o, y * 2 ** o, seed + o * 31)
        tot += amp
        amp *= 0.5
    return s / tot


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ brush sprites

SW, SH = 256, 64          # sprite cell
HW = 19.0                 # half-width of the straight stroke body in the cell (px)
BODY = 2 * HW / SH        # painted width / cell height
BENDS = [0.0, 0.5, 1.0]
NSHAPE = 12
BEND_PX = 10.0            # centreline sag of bend 1.0 at the middle of the cell (px)


def make_sprite(seed, bend):
    """one bristle brushstroke, white with alpha. Four families: loaded round, flat dry, wet filbert, scumble."""
    rng = np.random.default_rng(1000 + seed)
    kind = seed % 4
    u = (np.arange(SW) + 0.5) / SW
    y = (np.arange(SH) + 0.5) - SH / 2
    U, Y = np.meshgrid(u, y)
    yc = bend * BEND_PX * (1 - (2 * U - 1) ** 2)
    v = (Y - yc) / HW                                    # -1..1 across the body
    # head: round (pressed) for round/filbert, square for the flat brush
    hl = 0.04 + 0.04 * rng.random()
    if kind == 1:
        head = smoothstep(0.0, 0.02, U) * np.ones_like(U)
    else:
        head = np.sqrt(np.clip(1 - (1 - np.clip(U / hl, 0, 1)) ** 2, 0, 1))
    belly = 1 + 0.07 * np.sin(np.pi * U * (0.8 + 0.4 * rng.random()) + rng.random() * 3)
    taper = [0.35, 0.12, 0.45, 0.25][kind] + 0.15 * rng.random()
    tail = 1 - taper * smoothstep(0.5, 1.0, U)
    wob = 1 + 0.06 * (vnoise1(U * 5 + rng.random() * 50, seed) - 0.5)
    w = head * belly * tail * wob
    rag = 0.09 * (vnoise1(U * 60 + (v > 0) * 300 + seed * 7, seed + 3) - 0.5) + 0.05 * (vnoise1(U * 180 + (v > 0) * 900, seed + 4) - 0.5)
    body = smoothstep(w + 0.015, w - 0.05, np.abs(v) + rag)
    # bristles: clumps + single hairs that follow the (curved) body; each runs dry at its own length
    nb = [7, 11, 6, 9][kind] * (0.8 + 0.4 * rng.random())
    clump = vnoise1((v + 1) * nb * 0.45 + seed * 13.1, seed + 5)
    hair = vnoise1((v + 1) * nb * 2.6 + seed * 5.7, seed + 9)
    br = 0.6 * clump + 0.4 * hair
    reach = [0.86, 0.78, 0.92, 0.70][kind]
    end = reach + (1 - reach) * vnoise1((v + 1) * nb * 0.9 + seed * 2.3, seed + 11)
    fray = smoothstep(end + 0.01, end - 0.05, U)
    dryness = [0.55, 1.05, 0.35, 1.25][kind] * (0.8 + 0.4 * rng.random())
    load = smoothstep(0.05, 1.0, U) * dryness
    dry = smoothstep(0.0, 0.22, br - load * 0.8 + 0.22)
    # scumble: broken all along, paper tooth catching the paint
    if kind == 3:
        tooth = vnoise2(U * SW / 9.0, (Y + 40) / 1.6, seed + 13)
        dry *= smoothstep(0.30, 0.62, 0.7 * tooth + 0.4 * br)
    a = body * fray * (0.12 + 0.88 * dry) * (0.78 + 0.22 * hair)
    # paint pools at the edges of a wet stroke (ridge)
    ridge = [0.12, 0.05, 0.18, 0.0][kind]
    a *= (1 - ridge) + 2 * ridge * smoothstep(0.55, 1.0, np.abs(v) / np.maximum(w, 1e-3))
    return np.clip(a, 0, 1)


def build_atlas():
    atlas = np.zeros((NSHAPE * SH, len(BENDS) * SW))
    sprites = []
    for s in range(NSHAPE):
        row = []
        for bi, b in enumerate(BENDS):
            a = make_sprite(s, b)
            atlas[s * SH:(s + 1) * SH, bi * SW:(bi + 1) * SW] = a
            row.append(a)
        sprites.append(row)
    return atlas, sprites


def save_atlas(atlas, path):
    rgba = np.zeros(atlas.shape + (4,), dtype=np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = np.round(atlas * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(path, optimize=True)

# ------------------------------------------------------------------ paper tooth

def build_tooth(size=1920, seed=7):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    mott = fbm2(xx / 260, yy / 260, seed, 4) - 0.5             # soft cloudiness of hand-made paper
    grain = ndi.gaussian_filter(rng.standard_normal((size, size)), 0.8)
    grain /= grain.std()
    tooth = 1.0 - 0.016 * np.clip(grain, 0, None) - 0.010 * (mott + 0.5)
    img = Image.fromarray(np.uint8(np.clip(tooth, 0, 1) * 255), "L")
    d = ImageDraw.Draw(img)
    for _ in range(2600):                                      # fibres
        x, y = rng.random(2) * size
        L = 6 + rng.random() * 26
        a = rng.random() * math.pi
        pts = []
        for k in range(5):
            t = k / 4
            a2 = a + (rng.random() - 0.5) * 0.5
            pts.append((x + math.cos(a2) * L * t, y + math.sin(a2) * L * t))
        g = int(255 * (1 - 0.018 - 0.03 * rng.random()))
        d.line(pts, fill=g, width=1)
    img = img.filter(ImageFilter.GaussianBlur(0.45))
    return img

# ------------------------------------------------------------------ reference: the photo as a tonal map in brand inks

def load_photo():
    im = np.asarray(Image.open(PHOTO).convert("RGB")).astype(np.float64) / 255.0
    return im


def ramp(L, stops):
    """piecewise-linear colour ramp; stops = [(pos, rgb), ...]"""
    out = np.zeros(L.shape + (3,))
    ps = [p for p, _ in stops]
    for c in range(3):
        out[..., c] = np.interp(L, ps, [col[c] for _, col in stops])
    return out


def mixc(a, b, t):
    return tuple(np.asarray(a) * (1 - t) + np.asarray(b) * t)


def tonal_reference(photo):
    """photo -> an image made only of brand-ink mixes: night/violet glazes for the room, blue for the screen"""
    Y = photo @ np.array([0.2126, 0.7152, 0.0722])
    # local contrast so the room reads (wood, ceiling, stage) without flattening into mid violet
    base = ndi.gaussian_filter(Y, 40)
    Yc = np.clip(Y + 0.35 * (Y - base), 0, 1)
    # high-key tone curve: the painting should breathe; paper does the lights
    L = np.clip((Yc - 0.04) / 0.78, 0, 1) ** 0.62
    V, N, B, P = INK[1], INK[0], INK[2], INK[3]
    room = ramp(L, [(0.0, N), (0.18, V), (0.45, mixc(V, P, 0.50)), (0.68, mixc(V, P, 0.82)), (0.84, P), (1.0, P)])
    screen = ramp(L, [(0.0, mixc(N, B, 0.55)), (0.32, B), (0.62, mixc(B, P, 0.55)), (0.82, P), (1.0, P)])
    # the LED wall (photo px), softened so its frame is painted, not cut
    h, w = Y.shape
    yy, xx = np.mgrid[0:h, 0:w]
    sm = ((xx > 324) & (xx < 960) & (yy > 386) & (yy < 646)).astype(np.float64)
    sm = ndi.gaussian_filter(sm, 3)
    ref = room * (1 - sm[..., None]) + screen * sm[..., None]
    return ref, sm


def place_reference(ref, frame_w, frame_h, region, crop, fill=None):
    """resample the photo crop (x0,y0,x1,y1 in photo px) into region (x0,y0,x1,y1 frame px); outside = paper"""
    x0, y0, x1, y1 = region
    cx0, cy0, cx1, cy1 = crop
    out = np.ones((frame_h, frame_w, 3)) * (PAPER if fill is None else fill)
    rw, rh = x1 - x0, y1 - y0
    sub = ref[cy0:cy1, cx0:cx1]
    img = Image.fromarray(np.uint8(np.clip(sub, 0, 1) * 255))
    img = img.resize((rw, rh), Image.LANCZOS)
    out[y0:y1, x0:x1] = np.asarray(img).astype(np.float64) / 255.0
    return out


def paint_mask(frame_w, frame_h, region, seed):
    """where the painter is allowed to work: the region with a hand-torn, brushy border; corners left bare"""
    x0, y0, x1, y1 = region
    yy, xx = np.mgrid[0:frame_h, 0:frame_w].astype(np.float64)
    # distance inside the region (px), negative outside
    d = np.minimum.reduce([xx - x0, x1 - xx, yy - y0, y1 - yy])
    # rounded corners
    r = 120.0
    cx = np.clip(xx, x0 + r, x1 - r)
    cy = np.clip(yy, y0 + r, y1 - r)
    dc = r - np.hypot(xx - cx, yy - cy)
    d = np.minimum(d, dc)
    n = fbm2(xx / 140, yy / 140, seed, 4) - 0.5
    n2 = fbm2(xx / 38, yy / 38, seed + 9, 3) - 0.5
    d = d + 90 * n + 26 * n2
    return d  # > 0 inside

# ------------------------------------------------------------------ structure tensor orientation field

def orientation(ref, sigma_d, sigma_t, flow_seed, flow_scale):
    Y = ref @ np.array([0.2126, 0.7152, 0.0722])
    Ys = ndi.gaussian_filter(Y, sigma_d)
    gx = ndi.sobel(Ys, axis=1)
    gy = ndi.sobel(Ys, axis=0)
    jxx = ndi.gaussian_filter(gx * gx, sigma_t)
    jxy = ndi.gaussian_filter(gx * gy, sigma_t)
    jyy = ndi.gaussian_filter(gy * gy, sigma_t)
    tr = jxx + jyy
    det = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2)
    coh = np.where(tr > 1e-9, det / (tr + 1e-9), 0.0)
    strength = smoothstep(0.0004, 0.004, tr)
    w = coh * strength
    # doubled-angle vectors of the gradient; the edge tangent is perpendicular
    c2 = (jxx - jyy) / (det + 1e-12)
    s2 = 2 * jxy / (det + 1e-12)
    h, wd = Y.shape
    yy, xx = np.mgrid[0:h, 0:wd].astype(np.float64)
    fa = 0.25 + 1.4 * (fbm2(xx / flow_scale, yy / flow_scale, flow_seed, 3) - 0.5)   # painter's own hatch
    # tangent = gradient + 90deg  ->  doubled angle + 180deg
    tc, ts = -c2, -s2
    fc, fs = np.cos(2 * fa), np.sin(2 * fa)
    C = w * tc + (1 - w) * fc
    S = w * ts + (1 - w) * fs
    ang = 0.5 * np.arctan2(S, C)
    return ang

# ------------------------------------------------------------------ stamping (the same maths as the canvas renderer)

class Canvas:
    def __init__(self, w, h, sprites):
        self.w, self.h = w, h
        self.img = np.ones((h, w, 3)) * PAPER
        self.sprites = sprites

    def footprint(self, st):
        """alpha footprint of a stroke on the frame: (ys, xs) slice and alpha array"""
        x, y, ang, L, Wd, shape, bend, flip = st["x"], st["y"], st["a"], st["L"], st["w"], st["s"], st["b"], st["f"]
        Dh = Wd / BODY
        ca, sa = math.cos(ang), math.sin(ang)
        hx = abs(ca) * L / 2 + abs(sa) * Dh / 2
        hy = abs(sa) * L / 2 + abs(ca) * Dh / 2
        xa, xb = int(max(0, math.floor(x - hx))), int(min(self.w, math.ceil(x + hx)))
        ya, yb = int(max(0, math.floor(y - hy))), int(min(self.h, math.ceil(y + hy)))
        if xb <= xa or yb <= ya:
            return None
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float64)
        dx, dy = xx + 0.5 - x, yy + 0.5 - y
        s = dx * ca + dy * sa
        t = -dx * sa + dy * ca
        if flip:
            t = -t
        su = (s / L + 0.5) * SW - 0.5
        sv = (t / Dh + 0.5) * SH - 0.5
        spr = self.sprites[shape][bend]
        A = ndi.map_coordinates(spr, [sv, su], order=1, mode="constant", cval=0.0)
        return (slice(ya, yb), slice(xa, xb)), A

    def stamp(self, st, fp=None):
        fp = fp or self.footprint(st)
        if fp is None:
            return
        (sy, sx), A = fp
        a = (A * st["o"])[..., None]
        col = INK[st["k"]]
        self.img[sy, sx] = self.img[sy, sx] * (1 - a) + col * a

# ------------------------------------------------------------------ the painter

LAYERS = [
    # width px, grid step (x width), max length (x width), error threshold, colour-stop threshold, opacity range
    dict(w=96, step=0.62, maxlen=4.6, minlen=1.6, thr=0.030, cthr=0.17, blur=0.55, omin=0.38, omax=0.92),
    dict(w=50, step=0.64, maxlen=4.6, minlen=1.6, thr=0.060, cthr=0.15, blur=0.45, omin=0.42, omax=0.95),
    dict(w=26, step=0.68, maxlen=4.8, minlen=1.5, thr=0.090, cthr=0.13, blur=0.35, omin=0.45, omax=0.97),
    dict(w=14, step=0.75, maxlen=5.5, minlen=1.6, thr=0.150, cthr=0.12, blur=0.25, omin=0.50, omax=0.98),
    dict(w=8, step=0.90, maxlen=6.5, minlen=1.8, thr=0.240, cthr=0.10, blur=0.15, omin=0.55, omax=0.98),
]


def solve_ink(cur, tgt, omin, omax, allow_blue):
    """pick the ink + opacity whose glaze over `cur` lands closest to `tgt`"""
    best = None
    for k in range(4):
        if k == 2 and not allow_blue:
            continue
        c = INK[k]
        d = c - cur
        dd = float(d @ d)
        if dd < 1e-6:
            continue
        a = float(np.clip((tgt - cur) @ d / dd, omin, omax))
        e = float(np.sum((cur + a * d - tgt) ** 2))
        if best is None or e < best[0]:
            best = (e, k, a)
    return best


def trace(ref_b, mask, ang, p0, col, Wd, maxlen, cthr, rng):
    """follow the orientation field both ways from p0 while the reference keeps the stroke's colour"""
    h, w = mask.shape
    pts = {1: [], -1: []}
    step = max(2.0, Wd / 3)
    for sgn in (1, -1):
        x, y = p0
        a0 = ang[int(y), int(x)]
        dx, dy = math.cos(a0) * sgn, math.sin(a0) * sgn
        L = 0.0
        while L < maxlen / 2:
            nx, ny = x + dx * step, y + dy * step
            if not (0 <= nx < w and 0 <= ny < h):
                break
            if mask[int(ny), int(nx)] <= 0:
                break
            c = ref_b[int(ny), int(nx)]
            if np.sqrt(np.sum((c - col) ** 2)) > cthr and L > Wd * 0.4:
                break
            a = ang[int(ny), int(nx)]
            tx, ty = math.cos(a), math.sin(a)
            if tx * dx + ty * dy < 0:
                tx, ty = -tx, -ty
            # turn gradually (a wet brush cannot corner)
            dx, dy = 0.6 * dx + 0.4 * tx, 0.6 * dy + 0.4 * ty
            n = math.hypot(dx, dy)
            dx, dy = dx / n, dy / n
            x, y = nx, ny
            L += step
            pts[sgn].append((x, y))
    path = list(reversed(pts[-1])) + [tuple(p0)] + pts[1]
    return path


def paint(frame_w, frame_h, region, crop, seed, sprites, verbose=True):
    rng = np.random.default_rng(seed)
    photo = load_photo()
    ref_full, sm_full = tonal_reference(photo)
    ref = place_reference(ref_full, frame_w, frame_h, region, crop)
    smf = place_reference(np.repeat(sm_full[..., None], 3, axis=2), frame_w, frame_h, region, crop, fill=0.0)[..., 0]
    md = paint_mask(frame_w, frame_h, region, seed)
    canvas = Canvas(frame_w, frame_h, sprites)
    strokes = []
    for li, Lr in enumerate(LAYERS):
        Wd0 = Lr["w"]
        ref_b = ndi.gaussian_filter(ref, (Wd0 * Lr["blur"], Wd0 * Lr["blur"], 0))
        # the border thins out: big brushes reach the torn edge, small ones stay inside
        mask = md - (li * 6) + 30 * (rng.random(md.shape) - 0.5) * 0
        ang = orientation(ref, max(1.0, Wd0 * 0.25), max(2.0, Wd0 * 0.6), seed + li, 420)
        err = np.sqrt(np.sum((canvas.img - ref_b) ** 2, axis=2))
        err[mask <= 0] = 0
        g = max(3, int(Wd0 * Lr["step"]))
        cand = []
        for gy in range(0, frame_h, g):
            for gx in range(0, frame_w, g):
                ys, xs = slice(gy, min(frame_h, gy + g)), slice(gx, min(frame_w, gx + g))
                cell = err[ys, xs]
                if cell.size == 0:
                    continue
                if cell.mean() < Lr["thr"]:
                    continue
                iy, ix = np.unravel_index(np.argmax(cell), cell.shape)
                px, py = gx + ix + (rng.random() - 0.5) * g * 0.5, gy + iy + (rng.random() - 0.5) * g * 0.5
                px, py = min(max(px, 0), frame_w - 1), min(max(py, 0), frame_h - 1)
                if mask[int(py), int(px)] <= 0:
                    continue
                cand.append((px, py))
        # painting order inside a layer: the painter works in patches that drift across the sheet
        if not cand:
            continue
        C = np.array(cand)
        patch = fbm2(C[:, 0] / 330.0, C[:, 1] / 330.0, seed * 3 + li, 2)
        keys = 0.62 * patch + 0.38 * rng.random(len(cand))
        order = np.argsort(keys)
        n_layer = 0
        for oi in order:
            px, py = cand[oi]
            tgt = ref_b[int(py), int(px)]
            Wd = Wd0 * (0.82 + 0.36 * rng.random())
            path = trace(ref_b, mask, ang, (px, py), tgt, Wd, Lr["maxlen"] * Wd, Lr["cthr"], rng)
            P = np.array(path)
            if len(P) < 2:
                a = ang[int(py), int(px)]
                P = np.array([[px - math.cos(a) * Wd * 0.7, py - math.sin(a) * Wd * 0.7], [px + math.cos(a) * Wd * 0.7, py + math.sin(a) * Wd * 0.7]])
            chord = P[-1] - P[0]
            L = float(np.hypot(*chord))
            if L < Lr["minlen"] * Wd:
                # stretch short dabs to the minimum length about their centre
                c = (P[0] + P[-1]) / 2
                a = math.atan2(chord[1], chord[0]) if L > 1e-3 else ang[int(py), int(px)]
                L = Lr["minlen"] * Wd * (0.9 + 0.2 * rng.random())
                P = np.array([c - [math.cos(a) * L / 2, math.sin(a) * L / 2], c + [math.cos(a) * L / 2, math.sin(a) * L / 2]])
                chord = P[-1] - P[0]
            a = math.atan2(chord[1], chord[0])
            # paint the way a right-handed painter pulls: mostly left-to-right / top-down
            if math.cos(a) < -0.2 or (abs(math.cos(a)) <= 0.2 and math.sin(a) < 0):
                P = P[::-1]
                chord = -chord
                a = math.atan2(chord[1], chord[0])
            # bend: sag of the path's middle off the chord
            mid = P[len(P) // 2]
            nrm = np.array([-math.sin(a), math.cos(a)])
            dev = float((mid - P[0]) @ nrm)
            Dh = Wd / BODY
            unit = BEND_PX / SH * Dh
            bend_i = int(np.argmin([abs(b * unit - abs(dev)) for b in BENDS]))
            flip = 1 if dev < 0 else 0
            c = (P[0] + P[-1]) / 2 + nrm * 0  # chord centre; the sprite carries the sag
            L = L * 1.08 + Wd * 0.25
            cur = canvas.img[int(py), int(px)]
            in_screen = smf[int(py), int(px)] > 0.5
            best = solve_ink(cur, tgt, Lr["omin"], Lr["omax"], allow_blue=in_screen)
            if best is None:
                continue
            e, k, o = best
            st = dict(x=float(c[0]), y=float(c[1]), a=a + (rng.random() - 0.5) * 0.06, L=L, w=Wd, s=int(rng.integers(NSHAPE)), b=bend_i, f=flip, k=k, o=o, l=li)
            canvas.stamp(st)
            strokes.append(st)
            n_layer += 1
        if verbose:
            print(f"  layer {li}: brush {Wd0}px, {n_layer} strokes", flush=True)
    return strokes, canvas, ref


def timing(strokes, windows, durs, grid=10):
    """onset frame per stroke: layer windows, rank order inside the layer, gently pulled onto the eighth notes"""
    by = {}
    for i, st in enumerate(strokes):
        by.setdefault(st["l"], []).append(i)
    for li, idx in by.items():
        a, b = windows[li]
        n = len(idx)
        for r, i in enumerate(idx):
            u = r / max(1, n - 1)
            u = u ** 0.85
            t = a + (b - a) * u
            q = round(t / grid) * grid
            t = t + 0.55 * (q - t)
            strokes[i]["t"] = round(t, 2)
            strokes[i]["d"] = durs[li]


def pack(strokes):
    out = []
    for st in strokes:
        out.append([round(st["x"], 1), round(st["y"], 1), round(st["a"], 4), round(st["L"], 1), round(st["w"], 1),
                    st["s"] * len(BENDS) + st["b"], st["f"], st["k"], round(st["o"], 3), st["l"], st["t"], st["d"]])
    return out


# film plan (frames at 30 fps; 90 bpm = 20 frames a beat): when each brush size is at work
WINDOWS = {0: (1, 54), 1: (34, 108), 2: (84, 160), 3: (132, 188), 4: (168, 202)}
DURS = {0: 11, 1: 9, 2: 7, 3: 5, 4: 4}

PLANS = {
    # 9:16: the painting is a tall study of the stage; text sits below it inside the safe zone
    "v": dict(w=1080, h=1920, region=(34, 190, 1046, 1380), crop=(238, 0, 1043, 960), seed=11),
    # 16:9: the whole room, wider; the label sits under the painting
    "h": dict(w=1920, h=1080, region=(70, 40, 1850, 872), crop=(0, 230, 1280, 828), seed=23),
}


def main(argv):
    preview = None
    if "--preview" in argv:
        preview = argv[argv.index("--preview") + 1]
    only = None
    if "--only" in argv:
        only = argv[argv.index("--only") + 1]
    atlas, sprites = build_atlas()
    save_atlas(atlas, os.path.join(MED, "brushes.png"))
    if not os.path.exists(os.path.join(MED, "tooth.png")) or "--tooth" in argv:
        build_tooth().save(os.path.join(MED, "tooth.png"), optimize=True)
    for key, pl in PLANS.items():
        if only and key != only:
            continue
        print(f"painting {key} ...", flush=True)
        strokes, canvas, ref = paint(pl["w"], pl["h"], pl["region"], pl["crop"], pl["seed"], sprites)
        timing(strokes, WINDOWS, DURS)
        data = dict(w=pl["w"], h=pl["h"], region=pl["region"], inks=[INKS[k] for k in INK_NAMES],
                    sprite=dict(w=SW, h=SH, body=BODY, bends=len(BENDS)), fields="x y a L w sprite flip ink o layer t d".split(),
                    strokes=pack(strokes))
        with open(os.path.join(MED, f"strokes-{key}.json"), "w") as f:
            json.dump(data, f, separators=(",", ":"))
        print(f"  {len(strokes)} strokes", flush=True)
        if preview:
            os.makedirs(preview, exist_ok=True)
            Image.fromarray(np.uint8(np.clip(canvas.img, 0, 1) * 255)).save(os.path.join(preview, f"paint-{key}.png"))
            Image.fromarray(np.uint8(np.clip(ref, 0, 1) * 255)).save(os.path.join(preview, f"ref-{key}.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
