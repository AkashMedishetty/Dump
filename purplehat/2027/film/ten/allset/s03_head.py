"""144-204: headset. A headset jumps on to its hook, the boom swings down, a small light goes on. Forty more do the same, in one wave. Then into the small light."""
from ten.allset.things import *
A = START['s03_head']; BOUNCES = (4, 2); PX_, PZ_ = 33., 40.; COLS, ROWS = 9, 5; HOOK = 12.; TURN = 38.; LEDP = (-9.98, -3.0, -19.4)
NAMES = ('Asha', 'Ravi', 'Leela', 'Kiran', 'Farah', 'Dev', 'Meera', 'Arjun', 'Zoya', 'Imran', 'Nisha', 'Joseph', 'Tara', 'Vikram', 'Sana')
def headset():
    """Meshes: (body, boom). The underside of the band is at 0, it hangs in the x-z plane; the boom turns about the axis of the left cup (+x), at (9, 0, -17.5)."""
    wh, dk, bl, ch, br = coat('a-shell', '#F6F7FB', .28, .04), principled('a-pad', '#141B52', rough=.62, spec=.3, sheen=.3), ink_blue('a-hsblue', '#1C55EE', .28, .6), chrome(), principled('a-foam', '#101440', rough=.95, spec=.1); P = []
    def lathe_x(prof, c, sx, m, seg=48): 
        V, F = [], []; n = len(prof)
        for k in range(seg): a = 2*math.pi*k/seg; V += [(c[0]+sx*z, c[1]+r*math.cos(a), c[2]+r*math.sin(a)) for r, z in prof]
        for k in range(seg): k2 = (k+1) % seg; F += [(k*n+i, k2*n+i, k2*n+i+1, k*n+i+1) for i in range(n-1)]
        P.append((V, F, m))
    def swept(pts, w, th, m, bulge=.0):                                                       # a band: rounded section, w along y, th outwards
        pts = np.asarray(pts, float); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.cross(T, [0, 1., 0]); s = 20; a = np.linspace(0, 2*math.pi, s+1)[:-1]; sec = np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.5*w/2, np.sign(np.sin(a))*np.abs(np.sin(a))**.7*th/2], 1); n = len(pts); u = np.linspace(0, 1, n); k = 1-np.maximum(0, np.abs(u-.5)*2-.93)/.07*.75; V = np.concatenate([pts[i]+(sec[:, :1]*[0, 1., 0]+sec[:, 1:]*N_[i])*k[i] for i in range(n)]); F = [(i*s+j, i*s+(j+1) % s, (i+1)*s+(j+1) % s, (i+1)*s+j) for i in range(n-1) for j in range(s)]+[tuple(range(s))[::-1], tuple(range((n-1)*s, n*s))]; P.append((V, F, m))
    arc = lambda R, h, a0, a1, z0=0., n=60: [(R*math.sin(a), 0, z0+h*math.cos(a)) for a in np.linspace(a0, a1, n)]
    swept(arc(9.1, 10., -1.62, 1.62, -8.2), 3.3, .55, 0); swept(arc(8.4, 9.0, -.95, .95, -8.2), 3.0, 1.5, 1)
    for sx in (-1, 1):
        c = (sx*6.4, 0, -17.5); lathe_x([(0, 3.7), (3.0, 3.7), (3.55, 3.55), (4.3, 2.7), (4.55, 1.8), (4.55, .9), (4.3, .4), (0, .4)], c, sx, 0); lathe_x([(4.2, .5), (4.75, .1), (4.95, -.8), (4.6, -1.7), (3.6, -1.9), (2.7, -1.3), (2.5, -.2), (0, -.2)], c, sx, 1); lathe_x([(0, 3.95), (2.25, 3.92), (2.5, 3.75), (2.55, 3.4)], c, sx, 2)
        for y in (-1.0, 1.0): P.append((*tube_part((sx*9.1, y, -7.6), (sx*9.0, y, -14.4), .2, 12), 3))
        P.append((*tube_part((sx*9.05, -4.7, -17.5), (sx*9.05, -4.4, -17.5), .5, 14), 3))
        swept([(sx*(8.9+.25*math.sin(q)), 4.95*math.sin(a), -17.5+4.95*math.cos(a)) for a, q in zip(np.linspace(-1.55, 1.55, 30), np.linspace(0, 3.14, 30))], .0, .0, 3) if 0 else P.append((*tube_mesh([(sx*9.05, 5.0*math.sin(a), -17.5+5.0*math.cos(a)) for a in np.linspace(-1.6, 1.6, 30)], .28, 12, 2), 3))
    cb = [(-9.2, 0, -22.), (-9.4, .3, -26), (-8.9, .8, -32), (-9.3, .5, -39), (-9.0, .2, -45)]; P.append((*tube_mesh(bez(*cb, n=10), .30, 12, 2), 1)); P.append((*tube_mesh([(-9.0, .2, -45), (-9.0, .2, -49)], .62, 16, 3), 3))
    body = link_out(merged('headset', P, [wh, dk, bl, ch, br])); P2 = []
    b = bez((1.9, 0, 0), (2.1, -2.6, -.2), (1.6, -6., -1.2), (-.6, -10., -1.8), (-3.6, -12.4, -1.6), n=14); P2.append((*tube_mesh(b, .26, 14, 3), 0)); P2.append((*ball_part((-4.6, -12.9, -1.5), 1.25, (1.35, 1, 1), 14, 20), 1)); P2.append((*tube_part((1.2, 0, 0), (2.5, 0, 0), 1.25, 28), 1)); P2.append((*tube_part((2.45, 0, 0), (2.5, 0, 0), 1.25, 28, .02), 1))
    return body, link_out(merged('boom', P2, [chrome(), br]))
