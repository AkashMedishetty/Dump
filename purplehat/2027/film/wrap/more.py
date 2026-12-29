"""More ways for the wrap-up: letters that fall, turn, rise or fly in one by one; a clip that slows down before time stops; letters that light the room and letters that are windows; and three more ways to the next event:
"shatter" (the frozen picture breaks like glass, the next event is behind it), "badge" (it is the picture on a badge, the badge swings round as badges do, and on its back is the next event), "gallery" (it hangs in a wall with all pictures of the year, the lens goes back and dives into another one)."""
import os, math, numpy as np, cv2
from numba import njit
from wrap import pic, hdr
WIDE, ASP = 1.389, 9/16.; FPS = float(os.environ.get('FPS', 24)); SHUT = .46 if FPS < 30 else .30; RATE = 60/24.; EYE = np.eye(3, dtype=np.float32); TALL = 1/(WIDE*ASP)                 # height of what one sees at a distance of 1
clamp = lambda x: min(1., max(0., x)); smooth = lambda x: (lambda t: t*t*(3-2*t))(clamp(x)); inout = lambda x: (lambda u: u*u*u*(u*(6*u-15)+10))(clamp(x)); J = lambda i, b: sum(((i//b**q) % b)/b**(q+1) for q in range(8))
# ---------------------------------------------------------------- the clip before it stops
def pace(kind, n=140):
    """How many pictures before the end the clip is, k pictures before time stops. ramp: normal, then fast, then slower and slower; scratch: forward, a little back, forward again, on the eighths."""
    k = np.arange(n, dtype=float)
    if kind == 'ramp': v = 1+2.3*np.exp(-((k-7.5)/2.9)**2)-.62*np.exp(-(k/2.6)**2)
    elif kind == 'scratch': v = np.where(k < 4, 1.5, np.where(k < 8, -1.7, 1.6)); v = np.where(k > 13, 1., v)
    else: v = np.ones(n)
    return np.concatenate([[0.], np.cumsum(v)])
PACE = {}
def when(kind, d):
    """Which pictures of the clip (60 a second) are seen while the shutter is open, d film pictures before time stops (d <= 0): their numbers before the end."""
    if kind not in PACE: PACE[kind] = pace(kind)
    P = PACE[kind]; f = lambda x: float(np.interp(max(0., x), np.arange(len(P)), P)); h = SHUT/2; a, b = RATE*f(-d-h), RATE*f(-d+h); n = max(1, int(round(abs(a-b)*1.1))); return sorted({max(0, int(round(a+(b-a)*(i+.5)/n))) for i in range(n)})
# ---------------------------------------------------------------- letters one by one
def rot(a, b, c):
    """Turns about right, away, up."""
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c); return np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])@np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])@np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
LAND = 7.                                                                                                  # pictures from the stop until the first letters stand
def enter(kind, w, y, t, seed=0):
    """Letters of a word on their way in, t pictures after the word begins. y: distance of the word. Gives points, normals, which letters are there."""
    V, N = w.V.copy(), w.N.copy(); n = w.n; g = np.random.default_rng(seed+n*7); h = y/(WIDE*ASP); on = np.ones(n, bool); r = g.uniform(-1, 1, (n, 4))
    for k in range(n):
        if not w.has[k]: continue
        m = w.Ki[k]; c = w.c[k]; t1 = LAND+.42*k; o = np.zeros(3); R = None; z = 1.
        if kind == 'drop':                                                                                 # from above, faster and faster, and a hard landing
            u = clamp((t-t1+6)/6.); q = 1-u*u; a = t-t1; b = math.exp(-a/1.7)*abs(math.sin(a*.95)) if a > 0 else 0.; o[2] = h*(.9+.15*r[k, 0])*q+.05*w.size*b*(4 if k % 2 else 3); R = rot(.0, (.55*q+.05*b)*r[k, 1], 0); on[k] = u > 0
        elif kind == 'rise':                                                                               # from below, behind the people, a little too far, and back
            u = clamp((t-t1+6.5)/6.5); e = 1+2.2*(u-1)**3+1.2*(u-1)**2; o[2] = -h*1.05*(1-e); on[k] = u > 0
        elif kind == 'spin':                                                                               # each turns on its own axis like the letters of a sign
            u = max(0., t-.5*k); a = 2.05*math.exp(-u/2.5)*math.cos(u*.62); R = rot(0, 0, a*(1 if k % 2 else -1)); z = min(1., .25+u/3.5); on[k] = u > 0
        elif kind == 'fly':                                                                                # from everywhere behind the lens, turning
            u = clamp((t-.35*k)/(t1-.35*k)); e = 1-(1-u)**3.2; q = 1-e; o[:] = [(1.3*r[k, 0]+.5*np.sign(r[k, 0]))*y*.35*q, -(y-.35-.3*r[k, 1]**2)*q, 1.1*r[k, 2]*y*.35*q]; R = rot(2.2*r[k, 1]*q, 1.6*r[k, 2]*q, 2.6*r[k, 3]*q); on[k] = u > 0
        elif kind == 'swing':                                                                              # hangs from its upper edge and swings out
            u = max(0., t-.55*k); a = 1.75*math.exp(-u/3.0)*math.cos(u*.72); top = np.array([c[0], c[1], w.hi[k][2]]); R = rot(-a, 0, 0); on[k] = u > 0; c = top
        P = V[m]-c
        if R is not None: P = P@R.T; N[m] = N[m]@R.T
        V[m] = P*z+c+o
    return np.float32(V), np.float32(N), on
