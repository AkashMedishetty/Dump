"""260-364: the map of the hall throws itself open, square by square, eight folds on the eighths, and its walls stand up. A blue arrow of folded paper walks ahead of us: left at the spectacles, past the biscuits, and stops at the chai: Hall B."""
from ten.hi.things import *
A = START['h04_way']; BOUNCES = (4, 2); E8 = BEAT/2; W0, NS = 29.25, 10; END_AT = 9.6
PATH, PU = along(np.array([(x, y, 0.) for x, y in [(XR, -3.2)]+[(XR, 28.6)]+[(XR-2.6*(1-math.cos(a)), 28.6+2.6*math.sin(a)) for a in np.linspace(.1, math.pi/2, 12)]+[(XL+2.6, YT)]+[(XL+2.6*(1-math.sin(a)), YT-2.6*(1-math.cos(a))) for a in np.linspace(.1, math.pi/2, 12)]+[(XL, END_AT)]]), .1); LEN = PU[-1]
def at_d(d): d = min(max(d, -8.), LEN); P = np.array([np.interp(d, PU, PATH[:, i]) for i in range(3)]); return P+np.array([0, min(d, 0), 0])
def head(d): v = at_d(d+.6)-at_d(d-.6); return math.degrees(math.atan2(v[1], v[0]))-90
def stepped(t): k = (t-W0)/E8; i = math.floor(k); return LEN*min(max((i+smooth(min(1, (k-i)/.62)))/NS, 0.), 1.), (max(0., min(1., (k-i)/.62)) if 0 <= k < NS else 1.)
def walk(f):
    """Where the arrow is, and how it holds itself."""
    t = f-A; d, u = stepped(t); P = at_d(d); hop = math.sin(math.pi*u); e = 1.8; h = math.degrees(math.atan2(math.sin(math.radians(head(d))), math.cos(math.radians(head(d))))); sq = math.exp(-((P[0]-BISC[0])/3.6)**2) if P[1] > 25 else 0.; inn = back(ramp(t, 23, 31), 1.5)
    return Matrix.Translation((P[0], P[1]+1.0*sq, .35+1.5*hop+.55*sq+7*(1-inn))) @ Matrix.Rotation(math.radians(h), 4, 'Z') @ Matrix.Rotation(math.radians(58*sq), 4, 'Y') @ Matrix.Rotation(math.radians(15+16*math.cos(math.pi*u)*(0 < u < 1)), 4, 'X') @ Matrix.Translation((0, 1.6, .6))
def crease(f): t = f-A; _, u = stepped(t); return 20+26*math.sin(math.pi*u)
def fold(f, k):
    if k == 0: return 1.
    t = f-A; a = k*E8-2.5; return 1.-1e-6 if False else smooth(ramp(t, a, a+5.6))**.9 if t < a+5.6 else 1.
def wall(f, k): t = f-A; a = k*E8+4.4+(0 if k < 3 else 1.); return back(ramp(t, a, a+6), 1.9)
def flag(f):
    t = f-A; u = back(ramp(t, 78, 86), 2.); return None if t < 78 else Matrix.Translation((0, 0, 8*(1-min(u, 1)))) @ Matrix.Rotation(math.radians(150), 4, 'Z') @ Matrix.Rotation(math.radians(14*(1-u)), 4, 'Y')
def ride(t):
    """Behind the arrow, smoothly."""
    c = LEN*clamp((t-W0-.2*E8)/(E8*NS)); q = ramp(t, 78, 97); b = at_d(c-8.6-4.4*smooth(q)); a = at_d(min(c+4.5, LEN)); return np.array([b[0], b[1], mix(4.6, 5.0, q)+5.8*sum(math.exp(-((c-k)/8.)**2) for k in (35., 55.5))]), np.array([a[0], a[1]-3.*q, mix(1.3, 4.6, smooth(q))]), at_d(c+.8)+np.array([0, 0, 1.])
def pose(t):
    pc = path_cam([(-3, (11.5, -.8, 6.2), (11.5, .9, 0.), 10., 30, 11.), (1, (11.3, -1.4, 7.4), (11.4, .9, 0.), 9., 30, 11.), (8, (3., -14., 46.), (2.4, 15., 0.), 3., 30, 8.), (18, (.5, -15., 52.), (1., 18., 0.), 0., 30, 8.), (28, (6.5, -17., 28.), (5.4, 19., 0.), 3., 29, 8.), (37, (11.4, -11., 7.), (11.4, 6., 1.), 0., 27, 9.)]); k = pc(min(t, 37)); u = smooth(ramp(t, 24, 40)); L, T, Fo = ride(max(t, 24.)); m = lambda a, b: tuple(np.array(a)*(1-u)+np.array(b)*u)
    return dict(loc=m(k['loc'], L), at=m(k['at'], T), roll=k['roll']*(1-u), lens=mix(k['lens'], 26, u), fstop=mix(k['fstop'], 10, u), focus=m(k['at'], Fo))
def light(): return room(az=152, el=52, at_=(0, 18, 0), leaves=26, pitch=(36., 36.), bar=1.7, shift=(4, 2), spread=34, seed=5, dist=130, power=6.0)
def build(F):
    FR = list(F); cam = begin(30); light(); cloth(); phone_(FR, (('s3', -99),)); chai_(FR, flag=flag); spectacles(); biscuits(); marigold(); map_(FR, fold, wall); arrow_(FR, lambda f: walk(f) if f-A > 23 else None, crease)
    area('sky', (0, -30, 70), (0, 16, 0), 50, 15000., '#EAF0FF'); Cam(cam, lambda f: pose(f-A), FR); return None, lambda f: dict(bloom=.06, vig=.14, contrast=1.08, sat=1.03)
