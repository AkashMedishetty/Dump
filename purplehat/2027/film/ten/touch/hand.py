"""The hand of "Please touch." A right hand, life size, with nails, creases, fingerprints, tendons, and a white shirt cuff; every finger can be bent.
The bare shape and its joints (rig.npz) are the MIT-licensed generic hand of the WebXR input profiles (Copyright (c) 2019 Amazon); everything that makes it look like skin is worked out here.
Own space in cm: y along the fingers, z out of the back of the hand, the thumb at -x. A pose: finger -> degrees of bending."""
import os, math, functools, numpy as np, bpy
from ten.kit import *
from remember.things import shape_anim, uvs
HERE = os.path.dirname(os.path.abspath(__file__)); G_ = np.array([[0, 0, 1.], [0, -1., 0], [1., 0, 0]])*100
FI = dict(I=5, M=10, R=15, P=20); ORDER = 'IMRP'
NAIL = dict(T=(1.36, 1.50), I=(1.06, 1.24), M=(1.10, 1.30), R=(1.02, 1.22), P=(.84, .98))          # width, length
# finger: (knuckle, middle joint, last joint, sideways towards the thumb); T: (base bend, base away from the palm, knuckle, last joint); W: (wrist bend back, wrist sideways)
REST = dict(I=(14, 22, 10, 2), M=(18, 27, 13, 0), R=(22, 31, 15, -1), P=(24, 32, 16, -5), T=(6, 0, 10, 14), W=(8, 4))
POINT = dict(I=(6, 14, 8, 0), M=(48, 66, 34, 0), R=(58, 74, 40, 1), P=(62, 74, 40, 1), T=(20, -6, 26, 34), W=(14, 3))
FLICK = dict(I=(22, 34, 22, 0), M=(46, 60, 32, 0), R=(56, 68, 36, 1), P=(60, 68, 36, 1), T=(16, -4, 22, 30), W=(16, 3))
OPEN = dict(I=(-3, 5, 3, 7), M=(-2, 6, 3, 0), R=(-2, 7, 4, -4), P=(-3, 8, 4, -9), T=(-6, 6, 0, -4), W=(16, 0))
STROKE = dict(I=(10, 14, 7, 4), M=(13, 17, 8, 0), R=(15, 18, 9, -3), P=(15, 18, 9, -9), T=(0, 4, 6, 8), W=(18, 0))
HOVER = dict(I=(6, 24, 14, 6), M=(8, 26, 15, 0), R=(8, 27, 15, -4), P=(4, 26, 15, -11), T=(4, 4, 10, 16), W=(20, 2))
FIST = dict(I=(52, 64, 34, 0), M=(56, 68, 36, 0), R=(58, 70, 36, 1), P=(60, 70, 36, 2), T=(26, -8, 22, 28), W=(10, 0))
def blend(a, b, u): return {k: tuple(mix(x, y, u) for x, y in zip(a[k], b[k])) for k in a}

def _sub(P, W, F, keep=.0):
    """Every triangle becomes four; the new shape is rounded, joint weights go along."""
    from scipy.sparse import coo_matrix
    E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); n, m = len(P), len(F); a, b, c = inv[:m]+n, inv[m:2*m]+n, inv[2*m:]+n
    P2, W2 = np.vstack([P, P[u].mean(1)]), np.vstack([W, W[u].mean(1)]); F2 = np.vstack([np.c_[F[:, 0], a, c], np.c_[F[:, 1], b, a], np.c_[F[:, 2], c, b], np.c_[a, b, c]]); return P2, W2, F2
def _lap(n, F):
    from scipy.sparse import coo_matrix, diags
    i = np.r_[F[:, 0], F[:, 1], F[:, 2], F[:, 1], F[:, 2], F[:, 0]]; j = np.r_[F[:, 1], F[:, 2], F[:, 0], F[:, 0], F[:, 1], F[:, 2]]; A = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); A.data[:] = 1; return diags(1/np.asarray(A.sum(1)).ravel()) @ A
def _round(P, F, k=6, a=.55, b=-.57):
    L = _lap(len(P), F)
    for _ in range(k): P = P+a*(L @ P-P); P = P+b*(L @ P-P)
    return P
