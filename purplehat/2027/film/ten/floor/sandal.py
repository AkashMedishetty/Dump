"""The sandal: a Kolhapuri, vegetable-tanned leather, a broad band over the foot, a braid to the loop for the big toe."""
from ten.floor.last import *
from reels.kit import flat_mark
MATS = ('strap', 'bed', 'edge', 'under', 'thread', 'braid', 'metal', 'ink', 'hole')
XB = 19.0
def build(q=1.):
    k = Kit(MATS)
    class S: pass
    s = S(); s.L, s.x0 = 27.2, .3; th = lambda X: np.arccos(1-2*np.clip(np.asarray(X, float), 0, 1)); cu = lambda K: Pchip(th([p[0] for p in K]), [p[1] for p in K])
    s.cur = dict(wl=cu([(0, 0), (.012, 1.4), (.05, 2.6), (.12, 3.3), (.22, 3.45), (.36, 3.4), (.5, 3.9), (.62, 4.6), (.72, 4.9), (.82, 4.6), (.90, 3.8), (.96, 2.6), (.99, 1.4), (1, 0)]), wm=cu([(0, 0), (.012, 1.4), (.05, 2.6), (.12, 3.3), (.22, 3.35), (.36, 3.0), (.5, 3.3), (.62, 4.1), (.72, 4.6), (.82, 4.5), (.90, 3.8), (.96, 2.6), (.99, 1.4), (1, 0)]), c=cu([(0, 0), (.45, .1), (.7, .15), (.85, .4), (1, .7)]))
    lift = lambda x: .9*sm(x, 16, 7)+.55*np.clip((x-20.5)/7, 0, 2)**2; bot = lambda x: lift(x); top = lambda x: lift(x)+1.0
    prof = [(-.4, 0.), (-.08, 0.), (.0, .06), (.02, .2), (.015, .46), (-.03, .49), (-.03, .52), (.015, .55), (.02, .80), (.0, .94), (-.08, 1.), (-.5, 1.)]; wall(k, s, prof, top, bot, ['edge']*11); bottom(k, s, -.1, bot, lambda x, y: 0*x, 'under', 200, 40); heel_block(k, s, 8.2, lambda x: bot(x)+.03, 0., .0, 'edge', 2, .8, .02)
    V = bed(k, s, lambda X, v: top(X)+.01-.10*(1-np.abs(v)**4)*sm(X, 27, 24)*0, 'bed', .05, 200, 40); P, N = outline(s); w = np.c_[P-N*.42, top(P[:, 0])+.0]; w = np.vstack([w, w[:1]]); up = np.tile([0, 0, 1.], (len(w), 1)); stitches(k, [(w, up)], 'thread', .42, .05, .7, .02); w2 = np.c_[P-N*.72, top(P[:, 0])]; w2 = np.vstack([w2, w2[:1]]); stitches(k, [(w2, up)], 'thread', .42, .04, .55, .01)
    # the band: a curved sheet over the instep, wide, with a scalloped front edge, seams and punched rows
    n, m = int(150*q), int(60*q); a = np.linspace(0, 1, n); v = np.linspace(-1, 1, m); an = math.pi*(a*1.0); yl, yr = -4.35, 3.85; cy = (yl+yr)/2; hw = (yr-yl)/2+.25; yy = cy-np.cos(an)*hw*np.abs(np.cos(an))**-.18*np.where(np.abs(np.cos(an)) < 1e-6, 0, 1) if False else cy-np.sign(np.cos(an))*np.abs(np.cos(an))**.86*hw; zz = np.sin(an)**.78; half = 2.35+.45*np.sin(an)+.10*np.cos(a*math.pi*18)*(np.sin(an) > .15); xc = 16.6-1.0*np.cos(an)*0+.9*(a-.5)
    X = xc[:, None]+half[:, None]*v[None]; hh = 5.1-.42*(X-16.4); Z = 1.35+(hh-0)*zz[:, None]+lift(X)*.5; Y = np.repeat(yy[:, None], m, 1)*(1+.012*(X-16)); B = np.stack([X, Y, Z], -1); Nn = nrm(np.cross(np.gradient(B, axis=1), np.gradient(B, axis=0))); Nn *= np.sign((Nn*(B-np.array([16.5, cy, 1.])) ).sum(-1).mean()); ed = np.sqrt(np.clip(1-np.abs(v)**14, 0, 1))[None]; k.add(B+Nn*(.13*ed+.02)[..., None], grid(n, m, flip=True), 'strap', np.stack([np.repeat(a[:, None]*13, m, 1), np.repeat(v[None]*2.6, n, 0)], -1)); k.add(B-Nn*(.13*ed)[..., None], grid(n, m), 'edge')
    D3 = half[:, None]*(1-np.abs(v[None])); D3 = np.repeat(D3, 1, 0)*np.ones((n, m)); kp = np.repeat((zz > .12)[:, None], m, 1); O = B+Nn*.15
    for l in (.22, .75): stitches(k, lines(O, Nn, D3, l, kp), 'thread', .30, .036, .7, .01)
    for i in range(n//12, n-n//12, max(1, int(n*.034))):
        for v0 in (-.52, .52): j = int((v0+1)/2*(m-1)); disc(k, O[i, j]+.01*Nn[i, j], Nn[i, j], .10, 'hole', 10)
        torus(k, O[i, m//2]+.02*Nn[i, m//2], Nn[i, m//2], .17, .05, 'metal', 16, 8)
    # the braid to the toe, and the toe's loop
    p0 = O[n//2+n//14, m-4]; K_ = bez([p0-[.8, 0, -.05], p0+[1.0, .1, -.30], (21.4, .75, 2.65), (22.9, 1.35, 1.75), (23.7, 1.6, 1.15)], 160); T = nrm(np.gradient(K_, axis=0)); U = nrm(np.cross(np.cross(T, [0, 0, 1.]), T)); Sx = np.cross(T, U); q_ = np.linspace(0, 2*math.pi*7, 160)
    for j in range(3): f = q_+j*2*math.pi/3; strap(k, K_+Sx*(.22*np.sin(f))[:, None]+U*(.10*np.sin(2*f))[:, None], U, .15, .11, 'braid', sq=2.1, seg=10)
    an = np.linspace(.0, math.pi, 60); c = np.array([23.6, 2.75, 1.0]); R = c+np.stack([.15*np.sin(an), -1.35*np.cos(an), 1.95*np.sin(an)**.9+lift(23.6)], 1); nn = nrm(np.stack([0*an+.05, -np.cos(an), np.sin(an)+.05], 1)); strap(k, R, nn, .62, .12, 'strap'); put_mark(k, flat_mark(1.), 3.6, lambda a_, b_: np.array([5.4-b_, -a_, float(top(np.array(5.4-b_)))+.025]), 'ink'); return k.done()
