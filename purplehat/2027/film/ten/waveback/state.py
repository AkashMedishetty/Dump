"""What every disc does, worked out once for the whole film (numpy only; sound.py counts the same clicks).
The wall is unrolled: u runs along it (0 in the middle of our view, the corner begins at UA), z upwards, in cm. The wish of the wall is a picture for every frame; a disc turns when its wish changes, each a little late and at a speed of its own, hits its stop and rings."""
import os, math, json, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); END = 504; PITCH = 7.5; RD = 3.55; ROW = PITCH*.866; U0, UA, RC, UB = -390., 690., 130., 560.; UC = UA+RC*math.pi/2; ZT = 780.; CACHE = '/opt/phe/cache/waveback12.npz'
clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ramp = lambda t, a, b: clamp((t-a)/(b-a)); sm = lambda u: (lambda q: q*q*(3-2*q))(clamp(u)); out3 = lambda u: 1-(1-clamp(u))**3; in2 = lambda u: clamp(u)**2
def back(u, s=1.7): u = clamp(u)-1; return u*u*((s+1)*u+s)+1
def places():
    """Middle of every disc on the unrolled wall, hexagonal."""
    P = []; nr = int((ZT-14)/ROW)
    for r in range(nr): u = np.arange(U0+(PITCH/2 if r % 2 else 0), UC+UB, PITCH); P.append(np.c_[u, np.full(len(u), 12+r*ROW)])
    return np.vstack(P)
# ------------------------------------------------------------------ the hand: the mesh of room/hand.npz seen flat, with fingers that fold
_q = np.load(H+'/../../room/hand.npz'); HV, HF = _q['open'].astype(float), _q['faces'].astype(int)
FB = np.array([(-3.2, 1.6), (-1.55, 5.3), (.9, 5.5), (3.05, 4.6), (4.45, 3.5)]); FT = np.array([(-7.7, 4.2), (-1.3, 12.3), (1.6, 13.4), (4.4, 12.0), (6.7, 9.3)])
def pose(fold=(0, 0, 0, 0, 0)):
    """fold: how far each finger is drawn in, thumb first, 0 open .. 1 gone into the fist."""
    V = HV.copy(); p = V[:, :2]
    d = (FT-FB); L = np.linalg.norm(d, axis=1); d = d/L[:, None]; al = ((p[:, None]-FB[None])*d[None]).sum(2); la = np.abs((p[:, None]-FB[None])@np.array([[0, -1], [1, 0]])*1.)[..., 0]*0+np.abs((p[:, None, 0]-FB[None, :, 0])*d[None, :, 1]-(p[:, None, 1]-FB[None, :, 1])*d[None, :, 0]); own = np.where(al > .0, la, 99).argmin(1); a = al[np.arange(len(p)), own]; ok = (a > 0) & (la[np.arange(len(p)), own] < 1.7); f = np.asarray(fold, float)[own]*ok; k = .80*f
    V[:, :2] = p-d[own]*(a*k)[:, None]; w = np.radians(np.array([4., 7., 1., -5., -9.]))[own]*ok*np.clip(a/1.5, 0, 1); q = V[:, :2]-FB[own]; V[:, 0], V[:, 1] = FB[own][:, 0]+q[:, 0]*np.cos(w)-q[:, 1]*np.sin(w), FB[own][:, 1]+q[:, 0]*np.sin(w)+q[:, 1]*np.cos(w)          # spread a little
    V[:, 2] += -f*np.sin(np.clip(a/L[own], 0, 1)*math.pi)*2.2; return V
OPEN, ROCK, SCI = (0, 0, 0, 0, 0), (.75, 1, 1, 1, 1), (.8, 0, 0, 1, 1)
def mixp(a, b, u): return tuple(x+(y-x)*u for x, y in zip(a, b))
def place(V, x, z, size, rot, flip=1):
    """Hand on the wall: its palm at x, z; size: cm from wrist to finger tip; rot in degrees, to the right; flip -1 mirrors it. Turns about the wrist."""
    s = size/21.; r = math.radians(-rot); X, Y = V[:, 0]*s*flip, (V[:, 1]+7.)*s; c, n = math.cos(r), math.sin(r); return np.stack([x+X*c-Y*n, z-9.*s+X*n+Y*c], 1)
