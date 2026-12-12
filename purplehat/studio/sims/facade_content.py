"""Projection content for film 10 — every section is a real Taichi GPU simulation, mapped to the façade.
frames (30 fps): 1–150 dark · 151–270 MAPPING · 271–450 FLUID (MPM) · 451–630 GROWTH (Gray-Scott) ·
631–810 SWARM (120k particles) · 811–990 TOUCH (wave equation) · 991–1110 MARK · 1111–1125 projector off.
Writes blender/facade_seq/p%04d.jpg (1536×960). Usage: .venv-sim/bin/python sims/facade_content.py [first last]"""
import math
import os
import sys

import numpy as np
import taichi as ti
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facade_layout as L  # noqa: E402

ti.init(arch=ti.metal, random_seed=7)
CW, CH = 1536, 960
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender", "facade_seq")
os.makedirs(OUT, exist_ok=True)
VIOLET = np.array([90, 45, 230], np.float32) / 255
LILAC = np.array([212, 199, 255], np.float32) / 255
WHITE = np.array([1, 1, 1], np.float32)
AV = "/System/Library/Fonts/Avenir Next.ttc"
SEC = {"map": (151, 270), "fluid": (271, 450), "growth": (451, 630), "swarm": (631, 810), "touch": (811, 990), "mark": (991, 1110)}


def px(x, z, W=CW, H=CH):
    return L.to_px(x, z, W, H)


# ── masks: wall (1) vs glass openings (0); ledges (fluid obstacles); outline segments (mapping)
def arch_poly(cx, z0, w, h, n=24):
    pts = [(cx - w / 2, z0), (cx + w / 2, z0), (cx + w / 2, z0 + h - w / 2)]
    for k in range(n + 1):
        a = k / n * math.pi
        pts.append((cx + math.cos(a) * w / 2, z0 + h - w / 2 + math.sin(a) * w / 2))
    pts.append((cx - w / 2, z0))
    return pts


def wall_mask(W, H):
    im = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(im)
    for cx, z0, w, h in L.DOORS:
        d.polygon([px(x, z, W, H) for x, z in arch_poly(cx, z0, w, h)], fill=0)
    for cx, z0, w, h in L.WINDOWS + L.ATTIC_WINDOWS:
        d.rectangle([px(cx - w / 2, z0 + h, W, H), px(cx + w / 2, z0, W, H)], fill=0)
    return np.asarray(im, np.float32) / 255


WALL = wall_mask(CW, CH)


def segments():
    segs = []
    for x0, x1, z0, z1, _ in L.BANDS + L.PILASTERS + L.SILLS:
        segs += [((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))]
    for cx, z0, w, h in L.WINDOWS + L.ATTIC_WINDOWS:
        segs += [((cx - w / 2, z0), (cx + w / 2, z0)), ((cx + w / 2, z0), (cx + w / 2, z0 + h)), ((cx + w / 2, z0 + h), (cx - w / 2, z0 + h)), ((cx - w / 2, z0 + h), (cx - w / 2, z0))]
    for cx, z0, w, h in L.DOORS:
        p = arch_poly(cx, z0, w, h)
        segs += [(p[i], p[i + 1]) for i in range(len(p) - 1)]
    x0, x1, z0, z1 = L.PEDIMENT
    segs += [((x0, z0), (0, z1)), ((0, z1), (x1, z0))]
    # order by height so the mapping draws up the building
    segs.sort(key=lambda s: (min(s[0][1], s[1][1]), s[0][0]))
    return segs


SEGS = segments()


def glow(img, radius, k):
    pil = Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8))
    b = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255
    return np.clip(img + b * k, 0, 1)


def save(frame, rgb):
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"p{frame:04d}.jpg"), quality=92)


