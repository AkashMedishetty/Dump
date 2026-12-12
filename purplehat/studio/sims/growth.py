"""Concept 3 — It starts with a dot. Space colonisation (Runions, Lane & Prusinkiewicz 2007): attractors are sampled
inside the extruded PurpleHat mark; one root node (the dot) grows toward them. Each node records the step it was born,
its parent and a pipe-model radius; tips record a bloom. Writes sims/out_growth/tree.npz."""
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out_growth")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(9)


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


# attractors inside the mark (standing up: x across, z up, y depth), mark 2 m across, centre 1.25 m up
c45 = math.cos(math.pi / 4)
att = []
while len(att) < 3200:
    px, pz = rng.uniform(-1.1, 1.1, 2)
    u, v = px * c45 + pz * c45, -px * c45 + pz * c45
    if in_mark(u, v) >= 0:
        att.append((px * 1.0, rng.uniform(-0.09, 0.09), pz * 1.0 + 1.25))
att = np.array(att)
# the root: a dot on the floor below the mark, and a trunk run up to the bottom petal
nodes = [np.array([0.0, 0.0, 0.0])]
parent = [-1]
birth = [0]
SEG, INFL, KILL = 0.035, 0.42, 0.05
for k in range(1, 7):  # the first shoot rises straight up out of the dot
    nodes.append(np.array([0.0, 0.0, k * SEG]))
    parent.append(k - 1)
    birth.append(k)
alive_att = np.ones(len(att), bool)
step = 7
while alive_att.any() and step < 520:
    N = np.array(nodes)
    A = att[alive_att]
    d = np.linalg.norm(A[:, None, :] - N[None, :, :], axis=2)
    nearest = d.argmin(1)
    near_d = d[np.arange(len(A)), nearest]
    infl = near_d < INFL
    grew = False
    if infl.any():
        for ni in np.unique(nearest[infl]):
            pulls = A[infl & (nearest == ni)] - N[ni]
            dirv = (pulls / np.linalg.norm(pulls, axis=1, keepdims=True)).sum(0)
            dirv /= np.linalg.norm(dirv) + 1e-9
            dirv[2] += 0.15  # a slight phototropism: grow upward
            dirv /= np.linalg.norm(dirv)
            nodes.append(N[ni] + dirv * SEG)
            parent.append(int(ni))
            birth.append(step)
            grew = True
    else:  # nothing in reach yet: the leading tip keeps climbing toward the mark
        top = int(np.argmax(N[:, 2]))
        nodes.append(N[top] + np.array([0, 0, SEG]))
        parent.append(top)
        birth.append(step)
        grew = True
    N = np.array(nodes)
    d2 = np.linalg.norm(att[:, None, :] - N[None, -400:, :], axis=2).min(1)
    alive_att &= d2 > KILL
    step += 1
    if not grew:
        break
nodes = np.array(nodes, np.float32)
parent = np.array(parent, np.int32)
birth = np.array(birth, np.int32)
n = len(nodes)
# pipe model radius: r^2 = sum of children's r^2 (computed leaves-up)
children = [[] for _ in range(n)]
for i in range(1, n):
    children[parent[i]].append(i)
radius = np.zeros(n, np.float32)
for i in range(n - 1, -1, -1):
    if not children[i]:
        radius[i] = 0.004
    else:
        radius[i] = math.sqrt(sum(radius[c] ** 2 for c in children[i]))
radius = np.minimum(radius, 0.06)
tips = np.array([i for i in range(n) if not children[i]], np.int32)
np.savez(os.path.join(OUT, "tree.npz"), nodes=nodes, parent=parent, birth=birth, radius=radius, tips=tips, steps=step)
print("nodes", n, "tips", len(tips), "steps", step, "attractors left", int(alive_att.sum()))