PX = 2.; GX, GZ = 320, 400                                                                 # the drawing: 2 cm to a pixel, u from -320 to 320
def draw(P2, faces=HF): im = np.zeros((GZ, GX), np.uint8); q = np.round((P2+[320., 0.])/PX*16).astype(np.int32); [cv2.fillConvexPoly(im, q[f], 255, cv2.LINE_8, 4) for f in faces]; return im.astype(np.float32)/255
# ------------------------------------------------------------------ the story
def shadow(f):
    """The visitor's hand, only its shadow: (x, z, size, rot, fold) or None. One moment earlier than the wall."""
    x, z, s = -112., 386., 252.
    if 49 <= f < 184:
        up = back(ramp(f, 50, 67), .9); go = in2(ramp(f, 170, 183)); w = math.sin((f-72)*2*math.pi/24.)*ramp(f, 70, 78)*(1-sm(ramp(f, 108, 114))); r = 14*w-4+30*back(ramp(f, 130, 138), 1.2)-52*back(ramp(f, 146, 154), 1.2)+18*sm(ramp(f, 158, 166)); return x-70*(1-up)-120*go, z-520*(1-up)-560*go, s, r, OPEN
    if 284 <= f < 330: a = sm(ramp(f, 285, 296)); h = in2(ramp(f, 295, 300)); go = in2(ramp(f, 314, 328)); kn = math.exp(-max(f-300, 0)/3.)*math.sin(max(f-300, 0)*1.3) if f >= 300 else 0; return 150*(1-a)+24*(1-h)*a+7*kn+190*go, 372-520*(1-a)-26*(1-h)-600*go, 372*(1.10-.10*h), 16*(1-h)+2*kn+16*go, OPEN
    return None
def blue(f):
    """The hand of the wall: a beat late, curious, then cheeky."""
    if f < 78 or f >= 239 and f < 264: return None
    if f < 239:
        x, z, s = 72., 470., 256.; g = f-12 if f < 128 else f-4 if f < 142 else f-1.5                          # it learns: a beat late, a sixth of a second, hardly at all
        w = math.sin((g-72)*2*math.pi/24.)*ramp(g, 70, 78)*(1-sm(ramp(g, 108, 114))); r = -(14*w-4+30*back(ramp(g, 130, 138), 1.2)-52*back(ramp(g, 146, 154), 1.2)+18*sm(ramp(g, 158, 166))) if f < 170 else -4.
        F_ = list(OPEN); u = sm(ramp(f, 176, 184)); v = sm(ramp(f, 185, 193)); c = sm(ramp(f, 195, 203)); r += -22*u+44*v-22*c; x += -40*u+62*v-128*c; z -= 40*c                    # looks to the left, to the right, comes to the middle
        for i, k in enumerate((4, 3, 2, 1)): t0 = 198+1.4*i; F_[k] = max(math.sin(math.pi*ramp(f, t0, t0+4.5)), math.sin(math.pi*ramp(f, t0+5.5, t0+10)))*.62 if f < 211 else 0
        fold = tuple(F_)
        for t0, a, b in ((211, OPEN, ROCK), (223, ROCK, OPEN), (230, OPEN, SCI)):
            if f >= t0: fold = mixp(a, b, sm(ramp(f, t0, t0+1.5)))
        if f >= 208: z += sum(24*math.sin(math.pi*ramp(f, t-3, t+1)) for t in (211, 223, 230))
        return x, z, s*(1+.10*c), r, fold, -1
    if f < 304:                                                                               # big, palm up, waiting; it beckons once
        F_ = (0,)+tuple(.55*math.sin(math.pi*ramp(f, 281+1.0*i, 288+1.0*i)) for i in (3, 2, 1, 0)); return 0., 372., 372., 3*math.sin(f*.2), F_, 1
    return None
MW, MZ = 398., 470.                                                                       # width of the mark and height of its middle
def mark_xy(x, y): k = MW/439.; return (x-219.5)*k, MZ-(y-80.)*k
T_MARK = 325                                                                               # from here on a disc that touches the mark carries a piece of it on its back
MX0, MZ0, MPX, MNX, MNZ = -230., 370., 6, 460, 200                                         # the picture of the mark: lower left corner (cm), pixels to a cm, size (cm)
def mark_picture():
    """The real mark (type/mark.json, never redrawn), exactly, as two layers 0..1: strokes and dots; row 0 is the lowest."""
    import re
    k = 4; S = [np.zeros((MNZ*MPX*k, MNX*MPX*k), np.uint8) for _ in range(2)]; q_ = lambda x, z: ((np.asarray(x)-MX0)*MPX*k, (np.asarray(z)-MZ0)*MPX*k)
    for p in json.load(open(H+'/../type/mark.json'))['parts']:
        if p['kind'] == 'dot': a = np.linspace(0, 2*math.pi, 181)[:-1]; x, y = p['x']+p['r']*np.cos(a), p['y']+p['r']*np.sin(a); l = 1
        else: x, y = np.array([(float(a), float(b)) for a, b in re.findall(r'([-\d.]+) ([-\d.]+)', p['d'])]).T; l = 0
        u, v = q_(*mark_xy(x, y)); cv2.fillPoly(S[l], [np.round(np.c_[u, v]).astype(np.int32)], 255)
    return [cv2.resize(m, (MNX*MPX, MNZ*MPX), interpolation=cv2.INTER_AREA).astype(np.float32)/255 for m in S]
