"""78-150: two's company. The two glasses touch. Slow motion: water stands up out of them, a slice of lime and mint go with it, and a ring of light runs through the cut."""
from ten.company.things import *
import numba as nb
A = START['c02_two']; BOUNCES = (4, 2); HIT = 13; SLOW = 13.; TH = 10.5; BX = HG*math.sin(math.radians(TH))+4.12*math.cos(math.radians(TH))-.02; ZT = 3.
def drops():
    """The water that leaves the glasses: strings of parcels, each on its own throw. start, speed (cm/s), size, moment it leaves (s)."""
    g = np.random.default_rng(11); P, W, R, T = [], [], [], []
    def jet(p, v, n, r, spread, late=0.):
        for i in range(n): u = i/max(1, n-1); P.append(np.array(p)+g.normal(0, .10, 3)); W.append(np.array(v)*(1-.52*u)+g.normal(0, spread, 3)); R.append(r*(1.05-.42*(1-u))*g.lognormal(-.12, .32)); T.append(late+.012*u)
    z = ZT+HG-1.6
    for sd in (-1, 1):
        for a, up, out, n, r in ((0, 172, 16, 30, .46), (.5, 150, 34, 26, .40), (-.55, 158, 30, 26, .42), (1.25, 122, 44, 20, .34), (-1.2, 128, 46, 20, .36), (2.2, 84, 46, 14, .30), (-2.3, 92, 40, 14, .30)):
            x, y = -sd*math.cos(a), math.sin(a); jet((sd*(4.0-1.67)+x*2.9, y*2.9, z), (x*out*.75-sd*4, y*out-10, up), n, r, 5.5)
    for i in range(46): a = g.uniform(0, 6.28); sp = g.uniform(25, 95); P.append(np.array([g.normal(0, 1.4), g.normal(0, 1.6), z+1.4])); W.append(np.array([math.cos(a)*sp, math.sin(a)*sp-22, g.uniform(70, 205)])); R.append(g.uniform(.10, .24)); T.append(g.uniform(0, .02))
    return np.array(P), np.array(W), np.array(R), np.array(T)
@nb.njit(fastmath=True)
def splat(F, P, R, o, h):
    nz, ny, nx = F.shape
    for i in range(len(P)):
        r = R[i]*2.1; c = (P[i]-o)/h; k = r/h
        for z in range(max(0, int(c[2]-k)), min(nz, int(c[2]+k)+2)):
            for y in range(max(0, int(c[1]-k)), min(ny, int(c[1]+k)+2)):
                for x in range(max(0, int(c[0]-k)), min(nx, int(c[0]+k)+2)):
                    d = ((x-c[0])**2+(y-c[1])**2+(z-c[2])**2)/(k*k)
                    if d < 1: F[z, y, x] += (1-d)**3
