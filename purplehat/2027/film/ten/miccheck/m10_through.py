"""600-784: the lens shoots sideways through the walls. Hall after hall, every one in another light, in every one the same microphone at the same place in the picture. The last is calm: a wall of light with the mark. Then on through one more wall."""
from ten.miccheck.things import *
from ten.miccheck.m01_tap import LOOK
A = START['m10_through']; BOUNCES = (3, 2); TREE = False; TH = 56.; DRAWN = (68, 126); HOLD = (90, 76, 40); YF_, YB_, H_ = -128., 900., 900.
_V = [(0, 14.), (10, 80.), (50, 80.), (66, .35), (128, .2), (144, 85.)]
_v = np.array([float(np.interp(t, [k[0] for k in _V], [k[1] for k in _V])) for t in np.arange(-4, 150, .05)]); _x = np.cumsum(_v)*.05; _x -= np.interp(0, np.arange(-4, 150, .05), _x)
def local(f):
    """The lens stands still a bar longer: from HOLD[0] on, HOLD[1] frames show what would take HOLD[2] less."""
    t = f-A; a, n, m = HOLD; return t if t <= a else a+(t-a)*(n-m)/n if t < a+n else t-m
def xc(t): return float(np.interp(t, np.arange(-4, 150, .05), _x))
S_ = xc(100.); HL, HR_ = 560., xc(144.)-S_-100.; NC = 5; CWI = (S_-HL)/(NC-.45)               # half the last hall; how wide the others are
CELLS = [(S_-HL-CWI*(NC-i), S_-HL-CWI*(NC-1-i), p, w) for i, (p, w) in enumerate((('white', 'pipes'), ('gold', 'banner'), ('blue', 'ball'), ('indigo', 'sparks'), ('blue', 'bubbles')))]+[(S_-HL, S_+HR_, 'blue', 'mark')]
def cell(i, FR, T_):
    x0, x1, pal, what = CELLS[i]; p = PAL[pal]; xm = (x0+x1)/2; hw = (x1-x0)/2; R = empty('cell', (xm, 0, 0)); last = what == 'mark'; n = 'c%d' % i
    class C: pass
    H = C(); H.root, H.p, H.n, H.F = R, p, n, FR
    quad('floor', [(-hw, -700, 0), (hw, -700, 0), (hw, YB_+20, 0), (-hw, YB_+20, 0)], floor_mat('mh-floor-'+pal, p['floor'], .13), R); quad('ceil', [(-hw, -700, H_), (-hw, YB_, H_), (hw, YB_, H_), (hw, -700, H_)], principled('mq-ceil-'+pal, dict(blue='#041478', white='#D5DFF3', gold='#E9B863', indigo='#0B0848')[pal], rough=.8, spec=.1), R)
    flutes('back', (hw, YB_), (-hw, YB_), H_, wall_mat('mq-back-'+pal+('L' if last else ''), p, {'gold': .5, 'white': 1.1}.get(pal, 1.7), 1.15), R); sm = wall_mat('mq-side-'+pal, p, 0., .7); flutes('r', (hw-TH/2, YF_+4), (hw-TH/2, YB_), H_, sm, R); flutes('l', (-hw+TH/2, YB_), (-hw+TH/2, YF_+4), H_, sm, R)
    if not last: rbox('cut', TH, YB_-YF_, H_, .8, principled('mw-cut', '#1540CC', rough=.6), loc=(hw, (YB_+YF_)/2, H_/2), parent=R)
    else: rbox('cut', 200, 1500, 960, .8, principled('mw-cut', '#1540CC', rough=.6), loc=(hw+100-TH/2*0, YF_+750, 480), parent=R)
    if i == 0: rbox('cut', TH, YB_-YF_, H_, .8, principled('mw-cut', '#1540CC', rough=.6), loc=(-hw, (YB_+YF_)/2, H_/2), parent=R)
    def lamp(o, vis=False): o.parent = R; o.visible_glossy = vis; return o
    k = dict(blue=1., white=.9, gold=.9, indigo=1.)[pal]; lamp(area('top', (0, 260, H_-30), (0, 260, 0), min(2*hw-80, 900), 3.0e6*k, p['wash'], 900)); lamp(area('rim', (hw*.55, 520, 420), (0, 0, 120), 160, 9e5*k, p['gold'], 260))
    if what == 'pipes': pipes(H, FR, lambda *a: 1., lambda f: 250+(T_(f)-4)*26, y0=430.)
    if what == 'ball': mirror_ball(H, FR, lambda f: (0., 260., 330.), lambda f: T_(f)*3., R=62., hw=hw-TH/2, yb=YB_, yf=YF_, n=420); lamp(area('b1', (-200, -60, 640), (0, 260, 330), 50, 1.2e6, '#FFFFFF'), True); lamp(area('b2', (220, -60, 500), (0, 260, 330), 50, 1.2e6, '#FFB452'), True)
    if what == 'curtain': curtain(H, FR, lambda f: .02, y=520., w=2*hw-90, h=780.)
    if what == 'banner': banner(H, FR, lambda f: (1., .04*math.sin(T_(f)*.3)), y=420., w=420., h=560., zt=800.); bubbles(H, FR, lambda f: 20+T_(f), [], 26, box=(-hw+60, hw-60, 60, 400, 60, 520))
    if what == 'sparks': sparks(H, FR, lambda f: 60+T_(f)*1.35, xs=(-75., 0., 75.), y=330., n=420, high=520.)
    if what == 'bubbles': bubbles(H, FR, lambda f: 20+T_(f), [], 44, box=(-hw+60, hw-60, 90, 640, 60, 560))
    if what in ('ball', 'sparks', 'mark'): truss_lights(H, FR, lambda f, j, m, y: (90*(1 if j > (m-1)/2 else -1), (16+3*math.sin(j*1.3)) if last else 12+10*math.sin(j*1.3)), lambda f, g: .7, rows=((560 if last else 480, 8 if last else 6),), z=790., span=hw-60, k=0. if last else .4)
    if last:
        d = S_-xm; mesh_obj('disc', [(d+150*math.cos(e), 150*math.sin(e), .06) for e in np.linspace(0, 2*math.pi, 160, endpoint=False)], [tuple(range(160))], coat('mh-disc-blue', '#EEF2FB', .30, .03, spec=.4), False, R)
        l = bpy.data.lights.new('key', 'SPOT'); l.energy = 7e6; l.spot_size = math.radians(17.2); l.spot_blend = .06; l.shadow_soft_size = 2.; q = link(bpy.data.objects.new('key', l), R); q.location = (d, 0, 860); q.visible_glossy = False; c = shaft((d, 0, 858), (d, 0, 2), 4, 130, 'mq-cone', '#4A84FF'); bpy.context.scene.collection.objects[-1].parent = R; c.default_value = .35
        yl = 800.; bl = emission('mq-led', '#2563EB', 1.05); wh = emission('mq-ledw', '#FFFFFF', 1.55); W2, z0, z1 = 384., 236., 770.; quad('led', [(d-W2, yl, z0), (d+W2, yl, z0), (d+W2, yl, z1), (d-W2, yl, z1)], bl, R).visible_diffuse = False; rbox('frame', 2*W2+16, 14, z1-z0+16, 2., principled('mq-frame', '#050A2E', rough=.4), loc=(d, yl+9, (z0+z1)/2), parent=R)
        shown = [not DRAWN[0] <= T_(f) < DRAWN[1] for f in FR]                         # while the lens stands still words.js draws them, sharp
        put = lambda P, F, z, nm: bake_vis(mesh_obj(nm, [(d+x, yl-1.5, z+y) for x, y in P], F, wh, False, R), FR, shown)
        parts = flat_mark(440.); ym = np.vstack([P for P, F, _ in parts])[:, 1]; my = (ym.min()+ym.max())/2; [put(np.asarray(P)-[0, my], F, 592., 'mark') for P, F, _ in parts]
        for s, sz, z, fc in (('PurpleHat Events', 60., 424., 'AnekLatin-ExpandedSemiBold'), ('We compose experiences.', 44., 352., 'AnekLatin-ExpandedMedium')): V, F = letters(s, sz, 0., fc); put(V, F, z, 'line')
        lamp(area('ledl', (d, yl-30, 500), (d, 0, 60), 700, 2.2e6, '#4F8BFF', 480))