# ── MAPPING: outlines draw up the building, a test grid flashes
def mapping(f):
    a, b = SEC["map"]
    p = (f - a) / (b - a)
    im = Image.new("RGB", (CW, CH), (0, 0, 0))
    d = ImageDraw.Draw(im)
    if 0.05 < p < 0.35:  # the alignment grid
        al = int(255 * min(1, (p - 0.05) / 0.05) * (1 - max(0, (p - 0.28) / 0.07)))
        for i in range(0, 25):
            x = px(-12 + i, 0)[0]
            d.line([(x, 0), (x, CH)], fill=(al // 3, al // 4, al // 2), width=1)
        for j in range(0, 16):
            y = px(0, j)[1]
            d.line([(0, y), (CW, y)], fill=(al // 3, al // 4, al // 2), width=1)
    n = len(SEGS)
    upto = min(1.0, p / 0.75) * n
    for i, ((x0, z0), (x1, z1)) in enumerate(SEGS):
        if i > upto:
            break
        k = min(1.0, upto - i)
        a0, a1 = px(x0, z0), px(x1, z1)
        e = (a0[0] + (a1[0] - a0[0]) * k, a0[1] + (a1[1] - a0[1]) * k)
        d.line([a0, e], fill=(235, 228, 255), width=3)
    img = np.asarray(im, np.float32) / 255
    if p > 0.8:  # the whole outline pulses once, confirming the map
        img = img * (1 + 1.5 * math.sin((p - 0.8) / 0.2 * math.pi))
    return glow(img, 6, 1.4)


# ── FLUID: MPM (mpm88-style weakly compressible fluid) pouring from the attic, catching on every ledge
NG_X, NG_Y = 192, 120
DX = 1 / NG_X
DT = 1.5e-4
P_VOL, P_RHO = (DX * 0.5) ** 2, 1
P_MASS = P_VOL * P_RHO
E = 400
NP = 90000
x = ti.Vector.field(2, float, NP)
v = ti.Vector.field(2, float, NP)
C = ti.Matrix.field(2, 2, float, NP)
J = ti.field(float, NP)
alive = ti.field(int, NP)
grid_v = ti.Vector.field(2, float, (NG_X, NG_Y))
grid_m = ti.field(float, (NG_X, NG_Y))
solid = ti.field(int, (NG_X, NG_Y))


def build_solid():
    s = np.zeros((NG_X, NG_Y), np.int32)
    for x0, x1, z0, z1, _ in L.BANDS[1:3] + L.SILLS:
        i0, i1 = int((x0 + 12) / 24 * NG_X), int((x1 + 12) / 24 * NG_X)
        j0, j1 = int(z0 / 15 * NG_Y), int(z1 / 15 * NG_Y) + 1
        s[max(0, i0):min(NG_X, i1), max(0, j0):min(NG_Y, j1)] = 1
    # drain gaps in the long cornices (between pilasters) so the ink pools, overflows and cascades down
    for x0, x1, z0, z1, _ in L.BANDS[1:3]:
        j0, j1 = int(z0 / 15 * NG_Y), int(z1 / 15 * NG_Y) + 1
        for gx in (-10.5, -7.5, -4.5, -1.5, 1.5, 4.5, 7.5, 10.5):
            i0, i1 = int((gx - 0.25 + 12) / 24 * NG_X), int((gx + 0.25 + 12) / 24 * NG_X) + 1
            s[i0:i1, j0:j1] = 0
    solid.from_numpy(s)


@ti.kernel
def substep():
    for i, j in grid_m:
        grid_v[i, j] = [0, 0]
        grid_m[i, j] = 0
    for p in x:
        if alive[p]:
            Xp = x[p] / DX
            base = int(Xp - 0.5)
            fx = Xp - base
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1) ** 2, 0.5 * (fx - 0.5) ** 2]
            stress = -DT * 4 * E * P_VOL * (J[p] - 1) / DX**2
            affine = ti.Matrix([[stress, 0], [0, stress]]) + P_MASS * C[p]
            for i, j in ti.static(ti.ndrange(3, 3)):
                offset = ti.Vector([i, j])
                dpos = (offset - fx) * DX
                weight = w[i][0] * w[j][1]
                gi = base + offset
                if 0 <= gi[0] < NG_X and 0 <= gi[1] < NG_Y:
                    grid_v[gi] += weight * (P_MASS * v[p] + affine @ dpos)
                    grid_m[gi] += weight * P_MASS
    for i, j in grid_m:
        if grid_m[i, j] > 0:
            grid_v[i, j] /= grid_m[i, j]
        grid_v[i, j].y -= DT * 60.0
        if solid[i, j] == 1:
            grid_v[i, j] = [0, 0]
        if i < 3 and grid_v[i, j].x < 0:
            grid_v[i, j].x = 0
        if i > NG_X - 3 and grid_v[i, j].x > 0:
            grid_v[i, j].x = 0
        if j < 3 and grid_v[i, j].y < 0:
            grid_v[i, j].y = 0
    for p in x:
        if alive[p]:
            Xp = x[p] / DX
            base = int(Xp - 0.5)
            fx = Xp - base
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1) ** 2, 0.5 * (fx - 0.5) ** 2]
            new_v = ti.Vector.zero(float, 2)
            new_C = ti.Matrix.zero(float, 2, 2)
            for i, j in ti.static(ti.ndrange(3, 3)):
                offset = ti.Vector([i, j])
                dpos = (offset - fx) * DX
                weight = w[i][0] * w[j][1]
                gi = base + offset
                if 0 <= gi[0] < NG_X and 0 <= gi[1] < NG_Y:
                    g_v = grid_v[gi]
                    new_v += weight * g_v
                    new_C += 4 * weight * g_v.outer_product(dpos) / DX**2
            v[p] = new_v
            x[p] += DT * v[p]
            x[p][0] = ti.max(ti.min(x[p][0], NG_X * DX - 2 * DX), 2 * DX)
            x[p][1] = ti.max(ti.min(x[p][1], NG_Y * DX - 2 * DX), 2 * DX)
            J[p] *= 1 + DT * new_C.trace()
            C[p] = new_C