def normals(P, F):
    n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); N = np.zeros_like(P)
    for k in range(3): N[:, 0] += np.bincount(F[:, k], n[:, 0], len(P)); N[:, 1] += np.bincount(F[:, k], n[:, 1], len(P)); N[:, 2] += np.bincount(F[:, k], n[:, 2], len(P))
    return N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
def gs(x, w): return np.exp(-(x/w)**2)
def st(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def poly_dist(Q, K):
    """Distance from points (n, 2) to a line of points."""
    K = np.asarray(K, float); d = np.full(len(Q), 1e9)
    for a, b in zip(K[:-1], K[1:]): e = b-a; t = np.clip(((Q-a) @ e)/(e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(Q-a-t[:, None]*e, axis=1))
    return d
@functools.lru_cache(4)
def base(level):
    """The finished skin at rest: points, weights, faces, what the shader wants to know at every point, the nails, the joints."""
    q = np.load(HERE+'/rig.npz'); P, W, F = q['P']@G_.T, q['W'].astype(float), q['F'].astype(int); J = q['J'].astype(float); JP = J[:, :, 3]@G_.T; JR = np.einsum('ij,njk->nik', G_/100, J[:, :, :3])
    P = _round(P, F, 3)
    for i in range(level): P, W, F = _sub(P, W, F); P = _round(P, F, 5 if i < 2 else 3); L = _lap(len(P), F); W = L @ W if i < 3 else W
    # the rim of the wrist is open: take it a little further into the cuff
    N = normals(P, F); n = len(P); D = np.zeros(n); crease, fp, pad, red, dark = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n); g = np.random.default_rng(5); nails = []; later = []; carve = np.zeros((n, 3)); palmar = st(-N[:, 2], -.25, .45)
    for k, a in dict(FI, T=0).items():
        if k == 'T': ids = [1, 2, 3, 4]
        else: ids = [a+1, a+2, a+3, a+4]
        C = JP[ids]; seg = np.diff(C, axis=0); ln = np.linalg.norm(seg, axis=1); cum = np.r_[0, np.cumsum(ln)]; best = np.full(n, 1e9); S = np.zeros(n); foot = np.zeros((n, 3))
        for i in range(3):
            e = seg[i]/ln[i]; t = (P-C[i]) @ e; t = np.clip(t, -9 if i == 0 else 0, 9 if i == 2 else ln[i]); f_ = C[i]+t[:, None]*e; d = np.linalg.norm(P-f_, axis=1); m = d < best; best[m] = d[m]; S[m] = cum[i]+t[m]; foot[m] = f_[m]
        X = np.stack([np.interp(S, cum[:3]+[.5, 0, 0], [JR[ids[q_]][i, 0] for q_ in range(3)]) for i in range(3)], 1); Y = np.stack([np.interp(S, cum[:3]+[.5, 0, 0], [JR[ids[q_]][i, 1] for q_ in range(3)]) for i in range(3)], 1); d = P-foot; x_, y_ = (d*X).sum(1), (d*Y).sum(1); phi = np.arctan2(x_, y_); dor = st(np.cos(phi), .05, .75); pal = st(-np.cos(phi), .0, .7); lat = np.abs(np.sin(phi))**1.5
        w = W[:, ids[0]:ids[0]+4].sum(1) if k != 'T' else W[:, 2:5].sum(1)*1.; w = st(w, .35, .9); s1, s2, s3 = cum[1], cum[2], cum[3]; r_ = 1. if k != 'P' else .85; wob = .035*np.sin(x_*7+a)+.02*np.sin(x_*17+2*a)
        if k == 'T': s_mcp, pj, dj = cum[1], None, s2
        else: pj, dj = s1, s2
        for c, A in ((pj, 1.), (dj, .62)):
            if c is None: continue
            u = S-c; D += w*r_*(.060*A*lat*gs(u, .60)+.050*A*dor*gs(u+.05, .42)); red += w*gs(u, .5)*dor*.9
            for j, o in enumerate(np.array([-.42, -.27, -.13, .02, .16, .31, .46])*(1 if A == 1 else .72)):                       # skin folds on the back of the joint
                q_ = u-o*(1+.35*np.abs(np.sin(phi)))-wob*.45; v = gs(q_, .034)*gs(o, .42)*dor*w*A; D -= .030*v; crease += v*.75
            for o, A2 in ((-.10, 1.), (.09, .75)) if A == 1 else ((0, .9),): v = gs(u-o-wob*.7-.05*np.cos(phi*2), .036)*pal*w*A2; D -= .055*v; crease += v
            D -= .03*w*pal*gs(u, .22)
        if k != 'T': D -= .045*w*gs(S-(s1*.60), .55)*(.4+.6*lat); D -= .03*w*gs(S-(s1+s2)/2, .42)*(.5+.5*lat); v = gs(S-s1*.42-wob, .04)*pal*st(S, .5, 1.2)*w; D -= .05*v; crease += v
        for a_, b_, A in ((s1, s2, .050), (s2, s3+.6, .035)): D += w*pal*A*np.sin(np.pi*np.clip((S-a_)/(b_-a_), 0, 1))
        end = (S[(w > .8)]).max(); red += w*st(S, end-1.5, end-.2)*.8                          # the fingertips are rosier
        # prints on the last pad: a loop
        b_, a_ = S-(end-1.25), x_+.0; a2 = a_+.45*np.minimum(b_, 0)*(.6+.4*np.sin(a)); ph = np.hypot(a2*1.0, np.maximum(b_, 0)*.92)+.10*np.sin(a_*2.1+b_*1.7+a)+.05*np.sin(b_*5+a); m = (w > .5) & (S > s2-.1); fp[m] = ph[m]; pad = np.maximum(pad, w*pal*st(S, s2+.05, s2+.4)); m2 = (w > .5) & (S <= s2-.1); fp[m2] = (S+.22*np.sin(x_*2.5))[m2]; pad = np.maximum(pad, .55*w*pal*st(S, .8, 1.4))
        later.append((k, w, S, s2, end, ids, C, seg, ln))
        if k != 'T':                                                                             # knuckle and tendon on the back of the hand
            kp = C[0]; back_ = st(N[:, 2], .1, .7); wr = np.array([kp[0]*.33+.25, -6.2, 0]); q2 = P[:, :2]; D += back_*(.10 if k in 'IM' else .075)*gs(np.linalg.norm(q2-kp[:2]-[0, .05], axis=1), .72); red += back_*gs(np.linalg.norm(q2-kp[:2], axis=1), .8)*.8; t = np.clip((q2[:, 1]-kp[1])/(wr[1]-kp[1]), 0, 1); D += back_*.050*gs(poly_dist(q2, [kp[:2], wr[:2]]), .17)*st(t, .08, .3)*(1-.7*t)
            for o in (-.28, -.10, .10, .28): v = gs(q2[:, 1]-kp[1]-o-.05*np.sin(q2[:, 0]*6+a+o*9), .035)*gs(q2[:, 0]-kp[0], .55)*back_; D -= .014*v; crease += .35*v
    back_ = st(N[:, 2], .15, .7)
    for K in ([(-2.3, -.6), (-1.7, -2.2), (-1.5, -4.0), (-.6, -6.2)], [(2.1, .6), (1.6, -1.4), (.9, -2.8), (1.0, -4.6), (1.5, -7)], [(-.2, .6), (.35, -1.2), (.9, -2.8)], [(3.2, -.8), (2.5, -2.2), (1.6, -3.4)]): D += back_*.030*gs(poly_dist(P[:, :2]+.10*np.stack([np.sin(P[:, 1]*2.2), np.sin(P[:, 0]*1.7)], 1), K), .17)
    pm = st(-N[:, 2], .0, .55); warp = P[:, :2]+.05*np.stack([np.sin(P[:, 1]*5), np.sin(P[:, 0]*4+1)], 1)
    for K, A in (([(3.9, .9), (2.6, 1.5), (1.0, 1.9), (-.4, 2.6), (-.9, 3.1)], 1.), ([(3.6, -.9), (2.0, .3), (.2, .9), (-1.6, 1.2), (-2.6, 1.5)], .9), ([(-2.6, 1.4), (-1.4, .7), (-.5, -.7), (-.2, -2.4), (-.5, -4.2)], 1.), ([(1.0, -4.4), (1.1, -2.6), (.9, -1.2)], .45), ([(2.2, -4.6), (0., -4.9), (-1.8, -4.6)], .7), ([(2.3, -5.1), (0., -5.4), (-1.8, -5.0)], .6)): d = poly_dist(warp, K); v = gs(d, .05)*pm*A; D += -.045*v-.022*A*pm*gs(d, .25); crease += .55*v
    pad = np.maximum(pad, .4*pm*(1-st(np.maximum(crease, 0), .1, .6))); m = (fp == 0); fp[m] = (P[:, 1]+.25*np.sin(P[:, 0]*1.3)+.35*P[:, 0]*np.sin(P[:, 1]*.6))[m]
    P0 = P; P = P+N*D[:, None]                                                               # the nails: plates of their own, let into the finished skin
    for k, w, S, s2, end, ids, C, seg, ln in later:
        nw, nl = NAIL[k]; l = ids[2]; ex, ey, ez = JR[l][:, 0], JR[l][:, 1], -JR[l][:, 2]; ez = seg[2]/ln[2]; ey = ey-ez*(ey @ ez); ey /= np.linalg.norm(ey); ex = np.cross(ez, ey)*1.; ex *= np.sign(ex @ JR[l][:, 0]); top_ = end-.015; t0 = top_-nl; c0 = C[2]+ez*(t0-s2); mm = (w > .7) & (S > s2-.2); Q = P[mm]-c0; near_ = np.abs(Q @ ez-nl*.5) < nl*.4; c0 = c0+ex*((Q[near_] @ ex).max()+(Q[near_] @ ex).min())/2; Q = P[mm]-c0; qx, qy, qz = Q @ ex, Q @ ey, Q @ ez
        U, V = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(0, 1, 45)); half = nw/2*(np.where(V < .34, np.sqrt(np.clip(1-np.clip((.34-V)/.34, 0, 1)**2.6, 0, 1))**.9*.98+.02, 1.))*np.where(V > .84, np.sqrt(np.clip(1-np.clip((V-.84)/.23, 0, 1)**2.5, 0, 1)), 1.); PX = U*half; PZ = V*nl
        from scipy.interpolate import griddata
        dd = qy > 0; H = griddata(np.c_[qx[dd], qz[dd]], qy[dd], (np.zeros(45), np.clip(np.linspace(0, nl, 45), None, nl-.18)), 'linear'); z_ = np.linspace(0, 1, 45); co = np.polyfit(z_[:38], H[:38], 2); ridge = np.polyval(co, z_)-.045*st(z_, .72, 1.)-.022+.03*(1-st(z_, 0, .22))*-1; R_ = nw*.60; PY = ridge[:, None]-(R_-np.sqrt(np.maximum(R_**2-PX**2, 1e-4)))*1.0; O = c0+PX[..., None]*ex+PY[..., None]*ey+PZ[..., None]*ez; nv = O.reshape(-1, 3); nf = [(i*41+j, i*41+j+1, (i+1)*41+j+1, (i+1)*41+j) for i in range(44) for j in range(40)]
        stiff = (st(S, t0-.55, t0-.12)*st(w, .5, .8))[:, None]; hot = np.zeros(25); hot[l] = 1; W = W*(1-stiff)+hot*stiff                          # the skin round the nail does not bend
        nails.append((k, nv, nf, np.c_[U.ravel(), V.ravel()], l, ey))
        v = np.clip(qz/nl, 0, 1); hh = nw/2*np.where(v < .34, np.sqrt(np.clip(1-np.clip((.34-v)/.34, 0, 1)**2.6, 0, 1)), 1.)*np.where(v > .84, np.sqrt(np.clip(1-np.clip((v-.84)/.23, 0, 1)**2.5, 0, 1)), 1.); ed = np.where(qz < 0, -np.hypot(qx/1.0, qz), 0); ed = np.where(qz >= 0, hh-np.abs(qx), ed); ed = np.where((qz >= 0) & (qz < .34*nl), np.minimum(ed, (hh-np.abs(qx))*.8+0), ed); py = np.interp(np.clip(qz, 0, nl), np.linspace(0, nl, 45), ridge)-(R_-np.sqrt(np.maximum(R_**2-np.clip(qx, -nw/2, nw/2)**2, 1e-4))); ins = st(ed, -.015, .035)*(qy > 0)*st(nl*.97-qz, 0, .10); fold = gs(ed+.075, .085)*(qy > -.1)*st(nl*.93-qz, 0, .25)*st(qz, -.35, -.1)
        idx = np.nonzero(mm)[0]; carve[idx] += (ey*((np.minimum(py-.030-qy, 0)*ins)[:, None]))+ey*(np.clip(py+.030-qy, 0, .07)*np.minimum(fold, 1)*st(nw/2+.16-np.abs(qx), 0, .1)*.9)[:, None]; crease[idx] += .55*gs(ed+.0, .035)*(qy > 0)*st(nl*.95-qz, 0, .1); red[idx] += .5*gs(ed+.09, .10)*(qy > 0)
    P2, P = P+carve, P0; slim = st(-P[:, 1], 3.2, 5.4)[:, None]*np.array([.09, 0, .20]); P2 = P2-(P2-np.array([.60, 0, 2.90]))*slim; att = dict(crease=np.clip(crease, 0, 1), fp=fp, pad=np.clip(pad, 0, 1), red=np.clip(red, 0, 1), palm=palmar); return P2, W, F, att, nails, JP, JR

