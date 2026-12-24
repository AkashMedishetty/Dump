"""What the sets of "Carry the light." share: the bonam (two limewashed clay pots with turmeric and neem, a clay lamp on top), wet stone, the lane, evening. 1 unit = 1 cm."""
from ten.kit import *
from ten.lamp.things import Flames, FLAME
from ten.lookup.things import plaster_, thin, Box, by_object, fbm, String, clone
from remember.things import shape_anim, grid
from remember.hall import nodes
from scipy.ndimage import gaussian_filter
def evening(k=1., sky='#2458D8', low='#5F8EEC', amb=.82, key=1.7, az=118., el=38.):
    """The blue quarter of an hour after sunset: soft light from a wide sky, a little more from the west. Shadows stay blue."""
    world(sky, low, amb*k); a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); s = sun('west', -d, key*k, '#9FC0FF', 22.); s.visible_glossy = False; return s
def doorlight(p, to, power, size=30., hex_='#FFB05A'):
    """Warm light from an open door or a lamp beside the picture."""
    l = area('door', p, to, size, power, hex_); return l
# ------------------------------------------------------------------ the pot
def limed(name='p-lime', bands=(), scale=1.):
    """Clay under lime wash put on with a brush: strokes round the pot, terracotta where it is thin or knocked off, turmeric laid on by hand between the heights bands = ((z0, z1), ...), its edge never straight, and where it ran."""
    m, k = fresh(name, '#F2EFE6', rough=.80, spec=.22)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); z = sp.outputs[2]; s = scale; ang = M('ARCTAN2', sp.outputs[1], sp.outputs[0]); cy = N('ShaderNodeCombineXYZ'); K_(M('MULTIPLY', ang, 2.2), cy.inputs[0]); K_(M('MULTIPLY', z, 2.6*s), cy.inputs[1]); br = noise(cy.outputs[0], 1.5, 6, .7, .6); big, mid, fine = noise(P, .10*s, 6, .66, .8), noise(P, .55*s, 7, .70, .5), noise(P, 6.*s, 5, .72)
    clay = mix_(rng(mid, .35, .68, 0, 1, True), '#B65E32', '#8A3F1E'); lime = mix_(rng(br, .34, .68, 0, 1, True), '#F6F3EA', '#D3CDBF'); lime = mix_(M('MULTIPLY', rng(big, .42, .68, 0, 1, True), .40), lime, '#C9B79C'); chip = M('MAXIMUM', rng(M('ADD', M('MULTIPLY', mid, .72), M('MULTIPLY', fine, .28)), .655, .675, 0, 1, True), M('MULTIPLY', rng(br, .70, .80, 0, 1, True), .55)); c = mix_(chip, lime, clay)
    wob = M('MULTIPLY', M('SUBTRACT', noise(P, .42*s, 4, .6), .5), 1.7/s); zz = M('ADD', z, wob); thick = 0.
    for z0, z1 in bands: thick = M('MAXIMUM', thick, M('MULTIPLY', rng(zz, z0-.10, z0+.10, 0, 1, True), rng(zz, z1-.10, z1+.10, 1, 0, True)))
    if bands:
        dr = noise(mapping(P, (1.9*s, 1.9*s, .10*s)), 1., 3, .6); z0 = bands[0][0]; run = M('MULTIPLY', rng(dr, .60, .64, 0, 1, True), M('MULTIPLY', rng(z, z0-4.2/s, z0-1.2/s, 0, 1, True), rng(z, z0, z0+.3, 1, 0, True))); thick = M('MAXIMUM', thick, M('MULTIPLY', run, .8)); tu = mix_(rng(br, .32, .70, 0, 1, True), '#FFB700', '#E08E00'); tu = mix_(M('MULTIPLY', rng(fine, .5, .72, 0, 1, True), .35), tu, '#FFD45A'); c = mix_(M('MULTIPLY', thick, M('SUBTRACT', 1., M('MULTIPLY', chip, .5))), c, tu)
    K_(c, b.inputs['Base Color']); h = M('ADD', M('ADD', M('MULTIPLY', br, .55), M('MULTIPLY', fine, .16)), M('SUBTRACT', M('MULTIPLY', thick, .30) if bands else 0., M('MULTIPLY', chip, .55))); K_(bump(h, .55, .16/s), b.inputs['Normal']); K_(rng(mid, .35, .65, .66, .90), b.inputs['Roughness']); return m
def clay(name='p-clay', hex_='#A9552C'): 
    m, k = fresh(name, hex_, rough=.72, spec=.3)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .7, 7, .7); K_(mix_(rng(n, .35, .68, 0, 1, True), hex_, '#6E2F16'), b.inputs['Base Color']); K_(bump(M('ADD', noise(mapping(P, (.1, .1, 6.)), 1., 4, .7), noise(P, 7., 4, .7)), .3, .06), b.inputs['Normal'])
    return m
