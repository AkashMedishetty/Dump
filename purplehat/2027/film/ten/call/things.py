"""The telephone, its handset and its cord. Origin of the telephone: the middle of its foot; it looks towards -y. Origin of the handset: the middle of its grip, along x, cups towards -z."""
from ten.kit import *
SLOPE = math.atan2(8.2, 11.); DIAL = (0, -4.75, 6.75); REST = (0, 4.4, 13.1)                                       # how steep the front is; the middle of the dial; where the handset lies
def blue(name='g-blue', hex_='#1C55EE'): return coat(name, hex_, .22, .03, spec=.5)
def ring_(w, d, r, y, z, n=10): return [(x, q-d/2+y, z) for x, q in rounded(w, d, r, n)]
def loft(name, R, mat, parent=None, cap=True):
    n = len(R[0]); V = [p for r in R for p in r]; F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(R)-1) for j in range(n)]; F += [tuple(range(n))[::-1], tuple(range((len(R)-1)*n, len(R)*n))] if cap else []; return mesh_obj(name, V, F, mat, True, parent)
def body(parent, mat, foot):
    """A square foot, a sloping front, a shoulder with two forks for the handset."""
    K = [(0, 21., 21.5, 3.6, 0), (.25, 21.6, 22.1, 3.8, 0), (1.6, 21.6, 22.1, 3.8, 0), (2.5, 20.9, 21., 3.7, .3)]
    for i in range(1, 13): u = i/12; z = 2.5+8.2*u; K.append((z, mix(20.9, 14.6, u**1.15), mix(21., 8.8, u), mix(3.7, 2.4, u), mix(.3, 5.4, u)))
    K += [(11.1, 14.2, 8.2, 2.3, 5.4), (11.25, 13.4, 7.4, 2.0, 5.4)]; o = loft('body', [ring_(w, d, r, y, z) for z, w, d, r, y in K], mat, parent); rbox('sole', 20., 20.5, .5, .2, foot, loc=(0, 0, -.05), parent=parent)
    for x in (-1, 1):
        for y in (2.2, 6.6): tube('fork', bez((x*4.9, y, 10.6), (x*5.1, y, 11.8), (x*(5.6), y*1.0, 12.9), (x*5.75, y, 13.3), n=8), .62, mat, 20, 8, parent)
    tube('bridge', [(-4.6, 4.4, 11.3), (4.6, 4.4, 11.3)], .9, mat, 20, 8, parent); return o
def dial(parent, plate, wheel, ink, dots, label='mark'):
    """The disc: a white plate with numbers, over it a wheel with ten holes that turns. Returns the wheel's root (turn it about its z) and the label."""
    d = empty('dial', DIAL, parent); d.rotation_euler = (SLOPE, 0, 0); turned_('dish', [(0, -.8), (6.6, -.8), (6.7, -.2), (6.45, .12), (6.2, .2), (0, .2)], plate, 128, d)
    A = [math.radians(62+27.6*i) for i in range(10)]                                          # 1 at the upper right, 0 at the lower right, against the clock
    for i, a in enumerate(A): t = text(str((i+1) % 10), 1.25/TYPE_K, ink, (4.55*math.cos(a), 4.55*math.sin(a), .215), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., 'CENTER', d)
    w = empty('wheel', (0, 0, 0), d); P = [(6.05*math.cos(a), 6.05*math.sin(a)) for a in np.linspace(0, 2*math.pi, 160, endpoint=False)]; H_ = [[(4.55*math.cos(a)+.98*math.cos(b), 4.55*math.sin(a)+.98*math.sin(b)) for b in np.linspace(0, -2*math.pi, 40, endpoint=False)] for a in A]
    o = cut_sheet('wheel', P, [np.array(h) for h in H_], .22, [wheel, wheel], 1, w); o.rotation_euler = (-math.pi/2, 0, 0); o.location = (0, 0, .97)      # the sheet stands in x-z: laid on its back
    turned_('hub', [(0, .2), (2.9, .2), (2.9, .92), (2.7, 1.02), (0, 1.02)], plate, 96, d); s = tube('stop', bez((5.2, -4.2, .2), (5.0, -3.6, 1.05), (4.2, -2.6, 1.12), n=8), .16, principled('g-steel', '#D8DBE2', rough=.15, metal=1.), 12, 4, d)
    k = 3.9/LOGO['w']
    for V, F, kind in flat_mark(3.9, 0, 0): mesh_obj('mark', [(x, y, 1.035) for x, y in V], [tuple(q) for q in F], ink if kind == 'stroke' else dots, False, d)
    return w, d
