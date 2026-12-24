"""0-150: one clay lamp, close enough to count the fibres of its wick. Its flame leans over and lights the next; that one lights two; the lens flies backwards, just ahead of the wave, over a floor of hundreds. 520-540: far off in the dark one flame is left, and the lens falls towards it: first frame."""
from ten.diwali.things import *
BOUNCES = (4, 2); R0 = 60.; LEAN = (62, 72, 80)                                        # the hero's lamp turned: its lip looks at the next one; leaning over: from, touch, back
POS = [(0., 0., 60.), (8.7, -2.5, -90.), (17.2, 3.4, -52.), (15.0, -11.2, -150.)]; TON = [-99., 72., 82., 84.]
def lip(i): x, y, a = POS[i]; return np.array((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ LIP)[:])
def front(r): return 88+62*math.log(max(r, 14.)/14.)/3.82                              # the frame at which the wave is r cm away
def field():
    """The other lamps: on arcs round the first, a hand's breadth apart, as people set them down."""
    P, T, A = [], [], []; g = np.random.default_rng(8); r = 25.
    while r < 900:
        n = int(2*math.pi*r/15.5)
        for j in range(n):
            a = 2*math.pi*(j+.5*(int(r) % 2))/n; x, y = r*math.cos(a)+g.normal(0, .55), r*math.sin(a)+g.normal(0, .55)
            if y > 95 or abs(x) > 42+.40*abs(y)+(y > 0)*20 or min(math.hypot(x-p[0], y-p[1]) for p in POS) < 9.5: continue
            P.append((x, y)); T.append(front(r)+g.uniform(-1., 1.4)); A.append(a+math.pi/2+math.pi+g.normal(0, .35))
        r += 13.5+min(r*.012, 5)
    return np.array(P), np.array(T), np.array(A)
class Fires(Flames):
    def __init__(s, F, eye, T_): super().__init__(F, eye); s.T_ = T_
    def each(s, f):
        for im, px, seed, how, o in s.L:
            h = how(f); o.hide_render = not h
            if h: put_picture(im, FI.flame(px, s.T_(f)/24.+3., seed, **h))
def hall(k=1.):
    """Behind it all: the tall windows of a dark hall, and the blue hour in them."""
    e = dusk('w-dusk', .62*k); fr = coat('w-frame', '#0A1C5C', .5, .02); w = coat('w-wall', '#0C2C94', .6, .05)
    for i in range(-3, 4):
        x = i*150.; mesh_obj('pane', [(x-46, 452, 40), (x+46, 452, 40), (x+46, 452, 520), (x-46, 452, 520)], [(0, 1, 2, 3)], e, False)
        for dx in (-46, -15, 15, 46): rbox('bar', 3.2, 5, 480, .8, fr, loc=(x+dx, 449, 280))
        for z in (40, 160, 280, 400, 520): rbox('bar', 95, 5, 3.2, .8, fr, loc=(x, 449, z))
        rbox('pier', 56, 16, 700, 2, w, loc=(x+75, 450, 300))
    area('dusk', (0, 400, 260), (0, -100, 0), 800, 420000.*k, '#4C86FF', 420); plane('back', -1500, 1500, 0, 1, -900, w)
