"""0-72: "You're invited." A white card on a blue ribbon, in hard morning sun in front of a blue wall. The letters stand on it. Some of them let go: "in" stays.
540-720: the same card at the end. "You're in." It turns round: the mark. It turns again, and the letters come back for the next guest."""
from ten.kit import *
A, B = START['i01_invited'], START['i10_in']; BOUNCES = (4, 2); CW_, CH_, CT_ = 15., 21., .16; WALL = 4.6; PX = 61.                      # PX: pixels of the picture to a centimetre when the card is read
SZ = 176/PX/TYPE_K; X0, Y1, Y2 = -6.25, 1.45, -1.75; LIFT = 40; HANG = 15.                                                                            # size, left edge, the two baselines; the card hangs from a point HANG above its middle. At LIFT the word "in" leaves the card and becomes the word on the picture (words.js)
LINES = (("You're", Y1), ('invited.', Y2))
def outline(w, h, r, n=10): return [(x, y-h/2) for x, y in rounded(w, h, r, n)]
def blue_card():
    """The card: white in front, electric blue on the back with the mark on it, a slot for the clip."""
    root = empty('card'); P = np.array(outline(CW_, CH_, .55)); slot = [(x, y+CH_/2-1.45) for x, y in outline(2.4, .55, .26, 8)][::-1]; w = paper('i-stock', '#FCFCFB', '#F4F3F0', scale=1.2, rough=.85); bl = coat('i-backblue', '#1C55EE', .42, .03, spec=.3)
    body = empty('b', (0, 0, 0), root); f = cut_sheet('front', P, [np.array(slot)], CT_*.5, [w, w], 1, body); b = cut_sheet('back', P, [np.array(slot)], CT_*.5, [bl, bl], 1, body); b.location = (0, CT_*.5, 0)
    W = 9.6; k = W/LOGO['w']; ink = principled('i-white', '#FFFFFF', rough=.5, spec=.3)
    for V, F, kind in flat_mark(W, 0, 1.2): mesh_obj('mark', [(-x, CT_+.012, y) for x, y in V], [tuple(q)[::-1] for q in F], ink, False, body)
    for s, sz, y, face in (('PurpleHat Events', 1.02, -2.75, 'AnekLatin-ExpandedSemiBold'), ('We compose experiences.', .80, -4.15, 'AnekLatin-ExpandedMedium')): text(s, sz/TYPE_K, ink, (0, CT_+.014, y), (math.pi/2, 0, math.pi), face, 0., 'CENTER', body)
    return root
def ribbon_(root, col='#1C55EE'):
    """The clip and the woven ribbon it hangs on, up and out of the picture. Returns the ribbon's root, which does not turn with the card."""
    ch = chrome(); st = weave('i-rib', col, .16); hk = empty('hook', (0, CT_/2, CH_/2-1.45), root); tube('ring', [(0, .55*math.sin(a), .85+.95*math.cos(a)) for a in np.linspace(math.pi, -math.pi*.92, 40)], .13, ch, 14, 4, hk); turned_('swivel', [(0, 1.7), (.34, 1.7), (.40, 1.8), (.40, 2.5), (.30, 2.62), (.30, 2.9), (0, 2.9)], ch, 40, hk)
    up_ = empty('strap', (0, CT_/2, CH_/2+1.45)); rbox('crimp', 1.7, .5, 1.1, .12, ch, loc=(0, 0, .55), parent=up_); V, F = [], []; n = 60
    for i in range(n): z = 1.0+i*.6; V += [(-.75, -.05+.10*math.sin(z*.3), z), (.75, -.05+.10*math.sin(z*.3+.4), z)]; F += [(2*i, 2*i+1, 2*i+3, 2*i+2)] if i < n-1 else []
    r = mesh_obj('ribbon', V, F, st, True, up_); m = r.modifiers.new('s', 'SOLIDIFY'); m.thickness = .07; uvs_(r); return up_
def uvs_(o):
    V = np.array([v.co[:] for v in o.data.vertices]); uvs(o, V[:, [0, 2]])
def letters_(parent):
    """Every letter its own solid. Returns {(line, number): (object, x, y, width)}; x, y of its foot on the card."""
    m = principled('i-ink', '#1B0850', rough=.42, spec=.4, coat=.3, coat_rough=.2); L = {}
    for j, (s, y) in enumerate(LINES):
        for i, (ch, o, x, w) in enumerate(solid(s, SZ, m, .22, .018)): o.parent = parent; L[j, i] = (o, X0+x, y, w)
    return L
