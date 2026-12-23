"""384-465: from above. The drifting lights draw together into the PhE mark. From 450 the lens falls on to the light in the middle, until its petals fill the picture."""
from ten.bathukamma.things import *
from reels.kit import flat_mark
A = START['b05_mark']; BOUNCES = (4, 2); TREE = True; MW = 200.; TO = 20; DIVE = 64
def seats():
    """Where the lights lie: along the strokes and on the dots of the mark, in its true size."""
    P = []; k = MW/(LW*S)
    for s in LOGO['strokes']: q = np.array(stroke_pts(s['id'], 0, .6))[:, :2]*k; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(2, int(round(d[-1]/7.4))+1); u = np.linspace(0, d[-1], n); P += [(np.interp(a, d, q[:, 0]), np.interp(a, d, q[:, 1]), 0) for a in u]
    out = []
    for p in P:
        if all(math.hypot(p[0]-q[0], p[1]-q[1]) > 4.2 for q in out): out.append(p)
    return out+[(*(np.array(L(d['x'], d['y']))[:2]*k), 1) for d in LOGO['dots']]
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); world('#1E4FE0', '#0C2C9A', .42); K = kinds(); fm = flame('b-flame', 16.); br = brass('b-brass', '#E8B04A', .22); water('b-water', FR, '#041A78', .06, .02, .09, .30, speed=.012); g = np.random.default_rng(3)
    c = [bpy.data.collections.new('light%d' % i) for i in range(5)]; [(put_(K['white'][i], Matrix.Translation((0, 0, .9)) @ Matrix.Scale(1.18, 4), None, q), diya(q, .52, (0, 0, 2.0), (br, fm))) for i, q in enumerate(c)]; S_ = seats(); mid = min(range(len(S_)), key=lambda i: abs(S_[i][0]-S_[-2][0])+abs(S_[i][1]-S_[-2][1])); HERO = Vector((S_[mid][0], S_[mid][1], 0))
    # under them the mark itself, made of light on the water
    gl = glow('b-mark', '#FFFFFF', FR, lambda f: 1.9*smooth(ramp(T_(f), TO-3, TO+9))); y0 = 0.
    for V, Fc, kind in flat_mark(MW*1.0): mesh_obj('mark', [(x, y, .25) for x, y in V], [tuple(q) for q in Fc], gl, False)
    ex = [(g.uniform(-190, 190), g.uniform(-300, 300), 2) for _ in range(46)]; ex = [e for e in ex if abs(e[1]) > 74 or abs(e[0]) > 128]
    for i, (x, y, d) in enumerate(S_+ex):
        ph = g.uniform(0, 6.28); a = math.atan2(y, x)+g.normal(0, .5); r = g.uniform(70, 190); x0, y0 = x+r*math.cos(a)*.7, y*1.6+r*math.sin(a)*1.1; dl = 5*g.random()
        def M(f, x=x, y=y, x0=x0, y0=y0, ph=ph, dl=dl, d=d):
            t = T_(f); w = 1.-(0 if d == 2 else quint(ramp(t, -8+dl, TO+dl*.6))); b = .35+.65*w; px, py = (x+(x0-x)*w, y+(y0-y)*w) if d < 2 else (x*(1+.0009*t), y*(1+.0011*t)); sw = 1.1*w*math.sin(w*5+ph)*18*(d < 2); return Matrix.Translation((px-sw*math.sin(a), py+sw*math.cos(a), .35*b*math.sin(t*.12+ph))) @ Matrix.Rotation(ph+1.6*w+.01*t, 4, 'Z') @ Matrix.Scale(1.22 if d == 1 else 1. if d == 0 else .95, 4)
        o = drop_in(c[i % 5], M(FR[0])); bake(o, FR, [M(f) for f in FR])
        if i % 3 == 0 or d: l = bpy.data.lights.new('glow', 'POINT'); l.energy = 5200.; l.color = lin('#FFB45E'); l.shadow_soft_size = 1.; q = link(bpy.data.objects.new('glow', l), o); q.location = (0, 0, 7.); q.visible_glossy = False
    m = area('moon', (-300, 260, 420), (0, 0, 0), 200, 1.3e6, '#A9C4FF'); m.visible_glossy = False
    def pose(f):
        t = T_(f); u = in3(ramp(t, DIVE, 82)); D = (float(spline(t, [(-3, 432), (0, 430), (TO, 398), (DIVE, 380), (84, 378)])))*(1-u)+5.5*u; at_ = Vector((0, -42, 0)).lerp(HERO+Vector((0, 0, 1.5)), smooth(ramp(t, DIVE-1, DIVE+11))); tilt = .10*(1-smooth(ramp(t, 0, TO)))
        return dict(loc=(at_.x, at_.y-D*math.sin(tilt), at_.z+D*math.cos(tilt)), at=tuple(at_), up=(math.sin(.9*u), math.cos(.9*u), .05), roll=0., lens=50, fstop=8., focus=float(D-2 if D > 9 else 6.))
    Cam(cam, pose, FR); return None, lambda f: dict(bloom=.20, vig=.10, contrast=1.03, sat=1.05, ev=.2)
