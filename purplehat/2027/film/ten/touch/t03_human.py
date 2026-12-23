"""168-252: a wall of white rods. It holds out a hand. A real one comes from the lens and meets it, palm to palm, and the touch runs out through all of them."""
from ten.touch.things import *
from ten.touch.hand import turned as turned_hand
from mathutils.bvhtree import BVHTree
A = START['t03_human']; BOUNCES = (4, 2); MEET = 28; PI_, RP = .68, .295; C0 = (0., 1.5); EXT = 6.; BEATS = (28, 42, 56)
P_ = dict(OPEN, I=(15, 7, 3, 8), M=(17, 7, 3, 0), R=(14, 8, 4, -6), P=(11, 9, 4, -13), T=(-20, 8, 0, -6), W=(34, 0))
def relief(C):
    """How far the palm of the real hand stands from the plane it leans on, for every rod: 0 at the pads, more in the hollows, None beside the hand."""
    P, W, F, *_ = base(2); V = skinned(P, W, P_); keep = P[:, 1] > -5.2; F = F[keep[F].all(1)]; z0 = V[keep, 2].min(); tr = BVHTree.FromPolygons(V.tolist(), F.tolist()); out = np.full(len(C), np.nan)
    for i, (x, y) in enumerate(C):
        c = tr.ray_cast(Vector((x, y, -40)), Vector((0, 0, 1)))
        if c[0] is not None: out[i] = min(c[0].z-z0, 3.4)
    return out, z0
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = daylight(az=212, el=30, power=4.6, hex_='#FFE8CC', sky=.46, angle=.5); gobo(s_, (4, 0, 4), 110, (2, 3), (34., 34.), 1.8, 30, 7, 22, (0, 4), 400)
    nx, nz = 138, 128; X, Z = np.meshgrid((np.arange(nx)-nx/2+.5+24)*PI_, (np.arange(nz)-nz/2+.5)*PI_*.866); X[1::2] += PI_/2; C = np.stack([X.ravel(), Z.ravel()], 1); n = len(C); rel, z0 = relief(C); ins = ~np.isnan(rel); rel = np.nan_to_num(rel); g = np.random.default_rng(1); wv = g.uniform(-.05, .05, n); r = np.hypot(C[:, 0]-C0[0], C[:, 1]-C0[1]); late = 5.*np.clip((C[:, 1]+7)/20, 0, 1)
    push = lambda t: 1.1*back(ramp(t, MEET-1, MEET+6), 1.2)*(1-smooth(ramp(t, 60, 68)))
    def high(t):
        e = np.array([back(q, 1.5) for q in np.clip((t-2-late)/11., 0, 1)]) if t < 20 else 1.; h = np.where(ins, np.maximum(EXT*e+rel*np.minimum(e, 1)*(2*smooth(ramp(t, MEET-5, MEET+1))-1)-push(t), 0), 0.); d = r*0
        for b in BEATS:
            if t > b: w = (t-b)*2.5; a = 2.6 if b == MEET else 1.5; d = d+a*np.exp(-((r-w)/2.4)**2)*math.exp(-(t-b)/16.)-.6*np.exp(-((r-w+4.5)/2.4)**2)*math.exp(-(t-b)/10.)
        return np.where(ins, h, np.maximum(d, -.8)*np.clip((r-5)/5, 0, 1)+.35*np.sin(C[:, 0]*.16+t*.11)*np.sin(C[:, 1]*.13-t*.08))+wv
    k = 10; a = 2*math.pi*np.arange(k)/k; ring = np.stack([np.cos(a), np.sin(a)], 1); S = np.concatenate([np.c_[ring*RP, np.full(k, -9.)], np.c_[ring*RP, np.full(k, -.05)], np.c_[ring*(RP-.05), np.zeros(k)]]); m = 3*k; j = np.arange(k); q = (j+1) % k; side = np.concatenate([np.stack([j, q, k+q, k+j], 1), np.stack([k+j, k+q, 2*k+q, 2*k+j], 1)]); bs = np.repeat(np.c_[C, np.zeros(n)], m, 0)+np.tile(S, (n, 1)); up = np.arange(n).repeat(m)
    def V(t): h = high(t)[up]; return np.stack([bs[:, 0], -(bs[:, 2]+h), bs[:, 1]], 1)
    I = (side[None]+m*np.arange(n)[:, None, None]).reshape(-1, 4); tops = np.arange(2*k, 3*k)[None]+m*np.arange(n)[:, None]; me = bpy.data.meshes.new('rods'); me.from_pydata(V(T_(FR[0])).tolist(), [], I.tolist()+tops.tolist()); me.update(); me.polygons.foreach_set('use_smooth', np.r_[np.ones(len(I), bool), np.zeros(n, bool)]); me.polygons.foreach_set('material_index', np.r_[np.zeros(len(I), int), np.ones(n, int)])
    for top in (0, 1):
        mt, kk = fresh('t-rod%d' % top, '#F6F8FC', rough=.42, spec=.4); b, N, K_, M, rng, noise, mix_, *_ = kk; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeNewGeometry').outputs['Position'], sp.inputs[0]); dx, dz = M('SUBTRACT', sp.outputs[0], C0[0]), M('SUBTRACT', sp.outputs[2], C0[1]); rr = M('SQRT', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dz, dz))); tot = 0.
        for i, bt in enumerate(BEATS):
            v, u = N('ShaderNodeValue'), N('ShaderNodeValue'); q_ = M('DIVIDE', M('SUBTRACT', rr, v.outputs[0]), 3.4); e = M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MULTIPLY', q_, q_), -1.)), u.outputs[0]); tot = M('ADD', tot, e); bake_value(mt.node_tree, v.outputs[0].path_from_id('default_value'), FR, [max(T_(f)-bt, 0)*2.5 for f in FR]); bake_value(mt.node_tree, u.outputs[0].path_from_id('default_value'), FR, [(1.25 if i == 0 else .9)*math.exp(-max(T_(f)-bt, 0)/20.)*(T_(f) >= bt) for f in FR])
        tot = M('MINIMUM', tot, 1.); deep = rng(sp.outputs[1], .6, 3.5, 0, 1, True) if not top else None; col = mix_(tot, '#F6F8FC', '#1F5BF5'); K_(mix_(deep, col, '#2A62E8') if deep else col, b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*lin('#2E6BFF'), 1); K_(M('MULTIPLY', tot, .95 if top else .5), b.inputs['Emission Strength']); me.materials.append(mt)
    o = link(bpy.data.objects.new('rods', me)); shape_anim(o, FR, [V(T_(f)) for f in FR]); mesh_obj('plate', [(-200, 2.2, -200), (200, 2.2, -200), (200, 2.2, 200), (-200, 2.2, 200)], [(0, 1, 2, 3)], coat('t-back', '#1F5BEA', .5, .05), False)
    ex = (nx/2+24)*PI_+.1; mesh_obj('beside', [(ex, -.02, -200), (400, -.02, -200), (400, -.02, 200), (ex, -.02, 200)], [(0, 1, 2, 3)], coat('t-panel', '#F4F6FA', .5, .1), False)
    R0 = turned_hand(0, 90, 0)
    def where(f):
        t = T_(f); u = 1-out3(ramp(t, 9, MEET)); u = u if t < MEET else 0; o_ = in2(ramp(t, 60, 82)); gap = 23*u; y = -(EXT-push(t))-gap+z0*1.-.05; return Matrix.Translation((3*u-4*o_, y-34*o_, -13*u+3*o_)) @ Matrix.Rotation(math.radians(-22*u+0*o_), 4, 'X') @ Matrix.Rotation(math.radians(10*u-12*o_), 4, 'Z') @ R0
    if FR[-1]-A > 7: Hand(FR, lambda f: blend(blend(REST, P_, smooth(ramp(T_(f), 10, 25))), HOVER, .7*smooth(ramp(T_(f), 61, 74))), where, 3, vis=lambda f: T_(f) > 8, sleeve=44.)
    global WHERE; WHERE = dict(palm=(o, (0, -8, 2)))
    pc = path_cam([(-3, (2., -13., 5.), (1., 0, 3.), -10., 36, 8.), (3, (-2., -22., 5.), (.5, -1., 3.), -7., 35, 8.), (15, (-27., -27., 6.), (0., -5., 1.6), -3., 34, 7.), (28, (-33., -24., 5.), (-.6, -8.4, .8), 0., 35, 7.), (40, (-31., -29., 6.), (-.4, -7.6, .6), 1., 34, 7.), (56, (-10., -46., 9.), (.2, -4., -1.2), 2., 35, 7.), (70, (4., -50., 5.), (.2, -3., -1.2), 0., 36, 7.), (87, (5., -46., 3.), (.2, -3., 0.), -2., 38, 7.)])
    def fn(f): t = T_(f); k_ = pc(t); u = smooth(ramp(t, 2, 14)); k_['focus'] = (0-.5*u, -7.5*u, 2.); return k_
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12, thr=1.1, vig=.13, contrast=1.10, sat=1.03)
