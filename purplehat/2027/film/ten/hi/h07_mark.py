"""520-676: all the paper folds itself together in one rush: the mark, standing in its own card, white strokes and blue dots, with the sun through it. Then it lies down, slides into the phone, and the shadow of a finger comes back: the first frame."""
from ten.hi.things import *
from ten.hi import h01_hi, h06_calm
A = START['h07_mark']; BOUNCES = (5, 3); MY, MW, HIT = 21., 19.5, 13; DOWN, IN_ = 126, 134
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(33); h01_hi.light(); cloth(); phone_(FR, (('s3', -99), ('s0', A+143)), h01_hi.press); early = FR[0]-A < 20
    chai_(FR, flag=(lambda f: Matrix() if T_(f) < 3 else None) if early else None); spectacles(); biscuits(); marigold(); finger(FR, h01_hi.tip) if FR[-1]-A > 128 else None
    if early:
        O = everything(FR); g = np.random.default_rng(7); O = [o for o in O if o.parent is None]
        for i, o in enumerate(O):
            M = o.matrix_basis.copy(); n = [Vector(c) for c in o.bound_box] if o.type == 'MESH' else [Vector()]; c = M @ (sum(n, Vector())/len(n)); tg = Vector((g.uniform(-MW/2, MW/2), MY+g.uniform(-.5, .5), g.uniform(1.5, 7.5))); far = (c-tg).length; t0 = 1.+4.5*far/70+g.uniform(0, 1.2); ax = Vector(g.normal(0, 1, 3)).normalized(); hi = g.uniform(4, 13); tw = g.uniform(1.2, 2.6); R, V = [], []
            for f in FR: u = ramp(T_(f), t0, t0+7.5); e = u**1.8; p = c.lerp(tg, e)+Vector((0, 0, hi*math.sin(math.pi*e))); R.append(Matrix.Translation(p) @ Matrix.Rotation(tw*math.pi*e, 4, ax) @ Matrix.Scale(max(.08, 1-.95*e), 4) @ Matrix.Translation(-c) @ M); V.append(u < 1)
            bake(o, FR, R, V)
        for l in [x for x in bpy.data.objects if x.type == 'LIGHT' and x.data.type == 'SPOT']: l.hide_render = True
    # the card and the mark that stands in it
    root = empty('pop'); w = sheetm('h-mark', '#FFFFFF', .50, .16); b = sheetm('h-dot', '#1C55EE', .38, .06); hinge_ = empty('stand', (0, 0, .16), root); k = MW/LOGO['w']
    for V, F_, kind in flat_mark(MW, 0, 0):
        V = np.array(V); y0 = V[:, 1].min(); o = mesh_obj('m', [(x, y, 0) for x, y in V], [tuple(q) for q in F_], w if kind == 'stroke' else b, False, hinge_); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = 1.15; md.offset = 0; o['k'] = 1
    ys = [v.co.y for o in hinge_.children for v in o.data.vertices]; y0 = min(ys)
    for o in hinge_.children: o.location = (0, -y0+.25, 0)
    for s in (-1, 1): c = leaf('card', rect(-MW/2-2.2, MW/2+2.2, 0, 5.4), (), .10, white(), root); c.location = (0, 0, .07); c.rotation_euler = (math.radians(3.), 0, 0 if s > 0 else math.pi)
    st = lambda t: back(ramp(t, 7, HIT+1), 1.7)+(.02*math.exp(-(t-HIT-1)/4.)*math.sin((t-HIT-1)*1.3) if t > HIT+1 else 0) if t < 60 else 1-in2(ramp(t, DOWN-7, DOWN+1))
    put_(hinge_, FR, lambda f: Matrix.Translation((0, 0, .75*(1-0*st(T_(f))))) @ Matrix.Rotation(math.radians(90*st(T_(f))), 4, 'X'))
    def go(f): t = T_(f); u = in2(ramp(t, DOWN+2, IN_+7)); s = 1. if t > 60 else max(.05, smooth(ramp(t, 5, 12))); return None if t < 6 or u >= 1 else Matrix.Translation((0, MY-u*(MY+1.5), .0+.0*u)) @ Matrix.Scale(s*mix(1, .30, smooth(ramp(t, DOWN-1, IN_+3))), 4)
    put_(root, FR, go)
    for o in list(hinge_.children)+[c for c in root.children if c.type == 'MESH']: bake_vis(o, FR, [go(f) is not None for f in FR])
    area('sky', (-20, -30, 60), (0, 0, 0), 50, 9000., '#EAF0FF')
    a = h01_hi.pose(0); b_ = h01_hi.pose(-3); c6 = h06_calm.pose(78); K = lambda k, t: (t, k['loc'], k['at'], k['roll'], k['lens'], k['fstop'], k['focus'])
    pc = path_cam([(-3, *K(h06_calm.pose(75), 0)[1:]), K(c6, 0), (6, (3., -22., 40.), (.4, 25., 3.), 0., 33, 10., (0, 22, 3)), (15, (-4.6, -8., 13.), (0, 20., 2.2), -3., 34, 10., (0, MY, 3)), (32, (-3.4, -8.4, 11.6), (0, 20., 1.6), -1.5, 34, 10., (0, MY, 3)), (72, (0., -8.6, 11.2), (0, 20., 1.4), 0., 34, 10., (0, MY, 3)), (120, (2.4, -8.4, 11.4), (0, 20., 1.4), 1., 34, 10., (0, MY, 3)), (136, (3.4, -13., 13.), (.3, 4., .9), 2., 36, 11., (.3, 6, 1.)), (150, *K(a, 0)[1:]), (159, *K(a, 0)[1:])])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.07, vig=.14, contrast=1.08, sat=1.03)
