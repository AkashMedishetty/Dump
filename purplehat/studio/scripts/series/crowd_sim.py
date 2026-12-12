#!/usr/bin/env python3
"""Film 4 crowd: 2,000 agents, goal steering + separation (no two closer than ~0.75 m), 44 s, sampled at 10 Hz.
Phases: A pass-by (0–8) · B the activation switches on (8–14) · C DRAW to the booth (14–20) · D FLOW through four gates
(20–26) · E PLAY on the lit floor (26–32) · F SHARE: form the four-petal mark (32–40) · G hold (40–44).
Writes public-film/series/crowd.bin (float32 [samples, N, 2]) and crowd.json."""
import json
import math
import os
import sys

import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else "public-film/series"
N, DT, DUR, REC = 2000, 0.05, 44.0, 10
rng = np.random.default_rng(4)
BOOTH_R = 4.0
FLOOR = 15.0  # play floor half-size (m): tiles from -15..15

pos = np.zeros((N, 2), np.float32)
pos[:, 0] = rng.uniform(-75, 40, N)
pos[:, 1] = rng.uniform(-34, 34, N)
pos[np.abs(pos[:, 1]) < 6, 1] += np.sign(pos[np.abs(pos[:, 1]) < 6, 1] + 1e-3) * 6  # the aisle by the booth stays clear
vel = np.zeros((N, 2), np.float32)
speed = rng.uniform(1.1, 1.6, N).astype(np.float32)
dist0 = np.hypot(pos[:, 0], pos[:, 1])
# who notices, and when (nearer people turn first)
notice = 9.0 + np.clip((np.abs(pos[:, 0]) + np.abs(pos[:, 1])) / 60, 0, 1) * 4.0 + rng.uniform(0, 1.2, N)

# ── targets
ang = rng.uniform(0, 2 * math.pi, N)
ring_r = rng.uniform(17, 26, N)
ring = np.stack([np.cos(ang) * ring_r, np.sin(ang) * ring_r], 1)
# play floor: everyone gets a spot on the 30 × 30 m floor outside the booth
spots = []
while len(spots) < N:
    p = rng.uniform(-FLOOR + 0.5, FLOOR - 0.5, 2)
    if np.hypot(*p) > BOOTH_R + 1.5:
        spots.append(p)
spots = np.array(spots, np.float32)
# relax the spots apart so nobody shares a square metre
for _ in range(60):
    d = spots[:, None, :] - spots[None, :, :]
    r2 = (d ** 2).sum(-1) + np.eye(N) * 1e6
    push = (d / r2[..., None] * (r2 < 0.64)[..., None]).sum(1)
    spots += np.clip(push, -0.2, 0.2) * 0.5
    spots = np.clip(spots, -FLOOR + 0.4, FLOOR - 0.4)
    rr = np.hypot(spots[:, 0], spots[:, 1])
    inside = rr < BOOTH_R + 1.2
    spots[inside] *= ((BOOTH_R + 1.2) / np.maximum(rr[inside], 1e-3))[:, None]


# the four-petal mark (v6 geometry): four squares whose outer + inner corners are fully rounded → lenses; rotated 45°
def in_mark(p, a=12.0, gap=1.2):
    x, y = p
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0 = gap / 2 if sx > 0 else -a - gap / 2
            y0 = gap / 2 if sy > 0 else -a - gap / 2
            outer = (x0 + (a if sx > 0 else 0), y0 + (a if sy > 0 else 0))
            inner = (x0 + (0 if sx > 0 else a), y0 + (0 if sy > 0 else a))
            if math.hypot(x - outer[0], y - outer[1]) <= a and math.hypot(x - inner[0], y - inner[1]) <= a and x0 <= x <= x0 + a and y0 <= y <= y0 + a:
                return (sx, sy)
    return None


mark, petal = [], []
c45 = math.cos(math.pi / 4)
while len(mark) < N:
    q = rng.uniform(-14, 14, 2)
    pq = in_mark(q)
    if pq:
        mark.append((q[0] * c45 - q[1] * c45, q[0] * c45 + q[1] * c45))
        petal.append(1 if pq == (1, -1) else 0)  # the top-right petal is the lilac accent
mark = np.array(mark, np.float32) * 1.55
for _ in range(40):  # spread the targets so neighbours keep ~0.6 m
    d = mark[:, None, :] - mark[None, :, :]
    r2 = (d ** 2).sum(-1) + np.eye(N) * 1e6
    mark += np.clip((d / r2[..., None] * (r2 < 0.42)[..., None]).sum(1), -0.08, 0.08) * 0.4
