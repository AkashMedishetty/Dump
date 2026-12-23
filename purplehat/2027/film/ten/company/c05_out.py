"""312-390: company retreat. The table ends on a hill in the evening sun. Wind in the cloth, warm bulbs on a string, blue country below. The wind takes a napkin and the lens goes with it round the end of the table."""
from ten.company.things import *
from mathutils import noise as mn
A = START['c05_out']; BOUNCES = (4, 2); Y1 = 60.; W_ = 92.
def hills():
    """Ridge behind ridge, each a little bluer and paler than the one before."""
    R = ((900, -260, 90, '#2E58C8', .0), (2600, -330, 190, '#3868DA', .0), (5200, -330, 420, '#4F80EA', 0), (9500, -260, 760, '#7AA3F4', 0), (16000, -100, 1300, '#A9C5FA', 0), (26000, 250, 2000, '#D3E0FB', 0))
    for i, (y, z0, h, c, _) in enumerate(R):
        n = 900; V = []; f_ = y/(y*.42+500)                                                   # all the way round: the lens looks everywhere
        for a in range(n+1): u = 2*math.pi*a/n; q = mn.fractal(Vector((math.sin(u)*f_+i*9.1, math.cos(u)*f_+i*3.7, 0)), 1., 2.1, 6); z = z0+h*(.5+.85*q); V += [(y*math.sin(u), y*math.cos(u), -9000 if i > 1 else -1500), (y*math.sin(u), y*math.cos(u), z)]
        F = [(2*a, 2*a+2, 2*a+3, 2*a+1) for a in range(n)]; m = emission('c-hill%d' % i, c, 1.0 if i else .9); o = mesh_obj('hill', V, F, m, False); o.visible_shadow = o.visible_diffuse = False
def grass(seed=4, n=26000):
    g = np.random.default_rng(seed); x, y = g.uniform(-420, 420, n), g.uniform(-160, 420, n); ok = (np.abs(x) > 62) | (y > Y1+16); x, y = x[ok], y[ok]; n = len(x); h = g.uniform(9, 24, n)*(1+.7*(g.random(n) < .05)); a = g.uniform(0, 6.28, n); l = g.uniform(.15, .55, n)*h; w = .28; z = -76-np.maximum(0, y-140)**1.25*.28; q = np.stack([np.cos(a)*w, np.sin(a)*w], 1); d = np.stack([l*.9+0*a, np.sin(a)*l*.4], 1); V = np.empty((n*5, 3)); V[0::5] = np.c_[x-q[:, 0], y-q[:, 1], z]; V[1::5] = np.c_[x+q[:, 0], y+q[:, 1], z]; V[2::5] = np.c_[x+q[:, 0]*.7+d[:, 0]*.35, y+q[:, 1]*.7+d[:, 1]*.35, z+h*.6]; V[3::5] = np.c_[x-q[:, 0]*.7+d[:, 0]*.35, y-q[:, 1]*.7+d[:, 1]*.35, z+h*.6]; V[4::5] = np.c_[x+d[:, 0], y+d[:, 1], z+h]; i = np.arange(n)*5; F = np.vstack([np.c_[i, i+1, i+2, i+3]]).tolist()+np.c_[i+3, i+2, i+4].tolist(); m = principled('c-grass', '#C79A45', rough=.6, spec=.2); return mesh_obj('grass', V, F, m, False)
def windcloth(FR, T_, mat):
    """The end of the table: the cloth hangs at three sides and the wind is in it."""
    xs = np.linspace(-1, 1, 61); R = 3.; drop = 44.; ny = 90; nx = 101; hw, y0, y1 = W_/2, -230., Y1; u = np.linspace(-hw-drop, hw+drop, nx); v = np.concatenate([np.linspace(y0, y1, 60), np.linspace(y1, y1+drop, 32)[1:]]); U, V_ = np.meshgrid(u, v)
    def S(t):
        ox, oy = np.maximum(np.abs(U)-hw, 0), np.maximum(V_-y1, 0); o = np.hypot(ox, oy); s = np.sign(U); th = np.where(o > 0, np.arctan2(oy, ox*s+1e-9), 0); k = smooth_(o/30.); gust = .75+.45*math.sin(t*.10+.6); per = U*.16*(oy > ox)+V_*.13*(ox >= oy); wav = np.sin(per*1.25-t*.42)*.6+np.sin(per*2.1-t*.55+1.)*.35; out = k*(2.5+5.5*gust*(1+wav)); lift = k*o*.16*gust*(.6+.5*wav)
        r = np.where(o > 0, .04*o+out, 0); x = np.clip(U, -hw, hw)+np.where(o > 0, np.cos(th)*r, 0)+k*3.*gust; y = np.minimum(V_, y1)+np.where(o > 0, np.sin(th)*r, 0); z = -np.maximum(o-lift*1.2, 0)*np.where(o > 0, 1, 0)+.12*np.sin(U*.2+V_*.13); return np.stack([x, y, z], -1).reshape(-1, 3)
    n, m = len(v), nx; F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)]; o = mesh_obj('cloth', S(T_(FR[0])), F, mat, True); shape_anim(o, FR, [S(T_(f)) for f in FR]); md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 1; return o
