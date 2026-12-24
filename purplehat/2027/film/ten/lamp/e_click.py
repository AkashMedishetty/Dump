"""364-382: the lid flies open, the wheel turns: one calm flame."""
from ten.lamp.things import *
A = START['e_click']; BOUNCES = (4, 2); O = np.array([-2., -120., 92.]); LIGHT = 7
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); stage(k=.26, wide=420.); strings(xs=((-16., 42.), (20., 36.)), n=46, low=70., top=200.); r, hg, wh = lighter(); r.location = tuple(O); r.rotation_euler = (0, 0, math.radians(-14))
    lid = lambda t: 128.*back(ramp(t, 0, 4.2), 1.6)-3.*math.exp(-max(t-4, 0)/2.)*math.sin(max(t-4, 0)*1.9); bake(hg, FR, [Matrix.Translation((.85, 0, 4.2)) @ Matrix.Rotation(math.radians(lid(T_(f))), 4, 'Y') for f in FR]); B = wh.matrix_basis.copy(); bake(wh, FR, [B @ Matrix.Rotation(-3.1*out3(ramp(T_(f), LIGHT-2, LIGHT+1.5)), 4, 'Z') for f in FR]); P = O+np.array([.12, -.05, 5.35])
    pc = path_cam([(-3, (4., -17.5, 4.6), (.1, 0, 4.9), -3., 66, 10.), (7, (1.6, -20., 6.4), (.1, 0, 6.4), -1., 66, 10.), (22, (-.6, -20.5, 7.4), (0, 0, 7.2), .5, 66, 10.)])
    def fn(f): k = pc(T_(f)); return dict(k, loc=tuple(O+np.array(k['loc'])), at=tuple(O+np.array(k['at'])), focus=tuple(O+np.array([0, -.3, 5.5])))
    FL = Flames(FR, lambda f: fn(f)['loc'])
    def how(f):
        d = T_(f)-LIGHT
        if d < 0: return None
        return dict(h=(.25+.75*back(ramp(d, 0, 5), 1.9)), fat=.125, low=.35, sway=.03+.08*math.exp(-d/2.), rough=.4*math.exp(-d/1.2), blue=1.3)
    FL.add('lf', 4.3, tuple(P), how, 640, 1., 2600., seed=.6, r=.35); sp = emission('sparkl', '#FFD090', 60.); g = np.random.default_rng(2); V = g.normal(0, 1, (16, 3))*[.5, .3, .5]+[.55, -.2, .75]
    def sparks(f): d = T_(f)-(LIGHT-1.2); p = O+np.array([-.45, -.1, 5.3])+V*max(d, 0)*.55; w = .014*(0 <= d < 3.2); return np.vstack([p+[-w, 0, -w], p+[w, 0, -w], p+[w, 0, w], p+[-w, 0, w]])
    S_ = [sparks(f) for f in FR]; o = mesh_obj('sp', S_[0], [(i, 16+i, 32+i, 48+i) for i in range(16)], sp, False); len(FR) > 1 and shape_anim(o, FR, S_); bake_vis(o, FR, [LIGHT-2 < T_(f) < LIGHT+3 for f in FR])
    Cam(cam, fn, FR); area('k', tuple(O+np.array([-14, -12, 12])), tuple(O+np.array([0, 0, 4])), 6, 3200., '#FFF1DC'); area('k2', tuple(O+np.array([12, 4, 6])), tuple(O+np.array([0, 0, 4])), 3, 2600., '#8DB8FF', 14); PL = Place((0, 0, 0), 90); mirror(PL, tuple(O+np.array([-13, -15, 5])), tuple(O+np.array([0, 0, 3])), 3.2, 20, 4., '#FFFFFF'); mirror(PL, tuple(O+np.array([12, -18, 4])), tuple(O+np.array([0, 0, 3])), 9, 18, 1.6, '#FFD28A')
    return FL.each, lambda f: dict(bloom=.06, vig=.20, contrast=1.10, sat=1.04)
