"""The people on the frozen street, each with what they are doing at that very second."""
from ten.small.rider import *
def stand(at, turn): r = empty('spot', at); r.rotation_euler = (0, 0, math.radians(turn)); return r
def floor_(a): return min(boneat(a, 'Bip01 %s Toe0' % s).to_translation().z for s in 'LR')-.025
def hold(a, side, p, pole, d): reach(a, 'Bip01 %s UpperArm' % side, 'Bip01 %s Forearm' % side, 'Bip01 %s Hand' % side, p, pole); aim_bone(a, 'Bip01 %s Hand' % side, 'Bip01 %s Finger2' % side, d)
def builder(at, turn):
    """On one knee, cutting a steel beam; the sparks stand in the air."""
    r = stand(at, turn)
    def fn(a):
        g = floor_(a); [bend(a, b, (1, 0, 0), d) for b, d in (('Bip01 Spine', 8), ('Bip01 Spine1', 8), ('Bip01 Neck', 8), ('Bip01 Head', 14))]; hold(a, 'R', (-.075, -.40, g+.655), (-.9, .3, -.3), (.1, -.9, -.25)); hold(a, 'L', (.150, -.56, g+.640), (.9, .3, -.2), (-.75, -.55, -.2))
    o = person('Construction_Male_08', 'm_crouch_idle', 10, key='-grind', fn=fn); o.parent = r; ye = principled('ye', '#F2B400', rough=.35, coat=.4); bk = principled('bk', '#131417', rough=.5); me = principled('me', '#8C9198', rough=.25, metal=1.); rail = principled('rail', '#5B3A2A', rough=.62, metal=.55, bump=(60, .5, .002))
    tube('gb', [(-.075, -.34, .64), (-.045, -.50, .60)], .034, bk, 20, 5, r); tube('gy', [(-.050, -.47, .608), (-.020, -.62, .570)], .036, ye, 20, 5, r); rbox('gh', .062, .085, .062, .014, me, 4, (-.012, -.665, .555), r); d = cyl('disc', .0625, .0028, principled('disc', '#2A2724', rough=.7), (.032, -.665, .532), 40, parent=r); d.rotation_euler = (0, math.pi/2, 0); a = np.linspace(.2, math.pi-.2, 14); tube('guard', [(.032, -.665-.067*math.cos(x), .532+.067*math.sin(x)) for x in a], .007, me, 8, 2, r); tube('gs', [(.0, -.60, .600), (.150, -.585, .625)], .015, bk, 14, 4, r)
    for z, h, w in ((.462, .012, .12), (.38, .150, .010), (.300, .012, .12)): rbox('beam', 1.7, w, h, .002, rail, 2, (.25, -.70, z-.006), r)
    for x in (-.42, .92): [tube('leg', [(x, -.70+s*.02, .29), (x+.02*s, -.70+s*.26, .0)], .016, bk, 10, 3, r) for s in (-1, 1)]; tube('bar', [(x, -.80, .288), (x, -.60, .288)], .016, bk, 10, 3, r)
    [setattr(q, 'parent', r) for q in sparks((.032, -.725, .478), (-.62, -.78, .36), 1700, 4, (.25, 2.9), .17, 30.)]; l = area('glow', (.03, -.80, .52), (.0, -.3, .9), .05, 9., '#FFB060'); l.parent = r; return r
def cone(at, tip=0.):
    r = empty('cone', at); r.rotation_euler = (tip, 0, .4); o = principled('orange', '#F04A10', rough=.45, coat=.3); w = principled('whitec', '#E8EAEC', rough=.4, coat=.3); cyl('c', .135, .58, o, (0, 0, .33), 40, .022, r); cyl('b1', .1105, .10, w, (0, 0, .335), 40, .0905, r); cyl('b2', .0795, .07, w, (0, 0, .485), 40, .0655, r); rbox('base', .36, .36, .035, .012, o, 3, (0, 0, .018), r); return r