def smooth_prof(P, n=90, s=2.2):
    from scipy.ndimage import gaussian_filter1d as g1
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); Q = np.stack([np.interp(u, d, P[:, i]) for i in (0, 1)], 1); R = np.stack([g1(Q[:, i], s, mode='nearest') for i in (0, 1)], 1); R[0], R[-1] = Q[0], Q[-1]; return R
def thrown(name, prof, mat, seg=144, seed=1, off=.012, parent=None, z=0.):
    """A pot from the wheel: never quite round, a trace of the potter's fingers."""
    g = np.random.default_rng(seed); Q = smooth_prof(prof); n = len(Q); p = g.uniform(0, 6.28, 6); V = []
    for k in range(seg): a = 2*math.pi*k/seg; w = 1+off*(math.sin(2*a+p[0])+.5*math.sin(3*a+p[1])+.35*np.sin(Q[:, 1]*2.1+p[2]+a)*.6); V.append(np.stack([Q[:, 0]*w*math.cos(a), Q[:, 0]*w*math.sin(a), Q[:, 1]], 1))
    o = mesh_obj(name, np.vstack(V), [(k*n+i, ((k+1) % seg)*n+i, ((k+1) % seg)*n+i+1, k*n+i+1) for k in range(seg) for i in range(n-1)], mat, True, parent); o.location = (0, 0, z); return o
def neem_mat():
    m, k = fresh('p-neem', '#2F7A2A', rough=.42, spec=.45)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; a = N('ShaderNodeAttribute'); a.attribute_name = 'v'; t = N('ShaderNodeAttribute'); t.attribute_name = 'tone'; c = mix_(t.outputs['Fac'], '#1F6A24', '#6FA63A'); c = mix_(M('MULTIPLY', a.outputs['Fac'], .55), c, '#A9CF6A'); K_(c, b.inputs['Base Color']); o = next(q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = .38; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def sprig(g, L_=11., pairs=6):
    """A twig of neem along +x: toothed, slightly sickle-shaped leaflets in pairs and one at the tip, hanging. Points, faces, vein (0..1), tone."""
    V, F, A, T = [], [], [], []; nu, nv = 13, 5; tone0 = g.uniform(0, .7); u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]
    st = np.stack([np.linspace(0, L_, 14), .5*np.sin(np.linspace(0, 2.2, 14))*g.uniform(-1, 1), np.zeros(14)], 1)
    def leaf(p, d, s, lit):
        w = s*.155*np.sin(np.pi*u**.80)**.8*(1+.10*np.abs(np.sin(u*math.pi*9))*np.abs(v)); x = s*u; y = w*v+.10*s*u*u*d[2]; z = .10*s*(v**2)*np.sin(np.pi*u)-.16*s*u**2+.03*s*np.sin(u*7+lit*6); a = math.atan2(d[1], d[0]); X = p[0]+x*math.cos(a)-y*math.sin(a); Y = p[1]+x*math.sin(a)+y*math.cos(a); Z = p[2]+z+x*g.uniform(-.22, .12); b = len(V); V.extend(np.stack([X, Y, Z], -1).reshape(-1, 3)); F.extend((grid(nu, nv)+b).tolist()); A.extend(np.broadcast_to(np.exp(-(v/.16)**2), (nu, nv)).ravel()); T.extend(np.full(nu*nv, np.clip(tone0+g.normal(0, .12), 0, 1)))
    for i in range(pairs):
        t = .20+.70*i/(pairs-1); p = np.array([np.interp(t*L_, st[:, 0], st[:, j]) for j in range(3)])
        for sd in (-1, 1): e = math.radians(sd*(58-16*t)+g.normal(0, 5)); leaf(p, (math.cos(e), math.sin(e), sd), L_*.36*(1-.30*abs(t-.5))*g.uniform(.9, 1.1), g.random())
    leaf(st[-1], (1, 0, .3), L_*.34, g.random()); tv, tf = tube_mesh(st, .10, 5, 1); b = len(V); V.extend(list(np.array(tv))); F.extend([tuple(i+b for i in q) for q in tf]); A.extend([.2]*len(tv)); T.extend([.9]*len(tv)); return np.array(V, float), F, np.array(A), np.array(T)
def garland(R, z, n=26, L_=11., seed=3, slope=lambda r: 0., parent=None, name='neem'):
    """Neem tucked round the neck of a pot: every twig follows the shoulder and hangs over it. slope(r): how high the shoulder lies r cm from the axis."""
    g = np.random.default_rng(seed); V, F, A, T = [], [], [], []; b = 0
    for i in range(n):
        p, f, a, t = sprig(g, L_*g.uniform(.82, 1.12)); th = 2*math.pi*(i+g.normal(0, .22))/n; lift = .5+1.5*(i % 3)/2+g.uniform(0, .5); r = R+p[:, 0]*.86; zz = np.array([slope(q) for q in r])+p[:, 2]*.9+lift; yaw = g.normal(0, .16); y = p[:, 1]+p[:, 0]*math.sin(yaw); X = r*np.cos(th)-y*np.sin(th); Y = r*np.sin(th)+y*np.cos(th); V.append(np.stack([X, Y, zz], 1)); F += [tuple(int(j)+b for j in q) for q in f]; A.append(a); T.append(t); b += len(p)
    o = mesh_obj(name, np.vstack(V), F, neem_mat(), True, parent); o.location = (0, 0, z)
    for n_, a in (('v', A), ('tone', T)): o.data.attributes.new(n_, 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate(a).astype(np.float32))
    return o
