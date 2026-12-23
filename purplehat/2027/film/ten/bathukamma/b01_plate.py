"""0-48: a brass plate from straight above, a leaf, and the first ring of marigolds, two flowers on every sixteenth. 48-192: ring after ring, one on every beat, each in four snaps; from above only a pattern. Then the lens tips down, and it is a tower.
513-528 (b06_open): the giant petals that filled the picture open, and there is the plate again."""
from ten.bathukamma.things import *
BOUNCES = (5, 3); A2 = START['b02_rings']; AO = START['b06_open']; S16 = 3; FALL = 5.
def born(r, i, n):
    """The frame on which flower i of ring r touches down."""
    if r == 0: return S16*(i % (n//2))
    return 48+12*(r-1)+S16*((i*4//n+i) % 4 if False else i % 4)
def fly(M, u, r, i):
    """u 0..1: from up near the lens into its place, turning; the matrix on the way."""
    p, q, s = M.decompose(); e = in2(u); h = 34*(1-e); out = 5.*(1-e); d = Vector((p.x, p.y, 0)).normalized(); return Matrix.Translation(p+Vector((0, 0, h))+d*out) @ (Quaternion(q @ Vector((0, 0, 1)), (1-e)*2.4*(-1)**i) @ q).to_matrix().to_4x4() @ Matrix.Scale(s.x*(1.12-.12*e), 4)
def settle_(M, d):
    """After the touch: flat for a moment, then full again."""
    p, q, s = M.decompose(); k = .20*math.exp(-d/2.)*math.cos(d*1.5) if d >= 0 else 0; return Matrix.LocRotScale(p, q, Vector((s.x*(1+.5*k), s.x*(1+.5*k), s.x*(1-k))))
def pose(f):
    """The lens on a ball round the tower: el 90 is straight above. The top view turns slowly and climbs with the rings."""
    if f > 300: f = f-film.END
    az = float(spline(f, [(-20, -96.), (0, -90.), (48, -78.), (138, -40.), (170, 40.), (182, 74.), (192, 80.)])); el = float(spline(f, [(0, 89.9), (134, 89.9), (147, 62.), (160, 17.), (172, 6.), (192, 3.)]))
    D = float(spline(f, [(-20, 352), (0, 350.), (48, 330.), (134, 268.), (160, 200.), (175, 90.), (188, 22.), (192, 18.5)])); lens = float(spline(f, [(0, 100), (134, 100), (160, 62), (192, 50)])); T = np.array(spline(f, [(0, (0, 0, 1.)), (48, (0, 0, 3.)), (134, (0, 0, 20.)), (160, (0, 0, 15.)), (174, (0, 0, 20.)), (192, (0, 0, 19.6))]), float); y = float(spline(f, [(0, .60), (48, .605), (134, .645), (160, .57), (178, .53), (192, .52)]))
    a, e = math.radians(az), math.radians(el); o = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); up = Vector((-math.cos(a)*math.sin(e), -math.sin(a)*math.sin(e), math.cos(e))); T = Vector(T); R0 = 16.5*smooth(ramp(f, 160, 182)); T = T+Vector((math.cos(a), math.sin(a), 0))*R0; sh = -(y-.5)*2*D*18/lens*up
    return dict(loc=tuple(T+o*D+sh), at=tuple(T+sh), up=tuple(up), lens=lens, fstop=float(spline(f, [(0, 9), (150, 9), (172, 9), (192, 11)])), focus=float(max(8., D-2.)))
def build(F):
    FR = list(F); f0, f1 = FR[0], FR[-1]; g_ = lambda f: f-film.END if f > 300 else f; cam = begin(100); s_ = daylight(az=128, el=43, power=8.4, hex_='#FFE9C4', sky=.75, angle=.55); gobo(s_, (0, 0, 4), 190, (3, 4), (46., 52.), 3.2, 46, 5, 60, (6, 4), 700)
    K = kinds(); mesh_obj('ground', [(-500, -500, 0), (500, -500, 0), (500, 500, 0), (-500, 500, 0)], [(0, 1, 2, 3)], paper('b-blue', '#1F5BEA', '#1A50DC', rough=.7, scale=.5), False); tray(); lf = leaf('leaf', 40, 27, leaf_mat(), 3); L0 = put_(lf, Matrix.Translation((0, 0, .8)) @ Matrix.Rotation(.62, 4, 'Z'), name='leaf'); n0 = [r[1] for r in RINGS]
    late = min(g_(f) for f in FR) > 100
    for r, i, k, w, M in spots():
        b = born(r, i, n0[r]); me = K[k][w % len(K[k])]
        if all(g_(f) < b-FALL-1 for f in FR): continue
        o = put_(me, M)
        if all(g_(f) > b+16 for f in FR): continue
        def at_(f):
            f = g_(f)
            if f >= b: return settle_(M, f-b)
            return fly(M, clamp((f-(b-FALL))/FALL), r, i)
        bake(o, FR, [at_(f) for f in FR], [g_(f) >= b-FALL for f in FR])
    # leaves: a fresh star of them opens on the beat before each ring
    for j, (r, M) in enumerate(rosettes()):
        b = -99 if r == 0 and 0 else 48+12*(r-1)-3 if r else 24
        if r == 0 or all(g_(f) < b-1 for f in FR): continue
        o = put_(K['bed'][j % 3], M, name='bed'); a = .06*(j % 7)
        if any(g_(f) < b+10 for f in FR): bake(o, FR, [Matrix.Rotation((1-out3(ramp(g_(f), b+a*9, b+6+a*9)))*1.1, 4, 'Z') @ M @ Matrix.Translation((-.5, 0, 0)) @ Matrix.Scale(max(.01, back(ramp(g_(f), b+a*9, b+6+a*9), 1.2)), 4) @ Matrix.Translation((.5, 0, 0)) for f in FR], [g_(f) >= b+a*9 for f in FR])
    if any(g_(f) > 60 for f in FR):
        co = core_(); lv = [r[3]-2.2 for r in RINGS]+[33.6]; bake(co, FR, [Matrix.Diagonal((1, 1, max(.02, lv[int(clamp((g_(f)-46)//12, 0, 8))]/33.6*.9), 1)) for f in FR], [g_(f) > 60 for f in FR]); T_ = stance(TOP, (0, 0, 1), .4)
        o = put_(K['top'][0], T_); bake(o, FR, [settle_(T_, g_(f)-144) if g_(f) >= 144 else fly(T_, clamp((g_(f)-138)/6.), 9, 0) for f in FR], [g_(f) >= 138 for f in FR])
    if max(FR) >= AO-2:                                                                    # the giant petals of the last light, in two layers, drawing away from the middle
        wm = petal_mat('b-giant', '#B04E00', '#D88A00', '#E2A614', .30, .55, 0.); U, V = petal_grid(40, 21); g2 = np.random.default_rng(4)
        for i in range(26):
            lay = i % 2; a = 2*math.pi*i/26+g2.normal(0, .04); w_ = .23*(1+.2*g2.random()); W = w_*np.clip(np.sin(np.pi*np.clip(U*.80+.10, 0, 1)), 0, 1)**.6; Z = .5*W*V**2+.16*U*(1-U)+.035*(1-U)*np.sin(V*5+i*2)+.012*np.sin(V*13+i+U*5); o = put_(grown('giant', [(np.stack([-1.5*U, V*W, Z], -1), .7+.3*g2.random(), g2.random())], wm), Matrix(), name='giant'); a_, lay_, dl = a, lay, 1.6*g2.random()
            def way(f, a=a, lay=lay, dl=dl): u = ramp(f-AO, -3.+dl+lay*1.4, 9.+dl+lay*1.4); r = .02+2.75*u**1.7; return a, r, 30.+4*lay, 1.+.7*u
            M = []
            for f in FR: k = pose(f); a, r, z, sc_ = way(f); h = z*18/k['lens']; M.append(cam_matrix(k) @ Matrix.Translation((math.cos(a)*(r+1.05)*h, math.sin(a)*(r+1.05)*h, -z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-.5*ramp(r, .1, 2.), 4, 'Y') @ Matrix.Scale(h*sc_, 4))
            bake(o, FR, M, [True for f in FR]); 
    if late: wall = mesh_obj('wall', [(-1500, 330, -5), (1500, 330, -5), (1500, 330, 900), (-1500, 330, 900)], [(0, 1, 2, 3)], paper('b-blue', '#1F5BEA', '#1A50DC', rough=.7, scale=.5), False); wall.rotation_euler = (0, 0, math.radians(120))
    sb = area('sheet', (40, -60, 420), (0, 0, 0), 330, 330000., '#FFF1D8'); sb.visible_camera = False
    Cam(cam, pose, FR); return None, lambda f: dict(bloom=.07, vig=.12, contrast=1.05, sat=1.06, ev=.05)