petal = np.array(petal)


def assign(src, dst):
    """cheap transport: sort both by angle, then by radius within angular bins → few crossings"""
    def key(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        b = np.floor((a + math.pi) / (2 * math.pi) * 40)
        return np.lexsort((np.hypot(p[:, 0], p[:, 1]), b))
    out = np.empty_like(dst)
    out[key(src)] = dst[key(dst)]
    return out


gates = np.array([[0, -FLOOR - 1], [FLOOR + 1, 0], [0, FLOOR + 1], [-FLOOR - 1, 0]], np.float32)
samples = []
t = 0.0
step = 0
spot_of = None
mark_of = None
petal_of = None
while t <= DUR + 1e-6:
    goal = np.zeros_like(pos)
    vmax = speed.copy()
    passing = t < notice
    goal[passing] = pos[passing] + np.array([20.0, 0.0])  # keep walking past
    drawn = ~passing
    if t < 20:
        goal[drawn] = ring[drawn]
    elif t < 32:
        if spot_of is None:
            spot_of = assign(pos, spots)
        # through the nearest gate first (a queue), then to the spot
        g_idx = np.argmin(((pos[:, None, :] - gates[None]) ** 2).sum(-1), 1)
        start = 20.0 + np.clip(np.hypot(pos[:, 0], pos[:, 1]) - 15, 0, 15) / 15 * 3.5
        on_floor = (np.abs(pos[:, 0]) < FLOOR) & (np.abs(pos[:, 1]) < FLOOR)
        waiting = t < start
        goal[:] = np.where(on_floor[:, None], spot_of, gates[g_idx])
        goal[waiting] = pos[waiting] * 0.995
        vmax = np.where(on_floor, 1.0, 1.3).astype(np.float32)
    else:
        if mark_of is None:
            order = assign(pos, mark)
            mark_of = order
            # which agents ended in the accent petal
            lookup = {tuple(np.round(m, 4)): k for k, m in enumerate(mark)}
            petal_of = np.array([petal[lookup[tuple(np.round(m, 4))]] for m in mark_of])
        goal[:] = mark_of
        vmax = np.full(N, 2.4 if t < 40 else 0.5, np.float32)
    # steering: arrive at the goal
    d = goal - pos
    dist = np.hypot(d[:, 0], d[:, 1]) + 1e-6
    desired = d / dist[:, None] * np.minimum(vmax, dist * 0.8)[:, None]
    # separation
    dd = pos[:, None, :] - pos[None, :, :]
    r2 = (dd ** 2).sum(-1)
    np.fill_diagonal(r2, 1e6)
    close = r2 < 0.75 ** 2
    sep = (dd / (r2[..., None] + 1e-3) * close[..., None]).sum(1) * 0.9
    # the booth
    rb = np.hypot(pos[:, 0], pos[:, 1]) + 1e-6
    booth = (pos / rb[:, None]) * np.clip((BOOTH_R + 1.0 - rb), 0, None)[:, None] * 4.0
    acc = (desired - vel) * 3.0 + sep * 3.0 + booth
    vel = vel + acc * DT
    sp = np.hypot(vel[:, 0], vel[:, 1]) + 1e-6
    vel = vel / sp[:, None] * np.minimum(sp, np.maximum(vmax, 0.3) * 1.15)[:, None]
    pos = pos + vel * DT
    if step % int(1 / (DT * REC)) == 0:
        samples.append(pos.copy())
    t += DT
    step += 1

arr = np.array(samples, np.float32)
os.makedirs(OUT, exist_ok=True)
arr.tofile(os.path.join(OUT, "crowd.bin"))
# minimum spacing check at a few moments (no collisions)
mins = []
for k in (100, 250, 380, 430):
    p = arr[min(k, len(arr) - 1)]
    dd = ((p[:, None, :] - p[None, :, :]) ** 2).sum(-1)
    np.fill_diagonal(dd, 1e9)
    mins.append(round(float(np.sqrt(dd.min())), 3))
json.dump({"n": N, "samples": len(arr), "rate": REC, "petal": petal_of.tolist() if petal_of is not None else [], "floor": FLOOR, "booth": BOOTH_R, "min_spacing": mins}, open(os.path.join(OUT, "crowd.json"), "w"))
print("samples", arr.shape, "min spacing at 10/25/38/43 s:", mins)
