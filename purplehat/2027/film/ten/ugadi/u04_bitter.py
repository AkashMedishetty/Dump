"""144-192: bitter. Neem flowers come down like slow snow on to the dark juice. Each one is a centimetre across. They settle, and the surface feels every one."""
from ten.ugadi.things import *
A = START['u04_bitter']; BOUNCES = (5, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=48, el=34, power=7.6, hex_='#FFE8C4', sky_hex='#6E9CFF', sky=.38, angle=.6); golden(); g = np.random.default_rng(8); jm = wet('u-liquid', '#FFFFFF', 1.35, .0, .34, '#C9600F', '#FFE9CC')
    me = [neem_flower(1., i, 1.75) for i in range(4)]+[neem_flower(.72, 7, 1.6), neem_flower(.45, 8, 1.45)]; P = []; k = 0
    while len(P) < 52 and k < 40000:
        k += 1; x, y = g.uniform(-6.4, 6.4), g.uniform(-1.7, 15)
        if all((x-p[0])**2+(y-p[1])**2 > 1.95**2 for p in P): P.append((x, y))
    g.shuffle(P); land = []; L_ = []
    for i, (x, y) in enumerate(P): t0 = -9+i*.98 if i % 4 else -40.; L_.append(t0); land.append((x, y, t0, .11))
    hf = lambda X, Y, t: rings(X, Y, t, [q for q in land if t-60 < q[2] < t])+.014*np.sin(X*.7+t*.09)*np.cos(Y*.5+t*.06)
    q = np.linspace(-1, 1, 260); s = q*13*(1+2.2*np.abs(q)**5); X, Y = np.meshgrid(s, s+4); S = [np.stack([X, Y, hf(X, Y, T_(f))], -1).reshape(-1, 3) for f in FR]; w = fast('water', S[0], grid_faces(260, 260), jm); shape_anim(w, FR, S)
    pm, k = flesh('u-pulp', '#A5480F', .5, (1., .45, .12), .8, .6, 0.); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; Po = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(M('ADD', noise(Po, .28, 5, .6, 1.2), M('MULTIPLY', noise(Po, 2.2, 4, .6), .3)), .48, .85, 0, 1, True), '#5A2006', '#A5480F'), b.inputs['Base Color']); mesh_obj('pulp', [(-60, -60, -1.5), (60, -60, -1.5), (60, 60, -1.5), (-60, 60, -1.5)], [(0, 1, 2, 3)], pm, False)
    for i, ((x, y), t0) in enumerate(zip(P, L_)):
        o = inst_of('neem', me[i % 6 if i % 3 else i % 4]); ax, w_ = spin(g, .15); p = g.uniform(0, 6.3); lie = rot(spin(g)[0], g.normal(0, .30) if i % 7 else 1.25); wd = g.uniform(.5, 1.5); M_ = []
        for f in FR:
            t = T_(f); d = max(0., t0-t); zz = float(hf(np.array(x), np.array(y), t)) if d == 0 else 0.; tilt = Matrix.Rotation(.10*math.sin(t*.12+p)*(1 if d == 0 else 0), 4, 'X'); M_.append(Matrix.Translation((x+wd*math.sin(d*.13+p)*min(1, d/8)-.0*d, y+.5*math.sin(d*.10+p)*min(1, d/8), .10+zz+.235*d+.16*math.sin(d*.26)*min(1, d/8))) @ tilt @ rot(ax, w_*d*min(1, d/10)) @ lie @ Matrix.Rotation(p+.004*t, 4, 'Z'))
        bake(o, FR, M_)
    a = np.linspace(.1*math.pi, .9*math.pi, 90); z = np.linspace(-1, 6.5, 24); A_, Z_ = np.meshgrid(a, z); R_ = 25+3*np.clip((Z_+1)/7.5, 0, 1)**.5; br = beaten('u-brass2', '#E8B04C', .15, .8, .045); fast('wall', np.stack([R_*np.cos(A_), R_*np.sin(A_)+0, Z_], -1).reshape(-1, 3), grid_faces(24, 90)[:, ::-1], br).visible_shadow = False; tube('rim', [(28.2*math.cos(t), 28.2*math.sin(t), 6.6) for t in a], .4, br, 20, 4).visible_shadow = False; curtain(80.)
    a_ = area('fill', (-26, -30, 24), (0, 0, 0), 26, 2600., '#CFE0FF'); a_.visible_glossy = False; area('strip', (-16, 22, 14), (0, 2, 0), 3, 900., '#FFFFFF', 24)
    pc = path_cam([(-3, (-4.6, -15., 7.6), (.2, 0, 2.6), 6., 50, 10., (0, -.8, 1.4)), (16, (-2.6, -14.6, 8.4), (0, 0, 1.5), 3., 50, 10., (0, -.4, .4)), (34, (0., -13.4, 10.4), (0, -.6, 0.), 0., 50, 10., (0, 0, .2)), (50, (2.4, -11.4, 12.4), (0, -1.2, 0.), -4., 50, 10., (0, 0, .2))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.03)
