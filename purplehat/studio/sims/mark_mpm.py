"""Concept 2 — One mark, any material. 3D MLS-MPM (Taichi, after the official mpm99/mpm3d examples): ~100k particles
sampled inside the extruded PurpleHat mark behave as JELLY, SAND, SNOW, LIQUID. Between materials the particles flow
back into the mark. 1125 frames at 30 fps: intro (cloud → mark) 165 · then 4 × (24 reform + 216 sim).
Writes sims/out_mark/f%04d.npy (float16 [N,3], y up, metres-ish: the domain is 1×1×1) + meta.json."""
import json
import math
import os

import numpy as np
import taichi as ti

ti.init(arch=ti.metal, random_seed=11)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out_mark")
os.makedirs(OUT, exist_ok=True)

dim, n_grid = 3, 72
dx = 1 / n_grid
inv_dx = float(n_grid)
dt = 8e-5
p_vol, p_rho = (dx * 0.5) ** 3, 1
p_mass = p_vol * p_rho
E, nu = 1.4e4, 0.2
mu_0, lambda_0 = E / (2 * (1 + nu)), E * nu / ((1 + nu) * (1 - 2 * nu))
SUB = 40  # substeps per frame → 3.2 ms of sim per frame
bound = 3


# ── sample the mark: four lens petals (v6 geometry, rotated 45°), extruded; the top-right petal is the accent
def in_mark(u, v, a=1.0, gap=0.08):
    for idx, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        x0 = -a - gap / 2 if sx < 0 else gap / 2
        y0 = -a - gap / 2 if sy < 0 else gap / 2
        if x0 <= u <= x0 + a and y0 <= v <= y0 + a:
            ox, oy = x0 + (a if sx > 0 else 0), y0 + (a if sy > 0 else 0)
            ix, iy = x0 + (0 if sx > 0 else a), y0 + (0 if sy > 0 else a)
            if math.hypot(u - ox, v - oy) <= a and math.hypot(u - ix, v - iy) <= a:
                return idx
    return -1


rng = np.random.default_rng(3)
cand = rng.uniform(-1.1, 1.1, (150000, 2))
c45 = math.cos(math.pi / 4)
keep, petal = [], []
for px_, py_ in cand:
    u, v = px_ * c45 + py_ * c45, -px_ * c45 + py_ * c45  # un-rotate
    k = in_mark(u, v)
    if k >= 0:
        keep.append((px_, py_))
        petal.append(k)
keep = np.array(keep, np.float32)
petal = np.array(petal, np.int32)
SCALE = 0.17  # mark half-size in domain units
THICK = 0.06
n = len(keep)
z = rng.uniform(-THICK / 2, THICK / 2, n).astype(np.float32)
MARK = np.stack([keep[:, 0] * SCALE, keep[:, 1] * SCALE, z], 1)  # x, y (up), z (depth) in the mark's plane
N = n
print("particles", N)

x = ti.Vector.field(dim, float, N)
v = ti.Vector.field(dim, float, N)
C = ti.Matrix.field(dim, dim, float, N)
F = ti.Matrix.field(dim, dim, float, N)
Jp = ti.field(float, N)
material = ti.field(int, ())
grid_v = ti.Vector.field(dim, float, (n_grid,) * dim)
grid_m = ti.field(float, (n_grid,) * dim)


