"""0-48: sweet. A block of jaggery has just struck the rim of a brass bowl. It breaks in the air above the liquid; honey hangs between the halves. 352-528: the same bowl from above, still. The mark lies in it. Then the block comes down again."""
from ten.ugadi.things import *
A, B = START['u01_sweet'], START['u08_mark']; BOUNCES = (10, 2); HIT = -12                       # 516: the block strikes the rim
C0, V0 = Vector((-4.6, -6.0, 11.2)), Vector((13., 19., 104.)); G_ = 490.
TAU = ((-12, 0.), (-7, .042), (0, .070), (12, .105), (23, .140), (34, .250), (41, .325), (48, .43))
def clock(f): return f-END if f >= B-10 else f
def body(i, c, t):
    """Place and turn of a piece at film time t."""
    g = np.random.default_rng(40+i); ax, w = spin(g, 13.); c = Vector(c)
    if t < HIT: u = HIT-t; return Matrix.Translation(C0+c+Vector((-.10*u, -.05*u, .9*u+.115*u*u))) @ Matrix.Rotation(-.022*u, 4, 'Y')
    s = tau(t, TAU); v = V0+Vector((c.x*17+g.normal(0, 7), c.y*15+g.normal(0, 7), c.z*13+g.normal(0, 12))); v.y = max(v.y, 21.); p = C0+c+v*s-Vector((0, 0, G_*s*s)); return Matrix.Translation(p) @ rot(ax, w*s*(.35+.65*min(1, s/.3)))
