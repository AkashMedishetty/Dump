"""308-462: the dust sinks. A wall, full of colour. Then pieces fall off it that nobody had seen, and where they were the wall is still white: the mark. At the end the next leap of the drum comes up and takes the picture."""
from ten.holi.things import *
from reels.kit import flat_mark as fm_
A = START['h05_wall']; BOUNCES = (3, 2); D_, LENS = 128., 40; W_, H_ = 112., 168.; MZ = 17.2; MW = 47.
FALL = {0: 22, 1: 27, 2: 33, 3: 38, 4: 41, 5: 44, 6: 46, 7: 48}
def picture_():
    """All handfuls that ever hit this wall, one over the other: blue in the middle, the rest round it."""
    p = PW.CACHE+'/wallpic-5.npy'
    if os.path.exists(p): return np.load(p)
    from scipy.ndimage import map_coordinates
    w, h = 1120, 1680; c = sims.get('wall'); st = [stain(c, t, [0, 2], (-60, -60), (60, 60), 900, k=k, blur=1.1) for t, k in ((.10, 2.6), (.29, 3.4), (.29, 1.6))]; X, Y = np.meshgrid((np.arange(w)+.5)/w*W_-W_/2, (np.arange(h)+.5)/h*H_-H_/2); g = np.random.default_rng(12); R = np.ones((h, w, 3), np.float32)*np.float32(lin('#F4F2EC'))
    L = [(x+g.uniform(-4, 4), z+g.uniform(-4, 4), BLU, g.uniform(.75, .95), 1) for x in range(-54, 55, 15) for z in range(-84, 85, 14)]+[(-27, 53, YEL, .60, 1), (29, 47, RED, .52, 1), (-30, -50, GRE, .56, 1), (27, -55, YEL, .62, 1), (2, 66, IND, .50, 1), (0, -66, RED, .55, 1), (-36, 6, RED, .24, 0), (37, -8, GRE, .26, 0), (36, 24, WHI, .26, 1), (-36, -20, WHI, .28, 1), (-9, 55, BLU, .30, 2), (12, -50, WHI, .30, 1), (-20, -40, IND, .24, 0), (16, 58, WHI, .24, 0)]+[(x, z, BLU, .46, 0) for x, z in ((-16, 16), (14, 22), (0, -4), (-18, -14), (18, -12), (0, 33))]
    for x, z, col, k, q in L: a = g.uniform(0, 6.28); u, v = (X-x)/k, (Y-z)/k; u, v = u*math.cos(a)-v*math.sin(a), u*math.sin(a)+v*math.cos(a); cv = map_coordinates(st[q], [(v+60)/120*900, (u+60)/120*900], order=1)[..., None]; pig = PAL[col]*(1+.10*(st[2][:1, :1]*0+g.normal(0, 1, (h, w, 1)).astype(np.float32)*.35)); R = R*(1-cv)+np.clip(pig, 0, 1)*cv
    np.save(p, R.astype(np.float32)); return R
def pieces_(V, Fc, kind):
    """One mesh into the pieces that hang together."""
    n = len(V); up = list(range(n))
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for k in Fc:
        for b in k[1:]: up[root(b)] = root(k[0])
    out = {}
    for k in Fc: out.setdefault(root(k[0]), []).append(k)
    R = []
    for L in out.values(): ids = sorted({a for k in L for a in k}); m = {a: i for i, a in enumerate(ids)}; R.append(([V[a] for a in ids], [tuple(m[a] for a in k) for k in L], kind))
    return R