def handset(mat, dark, name='handset', parent=None):
    """The grip is a bar bent like a bow, thicker in the middle; two cups at its ends, with their holes."""
    g = empty(name, (0, 0, 0), parent); X = np.linspace(-1, 1, 61); V, F, m = [], [], 28
    for u in X:
        x = u*8.5; z = 2.0*(1-abs(u)**2.6)-.2; dz = -2.0*2.6*abs(u)**1.6*np.sign(u)/8.5; n = np.array([-dz, 1.])/math.hypot(dz, 1.); a, b = 1.50+.25*(1-u*u), 1.02+.20*(1-u*u)
        for j in range(m): t = 2*math.pi*j/m; q = (abs(math.sin(t))**.8)*np.sign(math.sin(t)); V.append((x+n[0]*b*q, a*(abs(math.cos(t))**.8)*np.sign(math.cos(t)), z+n[1]*b*q))
    F = [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for i in range(60) for j in range(m)]+[tuple(range(m)), tuple(range(60*m, 61*m))[::-1]]; mesh_obj('grip', V, F, mat, True, g); cups = []
    for s in (-1, 1):
        c = empty('cup', (s*8.55, 0, .1), g); c.rotation_euler = (0, s*math.radians(13), 0); turned_('cup', [(0, .75), (1.7, .72), (2.5, .35), (2.95, -.5), (3.1, -1.7), (3.1, -2.35), (2.95, -2.6), (2.6, -2.72), (0, -2.60)], mat, 96, c); turned_('cap', [(3.14, -1.55), (3.2, -1.6), (3.2, -1.75), (3.14, -1.8)], dark, 96, c); cups.append(c)
        for r, n_ in ((0, 1), (.75, 6), (1.5, 12)):
            for i in range(n_): a = 2*math.pi*(i+.5*(n_ == 12))/n_; h = turned_('hole', [(0, -2.60), (.17, -2.605-.05*r/2.6), (.17, -2.735), (0, -2.735)], dark, 14, c, (r*math.cos(a), r*math.sin(a), -.012 if r < 2 else -.05))
    return g, cups
def coil(P, r=.52, pitch=.62, wire=.17, n=16, m=8, ends=2.2, phase=0., turns=None):
    """The curly cord along the way P (points). Points of a tube mesh: (rings, m, 3). turns: how many windings it has whatever its length (it stretches)."""
    P = np.asarray(P, float); d = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.r_[0, np.cumsum(d)]; L_ = s[-1]; N_ = turns or int(L_/pitch); k = N_*n+1; q = np.linspace(0, L_, k); C = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9
    # a frame that does not twist
    U = np.zeros_like(C); u = np.cross(T[0], (0, 0, 1.)); u = u/np.linalg.norm(u) if np.linalg.norm(u) > .05 else np.array([1., 0, 0])
    for i in range(k): u = u-T[i]*u.dot(T[i]); u /= np.linalg.norm(u)+1e-9; U[i] = u
    B = np.cross(T, U); a = 2*np.pi*N_*np.linspace(0, 1, k)+phase; e = np.minimum(1, np.minimum(q, L_-q)/ends)[:, None]; e = e*e*(3-2*e); rr = r*e; W = C+rr*(np.cos(a)[:, None]*U+np.sin(a)[:, None]*B); t = np.gradient(W, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9; o = np.cos(a)[:, None]*U+np.sin(a)[:, None]*B; o = o-t*(o*t).sum(1)[:, None]; o /= np.linalg.norm(o, axis=1)[:, None]+1e-9; b = np.cross(t, o); g = np.linspace(0, 2*np.pi, m, endpoint=False); return W[:, None]+wire*(np.cos(g)[None, :, None]*o[:, None]+np.sin(g)[None, :, None]*b[:, None])
def cord(name, mat, FR, ways, parent=None, **k):
    """ways: {frame: points}. The number of windings is that of the first way, so it stretches and slackens."""
    k.setdefault('turns', int(np.linalg.norm(np.diff(np.asarray(ways[FR[0]], float), axis=0), axis=1).sum()/k.pop('pitch', .62))); S_ = [coil(ways[f], **k) for f in FR]; n, m = S_[0].shape[:2]; q = np.arange(n*m).reshape(n, m); F = np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4); o = mesh_obj(name, S_[0].reshape(-1, 3), [tuple(map(int, f)) for f in F]+[tuple(map(int, q[0][::-1])), tuple(map(int, q[-1]))], mat, True, parent)
    if len(FR) > 1: shape_anim(o, FR, [s.reshape(-1, 3) for s in S_])
    return o
def telephone(col=None):
    """The whole telephone without its handset. Returns root, wheel."""
    root = empty('phone'); b = col or blue(); pl = principled('g-plate', '#F7F8FC', rough=.30, coat=.6, coat_rough=.08); ink = principled('g-ink', '#1B0850', rough=.5, spec=.3); body(root, b, principled('g-foot', '#0C0A24', rough=.7)); w, d = dial(root, pl, principled('g-wheel', '#F2F4FA', rough=.16, coat=1., coat_rough=.04), ink, principled('g-dot', '#1C55EE', rough=.4)); return root, w
def show():
    begin(50); daylight(az=150, el=38, power=5., hex_='#FFF1DE', angle=.5); mesh_obj('table', [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [(0, 1, 2, 3)], paper('g-table', '#FAFAF8', '#F1F0EC', scale=.4), False); r, w = telephone(); r.rotation_euler = (0, 0, math.radians(18)); h, c = handset(blue(), principled('g-hole', '#0A0830', rough=.6)); h.parent = r; h.location = REST; h.rotation_euler = (0, 0, 0)
    P = bez((-12, 8, 1), (-20, 4, .7), (-22, -10, .7), (-10, -19, .7), (6, -18, .7), (18, -24, .7)); cord('cord', blue('g-cord'), [0], {0: P}); area('strip', (-40, -30, 50), (0, 0, 5), 14, 9000., '#FFFFFF', 60); return dict(loc=(8, -52, 46), at=(0, -2, 4), roll=0., lens=44, fstop=11., focus=(0, -5, 7))
def lift(cam, FR, fn):
    """Lens shift: moves the picture up by fn(frame) of its height, without another perspective. So the word has its own ground below."""
    cam.data.shift_y = -fn(FR[0]); bake_value(cam.data, 'shift_y', FR, [-fn(f) for f in FR])
