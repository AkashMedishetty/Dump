"""444-492 September. On a blue stone floor: the digits laid in marigolds, white flowers all round them. A breath of wind goes over it and takes a few petals along."""
from ten.year27.things import *
A = START['y09_flowers']; K_ = .165; EL = 60.
def pompon(name, n, r, h, wide, mats, seed, ruffle=.25, open_=.9):
    """A full flower head of n petals in a spiral. Sits on z = 0."""
    g = np.random.default_rng(seed); V, F, MI = [], [], []
    for i in range(n):
        q = (i+.5)/n; a = i*2.39996+g.normal(0, .10); el = math.pi/2*(1-q**.62)*1.02; R_ = r*(.30+.70*q**.55); L_ = r*(.42+.22*q)*g.uniform(.85, 1.15); w = wide*r*(.6+.6*q); d = np.array([math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el)*.9]); s = np.array([-math.sin(a), math.cos(a), 0]); up = np.cross(d, s)*-1; p0 = d*(R_-L_)*[1, 1, h]; b = len(V); cu = open_*(q-.35)
        for u in (0, .45, .8, 1.): 
            for v in (-1, 0, 1): V.append(p0+d*L_*u*[1, 1, h]+s*v*w*(.35+.75*math.sin(math.pi*min(1, u*.8+.1)))+up*(-(cu*u*u)*L_*.6+(.16*abs(v)*w)+ruffle*w*g.uniform(-1, 1)*u))
        F += [(b+3*x+y, b+3*x+y+1, b+3*x+y+4, b+3*x+y+3) for x in range(3) for y in range(2)]; MI += [int(g.integers(len(mats)))]*6
    V = np.array(V); V[:, 2] += r*.25; o = mesh_obj(name, V, F, mats, True); o.data.polygons.foreach_set('material_index', MI); return link_out(o)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); e = math.radians(EL); L = Lens(K_, 50, (0, -math.cos(e), math.sin(e)), at=(0, 0, 2.), fstop=13., size=.85); s_ = daylight(az=205, el=33, power=6.6, hex_='#FFE6BE', angle=.6); gobo(s_, (4, 4, 0), 260, (3, 4), (150., 150.), 5., 46, 9, 80, (0, 130), 1500.)
    fl, k = fresh('y-stone', '#1C55EE', rough=.22, spec=.45); b, N, K__, M_, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K__(rng(noise(P, .05, 6, .65), .35, .65, .14, .32), b.inputs['Roughness']); K__(mix_(rng(noise(P, .035, 7, .62), .35, .65, 0, 1, True), '#1648D2', '#2260F2'), b.inputs['Base Color']); mesh_obj('floor', [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], fl, False)
    go = [through('y-m%d' % i, a, b_, .22, .6) for i, (a, b_) in enumerate((('#FFC630', '#FFD75E'), ('#FFB51E', '#FFC84A'), ('#FFD75E', '#FFE68E')))]; wi = [through('y-w%d' % i, a, b_, .28, .6) for i, (a, b_) in enumerate((('#FFFFFF', '#FFF9EA'), ('#F6F5EE', '#FFF6DC')))]; R_ = 2.75; mg = [pompon('mg', 110, R_, .78, .24, go, s) for s in range(5)]; wt = [pompon('wh', 84, R_*.98, .62, .15, wi, 20+s, .10, 1.5) for s in range(5)]; g = np.random.default_rng(8)
    st = 21.; C = field(st, (-560, 560), (-620, 560), True, .07); 
    # the digits get a neat edge: a string of flowers along the outline first, then the inside is filled
    E_ = np.vstack([along(np.vstack([P, P[:1]]), 21.)[0][:-1] for P in level(11.)]); keep = []; from scipy.spatial import cKDTree
    for p in E_:
        if all((p[0]-q[0])**2+(p[1]-q[1])**2 > 18.**2 for q in keep): keep.append(p)
    E_ = np.array(keep); inn = C[dist(C) > 13]; inn = inn[cKDTree(E_).query(inn)[0] > 17.]; mar_ = np.vstack([E_, inn]); d = dist(C); wh_ = C[(d < -15) & (d > -66)]; wh_ = wh_[cKDTree(mar_).query(wh_)[0] > 21.]
    for lo_, hi_, m_, z_ in ((3., 99., go[1], .5), (-64., -3., wi[1], .25)):                         # a bed of petals under the heads, so no stone shows between them
        v_, f_ = cloth([P for P in level(max(lo_, -64.)) ]+([] if lo_ > 0 else level(-3.)), 16., lambda Q, lo_=lo_, hi_=hi_: (dist(Q) > lo_) & (dist(Q) < hi_)); W_ = L.ground(v_); W_[:, 2] = z_; mesh_obj('bed', W_, f_, m_, False)
    def gust(p, t): x = (p[0]+500)/1000*20+4; q = t-x-6; return math.exp(-(q/5.5)**2)*1.
    for S, ms, z in ((mar_, mg, 0.), (wh_, wt, 0.)):
        W = L.ground(S, 2.)
        for p, q in zip(S, W):
            o = link(bpy.data.objects.new('fl', ms[int(g.integers(5))])); rz = g.uniform(0, 6.3); tl = g.normal(0, .16, 2); sc = g.uniform(.92, 1.08)*(1.03 if ms is mg else .95); ph = g.uniform(0, 6)
            bake(o, FR, [Matrix.Translation((q[0], q[1], .1+g.uniform(0, 0))) @ Matrix.Rotation(tl[0]+.32*gust(p, T_(f))*(1+.5*math.sin(T_(f)*1.5+ph)), 4, 'Y') @ Matrix.Rotation(tl[1]+.08*gust(p, T_(f))*math.sin(T_(f)*1.7+ph), 4, 'X') @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(sc, 4) for f in FR])
    print('flowers', len(mar_), len(wh_))
    # loose petals on the stone, some fly up with the wind
    a = np.linspace(0, 1, 6); V = [(x*2.1, s*.75*math.sin(math.pi*min(1, x*.85+.08))**.8, .25*x*x+.18*abs(s)) for x in a for s in (-1, 0, 1)]; Q = [(i*3+j, i*3+j+1, i*3+j+4, i*3+j+3) for i in range(5) for j in range(2)]; pm = [link_out(mesh_obj('pt', V, Q, m, True)) for m in (*go, *wi)]; Pp = np.stack([g.uniform(-620, 620, 420), g.uniform(-1200, 760, 420)], 1); Pp = Pp[dist(Pp) < -84]; keepd = -dist(Pp); Pp = Pp[g.uniform(0, 1, len(Pp)) < np.exp(-(keepd-84)/170)+.10]; W = L.ground(Pp)
    for i, (p, q) in enumerate(zip(Pp, W)):
        o = link(bpy.data.objects.new('pt', pm[int(g.integers(5))])); rz = g.uniform(0, 6.3); fly = g.uniform() < .55; up = g.uniform(6, 26); ph = g.uniform(0, 6); M = []; t0 = (p[0]+500)/1000*20+6
        for f in FR: u = max(0., T_(f)-t0)*(1 if fly else 0); h = up*(1-math.exp(-u/9.)); M.append(Matrix.Translation((q[0]+.055*u*u+.4*u, q[1]+.25*u, .12+h)) @ Matrix.Rotation(rz+u*.18, 4, 'Z') @ Matrix.Rotation(u*.33+(.1 if not u else 0), 4, 'X') @ Matrix.Rotation(u*.21*math.sin(ph), 4, 'Y') @ Matrix.Scale(.95, 4))
        bake(o, FR, M)
    area('fill', (-60, -110, 120), (0, 0, 0), 90, 52000., '#A9C4FF'); L.go(cam, FR); return None, lambda f: dict(bloom=.06, vig=.13, contrast=1.08, sat=1.03)