def coloured():
    m, k = fresh('h-coloured', '#FFFFFF', rough=.95, spec=.06)
    if not k: return m
    b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; R = picture_(); im = bpy.data.images.new('wallpic', R.shape[1], R.shape[0], alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; q = np.ones(R.shape[:2]+(4,), np.float32); q[..., :3] = R; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); t = N('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; K(N('ShaderNodeUVMap').outputs[0], t.inputs[0]); K(t.outputs[0], b.inputs['Base Color']); P = N('ShaderNodeNewGeometry').outputs['Position']; a = noise(P, .55, 7, .7); c = noise(P, 6., 5, .75); K(bump(M('ADD', a, M('MULTIPLY', c, .35)), .6, .45), b.inputs['Normal']); return m
def build(F):
    FR = list(F); t_ = lambda f: f-A; cam = begin(LENS); s_ = big_sun(az=214, el=36, power=5.6, sky=.62); gb = gobo(s_, (0, 0, 10), 300, (3, 4), (58., 66.), 3.6, 60, 5, 60, (6, 4), 1200)
    for o in gb:
        if o: M0 = o.matrix_world.copy(); bake(o, FR, [M0 @ Matrix.Translation((9*math.sin(t_(f)*.016)+1.2*math.sin(t_(f)*.07), 5*math.sin(t_(f)*.021), 0)) for f in FR])
    mt = coloured(); uv = lambda P: np.c_[P[:, 0]/W_+.5, P[:, 1]/H_+.5]; q = mesh_obj('wall', [(-W_, 0, -H_), (W_, 0, -H_), (W_, 0, H_), (-W_, 0, H_)], [(0, 1, 2, 3)], mt, False); uvs(q, uv(np.array([(-W_, -H_), (W_, -H_), (W_, H_), (-W_, H_)], float))); wh = plaster('h-clean', '#FBFAF7', '#F3F1EC')
    rim = principled('h-board', '#F1EFE9', rough=.7); parts = sorted(fm_(MW, 0, MZ), key=lambda p: (p[2] != 'stroke', np.mean(np.array(p[0])[:, 0])))
    parts = sorted([q for p in parts for q in pieces_(*p)], key=lambda p: (len(p[0]) < 60 and np.ptp(np.array(p[0]), axis=0).max() < 6, np.mean(np.array(p[0])[:, 0])))
    for i, (V, Fc, kind) in enumerate(parts):
        V = np.array(V, float); mesh_obj('clean', [(x, -.03, z) for x, z in V], [tuple(k) for k in Fc], wh, False); n = len(V); c = V.mean(0); E = {}
        for k in Fc:
            for a, b in zip(k, list(k[1:])+[k[0]]): E[a, b] = 1
        rimf = [(b, a, a+n, b+n) for a, b in E if (b, a) not in E]; P = [(x-c[0], -.75, z-c[1]) for x, z in V]+[(x-c[0], -.06, z-c[1]) for x, z in V]; o = mesh_obj('board', P, [tuple(k) for k in Fc]+rimf, [mt, rim], False); o.data.polygons.foreach_set('material_index', [0]*len(Fc)+[1]*len(rimf)); uvs(o, uv(np.vstack([V, V]))); M, vis = [], []; t0 = FALL.get(i, 50)
        for f in FR:
            d = max(0., t_(f)-t0); pre = 1.0*math.sin(max(0., t_(f)-t0+5)*1.9)*ramp(t_(f), t0-5, t0-1)*(d == 0); g = (hash1(i, 3)-.5); M.append(Matrix.Translation((c[0]+g*.5*d, -.45*d-.02*d*d, c[1]-.42*d*d)) @ Matrix.Rotation(math.radians(pre+g*7*d), 4, 'Y') @ Matrix.Rotation(math.radians(min(4.6*d, 200)), 4, 'X')); vis.append(d < 24)
        bake(o, FR, M, vis)
    c, l = sims.get('wall'), sims.get('leap'); k_ = lambda a, b: (lambda f: 1-.97*smooth(ramp(t_(round(f)), a, b)))
    BANK = ((YEL, -16, 26, .85, 0.), (YEL, 16, -20, .95, 1.), (BLU, 26, 6, .5, 2.), (WHI, 20, 36, .7, 3.), (GRE, -20, -28, .8, 4.))
    def what(f):
        t = t_(f); r = t_(round(f)); out = [(c, .115+.0032*t if r < 30 else None, Matrix.Translation((x, -4, z-.10*max(t, 0)**1.5)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Scale(k, 4), {0: col}, *thinner(.5*(1-.98*smooth(ramp(r, 3, 25))), .25)) for col, x, z, k, a in BANK]
        out.append((l, .004+.0085*(t-136) if 136 <= r < 160 else None, Matrix.Translation((0, -84, -34)) @ Matrix.Diagonal((1.05, .62, 2.9, 1)), {0: BLU}, .7, .5)); out.append((l, .004+.0085*(t-139) if 139 <= r < 160 else None, Matrix.Translation((3, -92, -30)) @ Matrix.Rotation(2., 4, 'Z') @ Matrix.Diagonal((.95, .8, 2.7, 1)), {0: BLU}, .7, .5)); return out
    du = Dust(cam, s_, what, body=2.6, near=lambda f: 26.)
    cam_ = path_cam([(-3, (12, -52, 12), (6, 0, 8), 9., LENS, 60.), (20, (5, -100, 4), (2, 0, 3), 3., LENS, 60.), (44, (0, -D_, 0), (0, 0, 0), 0., LENS, 60.), (146, (0, -D_*.957, .4), (0, 0, .4), 0., LENS, 60.), (157, (0, -D_*.955, .4), (0, 0, .4), 0., LENS, 60.)])
    Cam(cam, lambda f: cam_(t_(f)), FR); return du, lambda f: dict(bloom=.06, vig=.13, contrast=1.08, sat=1.04, clean=.45+.55*(1-smooth(ramp(t_(f), 22, 33))))
