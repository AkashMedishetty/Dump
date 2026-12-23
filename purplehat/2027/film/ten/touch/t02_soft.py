"""84-168: a field of flip sequins, white on one side, blue on the other. The d drops into it and a ring of them turns over and back. Then a hand strokes through: behind it they lie the other way round, a wide blue stroke with a soft edge."""
from ten.touch.things import *
from ten.touch.hand import turned as turned_hand
A = START['t02_soft']; BOUNCES = (4, 2); R = 1.0; PX_, PY_ = 1.62, 1.12; LAND = 3.; D_ = (9., 4.)
PATH = bez((-15, -26, 0), (-14, -12, 0), (-10, 6, 0), (0, 22, 0), (13, 33, 0), (17, 47, 0), (6, 58, 0), (-10, 60, 0), (-20, 74, 0), n=40)[:, :2]
def go(t): return 118*(.5*ramp(t, 10, 78)+.5*smooth(ramp(t, 8, 80)))
S_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))]
def on(s): return np.array([np.interp(s, S_, PATH[:, i]) for i in (0, 1)])
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(32); s_ = daylight(az=205, el=27, power=5.4, hex_='#FFE6C4', sky=.50, angle=.5); gobo(s_, (0, 26, 0), 120, (4, 6), (34., 34.), 2.2, 40, 9, 26, (4, 0), 400)
    nx, ny = 92, 164; X, Y = np.meshgrid((np.arange(nx)-nx/2)*PX_, -26+np.arange(ny)*PY_); X[1::2] += PX_/2; C = np.stack([X.ravel(), Y.ravel()], 1); n = len(C); g = np.random.default_rng(2); C = C+g.normal(0, .035, C.shape); m = 14; a = 2*math.pi*np.arange(m)/m; lx, ly = R*np.sin(a), R*(1-np.cos(a))                  # ly: how far from the thread
    tilt = np.radians(g.normal(0, 4.6, n)); roll = g.normal(0, .075, n); rest0, rest1 = np.radians(13+g.normal(0, 3.2, n)), np.radians(174+g.normal(0, 3.5, n))
    d2 = np.linalg.norm(C[:, None]-PATH[None, ::3], axis=2); k = d2.argmin(1); near = d2.min(1); s0 = S_[::3][k]; edge = g.random(n); tk = np.linspace(-10, 100, 1200); gk = np.array([go(t) for t in tk]); when = np.interp(s0+g.normal(0, .5, n), gk+np.arange(1200)*1e-6, tk)-1.0; turned = near < 6.1+1.7*g.normal(0, .5, n); bump = np.clip((9.6-near)/3, 0, 1)*(~turned)
    rr = np.hypot(C[:, 0]-D_[0], C[:, 1]-D_[1]); under = rr < 2.0
    def theta(t):
        u = np.clip((t-when-g0)/5.2, 0, 1); e = 1+2.2*(u-1)**3+1.2*(u-1)**2; e = np.where(u > 0, e, 0)*turned; w = t-LAND-rr/2.6; ring = np.where((w > 0) & (rr < 12.), np.sin(np.pi*np.clip(w/13., 0, 1))**.8*np.clip((12.5-rr)/3.5, 0, 1), 0)*(.92); tr = np.where(t > when, np.exp(-np.maximum(t-when, 0)/4.)*np.sin((t-when)*1.1)*.5*bump, 0); return rest0+(rest1-rest0)*np.clip(np.maximum(e, ring), 0, 1.06)+tr*1.2
    g0 = g.uniform(0, 1.6, n)
    def V(t):
        th = theta(t); c, s = np.cos(th)[:, None], np.sin(th)[:, None]; x = lx[None]+0*c; y = ly[None]*c; z = ly[None]*s+roll[:, None]*lx[None]*1.0; dip = -.35*np.exp(-(rr/2.4)**2)*ramp(t, LAND-1, LAND+1); return np.stack([C[:, :1]+x+tilt[:, None]*y, C[:, 1:]+y-tilt[:, None]*x, .05+z+dip[:, None]], -1).reshape(-1, 3)
    me = bpy.data.meshes.new('sequins'); fc = (np.arange(m)[None]+m*np.arange(n)[:, None]); me.from_pydata(V(T_(FR[0])).tolist(), [], fc.tolist()); me.update()
    mt, kk = fresh('t-sequin', '#FFFFFF', rough=.30, spec=.5, coat=.5, coat_rough=.12); b, N, K_, M, rng, noise, mix_, *_ = kk; geo = N('ShaderNodeNewGeometry'); K_(mix_(geo.outputs['Backfacing'], '#F4F6FA', '#1F5BF5'), b.inputs['Base Color']); K_(M('ADD', .12, M('MULTIPLY', geo.outputs['Backfacing'], .12)), b.inputs['Metallic']); K_(rng(geo.outputs['Random Per Island'], 0, 1, .16, .36), b.inputs['Roughness'])
    me.materials.append(mt); o = link(bpy.data.objects.new('sequins', me)); shape_anim(o, FR, [V(T_(f)) for f in FR]); mesh_obj('net', [(-200, -120, -.25), (200, -120, -.25), (200, 260, -.25), (-200, 260, -.25)], [(0, 1, 2, 3)], coat('t-net', '#D6DEEE', .8, .1), False)
    # the letter
    w = advance('d', SZ); ink = principled('t-ink', '#1B0850', rough=.42, spec=.4, coat=.3, coat_rough=.2); _, dl, *_ = solid('d', SZ, ink, DEP, .02)[0]; M_ = []
    for f in FR:
        t = T_(f); u = LAND-t; h = 7.*u+.35*u*u if t < LAND else 1.9*abs(math.sin((t-LAND)*.40))*math.exp(-(t-LAND)/3.4); q = max(u, 0) if t < LAND else 0; wob = 13*math.exp(-(t-LAND)/4.)*math.sin((t-LAND)*.8) if t > LAND else 0; M_.append(Matrix.Translation((D_[0], D_[1], .75+h)) @ Matrix.Rotation(math.radians(-24+14*q+.5*wob), 4, 'Z') @ Matrix.Rotation(math.radians(7+20*q+wob), 4, 'X') @ Matrix.Rotation(math.radians(-5+wob*.6), 4, 'Y') @ Matrix.Translation((-w/2, -SZ*.24, 0)))
    bake(dl, FR, M_)
    if FR[-1]-A > 6:
        def where(f):
            t = T_(f); s = go(t); p = on(s+1.5); q = on(s+6); d = q-on(s-2); dr = math.degrees(math.atan2(d[1], d[0])); yaw = 66+.42*(dr-80); inn = 1-smooth(ramp(t, 5, 13)); up = 7.*inn+.12*math.sin(t*.7); return at_tip(STROKE, turned_hand(yaw, -9+8*inn, -5), (p[0]-1.6+12*inn, p[1]-5*inn, .55+up), 'M', .9, .60)
        Hand(FR, lambda f: STROKE, where, 3, vis=lambda f: T_(f) > 4)
    global WHERE; WHERE = dict(d=(dl, (w/2, 1, 0)))
    pc = path_cam([(-3, (9.6, -7., 19.), (9.0, 3.6, 0.), -16., 34, 8.), (4, (8.8, -9., 17.), (8.8, 3.8, 0.), -9., 34, 8.), (13, (6., -19., 21.), (4., 3.6, 0.), -3., 33, 9.), (22, (-6., -31., 23.), (-7., 0., 0.), 2., 34, 9.)])
    ease = [np.mean([np.r_[on(go(t+q)), 0] for q in (-7, -4, -1, 2, 5)], 0) for t in range(-6, 100)]
    def fn(f):
        t = T_(f); k = pc(t); c = np.array([np.interp(t, range(-6, 100), [e[i] for e in ease]) for i in range(3)]); u = smooth(ramp(t, 11, 30)); v = smooth(ramp(t, 52, 74)); w = smooth(ramp(t, 70, 86)); lo = c+[-9.+13*v, -27+17*v, 19.+22*v]; at = c+[-.5-5*v, 2.5-4*v, -3.*(1-v)]; lo = lo*(1-w)+np.array([11., 28., 13.])*w; at = at*(1-w)+np.array([13., 34., 0])*w
        q = lambda a, b: tuple(np.array(a)*(1-u)+b*u); k['loc'], k['at'] = q(k['loc'], lo), q(k['at'], at); k['roll'] += u*(5*math.sin((t-24)*.09)-8*v); k['lens'] = mix(k['lens'], 32, u); p = on(go(t)); h = u*(1-w); k['focus'] = tuple(np.array(k['at'])*(1-h)+np.array([p[0], p[1]-1, 1.2])*h); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, thr=1.1, vig=.13, contrast=1.10, sat=1.03)
