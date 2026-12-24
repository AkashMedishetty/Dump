"""150-270: the wave runs down the hall, reaches the walls and jumps: strings of bulbs, brass chandeliers, rows of theatre lamps, a wall of light round the great window. Layer by layer the dark hall becomes a bright one; the lens goes with it and out through the window."""
from ten.diwali.things import *
A = START['d03_hall']; BOUNCES = (4, 2); W_, L_, H_ = 520., 2300., 900.; WIN = (150., 640.)          # half the width, length, height; the window: half its width, its height
ON = dict(floor=(0, 30), strings=(15, 45), chand=(45, 70), theatre=(75, 86), wall=(90, 108))                            # when each layer starts and ends
def chandelier():
    """Brass: a turned stem, two rings of arms, a cup under every bulb. Returns the mesh and where its bulbs sit."""
    br = old_brass('w-brass', '#DFA64A', .16); parts = [turned('st', bead(0, 0, 3)+[(5, 3), (9, 8), (11, 14), (8, 20), (4, 25), (3, 32), (5, 38), (7.5, 44), (5, 50), (2.6, 56), (2.4, 90), (4.5, 95), (5.4, 100), (2.4, 106), (1.1, 110), (1.1, 330)], br, 40)]; B = []
    for n, R, z, dz in ((12, 74., 22., 16.), (8, 46., 58., 14.)):
        for j in range(n):
            a = 2*math.pi*j/n; P = [(r*math.cos(a), r*math.sin(a), zz) for r, zz in bez((5, z), (R*.35, z-14), (R*.75, z-10), (R, z+6), n=8)[:, :2]]; parts.append(tube('arm', P, 1.15, br, 10, 2)); e = np.array(P[-1]); c = turned('cup', [(0, -2), (2, -1.4), (6.4, 0), (6.8, .7), (3, 1.4), (2.4, 2.4), (2.6, 9.), (0, 9.)], br, 18); c.data.transform(Matrix.Translation(e+[0, 0, .5])); parts.append(c); B.append(e+[0, 0, 13.5])
        parts.append(tube('ring', [(R*.62*math.cos(a), R*.62*math.sin(a), z-9) for a in np.linspace(0, 2*math.pi, 49)], .8, br, 8, 1))
    return joined('chand', parts), np.array(B)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); world('#1C4CC8', None, .16); wl, pn, tr = coat('h-wall', '#0D34AE', .55, .05, spec=.4), coat('h-pier', '#E4EBFA', .42, .03, spec=.5), coat('h-trim', '#E9EEF9', .4, .02)
    fl = plane('floor', -900, 900, -500, L_+100, 0, wl); gl = Glow(fl, (-W_, W_), (-300., L_), 4., base='#0A2684', near=.30, w=(8., 22., 70.))
    for s in (-1, 1):
        rbox('side', 10, L_+800, H_, 1, wl, loc=(s*(W_+5), L_/2-300, H_/2)); rbox('rail', 7, L_+800, 9, 2, tr, loc=(s*(W_-3), L_/2-300, 120)); rbox('corn', 26, L_+800, 22, 5, tr, loc=(s*(W_-12), L_/2-300, H_-60)); rbox('skirt', 6, L_+800, 26, 2, tr, loc=(s*(W_-3), L_/2-300, 13))
        for y in np.arange(-200, L_, 310.):
            rbox('pier', 30, 62, H_-70, 3, pn, loc=(s*(W_-12), y, (H_-70)/2)); rbox('cap', 40, 76, 18, 4, tr, loc=(s*(W_-14), y, H_-86)); rbox('foot', 38, 74, 34, 3, tr, loc=(s*(W_-14), y, 17))
            for z0, z1 in ((150, 430), (470, 740)): mesh_obj('panel', [(s*(W_-1), y+155+dy, z) for dy, z in ((-95, z0), (95, z0), (95, z1), (-95, z1))], [(0, 1, 2, 3)], pn, False); [rbox('bead', 3, 196 if h else 4, 4 if h else z1-z0, 1, tr, loc=(s*(W_-2), y+155+(0 if h else q*96), (z0 if q < 0 else z1) if h else (z0+z1)/2)) for h in (0, 1) for q in (-1, 1)]
    rbox('ceil', 2*W_+40, L_+800, 12, 2, wl, loc=(0, L_/2-300, H_+6)); [rbox('beam', 2*W_, 34, 46, 4, pn, loc=(0, y, H_-23)) for y in np.arange(-45, L_, 310.)]
    ew, eh = WIN; [rbox('end', W_-ew, 12, H_, 1, wl, loc=(s*(ew+(W_-ew)/2), L_, H_/2)) for s in (-1, 1)]; rbox('endt', 2*ew, 12, H_-eh, 1, wl, loc=(0, L_, eh+(H_-eh)/2)); mesh_obj('sky', [(-ew*4, L_+320, -500), (ew*4, L_+320, -500), (ew*4, L_+320, 1200), (-ew*4, L_+320, 1200)], [(0, 1, 2, 3)], dusk('h-dusk', 1.15, (0., 900.)), False)
    g0 = np.random.default_rng(5); tl, tt, tg = [], [], []                              # the town behind the glass, three rows deep in the haze
    for lay_, (hx, k_, y_, h_, w_) in enumerate((('#2F66DA', .80, 312, 250, 26), ('#1F4FC4', .62, 306, 200, 22), ('#12369A', .42, 300, 140, 30))):
        sm_ = emission('h-sil%d' % lay_, hx, k_); sm_.cycles.emission_sampling = 'NONE'; V, F_, x = [], [], -620.
        while x < 620:
            w = w_*g0.uniform(.35, 1.2); h = h_*g0.lognormal(0, .28); n_ = len(V); V += [(x, L_+y_, -500), (x+w, L_+y_, -500), (x+w, L_+y_, 70+h), (x, L_+y_, 70+h)]; F_.append((n_, n_+1, n_+2, n_+3))
            for _ in range(int(w*h/420)): tl.append((x+w*(.15+.7*round(g0.random()*3)/3), L_+y_-1.5, 70+h-8-7*int(g0.uniform(0, (h+60)/7)))); tt.append(88+g0.uniform(0, 30)); tg.append(g0.uniform(.3, 1.2)*(.6+.25*lay_))
            x += w+(g0.uniform(0, 9) if g0.random() < .3 else 0)
        mesh_obj('town', V, F_, sm_, False)
    points('townl', tl, 1.15, WARM, tt, FR, T_, gain=tg, k=6., seg=6)
    for x in (-ew, ew): rbox('jamb', 14, 26, eh, 2, tr, loc=(x, L_-4, eh/2))
    rbox('lint', 2*ew+28, 28, 18, 3, tr, loc=(0, L_-4, eh+6))
    leaf = [(empty('leaf', (s*ew, L_-2, 0)), s) for s in (-1, 1)]                      # two wings that open for the lens
    for e, s in leaf:
        for z in np.linspace(4, eh-6, 6): rbox('b', ew, 5, 6, 1, tr, loc=(-s*ew/2, 0, z), parent=e)
        for x in (0, .5, 1): rbox('b', 6, 5, eh, 1, tr, loc=(-s*ew*x*.98-(s*2 if x == 0 else 0), 0, eh/2), parent=e)
        bake(e, FR, [Matrix.Translation((s*ew, L_-2, 0)) @ Matrix.Rotation(math.radians(s*96*smooth(ramp(T_(f), 86, 106))), 4, 'Z') for f in FR])
    # 1 the floor: two bands of clay lamps left and right of the way
    g = np.random.default_rng(3); P, T = [], []
    for s in (-1, 1):
        for i, x in enumerate((92., 116., 140., 164., 188.)):
            for y in np.arange(-150., 1900., 23.+(i % 2)*0): P.append((s*x+g.normal(0, 1.2), y+(i % 2)*11.5+g.normal(0, 1.2))); T.append(ON['floor'][0]-6+(ON['floor'][1]+6)*((y+150)/2050.)**.8+i*.5+g.uniform(0, 1.2))
    P, T = np.array(P), np.array(T); pc = path_cam([(-3, (0., -260., 62.), (0., 200., 66.), 3., 25, 8., (0, 60, 10)), (14, (10., -120., 74.), (0., 420., 110.), 1.5, 25, 8., (60, 160, 10)), (45, (14., 180., 118.), (-20., 900., 300.), -1.5, 24, 11., (0, 900, 200)), (75, (-6., 560., 190.), (0., 1300., 420.), -1., 25, 11., (0, 1300, 300)), (95, (0., 960., 260.), (0., 1900., 390.), 0., 27, 11., (0, 2000, 300)), (109, (0., 1500., 330.), (0., 2400., 372.), 0., 28, 11., (0, 2300, 330)), (123, (0., 2500., 372.), (0., 3500., 372.), 0., 28, 11., (0, 3300, 372))]); fn = lambda f: pc(T_(f)); Cam(cam, fn, FR); eye = lambda f: fn(f)['loc']; ys = [eye(f)[1] for f in FR]
    far = P[:, 1] > 900; vis = (P[:, 1] > min(ys)-40) & ~far; lv = np.zeros((len(FR), len(P)))
    if vis.any(): lv[:, vis] = lamps(FR, T_, P[vis], T[vis], eye, size=1.5)
    lv[:, ~vis] = np.array([[smooth(ramp(T_(f)-t, 0, 3)) for t in T[~vis]] for f in FR])
    if far.any(): points('farfloor', np.c_[P[far], np.full(far.sum(), 6.)], 2.2, WARM, T[far], FR, T_, gain=1., k=9.)
    # 2 strings of bulbs between the piers
    Q, TQ, wire = [], [], principled('h-wire', '#06123F', rough=.6)
    for s in (-1, 1):
        for y in np.arange(-200, L_-310, 310.):
            for lv_, z in enumerate((330., 520., 700.)):
                u = np.linspace(0, 1, 15); sag = 62-8*lv_; yy = y+310*u; zz = z-sag*4*u*(1-u); xx = s*(W_-48-26*np.sin(math.pi*u)); tube('wire', np.c_[xx, yy, zz+5], .7, wire, 6, 1); Q += list(np.c_[xx, yy, zz]); TQ += list(ON['strings'][0]+(ON['strings'][1]-ON['strings'][0])*((yy+200)/L_)*.85+lv_*2.2+g.uniform(0, 1., 15))
        for lv_, z in enumerate((805.,)): pass
    points('strings', Q, 5.2, WARM, TQ, FR, T_, gain=g.uniform(.8, 1.2, len(Q)), k=11., seg=10)
    # 3 chandeliers
    me, B = chandelier(); C, TC = [], []
    for j, y in enumerate(np.arange(420., L_-200, 370.)):
        for s in (-1, 1): p = np.array([s*215., y, 520.]); o = link(bpy.data.objects.new('ch', me)); o.location = p; t0 = ON['chand'][0]+(ON['chand'][1]-ON['chand'][0])*j/4.6+(1.5 if s > 0 else 0); C += list(p+B); TC += list(t0+np.arange(len(B))*.16)
    points('candles', C, 3.6, GOLD*1.1, TC, FR, T_, k=16., seg=10); points('halo', [np.array(c)+[0, 0, 4] for c in C], 2.0, WARM, TC, FR, T_, k=22., seg=8)
    # 4 theatre lamps on their bars
    can = coat('h-can', '#0A1440', .35, .02); bar = chrome('p-stand', '#BFC6D6', .16); K_, TK = [], []; d = Vector((0, -.86, -.5)).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); cn = joined('can', [turned('c', [(0, -26), (8, -25), (11, -18), (12, 0), (12.6, 1), (11.4, 1.2), (10.8, -1.5)], can, 24)])
    for j, y in enumerate((760., 1130., 1500., 1870.)):
        tube('bar', [(-W_+30, y, 800), (W_-30, y, 800)], 3., bar, 12, 2)
        for i in range(11): x = -430+86*i; o = link(bpy.data.objects.new('can', cn)); o.matrix_basis = Matrix.Translation((x, y, 772)) @ q; K_.append(np.array([x, y, 772])+np.array(d)*.2); TK.append(ON['theatre'][0]+j*2.8+abs(i-5)*.30)
    points('lenses', K_, 9.6, np.array([1., .74, .42]), TK, FR, T_, k=13., seg=14)
    # 5 the wall of light round the window
    X, Z = np.meshgrid(np.arange(-W_+34, W_-30, 21.), np.arange(24, H_-70, 21.)); X[1::2] += 10.5; X, Z = X.ravel(), Z.ravel(); ok = (np.abs(X) > ew+16) | (Z > eh+26); ok &= np.abs(X) < W_-26; X, Z = X[ok], Z[ok]; dd = np.maximum(np.abs(X)-ew, 0)+np.maximum(Z-eh, 0)*.9; points('wall', np.c_[X, np.full(len(X), L_-13), Z], 4.4, GOLD*np.array([1, 1.12, 1.3]), ON['wall'][0]+dd/390*15+g.uniform(0, 1.2, len(X)), FR, T_, gain=g.uniform(.7, 1.25, len(X)), k=9., seg=8)
    # what all of it does to the room
    n = lambda a, f: smooth(ramp(T_(f), a[0], a[1]+4)); z_ = lambda f: eye(f)[1]
    for nm, loc, to, sz, e, key, hx in (('l1', (0, 500, 40), (0, 500, 900), 700, 1.2e6, 'floor', '#FFB95A'), ('l2a', (-430, 700, 520), (300, 900, 200), 500, 3.6e6, 'strings', '#FFC268'), ('l2b', (430, 700, 520), (-300, 900, 200), 500, 3.6e6, 'strings', '#FFC268'), ('l3', (0, 1000, 560), (0, 1000, 0), 900, 6.5e6, 'chand', '#FFC05E'), ('l3u', (0, 1000, 480), (0, 1000, 900), 900, 5.e6, 'chand', '#FFC05E'), ('l4', (0, 1300, 790), (0, 300, 0), 800, 6.e6, 'theatre', '#FFD9A0'), ('l5', (0, L_-60, 400), (0, 600, 300), 900, 1.1e7, 'wall', '#FFC468')): o = area(nm, loc, to, sz, 1., hx); o.visible_glossy = False; bake_value(o.data, 'energy', FR, [e*n(ON[key], f) for f in FR])
    o = area('dusk', (0, L_-30, 360), (0, 0, 100), 300, 1.6e6, '#4C86FF', 600); o.visible_glossy = False; o = area('duskback', (0, -260, 500), (0, 1200, 200), 700, 9.e5, '#3F78FF'); o.visible_glossy = False
    def each(f): j = FR.index(f); gl.show(P, lv[j]*(1+.05*np.sin(f*.9+np.arange(len(P)))), eye(f), .05, T_(f)/24., L=300.)
    return each, lambda f: dict(bloom=.09, vig=.16, contrast=1.10, sat=1.05, ev=.25*(1-smooth(ramp(T_(f), 20, 60)))-.30*smooth(ramp(T_(f), 80, 108)))