def frames_(p):
    """The movement of every joint for a pose, as 4 x 4 matrices that act on points at rest; and the forearm."""
    JP, JR = _joints(); M = [np.eye(4) for _ in range(25)]
    def rot(c, axis, deg): a = math.radians(deg); R = np.array(Matrix.Rotation(a, 3, Vector(axis))); m = np.eye(4); m[:3, :3] = R; m[:3, 3] = c-R@c; return m
    for k, a in FI.items():
        b1, b2, b3, sp = p[k]; cup = dict(I=0, M=0, R=.05, P=.12)[k]*max(b1, 0); T = rot(JP[a], JR[a][:, 0], -cup); M[a] = T; T = T @ rot(JP[a+1], JR[a+1][:, 1], sp) @ rot(JP[a+1], JR[a+1][:, 0], -b1); M[a+1] = T; T = T @ rot(JP[a+2], JR[a+2][:, 0], -b2); M[a+2] = T; T = T @ rot(JP[a+3], JR[a+3][:, 0], -b3); M[a+3] = M[a+4] = T
    c1, c2, b2, b3 = p['T']; T = rot(JP[1], JR[1][:, 0], -c1) @ rot(JP[1], JR[1][:, 1], c2); M[1] = T; T = T @ rot(JP[2], JR[2][:, 0], -b2); M[2] = T; T = T @ rot(JP[3], JR[3][:, 0], -b3); M[3] = M[4] = T; f1, f2 = p.get('W', (0, 0)); c = WR; arm = rot(c, (0, 0, 1), f2) @ rot(c, (1, 0, 0), -f1); return np.array(M), arm
