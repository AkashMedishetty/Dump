"""172-210: the two threads, so close that every fibre can be counted. They sing, they saw; one fibre after the other parts. 210-240: the last one goes. Silence. The end curls away against the sky."""
from ten.lookup.things import *
A = START['u4_saw']; SNAP = 38.; BOUNCES = (5, 3); AZ, EL = 62., 27.; NS, SEG = 210, 6; SS = np.linspace(-15, 15, NS)          # 1 unit = 1/10 mm x 6
class Yarn:
    """Three strands of spun cotton, every fibre a tube of its own."""
    def __init__(s, seed, per=26, hairs=26):
        g = np.random.default_rng(seed); s.n = 3*per+hairs; k = np.arange(s.n); s.ply = np.where(k < 3*per, k % 3, g.integers(0, 3, s.n)); s.hair = k >= 3*per; s.r = .44*np.sqrt(g.uniform(0, 1, s.n)); s.a = g.uniform(0, 2*math.pi, s.n); s.p = g.uniform(3.6, 5.2, s.n)*1.; s.rad = g.uniform(.052, .085, s.n); s.rad[s.hair] *= .55; s.w = g.uniform(0, 6.3, (s.n, 4)); s.s0 = g.normal(0, .55, s.n); s.out = g.uniform(.5, 1.5, s.n); s.h0 = g.uniform(-13, 13, s.n); s.sg = g.choice([-1, 1], s.n); s.v = g.uniform(.6, 1.6, s.n)
        q = np.arange(s.n*NS*(SEG+0)).reshape(s.n, NS, SEG); j = np.roll(np.arange(SEG), -1); s.Q = np.stack([q[:, :-1, :], q[:, :-1, j], q[:, 1:, j], q[:, 1:, :]], -1).reshape(-1, 4).tolist()
    def at(s, C, slide, cut, t):
        """C: middle line (NS, 3). slide: how far the yarn has moved along itself. cut[k]: when fibre k parts."""
        T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.zeros_like(T); v = np.cross([0, 1, .01], T[0]); v /= np.linalg.norm(v)
        for i in range(NS): v = v-T[i]*(v @ T[i]); v = v/np.linalg.norm(v); N[i] = v
        B = np.cross(T, N); u = SS+slide; ph = 2*math.pi*(u[None]/9.+s.ply[:, None]/3.); fa = s.a[:, None]-2*math.pi*u[None]/s.p[:, None]; wob = .10*np.sin(u[None]*1.3+s.w[:, :1])+.06*np.sin(u[None]*2.9+s.w[:, 1:2]); r = s.r[:, None]*(1+wob); x = .52*np.cos(ph)+r*np.cos(fa)+.04*np.sin(u[None]*1.7+s.w[:, 2:3]); y = .52*np.sin(ph)+r*np.sin(fa); L = np.zeros_like(x)
        q = u[None]-s.h0[:, None]; hr = s.hair[:, None]*(np.abs(q) < 2.6); o = np.where(s.hair[:, None], .45+1.25*np.clip(1-(q/2.6)**2, 0, 1)*s.out[:, None], 0.); hx = np.cos(ph)*o+.25*np.sin(q*1.7+s.w[:, 3:4])*(o > .5); hy = np.sin(ph)*o+.25*np.cos(q*1.4+s.w[:, 1:2])*(o > .5); x = np.where(s.hair[:, None], hx, x); y = np.where(s.hair[:, None], hy, y); rad = np.where(s.hair[:, None], hr*1., 1.)*s.rad[:, None]
        for k in np.nonzero(cut < t)[0]:                                                      # a parted fibre springs back on both sides and curls
            d = t-cut[k]; e = 1-math.exp(-d/1.6); ring_ = 1+.35*math.exp(-d/5.)*math.cos(d*2.1); z = SS-s.s0[k]; b = np.abs(z); sg = np.sign(z); gap = e*1.6*s.out[k]; fr = np.exp(-b/(1.7*s.out[k]+.6)); am = 1.9*s.out[k]*e*ring_*fr; th = s.w[k, 0]+1.5*b*s.sg[k]*e+.12*math.sin(t*.4+s.w[k, 1]); x[k] += am*np.cos(th); y[k] += am*np.sin(th); L[k] += sg*gap*fr*(1.1+.5*np.sin(1.4*b)); i = int(np.argmin(b)); i = min(max(i, 1), NS-3); rad[k, i:i+2] = 0; rad[k, i-1] *= .7; rad[k, i+2] *= .7
        P = C[None]+x[..., None]*N[None]+y[..., None]*B[None]+L[..., None]*T[None]; a = 2*math.pi*np.arange(SEG)/SEG; return (P[:, :, None]+rad[..., None, None]*(np.cos(a)[None, None, :, None]*N[None, :, None]+np.sin(a)[None, None, :, None]*B[None, :, None])).reshape(-1, 3)