@ti.kernel
def emit(start: int, count: int, ex: float, ey: float, spread: float):
    for k in range(count):
        p = start + k
        if p < NP:
            x[p] = [ex + (ti.random() - 0.5) * spread, ey + ti.random() * spread * 0.8]
            v[p] = [0, -2.0]
            C[p] = ti.Matrix.zero(float, 2, 2)
            J[p] = 1
            alive[p] = 1


def splat(points, speed, W, H, color_a, color_b, scale=1.0, sigma=2.2):
    img = np.zeros((H, W), np.float32)
    spd = np.zeros((H, W), np.float32)
    xi = np.clip(points[:, 0].astype(int), 0, W - 1)
    yi = np.clip(points[:, 1].astype(int), 0, H - 1)
    np.add.at(img, (yi, xi), 1.0)
    np.add.at(spd, (yi, xi), speed)
    pil = Image.fromarray(np.clip(img * 40 * scale, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
    dens = np.asarray(pil, np.float32) / 255
    sp = np.asarray(Image.fromarray(np.clip(spd * 20, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma)), np.float32) / 255
    mixk = np.clip(sp / (dens + 1e-3) * 0.6, 0, 1)[..., None]
    col = color_a * (1 - mixk) + color_b * mixk
    return np.clip(col * np.clip(dens * 1.6, 0, 1.3)[..., None], 0, 1)


fluid_state = {"emitted": 0}


def fluid(f):
    a, b = SEC["fluid"]
    if f == a:
        build_solid()
        alive.fill(0)
        fluid_state["emitted"] = 0
    # five pours from the attic for the first 2/3 of the section
    if f < a + 120:
        for k, ex in enumerate((0.125, 0.3125, 0.5, 0.6875, 0.875)):
            n_ = 50
            s0 = fluid_state["emitted"]
            if s0 + n_ <= NP:
                emit(s0, n_, ex + 0.012 * math.sin(f * 0.3 + k), 12.7 / 15 * NG_Y * DX, 0.03)
                fluid_state["emitted"] += n_
    for _ in range(95):
        substep()
    pts = x.to_numpy()[: fluid_state["emitted"]]
    vel = v.to_numpy()[: fluid_state["emitted"]]
    W2, H2 = CW // 2, CH // 2
    P = np.stack([pts[:, 0] / (NG_X * DX) * W2, (1 - pts[:, 1] / (NG_Y * DX)) * H2], 1)
    sp = np.linalg.norm(vel, axis=1)
    img = splat(P, sp, W2, H2, VIOLET * 1.5, LILAC, scale=7.0, sigma=1.8)
    img = np.asarray(Image.fromarray((img * 255).astype(np.uint8)).resize((CW, CH), Image.BICUBIC), np.float32) / 255
    return glow(img, 8, 0.6)


# ── GROWTH: Gray-Scott reaction-diffusion, seeded on the window frames, masked to the wall
GW, GH = 768, 480
U = ti.field(float, (GW, GH))
V = ti.field(float, (GW, GH))
U2 = ti.field(float, (GW, GH))
V2 = ti.field(float, (GW, GH))
GM = ti.field(float, (GW, GH))


@ti.kernel
def rd_step(Fd: float, Kd: float):
    for i, j in U:
        if 0 < i < GW - 1 and 0 < j < GH - 1:
            lu = U[i + 1, j] + U[i - 1, j] + U[i, j + 1] + U[i, j - 1] - 4 * U[i, j]
            lv = V[i + 1, j] + V[i - 1, j] + V[i, j + 1] + V[i, j - 1] - 4 * V[i, j]
            uvv = U[i, j] * V[i, j] * V[i, j]
            U2[i, j] = U[i, j] + (0.16 * lu - uvv + Fd * (1 - U[i, j]))
            V2[i, j] = (V[i, j] + (0.08 * lv + uvv - (Fd + Kd) * V[i, j])) * GM[i, j]
    for i, j in U:
        U[i, j] = U2[i, j]
        V[i, j] = V2[i, j]


def growth(f):
    a, b = SEC["growth"]
    if f == a:
        m = wall_mask(GW, GH).T.copy()[:, ::-1]
        GM.from_numpy(m.astype(np.float32))
        u = np.ones((GW, GH), np.float32)
        vv = np.zeros((GW, GH), np.float32)
        seed = Image.new("L", (GW, GH), 0)
        d = ImageDraw.Draw(seed)
        for cx, z0, w, h in L.WINDOWS + L.ATTIC_WINDOWS:
            d.rectangle([px(cx - w / 2 - 0.1, z0 + h + 0.1, GW, GH), px(cx + w / 2 + 0.1, z0 - 0.1, GW, GH)], outline=255, width=3)
        for cx, z0, w, h in L.DOORS:
            d.line([px(x_, z_, GW, GH) for x_, z_ in arch_poly(cx, z0 - 0.05, w + 0.2, h + 0.1)], fill=255, width=3)
        sm = (np.asarray(seed, np.float32) / 255).T[:, ::-1]
        vv[sm > 0.5] = 0.5
        u[sm > 0.5] = 0.5
        U.from_numpy(u)
        V.from_numpy(vv)
    for _ in range(60):
        rd_step(0.0545, 0.062)
    vv = V.to_numpy()[:, ::-1].T
    val = np.clip(vv * 3.2, 0, 1)
    img = VIOLET * 0.25 * val[..., None] + LILAC * (val**1.5)[..., None]
    img = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((CW, CH), Image.BICUBIC), np.float32) / 255
    return glow(img, 5, 0.5)


# ── SWARM: 120k particles in a curl-noise flow; they gather into WELCOME on the middle tier, then burst
NS = 120000
sp_ = ti.Vector.field(2, float, NS)
sv = ti.Vector.field(2, float, NS)
tgt = ti.Vector.field(2, float, NS)


@ti.kernel
def swarm_init():
    for i in sp_:
        sp_[i] = [ti.random() * CW, ti.random() * CH]
        sv[i] = [0, 0]


@ti.kernel
def swarm_step(t: float, pull: float, burst: float):
    for i in sp_:
        p = sp_[i]
        a = ti.sin(p.x * 0.006 + t * 0.7) + ti.cos(p.y * 0.009 - t * 0.5)
        b = ti.cos(p.x * 0.008 - t * 0.4) - ti.sin(p.y * 0.005 + t * 0.6)
        flow = ti.Vector([b, -a]) * 2.4
        to = tgt[i] - p
        f = flow * (1 - pull) + to * 0.09 * pull
        c = ti.Vector([CW * 0.5, CH * 0.55])
        f += (p - c).normalized() * burst * 18
        sv[i] = sv[i] * 0.86 + f * 0.6
        sp_[i] = p + sv[i]


def welcome_targets():
    im = Image.new("L", (CW, CH), 0)
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(AV, 210, index=0)
    tx = "WELCOME"
    w = d.textlength(tx, font=font)
    y = px(0, 9.9)[1]
    d.text(((CW - w) / 2, y), tx, font=font, fill=255)
    ys, xs = np.nonzero(np.asarray(im))
    idx = np.random.default_rng(3).integers(0, len(xs), NS)
    return np.stack([xs[idx] + np.random.default_rng(4).random(NS), ys[idx] + np.random.default_rng(5).random(NS)], 1).astype(np.float32)


def swarm(f):
    a, b = SEC["swarm"]
    p = (f - a) / (b - a)
    if f == a:
        swarm_init()
        tgt.from_numpy(welcome_targets())
    pull = min(1.0, max(0.0, (p - 0.3) / 0.25)) * (1 - min(1.0, max(0.0, (p - 0.82) / 0.05)))
    burst = 1.0 if 0.82 < p < 0.86 else 0.0
    swarm_step(f / 30.0, pull, burst)
    P = sp_.to_numpy()
    spd = np.linalg.norm(sv.to_numpy(), axis=1)
    img = splat(P, spd, CW, CH, LILAC, WHITE, scale=0.7, sigma=1.2)
    return glow(img, 6, 0.5)


# ── TOUCH: a hand on the sensor at street level sends waves through the building (2D wave equation)
WU = ti.field(float, (GW, GH))
WP = ti.field(float, (GW, GH))
WN = ti.field(float, (GW, GH))


@ti.kernel
def wave_step():
    for i, j in WU:
        if 0 < i < GW - 1 and 0 < j < GH - 1:
            lap = WU[i + 1, j] + WU[i - 1, j] + WU[i, j + 1] + WU[i, j - 1] - 4 * WU[i, j]
            WN[i, j] = (2 * WU[i, j] - WP[i, j] + 0.24 * lap) * 0.997 * GM[i, j]
    for i, j in WU:
        WP[i, j] = WU[i, j]
        WU[i, j] = WN[i, j]


@ti.kernel
def poke(cx: int, cy: int, r: int, amp: float):
    for i, j in ti.ndrange((-r, r + 1), (-r, r + 1)):
        if i * i + j * j <= r * r:
            WU[cx + i, cy + j] += amp * (1 - (i * i + j * j) / (r * r))


TAPS = [(0, 0.0), (36, -5.0), (66, 5.0), (96, -9.5), (120, 9.5), (138, 0.0)]


def touch(f):
    a, b = SEC["touch"]
    lf = f - a
    if lf == 0:
        m = wall_mask(GW, GH).T.copy()[:, ::-1]
        GM.from_numpy(m.astype(np.float32))
        WU.fill(0)
        WP.fill(0)
    for t0, xm in TAPS:
        if lf == t0:
            gx = int((xm + 12) / 24 * GW)
            poke(gx, int(0.9 / 15 * GH), 12, 9.0)
    for _ in range(6):
        wave_step()
    u = WU.to_numpy()[:, ::-1].T
    gy, gx = np.gradient(u)
    g = np.clip(np.sqrt(gx * gx + gy * gy) * 3.0, 0, 1)
    img = VIOLET * np.clip(np.abs(u) * 0.9, 0, 1)[..., None] + LILAC * g[..., None] * 0.9
    img = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((CW, CH), Image.BICUBIC), np.float32) / 255
    return glow(img, 6, 0.7)


