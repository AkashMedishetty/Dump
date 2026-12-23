"""Pure numbers: where the balls are, where the lens is. Used by the set, the frame effects and the sound."""
import math, numpy as np
from scipy.interpolate import CubicSpline
R, LEN, ZP, AMP, H0 = 9.5, 99.4, 205., math.radians(31.), 4
def angles(f):
    """Angle of each of the five, positive to the right."""
    u = (f-H0)/24.; k = math.floor(u); p = u-k; th = AMP*math.sin(math.pi*p); j = .0036*math.exp(-p*24/5.)*math.sin(p*24*1.9); s = 1 if k % 2 == 0 else -1; a = [s*j*(1+.25*i) for i in range(5)]
    if s > 0: a[4] = th
    else: a[0] = -th
    return a
def ball_at(i, f): a = angles(f)[i]; return np.array([(i-2)*2*R+LEN*math.sin(a), 0., ZP-LEN*math.cos(a)])
def sway(f): return LEN*math.sin(AMP*math.sin(math.pi*(f-H0)/24.))
ZC = ZP-LEN
# t, lens (3), looks at (3), up (3), mm, how much the lens swings along, how much its gaze does
KEYS = ((0, 12, -112, 88, 0, 0, 106, 0, 0, 1, 23.5, .88, 1.0), (34, 4, -108, 110, 0, 0, 105, .02, 0, 1, 23.5, .88, 1.0), (66, 60, -96, 119, 10, 0, 106, -.03, 0, 1, 23.5, .35, .62), (94, 125, -24, 122, 24, 0, 107, -.03, 0, 1, 25, 0, 0), (118, 130, -12, 118, 22, 0, 107, .02, 0, 1, 25, 0, 0), (140, 100, -52, 108, 16, 0, 105, .10, 0, 1, 24, 0, 0), (160, 55, 0, 107, 6, 3, 105, .06, 0, 1, 22, 0, 0), (176, 28, 60, 102, -2, 0, 106, -.05, 0, 1, 23, .1, .3), (198, -26, 92, 84, -2, 0, 110, -.04, 0, 1, 24, .30, .55), (220, -66, 46, 58, -14, 0, 114, 0, 0, 1, 23, .05, .15), (238, -76, -8, 52, -16, 0, 116, .04, 0, 1, 22, 0, .1), (262, -20, -88, 64, -4, 0, 110, .03, 0, 1, 23, .62, .85))
_K = np.array(KEYS, float); _S = CubicSpline(np.r_[_K[:, 0]-288, _K[:, 0], _K[:, 0]+288], np.vstack([_K[:, 1:]]*3))
def eye_(f):
    v = _S(f % 288); s = sway(f); d = -(f-H0-24*round((f-H0)/24.)); h = [c for c in range(4, 600, 24) if 0 <= (f % 288)+(288 if f % 288 < 4 else 0)-c < 10]; k = 0. if not h else .35*math.exp(-((f % 288)-h[-1])/2.4)*math.cos(((f % 288)-h[-1])*1.9)          # the lens feels each click
    return dict(loc=(v[0]+s*v[10], v[1], v[2]+.10*abs(s)*v[10]), at=(v[3]+s*v[11], v[4], v[5]+k), up=(v[6]-.0016*s*v[10]*2, v[7], v[8]), roll=0., lens=float(v[9]), fstop=11., focus=(v[3]*.5+s*v[11], v[4], v[5]))
def project(p, f):
    """Pixel of 1080 x 1920 where a point of the set stands."""
    k = eye_(f); l, a, u = (np.array(k[q], float) for q in ('loc', 'at', 'up')); z = l-a; z /= np.linalg.norm(z); x = np.cross(u, z); x /= np.linalg.norm(x); y = np.cross(z, x); q = np.asarray(p, float)-l; d = -(q @ z); s = k['lens']/18.*960
    return 540+s*(q @ x)/d, 960-s*(q @ y)/d, d
def impact(n):
    """Point of contact of click n: even left, odd right."""
    return np.array([(-1.5 if n % 2 == 0 else 1.5)*2*R, 0, ZC])
