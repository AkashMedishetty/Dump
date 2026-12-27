"""828-912. Everything the year has thrown at us goes into the black hole, one thing after the other, and we fly behind it. The rubber duck goes last, and has something to say about it.
The things come from Cycles, the hole and the light that bends round it from kerr.py: every ray is followed through curved space."""
from ten.small.crew import *
from ten.small.gale import wet
from ten.small import kerr as BH
A = START['s11_hole']; T_ = lambda f: f-A; CLEAR = True; BOUNCES = (4, 2, 3, 3, 8); SPP = 1.
WAY = ((-3, 46., 15., -98., 25., -17., -5.), (20, 34., 12.5, -92., 25., -12., -3.4), (46, 20., 9.5, -74., 24., 2., -1.6), (66, 11.5, 8., -44., 22., 16., -.4), (78, 6.2, 7., -14., 20., 30., 0.), (84, 3.1, 6., 6., 18., 40., 0.), (88, 2.2, 6., 14., 17., 46., 0.))       # t, how far, how high (deg), round (deg), mm, roll, looks at z
def way(f): t = T_(f); return [float(spline(t, [(p[0], p[i]) for p in WAY])) for i in range(1, 7)]
def eye_(f): d, el, az, lens, roll, z = way(f); e, a = math.radians(el), math.radians(az); return Vector((d*math.cos(e)*math.cos(a), d*math.cos(e)*math.sin(a), d*math.sin(e))), Vector((0, 0, z)), lens, roll
def frame_(f):
    """The lens as axes: right, up, forward."""
    C, a, lens, roll = eye_(f); F = (a-C).normalized(); R = F.cross(Vector((0, 0, 1))).normalized(); return C, R, R.cross(F), F
class River:
    """Small things on their way in: the closer, the faster and the thinner."""
    def __init__(s, seed, n, r0, a0, turns, thick, rise, size, mat, v):
        g = np.random.default_rng(seed); s.u0 = g.random(n); s.k = (r0, 2.6, math.radians(a0), turns, thick, rise, size, v); s.g = g.normal(size=(n, 3)); s.h = g.normal(size=(n, 3)); s.s = g.uniform(.5, 1.5, n); c = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]]); s.o = np_mesh('river', np.zeros((n*6, 3)), (c[None]+np.arange(n)[:, None, None]*6).reshape(-1, 3), mat); s.o.visible_shadow = False
    def lay(s, t):
        r0, r1, a0, turns, thick, rise, size, v = s.k; u = ((s.u0-t*v) % 1.)**.75; r = r1+(r0-r1)*u; a = a0+turns*2*math.pi*(np.log(r0/r)/np.log(r0/r1))+t*.012; w = thick*(.10+u**1.2); P = np.stack([r*np.cos(a), r*np.sin(a), rise*u], 1)+s.g*w[:, None]*np.array([1, 1, .55]); T = np.stack([-np.sin(a)-.45*np.cos(a), np.cos(a)-.45*np.sin(a), 0*a-.01], 1); T /= np.linalg.norm(T, axis=1)[:, None]; R = np.cross(T, s.h); R /= np.linalg.norm(R, axis=1)[:, None]; S = np.cross(T, R); c = np.array([[-1, 0, 0], [0, -1, 0], [1, 0, 0], [0, 1, 0], [0, 0, .35], [0, 0, -.35]]); z = size*(.35+u)*s.s; q = 1+9*(1-u)**2; V = P[:, None]+(T[:, None]*(c[None, :, :1]*q[:, None, None])+R[:, None]*c[None, :, 1:2]*.42+S[:, None]*c[None, :, 2:3])*z[:, None, None]; put_at(s.o, V.reshape(-1, 3))
def falls(root, FR, t0, dur, x, y, spin, size, end=2.0, look=False):
    """A thing comes from behind the lens, overtakes us and falls in; near the end it is drawn out like a thread. (Its way is laid out in the picture, so it never leaves it.)"""
    g = np.random.default_rng(int(t0*7+x*31) % 9973); ax = Vector(g.normal(size=3)).normalized(); q0 = Quaternion(Vector(g.normal(size=3)).normalized(), g.uniform(0, 6)); sw = 1.5 if x > 0 else -1.5
    for f in FR:
        t = T_(f); k = (t-t0)/dur; on = 0 <= k <= 1.
        for c in [root]+list(root.children_recursive): c.hide_render = not on; c.keyframe_insert('hide_render', frame=f)
        k = min(max(k, 0.), 1.); C, R, U, F_ = frame_(f); D = C.length; e = .26*k+.74*k**2.6; a = sw*k**2.2; xx, yy = x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a); z = -.5+(D-end+.5)*e; w = 1.+z*.30*(1-e)**1.5; H = C+F_*z; H = H.lerp(C+(-C).normalized()*(D-end), smooth(e)); p = H+(R*xx+U*yy)*w*(1-e)**.8
        d = (-p).normalized(); st = 1+6.*max(0., (k-.80)/.20)**2; size_ = size*(1-.93*smooth(ramp(k, .72, 1.))); q = q0 @ Quaternion(ax, math.radians(spin*t)); q = (Matrix((R, F_, U)).transposed() @ Matrix.Rotation(math.radians(mix(-68, 16, ramp(k, .05, .80))), 3, 'Z') @ Matrix.Rotation(math.radians(mix(-26, 20, k)), 3, 'Y')).to_quaternion() if look else q; o1 = d.orthogonal().normalized(); o2 = d.cross(o1); M = Matrix.Scale(st, 3, d) @ Matrix.Scale(1/st**.5, 3, o1) @ Matrix.Scale(1/st**.5, 3, o2) @ q.to_matrix() @ Matrix.Scale(size_, 3); root.matrix_world = Matrix.Translation(p) @ M.to_4x4(); root.rotation_mode = 'QUATERNION'; L, Q, S = root.matrix_world.decompose(); root.location, root.rotation_quaternion, root.scale = L, Q, S; [root.keyframe_insert(a_, frame=f) for a_ in ('location', 'rotation_quaternion', 'scale')]
