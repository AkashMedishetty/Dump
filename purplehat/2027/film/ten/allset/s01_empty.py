"""0-72: a bare hall, morning sun, and on the floor white letters as tall as a person: "All set." There is nothing else. A thump, a second one: "All" flies up and falls into three road cases that shoot in from the sides; "set" stays.
672-720: a wall of blue tiles flies apart, and behind it is the same hall on the next morning."""
from ten.allset.things import *
A, B = START['s01_empty'], START['s09_home']; BOUNCES = (4, 2)
YL = 312.; SZ = 262.; DEP = 24.; KH = 36; LIFT = 41                                          # where the letters stand, their size, half their depth, the hit, the frame at which "set" becomes the word on the picture
def build(F):
    FR = list(F); g = [f if f < 300 else f-720 for f in FR]; late = FR[len(FR)//2] > 300; T = dict(zip(FR, g)); cam = begin(24); hall(F, lambda f: MORN)
    wh = coat('a-letter', '#F7F8FB', .34, .05, spec=.4); w1 = advance('set.', SZ); x0 = -w1/2; L = {}
    for j, (s, x_, z_) in enumerate((('set.', x0, 0.), ('All', x0-.09*SZ, None))):
        for i, (ch, o, x, w) in enumerate(solid(s, SZ, wh, DEP-2.4, 2.4)): L[j, i] = (o, x_+x, w, ch)
    bpy.context.view_layer.update(); xh = L[0, 1][0].dimensions.y-2*3.; CAP = L[1, 1][0].dimensions.y; TOP = xh-4.
    case_at = {0: -172., 1: 6., 2: 116.}; CW_ = {0: 236., 1: 104., 2: 104.}; cases = {}
    face = Matrix.Rotation(math.pi/2, 4, 'X')
    for (j, i), (o, x, w, ch) in L.items():
        M, vis = [], []; r = lambda k: hash1(i+5*j, k)-.5
        for f in FR:
            t = T[f]; z = 0. if j == 0 else TOP; X = x; Y = YL+(15. if j else 0.); rz = rx = ry = 0.; v = True
            if t > 24: u = clamp((t-24)/5.); z += (13. if j else 5.)*math.sin(math.pi*u)*(1+.3*r(1)) if u < 1 else 0; ry += ring(t, 24, 1.6*r(2), 1.7, 2.5)
            if j == 1 and t > KH:                                                              # up, over, and down into its case
                a = t-KH; T1 = 13.+1.6*i; u = a/T1; z = TOP+(1-u)*0+(1240.*u*(1-u)*(.82+.1*i)) - (TOP+CAP+40)*u**1.5; X = mix(x, case_at[i], smooth(min(1, u*1.05))); ry += (-16+20*i)*math.sin(math.pi*min(u, 1)); rx = -(14+10*i)*math.sin(math.pi*min(u, 1)); v = a < T1+1
            if j == 0 and t > KH:
                a = t-KH; z += 46*math.sin(math.pi*min(a/9., 1)); ry += 3*r(4)*min(a/3, 1)
                if ch != '.': v = t < LIFT
                else: u = clamp((a-2)/15.); X = mix(x, case_at[2]+18, u); z = 640*u*(1-u)*1.2-(60*u if u > .8 else 0); ry += 420*u; v = u < 1
            M.append(Matrix.Translation((X, Y, z)) @ Matrix.Translation((0, 0, CAP*.4)) @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Translation((0, 0, -CAP*.4)) @ face @ Matrix.Translation((-w/2, 0, 0))); vis.append(v)
        bake(o, FR, M, None if all(vis) else vis)
    global WHERE; WHERE = dict(left=(L[0, 0][0], (0, 0, DEP)), right=(L[0, 2][0], (L[0, 2][2], 0, DEP)), top=(L[0, 0][0], (0, xh, DEP)))
    if not late and max(g) > 34:
        for i, (sd, d) in enumerate(((-1, 74.), (1, 74.), (1, 74.))):
            c = Case(CW_[i], d, 118., True); arr = KH+7.5+1.7*i; shut = KH+17+2*i
            def base(f, i=i, sd=sd, arr=arr):
                t = T[f]; u = ramp(t, arr-9, arr); x = case_at[i]+sd*(1-u)*(1-u*.25)*1300; y = YL; q = ring(t, arr, 2.6*sd, 1.2, 3.); jolt = ring(t, KH+13+1.6*i, -3., 1.6, 2.2); go = max(0., t-(56+1.2*i)); y -= go*go*(2.9, 2.62, 2.35)[i]; x += (-.52*go*go, -.20*go*go, .62*go*go)[i]
                return Matrix.Translation((x, y, abs(jolt)*.6)) @ Matrix.Rotation(math.radians((0, 3, -4)[i]*min(1, go/8)), 4, 'Z') @ Matrix.Rotation(math.radians(q), 4, 'Y')
            c.bake(FR, base, lambda f, shut=shut: 104*(1-in2(ramp(T[f], shut-6, shut)))+ring(T[f], shut, 5., 1.6, 1.8)*(T[f] >= shut)*.0+abs(ring(T[f], shut, 7., 1.3, 1.8)))
    if late and min(g) < 0-10: tiles_(FR, T)
    area('low', (-500, -300, 260), (0, YL, 150), 260, 1.1e6, '#DCE8FF').visible_glossy = False
    pc = path_cam([(-48, (70, -628, 74), (0, YL, 248), 0., 24, 11.), (0, (38, -560, 66), (0, YL, 236), 0., 24, 11.), (24, (24, -526, 62), (0, YL, 232), 0., 24, 11.), (36, (14, -504, 60), (0, YL, 236), -.6, 24, 11.), (46, (-10, -458, 74), (-20, YL, 210), 1.5, 24, 11.), (56, (-28, -378, 92), (-10, YL+40, 150), 1., 24, 11.), (74, (-34, -248, 60), (0, YL+700, 120), -2., 22, 11.)])
    def focus_on_case(t): k = pc(t); y = YL-37-2.62*max(0., t-57.2)**2; k['focus'] = mix(YL-k['loc'][1], max(45., y-k['loc'][1]), smooth(ramp(t, 52, 60))); return k
    Cam(cam, lambda f: focus_on_case(T[f]) if T[f] > 52 else {**pc(T[f]), 'focus': mix(63., 900., smooth(ramp(T[f], -46, -38)))} if T[f] < -30 else pc(T[f]), FR); return None, lambda f: dict(bloom=.10, vig=.10, contrast=1.10, sat=1.05)
def tiles_(FR, T):
    """The wall of the last scene stands right before the lens, with the mark on it. From the middle outwards its tiles let go, turn and fly past the lens."""
    from ten.allset import s06_re as S; D = 545.*24/26
    def pic(f, w, h): s_ = w/900.; cx, cy = w/2, h/2-S.MCZ*s_; a = mark_pic(w, h, S.MARKW*s_, cx, cy); a = type_pic(a, 'PurpleHat Events', int(27*s_), cx, cy+116*s_, 'ExpandedSemiBold'); a = type_pic(a, 'We compose experiences.', int(20.5*s_), cx, cy+154*s_, 'ExpandedMedium'); return (BLU_*(1-a[..., None])+WHT_*a[..., None]).astype(np.float32)
    root = empty('gate'); root.matrix_basis = cam_matrix(dict(loc=(70, -628, 74), at=(0, YL, 248), roll=0.)) @ Matrix.Rotation(-math.pi/2, 4, 'X') @ Matrix.Scale(.125, 4) @ Matrix.Translation((0, D, -(400+S.MCZ-34))); w = Wall(S.NX, S.NZ, 0., 0., FR, pic, px=100, dots=False, q=25.03); c = np.array([9., 9.2])
    for i, j, o in w.tiles:
        o.parent = root; o.visible_shadow = o.visible_glossy = False; di = math.hypot(i+.5-c[0], (j+.5-c[1])*.9); t0 = -46.+1.35*di+1.2*hash1(i*19+j, 1); r = lambda q: hash1(i*23+j, q)-.5; h = w.home(i, j); M, vis = [], []; a = math.atan2(j+.5-c[1]+.3*r(8), i+.5-c[0]+.3*r(9))
        for f in FR: u = max(0., T[f]-t0); s_ = 2.6*u**1.75+3*u; M.append(Matrix.Translation((math.cos(a)*s_*.95, 14*math.sin(math.pi*min(u/3, 1))*(u < 3)-s_*1.1, math.sin(a)*s_*1.05)) @ h @ Matrix.Rotation(math.radians(r(3)*34*u), 4, 'Z') @ Matrix.Rotation(math.radians((r(4)*46+10)*u), 4, 'X')); vis.append(u < 26)
        bake(o, FR, M, None if all(vis) else vis)
    w.each(FR[0])
