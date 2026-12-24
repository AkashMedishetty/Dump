"""The white trainer: a leather court shoe on a cup sole. White leather, electric blue inside, at the heel and under the sole."""
import numpy as np, math
from ten.floor.last import *
from reels.kit import flat_mark
MATS = ('leather', 'tab', 'lining', 'rubber', 'tread', 'lace', 'thread', 'metal', 'insole', 'hole', 'ink')
def last(q=1.):
    K = lambda *a: list(a)
    return Last(28.6, wl=K((0, 0), (.012, 1.25), (.05, 2.35), (.12, 3.05), (.22, 3.35), (.36, 3.55), (.5, 4.0), (.62, 4.6), (.71, 4.95), (.80, 4.78), (.88, 4.05), (.94, 3.3), (.98, 2.15), (1, 0)), wm=K((0, 0), (.012, 1.25), (.05, 2.35), (.12, 3.0), (.22, 3.15), (.36, 3.05), (.5, 3.3), (.62, 4.1), (.71, 4.6), (.80, 4.55), (.88, 3.95), (.94, 3.2), (.98, 2.1), (1, 0)),
        c=K((0, 0), (.2, .05), (.45, .15), (.7, .2), (.85, .55), (1, .95)), zf=K((0, 1.2), (.7, 1.1), (1, 1.6)), ht=K((0, 15.), (.2, 15.), (.33, 12.6), (.42, 10.9), (.5, 9.45), (.58, 8.15), (.66, 7.1), (.74, 6.25), (.82, 5.65), (.89, 5.2), (.945, 4.65), (.98, 4.0), (1, 3.3)), n=K((0, 2.6), (.3, 2.5), (.45, 2.45), (.62, 2.35), (.75, 2.5), (.9, 2.7), (1, 2.6)),
        collar=((0, 9.0), (.035, 8.95), (.09, 8.2), (.17, 7.25), (.25, 7.0), (.32, 7.5), (.38, 8.6), (.42, 9.6), (.5, 10.5)), gap=((.38, 2.15), (.45, 1.95), (.55, 1.65), (.64, 1.4), (.705, 1.25)), corner=.405, end=.705, back=lambda x, z: np.exp(-(x/3.2)**2)*(-.32*np.exp(-((z-4.9)/1.35)**2)+.38*sm(z, 5.0, 9.0)-.25*sm(z, 8.2, 9.2)), x0=.45, N=int(560*q), R=int(170*q))
top = lambda x: 2.72+.28*sm(x, 9, 0)+.16*sm(x, 22, 29)
bot = lambda x: .95*np.clip((x-21.5)/8., 0, 2)**2+.22*np.clip((1.6-x)/1.6, 0, 2)**2
XB = 20.4
def tread(x, y):
    """Turning circles under ball and heel, a herringbone between them."""
    r1, r2 = np.hypot(x-20.6, y-.3), np.hypot(x-4.6, y); tri = lambda v: 2*np.abs(v-np.floor(v+.5)); w = lambda v: sm(v, .28, .46); a = w(tri(r1/.95)); b = w(tri(r2/.95)); h = w(tri((x+1.1*np.abs(((y+20) % 2.2)-1.1))/.85)); q1, q2 = r1 < 3.6, r2 < 2.45; return .24*np.where(q1, a, np.where(q2, b, np.where((r1 < 3.95) | (r2 < 2.8), 1, h)))
def throat(s):
    from scipy.spatial import cKDTree
    m = (s.X > s.corner) & (s.X <= s.end); return cKDTree(np.vstack([s.side[sd]['P'][m, 0] for sd in (1, -1)]))