@ti.kernel
def substep():
    for I in ti.grouped(grid_m):
        grid_v[I] = ti.zero(grid_v[I])
        grid_m[I] = 0
    mat = material[None]
    for p in x:
        base = (x[p] * inv_dx - 0.5).cast(int)
        fx = x[p] * inv_dx - base.cast(float)
        w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1) ** 2, 0.5 * (fx - 0.5) ** 2]
        F[p] = (ti.Matrix.identity(float, dim) + dt * C[p]) @ F[p]
        h = 1.0
        if mat == 1:  # jelly: soft
            h = 0.25
        if mat == 2:  # snow: hardening with compression
            h = ti.max(0.1, ti.min(5.0, ti.exp(10 * (1.0 - Jp[p]))))
        if mat == 3:  # clay: plastic, no hardening
            h = 0.6
        mu, la = mu_0 * h, lambda_0 * h
        if mat == 0:
            mu = 0.0
        U, sig, V = ti.svd(F[p])
        J = 1.0
        for d in ti.static(range(dim)):
            new_sig = sig[d, d]
            if mat == 2:
                new_sig = ti.min(ti.max(sig[d, d], 1 - 2.5e-2), 1 + 4.5e-3)
            if mat == 3:  # clay: yields a little either way and keeps the dent
                new_sig = ti.min(ti.max(sig[d, d], 1 - 4e-3), 1 + 4e-3)
            Jp[p] *= sig[d, d] / new_sig
            sig[d, d] = new_sig
            J *= new_sig
        if mat == 0:
            F[p] = ti.Matrix.identity(float, dim) * ti.pow(J, 1.0 / 3.0)
        elif mat == 2 or mat == 3:
            F[p] = U @ sig @ V.transpose()
        stress = 2 * mu * (F[p] - U @ V.transpose()) @ F[p].transpose() + ti.Matrix.identity(float, dim) * la * J * (J - 1)
        stress = (-dt * p_vol * 4 * inv_dx * inv_dx) * stress
        affine = stress + p_mass * C[p]
        for offset in ti.static(ti.grouped(ti.ndrange(*((3,) * dim)))):
            dpos = (offset.cast(float) - fx) * dx
            weight = 1.0
            for d in ti.static(range(dim)):
                weight *= w[offset[d]][d]
            grid_v[base + offset] += weight * (p_mass * v[p] + affine @ dpos)
            grid_m[base + offset] += weight * p_mass
    for I in ti.grouped(grid_m):
        if grid_m[I] > 0:
            grid_v[I] /= grid_m[I]
        grid_v[I][1] -= dt * 30
        cond = (I < bound) & (grid_v[I] < 0) | (I > n_grid - bound) & (grid_v[I] > 0)
        grid_v[I] = ti.select(cond, 0, grid_v[I])
        if I[1] < bound + 1:  # a little friction on the floor
            grid_v[I][0] *= 0.9
            grid_v[I][2] *= 0.9
    for p in x:
        base = (x[p] * inv_dx - 0.5).cast(int)
        fx = x[p] * inv_dx - base.cast(float)
        w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1) ** 2, 0.5 * (fx - 0.5) ** 2]
        new_v = ti.zero(v[p])
        new_C = ti.zero(C[p])
        for offset in ti.static(ti.grouped(ti.ndrange(*((3,) * dim)))):
            dpos = (offset.cast(float) - fx) * dx
            weight = 1.0
            for d in ti.static(range(dim)):
                weight *= w[offset[d]][d]
            g_v = grid_v[base + offset]
            new_v += weight * g_v
            new_C += 4 * weight * g_v.outer_product(dpos) * inv_dx * inv_dx
        v[p] = new_v
        x[p] += dt * v[p]
        C[p] = new_C


def place(height, tilt_deg, spin_deg, vel):
    """the mark, standing in the domain centre, tilted, at a height; all particles reset to rest"""
    t, s = math.radians(tilt_deg), math.radians(spin_deg)
    R1 = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]], np.float32)
    R2 = np.array([[math.cos(s), 0, math.sin(s)], [0, 1, 0], [-math.sin(s), 0, math.cos(s)]], np.float32)
    P = MARK @ R1.T @ R2.T + np.array([0.5, height, 0.5], np.float32)
    return P, np.tile(np.array(vel, np.float32), (N, 1))


def set_state(P, V):
    x.from_numpy(P.astype(np.float32))
    v.from_numpy(V.astype(np.float32))
    C.from_numpy(np.zeros((N, 3, 3), np.float32))
    F.from_numpy(np.tile(np.eye(3, dtype=np.float32), (N, 1, 1)))
    Jp.from_numpy(np.ones(N, np.float32))


def ease(k):
    return k * k * (3 - 2 * k)


frame = 1


def write(P):
    global frame
    np.save(os.path.join(OUT, f"f{frame:04d}.npy"), P.astype(np.float16))
    frame += 1


# intro: a drifting cloud gathers into the mark, holds
start, _ = place(0.42, 0, 0, (0, 0, 0))
cloud = np.random.default_rng(5).uniform([0.1, 0.1, 0.1], [0.9, 0.85, 0.9], (N, 3)).astype(np.float32)
for i in range(165):
    k = ease(min(1.0, i / 110))
    swirl = np.stack([np.sin(cloud[:, 1] * 9 + i * 0.03), np.cos(cloud[:, 0] * 7 + i * 0.025), np.sin(cloud[:, 2] * 8 + i * 0.02)], 1) * 0.03 * (1 - k)
    write(cloud * (1 - k) + start * k + swirl)
SECTIONS = [
    ("JELLY", 1, (0.62, 25, 20, (0, 0, 0))),
    ("CLAY", 3, (0.6, 10, -25, (0, -0.8, 0))),
    ("SNOW", 2, (0.6, -30, 35, (0.2, -1.2, 0))),
    ("LIQUID", 0, (0.62, 15, -15, (0, -0.4, 0))),
]
prev = start
meta = {"N": N, "petal": petal.tolist(), "sections": []}
for name, mat, (hgt, tilt, spin, vel) in SECTIONS:
    P0, V0 = place(hgt, tilt, spin, vel)
    meta["sections"].append({"name": name, "start": frame})
    for i in range(24):  # reform: flow back into the mark
        k = ease((i + 1) / 24)
        write(prev * (1 - k) + P0 * k)
    material[None] = mat
    set_state(P0, V0)
    for i in range(216):
        for _ in range(SUB):
            substep()
        P = x.to_numpy()
        write(P)
    prev = P
    print(name, "done", frame, flush=True)
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"))
print("frames", frame - 1)
