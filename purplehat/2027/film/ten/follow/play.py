"""Who is where, and when: the case, its dot, the others, the lens. Pure numbers, one value a frame, so that sound and pictures agree. Frames are global; after 588 the case is on its way back to the first frame."""
import math, functools, numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
END = 624; F0, F1 = -44, END+8; T = np.arange(F0, F1+1).astype(float)
ZA, ZB, ZC = 0., -105., 95.; CASE_H, LZ = 55.6, 55.6; CX = 234.; EY0, EY1 = 3480., 3826.
ramp = lambda t, a, b: np.clip((t-a)/(b-a), 0, 1); sm = lambda u: u*u*(3-2*u); out3 = lambda u: 1-(1-u)**3
def curve(K, s=1.1):
    """Keys (t, a, b, ...) to one row a frame, corners rounded over s frames."""
    K = np.array(K, float); V = PchipInterpolator(K[:, 0], K[:, 1:], axis=0)(np.clip(T, K[0, 0], K[-1, 0])); return gaussian_filter1d(V, s, axis=0, mode='nearest') if s else V
def at(A, f): return np.array([np.interp(f, T, c) for c in np.atleast_2d(A.T)]) if A.ndim > 1 else float(np.interp(f, T, A))
def bump(t, a, b): return np.sin(math.pi*ramp(t, a, b))
def ring(t, h, d=4., w=1.1): return np.where(t >= h, np.exp(-(t-h)/d)*np.cos((t-h)*w), 0.)
# ------------------------------------------------ the moving stairs
STEP = .2125; RIDE0, RIDE1 = 322, 361.5
def phase(f): return STEP*(f-RIDE0)+.25+40.
def escz(y): return np.clip(ZB+(y-EY0)*(ZC-ZB)/(EY1-EY0), ZB, ZC)
def tread(y, f): s = np.floor((y-(EY0-20))/40.-(phase(f) % 1.)); return escz(EY0-20+(s+(phase(f) % 1.))*40.+20.)
from ten.follow.ground import ground
def floor_at(x, y, f): return np.where((np.abs(x-40) < 51) & (y > EY0-20) & (y < EY1+16), tread(y, f), ground(x, y))
# ------------------------------------------------ the case
P = curve([(-44, 484, -1290), (-37, 484, -1290), (-30, 420, -1130), (-22, 270, -770), (-14, 110, -400), (-6, 22, -150), (0, 4, -66), (8, 0, -14), (15, 0, 0), (58, 0, 0), (64, 6, 18), (71, 66, 108), (79, 196, 246), (87, 264, 372), (94, 196, 505), (101, 112, 625), (109, 62, 830), (117, 48, 1100), (124, 38, 1370), (130, 46, 1530), (136, 56, 1604), (141, 58, 1618), (151, 58, 1618), (160, 50, 1716), (170, 2, 1925), (180, -28, 2150), (190, 44, 2390), (200, 150, 2610), (208, 206, 2756), (214, 211, 2842), (217, 211.2, 2850), (266, 211.2, 2850), (274, 214.8, 2850), (298, 214.8, 2850), (305, 205, 2945), (313, 118, 3230), (319, 68, 3420), (322, 62, 3490), (361.5, 62, 3490+8.5*39.5), (369, 60, 3985), (378, 56, 4200), (388, 54, 4440), (396, 54, 4640), (402, 74, 4780), (406, 82, 4826), (409, 83, 4832), (633, 83, 4832)], 1.)
_r = (T >= 323) & (T <= 361); P[_r, 1] = 3490+8.5*(T[_r]-322); P[_r, 0] = 62.
V = np.gradient(P, axis=0); SPEED = np.linalg.norm(V, axis=1)
Z = np.array([escz(y) if 322 <= t <= 362 else float(ground(x, y)) for t, (x, y) in zip(T, P)]); Z = np.where((T > 104) & (T < 130), gaussian_filter1d(Z, 1.), Z)
_h = np.unwrap(np.arctan2(-V[:, 0], V[:, 1])); _w = np.clip((SPEED-2.)/6., 0, 1); _h = np.degrees(np.where(_w > 0, _h, 0))
def yaw_():
    """Left and right when it is lost; the way it goes; a skid that turns it round at the foot of the ramp; a look at things."""
    k = curve([(-44, 16), (-36, 16), (-32, 0), (-4, 0), (8, -4), (17, 0), (23, 58), (28, 55), (35, -62), (39, -58), (43, 28), (58, 24), (64, 0), (122, 0), (128, 60), (134, 158), (138, 196), (142, 178), (150, 178), (158, 14), (164, 0), (215, 0), (222, 0), (227, 22), (233, 20), (239, 52), (246, 16), (252, 44), (257, 8), (263, -26), (277, -22), (287, 4), (294, 14), (299, 6), (304, 0), (402, 0), (407, -30), (414, -22), (430, 0), (436, 10), (446, -14), (633, -14)], .9)[:, 0]; go = curve([(-44, 0), (-37, 0), (-32, 1), (4, 1), (12, 0), (60, 0), (66, 1), (120, 1), (126, 0), (154, 0), (162, 1), (209, 1), (215, 0), (300, 0), (306, 1), (318, 1), (323, 0), (380, 0), (388, 1), (400, 1), (405, 0), (633, 0)], .8)[:, 0]
    h = gaussian_filter1d(np.where(np.abs(_h) < 120, _h, 0), 1.6); return k+go*np.clip(h, -62, 62)
