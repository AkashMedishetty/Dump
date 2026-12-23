"""294-364: a bouquet comes up out of the dark: white flowers, marigolds, a wide blue satin ribbon. The lens goes close to the bow; it slips a little. In the knot sits a slim brass lighter."""
from ten.lamp.things import *
A = START['d_bow']; BOUNCES = (4, 2); SLIP = 45; O = np.array([0., -150., 104.])       # O: the knot
def satin(name='p-satin', hex_='#1750E6'):
    m, k = fresh(name, hex_, rough=.28, spec=.7, sheen=.6, sheen_tint='#A9C6FF')
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; b.inputs['Anisotropic'].default_value = .7; uv = N('ShaderNodeTexCoord').outputs['UV']; th = noise(mapping(uv, (60., 2.2, 1.)), 1., 4, .6); w = noise(mapping(uv, (2., 40., 1.)), 1., 4, .6); K_(rng(th, .3, .7, .20, .36), b.inputs['Roughness']); K_(bump(M('ADD', th, M('MULTIPLY', w, .7)), .10, .02), b.inputs['Normal'])
    return m
def band_(P, U, W_, crease, seed=0, nv=17):
    """A ribbon along P (n, 3), U: across it, W_: its width at every point, crease: how much it is gathered (0..1)."""
    n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; U = U-T*(U*T).sum(1)[:, None]; U /= np.linalg.norm(U, axis=1)[:, None]+1e-9; N = np.cross(T, U); v = np.linspace(-1, 1, nv); s = np.linspace(0, 1, n); V = []
    for i in range(n): d = crease[i]*(.34*np.sin(v*7.6+seed)+.15*np.sin(v*14.+seed*2+s[i]*3))+.10*np.sin(s[i]*7+seed)*v*v; V.append(P[i]+U[i]*(v*W_[i]*.5)[:, None]+N[i]*d[:, None])
    return np.vstack(V)
def bow(FR, T_, root):
    """Two loops, two tails, a knot. slip 0..1: it gives way."""
    m = satin(); n, nv = 70, 17; Q = [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(n-1) for j in range(nv-1)]; u = np.linspace(0, 1, n)
    slip = lambda t: back(ramp(t, SLIP, SLIP+9), 1.3)
    def loop(s, t):
        q = slip(t); L_ = 9.4-1.7*q*(s > 0); a = 2*math.pi*u; e = np.sin(a/2); x = s*(.4+L_*e**1.1); y = -.9*e-2.5*np.sin(a)*e**.5; z = 1.9*e**1.2-(1.2+2.8*q*(1 if s > 0 else .5))*e**2.2-.35*np.sin(a); U = np.stack([-.22*s*np.cos(a/2)*0-.25*s*e, .30*np.cos(a), np.ones(n)], 1); return np.stack([x, y, z], 1), U, 1.7+3.4*e**.8, np.exp(-(e/.40)**2)
    def tail(s, t):
        q = slip(t); x = s*(.4+6.0*u**1.1+.9*np.sin(u*5.2)); z = -.3-(13.5+1.5*(s < 0))*u**1.05-1.2*q*u; y = -.9-4.6*u**.75-.8*np.sin(u*4.4+s)*u**.5; U = np.stack([np.cos(u*2.2*s)*1., .25+.5*np.sin(u*4.+s), .5*s*np.ones(n)], 1); return np.stack([x, y, z], 1), U, 1.7+2.6*ramp_(u, 0, .35), np.exp(-(u/.16)**2)
    ramp_ = lambda x, a, b: np.clip((x-a)/(b-a), 0, 1)
    for k, (fn, s) in enumerate(((loop, -1), (loop, 1), (tail, -1), (tail, 1))):
        S_ = [band_(*fn(s, T_(f)), seed=k*1.9) for f in FR]; o = mesh_obj('bow', S_[0], Q, m, True, root); uvs(o, np.array([(j/(nv-1), i*.25) for i in range(n) for j in range(nv)])); len(FR) > 1 and shape_anim(o, FR, S_); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .035
    P = np.stack([np.zeros(40), -1.35*np.cos(np.linspace(-1.9, 1.9, 40))-.1, 1.75*np.sin(np.linspace(-1.9, 1.9, 40))], 1); K0 = band_(P, np.tile([1., 0, 0], (40, 1)), np.full(40, 2.5), np.full(40, .55), 3); k = mesh_obj('knot', K0, [(i*nv+j, i*nv+j+1, (i+1)*nv+j+1, (i+1)*nv+j) for i in range(39) for j in range(nv-1)], m, True, root); uvs(k, np.array([(j/(nv-1), i*.12) for i in range(40) for j in range(nv)])); k.modifiers.new('s', 'SOLIDIFY').thickness = .05
    bake(k, FR, [Matrix.Translation((-.55*slip(T_(f)), -.25*slip(T_(f)), -1.25*slip(T_(f)))) @ Matrix.Rotation(math.radians(13*slip(T_(f))), 4, 'Y') for f in FR])