def build(q=1.):
    k = Kit(MATS); s = last(q); L = s.L; TH = .15
    folds = lambda x, t: sum(a*np.exp(-((x-x0-cv*(1-t)**2)/w)**2)*sm(1-np.abs(t-m)/ln, 0, .6) for x0, w, cv, m, ln, a in ((19.0, .34, 1.7, .55, .55, -1.), (19.9, .38, 1.9, .5, .6, .85), (20.8, .32, 2.0, .45, .55, -1.05), (21.7, .36, 1.9, .5, .55, .8), (22.5, .30, 1.6, .42, .5, -.7), (18.1, .36, 1.4, .7, .4, .55), (17.3, .3, 1.2, .75, .35, -.5)))          # wrinkles across the ball, bowed forward
    keep_x = {}
    for sd in (1, -1):
        S = s.side[sd]; P, N, A, E, H = S['P'], S['N'], S['A'], S['E'], S['H']; x, y, z = P[..., 0], P[..., 1], P[..., 2]; X = np.repeat(s.X[:, None], s.R, 1); t = A/np.maximum(E, .1)[:, None]                  # t: 0 at the edge or the ridge, 1 at the sole
        ed = np.repeat(np.maximum(s.cur['c'](s.T)*0+0, 0)[:, None], s.R, 1)
        # panels: fields that are positive inside
        front = 20.9-4.9*sm(t, .0, .55)-1.6*sm(t, .4, 1.)-x                                                                            # quarters over the vamp
        dq = dist(P, front)
        thr = np.where(X < s.end+.045, 1, 0); xe = s.end*L+s.x0; yy = np.abs(y-s.cur['c'](s.T)[:, None])
        stay_w = 1.75+.25*sm(x, 19, 12); d_edge = np.where(X < s.end, A, 0); d3 = throat(s).query(P.reshape(-1, 3))[0].reshape(A.shape); ds = stay_w-d3                   # the facing with the eyelets
        tab = (z-(5.35+.16*np.maximum(x, 0)**2)); tab = np.minimum(tab, 3.1-x); dt = dist(P, tab)                                      # heel tab
        cn = 7.9-x-.34*np.maximum(z-1.5, 0)**1.5*1.05; dc = dist(P, cn)                                                                 # heel counter
        rise = lambda d, r=.13: np.sqrt(np.clip(1-(1-np.clip(d/r, 0, 1))**2, 0, 1)); pad = sm(X, .40, .30)*np.exp(-((A-1.15)/.85)**2)
        h = .02+TH*rise(dq)+.8*TH*rise(ds)+.8*TH*rise(dc)*(1-.0*t)+.8*TH*rise(dt)+.42*pad; h = h*(1-.6*sm(t, .93, 1.)); wav = .035*np.sin(x*1.1+z*.8)*np.sin(z*1.3-x*.4+y*.5)+.02*np.sin(x*2.3-z*1.1); f = folds(x, t); f = f*sm(dq, .5, -.1); h = h+wav*sm(t, .0, .2)*(1-sm(t, .8, 1.))+.05*f
        lip = sm(A, .14, .0)*(E*0+(s.X < s.end))[:, None]; O = P+N*h[..., None]
        al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]; uv = np.stack([np.repeat(al[:, None], s.R, 1), A], -1); k.add(O, grid(s.N, s.R, flip=sd < 0), 'leather', uv, None, N*(.17*(f+.35*np.abs(f))*sm(t, .95, .70))[..., None], np.maximum(dt, -9))
        # the lining and the round edge
        m = s.X < s.end-.001; nm = int(m.sum()); depth = .32+.50*sm(s.X, .40, .30)[:, None]*np.exp(-((A-1.35)/1.0)**2); I = P-N*depth[..., None]; I = I[:nm]; e0, e1 = O[:nm, 0], I[:, 0]; up = nrm(P[:nm, 0]-P[:nm, 3]); mid, hf = (e0+e1)/2, (e0-e1)/2; ph = np.linspace(0, math.pi, 9); rim = mid[:, None]+hf[:, None]*np.cos(ph)[None, :, None]+up[:, None]*(np.linalg.norm(hf, axis=1)[:, None]*np.sin(ph)[None])[..., None]
        blue = np.repeat((s.X[:nm-1] < s.corner-.02).astype(int)*MATS.index('lining'), 8); k.add(rim, grid(nm, 9, flip=sd > 0), blue, np.stack([np.repeat(al[:nm, None], 9, 1), np.repeat(ph[None]*.2, nm, 0)], -1)); k.add(I, grid(nm, s.R, flip=sd > 0), 'lining', uv[:nm])
        # seams
        on = lambda f_, l, kp, **kw: stitches(k, lines(O, N, f_, l, kp), **kw); low = t < .9
        on(dq, .22, low & (ds < .05)); on(dq, .42, low & (ds < .05)); on(ds, .20, low & (X > .37)); on(dt, .20, low); on(dc, .20, low & (dt < .05)); on(dc, .40, low & (dt < .05)); on(d3, .22, (X > s.corner)); on(A-2.35, 0, (X < s.corner-.065) & (dt < .05), pitch=.34)
        S['O'] = O; S['ds'] = ds
        # holes for air: a disc of dots on the inner side, rows on the toe
        if sd > 0:
            for i in range(-6, 7):
                for j in range(-6, 7):
                    u, v = (i+.5*(j % 2))*.52, j*.45; r = math.hypot(u, v)
                    if r < 1.75: c, n = s.at(sd, (12.9+u-s.x0)/L, 4.75+v, .012, O); disc(k, c, n, .115*(1-.35*r/1.75), 'hole'); torus(k, c, n, .125*(1-.35*r/1.75), .018, 'leather', 14, 6)
        for a in range(5):
            for b in range(5):
                xx, d = 22.2+.62*a+.0*b, .0+b*.62+(.31 if a % 2 else 0)
                if d > 2.5-.12*a or (d < .05 and sd < 0): continue
                c, n = s.at(sd, (xx-.10*d*d*.5-s.x0)/L, d, .012, O); disc(k, c, n, .088, 'hole'); torus(k, c, n, .098, .016, 'leather', 14, 6)
    # eyelets and laces
    XS = np.linspace(.668, .438, 6); hole = {}
    for i, xx in enumerate(XS):
        for sd in (1, -1): c, n = s.at(sd, xx, .92, 0., s.side[sd]['O']); hole[i, sd] = (c, n); disc(k, c+.015*n, n, .20, 'hole'); torus(k, c+.02*n, n, .235, .055, 'metal', 26, 10, .8)
    tongue(k, s); w, th = .37, .075
    def run(a, sa, b, sb, over, dive=True):
        """From the eyelet (a, sa) over the edge and across, under the other edge (dive) or into the eyelet there."""
        (p, n), (q, m) = hole[a, sa], hole[b, sb]; e, en = s.at(sa, XS[a]-(XS[a]-XS[b])*.18, .02, .26, s.side[sa]['O']); u, un = s.at(sb, XS[b]+(XS[a]-XS[b])*.18, -.0, 0, s.side[sb]['O']); mid = (e+u)/2; nn = nrm(n+m); top_ = ridge(s, (mid[0]-s.x0)/L); mid = np.array([mid[0], mid[1], top_+.17+over]); K = [p-.22*n, p+.10*n, (p+e)/2+.10*n+.03*nn, e, mid]
        K += [u-.20*m*0+np.array([0, 0, -.22]), u-.42*m+(q-u)*.35] if dive else [s.at(sb, XS[b], .02, .24, s.side[sb]['O'])[0], q+.10*m+(u-q)*.35, q-.22*m]
        P = bez(K, 46); y0 = np.interp(np.linspace(0, 1, 46), [0, .5, 1], [0, .5, 1])[:, None]; NN = nrm(n*(1-y0)+m*y0+nn*.8*np.sin(np.pi*y0)); strap(k, P, NN, w, th, 'lace', uvo=a*3.1)
    run(0, 1, 0, -1, .0, False)
    for i in range(5): run(i, 1, i+1, -1, .0); run(i, -1, i+1, 1, .20)
    bow(k, s, hole, w, th)
    # sole
    prof = [(-.55, ('b', .02)), (-.22, ('b', .0)), (-.02, ('b', .05)), (.10, ('b', .16)), (.16, ('b', .32)), (.17, ('b', .55)), (.15, ('b', .66)), (.115, ('b', .70)), (.115, ('b', .74)), (.16, ('b', .78)), (.20, ('b', .86)), (.215, .40), (.215, .52), (.21, .64), (.20, ('t', -.66)), (.185, ('t', -.60)), (.13, ('t', -.56)), (.125, ('t', -.50)), (.18, ('t', -.45)), (.19, ('t', -.38)), (.185, ('t', -.18)), (.16, ('t', -.08)), (.09, ('t', -.015)), (0., ('t', 0.)), (-.10, ('t', -.02)), (-.22, ('t', -.10)), (-.5, ('t', -.25))]
    o_ = [(o+.12, h) for o, h in prof]; ms = ['tread']*7+['rubber']*(len(prof)-8); O2, N2, W_ = wall(k, s, o_, top, bot, ms); bottom(k, s, .12-.40, bot, tread, 'tread', int(300*q), int(120*q))
    gr = np.c_[O2+N2*.275, top(O2[:, 0])-.53]; gr = np.vstack([gr, gr[:1]]); gn = np.c_[N2, np.zeros(len(N2))]; gn = np.vstack([gn, gn[:1]]); stitches(k, [(gr, gn)], 'thread', .52, .05, .72, 0.)
    # the bed inside
    n, m_ = 120, 24; tt = np.linspace(0, math.pi, n); xx = s.x0+(1-np.cos(tt))/2*L; c = s.cur['c'](tt); a, b = np.maximum(s.cur['wm'](tt)-.1, 0), np.maximum(s.cur['wl'](tt)-.1, 0); v = np.linspace(-1, 1, m_); Y = c[:, None]+np.where(v > 0, a[:, None], b[:, None])*v; Z = 2.3+.35*np.abs(v)**3*sm(xx, 14, 6)[:, None]+.6*sm(xx, 9, 14)[:, None]*(v > 0)*np.abs(v)**2*sm(xx, 17, 13)[:, None]+.0*Y; k.add(np.stack([np.repeat(xx[:, None], m_, 1), Y, Z], -1), grid(n, m_, flip=True), 'insole', np.stack([np.repeat(xx[:, None], m_, 1), Y], -1)); marks(k, s)
    return k.done(('leather',))