@njit(fastmath=True, cache=True)
def windows(B, F, o, T, lo, hi, n, mx, mz, lit, blue, lamps, fade):
    """Letters whose faces are windows: in each another clip T[k] is alive; lit: how far each is switched on. Their sides stay blue. B: normal 3, place in the room 3; lo, hi: left, right, bottom, top of every letter in the word, mx, mz: place of the word."""
    H, W = F.shape[:2]; th, tw = T.shape[1:3]
    for y in range(H):
        for x in range(W):
            w = B[y, x, 0]
            if w <= 0.: continue
            z = 1./w; nx, ny, nz, px, py, pz = B[y, x, 1]*z, B[y, x, 2]*z, B[y, x, 3]*z, B[y, x, 4]*z, B[y, x, 5]*z, B[y, x, 6]*z; q = 1./max(1e-6, math.sqrt(nx*nx+ny*ny+nz*nz)); nx *= q; ny *= q; nz *= q; X, Z = px-mx, pz-mz; k = -1; best = 1e9
            for j in range(n):
                if hi[j, 0] <= lo[j, 0]: continue
                d = max(lo[j, 0]-X, X-hi[j, 0])
                if d < best: best = d; k = j
            face = min(1., max(0., (-ny-.80)/.17)); s = 0.; e = .10
            for j in range(lamps.shape[0]): lx, ly, lz = lamps[j, 0]-px, lamps[j, 1]-py, lamps[j, 2]-pz; q = 1./math.sqrt(lx*lx+ly*ly+lz*lz); e += .55*max(0., (nx*lx+ny*ly+nz*lz)*q)
            a = lit[k]; c0, c1, c2 = blue[0]*(e*(1-face)+face), blue[1]*(e*(1-face)+face), blue[2]*(e*(1-face)+face)
            if a > 0 and face > 0:
                cx, cz = (lo[k, 0]+hi[k, 0])/2, (lo[k, 1]+hi[k, 1])/2; q = max((hi[k, 0]-lo[k, 0])*th/tw, hi[k, 1]-lo[k, 1])*1.02; u = min(max(((X-cx)/(q*tw/th)+.5)*tw-.5, 0.), tw-1.001); v = min(max((.5-(Z-cz)/q)*th-.5, 0.), th-1.001); iu, iv = int(u), int(v); p, r = u-iu, v-iv; m = a*face; f = 1.+1.6*max(0., 1.-a)*a*4.
                t0 = (T[k, iv, iu, 0]*(1-p)+T[k, iv, iu+1, 0]*p)*(1-r)+(T[k, iv+1, iu, 0]*(1-p)+T[k, iv+1, iu+1, 0]*p)*r; t1 = (T[k, iv, iu, 1]*(1-p)+T[k, iv, iu+1, 1]*p)*(1-r)+(T[k, iv+1, iu, 1]*(1-p)+T[k, iv+1, iu+1, 1]*p)*r; t2 = (T[k, iv, iu, 2]*(1-p)+T[k, iv, iu+1, 2]*p)*(1-r)+(T[k, iv+1, iu, 2]*(1-p)+T[k, iv+1, iu+1, 2]*p)*r
                c0 += (t0*1.42*f-c0)*m; c1 += (t1*1.42*f-c1)*m; c2 += (t2*1.42*f-c2)*m
            F[y, x, 0] += (c0-F[y, x, 0])*fade; F[y, x, 1] += (c1-F[y, x, 1])*fade; F[y, x, 2] += (c2-F[y, x, 2])*fade
