"""285-462: the pots stand on a square of wet stone. The light goes from one to the next; the lens runs with it, rises, and sees what they write: the PhE mark. Then it falls to the last flame."""
import json
from ten.bonalu.things import *
from ten.bonalu.b01_pot import FL
A = START['b04_mark']; BOUNCES = (4, 2); TREE = True; MK = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'type', 'mark.json'))); KU = 2.75; SY = 1.30; ON = dict(P=(-9, 24), **{'h-stem': (15, 31), 'h-arch': (19, 34), 'E-top': (25, 38), 'E-bowl': (27, 42)}); DON = (40, 42.5, 45)
w2 = lambda x, y: (x-219.5)*KU
def spots():
    """(x, y, when it is lit), two pots side by side along every stroke; then the three dots."""
    out = []
    for id_, P in MK['mid'].items():
        P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(round((d[-1]+8)/12.6))+1; u = np.linspace(-3., d[-1]+3., n); a, b = ON[id_]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        for i, q in enumerate(u):
            uq = np.clip(q, 0, d[-1]); p = np.array([np.interp(uq, d, P[:, k]) for k in (0, 1)]); t = np.array([np.interp(uq, d, T[:, k]) for k in (0, 1)]); t /= np.linalg.norm(t); p = p+t*(q-uq); nn = np.array([-t[1], t[0]])
            for sd in (-1, 1): z = p+nn*sd*6.6; out.append(((z[0]-219.5)*KU+1.2*(hash1(len(out), 1)-.5), -(z[1]-79.92)*KU*SY+1.2*(hash1(len(out), 2)-.5), mix(a, b, i/(n-1))+.4*(sd > 0)))
    return out, [((p['x']-219.5)*KU, -(p['y']-79.92)*KU*SY) for p in MK['parts'] if p['kind'] == 'dot']
