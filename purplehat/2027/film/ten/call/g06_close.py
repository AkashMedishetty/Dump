"""416-520: close call. A cup of tea goes over, above the printed programmes. The film holds its breath; the lens walks round. Then the cord of the telephone has the cup by its handle, and everything goes back where it was."""
from ten.call.things import *
A = START['g06_close']; BOUNCES = (5, 2); TIP = 12; HOLD = (24, 52); BACK = 72                                                         # the cup goes; time stands; upright again
CUPX = Vector((3., 2., 0)); CR, CHH = 4.1, 7.4
def clock_(t):
    """Film time to cup time: slower and slower, a stop, and backwards."""
    if t < HOLD[0]: u = ramp(t, TIP, HOLD[0]); return 1-(1-u)**1.7
    if t < HOLD[1]: return 1.+.05*math.sin((t-HOLD[0])*.12)
    return 1-quint(ramp(t, HOLD[1], BACK))
def spill(u, m4, n=64, m=30):
    """The tea leaving the cup: it lies on the lower lip, runs out over it, flies in a throw, thins, and ends in a fat drop. u: 0 nothing, 1 the still; m4: where the cup is."""
    L_ = clamp(u, 0, 1.06); ax = m4.to_3x3() @ Vector((0, 0, 1)); o = m4 @ Vector((1.45, 0, CHH)); d0 = (ax*(1-.75*L_)+Vector((.915, 0, .40))*.75*L_).normalized(); P = [m4 @ Vector((.75, 0, 4.3)), m4 @ Vector((1.2, 0, 5.9)), o]
    for s in np.linspace(0, 1, 13)[1:]: x = 16.5*s; P.append(o+d0*x+Vector((0, 1.5*math.sin(s*4.)*s, -.043*x*x*L_)))
    P = np.array(bez(*[tuple(q) for q in P], n=10)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; end = 1.4+(d[-1]-1.4)*L_**1.1; q = end*(1-(1-np.linspace(0, 1, n))**1.25); P = np.stack([np.interp(q, d, P[:, i]) for i in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9
    B = np.array([0, 1., 0]); U = np.cross(T, B); U /= np.linalg.norm(U, axis=1)[:, None]+1e-9; e = end-q; k = np.sqrt(np.clip(1-(1-np.clip(e/1.7, 0, 1))**2, 0, 1)); fat = np.exp(-((e-1.8)/1.35)**2)*L_
    h = (np.interp(q, [0, 3.1, 5.2, 8, 12, 20], [2.2, 2.15, 1.75, 1.22, .92, .78])*(.45+.55*L_)+.85*fat+.35*np.exp(-((e-7.2)/1.6)**2)*L_)*k; w = (np.interp(q, [0, 3.1, 5.2, 8, 12, 20], [3.2, 3.15, 2.6, 1.85, 1.2, .85])*(.45+.55*L_)+.80*fat+.45*np.exp(-((e-7.2)/1.6)**2)*L_)*k
    g = np.linspace(0, 2*np.pi, m, endpoint=False); f_ = smooth_(np.clip((q-3.2)/3., 0, 1))[:, None]; wob = 1+f_*(.10*np.sin(3*g[None]+q[:, None]*.62)+.055*np.sin(5*g[None]-q[:, None]*.95)); V = P[:, None]+(h[:, None]*wob*np.cos(g)[None])[..., None]*U[:, None]+(w[:, None]*wob*np.sin(g)[None])[..., None]*B[None, None]
    return V.reshape(-1, 3), [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n-1) for j in range(m)]
def smooth_(x): return x*x*(3-2*x)
DROPS = [(19.6, 1.2, -4.2, .62), (21.4, -.8, -6.8, .40), (15.2, 3.4, 2.4, .46), (17.8, -2.8, .6, .34), (10.6, -3.2, 4.0, .30), (22.6, 2.6, -8.4, .26), (12.8, 4.4, 4.8, .22), (24.0, .6, -10.2, .20), (8.2, 3.6, 5.2, .26), (20.4, 4.0, -1.8, .24)]
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=138, el=34, power=5.4, hex_='#FFE7C6', angle=.5); gobo(s_, (10, 0, 6), 150, (3, 3), (34., 38.), 2.2, 34, 4, 24, (0, 0), 600); mesh_obj('desk', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], paper('g-table', '#FBFBFA', '#F3F2EF', scale=.4), False)
    tea = principled('g-tea', '#B8733A', rough=.06, spec=.6, coat=1., coat_rough=.02, sss=.0) if False else coat('g-tea', '#B06A32', .08, .02, spec=.6); cp = coat('g-cup', '#F7F8FC', .16, .02, spec=.5); b = blue()
    # what must not get wet: three stacks of programmes
    from room.kit import solid_text
    cv = coat('g-cover', '#1C55EE', .55, .04, spec=.2); ink = principled('i-ink', '#FFFFFF', rough=.5); pg = principled('g-pages', '#F4F4F1', rough=.8)
    for x, y, a, n in ((21.5, -1.5, -8, 3), (38.5, 7, 5, 6), (35., -18, -16, 3)):
        for i in range(n): g = empty('prog', (x+(hash1(i, x)-.5)*.6, y+(hash1(i, y)-.5)*.6, .04+i*.95)); g.rotation_euler = (0, 0, math.radians(a+(hash1(i, a)-.5)*5)); rbox('pages', 14.4, 20.4, .72, .05, pg, 2, loc=(0, 0, .45), parent=g); rbox('cover', 14.8, 21., .10, .05, cv, 2, loc=(0, 0, .86), parent=g); rbox('cover', 14.8, 21., .10, .05, cv, 2, loc=(0, 0, .05), parent=g)
        k = 6.4/LOGO['w']; [mesh_obj('mark', [(px, py, .925) for px, py in V], [tuple(q) for q in Fc], ink, False, g) for V, Fc, kind in flat_mark(6.4, 0, 2.6)]; text('Programme', 1.65/TYPE_K, ink, (0, -3.2, .925), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., 'CENTER', g); text('12.03.27', 1.0/TYPE_K, ink, (0, -5.4, .925), (0, 0, 0), 'AnekLatin-ExpandedMedium', 0., 'CENTER', g)
    # saucer, cup, handle (towards -x), tea in the cup
    sc = turned_('saucer', [(0, .3), (3.2, .3), (3.5, .55), (6.6, 1.35), (7.0, 1.45), (7.05, 1.3), (6.6, 1.1), (3.6, .1), (3.0, 0), (0, 0)], cp, 120, None, (CUPX.x, CUPX.y, .02)); cu = empty('cup'); turned_('cup', [(0, .35), (1.9, .35), (2.1, 0), (2.4, 0), (2.5, .5), (3.4, 1.9), (3.95, 4.2), (CR, CHH), (CR-.12, CHH+.10), (CR-.26, CHH), (3.65, 4.3), (3.1, 2.2), (2.2, 1.0), (0, .8)], cp, 120, cu); H_ = bez((-3.95, 0, 6.2), (-5.4, 0, 6.6), (-6.5, 0, 5.4), (-6.2, 0, 3.7), (-4.9, 0, 2.7), (-3.55, 0, 2.6), n=12); tube('handle', H_, .42, cp, 20, 8, cu)
    band_ = turned_('line', [(3.985, 5.7), (4.0, 5.72), (4.03, 6.1), (4.02, 6.12)], b, 120, cu); M, U_ = [], []; pv = Vector((2.4, 0, 0))                                         # it goes over its right foot edge
    for f in FR: t = T_(f); u = clock_(t); U_.append(u); a = 74*u; wob = 2.6*math.sin((t-BACK)*.9)*math.exp(-(t-BACK)/6.)*(t > BACK)+1.5*math.sin(t*1.7)*ramp(t, 4, TIP)*(t < TIP); M.append(Matrix.Translation(CUPX+Vector((-1.5*u, 0, .36+8.2*u))) @ Matrix.Translation(pv) @ Matrix.Rotation(math.radians(a+wob), 4, 'Y') @ Matrix.Translation(-pv))
    bake(cu, FR, M); lv = turned_('tea', [(0, 0), (3.72, 0)], tea, 90, cu, (0, 0, 5.6)); Sh = [spill(u, mm) for u, mm in zip(U_, M)]; sp = mesh_obj('spill', Sh[0][0], Sh[0][1], tea, True)
    if len(FR) > 1: shape_anim(sp, FR, [q[0] for q in Sh])
    lip = [M[i] @ Vector((CR-.9, 0, CHH-1.0)) for i in range(len(FR))]; bake_vis(sp, FR, [u > .02 for u in U_])
    for i, (x, y, z, r) in enumerate(DROPS):
        o = ball('drop', r, tea, (0, 0, 0), 28); o.scale = (1.25, 1, .9); bake(o, FR, [Matrix.Translation(p+Vector((x*u, y*u, z*u**1.5))) @ Matrix.Rotation(.3+i, 4, 'Y') @ Matrix.Diagonal((1.2, 1, .92, 1)) @ Matrix.Scale(max(.001, clamp((u-.35)*2.2)), 4) for p, u in zip(lip, U_)]); bake_vis(o, FR, [u > .36 for u in U_])
    # the cord: from the left it throws a loop round the handle and pulls
    ways = {}
    for f, mm in zip(FR, M):
        t = T_(f); h = mm @ Vector((-6.4, 0, 4.6)); e = out3(ramp(t, 40, 52)); g_ = 1-ramp(t, 82, 98); tip = Vector((-46, -26, 26)).lerp(h, e*smooth(g_) if t > 82 else e); pull = 1.8*kick2(t, 52, 4.); lo = [tuple(tip+Vector((1.5*math.cos(q), 1.9*math.sin(q), .4+.5*q-1.6))) for q in np.linspace(math.pi*.9, math.pi*.9+2*math.pi*1.35, 12)]; st_ = [(-80, -34, 14+pull), (-56, -24, 17+pull), tuple(Vector((-34, -12, 13)).lerp(tip, .35)), tuple(tip+Vector((-6.5, -2.0, 1.2)))]; ways[f] = np.array(way__(st_+lo))
    cd = cord('cord', blue('g-cord'), FR, ways, turns=150, r=.55, wire=.19, ends=2.); bake_vis(cd, FR, [T_(f) > 38 for f in FR])
    area('strip', (-50, 50, 50), (8, 0, 6), 12, 9000., '#FFFFFF', 90); area('gold', (60, -40, 30), (8, 0, 6), 20, 8000., '#FFC27A'); C0 = Vector((11., 0, 7.))
    def orb(az, el, d, dz=0.): a, e = math.radians(az), math.radians(el); return tuple(C0+Vector((math.cos(a)*math.cos(e)*d, math.sin(a)*math.cos(e)*d, math.sin(e)*d+dz)))
    pc = path_cam([(-3, orb(-112, 20, 44), (4., 1., 5.), 8., 40, 7.1, (3, 2, 6.)), (TIP, orb(-104, 16, 46), (6., 1., 5.), 3., 40, 7.1, (4, 2, 6.)), (HOLD[0], orb(-92, 10, 48), (12.0, 0, 7.4), -5., 40, 8., (10, 1, 8.)), (38, orb(-58, 12, 48), (12., 0, 7.0), -11., 40, 8., (12, 1, 8.)), (HOLD[1], orb(-34, 22, 50), (11., 0, 5.4), -9., 40, 8., (10, 1, 8.)), (BACK, orb(-58, 26, 54), (8., 0, 1.6), 2., 40, 8., (5, 1, 6.)), (90, orb(-78, 24, 50), (6., 0, .8), 3., 42, 8., (4, 1, 6.)), (107, orb(-92, 34, 38), (3., 1, 3.), 8., 42, 8., (3, 2, 6.))]); Cam(cam, lambda f: pc(T_(f)), FR); lift(cam, FR, lambda f: .03); return None, lambda f: dict(bloom=.07, vig=.14, contrast=1.09, sat=1.03)
def way__(P): return [tuple(p) for p in bez(*P, n=14)]
def kick2(t, h, d): return math.exp(-(t-h)/d) if t >= h else 0.