BIG = [(0, 0), (4.5, .02), (7.2, .35), (11.4, 3.2), (14.4, 8.0), (15.0, 12.0), (13.6, 16.4), (10.2, 19.6), (7.3, 20.9), (6.9, 21.8), (7.4, 23.0), (8.7, 24.2), (9.2, 24.6), (9.0, 25.0), (8.2, 24.8), (6.7, 23.2), (6.2, 21.8), (0, 21.5)]
SMALL = [(0, 0), (2.8, .02), (4.4, .2), (7.2, 2.2), (8.9, 5.4), (9.0, 7.6), (8.0, 10.2), (5.9, 12.2), (4.6, 13.0), (4.4, 13.7), (4.8, 14.5), (5.7, 15.2), (5.9, 15.5), (5.6, 15.75), (5.0, 15.5), (4.2, 14.4), (3.9, 13.6), (0, 13.5)]
LAMP = [(0, 0), (1.9, .0), (2.6, .25), (3.7, 1.0), (4.3, 1.9), (4.45, 2.3), (4.25, 2.4), (3.9, 2.1), (3.1, 1.3), (2.0, .85), (0, .75)]
Z2, Z3 = 23.6, 38.2; WICK = Vector((-1.7, -2.4, Z3+2.75))                                    # foot of the small pot, of the lamp; the foot of the flame
def shoulder(prof, z0):
    Q = smooth_prof(prof); i = int(np.argmax(Q[:, 0])); j = int(np.argmin(np.where(np.arange(len(Q)) > i, Q[:, 0], 99)[:len(Q)*3//4])); r, z = Q[i:j+1, 0][::-1], Q[i:j+1, 1][::-1]; d = Q[:i, :]
    def f(q): return float(np.interp(q, r, z)-z0) if q <= r[-1] else float(z[-1]-z0-(q-r[-1])*1.6-((q-r[-1])**2)*.12)
    return f
def bonam(name='bonam', near=True, seed=0, parent=None):
    """The offering as it is carried: a big pot, a small one on it, a clay lamp. Its foot stands at (0, 0, 0)."""
    root = empty(name, parent=parent); seg = 160 if near else 36; thrown('big', BIG, limed('p-lime1', ((9.6, 14.2),)), seg, 1+seed, parent=root); thrown('small', SMALL, limed('p-lime2', ((5.2, 8.6),), 1.25), seg, 2+seed, parent=root, z=Z2); thrown('lamp', LAMP, clay(), seg//2, 3+seed, parent=root, z=Z3)
    oil = principled('p-oil', '#B07A1C', rough=.06, spec=.7, coat=.8); mesh_obj('oil', [(3.35*math.cos(a), 3.35*math.sin(a), Z3+1.55) for a in np.linspace(0, 2*math.pi, 41)[:-1]], [tuple(range(40))], oil, False, root); tube('wick', [(1.1, 1.5, Z3+1.2), (0, 0, Z3+1.35), (-1.2, -1.7, Z3+1.75), (WICK.x, WICK.y, WICK.z-.15)], .26, principled('p-wick', '#E9DFC8', rough=.9), 8, 3, root); tube('burnt', [(WICK.x*.93, WICK.y*.93, WICK.z-.32), (WICK.x, WICK.y, WICK.z+.25)], .22, principled('p-char', '#1A1210', rough=.95), 8, 2, root)
    if near: garland(7.1, 21.9, 21, 8.0, 3+seed, shoulder(BIG, 21.9), root); garland(4.6, Z2+13.6, 15, 4.7, 8+seed, shoulder(SMALL, 13.6), root)
    else: garland(7.1, 21.9, 9, 9., 3+seed, shoulder(BIG, 21.9), root); garland(4.6, Z2+13.6, 7, 5.2, 8+seed, shoulder(SMALL, 13.6), root)
    return root
# ------------------------------------------------------------------ wet stone
def setts(x0, x1, y0, y1, step=.45, seed=5, L_=(15., 24.), W_=12.5, high=2.0, dips=()):
    """Old paving, stone by stone: worn round, each a little higher, lower, tilted. Returns the height field."""
    nx, ny = int((x1-x0)/step)+1, int((y1-y0)/step)+1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); g = np.random.default_rng(seed); wx = gaussian_filter(g.normal(0, 1, X.shape), 9/step); wx = wx/wx.std()*.55; wy = gaussian_filter(g.normal(0, 1, X.shape), 9/step); wy = wy/wy.std()*.55; Xw, Yw = X+wx, Y+wy
    r = np.floor(Yw/W_).astype(int); rr = r-r.min(); m = rr.max()+1; l = g.uniform(*L_, m); off = g.uniform(0, 30, m); q = (Xw+off[rr]+900.)/l[rr]; c = np.floor(q).astype(int); u = (q-c)*l[rr]; v = Yw-r*W_; e = np.minimum(np.minimum(u, l[rr]-u), np.minimum(v, W_-v)); h = lambda k: np.mod(np.sin(r*12.9898+c*78.233+k*37.7)*43758.5453, 1.)-.5
    dome = 1-np.exp(-np.clip(e-.45, 0, None)/1.5); fn = gaussian_filter(g.normal(0, 1, X.shape), 1.1/step*.45); md = gaussian_filter(g.normal(0, 1, X.shape), 3./step*.45); bg = gaussian_filter(g.normal(0, 1, X.shape), 28./step*.6); Z = dome*(high+h(1)*.9+h(2)*.045*(u-l[rr]/2)+h(3)*.07*(v-W_/2))+(fn/fn.std()*.045+md/md.std()*.10)*dome+bg/bg.std()*.42
    for x, y, a, b_, d in dips: Z = Z-d*np.exp(-(((X-x)/a)**2+((Y-y)/b_)**2)**1.6)*(.75+.5*dome)                                   # hollows where the rain stands
    return X, Y, Z
def wet_stone(name='s-stone'):
    m, k = fresh(name, '#5D72A6', rough=.45, spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); n1, n2, n3 = noise(P, .06, 6, .66, .5), noise(P, .9, 6, .72), noise(P, 7., 4, .75); c = mix_(rng(n1, .32, .68, 0, 1, True), '#46598A', '#8396C2'); c = mix_(M('MULTIPLY', rng(n2, .45, .72, 0, 1, True), .5), c, '#26345E'); c = mix_(M('MULTIPLY', rng(n3, .62, .74, 0, 1, True), .45), c, '#A9B6D6'); c = mix_(rng(sp.outputs[2], .2, 1.2, .8, 0, True), c, '#141F44'); K_(c, b.inputs['Base Color']); K_(M('ADD', rng(n2, .35, .68, .20, .52), M('MULTIPLY', rng(n1, .4, .65, 0, 1, True), .10)), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .45; b.inputs['Coat Roughness'].default_value = .16; nb = bump(M('ADD', M('MULTIPLY', n2, .5), M('MULTIPLY', n3, .5)), .8, .22); K_(nb, b.inputs['Normal']); return m
def puddle(F, size, z=1.0, k=.05, at_=(0, 0), drops=()):
    """Rain water between and over the stones, almost still. drops: (x, y, frame) where one falls from the leaves."""
    m, h = fresh('s-water', '#071C5C', rough=.02, spec=.9)
    if h:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = h; P = N('ShaderNodeNewGeometry').outputs['Position']; n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = .16; n.inputs['Detail'].default_value = 2; K_(P, n.inputs['Vector']); bake_value(m.node_tree, n.inputs['W'].path_from_id('default_value'), list(F), [f*.035 for f in F]); H = M('MULTIPLY', n.outputs[0], 1.)
        sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); fr = N('ShaderNodeValue'); bake_value(m.node_tree, fr.outputs[0].path_from_id('default_value'), list(F), [float(f) for f in F])
        for x, y, t0 in drops:
            r = M('SQRT', M('ADD', M('POWER', M('SUBTRACT', sp.outputs[0], x), 2.), M('POWER', M('SUBTRACT', sp.outputs[1], y), 2.))); d = M('SUBTRACT', fr.outputs[0], float(t0)); on = M('GREATER_THAN', d, 0.); q = M('SUBTRACT', r, M('MULTIPLY', d, 1.15)); w = M('MULTIPLY', M('SINE', M('MULTIPLY', q, 2.3)), M('EXPONENT', M('MULTIPLY', M('MULTIPLY', q, q), -.055))); H = M('ADD', H, M('MULTIPLY', M('MULTIPLY', w, on), M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MAXIMUM', d, 0.), -.085)), 1.4)))
        K_(bump(H, 1., k), b.inputs['Normal'])
    x, y = at_; return mesh_obj('water', [(x-size, y-size, z), (x+size, y-size, z), (x+size, y+size, z), (x-size, y+size, z)], [(0, 1, 2, 3)], m, False)

# ------------------------------------------------------------------ the lane
HALF = 158.                                                                                # half the width of the lane
def mid(y): return 70.*math.sin(y/1250.)-34.*math.sin(y/530.+.6)+34.*math.sin(.6)
def turn_(y): return math.atan2(mid(y+5)-mid(y-5), 10.)
def lane_mats():
    door = coat('l-door', '#1F57D6', .38, .16); lit = emission('l-lit', '#FFB765', 5.5); return [plaster_('l-wall', ('#E9EEF8', '#5C8BE8', '#DCE6F8', '#3C70DE', '#F1EEE6', '#A9C4F4', '#EDF1FA', '#6E98EC'), dirt=.8), plaster_('l-trim', ('#F2F4FA',), dirt=.5), door, principled('l-dark', '#0A1536', rough=.25, spec=.6), lit, principled('l-iron', '#16244E', rough=.5), limed('l-step', (), .22), clay('l-tile', '#B5653A')]
def front(g, w, H=560.):
    """One house front, w wide along x, its face at y = 0 (the lane lies at -y): plinth, a panelled door in a deep frame, windows with bars, a niche, a ledge, a balcony, tiles above. Materials as in lane_mats."""
    B = Box(); b = lambda *a: B.box(*a, True); dx = g.uniform(-w*.22, w*.22); dw, dh = g.uniform(88, 104), g.uniform(188, 206); sill = 34. if g.random() < .7 else 16.; T_ = 24.
    def wall(x0, x1, z0, z1, holes):                                                       # a wall with real openings
        xs = sorted({x0, x1, *[v for h in holes for v in h[:2]]}); 
        for a, c in zip(xs[:-1], xs[1:]):
            hs = sorted([h for h in holes if h[0] <= a+.01 and h[1] >= c-.01], key=lambda h: h[2]); z = z0
            for h in hs: b(a, c, 0, T_, z, h[2], 0) if h[2] > z else None; z = h[3]
            if z < z1: b(a, c, 0, T_, z, z1, 0)
    holes = [(dx-dw/2, dx+dw/2, sill, sill+dh)]; wins = []
    for sx in (-1, 1):
        c = (sx*w/2+dx+sx*dw/2)/2; room = abs(sx*w/2-dx)-dw/2
        if room > 88: ww = min(74., room-44); wins.append((c-ww/2, c+ww/2, sill+82, sill+82+g.uniform(84, 104)))
        elif room > 46: holes.append((c-13, c+13, sill+112, sill+146)); b(c-13, c+13, T_-3, T_, sill+112, sill+146, 4)          # the niche for a lamp
    up = [(c-37, c+37, 372, 372+96) for c in np.linspace(-w/2+66, w/2-66, max(1, int(w//150)))]; wall(-w/2, w/2, 0, H, holes+wins+up); b(-w/2-1, w/2+1, -9, 0, 0, sill-6, 6); b(-w/2, w/2, -11, 0, 318, 328, 1); b(-w/2, w/2, -7, 0, 328, 333, 1)
    for i in range(int(sill//16)): b(dx-dw/2-18+i*2, dx+dw/2+18-i*2, -40+i*15, -8, 0 if i == 0 else i*16, (i+1)*16+1, 6)
    f = 11.; b(dx-dw/2-f, dx-dw/2, -5, 6, sill, sill+dh+f, 1); b(dx+dw/2, dx+dw/2+f, -5, 6, sill, sill+dh+f, 1); b(dx-dw/2-f-4, dx+dw/2+f+4, -8, 6, sill+dh, sill+dh+f+3, 1); op = g.random() < .28
    for sd in (-1, 1):                                                                       # two leaves of the door, panels, studs
        a, c = (dx-dw/2, dx) if sd < 0 else (dx, dx+dw/2)
        if op and sd > 0: b(a, c, T_-2, T_, sill, sill+dh, 4); continue
        b(a+.5, c-.5, 9, 14, sill, sill+dh, 2)
        for j in range(4): z0 = sill+8+j*(dh-10)/4; b(a+6, c-6, 6.6, 9, z0, z0+(dh-10)/4-8, 2); b(a+10, c-10, 5.2, 6.6, z0+4, z0+(dh-10)/4-12, 2)
    b(dx-3, dx-1, 3, 9, sill+dh*.48, sill+dh*.48+13, 5); b(dx+1, dx+3, 3, 9, sill+dh*.48, sill+dh*.48+13, 5)
    for k, (a, c, z0, z1) in enumerate(wins+up):
        lit = g.random() < .55; b(a, c, T_-3, T_, z0, z1, 4 if lit else 3); b(a-7, a, -4, 5, z0-7, z1+7, 1); b(c, c+7, -4, 5, z0-7, z1+7, 1); b(a-7, c+7, -4, 5, z1, z1+7, 1); b(a-11, c+11, -8, 5, z0-8, z0, 1); n = int((c-a)//10); [b(a+(i+.5)*(c-a)/n-.6, a+(i+.5)*(c-a)/n+.6, 5, 6.2, z0, z1, 5) for i in range(n)]; b(a, c, 5.2, 6.4, (z0+z1)/2-.7, (z0+z1)/2+.7, 5)
        if k >= len(wins) or g.random() < .5: q = g.uniform(30, 40); [b(*( (a-7-q, a-8) if sd < 0 else (c+8, c+7+q)), -7, -3.6, z0-4, z1+4, 2) for sd in (-1, 1)]; [b(*((a-9-q+4, a-11) if sd < 0 else (c+11, c+5+q)), -8, -7, z0+3+j*(z1-z0)/7, z0+3+(j+.62)*(z1-z0)/7, 2) for sd in (-1, 1) for j in range(7)]
    if g.random() < .5: a0 = g.uniform(-w/2+90, w/2-90); b(a0-80, a0+80, -58, 0, 333, 343, 1); b(a0-80, a0+80, -58, -55, 418, 422, 5); [b(a0-80+i*160/20-.6, a0-80+i*160/20+.6, -57.2, -55.8, 343, 418, 5) for i in range(21)]
    b(-w/2-6, w/2+6, -34, T_, H, H+7, 1); px = g.choice([-1, 1])*(w/2-9); B.cyl(px, -6, [(3.4, 0), (3.4, H)], 5, 12); [B.cyl(px, -6, [(4.4, z), (4.4, z+7)], 5, 12) for z in (60, 230, 400)]
    if g.random() < .7: z = g.uniform(258, 300); b(-w/2, w/2, -1.6, -.6, z, z+1.2, 5); b(-w/2, w/2, -1.6, -.6, z+4, z+5, 5)
    return B
def lane(y0, y1, seed=3, H=560., pave=True, p0=None, bulbs=True, every=235., water=True, F=(0,)):
    """The lane from y0 to y1, following mid(y)."""
    M_ = lane_mats(); g = np.random.default_rng(seed); out = []
    for sd in (-1, 1):
        y = y0+g.uniform(-200, 0)
        while y < y1:
            w = g.uniform(250, 390); c = y+w/2; o = front(g, w, H+g.uniform(-50, 90)).mesh('front', M_); a = turn_(c); o.matrix_world = Matrix.Translation((mid(c)+sd*(HALF+g.uniform(-7, 7)), c, 0)) @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Rotation(-sd*math.pi/2, 4, 'Z'); md = o.modifiers.new('b', 'BEVEL'); md.width = 1.1; md.segments = 2; md.limit_method = 'ANGLE'; md.harden_normals = False; out.append(o); y += w+.5
    if pave:
        X, Y, Z = setts(-HALF-60, HALF+60, 0, 480, 1.1, seed); Z = Z-.9*np.exp(-((X/34.)**2)); me = mesh_obj('pave', np.stack([X, Y, Z-2.0], -1).reshape(-1, 3), grid(*X.shape), wet_stone()); d = me.data; bpy.data.objects.remove(me); y = y0 if p0 is None else p0
        while y < y1: o = link(bpy.data.objects.new('pave', d)); o.location = (mid(y+240), y, 0); y += 479
        if water: puddle(F, 1, -1.05, .05); w = bpy.data.objects['water']; w.data.vertices.foreach_set('co', np.array([(-HALF-140, y0-100, -.62), (HALF+140, y0-100, -.62), (HALF+140, y1+100, -.62), (-HALF-140, y1+100, -.62)], np.float32).ravel()); w.data.update()
    if bulbs:
        e = emission('l-bulb', '#FFC57A', 26.); proto = ball('bulb', 2.3, e, (0, 0, -900), 14); proto.hide_render = True; wire = principled('l-wire', '#0C1430', rough=.6); V, Fc = [], []
        for k, y in enumerate(np.arange(y0+90, y1, every)):
            a, b_ = Vector((mid(y)-HALF+4, y+g.uniform(-30, 30), 440+g.uniform(-22, 30))), Vector((mid(y)+HALF-4, y+g.uniform(-30, 30), 440+g.uniform(-22, 30))); n = 13; P = [a.lerp(b_, i/40)+Vector((0, 0, -46*(1-(2*i/40-1)**2))) for i in range(41)]; tube('wire', P, .45, wire, 5, 1)
            for i in range(1, n): q = a.lerp(b_, i/n)+Vector((0, 0, -46*(1-(2*i/n-1)**2)-3.6)); o = link(bpy.data.objects.new('bulb', proto.data)); o.location = q; o.visible_shadow = False
            l = area('string', tuple(a.lerp(b_, .5)+Vector((0, 0, -50))), tuple(a.lerp(b_, .5)+Vector((0, 0, -300))), 200, 26000., '#FFB868', 20); l.visible_camera = l.visible_glossy = False
    return out
# ------------------------------------------------------------------ who carries them: only cloth, seen from behind
def borders():
    """A sari: a woven border of gold at the hem and along the end that falls over the shoulder, folds in the cloth."""
    m = bpy.data.materials['l-body']; nt = m.node_tree; b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = __import__('remember.hall', fromlist=['x']).node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); x, y, z = sp.outputs; old = b.inputs['Base Color'].links[0].from_socket; hem = M('MULTIPLY', M('GREATER_THAN', z, -149.), M('LESS_THAN', z, -141.5)); q = M('ADD', M('MULTIPLY', x, .80), M('MULTIPLY', M('ADD', z, 44.), .60)); st = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', q, .0), M('LESS_THAN', q, 1.5)), M('MULTIPLY', M('LESS_THAN', z, -22.), M('GREATER_THAN', z, -75.))); wv = M('ADD', .72, M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', x, z), 5.)), .28)); g = M('MULTIPLY', M('MAXIMUM', hem, st), wv); blouse = M('MULTIPLY', M('LESS_THAN', q, 0.), M('GREATER_THAN', z, -60.)); c = mix_(g, mix_(blouse, old, '#1A3FAE'), '#C98A22')
    zb = M('ADD', -33.5, M('MULTIPLY', M('MULTIPLY', x, x), .052)); near_ = M('MULTIPLY', M('LESS_THAN', M('ABSOLUTE', x), 12.5), M('GREATER_THAN', z, -40.)); up_ = M('MULTIPLY', near_, M('GREATER_THAN', z, zb)); rim = M('MULTIPLY', near_, M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', z, M('SUBTRACT', zb, .55))), .55)); at = N('ShaderNodeAttribute'); at.attribute_name = 'skin'; oi = N('ShaderNodeObjectInfo'); sk = mix_(oi.outputs['Random'], '#8A5434', '#5E3822'); c = mix_(rim, c, '#C98A22'); K_(mix_(M('MAXIMUM', up_, M('GREATER_THAN', at.outputs['Fac'], .5)), c, sk), b.inputs['Base Color'])
    below = M('GREATER_THAN', q, 1.5); fo = M('MULTIPLY', M('SINE', M('ADD', M('MULTIPLY', q, 1.5), M('MULTIPLY', noise(P, .12, 3, .6), 9.))), M('MULTIPLY', below, M('GREATER_THAN', z, -62.))); K_(bump(M('ADD', M('MULTIPLY', fo, .45), noise(P, .35, 4, .6)), .6, .9), b.inputs['Normal'])
def women(cols=('#EEF2FB', '#2B63E0', '#F6F4EE', '#5D8FF0', '#E4EBFA', '#1C49BE', '#F3EFE2', '#C9D8F6')):
    """Women from behind, hair tied, a long skirt in folds. The crown of the head is at (0, 0, 0), they look along +y. Never a face."""
    from line.crowd import bodies, zones
    from phe3d.stage import person
    seeds = []
    for k in range(1, 90):
        r = np.random.default_rng(k); J = lambda: r.uniform(-1, 1); r.uniform(); r.uniform(); [J() for _ in range(4)]; [J() for _ in range(6)]; hood = r.random() < .22; hair = int(r.integers(0, 6))
        if not hood and hair == 3: seeds.append((k, hair))
        if len(seeds) == 5: break
    principled('l-collar', '#EDF1FA', rough=.85); me = bodies([(k, 'rest') for k, _ in seeds], cols); borders(); out = []; jas = principled('w-jas', '#FFFFFF', rough=.7); a = np.linspace(0, 2*math.pi, 110, endpoint=False); g = np.random.default_rng(4)
    for q, (k, hair) in zip(me, seeds):
        n = len(q.vertices); V = np.empty(n*3, np.float32); q.vertices.foreach_get('co', V); V = V.reshape(-1, 3).copy(); V *= (100. if np.ptp(V[:, 2]) < 10 else 1.); top = V[:, 2].max(); sc = 154./top; V *= sc; hd = V[V[:, 2] > 154-9]; c = hd.mean(0); V -= [c[0], c[1], 154.]; mi = np.empty(len(q.polygons), np.int32); q.polygons.foreach_get('material_index', mi); mi[mi >= 2] = 0; q.polygons.foreach_set('material_index', mi); q.vertices.foreach_set('co', V.astype(np.float32).ravel()); q.update(); hand = ((V[:, 2] < -57) & (V[:, 2] > -106) & (np.abs(V[:, 0]) > 15.5)).astype(np.float32); q.attributes.new('skin', 'FLOAT', 'POINT').data.foreach_set('value', hand); cx = V[(V[:, 2] < -58) & (V[:, 2] > -70)].mean(0); zz = np.linspace(-52, -151, 60); ph = g.uniform(0, 6.28, 5); S = []
        for z in zz: t = (z+52)/-99.; w = t**.8; f = w*(1.3*np.sin(8*a+ph[0]+.6*t)+.9*np.sin(15*a+ph[1]-t)+.5*np.sin(27*a+ph[2])); S.append(np.stack([cx[0]+(15.8+7.5*t**.7+f)*np.cos(a), cx[1]+(12.2+9.5*t**.7+f)*np.sin(a), np.full(110, z)], 1))
        sk = mesh_obj('skirt', np.vstack(S), [(i*110+j, (i+1)*110+j, (i+1)*110+(j+1) % 110, i*110+(j+1) % 110) for i in range(59) for j in range(110)], q.materials[0], True); ha = V[(V[:, 1] < -7) & (V[:, 2] > -26)]; bk = ha[np.argmin(ha[:, 1])] if len(ha) else np.array([0, -9, -10]); J_ = []
        for i in range(26): t = i/25*math.pi*1.15-.25; J_.append((*__import__('room.kit', fromlist=['x']).ball_part((bk[0]+6.0*math.cos(t), bk[1]+4.2-1.2*math.sin(t), bk[2]+1.+5.0*math.sin(t)+g.normal(0, .25)), .75, (1, 1, 1), 5, 7), 0))
        body = link(bpy.data.objects.new('body', q)); [setattr(o, 'select_set', o.select_set) if False else None for o in (sk,)]
        for o in bpy.context.selected_objects: o.select_set(False)
        for o in (sk, body): o.select_set(True)
        bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); out.append(body.data); bpy.data.objects.remove(body)
    return out
def pad_mesh():
    """The ring of rolled cloth between head and pot."""
    m = thin('w-ring', '#F1F3FA', .1); o = tube('ring', [((5.2+.25*math.sin(9*t))*math.cos(t), (5.2+.25*math.sin(9*t))*math.sin(t), .9) for t in np.linspace(0, 2*math.pi, 60)], 1.55, m, 12, 1); d = o.data; bpy.data.objects.remove(o); return d
HEAD = 154.                                                                                # crown of the head; the pot stands on a ring of cloth on it
def gait(f, i, step=15.):
    """How a person walks who carries a pot: sideways, up, lean (degrees). Every step falls on a beat."""
    p = math.pi*(f/step+(i % 2)+.12*(hash1(i, 3)-.5)); a = .8+.4*hash1(i, 5); return Vector((1.7*a*math.sin(p), 1.2*a*math.sin(2*p+.4), 2.0*a*(abs(math.sin(p))-.5))), 1.5*a*math.sin(p+.5), 1.0*a*math.sin(2*p+1.)

# ------------------------------------------------------------------ many of them
def flame_mesh(k=20.):
    m = emission('m-flame', '#FFBC55', k); nt = m.node_tree; e = next(q for q in nt.nodes if q.type == 'EMISSION'); N, K_ = nt.nodes.new, nt.links.new; g = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], g.inputs[0]); r = N('ShaderNodeMapRange'); r.inputs[2].default_value = 6.5; K_(g.outputs[2], r.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*lin('#FFDD96'), 1); x.inputs[7].default_value = (*lin('#FF9126'), 1); K_(r.outputs[0], x.inputs['Factor']); K_(x.outputs[2], e.inputs[0]); o = lathe('fl', [(0, 0), (.55, .35), (.92, 1.3), (.86, 2.5), (.55, 4.2), (.22, 5.8), (0, 7.2)], m, 18); d = o.data; bpy.data.objects.remove(o); return d
class Walkers:
    """Everybody who walks in the lane. at(f, i) -> x, y on the ground. Every one carries a pot with a flame; the nearest carry a light of their own."""
    def __init__(s, FR, N_, at_, lit=(), power=16000., near=(), show=None):
        s.FR = FR; src = [bonam('src%d' % k, False, k) for k in range(4)]; nr = {}; W = women(); pd = pad_mesh(); fm = flame_mesh(); s.root = []; g = np.random.default_rng(6)
        for i in range(N_):
            if i in near: r = bonam('n%d' % i, True, i)
            else: r = clone(src[i % 4], 'w%d' % i)
            M, Mw, Mf, vis = [], [], [], []; sz = 1. if i in near else .94+.12*hash1(i, 8); hh = HEAD*(.95+.09*hash1(i, 9)) if i not in near else HEAD
            for f in FR:
                x, y = at_(f, i); d, rx, ry = gait(f, i); yaw = -turn_(y); p = Vector((x, y, hh))+d; T = Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, 'Z'); Mw.append(T @ Matrix.Rotation(math.radians(rx*.6), 4, 'Y')); P = T @ Matrix.Rotation(math.radians(rx), 4, 'Y') @ Matrix.Rotation(math.radians(ry), 4, 'X') @ Matrix.Translation((0, 0, 2.1)) @ Matrix.Rotation(i*1.7 if i not in near else 0, 4, 'Z'); M.append(P); q = P @ WICK; fl = 1+.10*math.sin(f*.9+i*2.1)+.07*math.sin(f*1.7+i); Mf.append((q, fl)); vis.append(True if show is None else bool(show(f, i)))
            v = None if all(vis) else vis; bake(r, FR, M)
            if v: [bake_vis(c, FR, v) for c in r.children]
            b = link(bpy.data.objects.new('body', W[i % len(W)])); bake(b, FR, Mw, v); pa = link(bpy.data.objects.new('pad', pd)); pa.parent = b; pa.location = (0, 0, .5); v and bake_vis(pa, FR, v); s.root.append((r, Mf))
            if i not in near: o = link(bpy.data.objects.new('fl', fm)); o.visible_shadow = o.visible_diffuse = False; bake(o, FR, [Matrix.Translation(q) @ Matrix.Rotation(.10*math.sin(f*.5+i), 4, 'X') @ Matrix.Diagonal((1, 1, k, 1)) for f, (q, k) in zip(FR, Mf)], v)
            if i in lit and i not in near: l = bpy.data.lights.new('w', 'POINT'); l.color = lin(FLAME); l.shadow_soft_size = 2.5; l.energy = power; o = link(bpy.data.objects.new('w-l', l)); o.visible_camera = o.visible_glossy = False; bake(o, FR, [Matrix.Translation(q+Vector((0, 0, 7))) for q, k in Mf]); bake_value(l, 'energy', FR, [power*(k if q_ else 0) for (q, k), q_ in zip(Mf, vis)])
        for r in src:
            for c in r.children: c.hide_render = True