# ---------------------------------------------------------------- the picture breaks
class Shards:
    """The frozen picture as a pane of glass, 1 in front of the lens, exactly as large as what one sees. c: where it is hit (0..1)."""
    def __init__(s, c, seed=5):
        from scipy.spatial import Voronoi
        g = np.random.default_rng(seed); W, H = TALL*ASP, TALL; c = np.array([(c[0]-.5)*W, (.5-c[1])*H]); P = []; m = 9; A = np.sort((np.arange(m)+g.uniform(-.33, .33, m))/m*2*math.pi); r = .028      # rays from the place of the blow, and rings that jump from ray to ray
        while r < 1.45:
            if r > .16 and m < 14 or r > .5 and m < 22: A = np.sort(np.concatenate([A, (A+np.append(A[1:], A[0]+2*math.pi))/2+g.uniform(-.05, .05, m)])[:m+(5 if m < 14 else 9)] % (2*math.pi)); m = len(A)
            mid = (A+np.append(A[1:], A[0]+2*math.pi))/2; q = r*(1+g.uniform(-.17, .17, m)); P += [c+np.array([math.cos(a), math.sin(a)])*x for a, x in zip(mid, q)]; r *= 1.52+.1*g.random()
        P = np.array(P); P = P[(np.abs(P[:, 0]) < W/2*.995) & (np.abs(P[:, 1]) < H/2*.995)]; M = [P]
        for i, q in ((0, W/2), (0, -W/2), (1, H/2), (1, -H/2)): X = P.copy(); X[:, i] = 2*q-X[:, i]; M.append(X)
        v = Voronoi(np.concatenate(M)); s.parts = []; V, UV, E, I, F = [], [], [], [], []; k = 0
        for i in range(len(P)):
            q = v.vertices[v.regions[v.point_region[i]]]; m = q.mean(0); b = np.argsort(np.arctan2(*(q-m).T[::-1])); q = q[b]; q = m+(q-m)*1.004; R = np.linalg.norm(q-m, axis=1).mean(); x = np.concatenate([[m], q]); V.append(np.concatenate([x-m, np.zeros((len(x), 1))], 1)); UV.append(np.stack([x[:, 0]/W+.5, .5-x[:, 1]/H], 1)); E.append(np.concatenate([[R], np.zeros(len(q))])); I.append(np.full(len(x), i)); F += [(k, k+1+j, k+1+(j+1) % len(q)) for j in range(len(q))]; k += len(x); s.parts.append((m, R))
        s.V, s.UV, s.E, s.I, s.F = np.concatenate(V), np.float32(np.concatenate(UV)), np.float32(np.concatenate(E)), np.concatenate(I), np.int32(F); n = len(P); s.m = np.array([m for m, _ in s.parts]); d = s.m-c; s.far = np.linalg.norm(d, axis=1); s.dir = d/(s.far[:, None]+.05); s.near = 1.25+.9*g.random(n)*np.exp(-s.far)+.25*g.random(n); s.side = .22+.75*g.random(n); s.ax = g.normal(size=(n, 3))*[1, 1, .45]; s.ax /= np.linalg.norm(s.ax, axis=1, keepdims=True); s.w = g.uniform(.9, 3.4, n); s.ti = g.normal(0, 1, (n, 2)); s.late = g.uniform(0, 1.2, n)
    def at(s, t, L):
        """Points, normals and what belongs to them, t pictures after the blow; at L all pieces have flown past the lens."""
        T0 = 2.4*s.far; cr = np.clip((t-T0)/1., 0, 1); u = np.clip((t-2.2-T0*.55-s.late)/(L-3.3-T0*.55-s.late), 0, 1); e = u**1.55; an = s.w*e; x, y, z = s.ax.T; c, q = np.cos(an), np.sin(an); k = 1-c; R = np.stack([np.stack([c+x*x*k, x*y*k-z*q, x*z*k+y*q], 1), np.stack([y*x*k+z*q, c+y*y*k, y*z*k-x*q], 1), np.stack([z*x*k-y*q, z*y*k+x*q, c+z*z*k], 1)], 1)
        a, b = .035*s.ti.T*cr; ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b); o = np.zeros_like(a); T = np.stack([np.stack([cb, sa*sb, ca*sb], 1), np.stack([o, ca, -sa], 1), np.stack([-sb, sa*cb, ca*cb], 1)], 1); R = R@T; P = np.concatenate([s.m, np.full((len(s.m), 1), -1.)], 1); P[:, :2] += s.dir*(.006*cr+s.side*e)[:, None]; P[:, 1] -= .22*e*e; P[:, 2] += s.near*e; V = np.einsum('nij,nj->ni', R[s.I], s.V)+P[s.I]; N = R[s.I][:, :, 2]; return np.float32(V), np.float32(N), np.float32(s.E+(1-cr[s.I]))