@functools.lru_cache(1)
def _joints(): q = np.load(HERE+'/rig.npz'); J = q['J'].astype(float); return J[:, :, 3]@G_.T, np.einsum('ij,njk->nik', G_/100, J[:, :, :3])
def skinned(P, W, p):
    M, arm = frames_(p); H = np.c_[P, np.ones(len(P))]; Q = np.einsum('ni,ijk,nk->nj', W, M[:, :3], H, optimize=True); f1, f2 = p.get('W', (0, 0)); u = 1-st(P[:, 1], -6.6, -1.6); far = 1-st(P[:, 1], -4.8, -3.2)        # the wrist bends over five centimetres, every ring of it a little more than the one before
    V = Q*(1-far)[:, None]+P*far[:, None]-WR; a = np.radians(-f1*u); c, s_ = np.cos(a), np.sin(a); V = np.stack([V[:, 0], V[:, 1]*c-V[:, 2]*s_, V[:, 1]*s_+V[:, 2]*c], 1); a = np.radians(f2*u); c, s_ = np.cos(a), np.sin(a); return np.stack([V[:, 0]*c-V[:, 1]*s_, V[:, 0]*s_+V[:, 1]*c, V[:, 2]], 1)+WR
WR = np.array([.7, -4.6, 2.90])
def pad_point(p, k='I', back=.75, out=.62):
    """Where the pad of a finger is in the hand's own space, and the way the pad looks."""
    JP, JR = _joints(); a = dict(FI, T=0)[k]; tip = JP[a+4]; e = JP[a+4]-JP[a+3]; e = e/np.linalg.norm(e); y = JR[a+3][:, 1]; y = y-e*(y @ e); y /= np.linalg.norm(y); M = frames_(p)[0][a+3]; q = tip-e*(back-.55)-y*out; return (M @ np.r_[q, 1])[:3], -(M[:3, :3] @ y)
