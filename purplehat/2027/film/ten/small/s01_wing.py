"""0-120. One minute to midnight. On an old watch sits a brown nothing of a butterfly. It opens its wings, and they are electric blue. Then it flaps, once."""
from ten.small.wings import *
from ten import fx as FX2
A = START['s01_wing']; T_ = lambda f: f-A; FL = 108; BOUNCES = (4, 2, 3, 2, 16); SPP = 1.2
def opened(t):
    """Degrees between flat (0) and shut (90): shut, a slow opening with a breath in it, then the flap."""
    return float(spline(t, [(-9, 84), (30, 84), (37, 77), (50, 30), (60, 14), (70, 20), (82, 12), (94, 17), (103, 15), (106.2, 22), (108.6, 78), (110.3, 70), (112.6, -14), (116, 30), (120, 66), (124, 12)]))
def hand(o, deg):
    V = np.zeros(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); p = V[np.hypot(V[:, 0], V[:, 2]).argmax()]; o.rotation_mode = 'XYZ'; o['zero'] = math.degrees(math.atan2(p[0], p[2])); return lambda a: setattr(o, 'rotation_euler', (0, math.radians(a-o['zero']), 0))
def build(F):
    FR = list(F); cam = begin(100); cam.data.clip_start = .0008; cam.data.clip_end = 60; world('#0B1430', None, .10); r = empty('watch', (0, 0, .0068)); r.rotation_euler = (math.radians(-90), 0, math.radians(11)); O = model('vintage_pocket_watch'); [link(o, r) for o in O.values()]; h = {k: hand(o, 0) for k in ('second', 'minute', 'hour') for n, o in O.items() if k in n}
    np_mesh('table', [[-2, -2, 0], [2, -2, 0], [2, 2, 0], [-2, 2, 0]], [[0, 1, 2, 3]], pbr('table', 'fabric_leather_02', '2k', .22, 1.2, tint=(.5, .7, .30)), uv=[[-2, -2], [2, -2], [2, 2], [-2, 2]])
    at = Vector((.0035, .0185, .0158)); S = .0168; pane(bpy.data.materials['vintage_pocket_watch_glass'])
    def pose(f): t = T_(f); u = max(0, t-109); return dict(at=tuple(at+Vector((-.0024*u, .0002*u, .0034*u+.0004*u*u)) if t > 109 else at+Vector((0, 0, .0003*math.sin(t*.35)))), turn=(-2-1.2*u, 0, 62-1.5*u), size=S, open=lambda q: opened(T_(q)))
    root, each_b = fly(FR, pose); k = area('key', (-.15, -.02, .135), (0, .008, .012), .05, .62, '#FFD3A0'); b = area('rim', (.10, .19, .085), (0, .01, .014), .06, .60, '#7FAEFF'); area('soft', (.02, -.20, .24), (0, 0, 0), .16, .16, '#C9DAFF'); motes(420, ((-.05, .06), (-.075, .06), (.012, .085)), (.00004, .00020), '#FFE2B8', 1.5, 7)
    def each(f):
        t = T_(f); each_b(f); n = sum(t >= q for q in (12, 36, 60, 84, 108)); j = [q for q in (12, 36, 60, 84, 108) if t >= q]; w = (2.2*math.exp(-(t-j[-1])/1.4)*math.cos((t-j[-1])*2.6) if j else 0.); h['second'](330+6*n+w); m = 354+.0 if t < 108 else 360+1.6*math.exp(-(t-108)/1.8)*math.cos((t-108)*2.1); h['minute'](m); h['hour'](359.5 if t < 108 else 360)
    def fn(f):
        t = T_(f); u = float(spline(t, [(-3, 0.), (16, .05), (56, .90), (106, 1.07), (124, 1.10)])); z = in3(ramp(t, 109, 122)); L = Vector((.0065, -.052, .064)).lerp(Vector((.0105, -.122, .094)), u); a = Vector((.0006, -.0010, .0120)).lerp(Vector((.0012, .0075, .0168)), min(u, 1.)); L = L+Vector((.04, -.55, .50))*z; a = a+Vector((0, .03, .03))*z; fo = Vector((0, .003, .0118)).lerp(Vector((.0032, .0165, .0215)), smooth(ramp(t, 26, 48))); return dict(loc=tuple(L), at=tuple(a), lens=mix(78, 74, u)-34*z, fstop=mix(16., 24., u), focus=tuple(fo), roll=-6+6.*u+10*z)
    Cam(cam, fn, FR)
    def post(I, f):
        t = T_(f)-FL-1.5
        if t < 0: return I
        return np.float32(FX2.wave(I*255., 575, 960, 60+150*t, 120+10*t, 46*math.exp(-t/5.), .10*math.exp(-t/4.))/255.)
    return each, lambda f: dict(ev=.35, bloom=.10, thr=.85, vig=.30, contrast=1.14, sat=1.08, lilac=0, deep=2., halo=.05, grain_amt=.020, post=post)
