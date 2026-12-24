"""0-60 the cup in the full hall. 60-320 the hall changes behind it, the lens goes round twice. 320-400 everything stands; one fork puts itself straight. 400-568 the cup is taken; the ring it left writes the mark. 568-600 a new cup: the first frame."""
from ten.changeover.things import *
from ten.film import END
BOUNCES = (4, 2); TREE = False; WIPE = 568; RING = 438; PUT = 580
def eve(t): return smooth(ramp(t, 196, 318))
def orbit(t):
    a = math.radians(90+(turn_(t) if t > 0 else -5.)); d = np.array([math.cos(a), math.sin(a)]); D = float(spline(t, [(-40, 33.), (30, 33.), (80, 31.), (150, 33.), (220, 30.), (322, 33.), (600, 33.)])); z = TZ+float(spline(t, [(-40, 12.), (40, 12.), (76, 18.), (100, 20.), (146, 14.), (176, 13.), (225, 18.), (270, 18.), (322, 12.), (600, 12.)])); le = float(spline(t, [(-40, 23.), (30, 23.), (110, 21.), (260, 20.), (322, 23.), (600, 23.)])); return dict(loc=np.r_[-d*D, z], at=np.r_[d*60, z-10.5-1.05*(z-TZ-12.)], up=np.array([0, 0, 1.]), lens=le, fstop=22., focus=24., roll=float(spline(t, [(-40, 0.), (40, 0.), (120, -4.), (230, -6.), (300, -3.), (322, 0.), (600, 0.)])))
FORK = dict(loc=np.array([-16., 62., 134.]), at=np.array([-33., 197., 74.]), up=np.array([0, 0, 1.]), lens=56., fstop=5., focus=146., roll=-4.)
TOP = dict(loc=np.array([0., -1.5, TZ+64.]), at=np.array([0., 0., TZ]), up=np.array([0, 1., 0]), lens=30., fstop=16., focus=64., roll=0.)
def blend(a, b, u):
    if u <= 0: return a
    if u >= 1: return b
    o = {k: a[k]*(1-u)+b[k]*u for k in a}; da, db = (a['at']-a['loc']), (b['at']-b['loc']); d = da/np.linalg.norm(da)*(1-u)+db/np.linalg.norm(db)*u; o['at'] = o['loc']+d/np.linalg.norm(d)*50; return o
def lens(f):
    """The lens: on a circle round the cup, always looking through it at the hall; then a look at a fork; then up over the table."""
    if f >= WIPE: k = orbit(f-END)
    else:
        k = orbit(f); k = blend(k, FORK, quint(ramp(f, 340, 358))*(1-quint(ramp(f, 378, 397)))); u = quint(ramp(f, 404, 432)); k = blend(k, TOP, u)
        if u >= 1: v = (f-432)/136.; k = dict(k, loc=k['loc']+np.array([0, 0, -2.6*v]), roll=1.6*(v-.4))
    return dict(k, loc=tuple(k['loc']), at=tuple(k['at']), up=tuple(k['up']))
def hand_shadow(F, way):
    """Only its shadow is ever seen."""
    V, Q = hand(); V = np.asarray(V); o = mesh_obj('hand', V-np.array([-1., 9., -1.5]), Q, principled('hs', '#7A4A30')); o.visible_camera = o.visible_glossy = False; R = Matrix.Rotation(math.radians(-60), 4, 'Z') @ Matrix.Rotation(math.radians(70), 4, 'X'); bake(o, F, [way(f) @ Matrix.Translation((6.4, 0, 5.)) @ R for f in F])
def build(F):
    bpy.context.scene.cycles.transparent_max_bounces = 24; FR = list(F); cam = begin(23); mid = FR[len(FR)//2]; again = mid >= WIPE; T1 = FR[-1]; Z = lambda fn: (lambda f: 0.) if again else fn
    crook = lambda f: -.72*(1-back(ramp(f, 364, 371), 1.6)); room(FR, Z(eve), Z(lambda f: ramp(f, 306, 320)), Z(lambda f: 180*back(ramp(f, 278, 316), .5)), Z(lambda f: ramp(f, 230, 314)), (lambda f: 60.) if again else (lambda f: float(spline(f, [(0, 60.), (34, 2.), (40, 0.), (374, 0.), (396, 88.), (600, 88.)])))); side_table(); near = mid > 436 and not again           # from above only the little table is seen
    if again: chairs([0])
    elif not near:
        chairs(FR)
        if T1 > 58: tables_(FR)
        if T1 > 145: cloths(FR)
        if T1 > 218: plates(FR, crook)
    fn = lens; up = lambda f: (0 if f < 408 else in2(ramp(f, 408, 428))*1.25) if not again else 0.
    def way(f):
        if again: q = ramp(f, PUT-10, PUT); b = f-PUT; h = 30*(1-q)**1.5+(.35*abs(math.sin(b*1.1))*math.exp(-b/2.) if b > 0 else 0); return Matrix.Translation((5*(1-q)**2, -4*(1-q)**2, TZ+h)) @ Matrix.Rotation(.10*(1-q), 4, 'Y')
        u = up(f); return Matrix.Translation((26*u**1.4, -16*u**1.3, TZ+70*u)) @ Matrix.Rotation(.35*min(u, 1), 4, 'Y')
    c = cup(); R0 = Matrix.Rotation(math.radians(120), 4, 'Z'); bake(c, FR, [way(f) @ R0 for f in FR], [f < 434 or again for f in FR])
    if not again and 400 < T1 and mid < 440: hand_shadow(FR, way)
    if again or mid < 412: steam(fn, FR, lambda f: (1-ramp(f, 402, 410)) if not again else smooth(ramp(f, PUT-2, PUT+16)))
    if T1 > 405 and not again: ink_mark(FR, RING)
    if abs(mid-WIPE) < 22: cloth_wipe(fn, FR, WIPE)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, thr=1.2, vig=.14, contrast=1.07, sat=1.03)