@njit(fastmath=True, cache=True)
def glass(B, F, I, L, blue, edge):
    """Pieces of the pane. B: place in the picture 2, normal 3, distance to the rim. L: where the light comes from (half way to the lens)."""
    H, W = F.shape[:2]; th, tw = I.shape[:2]
    for y in range(H):
        for x in range(W):
            w = B[y, x, 0]
            if w <= 0.: continue
            z = 1./w; u, v = B[y, x, 1]*z*tw-.5, B[y, x, 2]*z*th-.5; nx, ny, nz = B[y, x, 3]*z, B[y, x, 4]*z, B[y, x, 5]*z; r = B[y, x, 6]*z; q = 1./max(1e-6, math.sqrt(nx*nx+ny*ny+nz*nz)); nx *= q; ny *= q; nz *= q; u = min(max(u, 0.), tw-1.001); v = min(max(v, 0.), th-1.001); iu, iv = int(u), int(v); a, b = u-iu, v-iv; k = .55+.45*abs(nz); s = 0.
            for j in range(L.shape[0]): s += L[j, 3]*abs(nx*L[j, 0]+ny*L[j, 1]+nz*L[j, 2])**46
            e = math.exp(-(r/edge)**2)*(1.2-abs(nz)*.55)
            for j in range(3): c = (I[iv, iu, j]*(1-a)+I[iv, iu+1, j]*a)*(1-b)+(I[iv+1, iu, j]*(1-a)+I[iv+1, iu+1, j]*a)*b; F[y, x, j] = c*k+s*(.75+.25*j/2)+e*(blue[j]*.9+.25)
