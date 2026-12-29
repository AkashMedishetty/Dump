"""More ways from one shot to the next, and the scenes that are no room: for world.py.
through: the next shot is inside the person, and the lens flies into it      circle: into something round, and inside is the next one      streak: the picture is pulled out into long lines, and they run together as the next one
whip: the lens is thrown round      tiles, prism, beams, twist, drum, liquid, kaleido: from new.py
Scenes: circles (round things of the year, one after the other in the same place, turning on without a break), islands (all rooms of the year as islands in the air), year (everything flies together into a number)."""
import math, json, os, numpy as np, cv2
from numba import njit
from wrap import hdr, new, world as w, splat as S, bend as B
q5, st, mixf, clamp = w.q5, w.st, w.mixf, w.clamp
def warp(I, M, W, H, how=cv2.INTER_LINEAR): return cv2.warpAffine(I, np.float32(M), (W, H), flags=how | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101)
def matte(sh, f, H):
    """The people of a room as the lens sees them now, 0..1."""
    c = sh.c; sel = np.concatenate(c.sel); P0, z = w.where(sh, f, sel, False); P, U, V, z = w.where(sh, f, sel, True); C = np.repeat((c.W[sel]/255.)[:, None], 3, 1).astype(np.float32); p = S.Picture(H, np.zeros(3, np.float32), lens=0.); fx = p.fx; p.fx = fx*z; Q, Z = p.eye(P0, P, U, V); p.fx = fx; n0 = [0]+list(np.cumsum([len(q) for q in c.sel])); [p.solid(Q, Z, C, c.A[sel], np.arange(n0[k], n0[k+1])) for k in range(c.n-1, -1, -1)]; return np.clip(p.F[..., 0], 0, 1)
def held(film, sh, f, H, K, C={}):
    """A shot as it was at a moment, kept."""
    k = (sh.q['name'], sh.a, round(f, 2), H)
    if k not in C: C.clear() if len(C) > 2 else 0; C[k] = w.shown(sh, f, H, K)
    return C[k]