smooth_ = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(32); deep_rays(8, 8); s = daylight(az=152, el=14, power=9.5, hex_='#FFCE8C', sky_hex='#4F86F5', sky=.62, angle=.6, low='#FFD9AE'); evening(k=.85); hills(); grass()
    g_ = mesh_obj('ground', [(x, y, -76-(max(0, y-140)**1.25)*.28-1) for y in np.linspace(-300, 700, 40) for x in (-900, 900)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(39)], principled('c-earth', '#8A6A2E', rough=.9, spec=.1), True)
    ln = linen('c-linen5', wrinkle=.8, crease=44., through=.22); windcloth(FR, T_, ln)
    wd = walnut('c-pole', axis=2); th = principled('c-wire', '#1A1430', rough=.6); bu = emission('c-bulb', '#FFC56B', 9.); P = []; Q = []
    for x0, y0, x1, y1, n in ((-96, -170, -86, 96, 9), (-86, 96, 92, 104, 7), (92, 104, 104, -170, 9)):
        h0 = 62; W = [(x0+(x1-x0)*u, y0+(y1-y0)*u, h0-20*4*u*(1-u)*.8) for u in np.linspace(0, 1, 40)]; tube('wire', W, .22, th, 8, 2)
        for i in range(n): u = (i+.5)/n; p = np.array(W[int(u*39)]); P.append((*ball_part(p-[0, 0, 4.2], 1.75, (1, 1, 1.25), 10, 16), 0)); Q.append((*tube_part(p, p-[0, 0, 2.6], .62, 12), 0))
    b = merged('bulbs', P, [bu]); b.visible_diffuse = False; merged('caps', Q, [th])
    for x, y in ((-86, 96), (92, 104)): tube('pole', [(x, y, -80), (x, y, 64)], 1.5, wd, 16, 3)
    pl, nap = plate_(14.), napkin_('#1F5BEA'); fk, kn = silver('fork'), silver('knife'); rl = [roll_(k) for k in (1, 2)]; ch = chair((0, 0, -500), 0); kids = list(ch.children); wc = window_card((-90, -60, 70), (0, 20, 5), 50, 70, 3.5, '#FFE2B0')
    seats = [(sd*28, y, 90*sd) for y in (-24, -92, -160) for sd in (-1, 1)]+[(0, Y1-19, 180)]; gl = []
    for i, (x, y, a) in enumerate(seats):
        M = Matrix.Translation((x, y, .15)) @ Matrix.Rotation(math.radians(a), 4, 'Z'); put(pl, M); put(fk, M @ Matrix.Translation((-17.4, 0, 0))); put(kn, M @ Matrix.Translation((17.2, 0, 0)))
        if i < 6: put(nap, M @ Matrix.Translation((0, 0, .56)))
        p = M @ Vector((14, 17, 0)); gl.append(tumbler(tuple(p), rot=i*.4)); throw(s, tuple(p), k=1.8, z=.25)
        off = M @ Matrix.Translation((0, -50, -76))
        for c in kids: put(c.data, off @ c.matrix_basis)
    put(rl[0], Matrix.Translation((4, -34, .1))); j = jug_(); j.location = (-3, -62, .1); j.rotation_euler = (0, 0, .8); bd = rbox('board', 17, 34, 1.8, .6, walnut('c-board', axis=1), loc=(1, -8, 1.)); [put(rl[i % 2], Matrix.Translation((x, y, 1.9)) @ Matrix.Rotation(i*1.3, 4, 'Z')) for i, (x, y) in enumerate(((-2.6, -16), (3.2, -9), (-2, -1)))]
    # the napkin: lifts off the last plate, turns over in the wind and is gone
    nx = 34; ax = np.linspace(-21, 21, nx); U, V_ = np.meshgrid(ax, ax); way = lambda t: (lambda u: Vector((-2-30*math.sin(u*2.2)*u, Y1-18+20*u+58*u*u, 1.5+44*u**1.15-8*u**3)))(ramp(t, 8, 82)); S = []
    for f in FR:
        t = T_(f); u = smooth(ramp(t, 6, 22)); w1 = U*.13+V_*.09-t*.44; z = u*(4.6*np.sin(w1)+2.4*np.sin(U*.05-V_*.17+t*.37))+(1-u)*.25*np.sin(U*.5); sh = 1-.16*u; R = Matrix.Rotation(u*(.5+.045*t), 3, 'Z') @ Matrix.Rotation(u*(.75+.35*math.sin(t*.11)), 3, 'X') @ Matrix.Rotation(u*.55*math.sin(t*.09+1), 3, 'Y'); P_ = np.stack([U*sh*(.55+.45*u), V_*sh*(.55+.45*u), z], -1).reshape(-1, 3) @ np.array(R).T; S.append(P_+np.array(way(t))+[0, 0, .6*(1-u)])
    nk = mesh_obj('napkin', S[0], [(i*nx+j, i*nx+j+1, (i+1)*nx+j+1, (i+1)*nx+j) for i in range(nx-1) for j in range(nx-1)], linen('c-nap5', '#2563EB', '#1C55EE', wrinkle=.3, through=.35), True); shape_anim(nk, FR, S); md = nk.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 1
    global WHERE; WHERE = dict(glass=(gl[6], (0, 0, 9.6)))
    c = path_cam([(-3, (2, -128., 20.), (0, 40, 6.), -3., 30, 9., (0, -20., 6)), (12, (8, -84., 21.), (0, 60, 8.), 2., 30, 9., (0, 34., 6)), (28, (34, -26., 22.), (2, 70, 12.), 4., 30, 9., (0, 52., 10)), (46, (66, 42., 20.), (0, 74., 12.), 1., 30, 8., (0, 58., 10)), (62, (78., 104., 17.), (-6, 62., 9.), -4., 30, 8., (6, 56., 8)), (81, (60., 160., 15.), (-4, 40., 7.), -6., 32, 8., (0, 48., 8))])
    Cam(cam, lambda f: c(T_(f)), FR); return None, lambda f: dict(bloom=.14, vig=.14, contrast=1.10, sat=1.05, warm=.01, ev=.34)