def liquid(t, D, h=.105):
    """The skin of the water at t seconds after the touch."""
    from skimage.measure import marching_cubes
    P, W, R, T = D; u = np.maximum(t-T, 0); ok = t > T; X = P+W*u[:, None]+np.array([0, 0, -490.])*(u**2)[:, None]; grow = np.minimum(1, u/.02); ok &= X[:, 2] > ZT+4.
    if ok.sum() < 3: return None
    X, r = X[ok], (R*grow)[ok]; X = np.clip(X, (-24, -20, 0), (24, 14, 44)); o = X.min(0)-1.2; n = np.ceil((X.max(0)+1.2-o)/h).astype(int); F = np.zeros((n[2], n[1], n[0]), np.float32); splat(F, X, np.maximum(r, h*1.1), o, h); v, f, *_ = marching_cubes(F, .42); return v[:, ::-1]*h+o, f
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); deep_rays(8, 8); s = daylight(az=212, el=30, power=6.6, hex_='#FFF0DC', sky_hex='#7FA6FF', sky=.40, angle=.45); gobo(s, (3, 60., 20.), 200, (4, 4), (40., 44.), 2.6, 30, 5, 30, (-20, 10), 700)
    mesh_obj('wall', [(-700, 118, -80), (700, 118, -80), (700, 118, 700), (-700, 118, 700)], [(0, 1, 2, 3)], coat('c-wall', '#1F5BEA', .7, .06, spec=.2), False); round_cloth(43., 34., linen('c-linen1', crease=26., wrinkle=1.)); wd = window_card((-34, -46, 46), (0, 0, 13), 44, 60, 9.)
    sec = lambda t: max(0, t-HIT)/24/SLOW*(1+.9*smooth(ramp(t, 52, 72))); amp = lambda t: math.exp(-max(0, t-HIT)/16.) if t >= HIT else 0
    G = []
    for sd in (-1, 1):
        g = tumbler((0, 0, 0), rot=.2*sd, water=6.7); M = []
        for f in FR:
            t = T_(f); u = 1-out3(ramp(t, -6, HIT)) if t < HIT else 0; gap = 4.2*(1-in2(ramp(t, -8, HIT)))+.9*out3(ramp(t, HIT, 60))+.10*amp(t)*math.sin((t-HIT)*1.5); th = TH-5*(1-in2(ramp(t, -8, HIT)))-4*smooth(ramp(t, HIT, 58))+1.1*amp(t)*math.sin((t-HIT)*1.1); M.append(Matrix.Translation((sd*(BX+gap), 0, ZT-1.2*u)) @ Matrix.Rotation(-sd*math.radians(th), 4, 'Y') @ Matrix.Rotation(.2*sd, 4, 'Z'))
        bake(g, FR, M); G.append(g); throw(s, (sd*BX+5.2, 3.2, 0), lift=0.)
    ring_of_light(FR, lambda f: 10.5-(T_(f)-HIT)*.62, lambda f: 1.7*math.exp(-(T_(f)-HIT)/9.) if T_(f) >= HIT else 0.)
    D = drops(); w = water_mat(); blob = mesh_obj('splash', [(0, 0, -50), (1, 0, -50), (0, 1, -50)], [(0, 1, 2)], w, True); blob.visible_shadow = False
    def each(f):
        q = liquid(sec(T_(f)), D); old = blob.data; me = bpy.data.meshes.new('splash')
        if q is not None: v, fc = q; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(fc.size); me.loops.foreach_set('vertex_index', fc[:, ::-1].astype(np.int32).ravel()); me.polygons.add(len(fc)); me.polygons.foreach_set('loop_start', np.arange(0, fc.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(fc), bool)); me.update(); me.validate()
        me.materials.append(w); blob.data = me; bpy.data.meshes.remove(old)
    def fly(o, p, v, spin, r0):
        M = []
        for f in FR: u = sec(T_(f)); M.append(Matrix.Translation(Vector(p)+Vector(v)*u+Vector((0, 0, -490*u*u))) @ Matrix.Rotation(r0[0]+spin[0]*u, 4, 'X') @ Matrix.Rotation(r0[1]+spin[1]*u, 4, 'Y') @ Matrix.Rotation(r0[2], 4, 'Z'))
        bake(o, FR, M, [T_(f) >= HIT-1 for f in FR])
    z = ZT+7.; fly(lime(), (-2.6, -.4, z), (-3, -14, 176), (9, 5), (1.0, .3, 0)); fly(mint(2.7, 1), (2.4, -1, z), (12, -20, 170), (10, 7), (.7, .4, .5)); fly(mint(2.2, 2), (3.4, .8, z), (34, 6, 150), (-9, 8), (.2, .9, 2.)); fly(mint(2.0, 3), (-3.4, 1, z), (-36, -4, 158), (7, -11), (1.2, .1, 4.)); fly(mint(1.7, 4), (.3, 0, z+1), (4, 14, 196), (12, 5), (.4, 1., 1.))
    global WHERE; WHERE = dict(touch=(blob, (0, 0, ZT+HG-.3)))
    area('front', (-40, -90, 60), (0, 0, 6), 60, 26000., '#DCE8FF'); area('rim', (50, 60, 40), (0, 0, 14), 30, 30000., '#FFD9A6')
    cam_ = path_cam([(-3, (1.4, -23., 11.2), (.3, 0, 9.6), -4., 46, 9., (0, -3.6, 12.)), (HIT, (1.2, -29., 11.), (0, 0, 9.8), 0., 46, 9., (0, -2.6, 12.)), (30, (-6., -31., 9.6), (0, 0, 11.4), 3., 44, 9., (0, -2., 14.)), (50, (-15., -29., 9.8), (0, 0, 12.2), 4., 43, 9., (0, -1., 14.)), (62, (-19., -25., 10.8), (0, 0, 12.), 3., 43, 9., (0, -1., 13.)), (75, (-17., -14., 14.), (0, 2, 10.), -6., 43, 9., (0, 0., 11.))])
    Cam(cam, lambda f: cam_(T_(f)), FR); return each, lambda f: dict(bloom=.10, vig=.12, contrast=1.10, sat=1.04)
