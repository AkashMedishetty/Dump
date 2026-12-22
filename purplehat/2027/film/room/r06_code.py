"""258-318. A wall of flip-dots: 3,315 lacquered discs, white on one side, blue on the other. Ones and noughts that click over into the words, and then into a QR code. It is real: it opens purplehatevents.in."""
from room.kit import *
A = START['r06_code']; NX, NY = 51, 65; D0 = 81.5
QR = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qr.txt')).read().split()                      # opens https://purplehatevents.in
FONT = {'W': '10001 10001 10001 10101 10101 11011 10001', 'e': '00000 00000 01110 10001 11111 10000 01110', 'c': '00000 00000 01110 10001 10000 10001 01110', 'o': '00000 00000 01110 10001 10001 10001 01110', 'd': '00001 00001 01101 10011 10001 10001 01111', 'i': '1 0 1 1 1 1 1', 't': '010 010 111 010 010 010 011', '.': '0 0 0 0 0 0 1'}
def dots(lines, y0, lead=10):
    """The lines in a five by seven dot face, as a field of ones and noughts."""
    G_ = np.zeros((NY, NX), int)
    for i, s in enumerate(lines):
        L_ = [np.array([[int(b) for b in r] for r in FONT[c].split()]) for c in s]; w_ = sum(l.shape[1] for l in L_)+len(L_)-1; x = NX//2-w_//2
        for l in L_: G_[y0+i*lead:y0+i*lead+7, x:x+l.shape[1]] |= l; x += l.shape[1]+1
    return G_
def build(F):
    FR = list(F); T_ = lambda f: f-A; at_ = (60., 170., 170.); w = World('blue', (), ring=False, lit=lit_for((at_[0], at_[1], 172)), win=(330, 46, 560), pitch=440., bars=(0, 0), fill=1.3, wall_h=720.); P = Place(at_, 204.); g = np.random.default_rng(7); X, Z = np.meshgrid(np.arange(NX)-NX//2, NY//2-np.arange(NY)); C_ = np.stack([X.ravel(), Z.ravel()], 1).astype(float); n = len(C_)
    W1 = dots(['We', 'code', 'it.'], 17).ravel(); q = np.zeros((NY, NX), int); M_ = np.array([[int(c) for c in r] for r in QR]); y0, x0 = 18, NX//2-len(M_)//2; q[y0:y0+len(M_), x0:x0+len(M_)] = M_; W2 = 1-q.ravel(); W0 = (g.random(n) < .42).astype(int)
    r1 = np.hypot(C_[:, 0]+15, C_[:, 1]-10); r2 = np.hypot(C_[:, 0]-3, C_[:, 1]-2); s1 = -2+r1*.24+g.uniform(0, 2.4, n); s2 = 29+r2*.17+g.uniform(0, 1.6, n); st = [W0, W1, W2]
    def turn(t):
        """Angle of every disc: 0 shows white, 180 shows blue; each flips once per change, with a small rebound."""
        a = 180.*(1-W0); 
        for s, wa, wb in ((s1, W0, W1), (s2, W1, W2)): u = np.clip((t-s)/3.4, 0, 1); e = u*u*(3-2*u)+.10*np.sin(np.clip((t-s-3.4)/2.6, 0, 1)*math.pi)*-1; a = np.where(t > s, 180.*(1-wa)+180.*(wa-wb)*e, a)
        return np.radians(a)
    m = 26; R_ = .462; th = .035; ang = 2*math.pi*(np.arange(m)+.5)/m; rr = np.where((np.abs(((ang-math.radians(45)+math.pi/2) % math.pi)-math.pi/2) < .15), R_*.90, R_); O = np.stack([rr*np.cos(ang), rr*np.sin(ang)], 1); S = np.concatenate([np.c_[O*.985, np.full(m, th)], np.c_[O, np.full(m, th*.6)], np.c_[O, np.full(m, -th*.6)], np.c_[O*.985, np.full(m, -th)]]); ax = np.array([math.cos(math.radians(45)), math.sin(math.radians(45)), 0]); K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Sx = S @ K_.T; Sp = np.outer(S @ ax, ax); Sq = S-Sp; j = np.arange(m); k = (j+1) % m
    base = np.c_[C_, np.zeros(n)]; toW = lambda V: np.stack([V[..., 0], -V[..., 2], V[..., 1]], -1)
    def V(t): a = turn(t); c, s = np.cos(a)[:, None, None], np.sin(a)[:, None, None]; return toW(base[:, None]+Sp[None]+c*Sq[None]+s*Sx[None]).reshape(-1, 3)
    ns = 4*m; side = np.concatenate([np.stack([j+i*m, k+i*m, k+(i+1)*m, j+(i+1)*m], 1) for i in range(3)]); I = (side[None]+ns*np.arange(n)[:, None, None]).reshape(-1, 4); fr = (np.arange(m)[None]+ns*np.arange(n)[:, None]); bk = (np.arange(4*m-1, 3*m-1, -1)[None]+ns*np.arange(n)[:, None]); me = bpy.data.meshes.new('discs'); me.from_pydata(V(T_(FR[0])).tolist(), [], I.tolist()+fr.tolist()+bk.tolist()); me.update(); mi = np.r_[np.tile(np.r_[np.zeros(m, int), np.full(m, 2), np.ones(m, int)], n), np.zeros(n, int), np.ones(n, int)]; me.polygons.foreach_set('material_index', mi); [me.materials.append(x) for x in (coat('r-dotw', '#F7F8FB', .30, .06), coat('r-dotb', '#1C54E2', .30, .06), chrome('r-dote', '#B9C0CE', .25))]; o = link(bpy.data.objects.new('discs', me), P.root); shape_anim(o, FR, [V(T_(f)) for f in FR])
    pl = coat('r-board', '#07103F', .55, .10, spec=.25); rbox('board', NX+16, 1., NY+16, .1, pl, loc=(0, 1.12, 0), parent=P.root); ps = []
    for i in range(n):
        for s in (-1, 1): p = C_[i]+s*ax[:2]*.505; ps.append((*tube_part((p[0], .62, p[1]), (p[0], -.045, p[1]), .036, 7), 0))
    merged('posts', ps, [pl]).parent = P.root; gr = []; h = .5
    for i in range(NX+1): x = i-NX//2-.5; gr.append((*tube_part((x, .30, -NY/2), (x, .30, NY/2), .045, 5), 0))
    for i in range(NY+1): z = i-NY//2-.5; gr.append((*tube_part((-NX/2, .30, z), (NX/2, .30, z), .045, 5), 0))
    merged('grid', gr, [pl]).parent = P.root
    def cam(f):
        t = T_(f); e = smooth(ramp(t, -3, 15)); s = ramp(t, 16, 60); k = frame((-7*(1-e), 0, 5*(1-e)), 90.+40*(1-e), -4.+9.*(1-e)+4., D0-46*(1-e)-1.5*s, .49, lens=50); return P.cam(dict(k, roll=-10*(1-e), fstop=mix(.16, 1.2, e), focus=(-7*(1-e), 0, 5*(1-e))))
    w.camera(cam, F); return None, grade(w)
