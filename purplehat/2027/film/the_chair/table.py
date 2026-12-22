"""The table. 1 unit = 1 cm. The PhE mark lies on it 138 cm wide; every thing in the film stands on its own part of the mark."""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from phe3d.core import *

K = 138/LW; W = LOGO['w']*K; RD = LOGO['rd']*K                                             # stroke width 7.54, dot radius 4.0
def C(x, y): return ((x-LW/2)*K, -(y-LH/2)*K)
DOT = {d['id']: C(d['x'], d['y']) for d in LOGO['dots']}

def path(id_, step=.25):
    """The stroke's centre line in cm, evenly spaced, with unit tangents and left-hand normals."""
    p = np.array([C(*q) for q in stroke(id_)['pts']]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(d[-1]/step))+1); u = np.linspace(0, d[-1], n)
    q = np.stack([np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])], 1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return u, q, t, np.stack([-t[:, 1], t[:, 0]], 1)

def at(id_, s, off=0.):
    """Point, tangent angle at arc length s, moved off to the left of the way."""
    u, q, t, n = path(id_); x = np.array([np.interp(s, u, q[:, 0]), np.interp(s, u, q[:, 1])]); a = np.interp(s, u, np.unwrap(np.arctan2(t[:, 1], t[:, 0]))); return x+off*np.array([-math.sin(a), math.cos(a)]), a

def length(id_): return path(id_)[0][-1]

def outline(ids=('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl'), z=.004, mat=None, half=None):
    """The exact printed mark, stroke by stroke, as flat ink: straight from the logo's centre lines, round ends."""
    out = {}
    for i in ids:
        u, q, t, n = path(i, .12); h = half or W/2; a = np.linspace(math.pi/2, -math.pi/2, 40); s, e = q[0], q[-1]; ts, te = t[0], t[-1]; ns, ne = n[0], n[-1]
        cap0 = [s-ts*h*math.cos(b)+ns*h*math.sin(b) for b in a[::-1]]; cap1 = [e+te*h*math.cos(b)+ne*h*math.sin(b) for b in a]; m = len(q); V = [(*(p+k*h), z) for p, k in zip(q, n)]+[(*(p-k*h), z) for p, k in zip(q, n)]; F = [(j, m+j, m+j+1, j+1) for j in range(m-1)]; b = len(V)
        V += [(*p, z) for p in cap0]+[(*p, z) for p in cap1]; F += [tuple(range(b, b+40)), tuple(range(b+40, b+80))]; out[i] = mesh_obj('ink-'+i, V, F, mat, smooth=False)
    return out

def seats(size=1.5, pitch=1.64, rows=4, deep=1.86):
    """Four rows round the P, like seats round a stage, every chair looking into the bowl. Returns (x, y, face, s along the way, row)."""
    L_ = length('P'); n = int(L_//pitch); out = []
    for i in range(n+1):
        s = (L_-n*pitch)/2+i*pitch
        for r in range(rows): p, a = at('P', s, (r-(rows-1)/2)*deep); out.append((p[0], p[1], a-math.pi/2, s, r))
    return out