def swing(t, t0, a, w=.62, d=6.): return a*math.exp(-(t-t0)/d)*math.cos((t-t0)*w) if t >= t0 else a
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = daylight(az=226, el=33, power=5.4, hex_='#FFE2BC', angle=.5, sky=.50); gobo(s_, (10, 0, -30), 520, (3, 5), (74., 74.), 5., 46, 5, 60, (10, 10), 1500)
    mesh_obj('wall', [(-900, 0, -700), (900, 0, -700), (900, 0, 700), (-900, 0, 700)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False)
    HM, BM = headset(); ch = chrome(); hk = link_out(merged('hook', [(*tube_mesh(bez((0, 0, .1), (0, -5, -.2), (0, -9.2, -.4), (0, -11.4, .5), (0, -12., 2.2), n=10), .42, 18, 5), 0), (*ball_part((0, -12.05, 2.6), .85, (1, 1, 1), 12, 18), 0)]+[(*tube_part((0, 0, -.5), (0, -.7, -.5), 2.1, 40), 0), (*tube_part((0, -.7, -.5), (0, -.71, -.5), 2.1, 40, .02), 0)], [ch])); lab = principled('i-white', '#FFFFFF', rough=.5, spec=.3)
    onm = {}; hero = (4, 2); global WHERE
    for r in range(ROWS):
        for c in range(COLS):
            x, z = (c-hero[0])*PX_, (hero[1]-r)*PZ_; first = (c, r) == hero; di = math.hypot((c-hero[0]), (r-hero[1])*1.1); t0 = HOOK if first else 17.+3.7*di+1.4*hash1(c*7+r, 1); k = c*11+r; rr = lambda q: hash1(k, q)-.5
            put(hk, None, Matrix.Translation((x, 0, z)))
            text(NAMES[(c*4+r*7) % len(NAMES)], 2.7/TYPE_K, lab, (x, -.05, z+6.2), (math.pi/2, 0, 0), 'AnekLatin-ExpandedSemiBold')
            if max(T_(f) for f in FR) < t0-10: continue
            root = empty('hs'); put(HM, root); boom = put(BM, root); M, MB, vis = [], [], []; tb = t0+4
            for f in FR:
                t = T_(f); u = clamp((t0-t)/9.); q = swing(t, t0, 15.*(1 if rr(2) > 0 else -1), .60, 6.5) if t >= t0 else 15.*(1 if rr(2) > 0 else -1); hop = 2.2*math.sin(math.pi*ramp(t, t0, t0+3.5))*(t < t0+3.5)
                p = Vector((x+(70+60*rr(1))*u, -8.6-46*math.sin(math.pi*u*.55)-20*u, z-.1-230*u**1.25+26*math.sin(math.pi*min(1, u*2.2))*(u < .45)))
                M.append(Matrix.Translation(p+Vector((0, 0, hop*.5))) @ Matrix.Rotation(math.radians(q*(1-u)+u*(200*rr(3)+60)), 4, 'Y') @ Matrix.Rotation(math.radians(TURN+swing(t, t0, 26., .45, 8.)*(1-u)+u*150*rr(4)), 4, 'Z') @ Matrix.Rotation(math.radians(-90*u+swing(t, t0, 9., .8, 5.)*(1-u)), 4, 'X') @ Matrix.Translation((0, 0, 0))); vis.append(t > t0-10)
                MB.append(Matrix.Translation((9.7, 0, -17.5)) @ Matrix.Rotation(math.radians(-112*(1-back(ramp(t, tb, tb+7), 2.6))+4), 4, 'X'))
            bake(root, FR, M, vis); [bake_vis(o, FR, vis) for o in root.children]; bake(boom, FR, MB)
            m = glow('a-led%d' % k, '#3F86FF', FR, lambda f, tb=tb: 0. if T_(f) < tb+8 else 9.+40*math.exp(-(T_(f)-tb-8)/3.)); o = lathe('led', [(0, .06), (.30, .05), (.36, 0)], m, 32, root, LEDP); o.rotation_euler = (0, -math.pi/2, 0); bake_vis(o, FR, vis)
            rg = lathe('ledring', [(.36, 0), (.38, .12), (.52, .12), (.55, 0)], ch, 32, root, LEDP); rg.rotation_euler = (0, -math.pi/2, 0); bake_vis(rg, FR, vis)
            if first: HR = root; HM_ = dict(zip(FR, M))
    WHERE = dict(led=(HR, LEDP))
    rest = Matrix.Translation((0, -8.6, 0)) @ Matrix.Rotation(math.radians(TURN), 4, 'Z'); LP = rest @ Vector(LEDP); nrm = (rest.to_3x3() @ Vector((-1, 0, 0))).normalized()
    area('front', (60, -160, 60), (0, 0, -10), 90, 3.2e4, '#EAF0FF'); a = area('edge', (-90, -40, 40), (0, 0, -10), 40, 3.0e4, '#FFFFFF', 120)
    e0, e1 = LP+nrm*2.2, LP+nrm*.35
    pc = path_cam([(-3, (34, -58, -34), (2, -6, -12), 10., 34, 8., (0, -9, -12)), (8, (27, -56, -22), (2, -7, -12.), 6., 38, 8., (0, -9, -12)), (17, (24, -60, -15), (1, -7, -14.), 2., 40, 8., (4, -9, -14)), (24, (24, -78, -8), (0, -7, -18.), -2., 38, 8., (4, -9, -14)), (40, (8, -262, 0), (2, 0, -44.), -1., 34, 8., (4, -9, -14)), (50, (4, -268, 0), (2, 0, -45.), 0., 34, 8., (4, -9, -14)), (56, tuple(LP+nrm*34+Vector((0, -8, 2))), tuple(LP), 8., 40, 10., tuple(LP)), (60, tuple(e0), tuple(LP), 20., 45, 14., tuple(LP)), (62, tuple(e1), tuple(LP), 24., 45, 14., tuple(LP))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.10, vig=.13, contrast=1.10, sat=1.04)
