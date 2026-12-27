"""Where the lens is over the flat, as plain numbers: Blender (n08...) and fx.py must agree to the pixel."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from ten.nextroom.lights import LENS8, D8, RO, ramp, smooth
ZC, FIRE, ROTI_Z, MA = 86., (0., 296.), 4.9, (35., 293.)                                  # the counter, the burner, how high the roti's rim is, Ma's telephone
def path(K): x, y = zip(*K); p = PchipInterpolator(x, y, axis=0, extrapolate=True); return lambda t: p(float(np.clip(t, x[0], x[-1])))
_away = path(((-3, D8-.5), (0, D8), (14, D8+1.5), (28, 59.5), (38, 68.), (54, 118.), (66, 146.), (72, 150.), (78, 151.)))
def away(t): return float(_away(t))                                                       # above the stone
def aside(t): u = smooth(ramp(t, 38, 70)); return FIRE[0]+u*(MA[0]-FIRE[0]-6.), FIRE[1]+u*(MA[1]-FIRE[1])
def spot(t, x, y, z, w, h):
    """A point of the room in the picture of shot 08: pixels, and pixels for one cm at that height. Up in the picture is -x, right is +y."""
    f = LENS8/36*h; D = away(t); cx, cy = aside(t); k = f/(D-z); return w/2+(y-cy)*k, h/2+(x-cx)*k, k
# ------------------------------------------------------------------ shot 01: in bed. The telephone leans on the blanket; its button swallows the room
LIE = 57.                                                                                # how high it lies then
YOU, FACE, LEAN = (30., -206.9), np.array([.616, -.788]), 27.                              # your telephone on the plan, where it looks, how far it leans back
PH = dict(z=50.6, h=15.46, w=7.32, t=.82, px=1080/6.98)
def yours():
    """Your telephone as a matrix: x to its right, y to its top, z out of the glass; the origin in its middle, on its back."""
    a = np.radians(LEAN); n = np.r_[FACE*np.cos(a), np.sin(a)]; up = np.r_[-FACE*np.sin(a), np.cos(a)]; x = np.cross(up, n); c = np.r_[YOU, PH['z']]+up*PH['h']/2; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, up, n, c-n*PH['t']; return M
def lying():
    """Your telephone later, when it has been put down on the blanket, its face up."""
    a = np.radians(-14); M = np.eye(4); M[:2, 0], M[:2, 1], M[:3, 3] = (np.cos(a), np.sin(a)), (-np.sin(a), np.cos(a)), (YOU[0], YOU[1], LIE); return M
def on_glass(px, py):
    """A pixel of the telephone's picture (1080 x 2340) as a point of the room."""
    return (yours()@np.array([(px-540)/PH['px'], (1170-py)/PH['px'], PH['t'], 1.]))[:3]
BUTTON = (966, 1446); BTN = on_glass(*BUTTON); FULL = on_glass(540, 1372)             # the Send button; what the first picture looks at: its frame is filled by the telephone's glass
_c1 = path(((-3, (11.45, 0., 0., 34.)), (0, (11.45, 0., 0., 34.)), (15, (11.9, .1, .1, 34.)), (24, (23.5, 2.2, 4.0, 29.5)), (33, (34., 4.0, 9.0, 26.)), (54, (38.5, 5.0, 10.0, 25.))))
def bed(t):
    """Where the lens is in shot 01: distance, height above the point it looks at, where it looks, mm. First nothing but the glass, as if it were the telephone in your own hand; then the room."""
    d, up, side, lens = (float(v) for v in _c1(t)); u = smooth(ramp(t, 13, 33)); a = np.radians(LEAN)*(1-.25*u); n = np.r_[FACE*np.cos(a), np.sin(a)]; at = FULL*(1-u)+(on_glass(540, 1180)+np.array([-3., 6., 5.5]))*u; return at+n*d+np.array([side*.5, side*.3, up*.6]), at, lens
