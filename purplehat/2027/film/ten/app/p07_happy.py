"""414-486: happy. White stairs in the sun, on every step a flat tile of blue glass. A brass ball hops down, a step on every half beat, like a hand down a xylophone; every tile it meets bends into a smile, each one happier than the last."""
from ten.app.things import *
A = START['p07_happy']; BOUNCES = (8, 2); N_ = 12; RISE, RUN = 11.5, 18.; BW_, BD, BT_ = 41., 14., 3.6; BR = 4.4; LAND = lambda i: 4.5+4.5*i          # i = 0 is the uppermost step
STEP = lambda i: (-(i-N_+1)*RUN, -(i-N_+1)*RISE); KEND = lambda i: .003+.043*(i/(N_-1))**1.15
def bend(V, k):
    """Curl a lying thing up at both sides: k is 1/radius. The arc keeps its length."""
    V = np.asarray(V, float).copy()
    if k < 1e-5: return V
    R = 1/k; x, z = V[:, 0].copy(), V[:, 2]; a = x/R; r = R-z; V[:, 0] = r*np.sin(a); V[:, 2] = R-r*np.cos(a); return V
def cut_x(V, F, xs):
    import bmesh
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]
    for x in xs: bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    bm.verts.index_update(); P = np.array([v.co[:] for v in bm.verts]); G = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return P, G
def build(F):
    bpy.context.scene.render.motion_blur_shutter = .18
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = daylight(az=205, el=37, power=4.5, hex_='#FFE4BE', angle=.5); gobo(s_, (0, 60, 40), 300, (3, 4), (66., 66.), 3.2, 40, 14, 40, (4, 0), 0)
    # the stairs: one body, edges eased
    st = white_('a-stairs', '#EFF0F1', .5); pr = [(-400., STEP(N_-1)[1]-RISE)]
    for i in range(N_-1, -8, -1): y, z = STEP(i); pr += [(y-RUN/2, z-RISE), (y-RUN/2, z)]
    pr = np.array(pr[:]+[(pr[-1][0]+900, pr[-1][1])]); V = np.vstack([np.c_[np.full(len(pr), x), pr] for x in (-500, 500)]); m = len(pr); o = mesh_obj('stairs', V, [(i, m+i, m+i+1, i+1) for i in range(m-1)], st, False); b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .7; b_.segments = 4; b_.limit_method = 'ANGLE'
    cl, co, milk = clear(), blue_('a-core', '#1C55EE', .20), principled('a-milk', '#FFFFFF', rough=.35, spec=.4, coat=.3, emit=.10); xs = np.linspace(-BW_/2+.6, BW_/2-.6, 31); q = sq(BW_, BD, 4.4, 8)
    S = cut_x(*slab_part(q, 0, BT_, .7, 6), xs); C = cut_x(*slab_part(inset(q, .85), .26, 1.45, .35, 4), xs); lt = letters3('app', 9.4, milk, 1.5, 2.8, None, .1, loc=(0, .3)); dg = bpy.context.evaluated_depsgraph_get(); lm = bpy.data.meshes.new_from_object(lt.evaluated_get(dg)); lm.transform(Matrix.Translation(lt.location)); bpy.data.objects.remove(lt); L = cut_x(np.array([v.co[:] for v in lm.vertices]), [tuple(p.vertices) for p in lm.polygons], np.linspace(-9, 9, 20))
    kick_ = lambda t, h, d=3.2: math.exp(-(t-h)/d) if t >= h else 0.
    for i in range(-3, N_):
        y, z = STEP(i); h = LAND(i) if i >= 0 else -20.; g = empty('bar'); ks = [KEND(max(i, 0))*(back(ramp(T_(f), h, h+5.), 3.2)+.10*kick_(T_(f), h+5, 4.)*math.sin((T_(f)-h-5)*1.7)) for f in FR]; j = (1 if i % 2 else -1)
        for nm, (V, Fc), mt, sm in (('shell', S, cl, True), ('core', C, co, True), ('let', L, milk, False)):
            o = mesh_obj(nm, bend(V, ks[0]), Fc, mt, sm, g)
            if max(ks)-min(ks) > 1e-5: shape_anim(o, FR, [bend(V, k) for k in ks])
        bake(g, FR, [Matrix.Translation((0, y, z+.04+.5*abs(math.sin((T_(f)-h)*1.1))*kick_(T_(f), h))) @ Matrix.Rotation(math.radians(j*3.*KEND(max(i, 0))/.046*math.sin((T_(f)-h)*.85)*kick_(T_(f), h, 6.)), 4, 'Y') for f in FR])
    ball_ = ball('ball', BR, brass('a-ball', '#E9B65A', .06), (0, 0, 0), 72); M = []
    def bp(t):
        i = math.floor((t-LAND(0))/4.5); u = (t-LAND(0))/4.5-i; i = min(i, N_-1)
        if i >= N_-1: u = 0
        (y0, z0), (y1, z1) = STEP(i), STEP(i+1); s = (1 if i % 2 else -1); x0, x1 = 2.6*s, -2.6*s
        if i+1 >= N_-1: x1 = 0
        if i >= N_-1: x0 = 0; e = t-LAND(N_-1); x0 = 5.*math.sin(e*.36)*math.exp(-e/11.); z = z0+BT_+BR+x0*x0*.02+3.4*abs(math.sin(e*.62))*math.exp(-e/3.); return np.array([x0, y0, z])
        return np.array([mix(x0, x1, u), mix(y0, y1, u), mix(z0, z1, u)+BT_+BR+4*9.5*u*(1-u)])
    P = [bp(T_(f)) for f in FR]
    for f, p in zip(FR, P): M.append(Matrix.Translation(tuple(p)) @ Matrix.Rotation(-p[1]/BR*-1*.9, 4, 'X'))
    bake(ball_, FR, M); global WHERE; WHERE = dict(ball=(ball_, (0, 0, 0)))
    area('strip', (-90, -60, 90), (0, 40, 40), 10, 90000., '#FFFFFF', 200); area('front', (60, -200, 60), (0, 0, 20), 100, 1.0e5, '#DCE6FF').visible_glossy = False
    pc = path_cam([(-4, (5., -46., 40.), (0., 0., 1.), 4., 44, 24.), (6, (-16., -58., 44.), (0., -4., -1.), -6., 40, 24.), (20, (-30., -82., 52.), (0., -2., 0.), -8., 36, 24.), (38, (24., -96., 50.), (0., 4., 0.), 6., 34, 24.), (54, (8., -98., 34.), (0., 12., 2.), 2., 33, 24.), (64, (-3., -94., 30.), (0., 12., 2.), 0., 34, 24.), (75, (0., -84., 28.), (0., 10., 2.), 0., 35, 24.)])
    def fn(f):
        t = T_(f); k = pc(t); u = clamp((t-LAND(0))/(LAND(N_-1)-LAND(0)))*(N_-1); y, z = STEP(u); o = np.array([0, y, z]); k['loc'] = tuple(np.array(k['loc'])+o); k['at'] = tuple(np.array(k['at'])+o); k['focus'] = tuple(np.array([0, -RUN*.45, 1.])+o); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.03)
