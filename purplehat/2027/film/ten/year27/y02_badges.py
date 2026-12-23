"""108-156 February. A wall of delegate badges, each on its own blue lanyard. A wave runs over it from the upper left, they turn over: the white faces are the digits."""
from ten.year27.things import *
A = START['y02_badges']; K_ = .30; BW, BH = 8.7, 11.0; PX_, PZ = 32., 43.
NAMES_ = ('Asha', 'Rahul', 'Meera', 'Kiran', 'Zoya', 'Arjun', 'Divya', 'Farah', 'Joseph', 'Leela', 'Imran', 'Neha')
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=226, el=40, power=5.3, hex_='#FFEFD8', angle=.5); gobo(s_, (0, 2, 0), 420, (2, 3), (230., 230.), 8., 34, 5, 100, (60, 90), 1500.)
    wall(4.2, paper('l-bluecard', '#174BD0', '#1441BC', scale=.2), 1500)
    w = coat('y-card', '#FBFBF9', .30, .03, spec=.5); bl = coat('y-cardb', '#1C55EE', .30, .03, spec=.5); ind = principled('y-head', '#1B0850', rough=.4); ink = principled('y-print', '#1B0850', rough=.6); gr = principled('y-print2', '#7E8BB0', rough=.6); wh = principled('y-pw', '#FFFFFF', rough=.5); P = np.array(rounded(BW, BH, .9, 6))-[0, BH/2]
    T = .30; V, Q = plate(P, T, .05); V = np.asarray(V, float); base = np.stack([V[:, 0], -(V[:, 2]-T/2), V[:, 1]], 1); ms = []; Z = lambda y: -T/2-.012
    fr = [(a, b, c) for a, b, c in base]
    for nm in NAMES_:                                                                          # one mesh for each name: card, coloured back, head, print, mark on the back
        parts = [(base, Q, 0)]; H = np.array([p for p in rounded(BW-.06, BH-.06, .88, 6)])-[0, BH/2-.03]; b_ = np.stack([-H[:, 0], np.full(len(H), T/2+.01), H[:, 1]], 1); parts.append((b_, [tuple(range(len(H)))], 1)); h = np.array([(-1.1, BH/2-1.15), (1.1, BH/2-1.15), (1.1, BH/2-.65), (-1.1, BH/2-.65)]); parts.append((np.stack([h[:, 0], np.full(len(h), -T/2-.01), h[:, 1]], 1), [(0, 1, 2, 3)], 2))
        for s, sz, y, mi in ((nm, 2.7, -.5, 3), ('Delegate', .9, -1.9, 1)): v, f = flat_text(s, sz); v = np.asarray(v, float); parts.append((np.stack([v[:, 0], np.full(len(v), -T/2-.014), v[:, 1]+y], 1), f, mi))
        for q, f, _ in flat_mark(5.2, 0, 0): q = np.asarray(q); parts.append((np.stack([-q[:, 0], np.full(len(q), T/2+.016), q[:, 1]], 1), [tuple(x)[::-1] for x in f], 5))
        ms.append(link_out(merged('badge', parts, [w, bl, ind, ink, gr, wh], False)))
    C = field(1., (0, 1), (0, 1)); xs = np.arange(-660, 660, PX_); zs = np.arange(-1290, 900, PZ); X_, Z_ = np.meshgrid(xs, zs); X_[1::2] += PX_/2; C = np.stack([X_, Z_], -1).reshape(-1, 2); inn = dist(C) > -4; n = len(C); g = np.random.default_rng(3); jr = g.normal(0, 1, n)
    front = ((C[:, 0]+660)*.55+(900-C[:, 1])*.45)/1400                                          # 0 at the upper left, about 1.2 at the lower right
    for i in range(n):
        o = link(bpy.data.objects.new('b', ms[int(g.integers(12))])); M = []; loc = Vector((C[i, 0]*K_, -.12*(i//len(xs) % 2), C[i, 1]*K_)); t0 = -15+15*front[i]
        for f in FR:
            t = T_(f); u = ramp(t, t0, t0+7); e = back(u, 1.4); a = (180*(1-e) if inn[i] else 180+(360*e)); d = max(0, t-t0-7); sw = 1.5*jr[i]*(1-u)+3.*math.exp(-d/9)*math.sin(d*.6+jr[i])*(u >= 1)+1.1*math.sin(t*.12+C[i, 0]*.012+C[i, 1]*.007); M.append(Matrix.Translation(loc+Vector((0, -5.*math.sin(math.pi*u), 0))) @ Matrix.Translation((0, 0, BH/2+1)) @ Matrix.Rotation(math.radians(sw), 4, 'Y') @ Matrix.Translation((0, 0, -BH/2-1)) @ Matrix.Rotation(math.radians(a+jr[i]*2.5), 4, 'Z'))
        bake(o, FR, M)
    # lanyards: two bands from the clip up behind the row above, a chrome clip
    lb = weave('y-lan', '#5C93FF', .16); V, Q = [], []
    for x, z in C*K_:
        for s in (-1, 1): b = len(V); z0 = z+BH/2+.2; V += [(x+s*.1-.45, .35, z0), (x+s*.1+.45, .35, z0), (x+s*1.5+.45, 1.8, z0+7), (x+s*1.5-.45, 1.8, z0+7)]; Q.append((b, b+1, b+2, b+3))
    mesh_obj('lanyards', V, Q, lb, False); ch = chrome(); cm = link_out(rbox('clip', 1.9, .6, 1.7, .15, ch, 2))
    for x, z in C*K_: o = link(bpy.data.objects.new('c', cm)); o.location = (x, -.1, z+BH/2+.25)
    Lens(K_, 50, fstop=8., size=1.1).go(cam, FR); return None, lambda f: dict(bloom=.06, vig=.13, contrast=1.08, sat=1.02)
