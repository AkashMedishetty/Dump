"""384-513: from above. The drifting lights draw together into the PhE mark. From 495 the lens falls on to the light in the middle, until its petals fill the picture."""
from ten.bathukamma.things import *
from reels.kit import flat_mark
A = START['b05_mark']; BOUNCES = (4, 2); TREE = True; MW = 200.; TO = 18; DIVE = 66
def clock(t):
    """Time in this scene: in the middle, while the question stands there, everything drifts slower for a bar."""
    if t <= 24: return t
    if t >= 110: return t-48
    u = (t-24)/86.; return 24+86*(u*(1-u)**2-u*u*(1-u))+38*u*u*(3-2*u)
def seats():
    """Where the lights lie: along the strokes and on the dots of the mark, in its true size."""
    P = []; k = MW/(LW*S)
    for s in LOGO['strokes']: q = np.array(stroke_pts(s['id'], 0, .6))[:, :2]*k; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(2, int(round(d[-1]/7.4))+1); u = np.linspace(0, d[-1], n); P += [(np.interp(a, d, q[:, 0]), np.interp(a, d, q[:, 1]), 0) for a in u]
    out = []
    for p in P:
        if all(math.hypot(p[0]-q[0], p[1]-q[1]) > 4.2 for q in out): out.append(p)
    return out+[(*(np.array(L(d['x'], d['y']))[:2]*k), 1) for d in LOGO['dots']]
