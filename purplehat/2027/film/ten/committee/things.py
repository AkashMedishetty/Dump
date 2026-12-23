"""The actors and their room. A microphone is a base, a gooseneck of steel rings that follows any curve, and a head with a ring of light. It acts only by bending: every joint is a spring that is pulled to a new pose, so it overshoots, whips and settles by itself.
The room: a long walnut table (its top is z = 0) between storm windows with blinds (-x), a blue wall with the whiteboard (+x), double doors (+y). 1 unit = 1 cm."""
from ten.kit import *
from room.r04_light import glass_mat
from ten.committee.edit import FLASH
import functools
WHO = ('Rao', 'Fatima', 'Menon', 'Kulkarni'); HOME = np.array([(-35., -34.), (35., -20.), (-35., 34.), (35., 46.)]); MID = np.array([0., 6.]); NL = 36.          # where they stand; the middle of the quarrel; length of a neck
TX, TY, WX, WY0, WY1, FLOOR, CEIL = 66., 235., 235., -430., 470., -75., 225.
FACE_ = [math.atan2(MID[1]-y, MID[0]-x) for x, y in HOME]
# ------------------------------------------------------------------ acting
# a pose: length, lean at a third / two thirds / the tip (degrees from upright, + = towards the middle of the table), compass at the foot and at the tip (0 = the middle)
IDLE = ((36, -8, 6, 52, 0, 0), (36, -10, 4, 58, 0, 0), (36, -6, 8, 60, 0, 0), (36, -9, 8, 55, 0, 0))
# (from frame, pose, how quick in Hz, damping: 1 = no overshoot)
PLAY = (
 [(0, (36, -4, 2, 28, 0, 0), 1., 1.), (74, (30, -30, 30, 70, 0, 0), 3., .8), (80, (39, 2, 0, 14, 0, 0), 4.2, .34), (89, (38, 10, 26, 84, 0, 0), 4., .4), (98, (38, -8, -4, 60, 0, 0), 2.6, .5), (104, (38, 12, 26, 86, 0, 0), 4., .4), (113, (37, 16, 34, 98, 0, 0), 4., .45), (121, (36, -14, -4, 66, 0, 0), 1.5, .6), (133, (35.5, -6, 6, 82, 0, 0), 1.2, .7), (150, (37, -8, 4, 62, 25, 30), 1.6, .7), (320, (36, 0, 10, 72, 10, 38), 1.3, .8), (396, (38, -30, -20, 40, 0, 40), 3.4, .5)],
 [(0, (36, -4, 2, 30, 0, 0), 1., 1.), (82, (36, -14, 6, 70, 20, 40), 2., .7), (146, (34, 12, 40, 92, 60, 175), 3., .8), (153, (39, -46, 8, 96, 0, 0), 3.6, .42), (165, (38, -58, -10, 78, 0, 0), 2.4, .5), (174, (40, -34, 26, 100, 0, 0), 4., .4), (184, (39, -50, 2, 92, 0, 0), 1.6, .7), (198, (40, -30, 14, 84, 8, 60), 1.5, .7), (222, (37, -20, 0, 70, -10, -30), 1.4, .8), (318, (36, -6, 12, 78, -20, -52), 1.3, .8), (396, (38, -34, -20, 40, 0, -40), 3.4, .5)],
 [(0, (36, -4, 2, 26, 0, 0), 1., 1.), (90, (36, -8, 4, 60, -20, -40), 2., .7), (162, (36, -18, 0, 66, -10, -25), 2.4, .6), (212, (36, -4, 4, 40, 0, 0), 1.6, .8), (230, (36, 6, 48, 112, 6, 14), .55, .95), (252, (37, 16, 88, 172, 10, 26), .42, .9), (292, (36, 20, 98, 184, 10, 30), .8, .5), (322, (36, 8, 50, 120, 0, 10), .6, .9), (380, (36, 0, 20, 80, 0, 20), .9, .9), (396, (38, -30, -20, 40, 0, 20), 3.4, .5)],
 [(0, (36, -4, 2, 32, 0, 0), 1., 1.), (90, (36, -8, 4, 60, 20, 30), 2., .7), (160, (36, -14, 0, 60, 20, 30), 2., .7), (300, (36, -5, 4, 66, 0, 0), 1.2, .9), (326, (37, -8, 6, 80, 30, 95), .55, .95), (344, (38, -10, 4, 90, 60, 176), .60, 1.), (366, (38, -18, -2, 92, 70, 180), 1.1, .8), (398, (39, -26, -8, 84, 70, 180), 2.5, .6)])
KICKS = {24: 40, 90: 210, 164: 150, 504: 0}          # a blow on the table goes through all of them (degrees a second at the tip)
AFTER = {                                            # after the quarrel: frame, pose. They come out of the knot into these
 0: ((640, (36, 0, 20, 80, 0, 0), 1.4, .7), (662, (32, -16, 30, 100, 10, 22), 1.2, .8), (672, (37, 12, 40, 104, 12, 22), 1.0, .7), (693, (32, -30, 10, 92, 10, 22), 2.2, .6), (708, (34, -14, 18, 96, 10, 22), 1.0, .8), (718, (36, 0, 20, 80, 0, 0), 1.6, .8)),
 1: ((640, (36, 0, 16, 78, 0, 0), 1.4, .7), (668, (35, -14, 20, 100, -20, -32), 1.2, .8), (694, (35, -34, 0, 92, -20, -32), 2.2, .6), (708, (35, -14, 16, 98, -20, -32), 1., .8), (722, (36, 0, 20, 80, 0, 0), 1.6, .8)),
 2: ((640, (35, -18, 4, 78, 0, 20), 1.4, .7), (660, (34, -30, -14, 74, 10, 50), 1.6, .8), (695, (33, -38, -18, 72, 10, 50), 2.2, .6), (708, (34, -30, -12, 78, 10, 50), 1., .8), (726, (36, 0, 20, 80, 0, 0), 1.6, .8)),
 3: ((640, (35, -16, 6, 80, 0, -20), 1.4, .7), (660, (34, -26, -6, 82, -20, -60), 1.6, .8), (696, (34, -34, -10, 80, -20, -60), 2.2, .6), (708, (34, -26, -4, 84, -20, -60), 1., .8), (730, (36, 0, 20, 80, 0, 0), 1.6, .8))}
