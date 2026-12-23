"""440-520. deadline. Three seconds before the doors open, time stops. Chairs, badges, tea, paper, microphones hang in the sunlit hall while the lens flies between them, up to the clock. Tick. Tick. Tick. Then everything lands at once, exactly where it belongs."""
from line.props import *
from remember.hero import parts, pose
from remember.things import NAME as WHO
A = START['l11_dead']; BOUNCES = (6, 2); LAND = 70; CK = Vector((0, 235, 300)); TBL = (-235., 76.)                       # the table's middle (y) and height
def splash(seed=1, L_=17.):
    """A tongue of tea that has left its glass: drops that hang together."""
    from skimage.measure import marching_cubes
    g = np.random.default_rng(seed); h = .28; lo = np.array([-7., -7., 0.]); n = (50, 50, 88); X = np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)], indexing='ij'), -1); D = np.full(n, 9.); sm = lambda a, b, k: np.minimum(a, b)-np.maximum(k-np.abs(a-b), 0)**2/(4*k); p = np.array([0., 0, 1.5]); d = np.array([.12, 0, 1.])
    for i in range(20): r = 2.5*(1-i/24.)**1.4+.22; D = sm(D, np.linalg.norm(X-p, axis=-1)-r, 1.2); d = d+g.normal(0, .22, 3)*[1, 1, .3]; d /= np.linalg.norm(d); p = p+d*.98
    for i in range(16): q = p*g.uniform(.45, 1.25)+g.normal(0, 1.6, 3); D = sm(D, np.linalg.norm(X-q, axis=-1)-g.uniform(.25, .8), .5)
    V, F, *_ = marching_cubes(D, 0., spacing=(h,)*3); return V+lo, F[:, ::-1]