def ridge(s, X):
    """Height of the tongue's back in the middle, where the laces lie."""
    return float(np.interp(X, (.36, .40, .45, .50, .58, .66, .72), (12.0, 10.95, 9.95, 9.1, 7.85, 6.85, 6.3)))
def tongue(k, s):
    n, m = 90, 44; Xs = np.array([.72, .66, .58, .50, .45, .40]); C = [(s.x0+X*s.L, ridge(s, X)-.42) for X in Xs]+[(10.5, 11.85), (9.75, 12.85), (9.25, 13.35)]; C = bez([(a, 0, b) for a, b in C], n); u = np.linspace(0, 1, n); v = np.linspace(-1, 1, m); T = nrm(np.gradient(C, axis=0)); N = np.cross(T, [0, 1., 0]); N = N*np.sign(N[:, 2:3]+N[:, 0:1]*.3+1e-9); W = np.interp(u, (0, .4, .75, .93, 1), (2.6, 3.0, 3.4, 3.35, 3.2))*(1-np.clip((u-.86)/.14, 0, 1)**3*.42); R = np.interp(u, (0, .5, 1), (3.4, 3.2, 4.6)); cy = np.interp(u, (0, 1), (.25, .1)); ph = v[None]*(W/R)[:, None]; mid = C[:, None]+np.stack([0*ph, R[:, None]*np.sin(ph)+cy[:, None], 0*ph], -1)-N[:, None]*(R[:, None]*(1-np.cos(ph)))[..., None]
    n3 = nrm(N[:, None]*np.cos(ph)[..., None]+np.array([0, 1., 0])*np.sin(ph)[..., None]); eu = np.minimum(1, (1-u)*C.shape[0]/90*22); ed = np.sqrt(np.clip(1-np.abs(v[None])**10, 0, 1))*np.sqrt(np.clip(1-(1-np.clip((1-u)/.022, 0, 1))**2, 0, 1))[:, None]; pd = sm(u, .55, .78)[:, None]*(1-np.abs(v[None])**4); sq = .10+.17*pd*(1+.0*ph); groove = 1-.35*np.exp(-((np.abs(v[None])-.80)/.05)**2)*sm(u, .5, .7)[:, None]-.35*np.exp(-((u[:, None]-.945)/.012)**2)*(np.abs(v[None]) < .8); a = mid+n3*(sq*ed*groove*1.5)[..., None]; b = mid-n3*(sq*ed*1.8)[..., None]; uv = np.stack([np.repeat(u[:, None]*18, m, 1), np.repeat(v[None]*3.4, n, 0)], -1)
    k.add(a, grid(n, m, flip=False), 'leather', uv); k.add(b, grid(n, m, flip=True), 'lining', uv); k.tongue = (a, n3)