# ── MARK: the petals open on the middle tier, the wordmark on the attic band; a ring reveal from the centre
def mark(f):
    a, b = SEC["mark"]
    p = (f - a) / (b - a)
    im = Image.new("RGB", (CW, CH), tuple(int(c * 255) for c in VIOLET * 0.55))
    d = ImageDraw.Draw(im)
    cx, cy = px(0, 8.4)
    a_ = (CH / 15) * 2.4
    gap = a_ * 0.08
    r45 = math.radians(45)
    for idx, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        x0 = -a_ - gap / 2 if sx < 0 else gap / 2
        y0 = -a_ - gap / 2 if sy < 0 else gap / 2
        ox, oy = x0 + (a_ if sx > 0 else 0), y0 + (a_ if sy > 0 else 0)
        ix, iy = x0 + (0 if sx > 0 else a_), y0 + (0 if sy > 0 else a_)
        pts = []
        for k in range(25):  # arc around the outer corner, then around the inner corner (the lens)
            t = k / 24
            ang = math.atan2(iy - oy, ix - ox) - math.pi / 4 + t * math.pi / 2
            pts.append((ox + math.cos(ang) * a_, oy + math.sin(ang) * a_))
        for k in range(25):
            t = k / 24
            ang = math.atan2(oy - iy, ox - ix) - math.pi / 4 + t * math.pi / 2
            pts.append((ix + math.cos(ang) * a_, iy + math.sin(ang) * a_))
        rot = [(cx + X * math.cos(r45) - Y * math.sin(r45), cy + X * math.sin(r45) + Y * math.cos(r45)) for X, Y in pts]
        d.polygon(rot, fill=(212, 199, 255) if idx == 1 else (244, 241, 236))
    font_b = ImageFont.truetype(AV, 110, index=0)
    font_r = ImageFont.truetype(AV, 110, index=7)
    w1 = d.textlength("PurpleHat", font=font_b)
    w2 = d.textlength("Events", font=font_r)
    tx = (CW - (w1 + 30 + w2 + 34)) / 2
    ty = px(0, 13.35)[1]
    d.text((tx, ty), "PurpleHat", font=font_b, fill=(244, 241, 236))
    d.text((tx + w1 + 30, ty), "Events", font=font_r, fill=(212, 199, 255))
    d.ellipse([tx + w1 + 30 + w2 + 8, ty + 84, tx + w1 + 30 + w2 + 32, ty + 108], fill=(212, 199, 255))
    img = np.asarray(im, np.float32) / 255
    # ring reveal
    yy, xx = np.mgrid[0:CH, 0:CW]
    r = np.hypot(xx - cx, yy - cy) / np.hypot(CW, CH)
    rev = np.clip((p / 0.3 - r) * 8, 0, 1)
    img = img * rev[..., None]
    return glow(img, 8, 0.5)


def frame_at(f):
    if f < SEC["map"][0] or f > SEC["mark"][1]:
        return np.zeros((CH, CW, 3), np.float32)
    for name, fn in (("map", mapping), ("fluid", fluid), ("growth", growth), ("swarm", swarm), ("touch", touch), ("mark", mark)):
        a, b = SEC[name]
        if a <= f <= b:
            img = fn(f)
            fade = min(1.0, (f - a) / 8.0) * min(1.0, (b - f) / 8.0) if name != "mark" else min(1.0, (f - a) / 4.0)
            if name == "mark" and f > b - 14:  # the projector stutters off
                fade = 0.0 if (f % 3 == 0) else 1.0 - (f - (b - 14)) / 14
            return img * fade
    return np.zeros((CH, CW, 3), np.float32)


if __name__ == "__main__":
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    b = int(sys.argv[2]) if len(sys.argv) > 2 else 1125
    # stateful sims must start at their section's first frame
    for name in ("fluid", "growth", "swarm", "touch"):
        s0, s1 = SEC[name]
        if s0 < a <= s1:
            a = s0
    for f in range(a, b + 1):
        save(f, frame_at(f))
        if f % 30 == 0:
            print("frame", f, flush=True)
    print("done")