YAW = yaw_()
_fw = V[:, 0]*-np.sin(np.radians(YAW))+V[:, 1]*np.cos(np.radians(YAW)); _acc = gaussian_filter1d(np.gradient(_fw), 1.1); _rt = V[:, 0]*np.cos(np.radians(YAW))+V[:, 1]*np.sin(np.radians(YAW)); _ar = gaussian_filter1d(np.gradient(_rt), 1.1)
PITCH = np.clip(_acc*1.25, -8, 9)-np.degrees(np.arctan(105/700.))*sm(ramp(T, 100, 104))*(1-sm(ramp(T, 122, 126)))          # leans back when it starts, forward when it brakes; follows the ramp. Positive: the top goes back
PITCH += 5*bump(T, 43, 50)*-1+4.*ring(T, 217, 3.2)*-1+7*bump(T, 240, 246)*0+3.*ring(T, 409, 3.)*-1
ROLL = np.clip(-_ar*1.1, -9, 9)+3.*ring(T, 138, 3.4, 1.4)+2.4*ring(T, 21, 2.6, 1.5)-2.4*ring(T, 34, 2.6, 1.5)
HOP = 5.5*bump(T, 48, 53)+7.*bump(T, 288, 294)+4.5*bump(T, 294.5, 299)+3.*bump(T, 408, 412)+4.*bump(T, 564, 569)
GRIP = curve([(-44, 0), (24, 0), (43, 0), (47, 25), (54, 22), (60, 22), (66, 2), (74, 0), (138, 0), (143, 13), (152, 13), (158, 0), (217, 0), (221, 24), (236, 24), (240, 15), (244, 24), (253, 24), (260, 7), (264, 7), (267, 15), (275, 9), (284, 3), (291, 0), (410, 0), (415, 17), (440, 17), (450, 0), (633, 0)], .7)[:, 0]          # it stretches when it wonders, ducks when it is ashamed
GRIP += 5*ring(T, 47, 2.6, 1.3)*(T < 60)+4*ring(T, 221, 2.6, 1.3)*(T < 236); GRIP = np.clip(GRIP, 0, 34)
def lag(sig, k=.16, c=.16):
    """A pendulum pulled about by sig."""
    x = v = 0.; out = []
    for a in sig: v += (-k*x-c*v+a); x += v; out.append(x)
    return np.array(out)