def bow(k, s, hole, w, th):
    """A knot, two loops, two ends. They hang: that is the part that swings."""
    X = .425; z0 = ridge(s, X)+.42; c = np.array([s.x0+X*s.L, .1, z0]); T = nrm(np.array([-1., 0, .82])); U = np.array([.63, 0, .776])                               # along the shoe, and out of it
    p1, p2 = hole[5, 1], hole[5, -1]
    for (p, n), sd in ((p1, 1), (p2, -1)): P = bez([p-.22*n, p+.11*n, p+(c-p)*.35+n*.30, p+(c-p)*.75+U*.18, c+U*.06], 30); strap(k, P, nrm(n*np.linspace(1, 0, 30)[:, None]+U*np.linspace(0, 1, 30)[:, None]), w, th, 'lace')
    a = np.linspace(-1.9, 1.9, 26); strap(k, c+np.stack([np.cos(a)*0, 0*a, 0*a], 1)+U*(.34*np.cos(a))[:, None]+T*(.40*np.sin(a))[:, None]*1.0+U*.10, nrm(U*np.cos(a)[:, None]+T*np.sin(a)[:, None]), .36, .085, 'lace', np.full(26, .03))          # the knot
    for sd in (1, -1):
        K = [(0, 0, 0), (.15, .9, .55), (.0, 2.3, .85), (.3, 3.7, .1), (.75, 4.55, -1.2), (1.1, 4.45, -2.05), (1.25, 3.7, -1.75), (.95, 2.6, -.55), (.55, 1.2, -.05), (.1, .1, .02)]; K = np.array(K)*[1, sd, 1]; K[:, 0] += .35*(sd > 0); K[:, 2] += -.25*(np.abs(K[:, 1])/4.5)**2; P = bez(K, 90); q = np.linspace(0, 1, 90); W = np.sin(np.pi*q)**1.3; D = nrm(np.gradient(P, axis=0)); ax = nrm(np.array([1., .12*sd, .35])); N = nrm(np.cross(D, ax))*sd; strap(k, c+P, N, .34, .07, 'lace', W*.75)
        K = np.array([(0, 0, .0), (.35, .8, .35), (.9, 2.0, .1), (1.5, 3.1, -1.15), (1.95, 3.75, -2.7), (2.15, 4.0, -4.1), (2.1, 4.25, -5.2)])*[1, sd, 1]; K[:, 1] *= .92 if sd > 0 else 1.; K[-1, 0] += .3*sd; P = bez(K, 70); q = np.linspace(0, 1, 70); D = nrm(np.gradient(P, axis=0)); N = nrm(np.cross(D, ax))*sd; r = np.where(q > .90, .16, .34); r2 = np.where(q > .90, .15, .07); strap(k, c+P, N, r, r2, 'lace', q**1.4); j = 62; strap(k, c+P[j:], N[j:], .175, .165, 'metal', (q**1.4)[j:], sq=2.)