def mark_mask(P):
    """Every disc that has a piece of the mark on it."""
    a, b = mark_picture(); m = cv2.dilate(np.maximum(a, b), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*int(3.5*MPX)+1,)*2)); j, i = ((P[:, 0]-MX0)*MPX).astype(int), ((P[:, 1]-MZ0)*MPX).astype(int); ok = (i >= 0) & (i < m.shape[0]) & (j >= 0) & (j < m.shape[1]); M = np.zeros(len(P), bool); M[ok] = m[i[ok], j[ok]] > .5; return M
def old_mask(P):
    """The same without painted discs: which ones would be blue. Only the choice of a middle disc still uses it."""
    a, b = mark_picture(); m = cv2.GaussianBlur(np.maximum(a, b), (0, 0), 7*MPX/4); j, i = ((P[:, 0]-MX0)*MPX).astype(int), ((P[:, 1]-MZ0)*MPX).astype(int); ok = (i >= 0) & (i < m.shape[0]) & (j >= 0) & (j < m.shape[1]); M = np.zeros(len(P), bool); M[ok] = m[i[ok], j[ok]] > .42; return M
def wish(f, P, M, C0):
    """Which side every disc wants to show at frame f: True is blue."""
    u, z = P[:, 0], P[:, 1]; B = np.zeros(len(P), bool)
    b = blue(f)
    if b: x, zz, s, r, fo, fl = b; im = cv2.GaussianBlur(draw(place(pose(fo), x, zz, s, r, fl)), (0, 0), 1.); i, j = (z/PX).astype(int), ((u+320)/PX).astype(int); ok = (j >= 0) & (j < GX) & (i < GZ); B[ok] = im[i[ok], j[ok]] > .54
    if 78 <= f < 84: B &= np.hypot(u-104, z-380) < (f-77)*60                                 # it opens from its middle
    if 234 <= f < 272:                                                                        # everything it has it throws into a wave that runs along the wall and round the corner
        h = crest(f); q = u+46*np.sin(z*.011+f*.09)+20*np.sin(z*.03-f*.2)-h; W = 40+150*ramp(f, 238, 250); B |= (q < 0) & (q > -W) & (f >= 238); B |= (q > 30) & (q < 52) & (f >= 242)
    if 256 <= f < 264: B |= np.abs(u) < 420                                                    # behind our back the wall has filled up with blue
    if 264 <= f < 276: g = np.hypot(u, z-420); B |= (g > (f-263)*46) & (np.abs(u) < 420) & (f < 274)                      # the blue draws back and leaves the palm
    if 300 <= f < 352:                                                                        # high five: rings
        g = np.hypot(u, z-385); R = (f-300)*30.
        for k, (d, w) in enumerate(((0, 95), (200, 60), (330, 38))): B ^= (g < R-d) & (g > R-d-w)
        B |= (g < 210-(f-300)*18) & (g > 0) & (f < 306)
    if f >= 325: g = np.hypot(u, z-470); on = g < (f-324)*22; B = np.where(on, M, B & (f < 352))
    if f >= 468: B = M.copy()
    if f >= 470: B &= (LATE > (f-470)/22.)
    B[C0] = f < 3 or 12 <= f < 24 or f >= 344 or bool(B[C0]) and f > 60
    return B