BOW = (724, 729, 734, 739)
@functools.lru_cache(8)
def acted(i):
    """All frames of one actor: the springs, worked out once."""
    K = list(PLAY[i])+list(AFTER[i])+[(BOW[i], (35, 14, 56, 104, 0, 0), 1.5, .85), (BOW[i]+9, rest_pose(i), 1.35, .8)]; x = np.array(K[0][1], float); v = np.zeros(6); out = []; H = 12; lag = np.array([0, 0, 1.0, 2.0, 0, 1.6])
    def tgt(f, j): q = [k for k in K if k[0]+lag[j] <= f] or K[:1]; return q[-1]
    for f in range(0, 800):
        out.append(x.copy()); T = [tgt(f+.5, j) for j in range(6)]; to = np.array([t[1][j] for j, t in enumerate(T)]); w = 2*math.pi*np.array([t[2] for t in T])*np.array([1.2, 1.15, 1., .92, 1., .9]); z = np.array([t[3] for t in T])
        if f in KICKS: v += KICKS[f]*np.array([0, .4, -.7, 1.3, 0, 0])*(1 if i % 2 else -1)
        for _ in range(H): v += (w*w*(to-x)-2*z*w*v)/24/H; x = x+v/24/H
    return np.array(out)
S_ = np.linspace(0, 1, 121)
def bent(p, face, live=0.):
    """Pose -> directions along the neck (121, 3) and its length."""
    L_, a, b, c, z0, z1 = p; th = np.interp(S_, (0, .34, .67, 1), (0, a, b, c)); k = np.exp(-np.linspace(-2.2, 2.2, 31)**2); k /= k.sum(); th = np.convolve(np.r_[np.full(15, th[0]), th, np.full(15, th[-1])], k, 'valid'); th = np.radians(th+live*S_**1.5); u = S_*S_*(3-2*S_); az = face+np.radians(z0+(z1-z0)*u); return np.stack([np.sin(th)*np.cos(az), np.sin(th)*np.sin(az), np.cos(th)], 1), L_
@functools.lru_cache(8)
def rest_pose(i):
    """The pose in which the head lies on its own name card, found by trying."""
    from scipy.optimize import least_squares
    a = FACE_[i]; f = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-f[1], f[0], 0]); p = np.array([*laid(i)[0], 0]); z = 9.3 if i != 1 else 4.6; to = p-f*(2.4 if i != 1 else 6.5)+s*5.5+[0, 0, z]; dr = -s*.97+f*.05-np.array([0, 0, .12]); p0 = np.array([*HOME[i], 3.6]); ref = np.array([33, -12, 40, 100, -40, -90.])
    def err(x): d, L_ = bent(x, a); q = walk_(d, L_, p0); return np.r_[(q[-1]-to), (d[-1]-dr)*9, (x-ref)*np.array([.10, .012, .012, .012, .012, .012])]
    return tuple(least_squares(err, ref).x)
def walk_(d, L_, p0): q = (d[1:]+d[:-1])/2; return p0+np.vstack([[0, 0, 0], np.cumsum(q, 0)*L_/(len(d)-1)])
# ------------------------------------------------------------------ the knot
def drag(f): return smooth(ramp(f, 424, 462))*(1-smooth(ramp(f, 674, 700)))
def foot(i, f):
    """Where the base stands: in the quarrel they pull each other in."""
    e = drag(f); p = HOME[i]*(1-e)+(MID+(HOME[i]-MID)*.50)*e
    if 408 <= f < 504: a = .9*math.sin((f-408)*1.3+i*2.1)*ramp(f, 408, 416); p = p+np.array([a, .7*a*(-1)**i])
    return p
def knotted(f): return smooth(ramp(f, 428, 450))*(1-smooth(ramp(f, 652, 676)))
def coil_(i, f):
    """A neck wound round the three others above the middle of the table: (points)."""
    t = min(f, 504); e = smooth(ramp(t, 428, 486)); turns = mix(.55, 1.75, e)-1.3*smooth(ramp(f, 650, 674)); R0 = mix(13., 2.25, e)+5.*smooth(ramp(f, 650, 672)); sp = .11*(t-428)*(1-.0*e); p0 = np.array([*foot(i, f), 3.6]); a0 = math.atan2(p0[1]-MID[1], p0[0]-MID[0]); n = 160; u = np.linspace(0, 1, n)
    wob = (1-ramp(f, 500, 505))*ramp(f, 428, 436); cx = MID+wob*np.array([4.*math.sin(f*.55), 3.*math.cos(f*.47)]); r0 = np.hypot(*(p0[:2]-MID)); r = np.interp(u, (0, .10, .42, .80, 1.), (r0, r0*.92, R0*1.2, R0, R0+5.5)); k = np.exp(-np.linspace(-2, 2, 25)**2); k /= k.sum(); r = np.convolve(np.r_[np.full(12, r[0]), r, np.full(12, r[-1]+.6)], k, 'valid'); ang = a0+2*math.pi*turns*np.clip((u-.12)/.80, 0, 1)**1.1; z = p0[2]+np.interp(u, (0, .10, .42, .8, 1.), (0, 5.5, 13., 27., 31.+2.4*(i-1.5)))
    P = np.stack([cx[0]*np.minimum(u*3, 1)+MID[0]*(1-np.minimum(u*3, 1))+r*np.cos(ang), cx[1]*np.minimum(u*3, 1)+MID[1]*(1-np.minimum(u*3, 1))+r*np.sin(ang), z], 1); P[0] = p0
    return P
