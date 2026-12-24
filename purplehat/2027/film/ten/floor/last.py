"""How a shoe is made here, in plain numbers (numpy only, no Blender). 1 unit = 1 cm, the heel at x = 0, the toe towards +x, y to the left, the ground at z = 0; everything describes a right shoe (its outer side is -y).
A shoe is a `Kit` of parts (points, faces, material). The upper is a surface over stations along the foot (rows run from the opening down to the sole); panels of leather are raised on it by their thickness, seams follow their edges, laces and stitches lie on it.
`bend` rolls the whole thing over the ball of the foot, and the leather creases there."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator as Pchip, CubicSpline, RegularGridInterpolator
from skimage.measure import find_contours
sm = lambda x, a=0., b=1.: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
nrm = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def grid(n, m, flip=False, wrap=False):
    q = np.arange(n*m).reshape(n, m)
    if wrap: q = np.vstack([q, q[:1]])
    f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); return f[:, ::-1] if flip else f
class Kit:
    def __init__(s, mats): s.mats = list(mats); s.V, s.F, s.M, s.UV, s.W, s.C, s.A, s.n = [], [], [], [], [], [], [], 0
    def add(s, V, F, mat, uv=None, w=None, c=None, a=None):
        """w: how freely a point swings (laces): 0 fixed, 1 the tip of a loop. c: where the leather folds to when the shoe bends (a vector per point). a: a number for the material (how far inside a panel of another colour)"""
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, int); F = np.c_[F, np.full(len(F), -1)] if F.shape[1] == 3 else F; s.V.append(V); s.F.append(np.where(F < 0, -1, F+s.n)); s.M.append(np.full(len(F), s.mats.index(mat)) if isinstance(mat, str) else np.asarray(mat)); s.UV.append(np.zeros((len(V), 2)) if uv is None else np.asarray(uv, float).reshape(-1, 2)); s.W.append(np.zeros(len(V)) if w is None else np.asarray(w, float).reshape(-1)); s.C.append(np.zeros((len(V), 3)) if c is None else np.asarray(c, float).reshape(-1, 3)); s.A.append(np.full(len(V), -9.) if a is None else np.asarray(a, float).reshape(-1)); s.n += len(V)
    def done(s, weld=()):
        """weld: materials whose halves meet on a middle line and become one skin there"""
        V, F, M = np.vstack(s.V), np.vstack(s.F), np.concatenate(s.M)
        if weld:
            on = np.zeros(len(V), bool); q = F[np.isin(M, [s.mats.index(w) for w in weld])]; on[q[q >= 0]] = True; i = np.nonzero(on)[0]; _, first, inv = np.unique(np.round(V[i], 3), axis=0, return_index=True, return_inverse=True); m = np.arange(len(V)); m[i] = i[first[inv.reshape(-1)]]; F = np.where(F >= 0, m[F], -1)
        return dict(V=V, F=F, M=M, UV=np.vstack(s.UV), W=np.concatenate(s.W), C=np.vstack(s.C), A=np.concatenate(s.A), mats=s.mats)

# ------------------------------------------------------------------ the last: what gives the shoe its shape
class Last:
    """K: length, and curves over x (0..1 of the length): wl, wm (half width outside, inside), c (middle), zf (the feather line, where upper and sole meet), ht (ridge of the instep), n (how square a section is), edge: opening as z over x (collar), gap: half width of the throat over x, corner: where the one becomes the other, end: where the throat ends."""
    def __init__(s, L, wl, wm, c, zf, ht, n, collar, gap, corner, end, back=None, x0=0., N=420, R=130):
        s.L, s.x0 = L, x0; th = lambda X: np.arccos(1-2*np.clip(np.asarray(X, float), 0, 1)); cu = lambda K: Pchip(th([k[0] for k in K]), [k[1] for k in K]); s.cur = {k: cu(v) for k, v in dict(wl=wl, wm=wm, c=c, zf=zf, ht=ht, n=n).items()}; s.th = th; s.back = back
        T = np.linspace(0, math.pi, 4000); X = (1-np.cos(T))/2; d = 1.+1.3*np.exp(-((X-end)/.02)**2)+.6*np.exp(-((X-corner)/.03)**2)+.35*np.sin(T); cd = np.r_[0, np.cumsum((d[1:]+d[:-1])/2)]; s.T = np.interp(np.linspace(0, cd[-1], N), cd, T); s.X = (1-np.cos(s.T))/2; s.N, s.R = N, R
        s.zc, s.gp, s.corner, s.end = Pchip([k[0] for k in collar], [k[1] for k in collar], extrapolate=True), Pchip([k[0] for k in gap], [k[1] for k in gap], extrapolate=True), corner, end; Q = np.linspace(0, math.pi/2, 500); s.side = {}
        for sd, key in ((1, 'wm'), (-1, 'wl')):
            P = np.empty((N, R, 3)); E = np.empty(N); A = np.empty((N, R)); H = np.empty(N)
            for i, (t, x) in enumerate(zip(s.T, s.X)):
                w, c_, zf_, ht_, n_ = max(float(s.cur[key](t)), 0), float(s.cur['c'](t)), float(s.cur['zf'](t)), float(s.cur['ht'](t)), float(s.cur['n'](t)); Y = w*np.maximum(np.cos(Q), 0)**(2/n_); Z = zf_+(ht_-zf_)*np.sin(Q)**(2/n_); a = np.r_[0, np.cumsum(np.hypot(np.diff(Y), np.diff(Z)))]
                qz = np.interp(min(float(s.zc(x)), ht_), Z, a); g = 0. if x >= end else float(s.gp(x))*math.sqrt(max(0, 1-max(0, 1-(end-x)*L/max(float(s.gp(x)), .1))**2)); qy = np.interp(-g, -Y, a); k = float(sm(np.array(x), corner-.045, corner+.03)); e = qz*(1-k)+qy*k if x < end else a[-1]
                u = np.linspace(0, 1, R); u = u**1.0; r = e*(1-u); P[i, :, 1] = c_+sd*np.interp(r, a, Y); P[i, :, 2] = np.interp(r, a, Z); P[i, :, 0] = x0+x*L; A[i] = e-r; E[i] = e; H[i] = a[-1]-e
            if back is not None: P[..., 0] += back(P[..., 0]-x0, P[..., 2])
            s.side[sd] = dict(P=P, A=A, E=E, H=H); s.side[sd]['N'] = s.normal(P, sd)
    def normal(s, P, sd):
        du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); n = np.cross(du, dv)*sd; n[0] = n[1]*[1, 0, 1]; n[-1] = n[-2]*[1, 0, 1]; n = nrm(n)                       # at heel and toe the two sides meet on one line
        c = (s.X >= s.end); n[c, 0, 1] = 0; return nrm(n)
    def at(s, sd, x, d, lift=0., field=None):
        """The point d cm below the edge of the opening at station x, and the normal there."""
        q = s.side[sd]; i = np.interp(x, s.X, np.arange(s.N)); P = q['P'] if field is None else field; out = []
        for A in (P, q['N']):
            a, b, k = A[int(i)], A[min(int(i)+1, s.N-1)], i % 1; r = np.interp(d, q['A'][int(i)], np.arange(s.R)); row = a*(1-k)+b*k; out.append(row[int(r)]*(1-r % 1)+row[min(int(r)+1, s.R-1)]*(r % 1))
        return out[0]+lift*nrm(out[1]), nrm(out[1])
def dist(P, g):
    """Distance in cm on the surface P to the line where the field g is 0 (positive inside)."""
    a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); gu, gv = np.gradient(g); E, F, G = (a*a).sum(-1), (a*b).sum(-1), (b*b).sum(-1); D = np.maximum(E*G-F*F, 1e-3*E*G+1e-12); m = np.sqrt(np.maximum((G*gu*gu-2*F*gu*gv+E*gv*gv)/D, 1e-8)); return g/m
def lines(P, N, f, level, keep=None, minlen=1.):
    """The lines on a surface where f = level, as (points, normals)."""
    n, m = f.shape; ip = [RegularGridInterpolator((np.arange(n), np.arange(m)), np.concatenate([P, N], -1)[..., k]) for k in range(6)]; out = []
    kp = RegularGridInterpolator((np.arange(n), np.arange(m)), np.asarray(keep, float)) if keep is not None else None
    for c in find_contours(f, level):
        Q = np.stack([g(c) for g in ip], 1); ok = np.ones(len(c), bool) if kp is None else kp(c) > .5; i = 0
        while i < len(c):
            if not ok[i]: i += 1; continue
            j = i
            while j < len(c) and ok[j]: j += 1
            q = Q[i:j]; i = j
            if len(q) > 4 and np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1).sum() > minlen: out.append((q[:, :3], nrm(q[:, 3:])))
    return out
def resample(P, N, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = max(int(d[-1]/step), 1); u = np.linspace(0, d[-1], k+1); f = lambda A: np.stack([np.interp(u, d, A[:, i]) for i in range(3)], 1); return f(P), nrm(f(N)), u
def stitches(kit, L, mat='thread', pitch=.30, r=.036, fill=.74, lift=.012, seg=6):
    """Each stitch a short thread that dives in at both ends."""
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); prof = np.array([0, .10, .3, .5, .7, .90, 1.]); rad = np.array([.35, .85, 1, 1, 1, .85, .35]); hh = np.array([-1.4, .1, .75, .95, .75, .1, -1.4]); V, F = [], []; f0 = grid(seg, len(prof), wrap=True); b = 0
    for P, N in L:
        P, N, u = resample(P, N, pitch)
        for i in range(len(P)-1):
            p, q, n = P[i], P[i+1], nrm(N[i]+N[i+1]); t = q-p; m = (p+q)/2; t = t*fill; s = nrm(np.cross(t, n)); c = m-t/2+t*prof[:, None]+n*(lift+hh[:, None]*r); V.append((c[None]+(rad*r)[None, :, None]*(np.cos(a)[:, None, None]*s*1.15+np.sin(a)[:, None, None]*n)).reshape(-1, 3)); F.append(f0+b); b += seg*len(prof)
    if V: kit.add(np.vstack(V), np.vstack(F), mat)
def strap(kit, P, N, w, th, mat, w0=None, seg=16, sq=3.2, uvo=0., twist=None):
    """A flat band (a lace, a strap) along P with N as its upper side; w, th: half width, half thickness, numbers or one per point."""
    P, N = np.asarray(P, float), np.asarray(N, float); T = nrm(np.gradient(P, axis=0)); S = nrm(np.cross(T, N)); N = np.cross(S, T); n = len(P); w, th = np.broadcast_to(np.asarray(w, float), n), np.broadcast_to(np.asarray(th, float), n); a = np.linspace(0, 2*math.pi, seg, endpoint=False); ca, sa = np.cos(a), np.sin(a); e = 2/sq; cx, cy = np.sign(ca)*np.abs(ca)**e, np.sign(sa)*np.abs(sa)**(e*1.15)
    V = P[None]+S[None]*(w[None]*cx[:, None])[..., None]+N[None]*(th[None]*cy[:, None])[..., None]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv = np.stack(np.broadcast_arrays(d[None]+uvo, w[None]*cx[:, None]), -1); W = np.zeros(n) if w0 is None else np.asarray(w0, float); b = kit.n; kit.add(V, grid(seg, n, wrap=True, flip=True), mat, uv, np.broadcast_to(W[None], (seg, n)))
    for j, fl in ((0, False), (n-1, True)):                                                      # the ends
        q = V[:, j]; o = q.mean(0); F = [(i, (i+1) % seg, seg) for i in range(seg)]; kit.add(np.vstack([q, o]), [f[::-1] if fl else f for f in F], mat, None, np.full(seg+1, W[j]))
def torus(kit, c, n, R, r, mat, A=20, B=10, flat=1.):
    n = nrm(np.asarray(n, float)); u = nrm(np.cross(n, [0, 1., .1])); v = np.cross(n, u); a, b = np.linspace(0, 2*math.pi, A, endpoint=False), np.linspace(0, 2*math.pi, B, endpoint=False); ring = np.cos(a)[:, None]*u+np.sin(a)[:, None]*v; V = c+ring[:, None]*(R+r*np.cos(b))[None, :, None]+n*(flat*r*np.sin(b))[None, :, None]; q = np.arange(A*B).reshape(A, B); F = np.stack([q, np.roll(q, -1, 0), np.roll(np.roll(q, -1, 0), -1, 1), np.roll(q, -1, 1)], -1).reshape(-1, 4); kit.add(V, F, mat)
def disc(kit, c, n, r, mat, seg=12):
    n = nrm(np.asarray(n, float)); u = nrm(np.cross(n, [0, 1., .1])); v = np.cross(n, u); a = np.linspace(0, 2*math.pi, seg, endpoint=False); kit.add(np.vstack([c+r*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v), c]), [(i, (i+1) % seg, seg) for i in range(seg)], mat)
def bez(K, n=40):
    K = np.asarray(K, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1)**.5)]; return CubicSpline(d, K, axis=0)(np.linspace(0, d[-1], n))

# ------------------------------------------------------------------ the sole
def outline(last, extra=0., n=300):
    """The feather line seen from above, closed: heel, inside, toe, outside. Returns points and outward normals."""
    t = np.linspace(0, math.pi, n); x = last.x0+(1-np.cos(t))/2*last.L; c = last.cur['c'](t); a = np.stack([x, c+np.maximum(last.cur['wm'](t), 0)], 1); b = np.stack([x, c-np.maximum(last.cur['wl'](t), 0)], 1); P = np.vstack([a, b[-2:0:-1]]); d = np.roll(P, -1, 0)-np.roll(P, 1, 0); N = nrm(np.stack([-d[:, 1], d[:, 0]], 1)); k = np.array([1, 2, 3, 2, 1.])/9; N = nrm(sum(w*np.roll(N, j, 0) for w, j in zip(k, range(-2, 3)))); return P, N
def wall(kit, last, prof, top, bot, mats, cut=None):
    """The side of a sole: prof = [(outwards, height 0..1 or ('t'/'b', cm)), ...] from below to above."""
    P, N = outline(last); n, m = len(P), len(prof); V = np.empty((n, m, 3)); x = P[:, 0]; zt, zb = top(x), bot(x)
    for j, (o, h) in enumerate(prof): z = zt+h[1] if isinstance(h, tuple) and h[0] == 't' else zb+h[1] if isinstance(h, tuple) else zb+(zt-zb)*h; V[:, j, :2] = P+N*o; V[:, j, 2] = z
    F = grid(n, m, wrap=True, flip=False); per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0)-P, axis=1))][:n]; M = np.array([kit.mats.index(q) for q in mats]); kit.add(V, F, np.tile(M, n), np.stack([np.repeat(per, m).reshape(n, m), V[..., 2]], -1)); return P, N, V
def bottom(kit, last, off, bot, tread, mat, n=300, m=110, x_=None):
    """Seen from below: tread(x, y) = how deep the pattern is cut."""
    t = np.linspace(0, math.pi, n); L = last.L; x = last.x0+(1-np.cos(t))/2*L; c = last.cur['c'](t); a, b = c+np.maximum(last.cur['wm'](t), 0), c-np.maximum(last.cur['wl'](t), 0); u = np.linspace(0, 1, m); u = u*u*(3-2*u)*.4+u*.6; Y = b[:, None]+(a-b)[:, None]*u; X = np.repeat(x[:, None], m, 1); cx = last.x0+L/2; k = 1+2*off/L; X = cx+(X-cx)*k; w = np.maximum((a-b)/2, .05); Y = c[:, None]+(Y-c[:, None])*(1+off/w[:, None]); edge = np.minimum(u, 1-u)[None]*2*w[:, None]; ex = np.minimum(X-X.min(), X.max()-X); d = tread(X, Y)*sm(np.minimum(edge, ex), .15, .45); kit.add(np.stack([X, Y, bot(X)+d], -1), grid(n, m, flip=False), mat)

# ------------------------------------------------------------------ rolling over the ball
def bend(V, a, xb, b=3.2, zn=.7, crease=None):
    """The heel lifts by a (radians), the toes stay flat on the ground. xb: the ball of the foot."""
    if abs(a) < 1e-5: return V
    k = a/(2*b); s = np.clip(xb+b-V[:, 0], 0, None); q = np.minimum(s, 2*b); r = s-q; p = k*q; h = V[:, 2]-zn; X = np.where(s > 0, xb+b-np.sin(p)/k-r*np.cos(p), V[:, 0]); Z = zn+(1-np.cos(p))/k+r*np.sin(p); return np.stack([X+h*np.sin(p), V[:, 1], Z+h*np.cos(p)], 1)

# ------------------------------------------------------------------ for all the others
def skin(k, s, sd, h, depth, mat, lining, crease=None, panel=None, rim=8, edge=None):
    """Upper, lining and the round edge between them on one side. h: how far the outside stands off the last, depth: the inside."""
    S = s.side[sd]; P, N, A = S['P'], S['N'], S['A']; al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]; uv = np.stack([np.repeat(al[:, None], s.R, 1), A], -1); O = P+N*np.broadcast_to(h, A.shape)[..., None]; k.add(O, grid(s.N, s.R, flip=sd < 0), mat, uv, None, None if crease is None else N*crease[..., None], panel); S['O'] = O
    nm = int((s.X < s.end-.001).sum()); I = (P-N*np.broadcast_to(depth, A.shape)[..., None])[:nm]; e0, e1 = O[:nm, 0], I[:, 0]; up = nrm(P[:nm, 0]-P[:nm, 3]); mid, hf = (e0+e1)/2, (e0-e1)/2; ph = np.linspace(0, math.pi, rim); r = mid[:, None]+hf[:, None]*np.cos(ph)[None, :, None]+up[:, None]*(np.linalg.norm(hf, axis=1)[:, None]*np.sin(ph)[None])[..., None]; k.add(r, grid(nm, rim, flip=sd > 0), edge or mat, np.stack([np.repeat(al[:nm, None], rim, 1), np.repeat(ph[None]*.2, nm, 0)], -1)); k.add(I, grid(nm, s.R, flip=sd > 0), lining, uv[:nm]); return O
def rise(d, r=.12): return np.sqrt(np.clip(1-(1-np.clip(d/r, 0, 1))**2, 0, 1))
def bed(k, s, z, mat, inset=.1, n=120, m=24, off=0.):
    tt = np.linspace(0, math.pi, n); x = s.x0+(1-np.cos(tt))/2*s.L; c = s.cur['c'](tt); a, b = np.maximum(s.cur['wm'](tt)-inset, 0), np.maximum(s.cur['wl'](tt)-inset, 0); v = np.linspace(-1, 1, m); X = np.repeat(x[:, None], m, 1); Y = c[:, None]+np.where(v > 0, a[:, None], b[:, None])*v; V = np.stack([X, Y, z(X, v[None])], -1); k.add(V, grid(n, m, flip=True), mat, np.stack([X, Y], -1)); return V
def put_mark(k, M, W, f, mat, id_=0):
    """The mark, W cm wide, laid on anything: f(a, b) says where a point of it lies."""
    for V, F, kind in M: V = np.asarray(V)*W; k.add(np.array([f(a, b) for a, b in V]), [t for q in F for t in ([q] if len(q) == 3 else [(q[0], q[i], q[i+1]) for i in range(1, len(q)-1)])], mat, a=np.full(len(V), -100.-id_))
def heel_block(k, s, x1, top, bot, off, mat, layers=1, front=.5, taper=.0):
    """A stacked heel under the back of the sole."""
    P, N = outline(s, n=300); m = P[:, 0] < x1; i = np.nonzero(m)[0]; a = i[i < 299]; b = i[i >= 299]; Q = np.vstack([(P+N*off)[b], (P+N*off)[a]]); p, q = Q[-1], Q[0]; t = np.linspace(0, 1, 24)[1:-1, None]; fr = p+(q-p)*t; fr[:, 0] -= front*np.sin(np.pi*t[:, 0]); Q = np.vstack([Q, fr]); c = Q.mean(0); hs = []
    for j in range(layers): a0, a1 = j/layers, (j+1)/layers; e = .025/layers*1.6; hs += [(a0+.0001, .02), (a0+e, 0), (a1-e, 0), (a1-.0001, .02)]
    n = len(Q); V = np.empty((n, len(hs), 3))
    for j, (h, i_) in enumerate(hs): d = nrm(Q-c); kq = 1-taper*(1-h); V[:, j, :2] = c+(Q-c)*kq-d*i_; V[:, j, 2] = bot+(top(Q[:, 0])-bot)*h
    k.add(V, grid(n, len(hs), wrap=True), mat); lo = V[:, 0]; k.add(np.vstack([lo, lo.mean(0)]), [((i+1) % n, i, n) for i in range(n)], mat)
def curved(V, phi, x0=0., x1=40., n=800):
    """Lay a flat shoe on a curved line: phi(x) = how steep the ground under the foot is at x (radians); the toe stays."""
    x = np.linspace(x1, x0, n); p = phi(x); d = np.abs(np.diff(x, prepend=x[0])); X, Z = x1-np.cumsum(np.cos(p)*d), np.cumsum(np.sin(p)*d); f = lambda a: np.interp(-V[:, 0], -x, a); q = f(p); return np.stack([f(X)+V[:, 2]*np.sin(q), V[:, 1], f(Z)+V[:, 2]*np.cos(q)], 1)
