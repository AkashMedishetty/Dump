"""0-84: a match strikes along its box: sparks, a flare, a proud flame, and it dies. A thread of smoke. The second one dies at once. Behind them, soft, the lamp that waits. 826-840: the same box in the dark, the match is on its way."""
from ten.lamp.things import *
BOUNCES = (4, 2); O = np.array([0., -118., 97.]); T1, T2 = 5, 62; RISE = 10          # O: where the matches burn; T1, T2: the heads catch
BOXAT = (-.4, .55, -2.7)                                                              # middle of the striking side, from O
def path_(t, t0, seed):
    """Head of the match from O at the frame t: along the strip, off it, up to its place. Returns x, y, z, lean (degrees)."""
    d = t-t0; bx, by, bz = BOXAT; X0 = bx-4.5
    if d < 3: u = ramp(d, -7, 3); x = X0+5.6*in2(u)**.9; return x, by-.20-.5*(1-ramp(d, -7, -3)), bz+.25-.10*u, 38.+4*u
    e = out3(ramp(d, 3, 19)); q = 1-e; p0 = (X0+5.6, by-.20, bz+.15); arc = math.sin(math.pi*e); w = .10*math.sin(t*.23+seed)*e; return p0[0]*q+(-.55+w)*e+1.1*arc*q, p0[1]*q-.35*e-.8*arc, p0[2]*q+.35*e, 42*q-13*e