def hook(side, t):
    """The middle line of one thread, bent round the other: <> locked into each other."""
    s = SS; pull = .10*math.sin(t*2.4)*(t < SNAP); up_ = np.array([.40*side, 0, 1.]); dn = np.array([.52*side, 0, -1.]); up_ /= np.linalg.norm(up_); dn /= np.linalg.norm(dn); r = np.sqrt(s*s+.9)-.95; C = np.where(s[:, None] > 0, up_[None]*np.abs(s)[:, None], dn[None]*np.abs(s)[:, None]); C[:, 0] = side*(.46*r)-side*.62+pull*np.exp(-s*s/60.); C[:, 1] = -side*1.02*np.tanh(s/1.3)*np.exp(-(s/9.)**2); C[:, 2] = s*.92; return C
def after(t):
    """The upper end, let go: it whips back, then curls slowly in the wind."""
    d = max(0., t-SNAP); s = np.linspace(0, 1, NS); e = 1-math.exp(-d/3.); L_ = 13.; top = np.array([4.6+.05*d, .2, 13.6+1.0*(1-math.exp(-d/14.))]); an = -math.pi/2-.42+(.5*math.sin(d*.15)+.3*math.exp(-d/6.)*math.sin(d*1.5))*s-e*(5.6+.045*d)*s**2.6; tw = .5*e*np.sin(3.2*s+d*.08); dx = np.cos(an)*np.cos(tw); dz = np.sin(an)*np.cos(tw); dy = np.sin(tw); P = np.cumsum(np.stack([dx, dy, dz], 1), 0)*L_/NS; return (top+P)[::-1]