TAG = np.clip(lag(-_acc*1.7), -58, 58); TAGR = np.clip(lag(gaussian_filter1d(np.gradient(YAW), .8)*.55+_ar*1.4), -8, 62)          # swings along and away from the shell
def casters(sx, sy, w=37., d=22.):
    """Every caster turns after the way its own corner goes, and is a little late."""
    a = np.radians(YAW); lx, ly = sx*(w/2-5.2), sy*(d/2-4.3); q = np.stack([P[:, 0]+lx*np.cos(a)-ly*np.sin(a), P[:, 1]+lx*np.sin(a)+ly*np.cos(a)], 1); v = np.gradient(q, axis=0); sp = np.linalg.norm(v, axis=1); cur = 0.; out = []
    for i in range(len(T)):
        if sp[i] > .15: g = math.degrees(math.atan2(-v[i, 0], v[i, 1]))-YAW[i]; dd = (g-cur+180) % 360-180; cur += dd*min(1., .16+sp[i]*.09)
        out.append(cur)
    return np.array(out), np.cumsum(sp)/2.75
# ------------------------------------------------ the dot: (x, y) on the floor; or a way over an edge
R0 = 21.
_lead = curve([(-44, 0), (60, 0), (633, 0)], 0)[:, 0]
def ahead(t, k): return at(P, t+k)
def dot_floor():
    K = [(36, -62, 26), (42, -62, 26), (48, -52, 80), (54, -14, 124), (60, -14, 124), (66, 84, 172)]; K += [(t, *(ahead(t, 7.)+[40, -4])) for t in range(71, 88, 2)]; K += [(91, 188, 566), (94, 70, 602), (97, -84, 612), (100, -122, 690), (103, -124, 785), (106, -122, 890), (112, -112, 1070), (119, -92, 1260), (126, -56, 1410), (131, -48, 1432), (145, -48, 1432), (150, -46, 1520), (155, -28, 1640), (160, 4, 1790)]
    K += [(t, *(ahead(t, 5.6)+[-50-6*math.sin((t-166)/39*4*math.pi), 0])) for t in range(166, 203, 2)]; K += [(210, 206, 2960), (217, 180, 3130), (223, 172, 3190), (227, 172, 3190), (234, 176, 2960), (239, 150, 2880), (243, 154, 2806), (247, 150, 2880), (253, 172, 2912), (262, 172, 2912), (296, 172, 2852), (301, 176, 2935), (307, 150, 3170), (313, 36, 3400), (318, 13, 3482), (361.5, 14, 3535+8.5*43.5)]
    K += [(368, 16, 4100), (376, 14, 4330), (386, 26, 4590), (393, 86, 4850), (398, 148, 4900), (633, 148, 4900)]
    return curve(K, .8)
D = dot_floor(); RIDE_D = (318, 354); _q = (T >= 319) & (T <= 354)
def hops_up(t):                                                                            # on the moving stairs: it waits two treads ahead, and cannot wait
    return 20+38*sm(ramp(t, 327, 331))+40*sm(ramp(t, 340, 346))
D[_q, 1] = np.array([3490+8.5*(t-322)+hops_up(t) for t in T[_q]]); D[_q, 0] = 13.; _q2 = (T > 354) & (T < 362); D[_q2, 1] = np.interp(T[_q2], [354, 362], [3490+8.5*32+98, 3960]); D[(T > 316) & (T < 366)] = gaussian_filter1d(D, .7, axis=0)[(T > 316) & (T < 366)]
HOPS = ((36, 36), (42, 48), (48, 54), (97, 100), (100, 103), (103, 106), (145, 150), (150, 155), (240, 243), (243, 247), (247, 250), (250, 253), (327, 331), (340, 346), (356, 361))          # from, to
TAPS = (138, 224, 256, 259)
def radius(t):
    r = R0*(1-math.exp(-max(t-34.5, 0)/1.1)) if t < 60 else R0
    for a, b in HOPS: r *= 1-.42*float(bump(t, a, b)) if b > a else 1.
    for a, b in HOPS+tuple((q, q) for q in TAPS): r *= 1+.30*math.exp(-(t-b)/2.2)*math.cos((t-b)*1.1) if b <= t < b+12 else 1.
    r *= float(np.interp(t, [252, 261, 290, 298], [1, .44, .44, 1])); return r*(float(np.interp(t, [398, 408], [1, .84])) if t > 390 else 1.)