def sink(m, c=.35):
    """Under the surface a piece slows down and bobs."""
    z = m.translation.z
    if z < LEV: m = m.copy(); m.translation.z = LEV-1.6*(1-math.exp(-(LEV-z)/2.2))
    return m
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= B; T_ = clock; cam = begin(50); s_ = daylight(az=38, el=38, power=9.0, hex_='#FFE2B4', sky_hex='#7FA8FF', sky=.55, angle=.6); golden(); wt = lambda f: f-B; leaf_gobo(s_, (-2, -6, 0), 62, F=FR, T=lambda f: 12*math.sin(2*math.pi*f/END), rows=((16.5, 0.),))
    cloth(); bowl(); curtain(); liq = wet('u-liquid', '#FFFFFF', 1.35, .0, .34, '#C9600F', '#FFE9CC'); pulp()
    jm = jaggery_mat(); P = broken((8.6, 5.6, 5.0), 16, .05, 5); land = []
    for i, (V, Q, c) in enumerate(P):
        if late and FR[-1]-END < -46: continue
        o = fast('jag%d' % i, V, Q, jm); bake(o, FR, [sink(body(i, c, T_(f))) for f in FR])
    for i, (V, Q, c) in enumerate(P):
        for t in np.arange(24, 50, .5):
            m = body(i, c, t).translation
            if m.z < LEV+.6: land.append((m.x, m.y, t, .30)); break
    g = np.random.default_rng(9); small = [fast('crumb', V*1., Q, jm).data for V, Q, c in broken((1.6, 1.6, 1.6), 6, .05, 11)[:5]]
    for o in [o for o in bpy.data.objects if o.name.startswith('crumb')]: bpy.data.objects.remove(o)
    if not late or FR[-1]-END > HIT:
        for i in range(150):
            c = Vector(g.uniform((-4, -2.6, -2.4), (4, 2.6, 2.4))); d = Vector(g.normal(0, 1, 3)); v = V0*g.uniform(.6, 1.25)+d*g.uniform(12, 62); ax, w = spin(g, 30); k = g.uniform(.08, .38)*(1 if g.uniform() < .8 else 1.6); M_ = []
            for f in FR: s = tau(T_(f), TAU) if T_(f) > HIT else 0.; M_.append(Matrix.Translation(C0+c+v*s-Vector((0, 0, G_*s*s))) @ rot(ax, w*s) @ Matrix.Scale(k, 4))
            o = inst_of('cr', small[i % len(small)]); bake(o, FR, M_, [T_(f) > HIT and m.translation.z > (LEV if m.translation.xy.length < BR else .05) for f, m in zip(FR, M_)])
    dj = juice()
    for j, (x, y, t0, _) in enumerate(land if not late else []):
        if math.hypot(x, y) > BR: continue
        for q in range(13): a_ = g.uniform(0, 6.28); v, vz, k = g.uniform(.08, .30), g.uniform(.45, 1.0), g.uniform(.06, .19); o = ball('dr', k, dj, seg=14); e = lambda f: max(0., T_(f)-t0); bake(o, FR, [Matrix.Translation((x+math.cos(a_)*(.7+v*e(f)), y+math.sin(a_)*(.7+v*e(f)), LEV+vz*e(f)-.052*e(f)**2)) @ Matrix.Diagonal((1, 1, 1.3, 1)) for f in FR], [T_(f) > t0 and LEV+vz*e(f)-.052*e(f)**2 > LEV-.1 for f in FR])
    # still water at the end; at the start it feels the pieces
    small_ = lambda X, Y, t: .022*np.sin(X*.9+t*.2)*np.cos(Y*.7+t*.13)+.012*np.sin(X*.5-Y*1.9+t*.25); we = lambda t: smooth(ramp(t, -34, -6))
    if late: hf = lambda X, Y, t: .16*math.exp(-(t+176)/11.)*np.sin(np.hypot(X, Y)*1.9-(t+176)*.55)+(1-we(t))*.010*np.sin(X*.8+t*.10)*np.cos(Y*.6-t*.07)+we(t)*small_(X, Y, t)
    else: hf = lambda X, Y, t: rings(X, Y, t, land)+small_(X, Y, t)
    Pool(liq, FR, hf, T_)
    if late: cream(FR, T_, lambda t: (1-smooth(ramp(t, -177, -149))+.012*math.sin(t*.1), 2.2*(1-smooth(ramp(t, -179, -149)))), height=hf, width=12.8, y0=.55, there=lambda t: 1-smooth(ramp(t, -33, -17))); garnish(FR, lambda X, Y, f: hf(X, Y, T_(f)))
    # honey between the two largest pieces
    if not late:
        big = sorted(range(len(P)), key=lambda i: -len(P[i][0]))[:4]; hm = wet('u-honey', '#FFD27A', 1.47, 0., 1.1, '#F08A10', '#FFD9A0')
        for a_, b_ in ((big[0], big[1]), (big[2], big[3])):
            def th(t):
                p, q = body(a_, P[a_][2], t).translation, body(b_, P[b_][2], t).translation; L_ = (q-p).length; u = np.linspace(0, 1, 40); s = tau(t, TAU); X = np.array([list(p.lerp(q, x)) for x in u]); X[:, 2] -= 4*u*(1-u)*(L_*.22+s*6); r = .05+.55*np.exp(-(u/.13)**2)+.55*np.exp(-((1-u)/.13)**2)+.10*np.exp(-((u-.5)/.07)**2); r *= max(.05, 1-ramp(t, 14, 26)); return rope(X, r, 14)
            S = [th(T_(f)) for f in FR]; o = fast('honey', *S[0], hm); shape_anim(o, FR, [s[0] for s in S]); bake_vis(o, FR, [T_(f) < 25 for f in FR])
    [sheen((x, 46, 40), (0, 0, LEV), w, 30, 11.) for x, w in ((-11, 6), (-5, 2.2))]
    a = area('fill', (-40, -50, 40), (0, 0, 8), 40, 3000., '#FFF1DC'); a.visible_glossy = False; rm = area('rim', (12, 24, 27), (-2, -4, 14), 14, 3000., '#FFD45A', None, 70); rm.visible_glossy = False; rm.visible_camera = False; setattr(area('strip', (-30, -10, 34), (0, 0, 8), 6, 2600., '#FFFFFF', 50), 'visible_glossy', False); area('front', (6, -60, 12), (0, 0, 5), 26, 5200., '#FFD9A0', 9)
    H0 = (0, -46., 33.), (0, 0, 5.0)
    if late:
        K = [(-178, (0, -1.2, 21.), (0, -.6, LEV), 62., 40, 9., (0, 0, LEV)), (-164, (0, -4., 38.), (0, -1.8, LEV), 16., 45, 9., (0, 0, LEV)), (-152, (0, -6., 50.5), (0, -3.6, LEV), 0., 50, 10., (0, 0, LEV)), (-90, (0, -6., 49.6), (0, -3.55, LEV), 0., 50, 10., (0, 0, LEV)), (-34, (0, -6., 48.6), (0, -3.5, LEV), 0., 50, 10., (0, 0, LEV)), (-20, (0, -34., 43.), (0, -.6, 7.0), 0., 49, 10., (-3, -4, 12.)), (-10, (0, -47.4, 34.), (-.3, -.2, 5.6), 0., 50, 7., (-3, -4, 12.)), (0, (0, -46., 32.), (0, 0, 5.4), 0., 50, 6.3, (-1.5, -3.5, 15.))]
    else: K = [(-3, (0, -46.3, 32.4), (0, 0, 5.4), 0., 50, 6.3, (-1.5, -3.5, 15.)), (0, (0, -46., 32.), (0, 0, 5.4), 0., 50, 6.3, (-1.5, -3.5, 15.)), (12, (3.4, -43., 28.), (0, 0, 6.2), 1.5, 50, 10., (-1.5, -3.5, 16.)), (24, (6.6, -39., 23.), (0, 0, 6.6), 3., 50, 10., (0, -2, 15.)), (36, (6.8, -28., 17.), (.6, 0, 5.4), 5., 50, 10., (0, -1, 8.)), (50, (4.2, -15., 10.2), (0, .6, 4.6), 9., 48, 10., (0, 0, 5.3))]
    global WHERE; WHERE = dict(centre=(bpy.data.objects['pool'], (0, 0, LEV)))
    pc = path_cam(K); Cam(cam, lambda f: pc(T_(f)), FR); toran(cam, FR, lambda f: pc(T_(f)), T_, late); return None, lambda f: dict(bloom=.08-(.055*smooth(ramp(f, 352, 372))*(1-smooth(ramp(f, 496, 512))) if f >= B else 0.), vig=.13, contrast=1.09, sat=1.03)