def times(n, seed):
    """When the fibres part: a few on every half beat, more and more."""
    g = np.random.default_rng(seed); H = (6, 11, 16, 21, 26, 28.5, 31, 33.5, 36); w = np.array([1, 1.4, 2, 2.4, 3, 3, 4, 5, 6]); q = np.repeat(H, np.maximum(1, np.round(w/w.sum()*n*.80).astype(int)))[:n]; c = np.full(n, SNAP); k = g.permutation(n)[:len(q)]; c[k] = q+g.uniform(0, 1.2, len(q)); return c
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); s_ = heaven(AZ, EL, 6.6, cover=.52, amb=.7, angle=1.); bl, wh = Yarn(3), Yarn(8); c1 = times(bl.n, 5); c1[bl.hair] = 999.; c2 = np.full(wh.n, 999.); c2[:5] = (13, 23, 29, 34, 37)
    def fib(name, hex_, deep): m, k = fresh(name, hex_, rough=.42, spec=.35); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .9, 4, .6); c = mix_(rng(n, .35, .65, 0, 1, True), hex_, deep); K_(c, b.inputs['Base Color']); o = next(q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); vs = N('ShaderNodeVectorMath'); vs.operation = 'SCALE'; vs.inputs['Scale'].default_value = 1.3; K_(c, vs.inputs[0]); K_(vs.outputs[0], tr.inputs[0]); mx.inputs[0].default_value = .5; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); m['thrift'] = 1; return m
    mb, mw = fib('f-blue', '#2F70FF', '#1748E0'), fib('f-white', '#FFFFFF', '#DCE4F4'); saw = lambda t: 1.7*math.sin(math.pi*t/5.)*ramp(t, 0, 5)*(1-.0*ramp(t, 30, 38)) if t < SNAP else 0.
    late = FR[len(FR)//2]-A >= SNAP
    if not late: S1 = [bl.at(hook(1, T_(f)), saw(T_(f)), c1, T_(f)) for f in FR]
    else: S1 = [bl.at(after(max(T_(f), SNAP)), 0., np.where(np.arange(bl.n) % 5 == 0, SNAP, 999.)*1. if False else np.full(bl.n, 999.), T_(f)) for f in FR]
    if late:                                                                                    # the end is frayed: every fibre stops somewhere else and leans out
        g = np.random.default_rng(4); st = g.uniform(0, 1.5, bl.n)*2+.1; fan = g.uniform(0, 2*math.pi, bl.n); d_ = np.linspace(0, 13., NS)
        for i, f in enumerate(FR): V = S1[i].reshape(bl.n, NS, SEG, 3); c = V.mean(2); k = np.clip(1-d_/3.6, 0, 1)**1.7; o = np.stack([np.cos(fan), np.sin(fan)*.8, np.sin(fan*2)*.6], 1)[:, None]*k[None, :, None]*1.25; dead = d_[None] < st[:, None]; V = V+o[:, :, None]; V = np.where(dead[..., None, None], (c+o)[:, :, None], V); idx = np.argmax(~dead, 1); tip = (c+o)[np.arange(bl.n), idx]; V = np.where(dead[..., None, None], tip[:, None, None], V); S1[i] = V.reshape(-1, 3)
    o1 = mesh_obj('blue', S1[0], bl.Q, mb, True); shape_anim(o1, FR, S1)
    def wline(t):
        C = hook(-1, t); d = t-SNAP
        if d > 0: C = C+np.array([-1., 0, -.25])*(.9*d*d)*(1-.0)+np.stack([1.2*np.sin(SS*.5-d*2)*min(d, 3)/3, 0*SS, 0*SS], 1)
        return C
    if not late or min(FR)-A < SNAP+8: S2 = [wh.at(wline(T_(f)), -saw(T_(f)), c2, T_(f)) for f in FR]; o2 = mesh_obj('white', S2[0], wh.Q, mw, True); shape_anim(o2, FR, S2); bake_vis(o2, FR, [T_(f) < SNAP+6 for f in FR])
    if late:                                                                                    # the other half falls away; far behind the kite is already on its way
        low = Yarn(3); S3 = [low.at((hook(1, SNAP)*np.array([1, 1, 1]))[::1]*.5+np.array([2.6, 0, -7.6])+np.array([.5, 0, -1.])*(.8*max(0, T_(f)-SNAP)**2), 0, np.full(low.n, 999.), T_(f)) for f in FR]; o3 = mesh_obj('low', S3[0], low.Q, mb, True); shape_anim(o3, FR, S3); bake_vis(o3, FR, [T_(f) < SNAP+6 for f in FR])
        P = papers(); r, _ = ours('gone', FR, P, n=48, seed=2, bridle=False); r2 = empty('g'); r.parent = r2; r2.scale = (4.2,)*3; bake(r, FR, [pose((-34-.42*d+10*math.sin(d*.16), 300, 96-.040*d*d), (.9*math.sin(d*.16+.4), -.2, 1), (.6*math.cos(d*.16), 1, .35)) for d in [max(0, T_(f)-SNAP) for f in FR]])
    area('front', (-26, -60, 16), (0, 0, 0), 40, 15000., '#DCE8FF'); area('strip', (30, -14, 26), (0, 0, 0), 10, 8000., '#FFF1DA')
    pc = path_cam([(-3, (-10, -46, -7), (.6, 0, -2.5), -20., 60, 9.), (6, (-6, -36, -5), (.2, 0, -1.8), -8., 60, 10.), (20, (5, -31, -4), (0, 0, -1.6), 4., 60, 11.), (33, (9, -24, -3), (0, 0, -1.), 10., 60, 13.), (38, (8, -23, -3), (0, 0, -1.), 10., 60, 13.), (42, (3, -37, -6), (0, 0, 1.6), 3., 60, 9.), (54, (1, -40, -7), (.6, 0, 2.2), 0., 58, 8.), (71, (-2, -42, -8), (1.2, 0, 3.), -3., 58, 8.)]); Cam(cam, lambda f: pc(T_(f)), FR)
    return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.10, sat=1.06)