# the ways over edges: on to the shelf, over the top of the case and down again; up the seat
def arc(c, r, a0, a1, n=7): return [(c[0]+r*math.cos(a), c[1]+r*math.sin(a)) for a in np.linspace(math.radians(a0), math.radians(a1), n)]
class Fold:
    """A strip that runs along folded edges. way: points (u, z) in a vertical plane; put(u, side, z) gives the place."""
    def __init__(s, way, put): s.w = np.array(way, float); s.d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.w, axis=0), axis=1))]; s.put = put; s.L = s.d[-1]
    def __call__(s, a, b, lift=.35):
        q = np.clip(a, 0, s.L); u, z = np.interp(q, s.d, s.w[:, 0]), np.interp(q, s.d, s.w[:, 1]); e = .8; t = np.stack([np.interp(q+e, s.d, s.w[:, 0])-np.interp(q-e, s.d, s.w[:, 0]), np.interp(q+e, s.d, s.w[:, 1])-np.interp(q-e, s.d, s.w[:, 1])], 1); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; u, z = u-t[:, 1]*lift*s.side, z+t[:, 0]*lift*s.side; return s.put(u, b, z)
    side = 1
zt = ZB+LZ; YS = 2912.; YT = 2852.6; SPOT = 246.                                            # the shelf; where the dot goes up; where it lies as a coaster
UP = Fold([(150, ZB), (CX-.5, ZB), (CX-.5, zt-1.2)]+arc((CX+.7, zt-1.2), 1.2, 180, 90)+[(CX+40, zt)], lambda u, b, z: np.stack([u, YS-b, z], 1)); UP.side = 1; s_spot = UP.L-(CX+40-SPOT)
OVER = Fold([(CX+24, zt), (214.8+18.5-5.2, zt), (214.8-18.5+5.2, zt)]+arc((214.8-18.5+5.2, zt-5.2), 5.2, 90, 180)+[(214.8-18.5, ZB+1)]+[(214.8-18.5-.1, ZB), (120, ZB)], lambda u, b, z: np.stack([u, YT-b, z], 1)); OVER.side = -1
SX, SY = 148., 4810.; SEAT = [(SY+110, ZC), (SY+54, ZC), (SY+53.6, ZC+33), (SY+53.6, ZC+40)]+arc((SY+49, ZC+40.4), 4.6, 0, 90)+[(SY+16, ZC+44)]+arc((SY+16, ZC+50), 6., 270, 190)[1:]+[(SY+6.3, ZC+92), (SY+5.2, ZC+108)]
CLIMB = Fold(SEAT, lambda u, b, z: np.stack([SX+b, u, z], 1)); CLIMB.side = -1
NUM = CLIMB.L-36.                                                                          # where on the back of the seat the number stands
def where_dot(f):
    """('floor', x, y) · ('up' | 'over' | 'seat', how far along, 0)"""
    if 253 <= f < 276: return 'up', float(np.interp(f, [253, 255, 262, 276], [22, 22, s_spot, s_spot])) if f < 262 else s_spot, 0.
    if 276 <= f < 296: return 'over', float(np.interp(f, [276, 278, 287, 290, 296], [12.2-0., 12.2, 39, 40, OVER.L-51.5])), float(np.interp(f, [276, 279, 285], [-(YS-YT), -(YS-YT), 0]))
    if f >= 398: return 'seat', float(np.interp(f, [398, 400, 408, 409], [20, 24, NUM, NUM])), 0.
    return ('floor', *at(D, f))