def at_tip(p, R, target, k='I', back=.75, out=.62):
    """Where the hand has to be so that the pad of finger k lies on the target. R: how the hand is turned (Matrix 4 x 4)."""
    q, _ = pad_point(p, k, back, out); return Matrix.Translation(Vector(target)-(R.to_3x3() @ Vector(q))) @ R
def turned(yaw=0., pitch=0., roll=0.):
    """Fingers along +y and palm down at (0, 0, 0). pitch: fingertips up; roll: turn about the fingers; yaw: about z."""
    r = math.radians; return Matrix.Rotation(r(yaw), 4, 'Z') @ Matrix.Rotation(r(pitch), 4, 'X') @ Matrix.Rotation(r(roll), 4, 'Y')

def skin(name='t-skin', a='#B4764D', b_='#8A5133', palm='#DDA382', tint='#B85A3C'):
    m, k = fresh(name, a, rough=.44, spec=.42, sss=1., sss_radius=(1., .36, .18))
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; b.inputs['Subsurface Scale'].default_value = .11; b.inputs['Subsurface Weight'].default_value = .55
    def at(n): q = N('ShaderNodeAttribute'); q.attribute_name = n; return q
    P = at('rest').outputs['Vector']; cr, fp, pad, red, pl = (at(n).outputs['Fac'] for n in ('crease', 'fp', 'pad', 'red', 'palm'))
    def cells(sc, st_, w): v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = sc; K_(mapping(P, st_), v.inputs['Vector']); return rng(v.outputs['Distance'], 0, w, 0, 1, True)
    mott = noise(P, .55, 3, .5); fine = noise(P, 4.5, 4, .7); c = mix_(M('MULTIPLY', rng(mott, .30, .75, 0, 1, True), .55), a, b_); c = mix_(M('MULTIPLY', pl, .92), c, palm); c = mix_(M('MULTIPLY', red, M('ADD', .16, M('MULTIPLY', fine, .22))), c, tint); c = mix_(M('MULTIPLY', rng(fine, .5, .75, 0, 1, True), .16), c, '#7A3F28'); c = mix_(M('MULTIPLY', cr, .50), c, '#6E3520'); K_(c, b.inputs['Base Color'])
    ridge = M('ADD', M('MULTIPLY', M('SINE', M('MULTIPLY', fp, 2*math.pi/.056)), .5), .5); npad = M('SUBTRACT', 1., pad); micro = M('ADD', M('MULTIPLY', cells(7.5, (1, .6, 1), .16), .55), M('MULTIPLY', cells(19., (.8, 1., 1.), .2), .30)); h = M('ADD', M('MULTIPLY', M('MULTIPLY', ridge, pad), .62), M('ADD', M('MULTIPLY', M('MULTIPLY', micro, npad), .55), M('MULTIPLY', noise(P, 40, 3, .6), .2))); K_(bump(h, .34, .011), b.inputs['Normal'])
    ro = M('ADD', rng(noise(P, 2.6, 6, .65), .3, .75, .36, .54), M('MULTIPLY', M('MULTIPLY', M('SUBTRACT', 1., ridge), pad), .16)); K_(ro, b.inputs['Roughness']); return m
