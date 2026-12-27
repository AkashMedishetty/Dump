"""PhE mark geometry, read straight from brand/logo.json (master v2). Never retraced: strokes are the analytic
centre lines (lines + circular arcs), so 2D outlines and 3D tubes are exact round-capped sweeps of the logo."""
import json, os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', '..', 'brand', 'logo.json')))
W, H, SW, RD = L['width'], L['height'], L['w'], L['rd']
ORDER = ['P', 'h-stem', 'h-arch', 'E-top', 'E-bowl']
DOTS = [(12.75, 138.19), (276.24, 147.09), (426.24, 147.09)]      # P, h, E


def parse(d):
    """SVG path (M/L/A, circular) -> list of primitives: ('L',p,q) or ('A',c,r,a0,a1)"""
    tk = re.findall(r'[MLA]|-?\d+\.?\d*', d); i = 0; out = []; p = None
    while i < len(tk):
        c = tk[i]; i += 1
        if c == 'M': p = np.array([float(tk[i]), float(tk[i + 1])]); i += 2
        elif c == 'L':
            q = np.array([float(tk[i]), float(tk[i + 1])]); i += 2; out.append(('L', p, q)); p = q
        elif c == 'A':
            r = float(tk[i]); large, sweep = int(tk[i + 3]), int(tk[i + 4]); q = np.array([float(tk[i + 5]), float(tk[i + 6])]); i += 7
            m = (p + q) / 2; h = (q - p) / 2; d2 = h @ h; r = max(r, np.sqrt(d2)); k = np.sqrt(max(0, r * r - d2) / d2)
            n = np.array([-h[1], h[0]]) * k; c0 = m + n if (large == sweep) is False else m - n
            a0 = np.arctan2(*(p - c0)[::-1]); a1 = np.arctan2(*(q - c0)[::-1])
            if sweep and a1 <= a0 + 1e-9: a1 += 2 * np.pi
            if not sweep and a1 >= a0 - 1e-9: a1 -= 2 * np.pi
            out.append(('A', c0, r, a0, a1)); p = q
    return out


PRIM = {s['id']: parse(s['d']) for s in L['strokes']}


def sample(sid, step=.5):
    pts = []
    for pr in PRIM[sid]:
        if pr[0] == 'L':
            n = max(2, int(np.linalg.norm(pr[2] - pr[1]) / step) + 1); q = pr[1] + (pr[2] - pr[1]) * np.linspace(0, 1, n)[:, None]
        else:
            _, c, r, a0, a1 = pr; n = max(2, int(abs(a1 - a0) * r / step) + 1); a = np.linspace(a0, a1, n)
            q = c + r * np.stack([np.cos(a), np.sin(a)], 1)
        pts.append(q if not pts else q[1:])
    return np.concatenate(pts)


def resample(pts, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, pts[:, 0]), np.interp(u, d, pts[:, 1])], 1)


def outline(ids, r=SW / 2):
    """exact outline of round-capped strokes (shapely polygon, logo units); lists are united, as in the master SVG"""
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    return unary_union([LineString(sample(i, .4)).buffer(r, 48) for i in ids])
def dot(i, r=RD):
    from shapely.geometry import Point
    return Point(*DOTS[i]).buffer(r, 64)
PARTS = {'P': ['P'], 'h': ['h-stem', 'h-arch'], 'Et': ['E-top'], 'Eb': ['E-bowl']}
