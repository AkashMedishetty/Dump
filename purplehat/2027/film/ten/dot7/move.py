"""Pure numbers: balls, membranes, lens."""
import math, numpy as np
from scipy.interpolate import CubicSpline
RB, PITCH, H0, G_ = 6.4, 53., 3, 980.; TOP = 47.; UP = math.sqrt(2*TOP/G_)*24                 # frames from the skin to the top: free flight
CAP = -7.4; DOME, DENT = 2.5, 2.7                                                            # the dust cap's edge, its height, how deep a resting ball presses it in
REST = CAP+DOME-DENT+RB
def bar(f): u = f-H0; k = math.floor(u/56.); return k, u-56*k
def ring(d, a, per=4.4, dec=4.6): return 0. if d < 0 else a*math.exp(-d/dec)*math.cos(2*math.pi*d/per)
def skin(i, f):
    """How far membrane i stands out of its place (cm, up is positive)."""
    _, t = bar(f); T = 14*i; y = .16*math.sin(2*math.pi*(f/336.*12+i/3.))                    # it breathes
    for d in (t-T, t-T+56, t-T-56):                                                          # the throw: draws back, then out
        if -3 <= d < 0: y -= 1.5*math.sin(math.pi/2*(d+3)/3.)**2
        elif 0 <= d < 26: y += ring(d, 2.6 if d > .8 else -1.5+4.1*d/.8) if d > .8 else -1.5+4.1*d/.8
    if i:                                                                                     # the ball comes down on it and stays
        for d in (t, t+56):
            if 0 <= d < 26 and not (t >= T-3 and d == t and i == 0): y += -2.9*math.exp(-d/4.4)*math.sin(2*math.pi*min(d, 30)/5.2+.35)*1.2
    return y
def height(i, f):
    """Middle of ball i. It flies free, stands still at the top until just before the next one, and falls free on the one."""
    _, t = bar(f); T = 14*i
    if t >= T:
        d = t-T
        if d < UP: s = (UP-d)/24.; return REST+TOP-.5*G_*s*s
        if t > 56-UP: s = (t-56+UP)/24.; return REST+TOP-.5*G_*s*s
        return REST+TOP
    h = 0.
    if 2.4 <= t < 5.4: s = (t-2.4)/24.; h = s*(3./24.-s)*G_/2                                 # one small hop
    return REST+skin(i, f)+h
def dent(i, f): return max(-.5, min(DENT, DENT-(height(i, f)-REST-skin(i, f)))) if height(i, f)-REST-skin(i, f) < DENT+.3 else ring((bar(f)[1]-14*i) % 56, .55, 3.2, 3.4)
def place(i, f): return np.array([(i-1)*PITCH, 0., height(i, f)])
Z = (0, 0, 1)
# t, lens, looks at, up, mm, f-stop
KEYS = ((0, -96, -44, 27, -24, 2, 5, *Z, 29, 9), (20, -102, -52, 40, -18, 0, 17, *Z, 25, 9), (42, -92, -66, 58, -8, 0, 27, .05, 0, 1, 23, 10), (66, 2, -82, 46, 4, 0, 16, .04, 0, 1, 26, 10), (86, 38, -66, 26, 6, 0, 18, 0, 0, 1, 25, 10), (103, 30, -47, 20, 2, 0, 26, -.05, 0, 1, 24, 10), (115, 21, -31, 18, .5, 0, 3, -.03, 0, 1, 29, 13), (134, -6, -33, 20, 0, 0, 3, .04, 0, 1, 31, 14), (156, -10, -50, 58, 0, 0, 18, .15, .5, 1, 26, 11), (180, 0, -14, 128, 0, 0, 0, .55, .85, 0, 23, 10), (206, 4, 6, 136, 0, 0, 0, 1, .15, 0, 23, 10), (228, 48, 40, 92, 4, 0, 12, .4, -.5, 1, 24, 10), (250, 94, 34, 34, 6, 0, 20, 0, 0, 1, 24, 10), (268, 80, 17, 23, -18, 0, 28, 0, .06, 1, 22, 9), (288, 34, -84, 30, -6, 0, 17, 0, 0, 1, 24, 9), (312, -66, -80, 38, -15, 0, 20, .05, 0, 1, 24, 9))
_K = np.array(KEYS, float); _S = CubicSpline(np.r_[_K[:, 0]-336, _K[:, 0], _K[:, 0]+336], np.vstack([_K[:, 1:]]*3))
def eye_(f):
    v = _S(f % 336); t = bar(f)[1]; k = 1.0*math.exp(-t/2.6)*math.cos(t*2.0) if t < 14 else 0.; q = .45*math.exp(-(t % 14)/2.2)*math.cos((t % 14)*2.) if 14 <= t < 42 else 0.
    return dict(loc=tuple(v[:3]), at=(v[3], v[4], v[5]+(k+q)*.8), up=tuple(v[6:9]), roll=0., lens=float(v[9]), fstop=float(v[10]))
def project(p, f):
    k = eye_(f); l, a, u = (np.array(k[q], float) for q in ('loc', 'at', 'up')); z = l-a; z /= np.linalg.norm(z); x = np.cross(u, z); x /= np.linalg.norm(x); y = np.cross(z, x); q = np.asarray(p, float)-l; d = -(q @ z); s = k['lens']/18.*960; return 540+s*(q @ x)/d, 960-s*(q @ y)/d, d