def nail_mat(name='t-nail'):
    m, k = fresh(name, '#E0A48C', rough=.30, spec=.5, coat=.35, coat_rough=.16, sss=.5, sss_radius=(1., .45, .3))
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; b.inputs['Subsurface Scale'].default_value = .05; s = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeUVMap').outputs[0], s.inputs[0]); u, v = s.outputs[0], s.outputs[1]; uu = M('MULTIPLY', u, u)
    lun = rng(M('SUBTRACT', M('ADD', .20, M('MULTIPLY', uu, -.26)), v), -.02, .05, 0, 1, True); free = rng(M('ADD', v, M('MULTIPLY', uu, -.055)), .895, .925, 0, 1, True); c = mix_(M('MULTIPLY', lun, .28), '#D9957C', '#F0CDBD'); c = mix_(M('MULTIPLY', rng(M('ADD', v, M('MULTIPLY', uu, -.055)), .80, .90, 0, 1, True), .35), c, '#C97A62'); c = mix_(M('MULTIPLY', free, .75), c, '#EBCDB9'); K_(c, b.inputs['Base Color']); K_(bump(M('SINE', M('MULTIPLY', M('ADD', u, M('MULTIPLY', noise(N('ShaderNodeUVMap').outputs[0], 3., 2), .1)), 60.)), .05, .01), b.inputs['Normal']); return m
