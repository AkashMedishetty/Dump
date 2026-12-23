"""0-78: a fingertip, only its shadow, types h, i, send. Every key comes down like a heavy machine: the table jumps, the tea rings."""
from ten.hi.things import *
A = START['h01_hi']; BOUNCES = (4, 2); KEYS = ((H, 'h'), (I, 'i'), (SEND, '>'))
def press(c, f):
    f = f % END; p = 0.
    for t, k in KEYS:
        if k == c: p = max(p, ramp(f, t-1.4, t)*(1-back(ramp(f, t+3, t+8), 1.4)))
    return p
def where(c): return (*SENDP, 1.13) if c == '>' else (*keypos(c), 1.13)
def tip(f):
    """The fingertip: rests above, strikes, lifts, wanders on. At 0 and at 676 it is in the same place."""
    f = f if f < 300 else f-END; rest = np.array([.3, -5.5, 2.3]); K = [(-24, rest+[-1, -4, 3]), (0, rest), (H-3, np.array(where('h'))+[.3, -.3, 2.4]), (H, where('h')), (H+2.5, where('h')), (H+5, np.array(where('i'))+[0, -.2, 1.8]), (I-1.2, np.array(where('i'))+[0, 0, 1.6]), (I, where('i')), (I+3, where('i')), (I+11, (3.4, -4.6, 3.4)), (SEND-5, np.array(where('>'))+[.2, -.2, 3.2]), (SEND, where('>')), (SEND+4, where('>')), (SEND+14, (6.5, -7, 7.)), (SEND+24, (16, -20, 16))]
    return Vector(tuple(spline(f, [(t, np.array(p, float)) for t, p in K]))-np.array([0, 0, .19*max(press(k, f) for _, k in KEYS)]))
def rings(f, R):
    z = 0*R
    for t, k in KEYS:
        d = f-t
        if d > 0: a = (.10 if k != '>' else .16)*math.exp(-d/9.); z = z+a*np.cos(R*5.2-d*1.25)*np.exp(-R*.18)*min(1, d/2)
    return z
def pose(t):
    pc = path_cam([(-3, (2.6, -13.6, 12.4), (-.1, -3.6, .9), 3., 43, 11., (-.6, -3.4, 1.)), (4, (2.6, -13.5, 12.), (-.1, -3.6, .9), 3., 43, 11., (-.6, -3.4, 1.)), (24, (3.9, -12.6, 9.6), (-.3, -2.9, .9), 4., 40, 11., (-.4, -3.0, 1.)), (44, (6.6, -11.6, 7.0), (-1.0, -1.9, 1.1), 6., 35, 11., (1.6, -3.0, 1.)), (56, (6.9, -11.2, 6.8), (-.9, -1.4, 1.2), 6., 35, 11., (1.6, -2.7, 1.)), (68, (9., -5., 9.), (0, 2., .8), 5., 32, 9., (1, 1, 1.)), (81, (10.5, 9., 8.), (0, 7., .9), 0., 28, 8., (0, 7, 1.))]); return pc(t)
def light(): return room(az=128, el=39, at_=(0, 5, 0), leaves=26, pitch=(27., 30.), bar=1.4, shift=(2, 4), spread=30, seed=9)
def build(F):
    FR = list(F); cam = begin(40); light(); cloth(); phone_(FR, (('s0', -99), ('s1', H), ('s2', I), ('s3', SEND+2)), press); chai_(FR, rings); spectacles(); biscuits(); marigold(); finger(FR, tip, bool(os.environ.get("SEEN")))
    area('sky', (-20, -30, 60), (0, 0, 0), 50, 9000., '#EAF0FF'); Cam(cam, pose, FR); return None, lambda f: dict(bloom=.06, vig=.14, contrast=1.08, sat=1.03)