def dress(root, signed=None, F=None):
    """The small print: a line to sign on, a code, place and date."""
    ik = principled('i-print', '#1B0850', rough=.6, spec=.2); z = -.012; Q = [r.strip() for r in open(os.path.dirname(__file__)+'/qr.txt')]; V, Fc = [], []; s = 4.0/25; x0, y0 = 2.45, -4.6
    for j, r in enumerate(Q):
        for i, c in enumerate(r):
            if c == '1': b = len(V); V += [(x0+a*s, z, y0-b_*s) for a, b_ in ((i, j), (i, j+1), (i+1, j+1), (i+1, j))]; Fc.append((b, b+1, b+2, b+3))
    mesh_obj('code', V, Fc, ik, False, root); mesh_obj('rule', [(X0+a*7.2, z, -6.9+b*.035) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 2, 3)], ik, False, root)
    for s_, y in (('12.03.27', -7.75), ('Hyderabad', -8.5)): text(s_, .62/TYPE_K, ik, (X0, z, y), (math.pi/2, 0, 0), 'AnekLatin-ExpandedMedium', 0., 'LEFT', root)
def sign_(root, FR):
    """The name from the second scene, on its line. It goes while the card shows its back."""
    from ten.inn.i02_sign import NAME_
    P = bez(*[(x, y, 0) for x, y in NAME_[:46]], n=10); P, u = along(P, .05); k = .74; P = np.c_[X0+.35+P[:, 0]*k, np.full(len(P), -.02), -6.78+P[:, 1]*k]; o = tube('sign', P, .045, principled('i-ink-wet', '#1546E0', rough=.3, spec=.5), 8, 2, root); o.scale = (1, .4, 1); bake_vis(o, FR, [f < B+153 for f in FR])
def when(j, i):
    """Frame (from the start of the film) at which a letter lets go, None for the two that stay."""
    if j == 0: return 24+1.7*i
    return None if i < 2 else 25.+1.7*(7-i)
def home(j, i):
    """Frame at which it is back in its place, at the end of the film."""
    return 700.+1.3*i if j == 0 else 706.+1.1*(i-2)