def cloth(name='t-shirt', hex_='#F7F8FA'):
    m, k = fresh(name, hex_, rough=.82, spec=.18, sheen=.2, sheen_tint='#FFFFFF', sss=.0)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; s = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeUVMap').outputs[0], s.inputs[0]); w = M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', s.outputs[0], s.outputs[1]), 95.)), M('SINE', M('MULTIPLY', M('SUBTRACT', s.outputs[1], s.outputs[0]), 40.))); K_(bump(M('ADD', w, M('MULTIPLY', noise(N('ShaderNodeTexCoord').outputs['Object'], 14, 3), .8)), .35, .012), b.inputs['Normal']); return m

def attrs(me, att, P):
    for k, v in att.items(): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32))
    a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(P, np.float32).ravel())
class Hand:
    """pose(f) -> pose, where(f) -> matrix of the hand. Skin, five nails, a cuff and as much sleeve as wanted."""
    def __init__(s, F, pose, where, level=3, sleeve=34., name='hand', vis=None, cuff=True, soft=None):
        """soft(f, points) -> points: a last word on the shape, in the hand's space (a pad that is pressed flat)."""
        FR = list(F); P, W, Fc, att, nails, JP, JR = base(level); s.root = empty(name); s.F = FR; s.pose, s.where = pose, where; PO = [pose(f) for f in FR]; same = all(PO[0] == p for p in PO) and soft is None; S = [skinned(P, W, p) for p in (PO[:1] if same else PO)]
        if soft: S = [soft(f, v) for f, v in zip(FR, S)]
        me = bpy.data.meshes.new('skin'); me.vertices.add(len(P)); me.loops.add(Fc.size); me.polygons.add(len(Fc)); me.vertices.foreach_set('co', S[0].astype(np.float32).ravel()); me.loops.foreach_set('vertex_index', Fc.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, Fc.size, 3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.materials.append(skin()); attrs(me, att, P); s.skin = link(bpy.data.objects.new('skin', me), s.root)
        if not same: shape_anim(s.skin, FR, S)
        for k, v, f, uv, l, ey in nails:
            o = mesh_obj('nail', v, f, nail_mat(), True, s.root); uvs(o, uv); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .035; q.offset = -1; bake(o, FR, [Matrix(frames_(p)[0][l]) for p in PO]); s.__dict__['nail'+k] = o
        if cuff:
            s.arm = empty('arm', (0, 0, 0), s.root); bake(s.arm, FR, [Matrix(frames_(p)[1]) for p in PO]); sleeve_(s.arm, sleeve)
        bake(s.root, FR, [where(f) for f in FR])
        if vis:
            for o in [c for c in s.root.children_recursive if c.type == 'MESH']: bake_vis(o, FR, [vis(f) for f in FR])
def sleeve_(par, L=34.):
    """A white shirt cuff: two layers, stitched, one button; behind it the sleeve with folds."""
    cl = cloth(); m = 160; a = np.linspace(0, 2*math.pi, m, endpoint=False); c = np.array([.60, 0, 2.90]); y0 = -5.0; g = np.random.default_rng(4)
    def sq(w, h, e=2.3): ca, sa = np.cos(a), np.sin(a); r = (np.abs(ca/w)**e+np.abs(sa/h)**e)**(-1/e); return r*ca, r*sa
    def ring(y, w, h, f): x, z = sq(w*1.02, h*1.10+.05); k = 1+f; return np.stack([c[0]+x*k, np.full(m, y), c[2]+z*k], 1)
    lip = lambda j: .012*np.sin(3*a+1)+.008*np.sin(7*a+j)
    R = [ring(y0-1.5, 2.98, 2.20, lip(0)), ring(y0-.10, 3.00, 2.22, lip(0)), ring(y0-.02, 3.03, 2.25, lip(0)), ring(y0, 3.09, 2.31, lip(0)), ring(y0-.02, 3.15, 2.37, lip(0)), ring(y0-.10, 3.18, 2.40, lip(0))]
    for i in range(1, 25): u = i/24; R.append(ring(y0-.1-5.9*u, 3.18+.20*u+.03*math.sin(u*9), 2.40+.20*u, lip(0)*(1-u)+.010*np.sin(4*a+u*6)+.006*np.sin(9*a-u*5)-.012*gs(abs(u*5.9-.45), .05)-.012*gs(abs(u*5.9-5.4), .05)))
    y1 = y0-6.0; R.append(ring(y1-.04, 3.31, 2.53, 0*a)); R.append(ring(y1-.05, 3.16, 2.38, 0*a))
    n = 70
    for i in range(n):
        u = i/(n-1); y = y1-.02-L*u; puff = 1-math.exp(-u*L/2.2); w, h = 3.18+.80*puff+1.1*u, 2.40+.80*puff+1.3*u; fold = puff*(.055*np.sin(2*a+y*.55+1.2*np.sin(y*.21))*np.sin(y*.9+a)+.040*np.sin(5*a-y*.8)*np.exp(-u*3)+.020*np.sin(9*a+y*1.7)*np.exp(-u*5)); pl = .035*math.exp(-u*L/3.)*np.sin(16*a)*(np.abs(np.sin(a*.5+.4)) > .5)*(1 if i else 0); R.append(ring(y, w, h, fold+pl))
    V = np.vstack(R); k = len(R); F = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(k-1) for j in range(m)]; o = mesh_obj('sleeve', V, F, cl, True, par); yy = V[:, 1]; uvs(o, np.c_[np.tile(a, k)*3.2, yy])
    th = principled('t-thread', '#E9EDF5', rough=.7); parts = []
    for y, gw in ((y0-.45, .02), (y0-5.45, .19)):
        for j in range(92): b = 2*math.pi*j/92; x, z = [np.interp(b % (2*math.pi), np.r_[a, 2*math.pi], np.r_[q, q[:1]]) for q in sq((3.20+gw)*1.02+.02, (2.42+gw)*1.10+.07)]; b2 = b+.045; x2, z2 = [np.interp(b2 % (2*math.pi), np.r_[a, 2*math.pi], np.r_[q, q[:1]]) for q in sq((3.20+gw)*1.02+.02, (2.42+gw)*1.10+.07)]; parts.append((*tube_part((c[0]+x, y, c[2]+z), (c[0]+x2, y, c[2]+z2), .022, 6), 0))
    merged('stitch', parts, [th], True, par)
    pe = principled('t-pearl', '#F2F4FA', rough=.22, coat=.6, coat_rough=.05, sss=.3); bt = turned_('button', [(0, .10), (.34, .10), (.40, .16), (.50, .18), (.56, .12), (.56, .04), (.50, 0), (0, 0)], pe, 40, par, (c[0]+2.95, y0-3.0, c[2]+1.12)); bt.rotation_euler = (0, math.radians(62), 0)