def look(loc, at, up=(0, 0, 1.)): b = np.asarray(loc)-np.asarray(at); b = b/np.linalg.norm(b); r = np.cross(up, b); r /= np.linalg.norm(r); return np.stack([r, np.cross(b, r), b])
def seen_from(loc, at, lens, P, w, h, up=(0, 0, 1.)): q = look(loc, at, up)@(np.asarray(P, float)-loc); f = lens/36*h; return w/2+f*q[0]/-q[2], h/2-f*q[1]/-q[2]
def button(t, w, h): l, a, m = bed(t); return seen_from(l, a, m, BTN, w, h)
# ------------------------------------------------------------------ shot 11: straight up
NEAR = 27.                                                                                 # so near above Ma's telephone that her letters fill the picture
_up11 = path(((-3, NEAR), (0, NEAR), (5, 28.5), (12, 62.), (22, 205.), (34, 480.), (46, 680.), (60, 738.), (64, 741.)))
def rise(t):
    """Height above the counter, the middle of the picture on the plan, what is up in the picture, mm."""
    D = float(_up11(t)); u = smooth(ramp(t, 13, 52)); a = np.radians(180-90*smooth(ramp(t, 9, 44))); return D, (MA[0]+(0.-MA[0])*u, MA[1]+(6.-MA[1])*u), (np.cos(a), np.sin(a), 0.), 50.+(38.-50.)*smooth(ramp(t, 8, 50))
def plan(t, P, w, h):
    """A point of the room in the picture of shot 11."""
    D, c, up, lens = rise(t); u = np.array(up); r = np.cross((0, 0, -1.), u); q = np.asarray(P, float)-np.array([c[0], c[1], ZC+D]); f = lens/36*h; return w/2+f*(q@r)/-q[2], h/2-f*(q@u)/-q[2]

# ------------------------------------------------------------------ shots 09 and 10: down to Ma's telephone, and the wait over it. t: frames since 528
_d9 = path(((-3, 150.5), (0, 150.), (8, 149.), (12, 138.), (24, 47.), (34, 34.), (48, 31.5), (120, NEAR), (124, NEAR)))
def reading_(t):
    """Height above the counter and the middle of the picture on the plan, from the end of shot 08 to the start of shot 11."""
    u = smooth(ramp(t, 8, 27)); x0, y0 = aside(72); return float(_d9(t)), (x0+(MA[0]-x0)*u, y0+(MA[1]-y0)*u)
# ------------------------------------------------------------------ shots 12 and 13: from the bed to the door, at eye height, one step a beat. t: frames since 708
_w12 = path(((-3, (-4., -236., 118., 0.)), (0, (-6., -232., 122., 0.)), (12, (-34., -196., 149., .12)), (24, (-62., -158., 152., .34)), (36, (-82., -124., 152., .62)), (48, (-94., -96., 151., .85)), (60, (-99., -78., 150., 1.)), (72, (-100., -66., 149., 1.)), (84, (-98., -24., 146., 1.)), (96, (-85., 40., 141., 1.)), (108, (-62., 100., 136., 1.)), (120, (-46., 136., 133., 1.))))
def walk(t):
    """Eyes, what they look at. First down at the line of light, then up to the door."""
    x, y, z, u = (float(v) for v in _w12(t)); step = np.pi*t/12; v = smooth(ramp(t, 64, 94)); k = ramp(t, 4, 12)*(1-ramp(t, 58, 70)); return np.array([x+1.6*np.sin(step)*k, y, z-2.6*np.abs(np.sin(step))*k]), np.array([-100.+22.*(1-u), -6., 34.+(104.-34.)*u])*(1-v)+np.array([4., 296., 106.])*v, 24.+5.*smooth(ramp(t, 78, 112))
def swing(t):
    """How far the door is open, in degrees; t: frames since 708."""
    return 104.*smooth(ramp(t, 63, 92))-3.5*np.sin(ramp(t, 92, 116)*np.pi*2)*(1-ramp(t, 92, 116))