def build(F):
    FR = list(F); T_ = lambda f: f-A; w = World('white', (), ring=False, lit=(0, -60), az=58., el=36., back=620., power=8.2, sky=.44, sun_hex='#FFE3B8'); cam = w.cam; cam.data.clip_start = 1.; C = w.C; g = np.random.default_rng(21); R_ = lambda: Quaternion(Vector(g.normal(0, 1, 3)).normalized(), g.uniform(.4, 2.6))
    def fall(o, home, away, spin, delay=0., n0=6.):
        """Hangs at 'away', and lands on 'home' at LAND."""
        a, q0 = Vector(away), home.to_quaternion(); q1 = spin @ q0; h = home.to_translation(); MM = []
        for f in FR:
            t = T_(f); u = ramp(t, LAND-n0, LAND+delay); e = u**2.1; p = a.lerp(h, 1-(1-min(1, u*1.15))**2); p.z = a.z+(h.z-a.z)*e; fl = .6*math.sin(t*.05+a.x)*(1-u); b = abs(math.sin((t-LAND-delay)*.8))*math.exp(-(t-LAND-delay)/1.8)*2.4 if t > LAND+delay else 0; MM.append(Matrix.LocRotScale(p+Vector((0, 0, fl+b)), q1.slerp(q0, min(1, u*1.12)), home.to_scale()))
        bake(o, FR, MM)
    # fifteen chairs
    M = w.M; mats = (C['main'], M['blue'], C['foot'], C['main']); ms = []
    for n, (V, Fc, mi) in zip('ABS', parts()): o = mesh_obj('h'+n, V, Fc, mats); o.data.polygons.foreach_set('material_index', mi); ms.append(link_out(o))
    for r in range(3):
        for c in range(5):
            x, y = (c-2)*62., -70+r*104.; root = empty('chair'); q = pose(.0)
            for me, m in zip(ms, q): link(bpy.data.objects.new('p', me), root).matrix_basis = m
            home = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi, 4, 'Z'); aw = (x*1.35+g.normal(0, 26)+(34 if x >= 0 else -34), y+g.normal(0, 46), 95+g.uniform(0, 210)); aw = (aw[0], min(aw[1], 96.), min(aw[2], 300.)) if aw[1] < 40 else (math.copysign(max(74., abs(aw[0])), aw[0]), aw[1], min(aw[2], 225.)); fall(root, home, aw, R_(), .25*((c+r) % 3))
            k = card(WHO[(5*r+c)*2 % len(WHO)], 'Speaker' if (r+c) % 4 == 0 else 'Delegate', C); lan = principled('l-lanyard', '#2563EB', rough=.6, spec=.2); a0 = g.uniform(0, 6.28); B = bez((0, 13.6, .2), (-2., 19., 2+g.normal(0, 2)), (-7., 27+g.normal(0, 3), 4+g.normal(0, 3)), (0, 37+g.normal(0, 3), g.normal(0, 5)), (8., 27., -3+g.normal(0, 3)), (2.5, 19., 1.), (.2, 13.7, .4), n=12); T = np.gradient(B, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; w_ = np.cross(T, [0, 0, 1.]); w_ /= np.maximum(np.linalg.norm(w_, axis=1), 1e-6)[:, None]; m_ = len(B); rb = mesh_obj('lan', np.vstack([B+w_*.75, B-w_*.75]), [(i, i+1, m_+i+1, m_+i) for i in range(m_-1)], lan, True, k)
            fall(k, Matrix.Translation((x, y+2, 46.4)) @ Matrix.Rotation(math.pi+math.radians(180), 4, 'Z') @ Matrix.Translation((0, -7, 0)), (x*.9+g.normal(0, 60), min(20, y-60+g.normal(0, 90)), 150+g.uniform(-60, 120)), R_(), .5)
    # the table: everything lands in line, square to its edge
    cl = coat('l-cloth2', '#1C4FE0', .55, .05); rbox('top', 250, 84, 3, 1., cl, loc=(0, TBL[0], TBL[1]-1.5)); [rbox('leg', 4, 4, TBL[1]-3, .6, C['main'], loc=(sx*118, TBL[0]+sy*36, (TBL[1]-3)/2)) for sx in (-1, 1) for sy in (-1, 1)]
    zt = TBL[1]+.05; tea = principled('l-tea2', '#8E4A18', rough=.06, spec=.6, coat=1., coat_rough=.02); SP = [link_out(mesh_obj('sp', *splash(sd), tea)) for sd in (1, 4)]
    for i in range(7):
        c_ = chai((0, 0, 0), 1.15, 'chai'); home = Matrix.Translation((-99+i*33, TBL[0]+27, zt)) @ Matrix.Scale(1.15, 4); q = Quaternion((math.cos(i*2.), math.sin(i*2.), 0), g.uniform(.6, 1.2)); aw = (g.uniform(-120, 120), TBL[0]+g.uniform(-60, 210), 120+g.uniform(0, 110)); fall(c_, home, aw, q); sp = link(bpy.data.objects.new('sp', SP[i % 2]), c_); bake(sp, FR, [Matrix.Translation((0, 0, 5.4)) @ Matrix.Scale(max(.02, 1-ramp(T_(f), LAND-5, LAND-.5)), 4) for f in FR])
    pg = paper('l-sheet2', '#FFFFFF', '#F4F4F2'); ink = principled('l-ink2', '#170A52', rough=.7); inb = principled('l-ink3', '#2563EB', rough=.6)
    for i in range(16):
        nu, nv = 14, 20; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); a, b, c = g.normal(0, 1, 3); Z = 2.6*(a*.5*u*u+b*.5*v*v+c*.5*u*v)+1.2*np.sin(2.2*v+a)*u; V = np.stack([u*10.5, v*14.85, Z], -1).reshape(-1, 3); fc = [tuple(q) for q in grid(nu, nv)]; root = empty('sheet'); o = mesh_obj('sheet', V, fc, pg, True, root); L_ = []
        for k in range(9): y0 = 10.4-k*2.5-(1.4 if k else 0); wd = (15.5 if k == 0 else 16.8*(1 if k % 3 else .62)); hh = (1.1 if k == 0 else .42); X = np.linspace(-8.4, -8.4+wd, 12); Yq = np.array([y0, y0+hh]); XX, YY = np.meshgrid(X, Yq, indexing='ij'); uu, vv = XX/10.5, YY/14.85; ZZ = 2.6*(a*.5*uu*uu+b*.5*vv*vv+c*.5*uu*vv)+1.2*np.sin(2.2*vv+a)*uu; [L_.append((np.stack([XX, YY, ZZ+s_*.05], -1).reshape(-1, 3), [tuple(q) if s_ > 0 else tuple(q)[::-1] for q in grid(12, 2)], 1 if k == 0 else 0)) for s_ in (1, -1)]
        merged('text', L_, [ink, inb], False, root); home = Matrix.Translation((-88, TBL[0]-18, zt+.06*i)) @ Matrix.Diagonal((1, 1, .02, 1)); aw = (g.uniform(-150, 150), TBL[0]-120+g.uniform(0, 420), 110+g.uniform(0, 190)); fall(root, home, aw, R_(), .3)
    for i, (x, hx) in enumerate(((-50, '#1C4FD8'), (-36.5, '#F2F2F5'), (-23, '#1C4FD8'))): o = tape_roll((0, 0, 0), hex_=hx, name='l-tp%d' % (i % 2)); fall(o, Matrix.Translation((x, TBL[0]-18, zt)), (g.uniform(-110, 110), TBL[0]+g.uniform(-90, 260), 120+g.uniform(0, 150)), R_())
    for i in range(6): o = pencil((0, -8.8, 0), (0, 8.8, 0), hex_='#1F5BEA' if i % 2 else '#170A52'); fall(o, Matrix.Translation((-6+i*3.2, TBL[0]-18, zt+.4)) @ o.matrix_basis, (g.uniform(-90, 90), TBL[0]-60+g.uniform(0, 260), 120+g.uniform(0, 140)), R_())
    nb = notebook((0, 0, 0), 0); fall(nb, Matrix.Translation((32, TBL[0]-18, zt)), (-52, TBL[0]+58, 176), R_()); ph, _ = phone(UI+'phone.npy'); fall(ph, Matrix.Translation((56, TBL[0]-18, zt)), (46, TBL[0]-34, 150), Quaternion((.6, .5, .3), 1.0).normalized())
    for i in range(2): br = branch(bez((-13, 0, 0), (-4, 1.4, .8), (5, .3, 1.4), (13, -1., 1.), n=20), 22, 5+i, 1.3, leaves=12); fall(br, Matrix.Translation((90, TBL[0]-24+i*14, zt+1.6)), ((-70, 74)[i], TBL[0]+(20, 150)[i], (128, 214)[i]), R_())
    # the clock, hung from the roof
    ck = empty('clock', tuple(CK)); fx = lambda o: (setattr(o, 'rotation_euler', (math.pi/2, 0, 0)), o)[1]; CR = 38.; fx(lathe('case', [(0, -8), (CR+2.5, -8), (CR+3.4, -6.6), (CR+3.4, 6.6), (CR+2.6, 8), (CR+.4, 8), (CR, 6.6)], coat('l-case', '#F4F6FB', .30, .05), 128, ck)); fx(lathe('dial', [(CR+.2, 6.4), (0, 6.4)], principled('l-dial', '#FFFFFF', rough=.5, spec=.2), 128, ck)); di = principled('l-dialink', '#150848', rough=.5); [tube('rod', [(sx*13, 0, CR), (sx*13, 0, 420)], 1.1, C['main'], 20, 3, ck) for sx in (-1, 1)]
    for i in range(60): a = 2*math.pi*i/60; big = i % 5 == 0; l_, wd = (8.6, 2.6) if big else (3.4, .95); o = rbox('tick', wd, .3, l_, .1, di, loc=((CR-2.-l_/2)*math.sin(a), -6.6, (CR-2.-l_/2)*math.cos(a)), parent=ck); o.rotation_euler = (0, a, 0)
    def hand(l0, l1, w0, w1, y, mat): return mesh_obj('hand', [(-w0/2, y, l0), (w0/2, y, l0), (w1/2, y, l1), (-w1/2, y, l1), (-w0/2, y+.5, l0), (w0/2, y+.5, l0), (w1/2, y+.5, l1), (-w1/2, y+.5, l1)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat, False, ck)
    tick = lambda t, a: a-1+back(ramp(t, 0, 2.2), 2.6); sec = lambda t: 57+sum(back(ramp(t, h, h+2.4), 2.8) for h in (40, 50, 60)); mn = lambda t: 59.+back(ramp(t, 60, 63), 2.2); hh, mm = hand(-8, 21, 3.4, 2.8, -7.4, di), hand(-8, 31, 2.8, 2.2, -8.2, di); bl = emission('l-sec', '#1F5BFF', 1.35); ss = hand(-11, 25, .8, .6, -9.2, bl); fx(lathe('dot', [(3.0, 9.0), (3.0, 9.8), (0, 9.8)], bl, 64, ss)).location = (0, 0, 26); fx(lathe('hub', [(1.6, 7), (1.6, 10.2), (0, 10.4)], bl, 48, ck)); rot = lambda a: Matrix.Rotation(a, 4, 'Y'); bake(ss, FR, [rot(2*math.pi*sec(T_(f))/60) for f in FR]); bake(mm, FR, [rot(2*math.pi*mn(T_(f))/60) for f in FR]); bake(hh, FR, [rot(2*math.pi*(6+mn(T_(f))/60)/12) for f in FR])
    # the line: a cable thrown through the whole scene, standing still
    ca = ink_blue('l-cable2', '#1C55EE', .34, .3); P = bez((-150, -560, 90), (-40, -430, 150), (46, -330, 116), (30, -240, 158), (-44, -180, 190), (-30, -80, 150), (40, -10, 190), (34, 70, 250), (-34, 130, 236), (-70, 200, 270), (-20, 300, 380), (60, 420, 480), n=40); G = (np.linspace(0, 1, len(P))[:, None])
    def cab(t): u = ramp(t, LAND-7, LAND+.4); e = u**2.; Q = P.copy(); home = np.stack([-150+np.linspace(0, 300, len(P)), np.full(len(P), -148.), np.full(len(P), 1.2)], 1); Q = P*(1-e)+home*e; return Q
    c0 = Line('cable', P, 1.05, ca, [FR[0]], lambda f: 1e9, step=2.2, seg=18); n_ = len(c0.o.data.vertices)//18
    if any(T_(f) > LAND-8 for f in FR):
        S = []
        for f in FR: q = along(cab(T_(f)), 2.2)[0]; k_ = np.linspace(0, 1, n_); q = np.stack([np.interp(k_, np.linspace(0, 1, len(q)), q[:, i]) for i in range(3)], 1); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; x_ = np.cross(d, [0, 0, 1.]); x_ /= np.maximum(np.linalg.norm(x_, axis=1), 1e-6)[:, None]; z_ = np.cross(x_, d); a = np.linspace(0, 2*math.pi, 18, endpoint=False); S.append((q[:, None]+1.05*(np.cos(a)[None, :, None]*x_[:, None]+np.sin(a)[None, :, None]*z_[:, None])).reshape(-1, 3))
        shape_anim(c0.o, FR, S)
    K = [(-3, (-92, -640, 104), (-10, -300, 130), 12., 24, 5.6), (8, (-52, -452, 140), (6, -160, 146), -8., 23, 5.6), (18, (24, -268, 150), (-14, 20, 176), 10., 23, 5.6), (27, (-16, -70, 196), (10, 235, 262), -7., 24, 5.6), (35, (4, 82, 280), (0, 235, 298), 3., 27, 5.6), (41, (0, 118, 300), (0, 235, 300), 0., 29, 5.6), (61, (0, 134, 300), (0, 235, 300), 0., 29, 5.6), (66, (0, -120, 270), (0, 120, 230), 0., 27, 5.6), (71, (0, -520, 200), (0, 60, 116), 0., 27, 8.), (84, (0, -548, 196), (0, 60, 116), 0., 27, 8.)]; pc = path_cam(K); fk = [(-3, 190.), (8, 170.), (18, 150.), (27, 200.), (35, 150.), (41, 112.), (61, 100.), (66, 260.), (71, 420.), (84, 440.)]
    def fn(f): t = T_(f); k = dict(pc(t)); s_ = 1.6*math.exp(-(t-LAND)/2.2)*math.sin((t-LAND)*2.4) if t >= LAND else 0; k['loc'] = (k['loc'][0], k['loc'][1], k['loc'][2]+s_); k['focus'] = float(spline(t, fk)); return k
    Cam(cam, fn, FR); return None, grade(w, bloom=.07, vig=.12, contrast=1.20, sat=1.08, ev=-.06)
