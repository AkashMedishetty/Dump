"""The black office shoe: a cap-toe Oxford, polished, on a leather sole with a stacked heel."""
from ten.floor.last import *
from reels.kit import flat_mark
MATS = ('leather', 'lining', 'edge', 'under', 'lace', 'thread', 'welt', 'insole', 'hole', 'ink', 'metal')
XB = 20.6
def last(q=1.):
    K = lambda *a: list(a)
    return Last(29.4, wl=K((0, 0), (.012, 1.2), (.05, 2.2), (.12, 2.8), (.22, 2.95), (.36, 3.0), (.5, 3.55), (.62, 4.2), (.70, 4.45), (.80, 4.1), (.88, 3.35), (.94, 2.6), (.98, 1.65), (1, 0)), wm=K((0, 0), (.012, 1.2), (.05, 2.2), (.12, 2.75), (.22, 2.75), (.36, 2.45), (.5, 2.9), (.62, 3.85), (.70, 4.2), (.80, 3.95), (.88, 3.3), (.94, 2.6), (.98, 1.65), (1, 0)),
        c=K((0, 0), (.2, .05), (.45, .2), (.7, .15), (.85, .4), (1, .75)), zf=K((0, 2.95), (.2, 2.75), (.42, 1.75), (.6, .95), (.72, .8), (.85, .95), (1, 1.55)), ht=K((0, 14.), (.2, 13.4), (.33, 11.6), (.42, 9.9), (.5, 8.5), (.58, 7.2), (.66, 6.1), (.74, 5.2), (.82, 4.6), (.89, 4.3), (.945, 4.0), (.98, 3.4), (1, 2.7)), n=K((0, 2.5), (.3, 2.4), (.45, 2.3), (.62, 2.25), (.75, 2.35), (.9, 2.5), (1, 2.4)),
        collar=((0, 8.9), (.04, 8.75), (.09, 8.2), (.17, 7.3), (.25, 7.0), (.31, 7.5), (.36, 8.5), (.40, 9.5), (.5, 10.)), gap=((.36, 1.15), (.42, .8), (.5, .5), (.60, .35)), corner=.375, end=.60, back=lambda x, z: np.exp(-(x/3.)**2)*(-.28*np.exp(-((z-5.2)/1.5)**2)+.40*sm(z, 6.0, 9.0)), x0=.5, N=int(540*q), R=int(150*q))
