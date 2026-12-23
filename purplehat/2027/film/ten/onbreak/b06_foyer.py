"""324-396. The foyer. 300 cups stand together and talk. It is the best session of the day."""
from ten.onbreak.things import *
A = START['b06_foyer']; TR = 37.
TB = [(x*98.+(49. if r % 2 else 0)+(8 if (r+x) % 3 == 0 else -5), r*86.) for r in range(-1, 6) for x in range(-2, 3)]
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(38); s_ = daylight(az=132, el=30, power=6., hex_='#FFDFB0', sky_hex='#6E9CFF', sky=.5, angle=.6); gobo(s_, (0, 150, 0), 700, (4, 6), (150., 120.), 9., 50, 5, 90, (0, 0), 1500.); mesh_obj('floor', [(-1500, -900, -104), (1500, -900, -104), (1500, 2000, -104), (-1500, 2000, -104)], [(0, 1, 2, 3)], principled('o-ffloor', '#1C58F0', rough=.45, spec=.4), False); wh = principled('o-ftable', '#F4F6FB', rough=.30, coat=.5, coat_rough=.08); top = link_out(lathe('top', [(0, 0), (TR-.6, 0), (TR, -.6), (TR, -2.2), (TR-.8, -3.), (0, -3.)], wh, 112)); leg = link_out(lathe('leg', [(1.6, -3), (1.6, -99), (3, -101), (22, -102.6), (24, -104), (0, -104)], brass_(.24), 48)); me = [cup_mesh(level=v, seg=48) for v in (5.2, 4.4, 3.4)]; g = np.random.default_rng(12); k = 0
    for i, (tx, ty) in enumerate(TB):
        for m in (top, leg): link(bpy.data.objects.new('t', m)).location = (tx, ty, 0)
        P = []; tries = 0
        while len(P) < 9 and tries < 500:
            tries += 1; a, q = g.uniform(0, 6.283), TR*.80*math.sqrt(g.uniform(.02, 1)); p = np.array([q*math.cos(a), q*math.sin(a)])
            if all(np.linalg.norm(p-o) > 12.6 for o in P): P.append(p)
        for j, p in enumerate(P):
            o = link(bpy.data.objects.new('c', me[int(g.integers(0, 3))])); face = math.atan2(*(-p[::-1])) if j % 2 else math.atan2(*(P[j-1]-p)[::-1]) if j else 0.; w0, ph, hop = g.uniform(.45, .8), g.uniform(0, 6.28), g.uniform(0, 1) < .45; M = []; beat = 12*g.integers(0, 2)+g.uniform(-.4, .4)
            for f in FR: t = T_(f); say = max(0, math.sin(t*w0*.33+ph)); tl = math.radians(9*say*math.sin(t*w0*2.2+ph)); z = 1.5*abs(math.sin(math.pi*((t-beat) % 24)/7))*(((t-beat) % 24) < 7)*hop; M.append(Matrix.Translation((tx+p[0], ty+p[1], z)) @ Matrix.Rotation(face+math.radians(6*math.sin(t*.12+ph)), 4, 'Z') @ Matrix.Rotation(tl, 4, 'Y') @ Matrix.Rotation(math.pi, 4, 'Z'))
            bake(o, FR, M); k += 1
    print('cups', k); pc = path_cam([(-3, (-34., -150., 92.), (10., 20., -6.), 4., 40, 5.), (18, (-20., -146., 128.), (8., 56., -10.), 3., 38, 7.), (40, (0., -128., 208.), (4., 110., -10.), 1., 34, 9.), (75, (10., -110., 262.), (4., 140., -10.), 0., 32, 11.)]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.08, sat=1.05)