def bring(ids, name): r = empty(name); [(o.modifiers.clear() if len(o.modifiers) else None, link(o, r)) for i in ids for o in model(i).values() if o.type == 'MESH' and not ('LOD' in o.name and 'LOD0' not in o.name and 'LOD1' not in o.name)]; return r
def build(F):
    FR = list(F); cam = begin(25); cam.data.clip_start = .01; cam.data.clip_end = 900; world('#0A1430', None, .03); S = BH.stars(); L = []
    if T_(FR[0]) < 62:
        from ten.small.s06_moon import orion
        from ten.small.s06_caps import cap, tassel
        g = np.random.default_rng(7); L.append((bring(['dutch_ship_large_01'], 'ship'), -14, 52, 1.5, -.5, 1.0, .135)); b = empty('ballr'); leather_ball(n=120).parent = b; L.append((b, 6, 40, -1.0, .55, 5., 6.2)); u1 = umbrella('u1', '#0E58F2'); L.append((u1, 14, 40, 1.25, .75, 3., 1.35)); L.append((bring(['Rockingchair_01'], 'ch1'), 20, 36, -1.1, -.45, 2.4, .98)); L.append((bring(['vintage_pocket_watch'], 'wa'), 38, 32, 1.0, -.55, 3.2, 17.)); c1 = empty('sp'); orion().parent = c1; L.append((c1, 28, 36, .9, .85, 1.2, .125)); bk, _ = bicycle(); b2 = empty('bk'); bk.parent = b2; bk.location = (-.5, 0, -.45); L.append((b2, 46, 28, -.85, .30, 3.4, .92))
        for i in range(7): c = cap('#0E58F2' if i % 2 else '#E8B021'); tassel(c, g, '#0E58F2' if i % 2 else '#E8B021'); L.append((c, 2+7.5*i, 36-1.5*i, g.uniform(-1.7, 1.7), g.uniform(-1., 1.3), 6., 2.3))
        for i, q in enumerate(paper(16, ((0, 0), (0, 0), (0, 0)), 4)): e = empty('pa'); q.parent = e; q.location = (0, 0, 0); L.append((e, -8+3.6*i, 38-i*.8, g.uniform(-1.6, 1.6), g.uniform(-1.1, 1.3), 8., 1.6))
    d = empty('duck'); k = list(model('rubber_duck_toy').values())[0]; k.modifiers.clear(); link(k, d); sb = k.modifiers.new('s', 'SUBSURF'); sb.levels = sb.render_levels = 1; wet(k.data.materials[0], .8, .08); L.append((d, 47, 36.5, 2.0, -.75, 4.2, 7.2, 2.0, True))
    [falls(r, FR, *a) for r, *a in L]; sand, spray, pet = principled('sandg', '#C9A070', rough=.9, emit=.03), principled('spray', '#BFE4F0', rough=.1, spec=.8, emit=.06), principled('petal', '#FF7A14', rough=.6, emit=.05); R_ = [River(1, 70000, 26., -150, .70, 1.5, -3.6, .0075, sand, .010), River(2, 60000, 30., 150, .62, 1.7, -.8, .0075, sand, .009), River(3, 40000, 26., -118, .70, 1.8, -4.8, .007, spray, .011), River(4, 9000, 27., -140, .66, 2.4, -4.2, .024, pet, .010)]
    l = bpy.data.lights.new('disc', 'AREA'); l.shape = 'DISK'; l.size = 5; l.energy = 26000; l.color = lin('#B4D2FF'); o = link(bpy.data.objects.new('disc', l)); o.visible_camera = False; ke = area('key', (0, 0, 9), (0, 0, 0), .5, 900, '#FFF2DF')
    for f in FR: C, Rr, U, F_ = frame_(f); o.location = (0, 0, .4); l.energy = 26000*(1-.72*ramp(T_(f), 62, 78)); l.keyframe_insert('energy', frame=f); aim(o, C); o.keyframe_insert('rotation_quaternion', frame=f); ke.location = C+Rr*3.6+U*2.6-F_*.8; aim(ke, C+F_*3.4); ke.data.energy = 900; ke.keyframe_insert('location', frame=f); ke.keyframe_insert('rotation_quaternion', frame=f)
    def fn(f): C, a, lens, roll = eye_(f); return dict(loc=tuple(C), at=tuple(a), lens=lens, roll=-roll, fstop=22., focus=(0, 0, 0))
    Cam(cam, fn, FR)
    def each(f): [r.lay(T_(f)) for r in R_]
    def pre(X, f): d, el, az, lens, roll, z = way(f); H, W = X.shape[:2]; B = BH.view(W, H, d, el, az, lens, -roll, (0, 0, z), 3.+T_(f)/24.*1.6, False, k_sky=.8, sky=S); return B*(1-X[..., 3:])+X[..., :3]
    return each, lambda f: dict(HARD, ev=.12, pre=pre, bloom=.05, thr=1.4)