def ground(s): zf = lambda x: s.cur['zf'](s.th((np.clip(x, s.x0, s.x0+s.L)-s.x0)/s.L)); return (lambda x: zf(x)+.22), (lambda x: zf(x)-.50*sm(x, 27, 24)-.42*sm(x, 24, 27))
def build(q=1.):
    k = Kit(MATS); s = last(q); L = s.L; t_, b_ = ground(s); TH = .12
    folds = lambda x, t: sum(a*np.exp(-((x-x0-cv*(1-t)**2)/w)**2)*sm(1-np.abs(t-m)/ln, 0, .6) for x0, w, cv, m, ln, a in ((18.6, .30, 1.4, .5, .55, -1.), (19.5, .34, 1.6, .45, .6, .8), (20.4, .28, 1.7, .45, .55, -1.0), (21.2, .30, 1.5, .45, .5, .7), (17.8, .3, 1.2, .6, .4, .5)))
    from scipy.spatial import cKDTree
    m = (s.X > s.corner) & (s.X <= s.end); tr = cKDTree(np.vstack([s.side[sd]['P'][m, 0] for sd in (1, -1)]))
    for sd in (1, -1):
        S = s.side[sd]; P, N, A, E = S['P'], S['N'], S['A'], S['E']; x, y, z = P[..., 0], P[..., 1], P[..., 2]; X = np.repeat(s.X[:, None], s.R, 1); t = A/np.maximum(E, .1)[:, None]; d3 = tr.query(P.reshape(-1, 3))[0].reshape(A.shape); xe = s.x0+s.end*L
        cap = dist(P, x-(23.0-.9*sm(t, 0, 1)**1.0-.0*t)); vamp = dist(P, x-(xe-.1-1.5*sm(t, .0, .35)-5.6*sm(t, .22, 1.)-.4)); vamp = np.where(d3 < .30, np.minimum(vamp, d3-.30), vamp); back_ = dist(P, 6.6-x-.30*np.maximum(z-2.8, 0)**1.5); tab = 1.05-x-.05*(z-4)
        f = folds(x, t)*sm(cap, 0, -.6); h = .05+TH*rise(vamp)+.7*TH*rise(cap)+.7*TH*rise(back_)+.5*TH*rise(tab)+.03*f+.05*np.exp(-((A-.2)/.16)**2)*(X < s.corner); cr = .11*(f+.3*np.abs(f))*sm(t, .95, .7); O = skin(k, s, sd, h, .17, 'leather', 'lining', cr); low = t < .93
        on = lambda f_, l, kp=None, **kw: stitches(k, lines(O, N, f_, l, low if kp is None else low & kp), 'thread', kw.pop('pitch', .19), .021, .72, .006, **kw)
        on(vamp, .15); on(vamp, .29); on(cap, .14); on(cap, .28); on(cap, .80); on(back_, .14); on(back_, .28); on(d3, .20, X > s.corner); on(d3, 1.75, (X > s.corner) & (vamp < 0)); on(A, .22, X < s.corner)
        for u in np.arange(.2, .98, .062):                                                       # the punched line of the cap
            i = int(np.argmin(np.abs(np.arange(s.R)/s.R-u))); j = int(np.argmin(np.abs(cap[:, i]-.54))); disc(k, O[j, i]+.012*N[j, i], N[j, i], .075, 'hole', 12); torus(k, O[j, i]+.01*N[j, i], N[j, i], .09, .02, 'leather', 12, 6)
    XS = np.linspace(.565, .405, 5); hole = {}
    for i, xx in enumerate(XS):
        for sd in (1, -1): c, n = s.at(sd, xx, .62, 0., s.side[sd]['O']); hole[i, sd] = (c, n); disc(k, c+.012*n, n, .13, 'hole'); torus(k, c+.012*n, n, .145, .025, 'leather', 18, 8)
    # tongue
    n, m_ = 60, 30; Xs = np.linspace(.62, .375, 8); rd = lambda X: float(s.cur['ht'](s.th(X))); C = bez([(s.x0+X*L, 0, rd(X)-.25) for X in Xs]+[(s.x0+.345*L, 0, 11.0), (s.x0+.322*L, 0, 11.9)], n); T = nrm(np.gradient(C, axis=0)); Nn = np.cross(T, [0, 1., 0]); Nn *= np.sign(Nn[:, 2:3]+.3*Nn[:, :1]); v = np.linspace(-1, 1, m_); u = np.linspace(0, 1, n); W = np.interp(u, (0, .6, 1), (2.0, 2.9, 2.9))*(1-.35*np.clip((u-.9)/.1, 0, 1)**3); ph = v[None]*(W/2.7)[:, None]; G = C[:, None]+np.stack([0*ph, 2.7*np.sin(ph)+.15, 0*ph], -1)-Nn[:, None]*(2.7*(1-np.cos(ph)))[..., None]; uv = np.stack([np.repeat(u[:, None]*14, m_, 1), np.repeat(v[None]*3, n, 0)], -1); k.add(G, grid(n, m_), 'leather', uv); k.add(G-Nn[:, None]*.2, grid(n, m_, flip=True), 'lining', uv)
    rim = np.vstack([G[:, 0], G[-1], G[::-1, -1]]); strap(k, rim-np.array([0, 0, .1]), np.tile([.6, 0, .8], (len(rim), 1)), .1, .1, 'leather', sq=2., seg=8)
    # laces: straight across, thin and waxed; a small bow
    for i in range(5):
        (p, a), (r, b) = hole[i, 1], hole[i, -1]; u_ = nrm(a+b); P = bez([p-.2*a, p+.07*a, (p+r)/2+u_*(.16+.05*np.linalg.norm(p-r)), r+.07*b, r-.2*b], 30); strap(k, P, np.tile(u_, (30, 1)), .11, .095, 'lace', sq=2., seg=12)
    c = np.array([s.x0+.41*L, .12, rd(.41)+.30]); U = np.array([.6, 0, .8]); T_ = np.array([-.8, 0, .6]); a = np.linspace(-1.8, 1.8, 20); strap(k, c+U*(.2*np.cos(a))[:, None]+T_*(.26*np.sin(a))[:, None], nrm(U*np.cos(a)[:, None]+T_*np.sin(a)[:, None]), .20, .09, 'lace', sq=2.2)
    for sd in (1, -1):
        K_ = np.array([(0, 0, 0), (.1, .7, .28), (.05, 1.8, .30), (.3, 2.9, -.5), (.6, 3.25, -1.35), (.75, 2.7, -1.35), (.5, 1.6, -.25), (.2, .1, .02)])*[1, sd, 1]; K_[:, 0] += .25*(sd > 0); P = bez(K_, 70); w = np.sin(np.pi*np.linspace(0, 1, 70))**1.3; D = nrm(np.gradient(P, axis=0)); N_ = nrm(np.cross(D, nrm(np.array([1., .1*sd, .3]))))*sd; strap(k, c+P, N_, .11, .095, 'lace', w*.6, sq=2., seg=12)
        K_ = np.array([(0, 0, 0), (.35, .7, .18), (.8, 1.7, -.15), (1.25, 2.55, -1.2), (1.45, 2.95, -2.5), (1.4, 3.2, -3.5)])*[1, sd, 1]; P = bez(K_, 50); w = np.linspace(0, 1, 50); D = nrm(np.gradient(P, axis=0)); N_ = nrm(np.cross(D, nrm(np.array([1., .1*sd, .3]))))*sd; strap(k, c+P, N_, .11, .095, 'lace', w**1.4, sq=2., seg=12)
    # welt, sole, heel
    prof = [(-.5, ('b', .02)), (-.10, ('b', 0.)), (.04, ('b', .06)), (.08, .28), (.09, .5), (.08, .72), (.05, ('t', -.05)), (0., ('t', 0.)), (-.12, ('t', .0)), (-.30, ('t', -.03)), (-.7, ('t', -.05))]; P2, N2 = outline(s); wide = .30+.22*sm(P2[:, 0], 9, 15); n2, m2 = len(P2), len(prof); V = np.empty((n2, m2, 3)); zt, zb = t_(P2[:, 0]), b_(P2[:, 0])
    for j, (o, h) in enumerate(prof): V[:, j, :2] = P2+N2*(wide+o)[:, None]; V[:, j, 2] = zt+h[1] if isinstance(h, tuple) and h[0] == 't' else zb+h[1] if isinstance(h, tuple) else zb+(zt-zb)*h
    k.add(V, grid(n2, m2, wrap=True), np.tile([MATS.index(w) for w in ['edge']*6+['welt']*4], n2)); w = np.c_[P2+N2*(wide-.13)[:, None], zt]; w = np.vstack([w, w[:1]]); d = np.tile([0, 0, 1.], (len(w), 1)); keep = w[:, 0] > 8.5; w1 = w[:300][keep[:300]]; w2 = w[300:][keep[300:]]; stitches(k, [(w1, d[:len(w1)]), (w2, d[:len(w2)])], 'thread', .27, .035, .75, .004)
    bottom(k, s, .0, b_, lambda x, y: 0*x, 'under', 200, 40); heel_block(k, s, 7.6, lambda x: b_(x)+.05, 0., .30, 'edge', 4, .7, .03)
    bed(k, s, lambda X, v: s.cur['zf'](s.th(np.clip((X-s.x0)/L, 0, 1)))+.22, 'insole'); zi = lambda x: float(s.cur['zf'](s.th((x-s.x0)/L)))+.25; put_mark(k, flat_mark(1.), 4.4, lambda a, b: np.array([5.6-b, -a, zi(5.6-b)]), 'ink'); return k.done(('leather',))