# ---------------------------------------------------------------- flat things
@njit(fastmath=True, cache=True)
def plate(Q, F, I, A, k, add):
    """A flat picture I with its own edge A on four corners (top left, top right, bottom right, bottom left); k: light on it, add: gloss."""
    H, W = F.shape[:2]; th, tw = I.shape[:2]
    for h in range(2):
        a, b, c = (0, 1, 2) if h == 0 else (0, 2, 3); ua, va, ub, vb, uc, vc = (0., 0., 1., 0., 1., 1.) if h == 0 else (0., 0., 1., 1., 0., 1.); wa, wb, wc = Q[a, 2], Q[b, 2], Q[c, 2]
        if wa <= 0 or wb <= 0 or wc <= 0: continue
        xa, ya, xb, yb, xc, yc = Q[a, 0], Q[a, 1], Q[b, 0], Q[b, 1], Q[c, 0], Q[c, 1]; D = (xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if abs(D) < 1e-9: continue
        i = 1./D; X0, X1, Y0, Y1 = max(0, int(math.ceil(min(xa, xb, xc)))), min(W-1, int(max(xa, xb, xc))), max(0, int(math.ceil(min(ya, yb, yc)))), min(H-1, int(max(ya, yb, yc)))
        for y in range(Y0, Y1+1):
            for x in range(X0, X1+1):
                s = ((x-xa)*(yc-ya)-(xc-xa)*(y-ya))*i; t = ((xb-xa)*(y-ya)-(x-xa)*(yb-ya))*i; r = 1.-s-t
                if (s >= 0. and t >= 0. and r > 0.) if h == 0 else (s > 0. and t >= 0. and r >= 0.):
                    w = r*wa+s*wb+t*wc; u = (r*wa*ua+s*wb*ub+t*wc*uc)/w*tw-.5; v = (r*wa*va+s*wb*vb+t*wc*vc)/w*th-.5; u = min(max(u, 0.), tw-1.001); v = min(max(v, 0.), th-1.001); iu, iv = int(u), int(v); p, q = u-iu, v-iv; al = (A[iv, iu]*(1-p)+A[iv, iu+1]*p)*(1-q)+(A[iv+1, iu]*(1-p)+A[iv+1, iu+1]*p)*q
                    if al > .003:
                        for j in range(3): F[y, x, j] += (((I[iv, iu, j]*(1-p)+I[iv, iu+1, j]*p)*(1-q)+(I[iv+1, iu, j]*(1-p)+I[iv+1, iu+1, j]*p)*q)*k+add-F[y, x, j])*al
def corners(c, x, y): return np.float32([c-x+y, c+x+y, c+x-y, c-x-y])
def draw(C, F, I, R, o, fx, cx, cy, A=None, k=1., add=0.):
    Q = np.zeros_like(C); pic.project(C, R, o, fx, cx, cy, Q); plate(Q, F, I, A, k, add) if A is not None else pic.quad(Q, F, I, k, 1., 0.)
def lens(p, at, roll=0.):
    """Right, up, back of a lens at p that looks at a point."""
    b = np.array(p, float)-np.array(at, float); b /= np.linalg.norm(b); r = np.cross([math.sin(roll), math.cos(roll), 0], b); r /= np.linalg.norm(r); return np.float32(np.stack([r, np.cross(b, r), b], 1))
class Badge:
    """Two sides of a badge: over each picture the name of its event. The picture is as large as what one sees from 1 away."""
    BD, HD = .052, .30
    def __init__(s, names, H, lin, ttf='/opt/phe/ttf/AnekLatin-%s.ttf'):
        from PIL import Image, ImageDraw, ImageFont
        s.w, s.h = TALL*ASP, TALL; s.W, s.Hh = s.w+2*s.BD, s.h+s.BD+s.HD; k = H/s.h*.9; w, h = int(s.W*k), int(s.Hh*k); s.up = (s.HD-s.BD)/2; A = Image.new('L', (2*w, 2*h), 0); d = ImageDraw.Draw(A); d.rounded_rectangle((0, 0, 2*w-1, 2*h-1), radius=int(.075*2*k), fill=255); sl = .115*k; d.rounded_rectangle((w-sl, .040*2*k, w+sl, .078*2*k), radius=int(.019*2*k), fill=0); s.A = np.float32(np.asarray(A.resize((w, h), Image.LANCZOS)))/255; s.I = []
        for t in names:
            im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im); z = int(.165*k); f = ImageFont.truetype(ttf % 'CondensedSemiBold', z)
            while d.textlength(t, font=f) > .86*w: z -= 1; f = ImageFont.truetype(ttf % 'CondensedSemiBold', z)
            d.text((w/2, .252*k), t, font=f, fill='#1247E6', anchor='ms'); s.I.append(np.float32(lin[np.asarray(im)]@hdr.TO2020.T)*np.float32([.93, .94, .97]))
def badge(t, L, H, K, A, B_, X, blue):
    """t pictures after the way out began, L long. A: the frozen picture, B_: the next clip, X: a Badge."""
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); cx, cy = W/2-.5, H/2-.5; fx = W*WIDE; K1 = 3*K; y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x/W-.5)*.9, y/H-.42); bg = np.float32(blue)*(1.05-.75*np.clip(r/.75, 0, 1)**1.6)[..., None]; IND = np.float32([.0232, .0040, .1559]); ONE = np.ones((4, 4, 3), np.float32)
    for i in range(K1):
        u = clamp((t+((i+.5)/K1-.5)*SHUT)/(L-.6)); G = bg.copy(); jx, jy = J(i+1, 2)-.5, J(i+1, 3)-.5; th = math.pi*inout((u-.06)/.88); q = math.sin(math.pi*u); D = 1+1.45*max(0., q)**1.25; p = np.float32([.10*math.sin(2*math.pi*u), .06*q, D]); R = lens(p, (p[0]*.35, .05*q, 0), .06*q); c, s = math.cos(th), math.sin(th); ax, nz = np.array([c, 0, -s]), c; gl = .55*math.exp(-((th-.95)/.16)**2)+.55*math.exp(-((th-2.35)/.16)**2); k = .62+.38*abs(c)
        n = 26; y0 = X.h/2+X.HD-.075                                                                       # the ribbon: turned as the badge below, still at its upper end
        for j in range(n, 0, -1):
            a, b = [(lambda v: (np.array([math.cos(th*(1-v)**1.4), 0, -math.sin(th*(1-v)**1.4)])*.062, y0+v*2.0))(q_/n) for q_ in (j-1, j)]; C = np.float32([[-b[0][0], b[1], -b[0][2]], [b[0][0], b[1], b[0][2]], [a[0][0], a[1], a[0][2]], [-a[0][0], a[1], -a[0][2]]]); draw(C, G, ONE*IND, R, p, fx, cx+jx, cy+jy, None, .55+1.3*abs(a[0][0])/.062)
        side = 0 if nz >= 0 else 1; e = ax if side == 0 else -ax; m = np.array([0, X.up, 0.]); draw(corners(m, e*X.W/2, np.array([0, X.Hh/2, 0])), G, X.I[side], R, p, fx, cx+jx, cy+jy, X.A, k, gl*.35); draw(corners(np.zeros(3), e*X.w/2, np.array([0, X.h/2, 0])), G, A if side == 0 else B_, R, p, fx, cx+jx, cy+jy, None, k if u < .97 else 1.)
        if gl > .02: draw(corners(np.zeros(3), e*X.w/2, np.array([0, X.h/2, 0])), G, ONE, R, p, fx, cx+jx, cy+jy, np.full((4, 4), gl*.45, np.float32), 1.)
        F += G/K1
    return F