DOT_ON = lambda f: 34.5 <= f < 480
def shape(f, rings=None, seg=72, r=None):
    """The dot as a sheet of light that lies on whatever is there: points (n, 3). rings: radii 0..1."""
    rings = np.linspace(0, 1, 17) if rings is None else rings; m, c, q = where_dot(f); R = radius(f) if r is None else r; a = np.linspace(0, 2*math.pi, seg, endpoint=False); A, B = (rings[:, None]*np.cos(a)*R).ravel(), (rings[:, None]*np.sin(a)*R).ravel()
    if m == 'floor':
        v = (at(D, f+.5)-at(D, f-.5)); s = np.hypot(*v); d = v/s if s > .3 else np.array([1., 0]); k = 1+min(s*.013, .62); x, y = c+A*k*d[0]-B*d[1]/k**.5, q+A*k*d[1]+B*d[0]/k**.5; z = np.max([floor_at(x, y+e, f) for e in (-2.2, -1.1, 0, 1.1, 2.2)], 0); return np.stack([x, y, z+.45], 1)
    if m == 'over': return OVER(c+A, q+B)
    return (UP if m == 'up' else CLIMB)(c+A*(1. if m == 'up' else 1.), B)
def middle(f):
    p = shape(f, np.array([0., .3]), 12, 3.); n = np.cross(p[13]-p[0], p[16]-p[0]); n /= max(np.linalg.norm(n), 1e-9); return p[0], n*(1 if n[2] >= -.05 else -1)
# ------------------------------------------------ the cup
def cup(f):
    """Place and tilt (about x, about y) of the cup: it comes sliding along the shelf, stands on the dot, follows it on to the case, and from then on it rides along. None: not there yet."""
    if f < 250: return None
    if f < 276: y = float(np.interp(f, [250, 253, 258, 262, 264, 265.5, 276], [3205, 3170, 3040, 2944, YS-2.5, YS, YS])); return np.array([SPOT, y, zt]), -7*float(ring(f, 264, 2.4, 1.3))-3*float(ramp(f, 252, 256)*(f < 264)), 0.
    if f < 291: u = sm(ramp(f, 277, 289)); w = sm(ramp(f, 279, 289)); lx = 214.8+12-(20*w); return np.array([SPOT+(206.8-SPOT)*sm(ramp(f, 279, 290)), YS+(YT-YS)*sm(ramp(f, 277, 285)), zt]), 5*float(ring(f, 286, 2.4)), -5*float(bump(f, 280, 291))+4*float(ring(f, 290, 2.6))
    return 'case', float(np.clip(at(_cw, f), -9, 9)), float(np.clip(at(_cr, f), -9, 9))
_cw, _cr = lag(-_acc*.45, .5, .4), lag(-_ar*.45, .5, .4); SPOT_ON_CASE = (-8., 2.6)
# ------------------------------------------------ the others
def crowd(n=24, seed=5, a=118, b=232):
    """Everybody behind a dot of their own, across each other's way, and never a bump: whoever would come too close to anybody is drawn again."""
    g = np.random.default_rng(seed); FR = np.arange(a, b+1, 1.); hero = np.stack([at(P, f) for f in FR]); hd = np.stack([at(D, f) for f in FR]); cam = np.stack([lens(f)['loc'][:2] for f in FR]); cols = np.array([(-360, 1500), (-360, 2100), (-360, 2700), (450, 1500), (450, 2100)]); out = []; tries = 0
    while len(out) < n and tries < 60000:
        tries += 1; t0 = g.uniform(156, 206); y0 = np.interp(t0, FR, hero[:, 1])+g.uniform(-40, 230); x0 = np.interp(t0, FR, hero[:, 0])+g.uniform(-150, 150); an = g.uniform(15, 80)*g.choice((-1, 1))+(180 if g.random() < .45 else 0); sp = g.uniform(5.5, 10.); d = np.array([-math.sin(math.radians(an)), math.cos(math.radians(an))]); nrm = np.array([-d[1], d[0]]); w = g.uniform(-50, 50); s = (FR-t0)*sp; Q = np.array([x0, y0])+s[:, None]*d+(w*np.sin(s/260.))[:, None]*nrm; vis = (FR > 128)
        if np.any((Q[vis, 0] < -505) | (Q[vis, 0] > 560) | (Q[vis, 1] < 1420)) or np.any((Q[vis, 0] > 170) & (Q[vis, 1] > 2620)) or Q[:, 1].max() > 3420: continue
        if min(np.linalg.norm(Q-c, axis=1).min() for c in cols) < 66: continue
        h = np.gradient(Q, axis=0); h /= np.linalg.norm(h, axis=1)[:, None]; dd = Q+h*70
        if np.linalg.norm(Q-hero, axis=1).min() < 52 or np.linalg.norm(dd-hero, axis=1).min() < 42 or np.linalg.norm(Q-hd, axis=1).min() < 44 or np.linalg.norm(Q-cam, axis=1)[vis].min() < 60: continue
        if any(np.linalg.norm(Q-q, axis=1).min() < 62 or np.linalg.norm(dd-q, axis=1).min() < 40 or np.linalg.norm(Q-e, axis=1).min() < 40 for q, e, _ in out): continue
        out.append((Q, dd, np.degrees(np.arctan2(-h[:, 0], h[:, 1]))))
    return FR, out