def build(F):
    FR = list(F); last = FR[len(FR)//2] >= 800; T_ = lambda f: f-840. if f >= 800 else float(f); cam = begin(85); each_ = []
    H_ = 85
    def fn(f):
        t = T_(f); return path_cam([(-15, (3.9, -13.6, -3.4), (-.9, .2, -2.3), -8., H_, 13.), (3, (2.6, -15., -2.8), (-.2, .2, -1.9), -5., H_, 13.), (22, (-.6, -20.5, .5), (-.2, 0, .55), 0., H_, 12.), (46, (-1.1, -20.6, .9), (-.15, 0, .7), .6, H_, 12.), (58, (1.0, -19.2, .2), (-.1, 0, -.4), 1.5, H_, 12.), (72, (.6, -20.4, .8), (-.2, 0, .6), 0., H_, 12.), (87, (.2, -20.6, 1.6), (-.2, 0, 1.3), -1., H_, 12.)])(t)
    def fn2(f): k = fn(f); return dict(k, loc=tuple(O+np.array(k['loc'])), at=tuple(O+np.array(k['at'])), focus=tuple(O+np.array([0, -.1, 0])))
    stage(k=.24, wide=420.); strings(xs=((-15.5, 42.), (19.5, 36.)), n=46, low=70., top=200.); root = empty('macro', tuple(O)); match_box(root); box = empty('boxr', BOXAT, root)
    for c in list(root.children):
        if c is not box and c.type == 'MESH': c.parent = box
    M = []
    for f in FR: t = T_(f); k = sum(.10*math.exp(-(t-h)/3.)*math.sin((t-h)*1.4) for h in (T1-6, T2-6) if t > h); g = in2(ramp(t, 26, 40))*(1-out3(ramp(t, 44, 53))); M.append(Matrix.Translation((BOXAT[0]-.25*k, BOXAT[1], BOXAT[2]-3.6*g+k)) @ Matrix.Rotation(math.radians(-7+5*g), 4, 'Y'))
    bake(box, FR, M); eye = lambda f: fn2(f)['loc']; FL = Flames(FR, eye); show = []
    for j, (t0, tdie, tout) in enumerate(((T1, 45., 57), (T2, 70.5, 200))):
        if last and j: continue
        r, h1, h2, bs = match_stick(); pos = {f: path_(T_(f), t0, j*2) for f in FR}
        def at_(f, j=j, t0=t0, tout=tout, pos=pos):
            x, y, z, a = pos[f]; t = T_(f); g = in2(ramp(t, tout-5, tout+4)) if j == 0 else 0; return (O[0]+x-5.5*g, O[1]+y, O[2]+z-9*g), a
        M, vis = [], []
        for f in FR: p, a = at_(f); t = T_(f); M.append(Matrix.Translation(p) @ Matrix.Rotation(math.radians(-a), 4, 'Y') @ Matrix.Rotation(.5, 4, 'Z')); vis.append(t0-12 < t < tout+5)
        bake(r, FR, M)
        for o, a, b in ((h1, -99, t0+5), (h2, t0+5, 999), (bs, t0+16, 999)): bake_vis(o, FR, [v and a <= T_(f) < b for f, v in zip(FR, vis)])
        bake_vis([c for c in r.children if c.name.startswith('stick')][0], FR, vis)
        def how(f, t0=t0, tdie=tdie, j=j):
            t = T_(f); d = t-t0
            if d < 1 or t > tdie+3: return None
            die = ramp(t, tdie-3, tdie+2.4); grow = out3(ramp(d, 1, 9)); fl = math.exp(-max(d-2, 0)/5.); H_ = (.34+.66*grow) if j == 0 else .52*grow+.2
            H_ *= (1+.07*FI.wob(0, t/24., j, w=(2.2, 5.1, 8.)))*(1-in2(die)*.86); return dict(h=H_, low=.8, wick=.6, fat=.118+.09*fl, sway=.055+.07*fl+.05*die, rough=.55*fl, soot=1-in3(die)*.97, power=1.+1.5*fl, lean=.10*math.sin(t*.19)*(1-fl)+(.55*math.sin(t*1.3)*ramp(t, tdie-4, tdie) if j else 0))
        foot = lambda f, at_=at_: (lambda pa: (pa[0][0]+.02, pa[0][1]-.05, pa[0][2]-.34))(at_(f)); FL.add('match%d' % j, 3.9, foot, how, 640, 1., 2600., seed=1.7+j*3, r=.35)
        # the flare: really simulated
        B_, K_ = FI.burn(22, lambda i: (2.0*math.exp(-i/5.)+.2) if i < 15 else 0, W=7., H=10.5, seed=3+j, rad=.24, px=260, foot=.8); A = np.array([FI.fire_light(b, k*1.3, 9.) for b, k in zip(B_, K_)]); import cv2; A = np.array([cv2.GaussianBlur(cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), (0, 0), 1.6) for a in A]).clip(0, 40)
        o, sh = film_pane('flare%d' % j, A, 7., 10.5, .8/10.5); bake(o, FR, [upright(np.array(foot(f))+(0, -.06, 0), eye(f)) for f in FR]); amp = A.copy()
        def go(f, sh=sh, t0=t0, A=A, o=o, j=j):
            i = int(T_(f)-t0); 
            if 0 <= i < 17: A[i] = amp_[j][i]*(1-smooth(ramp(i, 7, 16)))
            sh(i if i < 17 else -1)
        amp_.append(amp) if j else amp_.__setitem__(slice(None), [amp]); each_.append(go)
        l = bpy.data.lights.new('burst', 'POINT'); l.color = lin('#FFC58A'); l.shadow_soft_size = .3; q = link(bpy.data.objects.new('burst', l)); q.visible_camera = q.visible_glossy = False; bake(q, FR, [Matrix.Translation(Vector(at_(f)[0])+Vector((0, -.5, .7))) for f in FR]); bake_value(l, 'energy', FR, [7000.*math.exp(-(T_(f)-t0-1)/3.2)*(T_(f) >= t0) for f in FR])
        # sparks fly off the strip
        g = np.random.default_rng(5+j); sp = emission('spark%d' % j, '#FFC070', 60.); n = 46; seg = 4
        V0 = g.normal(0, 1, (n, 3))*np.array([2.2, 1.1, 2.0])+np.array([4.2, -1.4, 2.6]); V0 *= g.uniform(.4, 1.6, (n, 1)); B0 = g.uniform(-3.5, 2.5, n); LI = g.uniform(3, 9, n)
        def spark(f):
            t = T_(f)-t0; V = []
            for i in range(n):
                x0, y0, z0, _ = path_(t0+B0[i], t0, j*2); 
                for e in (t-.55, t):
                    d = clamp(e-B0[i], 0, LI[i])/10.; p = O+np.array([x0, y0, z0])+V0[i]*(1-math.exp(-2.2*d))/1.5+np.array([0, 0, -2.6*d*d]); V.append(p)
            V = np.array(V).reshape(n, 2, 3); a = (t > B0) & (t < B0+LI); d = V[:, 1]-V[:, 0]; L_ = np.linalg.norm(d, axis=1)[:, None]+1e-6; s = np.cross(d/L_, [0, 1, 0]); s /= np.linalg.norm(s, axis=1)[:, None]+1e-6; w = (.016*(1-np.clip((t-B0)/LI, 0, 1))*a*(L_[:, 0] > .04))[:, None]; return np.stack([V[:, 0], V[:, 1]-s*w, V[:, 1]+d/L_*w, V[:, 1]+s*w], 1).reshape(-1, 3)
        S_ = [spark(f) for f in FR]; so = mesh_obj('sparks', S_[0], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)], sp, False); shape_anim(so, FR, S_); so.visible_shadow = so.visible_diffuse = False; bake_vis(so, FR, [t0-5 < T_(f) < t0+13 for f in FR])
        # the thread of smoke
        N0 = int(tdie)-1; ts = [i/24. for i in range(1, 41)]; I = FI.smoke(620, ts, (lambda t: 1.6*math.exp(-t/.9)*ss_(t)), W=9., H=16., seed=4+j*5, rise=11., wide=.15, calm=1.5, curl=1.25, dens=1.25, life=2.6, src=lambda t, at_=at_, N0=N0, tout=tout: (lambda p: (p[0]-O[0]+.55, max(p[2]-O[2]-.35, -.45)))(at_near(at_, N0+t*24, FR, T_)[0]), soft=.7)
        o, sh = film_pane('smoke%d' % j, I, 9., 16., 0., .62, SMOKE); bake(o, FR, [Matrix.Translation((O[0]-.55, O[1]+.1, O[2]+.35)) for f in FR]); each_.append(lambda f, sh=sh, N0=N0: sh(T_(f)-N0-1))
    Cam(cam, fn2, FR); area('kiss', tuple(O+np.array([-14, -10, 9])), tuple(O), 5, 1500., '#BFD6FF'); area('kissw', tuple(O+np.array([13, 6, 3])), tuple(O), 4, 2100., '#FFC98E', 12); area('front', tuple(O+np.array([6, -22, 14])), tuple(O+np.array([0, 0, -2])), 8, 700., '#FFFFFF')
    def each(f): FL.each(f); [e(f) for e in each_]
    def gr(f):
        t = T_(f); b = sum(math.exp(-(t-t0-1)/4.) for t0 in (T1, T2) if t >= t0); return dict(bloom=.06+.09*b, vig=.20, contrast=1.10, sat=1.04, ev=(.18*b-(3.2*(1-smooth(ramp(t, -9, -1))) if t < 0 else 0)))
    return each, gr
amp_ = []
def ss_(t): return smooth(ramp(t, 0, .12))
def at_near(at_, t, FR, T_): f = min(FR, key=lambda f: abs(T_(f)-t)); return at_(f)