def build(F):
    FR = list(F); T_ = local; bpy.context.scene.cycles.transparent_max_bounces = 32; cam = begin(25); world('#0A2CA6', None, .12); X = [xc(T_(f)) for f in FR]; a, b = min(X)-420, max(X)+420
    for i, c in enumerate(CELLS):
        if c[1] > a and c[0] < b: cell(i, FR, T_)
    m = Mic(); bake(m.root, FR, [Matrix.Translation((x, 0, 0)) for x in X]); calm = [x > S_-HL for x in X]
    if not all(calm): g = garland(type('E', (), dict(root=m.root)), [FR[0]], lambda f: (0, 0, 0, 0)); bake_vis(g, FR, [not c for c in calm])
    f_ = area('follow', (-170, -300, 330), (0, 0, 120), 120, 7e5, '#F2F6FF'); f_.visible_glossy = False; q = f_.matrix_basis.to_quaternion(); bake(f_, FR, [Matrix.LocRotScale(Vector((x-170, -300, 330)), q, Vector((1, 1, 1))) for x in X])
    L = LOOK
    def fn(f): x = xc(T_(f)); return dict(loc=(x+L['loc'][0], L['loc'][1], L['loc'][2]), at=(x+L['at'][0], L['at'][1], L['at'][2]), lens=L['lens'], fstop=8., focus=(x, 60, 150), roll=0.)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12, thr=1.15, vig=.15, contrast=1.07, ink=.03)