# ------------------------------------------------ the lens: always at the height of a knee. Offsets from the case, which it follows a little late
S_ = np.c_[gaussian_filter1d(P, 3.2, axis=0), gaussian_filter1d(Z, 4.)]
#      t      from the case            looks at (from the case)  roll  lens
CAM = [(-44, (-120, -205, 74), (60, 160, 20), 0, 26),
       (0, (-84, -128, 48), (24, 30, 23), 0, 27), (24, (-84, -136, 48), (2, 30, 22), .6, 28), (40, (-66, -140, 50), (-22, 34, 18), 0, 28), (58, (-60, -132, 50), (6, 60, 18), -.8, 27),
       (70, (-76, -118, 48), (26, 60, 18), -4., 24), (80, (-122, -136, 48), (10, 40, 22), -2., 23), (87, (-196, -122, 48), (10, 30, 24), 2., 23), (94, (-134, -124, 52), (-10, 60, 20), 4., 23), (98, (-124, -160, 60), (-54, 60, 12), 3.5, 22), (103, (-112, -176, 66), (-62, 60, 4), 3., 22), (112, (-92, -200, 78), (-62, 60, 0), -2., 22), (122, (-74, -210, 74), (-46, 40, 6), -3., 23), (133, (-78, -318, 62), (-40, -60, 14), 1., 28), (148, (-84, -312, 60), (-34, -66, 14), 0, 29),
       (160, (-74, -146, 54), (-6, 70, 16), 2., 25), (174, (-70, -112, 50), (6, 100, 18), 5., 22), (188, (-66, -108, 48), (22, 110, 18), -4., 22), (202, (-86, -108, 52), (6, 90, 20), -3., 23), (216, (-92, -118, 62), (2, 60, 28), 0, 25),
       (228, (-98, -112, 72), (2, 50, 33), 0, 27), (244, (-116, -88, 74), (0, 30, 30), .6, 27), (257, (-136, 26, 80), (24, 28, 36), 1., 29), (267, (-116, 36, 84), (24, 27, 45), 0, 36.5), (276, (-114, 32, 84), (22, 28, 46), 0, 38), (286, (-112, 10, 82), (6, 8, 45), -1., 36), (293, (-112, -40, 70), (-14, 14, 30), -.6, 28), (300, (-92, -100, 64), (-14, 50, 24), 0, 25),
       (308, (-74, -122, 58), (-6, 100, 22), 3., 23), (322, (-46, -128, 58), (-20, 90, 38), -2., 23), (344, (-34, -112, 62), (-20, 100, 50), 2., 23), (360, (-40, -118, 60), (-18, 110, 30), 0, 23),
       (374, (-44, -118, 56), (-8, 130, 26), -2.5, 22), (388, (-52, -84, 52), (14, 120, 26), -2., 22), (397, (-70, 70, 58), (46, 40, 34), 3., 23), (408, (-8, 214, 62), (32, -6, 34), 1., 26), (424, (12, 222, 60), (32, -8, 33), 0, 29), (460, (22, 206, 62), (33, -8, 34), 0, 30), (470, (40, 150, 66), (50, -12, 56), 0, 33)]