def marks(k, s):
    """The mark on the tongue's label, on the heel and on the bed."""
    M = flat_mark(1.); 
    def put(W, f, mat='ink', id_=0): put_mark(k, M, W, f, mat, id_)
    A, N = k.tongue; n, m = A.shape[:2]; ip = [RegularGridInterpolator((np.arange(n), np.arange(m)), np.concatenate([A, N], -1)[..., i]) for i in range(6)]; at = lambda i, j: np.array([float(g([(i, j)])[0]) for g in ip]); g0 = at(80, (m-1)/2); du = np.linalg.norm(at(81, m/2)[:3]-g0[:3]); dv = np.linalg.norm(at(80, m/2+1)[:3]-at(80, m/2)[:3])
    def ton(a, b): q = at(np.clip(80+b/du, 0, n-1), np.clip((m-1)/2+a/dv*sg, 0, m-1)); return q[:3]+q[3:]*.02
    sg = 1; put(3.3, ton); O = {sd: s.side[sd]['O'] for sd in (1, -1)}
    def heel(a, b):
        sd = 1 if a < 0 else -1; S = s.side[sd]; d = abs(a); z = 7.15+b; i = np.arange(0, 60); r = [int(np.argmin(np.abs(O[sd][j, :, 2]-z))) for j in i]; P = np.array([O[sd][j, q] for j, q in zip(i, r)]); N_ = np.array([S['N'][j, q] for j, q in zip(i, r)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0)[:, :2], axis=1))]; p = np.array([np.interp(d, l, P[:, c]) for c in range(3)]); n_ = nrm(np.array([np.interp(d, l, N_[:, c]) for c in range(3)])); p[2] = z; return p+n_*.03
    put(3.5, heel, 'lace', 1)
    put(5.2, lambda a, b: np.array([6.6+a*0-b, -a, 2.36]), 'lace', 2)