def build(F):
    FR = list(F); end = FR[len(FR)//2] >= 500; T_ = lambda f: f-540. if f >= 500 else float(f); cam = begin(75); world('#1C4CC8', None, .20); hall(); fl = plane('floor', -1600, 1600, -1600, 460, 0, polished('w-floor', '#0A2684', .08)); gl = Glow(fl, (-420., 420.), (-1000., 110.), 2.)
    P, T, A_ = field(); late = np.maximum(T, 0.); near = np.hypot(P[:, 0], P[:, 1]) < 46; kinds = [link_out_join(fine_diya(s)) for s in (1, 2, 3, 4)]
    for i, (x, y, a) in enumerate(POS): put_kind(kinds[i], x, y, math.radians(a))
    for i in np.nonzero(near)[0]: put_kind(kinds[i % 4], P[i, 0], P[i, 1], A_[i])
    pc = path_cam([(-24, (-46., -330., 70.), (0., 0., 6.), 6., 50, 5.6, tuple(lip(0))), (-8, (-13., -84., 17.), (2.2, -1.6, 3.4), 3., 66, 7., tuple(lip(0))), (0, (-6.6, -29.5, 8.8), (.9, -1.4, 1.15), 0., 74, 7.5, tuple(lip(0)+[0, 0, .3])), (30, (-3.8, -29.0, 8.3), (1.2, -1.5, 1.1), 0., 74, 7.5, tuple(lip(0)+[0, 0, .3])), (58, (.6, -26.5, 7.4), (3.2, -1.7, 1.6), 0., 74, 8., tuple(lip(0)+[0, 0, .3])), (72, (4.6, -30., 7.6), (5.4, -2.2, 2.6), -1., 66, 12., tuple(lip(1))), (84, (9., -48., 13.), (9., -3., 1.), -3., 52, 9., tuple(lip(1))), (100, (8., -106., 26.), (6., -18., 0.), -2., 38, 8., (5, -30, 3)), (126, (2., -300., 46.), (2., -130., 4.), 1.5, 31, 8., (0, -165, 3)), (153, (0., -800., 74.), (0., -560., 14.), 0., 28, 8., (0, -640, 3))]); fn = lambda f: pc(T_(f)); Cam(cam, fn, FR); eye = lambda f: fn(f)['loc']
    level = lamps(FR, T_, P, T if not end else T+1e5, eye, turn=A_, body=False) if not end else np.zeros((len(FR), len(P))); D = diya(); n_ = 0
    for i in np.nonzero(~near)[0]: o = link(bpy.data.objects.new('l', D)); o.matrix_basis = Matrix.Translation((P[i, 0], P[i, 1], 0)) @ Matrix.Rotation(A_[i], 4, 'Z'); curve_(o, 1, FR, level[:, i])
    FL = Fires(FR, eye, T_)
    def hero(f):
        t = T_(f); u = smooth(ramp(t, LEAN[0], LEAN[1]))*(1-smooth(ramp(t, LEAN[1]+1, LEAN[2]))); return dict(h=(.80+.20*smooth(ramp(t, 0, 16)))*(1+.03*FI.wob(0, t/24., 0, w=(1.7, 4.1, 7.)))*(1+.12*u), fat=.135, low=.45, tip=1., sway=.030+.05*u, lean=.80*u+.05*math.sin(t*.13), blue=1.2)
    FL.add('hero', 4.6, tuple(lip(0)+[0, -.02, -.42]), hero, 768, 1., 3000., seed=.8, r=.35)
    for i in (1, 2, 3):
        def how(f, i=i):
            d = T_(f)-TON[i]
            if d < 0 or end: return None
            return dict(h=(.2+.8*back(ramp(d, 0, 7), 1.7))*(1+.03*FI.wob(0, f/24., i, w=(1.7, 4.1, 7.))), fat=.135, low=.45, tip=1., sway=.03+.08*math.exp(-d/3.), power=1+.8*math.exp(-d/2.5), blue=1.2)
        FL.add('f%d' % i, 4.6, tuple(lip(i)+[0, -.02, -.42]), how, 512, 1., 3000., seed=1.7*i, r=.35)
    glo = bpy.data.lights.new('rest', 'POINT'); glo.color = lin(FLAME); glo.shadow_soft_size = 25.; link(bpy.data.objects.new('rest', glo)).location = (6, -10, 26); bake_value(glo, 'energy', FR, [0. if end else 60000.*smooth(ramp(T_(f), 86, 100)) for f in FR]); bpy.data.objects['rest'].visible_glossy = False
    area('skyl', (-26, 16, 26), (1, 0, 1.5), 16, 5200., '#6FA2FF', 20); area('front', (-16, -34, 24), (2, 0, 1), 14, 1500., '#CFE0FF')
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o.visible_glossy = False
    def each(f): FL.each(f); j = FR.index(f); gl.show(P, level[j]*(1+.05*np.sin(f*.9+np.arange(len(P)))), eye(f), .16*smooth(ramp(T_(f), 86, 112)), T_(f)/24.)
    return each, lambda f: dict(bloom=.07, vig=.18, contrast=1.10, sat=1.05, ev=-1.5*(1-smooth(ramp(T_(f), -19, -4))) if T_(f) < 0 else 0.)
def link_out_join(parts):
    """One mesh of several solids, with their attributes."""
    V, F, MI, mats, W_, S_, b = [], [], [], [], [], [], 0
    for o in parts:
        me = o.data; m = me.materials[0]; m in mats or mats.append(m); V.append(np.array([v.co[:] for v in me.vertices])); F += [tuple(i+b for i in p.vertices) for p in me.polygons]; MI += [mats.index(m)]*len(me.polygons); n = len(me.vertices)
        for nm, L_ in (('wet', W_), ('soot', S_)): a = np.zeros(n, np.float32); nm in me.attributes and me.attributes[nm].data.foreach_get('value', a); L_.append(a)
        b += n; bpy.data.objects.remove(o)
    o = mesh_obj('kind', np.vstack(V), F, mats, True); o.data.polygons.foreach_set('material_index', MI)
    for nm, L_ in (('wet', W_), ('soot', S_)): o.data.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate(L_))
    return link_out(o)
def put_kind(me, x, y, a): o = link(bpy.data.objects.new('k', me)); o.matrix_basis = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z')