def build(F):
    FR = list(F); T_ = lambda f: clock(f-A); cam = begin(33); world('#0E2FA8', '#2F66F0', .5); K = kinds(); fm = flame('b-flame', 16.); br = brass('b-brass', '#E8B04A', .22); water('b-water', FR, '#041A78', .07, .03, .11, .55, speed=.012, at=lambda f: A+T_(f)); g = np.random.default_rng(3)
    c = [bpy.data.collections.new('light%d' % i) for i in range(5)]; [(put_(K['white'][i], Matrix.Translation((0, 0, .9)) @ Matrix.Scale(1.18, 4), None, q), diya(q, .52, (0, 0, 2.0), (br, fm))) for i, q in enumerate(c)]; c2 = [bpy.data.collections.new('gold%d' % i) for i in range(4)]; [(put_(K['gold' if i % 2 else 'orange'][i], Matrix.Translation((0, 0, 1.2)) @ Matrix.Scale(1.3, 4), None, q), diya(q, .55, (0, 0, 2.6), (br, fm))) for i, q in enumerate(c2)]; hero = bpy.data.collections.new('hero'); put_(K['gold'][1], Matrix.Translation((0, 0, .9)) @ Matrix.Scale(1.1, 4), None, hero); diya(hero, .30, (0, 0, 2.3), (br, fm)); S_ = seats(); mid = min(range(len(S_)), key=lambda i: abs(S_[i][0]-S_[-2][0])+abs(S_[i][1]-S_[-2][1])); HERO = Vector((S_[mid][0], S_[mid][1], 0))
    # under them the mark itself, made of light on the water
    gl = emission('b-mark', '#FFFFFF', 1.35); nt = gl.node_tree; e_ = next(q for q in nt.nodes if q.type == 'EMISSION'); o_ = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1]); nt.links.new(e_.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
    bake_value(nt, mx.inputs[0].path_from_id('default_value'), FR, [smooth(ramp(T_(f), TO-4, TO+3))*(1-smooth(ramp(T_(f), DIVE+5, DIVE+8))) for f in FR])
    for V, Fc, kind in flat_mark(MW*1.0): mk = mesh_obj('mark', [(x, y, .25) for x, y in V], [tuple(q) for q in Fc], gl, False); bake_vis(mk, FR, [TO-4 < T_(f) < DIVE+9 for f in FR])
    ex = [(g.uniform(-190, 190), g.uniform(-300, 300), 2) for _ in range(46)]; ex = [e for e in ex if (abs(e[1]) > 74 or abs(e[0]) > 128) and not (abs(e[0]) < 118 and -200 < e[1] < -40)]
    for i, (x, y, d) in enumerate(S_+ex):
        ph = g.uniform(0, 6.28); a = math.atan2(y, x)+g.normal(0, .5); r = g.uniform(70, 190); x0, y0 = x+r*math.cos(a)*.7, y*1.6+r*math.sin(a)*1.1; dl = 5*g.random()
        def M(f, x=x, y=y, x0=x0, y0=y0, ph=ph, dl=dl, d=d):
            t = T_(f); w = 1.-(0 if d == 2 else quint(ramp(t, -8+dl, TO+dl*.6))); b = .35+.65*w; px, py = (x+(x0-x)*w, y+(y0-y)*w) if d < 2 else (x*(1+.0009*t), y*(1+.0011*t)); sw = 1.1*w*math.sin(w*5+ph)*18*(d < 2); return Matrix.Translation((px-sw*math.sin(a), py+sw*math.cos(a), .35*b*math.sin(t*.12+ph))) @ Matrix.Rotation(ph+1.6*w+.01*t, 4, 'Z') @ Matrix.Scale(1.22 if d == 1 else 1. if d == 0 else .95, 4)
        o = drop_in(hero if i == mid else c2[i % 4] if d == 2 else c[i % 5], M(FR[0])); bake(o, FR, [M(f) for f in FR])
        if i % 3 == 0 or d: l = bpy.data.lights.new('glow', 'POINT'); l.energy = 900. if i == mid else 3600.; l.color = lin('#FFD468'); l.shadow_soft_size = 1.; q = link(bpy.data.objects.new('glow', l), o); q.location = (0, 0, 7.); q.visible_glossy = False
    T = [tower('tower%d' % i, K, 11+i*3) for i in range(2)]; tr = tray(31., br); bpy.context.scene.collection.objects.unlink(tr); [q.objects.link(tr) for q in T]
    for i, (x, y, vx, vy, s) in enumerate(((-96, 196, -.35, .30, .95), (112, 168, .42, .28, 1.), (8, 96, .10, 1.9, .9), (-132, -30, -1.7, -.25, 1.), (92, -92, 1.5, -.9, .95), (-88, -236, -.42, -.32, 1.), (118, -262, .38, -.30, .95))):
        e = empty('boat'); far = lambda t, v: v*(26*out3(ramp(t, -4, 30))+.45*t); bake(e, FR, [Matrix.Translation((x+far(T_(f), vx), y+far(T_(f), vy), -1.)) @ Matrix.Rotation(i*1.3+.008*T_(f)*(-1)**i, 4, 'Z') for f in FR]); drop_in(T[i % 2], Matrix.Scale(s, 4), e); l = bpy.data.lights.new('glow', 'POINT'); l.energy = 90000.; l.color = lin('#FFB45E'); l.shadow_soft_size = 2.; q = link(bpy.data.objects.new('glow', l), e); q.location = (0, 0, 58.); q.visible_glossy = False
    sh_ = area('sheen', (-80, 960, 640), (0, 60, 0), 1100, 1.0e7, '#7FA8FF'); sh_.visible_diffuse = False
    m = area('moon', (-300, 260, 420), (0, 0, 0), 200, 1.3e6, '#A9C4FF'); m.visible_glossy = False
    def pose(f):
        t = T_(f); u = 1-(1-ramp(t, DIVE-2, 80))**1. if False else smooth(ramp(t, DIVE-3, 83)); D = float(spline(t, [(-3, 462), (0, 460), (TO, 432), (DIVE, 414), (84, 412)]))**(1-u)*6.2**u; at_ = Vector((0, -42, 0)).lerp(HERO+Vector((0, 0, 1.5)), smooth(ramp(t, DIVE-3, DIVE+9))); tilt = .10*(1-smooth(ramp(t, 0, TO)))
        return dict(loc=(at_.x, at_.y-D*math.sin(tilt), at_.z+D*math.cos(tilt)), at=tuple(at_), up=(math.sin(1.3*u), math.cos(1.3*u), .05), roll=0., lens=33, fstop=8., focus=float(D-2 if D > 9 else 6.))
    Cam(cam, pose, FR); return None, lambda f: dict(bloom=.20, vig=.10, contrast=1.03, sat=1.05, ev=.2)