def late(at, turn, up=.10):
    """Late for work: running, the coffee leaves the cup, the papers leave the folder."""
    r = stand((at[0], at[1], up), turn); w = ('Business_Female_01', 'f_run_fast_01', 9)
    def fn(a): hold(a, 'R', (-.30, -.42, 1.24), (-.8, .5, -.6), (-.2, -.9, .3)); hold(a, 'L', (.33, .16, .98), (.8, .8, .0), (.1, .4, -.9))
    o = person(*w, key='-late', fn=fn); o.parent = r; bpy.context.view_layer.update(); z = freeze(*w, '-late')['P'][0]; h = Vector(z['Bip01 R Hand'])-Vector((0, 0, o['lo'])); l = Vector(z['Bip01 L Hand'])-Vector((0, 0, o['lo'])); c = empty('cup', tuple(h+Vector((-.035, -.085, .030))), r); c.rotation_euler = (math.radians(38), math.radians(-14), 0); wh = principled('cupw', '#ECE9E2', rough=.55); cyl('cup', .030, .112, wh, (0, 0, 0), 36, .042, c); cyl('sleeve', .0345, .050, principled('sleeve', '#8A5A35', rough=.8), (0, 0, .0), 36, .0398, c); q = cyl('lip', .0432, .006, wh, (0, 0, .056), 36, .0432, c)
    k = 'coffee'
    if not os.path.exists(CACHE+'liq-coffee.npz'):
        g = np.random.default_rng(5); Q, W = [], []
        for s, (n, dx, dz, a1) in enumerate(((52000, 0., 2.35, .36), (30000, .5, 2.0, .30), (24000, -.45, 2.75, .33))): a = a1*g.random(n)**.9; e = g.normal(size=(n, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; R = (.017*(1-(a/a1)**1.6)+.0045)*(1+.55*np.sin(a*70+s))*g.random(n)**.33; P = np.stack([dx*a+.05*np.sin(a*13+s), 1.55*a+.6*a*a, dz*a-4.905*a*a], 1)+e*R[:, None]; P += curl(P, 9., s)*.030*(a/a1)[:, None]; h_ = .5+.5*vnoise(P, 16., s); m = h_ > .30*(a/a1); Q.append(P[m]); W.append(np.full(m.sum(), .55))
        n = 420; a = .08+.32*g.random(n); X = np.stack([g.normal(0, .5, n)*a, 1.6*a+g.normal(0, .07, n), 2.5*a-4.9*a*a+g.normal(0, .07, n)], 1); X = np.repeat(X, 60, 0); X += g.normal(size=X.shape)*np.repeat(.0016+.0042*g.random(n)**2.5, 60)[:, None]; Q.append(X); W.append(np.full(len(X), .5)); P_ = (np.concatenate(Q), np.concatenate(W))
    else: P_ = None
    co = bpy.data.materials.get('coffee')
    if not co: co = principled('coffee', '#3A1A08', rough=.05, spec=.6, coat=1.); b = next(x for x in co.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Transmission Weight'].default_value = .45; b.inputs['Base Color'].default_value = (*lin('#6B3512'), 1)
    s = liquid(k, P_, .004, .0032, co); s.parent = r; s.location = h+Vector((-.045, -.055, .085))
    f = rbox('folder', .012, .245, .325, .004, principled('folder', '#0D2F86', rough=.5), 2, tuple(l+Vector((.02, .05, -.12))), r); f.rotation_euler = (math.radians(-24), math.radians(12), 0); [setattr(p, 'parent', r) for p in paper(17, ((-.25, .75), (.35, 2.1), (.75, 2.5)), 8)]; return r
def medics(at, turn):
    r = stand(at, turn); o = person('Medical_Male_02', 'm_run_fast_01', 20); o.parent = r; o.location = (0, 0, .08); p = person('Medical_Female_03', 'f_run_neutral', 9); p.parent = r; p.location = (-.95, 1.35, .05); z = freeze('Medical_Male_02', 'm_run_fast_01', 20)['P'][0]; h = Vector(z['Bip01 R Hand'])-Vector((0, 0, o['lo']-.08)); b = empty('bag', tuple(h+Vector((-.03, 0, -.25))), r); b.rotation_euler = (math.radians(16), 0, 0); red = principled('bagr', '#C9141B', rough=.5, coat=.3, bump=(300, .25, .0008)); rf = principled('reflex', '#DDE3EA', rough=.25, metal=.4, emit=.35); rbox('bagb', .19, .42, .30, .035, red, 5, (0, 0, 0), b); [rbox('bst', .194, .424, .022, .004, rf, 2, (0, 0, h_), b) for h_ in (-.09,)]; w = principled('whitec', '#E8EAEC', rough=.4, coat=.3); [rbox('x', .004, a_, c_, .001, w, 2, (s*.097, 0, .035), b) for s in (-1, 1) for a_, c_ in ((.13, .042), (.042, .13))]; tube('bh', [(0, -.09, .145), (0, -.07, .215), (0, .07, .215), (0, .09, .145)], .009, principled('straps', '#0B0C10', rough=.8), 8, 3, b); return r
def cook(at, turn):
    """At the cart, the whole pan in the air."""
    r = stand(at, turn); w = ('Chef_Female_01', 'f_work_table', 20)
    def fn(a): g = floor_(a); bend(a, 'Bip01 Head', (1, 0, 0), -16); hold(a, 'R', (-.36, -.40, g+1.13), (-.9, .3, -.5), (.05, -.95, .1)); hold(a, 'L', (.27, -.33, g+1.05), (.9, .4, -.4), (-.2, -.9, 0))
    o = person(*w, key='-cook', fn=fn); o.parent = r; C = list(model('CoffeeCart_01').values()); c = empty('cart', (.15, -.80, 0), r); c.rotation_euler = (0, 0, math.pi); [link(q, c) for q in C]; p = list(model('brass_pan_01').values())[0]; link(p, r); p.scale = (1.7,)*3; p.location = (-.40, -.90, 1.16); p.rotation_euler = (math.radians(-13), 0, 0); g = np.random.default_rng(6); M = [principled('food%d' % i, h, rough=.32, coat=.6) for i, h in enumerate(('#D8251C', '#F28A14', '#F4C21E', '#4C9A2A', '#E9DFC8', '#7A1F4A'))]
    for i in range(230): a = g.random()**.8; an = g.uniform(-.75, .85); s = g.uniform(.009, .026); q = rbox('bit', s*2.2, s*g.uniform(.7, 1.8), s*g.uniform(.5, .9), s*.25, M[g.integers(6)], 2, (-.44+an*.30*(.35+a)+g.normal(0, .02), -.90-.10+.34*a*g.uniform(.6, 1.1)-.12*math.sin(a*3), 1.22+.72*math.sin(a*1.7)*g.uniform(.65, 1.08)), r); q.rotation_euler = g.uniform(-3, 3, 3)
    for m_, k, L in (('food_lime_01', 1., ((-.30, -.86, 1.78), (-.66, -.78, 1.62))), ('yellow_onion', .9, ((-.46, -.70, 1.98),))):
        for P in L: q = list(model(m_).values())[0].copy(); link(q, r); q.location = P; q.scale = (k,)*3; q.rotation_euler = g.uniform(-3, 3, 3)
    n = 700; a = g.random(n); drops(np.stack([-.42+g.normal(0, .16, n)*(.4+a), -.95+.3*a+g.normal(0, .05, n), 1.24+.75*a*g.uniform(.5, 1.1, n)], 1), .0011+.0028*g.random(n)**2, name='oil', seed=2).parent = r; return r
