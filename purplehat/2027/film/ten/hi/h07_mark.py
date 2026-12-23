"""520-676: all the paper folds itself together in one rush: the mark, standing in its own card, white strokes and blue dots, with the sun through it. Then it lies down, slides into the phone, and the shadow of a finger comes back: the first frame."""
from ten.hi.things import *
from ten.hi import h01_hi, h06_calm
A = START['h07_mark']; BOUNCES = (4, 2); MY, MW, HIT = 32., 18.6, 13; DOWN, IN_ = 126, 134
def spk(f): t = f-A; return out3(ramp(t, 4, 13))*(1-smooth(ramp(t, 129, 142)))          # the rush pushes the spectacles aside
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(33); h01_hi.light(); cloth(); phone_(FR, (('s3', -99), ('s0', A+143)), h01_hi.press); early = FR[0]-A < 20
    chai_(FR, flag=(lambda f: Matrix() if T_(f) < 3 else None) if early else None); sp = spectacles(); put_(sp, FR, lambda f: Matrix.Translation((mix(SPEC[0], 27., spk(f)), mix(SPEC[1], 50., spk(f)), 1.2*math.sin(math.pi*spk(f)))) @ Matrix.Rotation(math.radians(8+24*spk(f)), 4, 'Z')); bs = biscuits(); put_(bs, FR, lambda f: Matrix.Translation((mix(BISC[0], -21., spk(f)), mix(BISC[1], 24., spk(f)), 0))); marigold(); finger(FR, h01_hi.tip) if FR[-1]-A > 128 else None
    if early:
        O = everything(FR); g = np.random.default_rng(7); O = [o for o in O if o.parent is None]
        for i, o in enumerate(O):
            M = o.matrix_basis.copy(); n = [Vector(c) for c in o.bound_box] if o.type == 'MESH' else [Vector()]; c = M @ (sum(n, Vector())/len(n)); tg = Vector((g.uniform(-MW/2, MW/2), MY+g.uniform(-.5, .5), g.uniform(1.5, 7.5))); far = (c-tg).length; t0 = 1.+4.5*far/70+g.uniform(0, 1.2); ax = Vector(g.normal(0, 1, 3)).normalized(); hi = g.uniform(4, 13); tw = g.uniform(1.2, 2.6); R, V = [], []
            for f in FR: u = ramp(T_(f), t0, t0+7.5); e = u**1.8; p = c.lerp(tg, e)+Vector((0, 0, hi*math.sin(math.pi*e))); R.append(Matrix.Translation(p) @ Matrix.Rotation(tw*math.pi*e, 4, ax) @ Matrix.Scale(max(.08, 1-.95*e), 4) @ Matrix.Translation(-c) @ M); V.append(u < 1)
            bake(o, FR, R, V); HID.append((o, FR, V))
        for l in [x for x in bpy.data.objects if x.type == 'LIGHT' and x.data.type == 'SPOT']: l.hide_render = True
    # the card and the mark that stands in it
    root = empty('pop'); w = sheetm('h-mark', '#FFFFFF', .55, .16); b = sheetm('h-dot', '#1C55EE', .38, .06); hinge_ = empty('stand', (0, 0, .16), root); k = MW/LOGO['w']
    for V, F_, kind in flat_mark(MW, 0, 0):
        V = np.array(V); y0 = V[:, 1].min(); o = mesh_obj('m', [(x, y, 0) for x, y in V], [tuple(q) for q in F_], w if kind == 'stroke' else b, False, hinge_); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = 1.15; md.offset = 0; o['k'] = 1
    ys = [v.co.y for o in hinge_.children for v in o.data.vertices]; y0 = min(ys)
    for o in hinge_.children: o.location = (0, -y0+.25, 0)
    for s in (-1, 1): c = leaf('card', rect(-MW/2-1.6, MW/2+1.6, 0, 11. if s > 0 else 6.), (), .10, white(), root); c.location = (0, 0, .07); c.rotation_euler = (math.radians(3. if s < 0 else 1.5), 0, 0 if s > 0 else math.pi)
    st = lambda t: back(ramp(t, 7, HIT+1), 1.7)+(.02*math.exp(-(t-HIT-1)/4.)*math.sin((t-HIT-1)*1.3) if t > HIT+1 else 0) if t < 60 else 1-in2(ramp(t, DOWN-7, DOWN+1))
    put_(hinge_, FR, lambda f: Matrix.Translation((0, 0, .75*(1-0*st(T_(f))))) @ Matrix.Rotation(math.radians(90*st(T_(f))), 4, 'X'))
    def go(f): t = T_(f); u = in2(ramp(t, DOWN+2, IN_+7)); s = 1. if t > 60 else max(.05, smooth(ramp(t, 5, 12))); return None if t < 6 or u >= 1 else Matrix.Translation((0, MY-u*(MY+1.5), .0+.0*u)) @ Matrix.Scale(s*mix(1, .30, smooth(ramp(t, DOWN-1, IN_+3))), 4)
    put_(root, FR, go)
    HID.append((root, FR, [go(f) is not None for f in FR]))
    fr = area('front', (6, -14, 26), (0, MY, 3), 18, 1., '#FFF4E2'); fr.visible_glossy = False; bake_value(fr.data, 'energy', FR, [15000.*smooth(ramp(T_(f), 6, 16))*(1-smooth(ramp(T_(f), 122, 140))) for f in FR]); area('sky', (-20, -30, 60), (0, 0, 0), 50, 9000., '#EAF0FF')
    a = h01_hi.pose(0); b_ = h01_hi.pose(-3); c6 = h06_calm.pose(78); K = lambda k, t: (t, k['loc'], k['at'], k['roll'], k['lens'], k['fstop'], k['focus'])
    pc = path_cam([(-3, *K(h06_calm.pose(75), 0)[1:]), K(c6, 0), (6, (3., -22., 40.), (.4, 25., 3.), 0., 33, 10., (0, 22, 3)), (15, (-3.4, -12.5, 15.), (0, 26., .6), -4., 34, 4.5, (0, MY, 3)), (30, (-2.9, -11., 11.8), (0, 26.6, -.4), -2., 34, 4.5, (0, MY, 3)), (76, (1.6, -11.4, 12.6), (0, 26.8, -.8), 0., 34, 4.5, (0, MY, 3)), (122, (6.4, -11., 12.2), (.5, 26.8, -.8), 1.5, 34, 4.5, (0, MY, 3)), (137, (3.4, -13., 13.), (.3, 4., .9), 2., 36, 11., (.3, 6, 1.)), (150, *K(a, 0)[1:]), (159, *K(a, 0)[1:])])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.07, vig=.14, contrast=1.08, sat=1.03)
