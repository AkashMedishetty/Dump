"""300-360. Through the eye of the duck into a year that has come off its hinges: the street is a tube, people walk on the walls and on the ceiling; then flowers all the way round; then snow and empty chairs. At the end sits the butterfly. We touch it."""
from ten.small.crew import *
from ten.small.wings import fly
A = START['s04_fall']; T_ = lambda f: f-A; BOUNCES = (5, 3, 3, 2, 10); SPP = 1.1; R = 7.6; SEG = (0., 29., 52., 80.); SHUTTER = .30
def onto(x, y, h=0.): a = x/R; return Vector(((R-h)*math.sin(a), y, -(R-h)*math.cos(a))), a
def lay_(o, x, y, turn=0., s=1., h=0.):
    p, a = onto(x, y, h); o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(s, 4); return o
def sheet_(y0, y1, m, amp=0., f=.6, seed=1, n=300):
    """A piece of the tube."""
    a, y = np.meshgrid(np.linspace(0, 2*math.pi, 420), np.linspace(y0, y1, n), indexing='ij'); P = np.stack([np.sin(a)*R, y, -np.cos(a)*R], -1).reshape(-1, 3); r = R-(amp*vnoise(P, f, seed)+.35*amp*vnoise(P, f*3.1, seed+1) if amp else np.zeros(len(P))); V = np.stack([np.sin(a.ravel())*r, y.ravel(), -np.cos(a.ravel())*r], 1); i = np.arange(a.size).reshape(a.shape); Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); uv = np.stack([a.ravel()*R, y.ravel()], 1)[Q.ravel()]; return np_mesh('tube', V, Q, m, uv, smooth=True)
