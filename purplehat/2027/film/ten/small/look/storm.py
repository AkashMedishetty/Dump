"""Action, until the lightning shows what is behind the ship."""
from real import *
from sea import ocean, tile, ss
def build(t=0.):
    g = np.random.default_rng(5); cam = begin(22); cam.data.clip_start = .05; cam.data.clip_end = 9000; HD = 'approaching_storm'; _, _, w0 = sun_in(HD, '4k', 0.); ROT = w0[1]-62.; lv = level(HD); hdri(HD, '4k', ROT, .055/lv); nt = bpy.context.scene.world.node_tree; bg = nt.nodes['Background']; e = bg.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.; nt.links.new(e, mx.inputs[6]); mx.inputs[7].default_value = (*lin('#7FB4C4'), 1); mn = nt.nodes.new('ShaderNodeMix'); mn.data_type = 'RGBA'; mn.blend_type = 'DARKEN'; mn.inputs['Factor'].default_value = 1.; mn.inputs[7].default_value = (lv*3.2, lv*3.2, lv*3.2, 1); nt.links.new(mx.outputs[2], mn.inputs[6]); nt.links.new(mn.outputs[2], bg.inputs[0])
    AIR = '#1C2E38'; D = 330.; LN = 150.; Z, DX, DY = ocean(1024, LN, 24., 1.9, 6.+t, 9, 1.35); SX, SY = -15., 128.; QX, QY = 20., 300.
    def shape(x, y): sw = 6.5*np.sin((y*.93+x*.25)*2*math.pi/118.+1.715)+4.2*np.sin((y*.55-x*.60)*2*math.pi/83.+1.843); hz = tile(Z, x, y, LN); hz2 = tile(Z, x*4.1+7, y*4.1+3, LN); r = np.hypot((x-QX)/92., (y-QY)/118.); ring = 15.*np.exp(-((r-1.06)/.16)**2)*(1+.35*np.sin(np.arctan2(y-QY, x-QX)*9)); return sw+2.7*hz+.42*hz2+ring, hz, r
    m = haze(water('storm', '#02090C', '#0B4550', '#2E9FA6', .05, scale=2.6), AIR, D, 25., .95)
    def patch(name, xs, ys):
        X, Y = np.meshgrid(xs, ys, indexing='ij'); H, hz, r = shape(X, Y); U, V_ = 2.3*tile(DX, X, Y, LN), 2.3*tile(DY, X, Y, LN); n, k = X.shape; q = np.arange(n*k).reshape(n, k); Q = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); o = np_mesh(name, np.stack([X-U, Y-V_, H], -1).reshape(-1, 3), Q, m, smooth=True); gx, gy = np.gradient(X-U, axis=0)/np.gradient(X, axis=0), np.gradient(Y-V_, axis=1)/np.gradient(Y, axis=1); foam = np.clip((.60-gx*gy)*1.9, 0, 1)+np.exp(-((r-1.02)/.13)**2)*1.2+.55*np.exp(-(np.hypot((X-SX)/15., (Y-SY)/21.)-1)**2/.10)
        for nm, a in (('foam', np.clip(foam, 0, 1.25)), ('crest', np.clip(hz*.33+.45, 0, 1))): at = o.data.attributes.new(nm, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.float32(a).ravel())
    patch('near', np.linspace(-62, 62, 1150), np.linspace(1.5, 105, 1150)); patch('mid', np.linspace(-330, 330, 900), np.linspace(105, 560, 760)); patch('far', np.linspace(-1800, 1800, 300), np.linspace(560, 3200, 220))
    for i, (s, loc, rot, w) in {'dutch_ship_large_01': (1.5, (SX, SY, float(shape(np.array([SX]), np.array([SY]))[0][0])-2.2), (-9, 13, 118), 0), 'rubber_duck_toy': (840., (QX, QY, -30.), (9, 4, -9), 1)}.items():
        r = empty(i, loc); r.rotation_euler = tuple(math.radians(a) for a in rot); r.scale = (s,)*3
        for o in model(i).values(): o.modifiers.clear(); link(o, r); o.location = (0, 0, 0); [haze(q, AIR, D*(1. if w else 1.6), 25., .93) for q in o.data.materials if q]
    # rain, slanted, close to the lens
    n = 5200; P = np.stack([g.uniform(-13, 13, n), 1.2+24*g.random(n)**1.3, g.uniform(-6, 24, n)], 1); L = g.uniform(.35, 1.0, n); w = .0016+.0010*P[:, 1]*.35; d = np.array([.30, .10, -1.]); d /= np.linalg.norm(d); a = P; b = P+d*L[:, None]; o = np.array([1., 0, 0]); V = np.stack([a-o*w[:, None], a+o*w[:, None], b+o*w[:, None], b-o*w[:, None]], 1).reshape(-1, 3); rn = np_mesh('rain', V, np.arange(n*4).reshape(-1, 4), emission('rain', '#BFE0EA', .30)); rn.visible_diffuse = rn.visible_glossy = rn.visible_shadow = False
    fl = sun('flash', Vector((.70, .52, -.46)), 4.6, '#E2F0FF', 3.); rm = sun('rim', Vector((-.80, -.30, -.42)), 4.2, '#A9D4FF', 5.); [setattr(q.data, 'specular_factor', .18) for q in (fl, rm)]
    zc = float(shape(np.array([0.]), np.array([3.]))[0][0]); look(cam, (0, 0, zc+3.4), (.5, 100., zc+27.), 5, 22, 8., (SX, SY, 8.)); bolt = []; p = np.array([-72., 330., 250.]); q_ = np.array([-20., 330., 0.])
    def fork(a, b, d, w):
        P = [a, b]
        for k in range(6): P = [x for i in range(len(P)-1) for x in (P[i], (P[i]+P[i+1])/2+g.normal(0, .10, 3)*np.linalg.norm(P[i+1]-P[i])*np.array([1, .2, .5]))]+[P[-1]]
        tube('bolt', [tuple(x) for x in P], w, emission('bolt', '#DDF0FF', 60.), 6)
        if d: [fork(P[i], P[i]+np.array([g.choice([-1, 1])*g.uniform(18, 46), 0, -g.uniform(26, 62)]), d-1, w*.5) for i in g.choice(np.arange(8, len(P)-8), 3)]
    fork(p, q_, 1, .42); return cam, dict(ev=.35, bloom=.14, thr=.9, vig=.26, contrast=1.16, sat=1.10, lilac=.6, deep=3., halo=.04, grain_amt=.022)