def flowers(root):
    """White roses and marigolds in a dome, dark leaves at the rim, stems in blue paper below."""
    W = [bloom_mesh('rose%d' % i, petal_mat('p-rose', '#FFFFFF', '#F3EFDC', .4), 3.7, seed=40+i, frill=.08, width=1.0, cup=.95, count=58, nu=11, nv=13, flat=.85, round_=.34) for i in range(3)]; M_ = marigolds(nu=8, nv=11); lf = petal_mat('p-leafd', '#2D7A4E', '#123F2C', .25); g = np.random.default_rng(12); a = np.linspace(0, 1, 33); wl = np.sin(a**.85*math.pi)**.9*1.7; lm = link_out(mesh_obj('leaf', [(x*8., s*w, 1.1*x*x-.30*abs(s)**1.5*w-.05*w*math.cos(x*9)*abs(s)) for x, w in zip(a, wl) for s in np.linspace(-1, 1, 9)], [(i*9+j, (i+1)*9+j, (i+1)*9+j+1, i*9+j+1) for i in range(32) for j in range(8)], lf))
    C = Vector((0, 1.5, 9.5)); R = 12.; k = 0
    for i in range(54):
        z = 1-1.30*(i+.5)/54; r = math.sqrt(max(0, 1-z*z)); p = i*2.399; d = Vector((r*math.cos(p), r*math.sin(p)*.85, z*.9)); q = C+d*R; w = (i % 5) not in (1, 3); m = W[i % 3] if w else M_[i % 4]; o = link(bpy.data.objects.new('fl', m), root); o.matrix_basis = Matrix.Translation(q) @ (d+Vector((0, -.15, .15))).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(g.uniform(0, 6), 4, 'Z') @ Matrix.Scale(g.uniform(.95, 1.18) if w else g.uniform(1.0, 1.2), 4)
    for i in range(40): p = i*2.399; z = g.uniform(-.55, .30); r = math.sqrt(1-z*z); d = Vector((r*math.cos(p), r*math.sin(p)*.85, z)); o = link(bpy.data.objects.new('lf', lm), root); o.matrix_basis = Matrix.Translation(C+d*(R*.88)) @ (d+Vector(g.normal(0, .3, 3))).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Scale(g.uniform(.8, 1.15), 4)
    pp = paper('p-wrap', '#FFFEFA', '#F6F2E8', scale=.8, through=.12); V, F = [], []; n = 160; H_ = 16
    for j in range(H_+1):
        t = j/H_
        for i in range(n): b = 2*math.pi*i/n; pl = .5+.5*math.sin(b*17+math.sin(b*3)*2); r = mix(1.7, 13.4, (max(0, t-.6)/.4)**1.7) if t > .6 else mix(4.6, 1.7, (t/.6)**.7); r *= 1+(.13*pl if abs(t-.6) > .02 else .05*pl); V.append((r*math.cos(b), r*math.sin(b)*.85+.0, -11.5+19.*t+(1.4*math.sin(b*4+1)+.7*math.sin(b*9))*(t > .99)))
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(H_) for i in range(n)]; mesh_obj('wrap', V, F, pp, True, root)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); stage(k=.30, wide=500.); strings(xs=((-31., 34.), (33., 30.), (-14.5, 42.), (15., 45.))); root = empty('bouquet', tuple(O)); flowers(root); b = empty('bowroot', (0, -1.6, -.2), root); bow(FR, T_, b); lg, hg, wh = lighter(); lg.parent = b; sl = lambda t: back(ramp(t, SLIP, SLIP+9), 1.3)
    bake(lg, FR, [Matrix.Translation((.15+.6*sl(T_(f)), .75-2.45*sl(T_(f)), -4.5+3.1*sl(T_(f)))) @ Matrix.Rotation(math.radians(30*sl(T_(f))), 4, 'X') @ Matrix.Rotation(math.radians(5+20*sl(T_(f))), 4, 'Y') for f in FR])
    def pos(t): e = back(ramp(t, -6, 21), .9); return Vector((0, 0, -46*(1-e)+.25*math.sin(t*.12)))
    bake(root, FR, [Matrix.Translation(Vector(O)+pos(T_(f))) @ Matrix.Rotation(math.radians(9*(1-smooth(ramp(T_(f), -4, 26)))+.8*math.sin(T_(f)*.1)), 4, 'Y') @ Matrix.Rotation(math.radians(-16+18*smooth(ramp(T_(f), 0, 40))), 4, 'Z') for f in FR])
    pc = path_cam([(-3, (-10., -92., 5.), (0, 0, 6.), 3., 50, 5.6, (0, -9, 7)), (16, (-6., -78., 5.), (0, 0, 6.5), 1., 50, 5.6, (0, -9, 7)), (30, (-2., -46., 3.), (0, 0, 2.4), -1., 52, 8., (0, -5, 1)), (43, (2., -27., 1.6), (.2, 0, -.6), -2., 55, 11., (0, -3.4, 0)), (54, (3., -25.5, 1.9), (1.1, 0, .5), 0., 58, 13., (.6, -3.4, -.4)), (73, (2.2, -23.5, 2.2), (1.3, 0, .8), .6, 60, 14., (.7, -3.4, -.3))])
    def fn(f): k = pc(T_(f)); o = Vector(O); return dict(k, loc=tuple(o+Vector(k['loc'])), at=tuple(o+Vector(k['at'])), focus=tuple(o+Vector(k['focus'])))
    Cam(cam, fn, FR); area('soft', tuple(O+np.array([-60, -70, 60])), tuple(O+np.array([0, 0, 4])), 44, 135000., '#FFEFD6'); area('blue', tuple(O+np.array([70, 10, 30])), tuple(O), 20, 60000., '#8DB8FF', 90); area('goldb', tuple(O+np.array([-46, 46, 40])), tuple(O+np.array([0, 0, 6])), 20, 60000., '#FFCB74', 60); area('strip', tuple(O+np.array([16, -46, 4])), tuple(O), 3, 9000., '#FFF6E8', 34); area('fillf', tuple(O+np.array([30, -60, 26])), tuple(O+np.array([0, 0, 4])), 40, 52000., '#FFF3E2')
    P = Place((0, 0, 0), 90); mirror(P, tuple(O+np.array([-30, -30, 8])), tuple(O), 10, 44, 4., '#FFFFFF'); mirror(P, tuple(O+np.array([24, -40, -6])), tuple(O), 20, 30, 2.4, '#FFD28A'); return None, lambda f: dict(bloom=.05, vig=.18, contrast=1.08, sat=1.04)