def build(F):
    FR = list(F); g = np.random.default_rng(23); cam = begin(18); cam.data.clip_start = .02; cam.data.clip_end = 400; world('#000000', None, 0.); lo, hi = T_(FR[0]), T_(FR[-1]); Y0, Y1 = go(lo)-3, go(hi)+38; vis = lambda y: Y0 < y < Y1
    st = pbr('tarmac', 'asphalt_02', '2k', 2.6, 1.2, tint=(.5, .53, .60)); b = st.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .07; mud = pbr('mud', 'mud_cracked_dry_03', '4k', 2.6, 1.2, tint=(.56, .40, .17)); sn = pbr('snow', 'snow_02', '2k', 1.7, .8); nt, bs, N, K = nodes_of(sn); bs.inputs['Base Color'].links and nt.links.remove(bs.inputs['Base Color'].links[0]); bs.inputs['Base Color'].default_value = (.155, .172, .215, 1)
    sheet_(-4, SEG[1]+.4, st); sheet_(SEG[1], SEG[2]+.6, mud, .35, .5, 3); sheet_(SEG[2], SEG[3]+4, sn, .30, .45, 5)
    if vis(14) or vis(26) or vis(2):
        wh = principled('stripe', '#D4D6D8', rough=.38, coat=.5, coat_rough=.06)
        for yc in (6.5, 17.5, 27.):
            for k in range(20): x = k*2*math.pi*R/20; a = np.linspace(0, .62, 6)/R+x/R; V = [((R-.012)*math.sin(q), y, -(R-.012)*math.cos(q)) for q in a for y in (yc-2.6, yc+2.6)]; np_mesh('zeb', V, [[2*i, 2*i+1, 2*i+3, 2*i+2] for i in range(5)], wh)
        um = [one_mesh(umbrella('t%d' % i, h), 'tum%d' % i) for i, h in enumerate(('#0C0D10', '#0C0D10', '#0E58F2', '#C9151C', '#E9B21F', '#5B6068'))]; W = [('Business_Male_01', 'm_walk_neutral', 9), ('Female_Adult_06', 'f_walk_neutral', 12), ('Male_Adult_12', 'm_walk_fast_01', 14), ('Business_Female_03', 'f_walk_fast_01', 7), ('Male_Adult_15', 'm_walk_neutral_01', 8), ('Construction_Male_03', 'm_walk_neutral_02', 11), ('Medical_Female_01', 'f_walk_neutral_01', 5), ('Fire_Male_03', 'm_walk_neutral_01', 18), ('Male_Adult_17', 'm_walk_fast_01', 5)]; up = lambda a: hold(a, 'R', (-.13, -.27, floor_(a)+1.17), (-.7, .3, -.9), (.1, -.6, .8)); D = [person(*w, (0, 0, -90), 0, .3, 0, key='-u', fn=up, px=512).data for w in W]; X = []
        while len(X) < 175:
            q = (g.uniform(0, 2*math.pi*R), g.uniform(2.5, SEG[1]-1))
            if all(abs((q[0]-p[0]+math.pi*R) % (2*math.pi*R)-math.pi*R)+abs(q[1]-p[1]) > 1.25 for p in X[-80:]): X.append(q)
        for i, (x, y) in enumerate(X): t = (0 if g.random() < .5 else math.pi)+g.normal(0, .3)+math.pi/2; o = lay_(link(bpy.data.objects.new('p', D[i % len(D)])), x, y, t); c, s = math.cos(t), math.sin(t); lay_(link(bpy.data.objects.new('u', um[i % 6])), x+(-.12*c+.31*s), y+(-.12*s-.31*c), g.uniform(0, 6), 1., 1.20)
    if vis(SEG[1]+4) or vis(SEG[2]-4):
        from ten.small.s07_love import through
        by = [[(ob.data, size/max(ob.dimensions)) for n, ob in model(i, lambda n: 'LOD1' in n).items()] for i, size in (('flower_ursinia', .62), ('flower_gazania', .52), ('flower_empodium', .40))]; [through(m) for L in by for me, _ in L for m in me.materials]; n = 17000; x, y = g.uniform(0, 2*math.pi*R, n), g.uniform(SEG[1]-.8, SEG[2]+.6, n); u = g.random((n, 4)); k = np.where(vnoise(np.stack([x, y, 0*x], 1), .32, 4) > .54, 1, 0); k = np.where(u[:, 0] < .07, 2, k)
        for i in range(n): L = by[k[i]]; me, q = L[int(u[i, 1]*len(L))]; lay_(link(bpy.data.objects.new('f', me)), x[i], y[i], u[i, 2]*6.28, q*(1.05+1.0*u[i, 3]), .02)
        q = [o for o in model('quiver_tree_01').values() if 'LOD1' in o.name][0]; [lay_(link(bpy.data.objects.new('t', q.data)), g.uniform(0, 47), SEG[1]+3+2.6*i, g.uniform(0, 6), 1.25, .05) for i in range(8)]
    if vis(SEG[2]+4) or vis(SEG[3]-6):
        q = list(model('Rockingchair_01').values())[0]; na = 11
        for r_ in range(8):
            for i in range(na): lay_(link(bpy.data.objects.new('c', q.data)), (i+.5*(r_ % 2))*2*math.pi*R/na, SEG[2]+3+3.2*r_, math.pi/2+g.normal(0, .25), 1.25, -.10+.12)
        fl = np.stack([*(lambda a, r: (r*np.sin(a), g.uniform(SEG[2]-4, SEG[3], 5000), -r*np.cos(a)))(g.uniform(0, 6.28, 5000), (R-.2)*np.sqrt(g.random(5000)))], 1); fl = fl[np.hypot(fl[:, 0], fl[:, 2]) > .9]; drops(fl, .008+.014*g.random(len(fl))**2, principled('flake', '#F4F8FC', rough=.6), 'flakes', 2, .3)
    BY = SEG[3]-1.; root, each_b = fly(FR, lambda f: dict(at=(0, BY, -.05), turn=Matrix.Rotation(math.radians(90), 3, 'X'), size=2.6, open=lambda q: 22+24*math.sin((q-A)*.55)))
    L1 = bpy.data.lights.new('ahead', 'POINT'); L1.shadow_soft_size = .10; L1.color = lin('#FFF6E8'); l1 = link(bpy.data.objects.new('ahead', L1)); L2 = bpy.data.lights.new('back', 'POINT'); L2.shadow_soft_size = .10; L2.color = lin('#DCE9FF'); l2 = link(bpy.data.objects.new('back', L2)); L3 = area('wing', (0, BY-7, 2.2), (0, BY, 0), .5, 420, '#FFFFFF')
    for f in FR: t = T_(f); y = float(go(t)); l1.location = (1.6*math.sin(t*.12), min(y+15, BY-3.5), 1.6*math.cos(t*.12)); l2.location = (0, y-1.5, 1.2); q = ss(y+13, SEG[1]-3, SEG[1]+5); q2 = ss(y+13, SEG[2]-10, SEG[2]-1); L1.energy, L2.energy = 9500-900*q-7000*q2, 1500+300*q-1500*q2; L1.keyframe_insert('energy', frame=f); L2.keyframe_insert('energy', frame=f); l1.keyframe_insert('location', frame=f); l2.keyframe_insert('location', frame=f)
    def fn(f): t = T_(f); y = go(t); w = .9*(1-ramp(t, 44, 60)); an = t*.115; return dict(loc=(w*2.4*math.sin(an), y, -w*2.4*math.cos(an)), at=(w*1.2*math.sin(an+.5), y+8, -w*1.2*math.cos(an+.5)), lens=mix(15, 21, ramp(t, 40, 60)), roll=-math.degrees(an)*1.35, fstop=11., focus=(0, y+6, 0))
    Cam(cam, fn, FR); return each_b, lambda f: dict(HARD, ev=.12)
def go(t): return float(spline(t, [(-4, -2.5), (0, -.5), (18, 21.), (38, 48.), (54, 71.), (60, 78.2), (64, 81.)]))