def crest(f): return -60+1.05*max(f-238, 0)**2+16*max(f-238, 0)
LATE = None
def simulate():
    """-> dict: P places, C0 the first disc, ev events (disc, start, duration, side it shows then), sorted by start."""
    global LATE
    if os.path.exists(CACHE): return dict(np.load(CACHE))
    P = places(); n = len(P); g = np.random.default_rng(4); M = mark_mask(P); x, z = mark_xy(130., 62.); A = int((np.hypot(P[:, 0]-x, P[:, 1]-z)+(~old_mask(P))*99).argmin()); x, z = mark_xy(276.24, 147.09); C0 = int(np.hypot(P[:, 0]-x, P[:, 1]-z).argmin())          # the first and last disc lies in the blue dot of the h
    LATE = g.uniform(0, 1, n)**.8; jit = g.uniform(0, 1.3, n); dur = g.uniform(2.3, 3.7, n); jit[A] = 0; dur[A] = 4.; want0 = np.zeros(n, bool); want0[A] = True; side = want0.copy(); free = np.zeros(n); ev = []
    for f in range(END):
        if f == T_MARK: jit[C0] = 0; dur[C0] = 4.
        c = A if f < T_MARK else C0; w = wish(f, P, M, c); k = np.nonzero((w != side) & (free <= f))[0]; j = jit[k]+(g.uniform(0, 1.2, len(k)) if f > 60 else 0); j *= .55; j[k == c] = 0; D = dur[k]*g.uniform(.94, 1.06, len(k)); ev += [(C0 if f < 40 else a, f+b, d, w[a]) for a, b, d in zip(k, j, D)]; side[k] = w[k]; free[k] = f+j+D+.2
    want0[A] = False; want0[C0] = True; assert (side == want0).all(), 'the wall does not end as it began: %d' % (side != want0).sum()
    ev = np.array(ev); ev = ev[np.argsort(ev[:, 1])]; q = CACHE+'%d.npz' % os.getpid(); np.savez(q, P=P, C0=C0, ev=ev, M=M); os.replace(q, CACHE); return dict(P=P, C0=C0, ev=ev, M=M)
def angle(E, side0, t):
    """Turn of one disc in degrees at time t. E: its events (start, duration, side)."""
    a = 180. if side0 else 0.
    for s, d, w in E:
        if t < s: break
        to = 180. if w else 0.; x = t-s
        if x < d: a = a+(to-a)*(x/d)**1.7
        else: y = x-d; r = 17*abs(math.sin(math.pi*y/2.3))*math.exp(-y/1.5); a = to-r if w else r
    return a
def gust(P, t):
    """A breath of wind over the finished mark: every disc rocks a little on its axle, one after the other. Degrees."""
    x = t-(433+(P[0]+260+.35*(P[1]-100))/26.); return 0. if x < 0 or x > 22 else 19*math.sin(x*1.25)*math.exp(-x/5.)*min(1., x/1.5)
def picture(S, f, k=3):
    """A flat drawing of the wall at frame f, for a quick look."""
    P, side = S['P'], np.zeros(len(S['P']), bool); side[int(S['C0'])] = True
    for i, s, d, w in S['ev']:
        if s+d*.6 > f: break
        side[int(i)] = bool(w)
    im = np.full((int(ZT/k*1), int((UC+UB-U0)/k), 3), 245, np.uint8); [cv2.circle(im, (int((u-U0)/k), int(z/k)), 1, (235, 99, 37) if q else (225, 225, 225), -1) for (u, z), q in zip(P, side)]; h = shadow(f)
    if h: d = draw(place(pose(h[4]), *h[:4])); d = cv2.resize(d, (int(640/k), int(800/k)))[:im.shape[0]]; x0 = int((-320-U0)/k); sub = im[:d.shape[0], max(x0, 0):max(x0, 0)+d.shape[1]]; e = d[:, max(-x0, 0):][:, :sub.shape[1]]; sub[e > .5] = sub[e > .5]*.55
    return im[::-1]
if __name__ == '__main__':
    import time; t = time.time()
    if os.path.exists(CACHE): os.remove(CACHE)
    S = simulate(); print(len(S['P']), 'discs,', len(S['ev']), 'flips, %.0f s' % (time.time()-t)); R = [picture(S, f) for f in (76, 90, 100, 112, 126, 136, 150, 164, 176, 184, 195, 206, 210, 221, 227, 233, 242, 248, 254, 260, 268, 285, 298, 303, 312, 324, 340, 352, 400, 436)]; w = R[0].shape[1]
    V = [r[:, :230] if 10 not in (i,) else r for i, r in enumerate(R)]; V = [r[:, :int(780/3)] for r in R]; rows = [np.hstack(V[i:i+10]) for i in range(0, 30, 10)]; cv2.imwrite('/tmp/o/st.jpg', np.vstack(rows)); cv2.imwrite('/tmp/o/st2.jpg', np.vstack([R[i] for i in (16, 17, 18, 19)]))
