"""348-432: reset. Out of the white: the finished room, a catwalk between two rows of chairs. Thump: everything flies back out, like a tape. Thump: round tables. Thump: three hundred chairs in rows. The same camera, the same light.
432-540: all set. The lens rises over the full hall, it gets evening, the lamps come on. One chair is missing. It slides in.
540-720: the sun on the wall shrinks to the dot of the mark, the rest draws itself; the lens goes straight at it."""
from ten.allset.things import *
A, C_, D_ = START['s06_re'], START['s07_all'], START['s08_mark']; BOUNCES = (4, 2)
NX, NZ, YW, ZW, YS_ = 18, 16, 1960., 80., 1500.; OUT, TAB, TOUT, ROW = 12, 24, 47, 58; LASTC = 516                          # local frames: rewind, tables, tables out, the first row; the last chair (film)
MARKW = 264.; MCZ = 60.                                                                      # the mark on the wall: cm wide, above the middle of the wall
def lines(a, s_, cx, cy, n=99., m=99.):
    """Name and line below the mark."""
    a = type_pic(a, 'PurpleHat Events', int(24*s_), cx, cy+102*s_, 'ExpandedSemiBold', n); return type_pic(a, 'We compose experiences.', int(18.2*s_), cx, cy+136*s_, 'ExpandedMedium', m)
def layouts():
    P0 = [(sx*(205+82*r), 470+68*i, 90*sx) for r in range(2) for sx in (-1, 1) for i in range(15)]; T = [(x, y) for y, xs in ((560, (-560, 0, 560)), (850, (-300, 300)), (850, (-840+90, 840-90)), (1140, (-560, 0, 560))) for x in xs]; P1 = [(x+118*math.cos(a), y+118*math.sin(a), math.degrees(a)+90) for x, y in T for a in (np.arange(8)+.5)*math.pi/4]
    P2 = [(sx*(92+56*i), 430+92*r, 0.) for r in range(11) for sx in (-1, 1) for i in range(13)]; return P0, T, P1, P2
def when2(x, y): return ROW+ (1360-y)/92*1.55+abs(x)/800*2.
def fly(FR, T_, x, y, a, k, t_in=None, t_out=None, z=0., n_in=9., n_out=8., hop=5.):
    """Matrices and visibility of something that comes in for t_in and leaves at t_out. In: over the side, in a high arc, turning; out: the same way back."""
    r = lambda q: hash1(k, q)-.5; sd = 1 if x > 0 or (x == 0 and k % 2) else -1; M, vis = [], []
    for f in FR:
        t = T_(f); u = clamp((t_in-t)/n_in) if t_in is not None and t < t_in else clamp((t-t_out)/n_out)**1.35 if t_out is not None and t > t_out else 0.; h = 560*u*(1-.25*u)+120*r(1)*u; q = ring(t, t_in, 1., 1.5, 1.9) if t_in is not None and t >= t_in and u == 0 else 0.; b = hop*abs(math.sin((t-t_in)*1.15))*math.exp(-(t-t_in)/1.8) if t_in is not None and t >= t_in and u == 0 else 0.
        M.append(Matrix.Translation((x+sd*(900+420*r(2))*u**1.25, y+500*r(3)*u, z+h+b)) @ Matrix.Rotation(math.radians(a+260*r(4)*u+3*q), 4, 'Z') @ Matrix.Rotation(math.radians(300*r(5)*u+2.5*q), 4, 'X') @ Matrix.Rotation(math.radians(-sd*70*u), 4, 'Y')); vis.append((t_in is None or t > t_in-n_in) and (t_out is None or t < t_out+n_out))
    return M, vis