def toran(cam, FR, pose, T_, late):
    """The garland over the door hangs before the lens at the top of the picture."""
    root = garland(FR, lambda f: f, 0, 0, -26., 26., 5.2, 6.3, 2.0); D = 30.; M = []
    for f in FR:
        k = pose(f); h = D*18/k['lens']; t = T_(f); d = 9.*(1-back(ramp(t, -160, -146), 1.4)) if t < -60 else 0.; up_ = 11.*smooth(ramp(t, 10, 26)) if -60 < t else 0.; M.append(cam_matrix(k) @ Matrix.Translation((0, h+.55+d+up_, -D)))
    bake(root, FR, M)
    for o in root.children_recursive: o.visible_shadow = False; o.visible_glossy = False; o.visible_transmission = False
SW = lambda t: 1-out3(ramp(t, 352, 380)) if t >= 352 else 1.+(352-t)*.075                    # how far the ring still has to swim; before 352 it is stirred (u07)
def garnish(FR, hf, n=25):
    """Neem flowers and rings of chilli that swim round the mark. hf(x, y, f): the height of the liquid. Global frames, so that u07 and u08 agree."""
    g = np.random.default_rng(6); fl = [neem_flower(1., i, 1.45) for i in range(3)]; ch = chilli_ring()
    for i in range(n):
        a = 2*math.pi*(i+g.uniform(-.22, .22))/n; r = g.uniform(9.6, 10.6); k = g.uniform(.8, 1.05); p = g.uniform(0, 6); o = inst_of('garnish', ch if i % 4 == 0 else fl[i % 3]); M_ = []
        for f in FR: an = a-3.4*SW(f)*math.exp(-r/14)+.02*math.sin(f*.05+p); x, y = r*math.cos(an), r*math.sin(an); M_.append(Matrix.Translation((x, y, LEV+.06-1.2*smooth(ramp(f, 496, 512))+float(hf(np.array(x), np.array(y), f)))) @ Matrix.Rotation(p+an*2, 4, 'Z') @ Matrix.Rotation(.12*math.sin(f*.09+p), 4, 'X') @ Matrix.Scale(max(.001, k*(1-smooth(ramp(f, 496+hash1(i)*6, 507+hash1(i)*6)))), 4))
        bake(o, FR, M_)
def chilli_ring(R=.85, h=.34):
    """A slice across a green chilli, swimming flat."""
    root = []; a = 2*math.pi*np.arange(48)/48; lob = 1+.05*np.cos(3*a); C = lambda r, z: np.stack([r*lob*np.cos(a), r*lob*np.sin(a), np.full(48, z)], -1); th = .17; O = np.concatenate([C(R, -h/2), C(R+.02, 0), C(R-.01, h/2-.03), C(R-.04, h/2)]); I = np.concatenate([C(R-.04, h/2), C(R-th, h/2), C(R-th-.03, 0), C(R-th, -h/2)]); V, Q, MI = [O, I], [grid_faces(4, 48, True), grid_faces(4, 48, True)+len(O)], [0]*(3*48)+[1]*(3*48); b = len(O)+len(I)
    for k in range(3): u = np.linspace(0, 1, 6); t = 2*math.pi*k/3+.5; w = .05; P = np.array([(s*(R-th)*math.cos(t)-e*w*math.sin(t), s*(R-th)*math.sin(t)+e*w*math.cos(t), z) for s in u for e, z in ((-1, -.1), (-1, .1), (1, .1), (1, -.1))]); q = grid_faces(6, 4, True); V.append(P); Q.append(q+b); MI += [1]*len(q); b += len(P)
    sd = seed_mesh(.19); sv = np.empty(len(sd.vertices)*3, np.float32); sd.vertices.foreach_get('co', sv); sv = sv.reshape(-1, 3); sq = np.array([p.vertices[:] for p in sd.polygons])
    for k in range(4): t = 2*math.pi*k/4+.9; V.append(sv+[.36*math.cos(t), .36*math.sin(t), .08]); Q.append(sq+b); MI += [2]*len(sq); b += len(sv)
    me = bpy.data.meshes.new('ring'); fill(me, np.concatenate(V).astype(np.float32), np.concatenate(Q).astype(np.int32)); [me.materials.append(m) for m in (chilli_skin(), chilli_in(), sd.materials[0])]; me.polygons.foreach_set('material_index', np.array(MI, np.int32)); return me
