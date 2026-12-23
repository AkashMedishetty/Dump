"""240-288: tang. A raw green mango turns in the air. One stroke of light, and it is slices: they open like a hand of cards, stand, and drop."""
from ten.ugadi.things import *
A = START['u06_tang']; BOUNCES = (6, 2); CUT = 12; N_ = 7; UP = 15.
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=-72, el=36, power=6.6, hex_='#FFE8C2', sky_hex='#7FA8FF', sky=.6, angle=.6); golden(); c = cloth(folds=1.5, flat=0., seed=6); c.location = (0, 10, 0); curtain(52.); g = np.random.default_rng(5); leaf_gobo(s_, (6, 46, 0), 50, F=FR, T=T_, rows=((9, 0.),))
    S = mango_slices(4.5, 2.7, N_); piv = Vector((0, 0, -5.6))
    for i, (o, y) in enumerate(S):
        k = i-(N_-1)/2; M_ = []
        for f in FR:
            t = T_(f); o_ = back(ramp(t, CUT+1, CUT+12), 1.5); d = max(0, t-33-1.1*abs(k)); turn = math.radians(-64+64*smooth(ramp(t, -4, CUT+6))); fan = math.radians(19.5*k)*o_; hop = .35*math.sin(min(1, max(0, t-CUT)/6)*math.pi); yy = y*(1-.62*o_)
            M_.append(Matrix.Translation((0, 0, UP+.5*math.sin(t*.07)+hop)) @ Matrix.Rotation(-math.radians(8)*(1-o_), 4, 'Y') @ Matrix.Translation((.05*k*d, 0, -.028*d*d-.05*d)) @ Matrix.Translation(piv) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(fan, 4, 'Y') @ Matrix.Rotation(.022*d*(1 if k > 0 else -1), 4, 'X') @ Matrix.Translation(-piv) @ Matrix.Translation((0, yy*1.0, 0)))
        bake(o, FR, M_)
    tw = principled('u-twig', '#8A9A4A', rough=.6); fast('stalk', *rope(bez((.35, 0, 4.2), (.45, 0, 5.0), (.9, .1, 5.9), n=10), .16, 14), tw, True, S[N_//2][0]); lf = [link_mesh(*mango_leaf(seed=q, L_=8.), leaf_mat()) for q in (1, 2)]
    for q in (0, 1): l = inst_of('leaf', lf[q], S[N_//2][0]); l.matrix_basis = Matrix.Translation((.8, .1, 5.7)) @ Matrix.Rotation((-1.95, 1.7)[q], 4, 'Y') @ Matrix.Rotation(.4-q, 4, 'Z'); l.visible_shadow = False
    # the blade: bright steel, there for three frames
    st = chrome('u-steel', '#E6EAF2', .05); bl = empty('blade'); mesh_obj('b', *plate_(24., 3.4), st, False, bl); bake(bl, FR, [Matrix.Translation((mix(-26, 26, ramp(T_(f), CUT-3, CUT+3)), -5.2, UP+mix(13, -13, ramp(T_(f), CUT-3, CUT+3)))) @ Matrix.Rotation(math.radians(38), 4, 'Y') @ Matrix.Rotation(math.radians(-24), 4, 'X') for f in FR], [CUT-4 < T_(f) < CUT+4 for f in FR])
    jd = wet('u-drop6', '#FBFFE6', 1.35, 0., shadow='#F6FFE0'); q = ball('dr', .13, jd, seg=16); me = q.data; bpy.data.objects.remove(q)
    for i in range(110):
        d = Vector((g.normal(0, .9), g.normal(-.4, .6), g.normal(.35, .8))); p0 = Vector((g.uniform(-3.4, 3.4), -1.5, g.uniform(-4.6, 4.6))); k = g.uniform(.3, 1.5)**1.5; o = inst_of('juice', me); bake(o, FR, [Matrix.Translation(Vector((0, 0, UP))+p0+d*(5.*(1-math.exp(-max(0, T_(f)-CUT)/5.))+.12*max(0, T_(f)-CUT))-Vector((0, 0, .0075*max(0, T_(f)-CUT)**2))) @ Matrix.Scale(k, 4) for f in FR], [T_(f) > CUT for f in FR])
    a = area('fill', (-26, -36, 24), (0, 0, UP), 26, 4600., '#DCE8FF'); a.visible_glossy = True; area('strip', (22, -20, 30), (0, 0, UP), 4, 2600., '#FFFFFF', 34)
    pc = path_cam([(-3, (-7., -27., 10.), (.0, 0, UP-1.6), 8., 45, 10., (0, -2.5, UP)), (CUT, (-2., -31., 12.), (0, 0, UP-2.4), 2., 45, 10., (0, -2.5, UP)), (24, (3.2, -39., 16.), (0, 0, UP-2.9), -2., 45, 10., (0, -1.5, UP)), (34, (4.4, -38., 17.), (0, 0, UP-2.9), -3., 45, 10., (0, -1.5, UP)), (50, (5., -26., 21.), (0, 0, UP-7.5), -6., 45, 10., (0, -1.5, UP-6))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.04)
def plate_(L_, h): V = [(-L_/2, 0, -h/2), (L_/2, 0, -h/2), (L_/2, -.16, h/2), (-L_/2, -.16, h/2), (-L_/2, .16, h/2), (L_/2, .16, h/2)]; return V, [(0, 1, 2, 3), (1, 0, 4, 5), (3, 2, 5, 4)]