def swing(f):
    """The card on its ribbon: sway in its plane, turn about the ribbon (degrees), lift. The same at 0 and 720."""
    w = 2*math.pi*f/720.; s = 1.1*math.sin(3*w+.4)+.5*math.sin(7*w+1.)-(1.1*math.sin(.4)+.5*math.sin(1.)); y = 5.*math.sin(4*w)+1.8*math.sin(9*w)
    if f < 200:
        for t0, a in ((24, -1.4), (31, 1.8), (36, -1.2)): d = f-t0; s += a*math.sin(d*.42)*math.exp(-d/16.)*ramp(d, 0, 2) if d > 0 else 0; y += 3.2*a*math.sin(d*.30)*math.exp(-d/18.) if d > 0 else 0
    if f >= B:
        t = f-B; turn = 360*3*out3(ramp(t, -8, 22))-360*3 if t < 22 else 0; turn += 180*back(ramp(t, 72, 86), 1.1)+180*back(ramp(t, 146, 160), 1.1); y = y*(1-.6*ramp(t, 60, 80)*(1-ramp(t, 150, 178)))+turn
        for t0, a in ((22, 1.2), (86, 1.5), (160, -1.5)): d = t-t0; s += a*math.sin(d*.40)*math.exp(-d/14.)*(1-ramp(f, 700, 719)) if d > 0 else 0
    return s, y
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= B; cam = begin(50); s_ = daylight(az=232, el=36, power=5.0, hex_='#FFF3E4', angle=.5); gobo(s_, (1., WALL, -1.), 95, (2, 3), (21., 23.), 1.3, 26, 5, 15, (4, 3), 320)
    mesh_obj('wall', [(-260, WALL, -260), (260, WALL, -260), (260, WALL, 260), (-260, WALL, 260)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False)
    root = blue_card(); dress(root); up_ = ribbon_(root); L = letters_(root); face = Matrix.Rotation(math.pi/2, 4, 'X')
    pose = {f: swing(f) for f in FR}; pv = Matrix.Translation((0, 0, HANG)); back_ = Matrix.Translation((0, 0, -HANG)); bake(root, FR, [pv @ Matrix.Rotation(math.radians(pose[f][0]), 4, 'Y') @ back_ @ Matrix.Rotation(math.radians(pose[f][1]), 4, 'Z') @ Matrix.Translation((0, -CT_/2, 0)) for f in FR]); bake(up_, FR, [pv @ Matrix.Rotation(math.radians(pose[f][0]), 4, 'Y') @ back_ @ Matrix.Translation((0, 0, CH_/2+1.45)) @ Matrix.Rotation(math.radians(.12*(pose[f][1] % 360 if pose[f][1] % 360 < 180 else pose[f][1] % 360-360)), 4, 'Z') for f in FR])
    for (j, i), (o, x, y, w) in L.items():
        M, vis = [], []; t0 = when(j, i); r = lambda k: hash1(i+10*j, k)-.5; stop = j == 1 and i == 7                         # stop: the full stop moves up to "in"
        for f in FR:
            u = 0.; t = f-B; q = (x, y); fly = None
            if t0 is not None:
                if f < B: u = max(0., f-t0)
                elif stop: q = (X0+advance('in', SZ)+w/2 if t < 158 else mix(X0+advance('in', SZ)+w/2, x, back(ramp(f, 704, 714), 1.2)), y)
                elif j == 0: u = 0.
                else: fly = home(j, i)-f
            v = True
            if fly is not None: u = max(0., fly*1.05); v = u < 26 and t > 100
            if u > 26 and f < B: v = False
            if t0 is None and LIFT <= f < 300: v = False
            g = .30; d = max(u-1.5, 0); hop = 1.5*(1-math.exp(-u/2.)) if u else 0; X = q[0]+r(1)*.55*d; Y = q[1]+(.55*math.sin(min(u, 3)/3*math.pi) if u else 0)-g*d*d*.5; Z = hop+.16*d
            M.append(face @ Matrix.Translation((X, Y, Z+.235)) @ Matrix.Translation((0, SZ*.24, 0)) @ Matrix.Rotation(math.radians(r(2)*26*d), 4, 'Z') @ Matrix.Rotation(math.radians((9+r(3)*14)*d), 4, 'X') @ Matrix.Rotation(math.radians(r(4)*22*d), 4, 'Y') @ Matrix.Translation((-w/2, -SZ*.24, 0))); vis.append(v)
        bake(o, FR, M, None if all(vis) else vis)
    if late: sign_(root, FR)
    global WHERE; WHERE = dict(left=(L[1, 0][0], (0, 0, .22)), right=(L[1, 1][0], (L[1, 1][3], 0, .22)), top=(L[1, 0][0], (0, SZ*TYPE_K, .22)))
    area('low', (10, -40, -46), (0, 0, 0), 40, 2600., '#8FB2FF'); area('strip', (-36, -26, 6), (0, 0, 0), 5, 5200., '#FFFFFF', 70); area('edge', (30, -8, 20), (0, 0, 0), 14, 5200., '#FFB55E')
    D = 1920/PX/2*50/18                                                                       # from here the card is read: 61 pixels to a centimetre
    def fn(f):
        if f < 300:
            k = path_cam([(-3, (0, -D, .25), (0, 0, .25), 0., 50, 8.), (20, (-.3, -D+1.5, .2), (0, 0, .2), 0., 50, 8.), (34, (-7., -D+6, 1.4), (-.6, 0, .1), -3., 50, 7.), (52, (-4.6, -23., -3.5), (-3., 0, -2.6), -7., 50, 7.), (66, (-1.6, -11., -8.4), (-3.4, 0, -6.4), -12., 50, 9.), (75, (0., -5.2, -8.2), (-2.4, 0, -6.6), -15., 50, 11.)])(f)
        else:
            t = f-B; k = path_cam([(-3, (9., -26., -8.), (0, 0, -2.), 14., 40, 5.6), (10, (5., -36., -4.), (0, 0, -.6), 5., 46, 6.3), (24, (.8, -D+2, 0.), (0, 0, 0.), 0., 50, 8.), (66, (-.4, -D+4, .3), (0, 0, .2), 0., 50, 8.), (80, (3., -D-2, -1.), (0, 0, .3), 1.5, 50, 8.), (94, (.4, -D+7., .5), (0, 0, .45), 0., 50, 8.), (142, (-.3, -D+9., .5), (0, 0, .4), 0., 50, 8.), (156, (-2., -D-1., .2), (0, 0, .3), -1., 50, 8.), (172, (0, -D, .25), (0, 0, .25), 0., 50, 8.), (183, (0, -D, .25), (0, 0, .25), 0., 50, 8.)])(t)
        k['focus'] = k['at']; return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.02)
