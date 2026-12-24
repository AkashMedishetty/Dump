"""408-576: the lights are out. The number is a dot on the floor of the entrance hall, seen from above; the ways that all the dots went today light up, and they are the mark. Then the morning comes in through the roof, the lens sinks to the height of a knee, and somebody rolls in who does not know the way."""
from ten.follow.hall import *
from ten.follow import d01_lost as D1
from remember.floor import path, W, RD, DOT
A = START['d05_mark']; BOUNCES = (4, 2); MW = 585.; K = MW/840.; C0 = np.array([20., 60.]); DAWN = (128, 160)                       # the mark: width, middle on the floor
P_ = lambda p: np.array([p[0]*K, p[1]*K])+C0
E_T = {'h-stem': (6, 18), 'P': (8, 32), 'h-arch': (14, 30), 'E-top': (12, 24), 'E-bowl': (10, 34)}; D_T = {'P': 30, 'h': 36, 'E': -9}
NIGHT_ = 4.6e6; off = lambda t: 1-smooth(ramp(t, 127, 146)); day = lambda t: smooth(ramp(t, *DAWN))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); s, fill = hall(FR); [bake_vis(o, FR, [T_(f) > 127 for f in FR]) for o in bpy.data.objects if o.name.split('.')[0] in ('col', 'band')]; e_s, e_f = s.data.energy, fill.data.energy; k = lambda f: day(T_(f)); bake_value(s.data, 'energy', FR, [e_s*k(f)+.0 for f in FR]); bake_value(fill.data, 'energy', FR, [e_f*k(f)+1. for f in FR]); nt = bpy.context.scene.world.node_tree
    for b in [n for n in nt.nodes if n.type == 'BACKGROUND']: v = b.inputs[1].default_value; bake_value(nt, b.inputs[1].path_from_id('default_value'), FR, [v*(k(f)*.94+.06) for f in FR]) if False else None
    bs = [n for n in nt.nodes if n.type == 'BACKGROUND']; act = None
    from remember.rig import _bag, curve
    act = _bag(nt); [curve(act, nt, b.inputs[1].path_from_id('default_value'), 0, FR, [v*mix(.02, 1., k(f)) for f in FR]) for b, v in [(b, b.inputs[1].default_value) for b in bs]]
    nl = area('night', (0, 100, 735), (0, 100, 0), 1500, 1., '#1D4DFF', 1500); nl.visible_glossy = False; bake_value(nl.data, 'energy', FR, [1.+NIGHT_*ramp(T_(f), 2, 26)*(1-k(f)) for f in FR]); col = [n for n in bs if not n.inputs[0].links]
    ln = bpy.data.materials.new('light-way'); ln.use_nodes = True; n2 = ln.node_tree; n2.nodes.clear(); N, K_ = n2.nodes.new, n2.links.new; em, tr, mx, ou = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); em.inputs[0].default_value = (*lin('#F4F8FF'), 1); em.inputs[1].default_value = 1.7; K_(tr.outputs[0], mx.inputs[1]); K_(em.outputs[0], mx.inputs[2]); K_(mx.outputs[0], ou.inputs[0]); bake_value(n2, mx.inputs[0].path_from_id('default_value'), FR, [off(T_(f)) for f in FR]); h = W/2*K
    for id_, (a, e) in E_T.items():
        u, q, t, n = path(id_, 4.); q = np.array([P_(p) for p in np.vstack([q[0]-t[0]*W/2, q, q[-1]+t[-1]*W/2])]); L_ = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); o = Line('S'+id_, np.c_[q, np.full(len(q), .15)], h, ln, FR, lambda f, a=a, e=e, L_=L_: L_*smooth(ramp(T_(f), a, e)) if T_(f) > a else .01, lambda f: 0., .004, 8, 5.).o; o.visible_shadow = o.visible_diffuse = False
    V, Fm, _ = flat_mark(MW, 0, 0)[0]
    glowb = area('way', (C0[0], C0[1], 2.), (C0[0], C0[1], 300), MW*.8, 1., '#3F7BFF', 240.); glowb.visible_glossy = False; bake_value(glowb.data, 'energy', FR, [1.+4.e4*off(T_(f))*ramp(T_(f), 10, 34) for f in FR])
    blue = light_mat('light-num', BLUE_, 1.35, .5, FR, lambda f: 1-smooth(ramp(T_(f), 20, 34))); wh_ = light_mat('light-dot', '#F4F8FF', 1.7, .0, FR, lambda f: off(T_(f))*ramp(T_(f), 18, 30)); global WHERE; WHERE = {}
    for i_, c in DOT.items():
        x, y = P_(c); d = Dot(FR, r=RD*K, mat=wh_, lamp=False, name='m'+i_); d.bake(FR, lambda f, x=x, y=y, i_=i_: dict(p=(x, y, .2), r=max(.001, back(ramp(T_(f), D_T[i_]-3, D_T[i_]+4), 2.4)))); WHERE[i_] = (d.root, (0, 0, 0))
        if i_ == 'E': b = Dot(FR, r=RD*K, mat=blue, lamp=False, name='num'); b.bake(FR, lambda f, x=x, y=y: dict(p=(x, y, .5)), [T_(f) < 35 for f in FR])
    e = P_(DOT['E']); num = emission('o-num', '#FFFFFF', 1.6); t = text('14', RD*K*.89/TYPE_K, num, (e[0], e[1], 1.2), (0, 0, 0), 'AnekLatin-ExpandedExtraBold', 0.); t.data.align_y = 'CENTER'; bake(t, FR, [Matrix.Translation((e[0], e[1], 1.2)) @ Matrix.Scale(max(.001, 1-in2(ramp(T_(f), 5, 12))), 4) for f in FR], [T_(f) < 12 for f in FR]); t.visible_diffuse = False
    if T_(max(FR)) > 140: c = Case(); c.bake(FR, lambda f: D1.case(T_(f)-168), [T_(f) > 140 for f in FR])
    r = RD*K; z0 = r/.115*35/18*.5; top = path_cam([(-3, (e[0], e[1], z0*.94), (e[0], e[1], 0), 0., 35, 8.), (0, (e[0], e[1], z0), (e[0], e[1], 0), 0., 35, 8.), (8, (e[0]*.9, e[1], z0*1.45), (e[0]*.9, e[1], 0), 3., 33, 8.), (26, (C0[0]+16, C0[1]-6, 620), (C0[0]+16, C0[1]-6, 0), -3., 21, 11.), (40, (C0[0], C0[1]-14, 738), (C0[0], C0[1]-14, 0), 0., 18.2, 11.), (122, (C0[0], C0[1]-14, 706), (C0[0], C0[1]-14, 0), 0., 18.2, 11.), (171, (C0[0], C0[1]-14, 690), (C0[0], C0[1]-14, 0), 0., 18.2, 11.)])
    def fn(f):
        t = T_(f); k_ = top(t); u = smooth(ramp(t, 127, 165)); q = D1.lens(t-168)
        if u <= 0: k_['up'] = (0, 1, 0); return k_
        a, b = np.array(k_['loc']), np.array(q['loc']); l = a*(1-u)+b*u; l[1] -= 260*math.sin(math.pi*u)*(1-u*.5); w = smooth(ramp(t, 127, 161)); at = np.array(k_['at'])*(1-w)+np.array(q['at'])*w; at[1] += 180*math.sin(math.pi*w); d = Vector(at-l).normalized(); up_ = Vector((0, 1, 0)).lerp(Vector((0, 0, 1)), smooth(ramp(t, 126, 156))); up_ = (up_-d*up_.dot(d)).normalized(); fo = float(np.linalg.norm(np.array(q['focus'])-np.array(q['loc']))); return dict(loc=tuple(l), at=tuple(at), up=tuple(up_), roll=q['roll']*u, lens=mix(18.2, q['lens'], u), fstop=mix(11., q['fstop'], u), focus=mix(float(np.linalg.norm(at-l)), fo, u))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=mix(.16, .09, day(T_(f))), thr=mix(1., 1.15, day(T_(f))), vig=.13, contrast=1.09, sat=1.03, ink=mix(.03, .045, day(T_(f))))