def turn(film, X, Y, kind, u, L, f, H, A, K):
    W = int(round(H*w.ASP)); t0 = f-u*L
    if kind in ('tiles', 'prism', 'beams', 'twist', 'drum', 'liquid', 'kaleido'):
        h = min(H, 1920); a = held(film, X, t0, h, K); b = w.shown(Y, f, h, 6); small = None
        if kind == 'drum': P, T8 = w.pictures(); N = list(P); small = np.stack([T8[P[n][1]] for n in N[A.get('from', 0)::max(1, len(N)//14)][:14]])
        if kind == 'kaleido': soft = lambda x, m: x/(1+3.5*m*np.maximum(x@hdr.LUMA, 0))[..., None]; a, b = soft(a, st(u/.22)), soft(b, st((1-u)/.22))              # calmer light while the pattern turns (no flashes)
        I = new.draw(kind, u*L, L, h, max(3, K//2), a, b, A, w.BLUE, small, w.SHUT); return I if h == H else np.maximum(w.crisp(cv2.resize(I, (W, H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
    if kind == 'through':                                                                 # the lens flies into the person: A at = (u, v) of the point it aims at, big = how large the person becomes
        h = min(H, 1920); wd = int(round(h*w.ASP)); a = w.shown(X, f, h, 6); m = matte(X, f, h); b = w.shown(Y, f, h, 6); cx, cy = A.get('at', (.5, .5))[0]*wd, A.get('at', (.5, .5))[1]*h; Z = A.get('big', 14.); F = np.zeros((h, wd, 3), np.float32); n = 5
        # the world outside becomes a blue print while the window opens
        k_ = st(u/.16)*(1-.0); Y_ = (a@hdr.LUMA)[..., None]; a = a*(1-.92*k_)+(w.NAVY*.55+(w.BLUE*1.15-w.NAVY*.55)*np.clip(Y_*1.5, 0, 1)**.8)*.92*k_*.62
        ys = np.nonzero(m.max(1) > .5)[0]; y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, h); yy = np.arange(h, dtype=np.float32)[:, None]
        for i in range(n):
            x = clamp(u+((i+.5)/n-.5)*w.SHUT/L); e = clamp((x-.16)/.84); z = math.exp(math.log(Z)*e**2.2); e2 = e**1.7; tx, ty = mixf(cx, wd/2, e2), mixf(cy, h/2, e2); M = [[1/z, 0, cx-tx/z], [0, 1/z, cy-ty/z]]
            fy = y1+.02*h-(y1-y0+.06*h)*st(x/.22); wipe = np.clip((yy-fy)/(.012*h)+.5, 0, 1); m1 = m*wipe; a1 = a+w.BLUE*2.2*(np.exp(-((yy-fy)/(.006*h))**2)*m)[..., None]; a_, m_ = warp(a1, M, wd, h), warp(m1, M, wd, h)
            m_ = np.clip(cv2.GaussianBlur(m_, (0, 0), max(.7, .0010*h*min(z, 4)))*1.5-.25, 0, 1); zb = 1.0+.25*(1-q5(x)); b_ = b if zb < 1.002 else warp(b, [[1/zb, 0, wd/2*(1-1/zb)], [0, 1/zb, h/2*(1-1/zb)]], wd, h); g = m_[..., None]; F += a_*(1-g)+b_*g
        F /= n; return F if h == H else np.maximum(w.crisp(cv2.resize(F, (W, H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
    if kind == 'match':                                                                   # what is round in X becomes the first of the round things (kind circles)
        h = min(H, 1920); wd = int(round(h*w.ASP)); a = w.shown(X, f, h, 6); b = w.shown(Y, f, h, 6); cu, cv_, ra, rb, an = A['c']; an = math.radians(an); c = np.array([cu*wd, cv_*h]); R = Y.q.get('r', .40)*wd; C1 = np.array([wd/2, h*Y.q.get('v', .46)]); F = np.zeros((h, wd, 3), np.float32); n = 6; Rm = lambda x: np.array([[math.cos(x), -math.sin(x)], [math.sin(x), math.cos(x)]])
        for i in range(n): x = clamp(u+((i+.5)/n-.5)*w.SHUT/L); e = q5(x); E = Rm(an)@np.diag([math.exp(e*math.log(ra*wd/R)), math.exp(e*math.log(rb*wd/R))])@Rm(-an)@Rm(A.get('spin', 0.)*e); Ct = c*(1-e)+C1*e; F += warp(a, np.hstack([E, (c-E@Ct)[:, None]]), wd, h, cv2.INTER_CUBIC)
        k = st((u-.62)/.34); F = np.maximum(F/n, 0)*(1-k)+b*k; return F if h == H else np.maximum(w.crisp(cv2.resize(F, (W, H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
    if kind == 'circle':                                                                  # A c: (u, v, radius as share of the width, flat, angle) in X: into the round thing; the next shot is already in it and unfolds
        h = min(H, 1920); wd = int(round(h*w.ASP)); a = w.shown(X, f, h, 6); b = w.shown(Y, f, h, 6); cu, cv_, r, fl, an = A['c']; cx, cy, r = cu*wd, cv_*h, r*wd; F = np.zeros((h, wd, 3), np.float32); n = 6; y, x_ = np.mgrid[0:h, 0:wd].astype(np.float32); R1 = math.hypot(wd, h)*.56
        for i in range(n):
            x = clamp(u+((i+.5)/n-.5)*w.SHUT/L); e = q5(x); Rr = math.exp(mixf(math.log(r), math.log(R1), e)); z = Rr/r; tx, ty = mixf(cx, wd/2, e), mixf(cy, h/2, e); rot = A.get('spin', .9)*e; co, si = math.cos(rot)/z, math.sin(rot)/z; a_ = warp(a, [[co, si, cx-co*tx-si*ty], [-si, co, cy+si*tx-co*ty]], wd, h)
            f_ = mixf(fl, 1., st(x*1.6)); g_ = an+rot; dx, dy = x_-tx, y-ty; p_, q_ = dx*math.cos(g_)+dy*math.sin(g_), (-dx*math.sin(g_)+dy*math.cos(g_))/f_; d = np.sqrt(p_*p_+q_*q_)/Rr; m = np.clip((1.-d)*Rr/2.+.5, 0, 1)*st(x/.18); zb = R1/Rr; rb = -(A.get('spin', .9))*(1-e); co, si = math.cos(rb)*zb**.62, math.sin(rb)*zb**.62; b_ = warp(b, [[co, si, wd/2-co*tx-si*ty], [-si, co, h/2+si*tx-co*ty]], wd, h); ring = np.exp(-((d-1)*Rr/(.004*h+.010*Rr))**2)*(1-x); m = m[..., None]; F += a_*(1-m)+b_*m+w.BLUE*ring[..., None]*1.2
        F /= n; return F if h == H else np.maximum(w.crisp(cv2.resize(F, (W, H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
    if kind == 'streak':                                                                  # A way: 0 sideways, 1 upright
        h = min(H, 1920); a = w.shown(X, f, h, 6); b = w.shown(Y, f, h, 6); up = A.get('way', 0); a, b = (a.transpose(1, 0, 2), b.transpose(1, 0, 2)) if up else (a, b); n = 5; F = np.zeros_like(a)
        for i in range(n): x = clamp(u+((i+.5)/n-.5)*w.SHUT/L); F += pull(a, b, x, A.get('dir', 1), np.random.default_rng(7).random(4096).astype(np.float32))
        F /= n; F = F.transpose(1, 0, 2).copy() if up else F; return F if h == H else np.maximum(w.crisp(cv2.resize(F, (W, H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
    if kind == 'whip':                                                                    # both pictures on one long wall, the lens is thrown along it
        h = min(H, 1920); wd = int(round(h*w.ASP)); a = w.shown(X, f, h, 6); b = w.shown(Y, f, h, 6); up = A.get('way', 0); d = A.get('dir', 1); n = 14; F = np.zeros((h, wd, 3), np.float32); L_ = [a, a[:, ::-1] if not up else a[::-1], b[:, ::-1] if not up else b[::-1], b]; l = wd if not up else h
        for i in range(n):
            x = clamp(u+((i+.5)/n-.5)*w.SHUT*1.6/L); p = 3*l*q5(x); k = min(2, int(p//l)); o = int(p-k*l); s = L_[k:k+2]; s = [q if d > 0 else (q[:, ::-1] if not up else q[::-1]) for q in s]; J = np.concatenate([s[0][:, o:], s[1][:, :o]], 1) if not up else np.concatenate([s[0][o:], s[1][:o]], 0); F += J if d > 0 else (J[:, ::-1] if not up else J[::-1])
        F /= n; return F if h == H else np.maximum(w.crisp(cv2.resize(F, (W, H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
    raise SystemExit('no such way: '+kind)
@njit(fastmath=True, cache=True)
def pull(A, B_, x, way, r):
    """Every line of the picture is held at a front that runs across; behind the front its last colour is pulled out into a line; then the lines run together as the next picture."""
    H, W = A.shape[:2]; F = np.empty_like(A)
    for y in range(H):
        k = y/H*41.; i = int(k); s = k-i; s = s*s*(3-2*s); n = r[i % 4096]*(1-s)+r[(i+1) % 4096]*s; n2 = r[(y//3) % 4096]; t = x*1.55-.55*(.75*n+.25*n2); t = min(1., max(0., t)); e1 = min(1., t/.56); e1 = e1*e1*(3-2*e1); e2 = min(1., max(0., (t-.40)/.60)); e2 = 1-(1-e2)**3; f1 = (1-e1)*(W+2)-1; f2 = W+1-e2*(W+2)
        for x_ in range(W):
            X = x_ if way > 0 else W-1-x_
            # the old picture up to f1, then its line; the new picture from f2 on, before it its line
            if X >= f2: p = X; src = B_
            elif X <= f1: p = X; src = A
            else:
                a = max(0, min(W-1, int(f1))); b = max(0, min(W-1, int(f2+1))); a = a if way > 0 else W-1-a; b = b if way > 0 else W-1-b; q = (X-f1)/max(1., f2-f1); m = min(1., max(0., (q-.35)/.3)); m = m*m*(3-2*m)*min(1., e2*6); g = 1+.35*(n2-.5)
                for c in range(3): F[y, x_, c] = (A[y, a, c]*(1-m)+B_[y, b, c]*m)*g
                continue
            p = p if way > 0 else W-1-p
            for c in range(3): F[y, x_, c] = src[y, p, c]
    return F
def clip(p, i, C={}):
    """Picture i (60 a second, 0 is the first) of a round thing: from the pictures of a room or from the prepared ones, light."""
    if p not in C: d = w.V3+'round/'+p; C[p] = sorted(d+'/'+x for x in os.listdir(d) if x[0] != '.')
    L = C[p]; k = L[min(max(int(round(i)), 0), len(L)-1)]
    if k not in C:
        old = [x for x in C if x.endswith('.avif')]; [C.pop(x) for x in old[:-8]]; C[k] = hdr.read(k)
    return C[k]
def rounds(sh, f, H, K):
    """Round things in one place."""
    q = sh.q; W = int(round(H*w.ASP)); L = q['round']; cuts = q['cuts']; t = f-sh.a; j = max(i for i, c in enumerate(cuts) if t >= c or i == 0); R0 = json.load(open(w.V3+'round.json')); n = 5 if H < 1300 else 7; F = np.zeros((H, W, 3), np.float32); wd = w.SHUT
    for i in range(n):
        x = t+((i+.5)/n-.5)*wd; k = max(a for a, c in enumerate(cuts) if x >= c or a == 0); name = L[k]; c = R0[name]; c0 = cuts[k]; c1 = cuts[k+1] if k+1 < len(cuts) else sh.b-sh.a; y = x-c0; I = clip(name, c.get('from', 0)+y*2.5*c.get('rate', 1.)); s = I.shape[1]/1080.
        rot = q.get('turn', .030)*x+.42*sum(w.type3.out5((x-cc)/5.)-1 if False else .55*(1-math.exp(-max(0., x-cc)/2.4)) for cc in cuts[1:] if x > cc); size = q.get('r', .40)*(1+.16*math.exp(-y/2.6)*(1 if k else 0)+.020*y/6.)*(1+.5*q5((x-(sh.b-sh.a)+q.get('dive', 0))/max(1, q.get('dive', 1))) if q.get('dive') else 1); R = size*W; an = math.radians(c.get('ang', 0)); up = math.radians(c.get('up', 0))+rot*c.get('way', 1)
        Rm = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); E = Rm(an)@np.diag([c['a']*s, c['b']*s])@Rm(-an)@Rm(up)/R; ctr = np.array([W/2, H*q.get('v', .47)]); o = np.array([c['x']*s, c['y']*s])-E@ctr; F += warp(I, np.hstack([E, o[:, None]]), W, H, cv2.INTER_CUBIC if np.linalg.det(E) < .7 else cv2.INTER_AREA)
    F = np.maximum(F/n, 0); y, x_ = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(x_-W/2, y-H*q.get('v', .47))/(q.get('r', .40)*W); m = np.clip((d-1.02)/.55, 0, 1)[..., None]; y_ = t-cuts[j]; F = F*(1-.62*m); ring = np.exp(-((d-(1.+.95*w.type3.out5(y_/7.)))/.018)**2)*math.exp(-y_/2.6); return F+w.BLUE*ring[..., None]*1.5
def scene(film, sh, f, H, K):
    if sh.kind == 'circles': return rounds(sh, f, H, K)
    from wrap import year
    return year.draw(film, sh, f, H, K)