def gallery(t, L, H, K, A, B_, T, to=(2, 1), seed=3):
    """All pictures of the year on one wall. T: small pictures (linear) in three sizes; to: the next event hangs so many places to the right and down."""
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); cx, cy = W/2-.5, H/2-.5; fx = W*WIDE; K1 = 4*K; w, h = TALL*ASP, TALL; gx, gy = w*1.07, h*1.04; g = np.random.default_rng(seed); N = [(i, j) for j in range(-5, 6) for i in range(-6, 9) if (i, j) not in ((0, 0), tuple(to))]; bend = lambda x: -.045*(x-gx*to[0]/2)**2+.045*(gx*to[0]/2)**2; C = np.float32([[i*gx, -j*gy, bend(i*gx)] for i, j in N]); n = len(N); pi = g.permutation(max(n, len(T[0])))[:n] % len(T[0]); X = np.float32([[w/2, 0, 0]]*n); Y = np.float32([[0, h/2, 0]]*n); m = np.zeros(n, np.float32); col = np.zeros((n, 3), np.float32); order = np.arange(n); e_ = np.array([to[0]*gx, -to[1]*gy, bend(to[0]*gx)])
    for i in range(K1):
        u = clamp((t+((i+.5)/K1-.5)*SHUT)/(L-.6)); G = np.zeros_like(F); jx, jy = J(i+1, 2)-.5, J(i+1, 3)-.5; k = inout((u-.10)/.80); q = math.sin(math.pi*u)**1.15 if 0 < u < 1 else 0.; p = e_*k+np.array([.35*q, .2*q, 1+3.1*q]); R = lens(p, e_*k+np.array([-.10*q, 0, 0]), -.10*q)
        pic.tiles(C, X, Y, pi, m, col, order, R, np.float32(p), fx, cx+jx, cy+jy, G, *T, 22.); draw(corners(np.zeros(3), np.array([w/2, 0, 0]), np.array([0, h/2, 0])), G, A, R, np.float32(p), fx, cx+jx, cy+jy); draw(corners(e_, np.array([w/2, 0, 0]), np.array([0, h/2, 0])), G, B_, R, np.float32(p), fx, cx+jx, cy+jy); F += G/K1
    return F
LIGHT = lambda: np.float32([(lambda v: [*(v/np.linalg.norm(v)), k])(np.array(q)/np.linalg.norm(q)+[0, 0, 1]) for q, k in (((.7, .6, .35), 1.5), ((-.8, .25, .3), .9), ((.1, -.9, .4), .5))])
def shatter(t, L, H, K, A, B_, S, blue):
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); cx, cy = W/2-.5, H/2-.5; fx = W*WIDE; K1 = 3*K; B = np.zeros((H, W, 7), np.float32); li = LIGHT(); o = np.zeros(3, np.float32); I = np.float32(B_) if B_.shape[0] == H else cv2.resize(B_, (W, H), interpolation=cv2.INTER_AREA)
    for i in range(K1):
        x = t+((i+.5)/K1-.5)*SHUT; G = I.copy(); jx, jy = J(i+1, 2)-.5, J(i+1, 3)-.5; V, N, E = S.at(x, L-.6); Q = np.zeros_like(V); pic.project(V, EYE, o, fx, cx+jx, cy+jy, Q); pic.solid(Q, np.concatenate([S.UV, N, E[:, None]], 1), S.F, B, W, H); glass(B, G, A, li, np.float32(blue), .0032); F += G/K1
    return F