def _cam():
    K = np.array([(k[0], *k[1], *k[2], k[3], k[4]) for k in CAM], float); return gaussian_filter1d(PchipInterpolator(K[:, 0], K[:, 1:], axis=0)(np.clip(T, K[0, 0], K[-1, 0])), 2., axis=0, mode='nearest')
CAMT = _cam()
def lens(f):
    c = at(CAMT, f); s = at(S_, f); l, a = s+c[:3], s+c[3:6]; u = float(ramp(f, 466, 479)); k = u*u*(2.2-1.2*u)
    if u > 0: m, n = middle(f); l = l*(1-k)+(m+n*13.)*k; a = a*(1-min(k*1.6, 1))+m*min(k*1.6, 1)
    p = at(P, f); z = at(Z, f); fo = np.linalg.norm(np.array([*p, z+30])-l); dd = np.linalg.norm(a-l); return dict(loc=tuple(l), at=tuple(a), roll=float(c[6]), lens=float(c[7]), fstop=float(np.interp(f, [0, 214, 232, 296, 310, 400, 420, 466, 479], [6., 6., 4., 4., 6., 6., 4., 4., 11.])), focus=float(fo*(1-u)+max(dd, 9)*u))

# ------------------------------------------------ the end: the mark on the floor of the entrance hall, seen from under the roof, and back down to the first frame
MX, MY = 30., -1150.; E_ = (MX+395.6, MY-128.5)
def lens_end(f):
    """480: out of the dot, up; 588: down again with the case to where the film began."""
    t = f-480; s = lambda K, q=t: float(PchipInterpolator([k[0] for k in K], [k[1] for k in K])(np.clip(q, K[0][0], K[-1][0])))
    z = math.exp(s([(0, math.log(12.)), (4, math.log(70.)), (8, math.log(210.)), (13, math.log(480.)), (24, math.log(1250.)), (38, math.log(1900.)), (52, math.log(1965.)), (112, math.log(1880.))])); w = sm(ramp(t, 5, 40)); x, y = E_[0]*(1-w)+MX*w, E_[1]*(1-w)+(MY-172.)*w; A = np.array([x, y, z]); B = np.array([x, y, 0.]); ro = s([(0, -16.), (18, -9.), (44, 0.), (112, 0.)]); le = 34.; u = sm(ramp(t, 104, 140))
    up = np.array([0, 1., 0]); k = dict(loc=tuple(A), at=tuple(B), roll=ro, lens=le, fstop=11., focus=float(max(9., z)))
    if u > 0:
        q = lens(f-END); L1, A1 = np.array(q['loc']), np.array(q['at']); e = u*u*(3-2*u)*.5+u*.5; L = A*(1-e)+L1*e; L[2] = math.exp(math.log(A[2])*(1-e)+math.log(L1[2])*e); d0 = np.array([0, 0, -1.]); d1 = (A1-L1)/np.linalg.norm(A1-L1); g = sm(ramp(t, 106, 138)); th = math.acos(np.clip(d0@d1, -1, 1)); d = (math.sin((1-g)*th)*d0+math.sin(g*th)*d1)/math.sin(th); fd = np.linalg.norm(A1-L1); k = dict(loc=tuple(L), at=tuple(L+d*fd), roll=ro*(1-g)+q['roll']*g, lens=le*(1-u)+q['lens']*u, fstop=11*(1-u)+q['fstop']*u, focus=float(mixlog(k['focus'], q['focus'], g))); up = up*(1-g)+np.array([0, 0, 1.])*g; up = up-d*(up@d); up /= np.linalg.norm(up)
    else: d = np.array([0, 0, -1.])
    k['up'] = tuple(up); return k
def mixlog(a, b, g): return math.exp(math.log(a)*(1-g)+math.log(b)*g)