SP, DOTS = spots(); DS = 1.75; TILT = math.radians(36); D_ = 2500.; C0 = np.array([0., -385., 0.])          # where the lens looks: the mark stands above the middle
HOLD = (C0+np.array([0, -math.sin(TILT), math.cos(TILT)])*D_)
def lens(t):
    e = Vector((DOTS[2][0], DOTS[2][1], 0))+FL*DS; up_ = (0, 1, 0); x0, y0 = SP[0][0], SP[0][1]
    if t < 150:
        k = path_cam([(-3, (x0-34, y0-150, 74), (x0-4, y0+30, 36), -7., 28, 9.), (0, (x0-30, y0-120, 76), (x0-2, y0+60, 34), -6., 28, 9.), (12, (x0-10, y0+20, 120), (x0+60, y0+240, 20), 5., 26, 9.), (26, (-60, -760, 800), (-20, 0, 0), -4., 28, 11.), (44, tuple(HOLD*[1, .99, .985]), tuple(C0), 0., 35, 16.), (152, tuple(HOLD*[1, .95, .95]+[0, 0, 0]), tuple(C0), 0., 35, 16.)])(t); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 1, 0)).lerp(Vector((0, 0, 1)), 1-smooth(ramp(t, 8, 30))); k['up'] = tuple((u-d*u.dot(d)).normalized()); k['focus'] = k['at']; return k
    k0 = lens(149.9); u = ramp(t, 150, 177); v = 1-math.exp(-0) if False else u; P0 = Vector(k0['loc']); E_ = e+Vector((-1.5, -11., 2.2))*DS; g = in2(u)*.25+.75*smooth(u); dist = (P0-E_).length*math.exp(-7.2*g)*(1-u**6); dr = (P0-E_).normalized().lerp(Vector((-.05, -.9, .35)).normalized(), smooth(ramp(u, .35, 1))).normalized(); L = E_+dr*dist; a = Vector(k0['at']).lerp(e+Vector((0, 0, .6*DS)), smooth(ramp(u, 0, .45))); d = (a-L).normalized(); q = Vector((0, 1, 0)).lerp(Vector((0, 0, 1)), smooth(ramp(u, .45, .95))); q = (q-d*q.dot(d)).normalized(); return dict(loc=tuple(L), at=tuple(a), up=tuple(q), roll=16.*smooth(ramp(u, .3, 1)), lens=mix(35., 45., u), fstop=mix(16., 9., u), focus=tuple(a))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); evening(.78, az=100, el=50); X, Y, Z = setts(-1500, 1500, -1900, 2700, 4.2, 9, (34., 58.), 30., dips=((0, -150, 1500, 1250, 1.75),)); gx = gaussian_filter(np.random.default_rng(3).normal(0, 1, X.shape), 42); Z = Z+gx/gx.std()*.62; mesh_obj('square', np.stack([X, Y, Z-2.1], -1).reshape(-1, 3), grid(*X.shape), wet_stone()); puddle(FR, 3400, -.80, 1.5); nodes(bpy.data.materials['s-water']).inputs['Roughness'].default_value = .10
    src = [bonam('src%d' % k, False, k) for k in range(5)]; fm = flame_mesh(26.); late = T_(max(FR)) > 148
    for i, (x, y, t0) in enumerate(SP+[(*d, t) for d, t in zip(DOTS, DON)]):
        dot = i >= len(SP); s_ = DS if dot else 1.; r = bonam('last', True, 0) if (i == len(SP)+2 and late) else clone(src[i % 5]); r.matrix_world = Matrix.Translation((x, y, -.3)) @ Matrix.Rotation(i*2.1*(not dot), 4, 'Z') @ Matrix.Scale(s_, 4); q = r.matrix_world @ WICK; lit = lambda f: back(ramp(T_(f), t0, t0+5), 2.4)
        if i == len(SP)+2 and late: last = q
        if True: o = link(bpy.data.objects.new('fl', fm)); o.visible_shadow = o.visible_diffuse = False; bake(o, FR, [Matrix.Translation(q) @ Matrix.Diagonal((s_*max(lit(f), .01)*mix(1.15, 2.0, smooth(ramp(T_(f), 12, 34))*(1-smooth(ramp(T_(f), 152, 164)))),)*2+(s_*max(lit(f), .01)*mix(1., 1.5, smooth(ramp(T_(f), 12, 34))*(1-smooth(ramp(T_(f), 152, 164))))*(1+.12*math.sin(f*.8+i*2.3)), 1)) for f in FR], [T_(f) >= t0 and not (i == len(SP)+2 and T_(f) >= 163) for f in FR])
        if i % 2 == 0 or dot: l = bpy.data.lights.new('w', 'POINT'); l.color = lin(FLAME); l.shadow_soft_size = 3.; o = link(bpy.data.objects.new('w-l', l)); o.location = q+Vector((0, 0, 13*s_)); o.visible_camera = o.visible_glossy = False; bake_value(l, 'energy', FR, [(26000.+66000.*smooth(ramp(T_(f), 12, 34)))*(1-.90*smooth(ramp(T_(f), 151, 165)))*s_*max(0, lit(f))*(1+.06*math.sin(f*.7+i)) for f in FR])
    for r in src:
        for c in r.children: c.hide_render = True
    fl = None
    if late: fl = Flames(FR, lambda f: lens(T_(f))['loc']); fl.add('flame', 7.6*DS, tuple(last), lambda f: dict(h=1., sway=.045) if T_(f) >= 163 else None, px=640, k=1.15, lamp=20000., seed=0.)
    Cam(cam, lambda f: lens(T_(f)), FR); return (fl.each if fl else None), lambda f: dict(bloom=.24-.08*smooth(ramp(T_(f), 153, 166)), thr=1.0+.1*smooth(ramp(T_(f), 153, 166)), halo=.03, vig=.14, contrast=1.06, ink=.03, sat=1.04)