def build(F):
    FR = list(F); T_ = lambda f: f-A; lo, hi = min(FR), max(FR); cam = begin(24); eve = lambda f: smooth(ramp(f, C_+4, C_+50))
    DK = dict(DUSK, sky=.055, win=.95); H = hall(F, lambda f: blend(GOLD, DK, eve(f)), shafts=lo < C_+54); neutral_floor(H); PX = 100 if hi > D_-3 else 24; global WHERE
    # the picture on the wall
    kd = LOGO['dots'][-1]
    def pic(f, w, h):
        X = 6.+.0*f
        if f < D_: return sun_pic(w, h, 1., r=.355, grain=11*w/360.)
        t = f-D_; s_ = w/900.; mw = MARKW*s_; cx, cy = w/2, h/2-MCZ*s_; u = quint(ramp(t, 0, 17)); k = mw/LOGO['width']; dx, dy, dr = cx+(kd['x']-LOGO['width']/2)*k, cy+(kd['y']-LOGO['height']/2)*k, LOGO['rd']*k
        if t < 18:
            sx, sy, sr = .5*w, (h/w*(1.42-.86))*w, .355*w; Y_, X_ = np.mgrid[0:h:1, 0:w:1].astype(np.float32); R = mix(sr, dr, u); d = np.hypot(X_-mix(sx, dx, u), Y_-mix(sy, dy, u)); m = np.clip(R-d+.5, 0, 1)[..., None]; q0 = sun_pic(w, h, 1., r=.355, grain=11*w/360.); v = ramp(t, 0, 7); g = np.array([1.25, .92, .42])*(1-u)+WHT_*u; q1 = np.ones((h, w, 3), np.float32)*BLU_*(1-m)+g*m; return (q0*(1-v)+q1*v).astype(np.float32)
        a = mark_pic(w, h, mw, cx, cy, ramp(t, 15, 40), 1.); n = len(LOGO['dots']); 
        if t < 40:                                                                            # the other dots come when the strokes are there
            b = mark_pic(w, h, mw, cx, cy, ramp(t, 15, 40), ramp(t, 30, 40)*(n-1)/n+1e-6); Y_, X_ = np.mgrid[0:h, 0:w].astype(np.float32); a = np.maximum(b, np.clip(dr-np.hypot(X_-dx, Y_-dy)+.5, 0, 1))
        if t > 38: a = lines(a, s_, cx, cy, (t-38)*1.3, (t-46)*1.7)
        Y_, X_ = np.mgrid[0:h, 0:w].astype(np.float32); X_, Y_ = X_/s_-450, Y_/s_-h/s_/2; b = 0.                                                      # light runs over the wall, twice
        for t0, sp_ in ((52, 14.), (100, 14.)): d = (X_*.80+Y_*.60)-(-560+sp_*(t-t0)); b = b+np.exp(-(d/95.)**2)
        g = BLU_*(1+.55*b[..., None])+np.float32([.02, .10, 0.])*b[..., None]; return (g*(1-a[..., None])+WHT_*a[..., None]).astype(np.float32)
    w = Wall(NX, NZ, YW, ZW, FR, pic, px=PX, dots=False, grid_=hi > D_-3); dk = principled('a-ink', '#142A9C', rough=.35, coat=.4, coat_rough=.1); wt = coat('a-deck', '#F4F6FB', .22, .03, spec=.5)
    near = lo > D_+60                                                                         # from here on the wall fills the picture
    if near: [bpy.data.objects.remove(o) for i, j, o in w.tiles if not (3 <= i <= 14)] ; w.tiles = [q for q in w.tiles if 3 <= q[0] <= 14]
    # stage, edge of light, towers
    boxes([(-620, 620, YS_, YW+120, 0, 52)], dk, 'stage'); boxes([(-622, 622, YS_-2, YW+120, 52, 57)], wt, 'top'); ed = nolight(emission('a-edgel', '#FFE2B0', 2.2)); boxes([(-620, 620, YS_-3.4, YS_-2, 45, 48)], ed, 'edge'); [boxes([(-110-6*i, 110+6*i, YS_-26*(3-i), YS_-26*(2-i), 0, 14.*(i+1))], wt, 'step') for i in range(3)]
    if not near:
        me = truss_mesh(); H_ = Heads(13.); BK, EK, GB = beam_kit('#A9C8FF', 58., .86, 4.6), eye_kit(), beam_kit('#FFB52E', 58., .86, 4.6); BZ = 850.
        for sx in (-1, 1): [put(me, None, Matrix.Translation((sx*535, YW-30, k*TL)) @ Matrix.Rotation(-math.pi/2, 4, 'Y')) for k in range(3)]
        for r, y in enumerate((YW-60, 1330., 760., 200.)):
            for i in range(-3, 3): put(me, None, Matrix.Translation((i*TL, y, BZ+(40 if r == 0 else 60))))
            for c, x in enumerate((-560., -400., -240., 240., 400., 560.) if r < 2 else (-640., -420., -200., 200., 420., 640.)):
                l = H_.add(None, (x, y, BZ+(25 if r == 0 else 45))); sg = 1 if x < 0 else -1; k = r*7+c; o_ = c % 2; t0 = C_+10+7*(3-r)+2*abs(c-2.5)
                on = lambda f, t0=t0: (.0 if f < t0 else 1.+1.2*math.exp(-(f-t0)/3.))*(1-smooth(ramp(f, D_+2+5*(3-r), D_+9+5*(3-r))))
                fan = lambda f: back(ramp(f, 520, 528), 1.6); pan = lambda f, k=k, sg=sg, o_=o_: mix(sg*(1.35 if o_ else -1.15)+.75*math.sin(f*.085+k*1.7), -sg*1.05, fan(f)); tilt = lambda f, k=k, x=x: mix((.45+.2*hash1(k, 3))+.26*math.sin(f*.11+k), .22+abs(x)/640*.42, fan(f))
                pose_lamp(l, FR, pan, tilt)
                if hi > C_: light_up(l, GB if k % 5 == 2 else BK, EK, FR, on, .62, 14.)
    # chairs
    P0, T, P1, P2 = layouts(); late = lo >= A+76
    if not near:
        cm = chair_mesh(); tm = None; k = 0
        if lo < A+OUT+9:
            root = empty('catwalk'); boxes([(-105, 105, 420, YS_, 0, 50)], dk, 'run', root); boxes([(-108, 108, 417, YS_, 50, 55)], wt, 'runtop', root); [boxes([(sx*96-1.2, sx*96+1.2, 420, YS_-4, 55, 55.6)], ed, 'line', root) for sx in (-1, 1)]; bake(root, FR, [Matrix.Translation((0, 1300*in2(clamp((T_(f)-OUT-1)/8.)), -90*clamp((T_(f)-OUT-1)/6.))) for f in FR], [T_(f) < OUT+9 for f in FR])
            for o in root.children: bake_vis(o, FR, [T_(f) < OUT+9 for f in FR])
            for i, (x, y, a) in enumerate(P0): M, v = fly(FR, T_, x, y, a, i, None, OUT+.35*(i % 5)); bake(put(cm), FR, M, v)
        if lo < A+TOUT+11 and hi > A+TAB-12:
            tm = table_mesh()
            for i, (x, y) in enumerate(T): M, v = fly(FR, T_, x, y, 20*i, 100+i, TAB-.6+.5*(i % 3), TOUT+.4*(i % 4), hop=3.); bake(put(tm), FR, M, v)
            for i, (x, y, a) in enumerate(P1): M, v = fly(FR, T_, x, y, a, 200+i, TAB+1.+.45*(i % 8), TOUT-1+.3*(i % 6)); bake(put(cm), FR, M, v)
        if hi > A+ROW-12:
            for i, (x, y, a) in enumerate(P2):
                if (y, x) == (430+92*0, 92+56*1): miss = (x, y); continue
                t0 = when2(x, y); o = put(cm)
                if lo > A+t0+12: o.matrix_basis = Matrix.Translation((x, y, 0)); continue
                M, v = fly(FR, T_, x, y, a, 400+i, t0, None, n_in=8.); bake(o, FR, M, v)
            if hi > C_:                                                                       # the last one
                o = put(cm); M = []
                for f in FR: u = clamp((LASTC-f)/30.); e = u**1.0; q = ring(f, LASTC, 1., 1.4, 2.4) if f > LASTC else 0; x_ = 1000*e**1.15; M.append(Matrix.Translation((miss[0]+(x_ if u > 0 else 1.6*q), miss[1]-150*smooth(ramp(u, .06, .4)), 0)) @ Matrix.Rotation(math.radians(62*u*math.cos(u*9)+4*q), 4, 'Z'))
                bake(o, FR, M, [f > LASTC-31 for f in FR])
    # light that the wall and the rig give
    a = area('wall', (0, YW-15, ZW+420), (0, 300, 0), 700, 1., '#FFC37A', 600, 95); b = area('wallb', (0, YW-18, ZW+400), (0, 300, 100), 900, 1., '#3F78FF', 800); c = area('top', (0, 700, 820), (0, 700, 0), 1300, 1., '#DDE8FF', 1300, 130); c2 = area('warm', (0, -500, 700), (0, 900, 40), 900, 1., '#FFCB8A', 200, 80)
    sunk = lambda f: 1-smooth(ramp(f, D_, D_+14))
    for l, fn in ((a, lambda f: (.35+.65*eve(f))*2.6e7*sunk(f)), (b, lambda f: (.5+.5*eve(f))*1.3e7+1.2e7*(1-sunk(f))), (c, lambda f: 3.2e6*eve(f)), (c2, lambda f: 9.5e6*eve(f)*sunk(f))): l.visible_glossy = False; bake_value(l.data, 'energy', FR, [fn(f)+1. for f in FR])
    ZM = ZW+400+MCZ-34
    pc = path_cam([(-3, (0, -640, 318), (0, 900, 268), 0., 23, 11.), (12, (0, -628, 322), (0, 900, 266), 0., 23, 11.), (84, (0, -600, 336), (0, 900, 262), 0., 23, 11.), (93, (0, -330, 215), (0, 900, 262), 1.2, 22, 11.), (102, (0, 190, 118), (0, 1300, 250), -1.5, 21, 11.), (110, (0, 330, 122), (0, 1400, 290), 0., 21, 11.), (124, (0, 40, 330), (0, 1200, 262), 1., 22, 11.), (142, (0, -420, 560), (0, 900, 222), .3, 23, 11.), (160, (0, -520, 610), (0, 900, 210), 0., 23, 11.), (192, (0, -500, 624), (0, 900, 206), 0., 23, 11.), (206, (0, -330, 612), (0, 1300, 380), 0., 24, 11.), (232, (0, 900, 520), (0, YW, ZM), 0., 26, 11.), (252, (0, YW-590, ZM), (0, YW, ZM), 0., 26, 11.), (372, (0, YW-505, ZM), (0, YW, ZM), 0., 26, 11.)])
    Cam(cam, lambda f: pc(T_(f)), FR); fl = lambda f: 1-ramp(T_(f), 0, 9)
    return w.each if (lo > D_-3 or True) else None, lambda f: dict(bloom=.12+.35*fl(f), thr=1.05, vig=.14*(1-ramp(f, D_+24, D_+44)), contrast=1.10, sat=1.05, clean=1., ev=1.6*fl(f)**2)