LOOK = ((-.35, .92, .12), (.30, .94, .05), (-.05, .95, -.25), (.12, .90, .38))          # where the heads turn to when the door flies open
LOOK2 = ((-.30, .72, -.55), (.34, .74, -.50), (-.05, .70, -.72), (.10, .85, -.36))         # and down to the tablet
def curve_of(i, f, rate=1.):
    """The whole neck at frame f (may lie between two frames): points (n, 3) in the room."""
    A_ = acted(i); g = min(max(f, 0), len(A_)-1.001); a = int(g); p = A_[a]*(1-(g-a))+A_[a+1]*(g-a); lv = (1.6*math.sin(f*.11+i*1.9)+.9*math.sin(f*.23+i))*(1-ramp(f, 500, 504)*(1-ramp(f, 652, 664))); p0 = np.array([*foot(i, f), 3.6])
    if 404 <= f < 452:                                                                       # lashing out before they are caught
        e = ramp(f, 406, 412)*(1-ramp(f, 440, 452)); q = f-408; p = p.copy(); w = math.sin(q*.52+i*1.7); w2 = math.sin(q*.52-1.1+i*1.7); p = p+e*np.array([4*abs(w), 34*w, 46*w2, 40*math.sin(q*.52-2.+i*1.7), 40*math.sin(q*.37+i), 75*math.sin(q*.44+i*2.2)])
    d, L_ = bent(p, FACE_[i], lv); k = knotted(f)
    if k <= 0: return walk_(d, L_, p0)
    P = coil_(i, f); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = S_*s[-1]; Q = np.stack([np.interp(u, s, P[:, j]) for j in range(3)], 1); e = np.gradient(Q, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; h = smooth(ramp(f, 503, 510))*(1-smooth(ramp(f, 650, 662)))
    if h: w = (h*np.clip((S_-.74)/.26, 0, 1)**1.2)[:, None]; e = e*(1-w)+np.array(LOOK[i])*w; e /= np.linalg.norm(e, axis=1)[:, None]
    h2 = smooth(ramp(f, 592, 604))*(1-smooth(ramp(f, 650, 662)))
    if h2: w = (h2*np.clip((S_-.70)/.30, 0, 1)**1.1)[:, None]; e = e*(1-w)+np.array(LOOK2[i])*w; e /= np.linalg.norm(e, axis=1)[:, None]
    d = d*(1-k)+e*k; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; return walk_(d, L_*(1-k)+s[-1]*k, p0)
# ------------------------------------------------------------------ steel rings
RING = (.33, .47, .545, .56, .545, .47)                                                      # one ring of the neck in profile
def frame_(P):
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; n = np.cross(T[0], (.3, .9, .1)); n /= np.linalg.norm(n); N = [n]
    for i in range(1, len(P)): n = n-T[i]*np.dot(n, T[i]); n = n/np.linalg.norm(n); N.append(n)
    N = np.array(N); return T, N, np.cross(T, N)
def rings(P, n=56, seg=18, k=1., prof=RING):
    """The neck as n steel rings on the curve P (always the same number: when it is stretched, they open up)."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = len(prof); u = np.linspace(0, s[-1], n*m+1); Q = np.stack([np.interp(u, s, P[:, j]) for j in range(3)], 1); _, N, B = frame_(Q); r = np.r_[np.tile(prof, n), prof[0]]*k; a = 2*math.pi*np.arange(seg)/seg
    return (Q[:, None]+r[:, None, None]*(np.cos(a)[None, :, None]*N[:, None]+np.sin(a)[None, :, None]*B[:, None])).reshape(-1, 3)
def quads(n, seg): return [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)]
FOAM = [(1.0, 3.7), (1.45, 3.74)]+[(1.98*math.cos(t)**.72, 6.3+(3.5 if t > 0 else 2.5)*math.sin(t)) for t in np.linspace(-1.28, math.pi/2-1e-4, 34)]          # the windscreen in profile
def mats():
    fo, k = fresh('c-foam', '#F2F5FC', rough=.95, spec=.12, sheen=.3, sheen_tint='#BFD2FF')
    if k: b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; q = noise(P, 5.5, 3, .7); K(bump(q, .8, .10), b.inputs['Normal']); K(mix_(rng(q, .35, .65, 0, 1, True), '#E6ECF8', '#FFFFFF'), b.inputs['Base Color'])
    return dict(foam=fo, white=coat('c-white', '#F4F6FB', .28, .05, spec=.5), steel=chrome('c-steel', '#DDE2EC', .13), dark=principled('c-dark', '#0B0F33', rough=.4), key=coat('c-key', '#1C55EE', .3, .05))
def microphone(i, FR, lit, where=None, base=None, vis=None):
    """Actor i for the frames FR. lit(f): how bright its ring of light is, 0..1."""
    m = mats(); where = where or (lambda f: curve_of(i, f)); base = base or (lambda f: foot(i, f)); g = empty('mic'); a = FACE_[i]
    rbox('foot', 12.5, 10, 2.5, .9, m['white'], 6, loc=(0, 0, 1.45), parent=g); rbox('sole', 12.1, 9.6, .4, .12, m['dark'], loc=(0, 0, .2), parent=g); lathe('collar', [(0, 2.5), (1.7, 2.5), (1.7, 2.9), (1.45, 3.15), (.95, 3.35), (.8, 4.3), (.55, 4.4)], m['steel'], 48, g); rbox('key', 2.3, 3.6, .5, .2, m['key'], 4, loc=(3.7, 0, 2.75), parent=g)
    e = glow('c-lit%d' % i, '#6FA0FF', FR, lambda f: .05+26.*lit(f)); lathe('lamp', [(1.95, 2.66), (1.95, 2.86), (2.2, 2.86), (2.2, 2.66)], e, 48, g).visible_diffuse = False
    bake(g, FR, [Matrix.Translation((*base(f), 0)) @ Matrix.Rotation(a, 4, 'Z') for f in FR])
    P = [where(f) for f in FR]; S = [rings(p) for p in P]; n = 56*len(RING)+1; o = mesh_obj('neck', S[0], quads(n, 18), m['steel'], True); len(FR) > 1 and shape_anim(o, FR, S)
    hd = empty('head'); M = []
    for p in P: t, nn, bb = frame_(p); T, N_, B_ = t[-1], nn[-1], bb[-1]; M.append(Matrix(((N_[0], B_[0], T[0], p[-1][0]), (N_[1], B_[1], T[1], p[-1][1]), (N_[2], B_[2], T[2], p[-1][2]), (0, 0, 0, 1))))
    bake(hd, FR, M); lathe('stem', [(.5, -.5), (.8, -.3), (.95, .3), (1.0, 2.4), (.9, 2.5)], m['steel'], 48, hd); r = lathe('ring', [(1.0, 2.45), (1.75, 2.5), (2.02, 2.72), (2.02, 3.18), (1.75, 3.4), (1.0, 3.45)], e, 56, hd); r.visible_diffuse = False
    lathe('cap', [(1.0, 3.4), (1.5, 3.42), (1.62, 3.6), (1.5, 3.8), (1.0, 3.8)], m['steel'], 48, hd); lathe('foam', FOAM, m['foam'], 56, hd); return dict(root=g, head=hd, tips=M)
# ------------------------------------------------------------------ on the table
def card_(name, loc, turn, FR=None, fall=None, h=7.6, w=17.):
    """A tent card with a name. fall(f): 0 standing .. 1 flat on its back."""
    g = empty('tent'); p = paper('c-card', '#FFFFFF', '#F3F4F8', rough=.7); ink = principled('c-ink', '#1B0850', rough=.6, spec=.2); a = math.radians(19); t = .09; y1, z1 = h*math.sin(a), h*math.cos(a)
    f_ = mesh_obj('card', [(-w/2, 0, 0), (w/2, 0, 0), (w/2, y1, z1), (-w/2, y1, z1), (w/2, 2*y1, 0), (-w/2, 2*y1, 0)], [(0, 1, 2, 3), (3, 2, 4, 5)], p, False, g); s = f_.modifiers.new('s', 'SOLIDIFY'); s.thickness = t; s.offset = -1
    sz = min(3.4/TYPE_K, 14.2/advance(name, 1., 'AnekLatin-ExpandedSemiBold')); text(name, sz, ink, (0, y1*.44-.03, z1*.44), (math.pi/2-a, 0, 0), 'AnekLatin-ExpandedSemiBold', parent=g); B = Matrix.Translation(loc) @ Matrix.Rotation(turn, 4, 'Z'); piv = Matrix.Translation((0, 2*y1, 0))
    if fall and FR: bake(g, FR, [B @ piv @ Matrix.Rotation(-math.radians(90-19+.0)*fall(f), 4, 'X') @ piv.inverted() for f in FR])
    else: g.matrix_basis = B
    return g
CARD = [None]*4; GLASS = [None]*4
def laid(i):
    """Card and glass of actor i: on the inner side, card to its right, glass to its left (seen from the middle)."""
    a = FACE_[i]; f = np.array([math.cos(a), math.sin(a)]); s = np.array([-f[1], f[0]]); return HOME[i]+f*8.-s*14.5, a+math.pi/2, HOME[i]+f*5.+s*12.
WL = 7.6                                                                                    # how high the water stands
def water_(FR, loc, hits, mat, i):
    """Water in a glass: after a blow on the table it jumps, a column with drops, then rings."""
    nr, sg = 14, 40; r = np.linspace(0, 1, nr); a = 2*math.pi*np.arange(sg)/sg; F_ = quads(nr, sg)+[tuple((nr-1)*sg+j for j in range(sg))[::-1]]
    def shape(f):
        z = np.full((nr, sg), WL)
        for h, k in hits:
            d = f-h
            if 0 < d < 60: jet = k*5.2*math.sin(math.pi*min(d/9., 1))*np.exp(-(r/.20)**2) if d < 9 else 0; z = z+(jet+k*.42*np.cos(r*11-d*1.15)*np.exp(-d/13.)*(1-.4*r))[:, None]+k*.5*math.exp(-d/10.)*math.sin(d*.9)*(r[:, None]*np.cos(a+i))
        R = r[:, None]*(2.72+.36*WL/11.); return np.vstack([np.stack([R*np.cos(a), R*np.sin(a), z], -1).reshape(-1, 3), np.stack([2.72*np.cos(a), 2.72*np.sin(a), np.full(sg, .95)], 1)])
    F_ = quads(nr, sg)+[((nr-1)*sg+j, (nr-1)*sg+(j+1) % sg, nr*sg+(j+1) % sg, nr*sg+j) for j in range(sg)]+[tuple(nr*sg+j for j in range(sg))[::-1]]; S = [shape(f) for f in FR]; o = mesh_obj('water', S[0], F_, mat, True); o.location = loc
    if np.abs(np.array(S)-S[0]).max() > 1e-4: shape_anim(o, FR, S)
    g = np.random.default_rng(5+i); dm = principled('c-drop', '#F2F7FF', rough=.03, trans=1., ior=1.33)
    for h, k in hits:
        if FR[-1] < h or FR[0] > h+34: continue
        for q in range(9):
            v = np.array([g.normal(0, 15), g.normal(0, 15), g.uniform(115, 190)])*math.sqrt(k); r_ = g.uniform(.16, .42); b = ball('drop', r_, dm, (0, 0, 0), 14); M = []; V_ = []
            for f in FR: t = max(0, (f-h-1.5)/24); z = WL+1+v[2]*t-490*t*t; M.append(Matrix.Translation((loc[0]+v[0]*t, loc[1]+v[1]*t, loc[2]+z))); V_.append(f > h+1.5 and z > (.3 if np.hypot(*v[:2])*t > 3.3 else WL))
            bake(b, FR, M, V_)
    return o
def clear(name, tint, body=0., rim=.5):
    """Glass or water without noise: see-through, with reflections that grow towards the rim, the same from both sides. body: how much of a pale colour of its own it has."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o, t, g, d, x1, x2, lw = (N('ShaderNode'+q) for q in ('OutputMaterial', 'BsdfTransparent', 'BsdfAnisotropic', 'BsdfDiffuse', 'MixShader', 'MixShader', 'LayerWeight')); p, a = N('ShaderNodeMath'), N('ShaderNodeMath'); lw.inputs[0].default_value = .5; p.operation = 'POWER'; p.inputs[1].default_value = 3.6; a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = rim; a.inputs[2].default_value = .045; K(lw.outputs['Facing'], p.inputs[0]); K(p.outputs[0], a.inputs[0])
    t.inputs[0].default_value = (*tint, 1); d.inputs[0].default_value = (.62, .82, 1., 1); g.inputs['Roughness'].default_value = .02; x1.inputs[0].default_value = body; K(t.outputs[0], x1.inputs[1]); K(d.outputs[0], x1.inputs[2]); K(a.outputs[0], x2.inputs[0]); K(x1.outputs[0], x2.inputs[1]); K(g.outputs[0], x2.inputs[2]); K(x2.outputs[0], o.inputs[0]); return m
BUMP = Vector((8.5, 44.6, 0))                                                                 # where the quarrel leaves one glass standing
def pushed(f): e = smooth(ramp(f, 432, 446)); d = max(f-598, 0); x, y = laid(2)[2]; return Vector((mix(x, BUMP.x, e), mix(y, BUMP.y, e)-1.7*(1-math.exp(-d/1.8)), 0))
def glasses(FR, hits=((90, 1.), (164, .45))):
    gl, wt = clear('c-glass', (.96, .98, 1.), 0., .75), clear('c-water', (.80, .92, 1.), .055, .8); L_ = []
    for i in range(4):
        x, y = laid(i)[2]; g = empty('tumbler', (x, y, 0)); lathe('glass', [(0, 0), (2.75, 0), (2.95, .2), (3.38, 11.3), (3.30, 11.42), (3.20, 11.3), (2.78, .95), (0, .85)], gl, 72, g); w = water_(FR, (x, y, 0), hits, wt, i); L_.append((g, w))
        if i == 2 and FR[-1] > 430: [bake(o, FR, [Matrix.Translation(pushed(f)) for f in FR]) for o in (g, w)]
    return L_
def cards(FR, skip=()):
    L_ = []
    for i in range(4):
        p, t, _ = laid(i); fall = (lambda f: min(1., ramp(f, 165.5, 171)**2+.10*math.exp(-max(f-171, 0)/2.5)*abs(math.sin((f-171)*1.2))*-(f > 171))) if i == 1 else None
        if i not in skip: L_.append(card_('Dr. '+WHO[i], (*p, .02), t, FR, fall if fall and FR[-1] > 160 else None))
    return L_
# ------------------------------------------------------------------ the room
def flash(f):
    """Lightning: a quick double pulse, soft enough not to strobe."""
    return sum(k*(math.exp(-(f-h)/2.6)+.0) if f >= h else 0. for h, k in FLASH if f-h < 24)
def sky_mat(FR, k=1.):
    m = bpy.data.materials.new('c-sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o, e, t, n, r, mp = (N('ShaderNode'+q) for q in ('OutputMaterial', 'Emission', 'TexCoord', 'TexNoise', 'ValToRGB', 'Mapping')); K(t.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1, .45, 1.); K(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = .006; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .58; K(n.outputs[0], r.inputs[0]); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .36, .66; r.color_ramp.elements[0].color = (*lin('#3E68B8'), 1); r.color_ramp.elements[1].color = (*lin('#D5E4FF'), 1); K(r.outputs[0], e.inputs[0]); K(e.outputs[0], o.inputs[0]); bake_value(nt, e.inputs[1].path_from_id('default_value'), FR, [k*(1.45+2.*flash(f)) for f in FR]); return m
def panes(b, mat, name, parent=None):
    V, F = [], []
    for x0, x1, y0, y1, z0, z1 in b: q = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F += [tuple(q+i for i in t) for t in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh_obj(name, V, F, mat, False, parent)
WIN = [(-400+i*122., -400+i*122.+104) for i in range(7)]; WZ = (-5., 178.)
def room(FR, blinds=-14., sun_=7., lamps=1., board=True, door=None, sky=1., warm=1., fill=1.):
    """Walls, windows with blinds, table, chairs, lamps. door(f): 0 shut .. 1 open. warm(f) or number: how strong the lamps are."""
    wm = warm if callable(warm) else (lambda f: warm); world('#6F9BFF', '#16307E', .5); wall = coat('c-wall', '#1F5BEA', .42, .02, spec=.3); trim = coat('c-trim', '#1648C8', .4, .03, spec=.35); wh = principled('c-ceil', '#E9EEF9', rough=.9); wn = walnut('c-walnut', '#7C4826', '#3A1D0C', axis=1, rough=.20, s=.8); wv = walnut('c-walnutv', '#7A4A2A', '#3B1F10', axis=2, rough=.36, s=.6)
    ca, k = fresh('c-carpet', '#0F2A8C', rough=.95, spec=.1)
    if k: b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; q = noise(N('ShaderNodeTexCoord').outputs['Object'], .9, 4, .7); K(mix_(rng(q, .3, .7, 0, 1, True), '#0B1F6E', '#1637AC'), b.inputs['Base Color'])
    pl = lambda n, P, m: mesh_obj(n, P, [(0, 1, 2, 3)], m, False)
    pl('floor', [(-WX, WY0, FLOOR), (WX, WY0, FLOOR), (WX, WY1, FLOOR), (-WX, WY1, FLOOR)], ca); pl('ceiling', [(-WX, WY0, CEIL), (-WX, WY1, CEIL), (WX, WY1, CEIL), (WX, WY0, CEIL)], wh); pl('wall', [(WX, WY0, FLOOR), (WX, WY0, CEIL), (WX, WY1, CEIL), (WX, WY1, FLOOR)], wall); pl('end', [(-WX, WY0, FLOOR), (-WX, WY0, CEIL), (WX, WY0, CEIL), (WX, WY0, FLOOR)], wall)
    panes([(WX-3, WX, y, y+1.2, FLOOR, 56. if -116 < y < 96 else CEIL) for y in np.arange(WY0+60, WY1, 122.)]+[(WX-4, WX, WY0, WY1, FLOOR, FLOOR+14), (WX-3, WX, WY0, WY1, 8., 10.5)]+[(x, x+1.2, WY0, WY0+3, FLOOR, CEIL) for x in (-117, 0, 117)], trim, 'battens'); panes([(-150, 150, WY0, WY0+6, -30, 170)], wv, 'panel')
    for sd in (-1, 1): em = glow('c-sconce%d' % sd, '#FFC27A', FR, lambda f: 7.*wm(f)); q = panes([(sd*185-3, sd*185+3, WY0+8, WY0+14, 60, 118)], em, 'sconce'); q.visible_diffuse = False
    # the window side: piers, sill, frames, sky, blinds
    b = [(-WX-14, -WX, WY0, WIN[0][0], *WZ)]+[(-WX-14, -WX, WIN[i][1], WIN[i+1][0] if i+1 < len(WIN) else WY1, *WZ) for i in range(len(WIN))]+[(-WX-14, -WX, WY0, WY1, FLOOR, WZ[0]), (-WX-14, -WX, WY0, WY1, WZ[1], CEIL)]; panes(b, wall, 'piers'); fr = coat('c-frame', '#F2F5FB', .35, .04); panes([q for y0, y1 in WIN for q in ((-WX-10, -WX-6, y0, y0+3, *WZ), (-WX-10, -WX-6, y1-3, y1, *WZ), (-WX-10, -WX-6, (y0+y1)/2-1.5, (y0+y1)/2+1.5, *WZ), (-WX-10, -WX-6, y0, y1, 118, 121))]+[(-WX-14, -WX+7, WY0, WY1, WZ[0]-3, WZ[0])], fr, 'frames')
    s = pl('sky', [(-WX-420, -1600, -500), (-WX-420, 1600, -500), (-WX-420, 1600, 900), (-WX-420, -1600, 900)], sky_mat(FR, sky)); s.visible_shadow = False
    V, F_ = [], []; tl = math.radians(blinds)
    for y0, y1 in WIN:
        for z in np.arange(WZ[0]+3, WZ[1]-2, 5.4): c, sn = 2.55*math.cos(tl), 2.55*math.sin(tl); q = len(V); V += [(-WX+2.6-c, y0-2, z+sn), (-WX+2.6-c, y1+2, z+sn), (-WX+2.6, y1+2, z+.35), (-WX+2.6, y0-2, z+.35), (-WX+2.6+c, y1+2, z-sn), (-WX+2.6+c, y0-2, z-sn)]; F_ += [(q, q+1, q+2, q+3), (q+3, q+2, q+4, q+5)]
    bl = principled('c-slat', '#EEF3FF', rough=.45, spec=.4); mesh_obj('blinds', V, F_, bl, True); panes([(-WX, -WX+6, y0-3, y1+3, WZ[1]-5, WZ[1]+1) for y0, y1 in WIN], fr, 'rail')
    # the end with the double door
    dm = coat('c-door', '#1A4FE0', .34, .05, spec=.4); DW, DH = 78., 215.+FLOOR; op = door or (lambda f: 0.); pl('jambl', [(-WX, WY1, FLOOR), (-WX, WY1, CEIL), (-DW, WY1, CEIL), (-DW, WY1, FLOOR)], wall); pl('jambr', [(DW, WY1, FLOOR), (DW, WY1, CEIL), (WX, WY1, CEIL), (WX, WY1, FLOOR)], wall); pl('lintel', [(-DW, WY1, DH), (-DW, WY1, CEIL), (DW, WY1, CEIL), (DW, WY1, DH)], wall); panes([(-DW-5, -DW, WY1-3, WY1+8, FLOOR, DH), (DW, DW+5, WY1-3, WY1+8, FLOOR, DH), (-DW-5, DW+5, WY1-3, WY1+8, DH, DH+5)], fr, 'case')
    for sd in (-1, 1): g = empty('leaf'); zc = (FLOOR+DH)/2; rbox('door', DW-.6, 5, DH-FLOOR-1, .8, dm, loc=(-sd*(DW/2), 0, zc), parent=g); [rbox('panel', DW-24, 1.6, h, .7, dm, loc=(-sd*DW/2, -2.8, z), parent=g) for h, z in ((72, FLOOR+50), (92, DH-62))]; tube('bar', [(-sd*(DW-9), -7, 8), (-sd*(DW-9), -7, 42)], 1.2, brass(), 20, 6, g); bake(g, FR, [Matrix.Translation((sd*DW, WY1, 0)) @ Matrix.Rotation(math.radians(sd*100*op(f)), 4, 'Z') for f in FR])
    # table, chairs, lamps
    tp = np.array(rounded(TX*2, TY*2, 34., 16)); tp[:, 1] -= TY; slab(tp, -4.2, 0., .45, wn, 'table'); panes([(-22, 22, y-34, y+34, FLOOR, -4.2) for y in (-140, 140)], trim, 'legs')
    le = principled('c-leather', '#1438B4', rough=.42, spec=.45, coat=.25, coat_rough=.3); ch = chrome('c-steel', '#DDE2EC', .13)
    for sd in (-1, 1):
        for y in (-170, -100, *(sorted(h[1] for h in HOME if h[0]*sd > 0)), 112, 178):
            g = empty('chair', (sd*(TX+44), y, 0)); g.rotation_euler = (0, 0, 0); q = rbox('back', 7, 47, 46, 3.4, le, 6, loc=(sd*12, 0, -9), parent=g); q.rotation_euler = (0, sd*math.radians(9), 0); rbox('seat', 48, 48, 9, 3.6, le, 6, loc=(-sd*10, 0, -32), parent=g); tube('post', [(0, 0, -36), (0, 0, FLOOR+6)], 2.2, ch, 20, 4, g); [tube('arm', [(sd*10, w*26, -14), (-sd*22, w*26, -13), (-sd*24, w*26, -31)], 1.1, ch, 16, 4, g) for w in (-1, 1)]
    if lamps:
        sh = coat('c-shade', '#F4F6FB', .3, .05); go = brass('c-brass', '#E3B25C', .2); LZ = 104.
        for j, y in enumerate((-150, -50, 50, 150)):
            g = empty('lamp', (0, y, LZ)); turned_('shade', [(2.6, 13.2), (3.4, 13.2)]+[(20*math.sin(t)**.92, 13*math.cos(t)**.85) for t in np.linspace(.22, math.pi/2, 22)]+[(19.6, 0)]+[(19.5*math.sin(t)**.92, 12.5*math.cos(t)**.85) for t in np.linspace(math.pi/2, .22, 22)[1:]], sh, 96, g); turned_('inner', [(19.3*math.sin(t)**.92, 12.3*math.cos(t)**.85) for t in np.linspace(.2, math.pi/2-.01, 22)], go, 96, g); em = glow('c-bulb%d' % j, '#FFC98A', FR, lambda f: 16.*wm(f)); o = ball('bulb', 4.2, em, (0, 0, 4.6), 32, g); o.visible_diffuse = False; tube('flex', [(0, 0, 13), (0, 0, CEIL-LZ)], .35, principled('c-dark', '#0B0F33', rough=.4), 10, 2, g)
            a = area('warm', (0, y, LZ-1.), (0, y, 0), 30, 1., '#FFC890', None, 130); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [lamps*5.2e4*wm(f) for f in FR])
    # storm light
    d = Vector((1., .34, -.52)).normalized(); s = sun('storm', d, sun_, '#BAD2FF', .35); s['dir'] = tuple(d); bake_value(s.data, 'energy', FR, [sun_+4.*flash(f) for f in FR]); bo = sun('bolt', (1., .16, -.015), 1., '#D9E6FF', .25); bake_value(bo.data, 'energy', FR, [1.1+6.*flash(f) for f in FR])
    fl_ = fill if callable(fill) else (lambda f: fill)
    for nm, loc, to, sx, sy, p, c in (('bay', (-WX+16, 10, 90), (60, 10, 10), 700, 170, 8.0e5, '#9DBCFF'), ('soft', (30, 0, CEIL-6), (30, 0, 0), 380, 640, 3.4e5, '#C6D8FF')):
        a = area(nm, loc, to, sx, 1., c, sy); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [p*(fl_(f)+.45*flash(f)) for f in FR])
        if nm == 'bay': a.rotation_mode = 'XYZ'; a.rotation_euler = (0, math.radians(-76), 0); a.data.size, a.data.size_y = 170, 700
    if board: whiteboard(FR)
    return s
# ------------------------------------------------------------------ the whiteboard on the blue wall
BY, BZ0, BZ1, BWD = -10., 62., 208., 210.                                                    # its middle, lower and upper edge, width
AGAIN = 912                                                                                  # the end of the film is the time before its first frame
def back_(f): return f-AGAIN if f > 700 else f
INK_ = (((-44, 21), (-45, 5), (-45.5, -9), (-44, -10.5), (-36, -10), (-30, -9)), ((-26, 20), (-27, 4), (-25, -6), (-20, -9.5), (-15, -6), (-13.5, 4), (-13, 21)), ((-8.5, -9), (-8, 6), (-7.5, 20.5)), ((-7.5, 20.5), (-2, 6), (4.5, -8.5)), ((4.5, -8.5), (5, 7), (5.5, 21.5)),
        ((22, 15.5), (18.5, 20.5), (13, 18), (10.5, 8), (11, -2), (14.5, -8), (19, -8), (22.5, -4)), ((27, 21.5), (26.5, 6), (26.8, -8.5)), ((39, 22), (39.5, 6), (39.3, -8)), ((27, 6.5), (33, 7), (39.4, 7.5)), ((46.5, 14), (48, 20.5), (54, 23), (59, 19), (58.5, 13), (53.5, 8), (52.3, 3), (52.3, -1.5)), ((52.0, -8.2), (52.6, -8.0), (52.3, -8.6)))
UNDER = (((-47, -19), (-20, -17.5), (15, -17), (58, -14.5)), ((-42, -27), (-12, -25.4), (20, -25), (55, -22.4)))
LX_, LZ_, LS = -4.5, 138., .86                                                              # where the word stands on the board, and its size
def marker():
    """A board marker lying along x, its middle at the origin."""
    g = empty('marker'); w = coat('c-white', '#F4F6FB', .28, .05, spec=.5); b = coat('c-key', '#1C55EE', .3, .05); turned_('body', [(0, -6.2), (.75, -6.2), (.86, -6.05), (.86, 2.4), (.8, 2.5)], w, 40, g, axis='x'); turned_('band', [(.87, -3.6), (.875, -3.6), (.875, .8), (.87, .8)], b, 40, g, axis='x'); turned_('grip', [(.8, 2.4), (.62, 2.7), (.62, 4.2), (.5, 4.3)], w, 32, g, axis='x'); turned_('nib', [(.42, 4.2), (.42, 4.9), (.2, 5.4), (0, 5.45)], principled('c-nib', '#123FC8', rough=.9), 24, g, axis='x'); turned_('end', [(.8, -6.21), (.8, -6.5), (0, -6.5)], b, 40, g, axis='x'); rbox('print', 2.2, .05, .5, .02, b, loc=(-1.4, -.87, 0), parent=g); return g
WRITE = (-17, -8)                                                                            # the second line under the word, at the end of the film
def whiteboard(FR):
    area('boardlight', (WX-90, BY, 214), (WX, BY, 128), 170, 1.5e5, '#EAF1FF', 14).visible_glossy = False
    g = empty('board', (WX-2.2, BY, 0)); g.rotation_euler = (0, 0, -math.pi/2); sf = principled('c-board', '#FBFCFF', rough=.16, spec=.5, coat=.4, coat_rough=.08); al = alu('c-alu', '#D5DAE4', .26, 0); zc, h = (BZ0+BZ1)/2, BZ1-BZ0
    rbox('face', BWD, 1.6, h, .3, sf, loc=(0, 0, zc), parent=g); [rbox('rim', *q, .5, al, loc=p, parent=g) for q, p in (((BWD+5, 3.2, 2.6), (0, 0, BZ1+.8)), ((BWD+5, 3.2, 2.6), (0, 0, BZ0-.8)), ((2.6, 3.2, h+4), (-BWD/2-1.2, 0, zc)), ((2.6, 3.2, h+4), (BWD/2+1.2, 0, zc)))]
    rbox('tray', 130, 8.5, .8, .35, al, loc=(0, -5., BZ0-1.2), parent=g); rbox('lip', 130, .7, 2.0, .3, al, loc=(0, -9.2, BZ0-.5), parent=g); er = rbox('eraser', 13, 5.2, 3.6, .8, coat('c-key', '#1C55EE', .3, .05), loc=(-41, -4.6, BZ0+1.1), parent=g); er.rotation_euler = (0, 0, .12)
    ink = principled('c-marker', '#1443DC', rough=.38, spec=.4); y0 = -.83; put_ = lambda Q: np.array([(LX_+x*LS, y0, LZ_+z*LS) for x, z in Q])
    r_ = lambda k: (lambda u: 1.05+.22*np.sin(np.asarray(u)*.21+k)+.10*np.sin(np.asarray(u)*.9+k*2))
    L_ = [Line('ink%d' % k, bez(*put_(Q), n=14) if len(Q) > 2 else put_(Q), r_(k), ink, FR, lambda f: 1e4, lambda f: -1., flat=.05, seg=8, step=.45, up=(0, -1, 0), parent=g) for k, Q in enumerate(INK_+UNDER[:1])]
    P2 = bez(*put_(UNDER[1]), n=30); G_ = lambda f: back_(f); un = Line('ink-u2', P2, r_(20), ink, FR, lambda f: 1e4 if G_(f) >= WRITE[1] else .05+len2*smooth(ramp(G_(f), *WRITE)), lambda f: -1., flat=.05, seg=8, step=.45, up=(0, -1, 0), parent=g) if (len2 := float(np.linalg.norm(np.diff(P2, axis=0), axis=1).sum())) else None
    if any(G_(f) < WRITE[0] for f in FR): bake_vis(un.o, FR, [G_(f) >= WRITE[0] for f in FR])
    # the marker writes by itself, drops into the tray and rolls
    m = marker(); m.parent = g; M = []; tilt = Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Rotation(math.radians(0), 4, 'X'); nib = Vector((5.45, 0, 0))
    def hold(t): p = un.at(len2*smooth(ramp(t, *WRITE))); return Matrix.Translation(Vector(p)+Vector((0, -.1, 0))) @ Matrix.Rotation(math.radians(38+4*math.sin(t*1.7)), 4, 'Y') @ Matrix.Rotation(math.radians(48), 4, 'Z') @ Matrix.Translation(-nib)
    H1 = hold(WRITE[1]); tray = BZ0+.06
    for f in FR:
        t = G_(f)
        if t < WRITE[1]: M.append(hold(t)); continue
        u = t-WRITE[1]; l0, q0, _ = H1.decompose(); T_ = 7.; roll_ = 30.*(1-math.exp(-max(u-T_, 0)/26.)); x = mix(l0.x, 34., min(u/T_, 1))-roll_*1.5; y = mix(l0.y, -5.2, smooth(min(u/T_, 1)))
        z = tray+.87+max(0, (l0.z-tray-.87)*(1-(u/T_)**2)) if u < T_ else tray+.87+2.2*abs(math.sin((u-T_)*.62))*math.exp(-(u-T_)/3.); q1 = Quaternion((0, 0, 1), .10*math.exp(-max(u-T_, 0)/10.)*math.cos(u*.8)+math.radians(90*0)) @ Quaternion((1, 0, 0), roll_*1.15); M.append(Matrix.LocRotScale(Vector((x, y, z)), q0.slerp(q1, smooth(min(u/T_, 1))), Vector((1, 1, 1))))
    bake(m, FR, M); return g
def LIT(i, f):
    """Whose ring is on: who speaks. In the quarrel all of them."""
    a, b = ((80, 146), (152, 218), (226, 312), (330, 408))[i]; v = ramp(f, a, a+1.5)*(1-ramp(f, b, b+4)); v = max(v, ramp(f, 404+2*i, 406+2*i)*(1-ramp(f, 744+5*i, 746+5*i))); return max(.02, v)
HITW = ((90, 1.), (164, .45), (432, .5), (456, .6), (480, .6), (598, .35))                            # blows that the water feels
def stand_(FR, lit=LIT, glass=True, hits=HITW): cards(FR); glass and glasses(FR, hits); return [microphone(i, FR, (lambda f, i=i: lit(i, f))) for i in range(4)]
# ------------------------------------------------------------------ the lens
def shots(K):
    """Camera keys (time, loc, at, roll, lens, f-stop, focus, ease): every piece has its own ease, so a crash zoom starts and stops hard. ease None: slow and even."""
    lin_ = lambda t: t
    def fn(t):
        if t <= K[0][0]: a = b = K[0]; e = 0.
        elif t >= K[-1][0]: a = b = K[-1]; e = 0.
        else:
            j = next(j for j in range(1, len(K)) if t < K[j][0]); a, b = K[j-1], K[j]; e = (b[7] or lin_)((t-a[0])/(b[0]-a[0]))
        v = [np.asarray(a[k], float)*(1-e)+np.asarray(b[k], float)*e for k in range(1, 7)]; v[3] = 1/((1-e)/float(a[4])+e/float(b[4])); return dict(loc=tuple(v[0]), at=tuple(v[1]), roll=float(v[2]), lens=float(v[3]), fstop=float(v[4]), focus=tuple(v[5]))
    return fn
crash = lambda t: back(t, .9)
def por(i, turn, D, z, H, zc=10., side=0., out=0.):
    """A portrait of actor i: (loc, at, lens). turn: from how far beside the middle of the table (degrees), D: how far away, z: height of the lens, H: height of the picture there in cm, zc: what is in its middle."""
    a = FACE_[i]+math.radians(turn); c, s = math.cos(a), math.sin(a); x, y = HOME[i]; r_ = np.array([-s, c])*side; l = (x+c*D+r_[0], y+s*D+r_[1], z); return l, (x+r_[0], y+r_[1], zc), D*36./H
