"""240-288: drop in. People who just turn up. On every beat a badge falls past the lens on to the pile, face up, and there is always another name on top."""
from ten.kit import *
from remember.things import cast
from reels.kit import card
A = START['i05_drop']; BOUNCES = (4, 2); FALL = 5.
PEOPLE = (('Farah', 'Delegate'), ('Dr. Rao', 'Faculty'), ('Kiran', 'Delegate'), ('Zoya', 'Speaker')); AT_ = (2, 14, 26, 38)              # when they land
REST = ((-1.2, .5, 7.), (.9, -.4, -6.), (-.5, .7, 3.5), (.2, 0., -2.))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = daylight(az=148, el=31, power=5.6, hex_='#FFDDB0', sky_hex='#7FA2FF', sky=.40, angle=.5); gobo(s_, (2, 3, 0), 90, (2, 3), (30., 30.), 1.8, 34, 9, 14, (4, 2), 320)
    global WHERE; d_ = mesh_obj('desk', [(-220, -220, 0), (220, -220, 0), (220, 220, 0), (-220, 220, 0)], [(0, 1, 2, 3)], walnut('l-walnut', axis=0), False); C = cast('blue'); C['gloss'] = principled('i-badge', '#F9F9F6', rough=.34, coat=.6, coat_rough=.10, spec=.4); th = .42
    old = [(('Imran', 'Crew'), (2.4, 1.4, 15.)), (('Leela', 'Guest'), (-2.2, -1.2, -11.)), (('Joseph', 'Press'), (.8, .4, 2.))]; k = 0
    for (n, r), (x, y, a) in old: o = card(n, r, C); o.matrix_world = Matrix.Translation((x, y, .02+k*th)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Translation((0, -7.3, 0)); k += 1
    for (n, r), t0, (x, y, a) in zip(PEOPLE, AT_, REST):
        o = card(n, r, C); z0 = .02+k*th; k += 1; M = []; g = hash1(k, 3)-.5
        for f in FR:
            t = T_(f); u = clamp((t0-t)/FALL); h = 74.*u*u if t < t0 else 1.1*math.sin(math.pi*ramp(t, t0+.5, t0+4.))*(t < t0+4); w = 1-u; tl = 34*u*(1 if k % 2 else -1)+(4.*math.exp(-(t-t0)/2.2)*math.cos((t-t0)*1.9) if t > t0 else 0); M.append(Matrix.Translation((x+(9*g)*u, y-6.*u, z0+h)) @ Matrix.Rotation(math.radians(a+(60*g)*u+(5*g*math.exp(-(t-t0)/3.) if t > t0 else 5*g)), 4, 'Z') @ Matrix.Rotation(math.radians(tl), 4, 'X') @ Matrix.Rotation(math.radians(.6*tl*g), 4, 'Y') @ Matrix.Translation((0, -7.3, 0)))
        bake(o, FR, M, [T_(f) > t0-FALL-1 for f in FR])
    WHERE = dict(pile=(d_, (0, 0, 2)))
    st = weave('i-rib', '#1C55EE', .16)                                                       # ribbons, waiting
    for j, P in enumerate((((-46, 20), (-24, 26), (-13, 14), (-22, 2), (-15, -11), (-30, -22), (-60, -26)), ((50, 24), (26, 28), (15, 16), (25, 4), (17, -8), (28, -24), (56, -30)))):
        Q = bez(*[(x, y, 0) for x, y in P], n=30)[:, :2]; o = ribbon('strap', Q, 1.6, st, .10+.02*j); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .09; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; uvs(o, np.vstack([np.c_[np.zeros(len(Q)), d], np.c_[np.full(len(Q), 1.6), d]]))
    tape_roll((30, 40, 0)); area('front', (-30, -60, 50), (0, 0, 0), 40, 21000., '#EAF0FF'); area('strip', (0, 70, 50), (0, 0, 0), 60, 21000., '#FFFFFF', 12)
    pc = path_cam([(-3, (12., -30., 36.), (2., 2.6, 0.), 16., 33, 6.3), (4, (8., -23., 38.), (.6, -2.6, .6), 9., 36, 6.3), (16, (2., -15., 41.), (0, -4.2, 1.), 2., 38, 6.3), (28, (-5., -10., 41.), (0, -4.8, 1.6), -6., 40, 6.3), (40, (-4., -8., 38.), (0, -4.8, 2.), -8., 41, 6.3), (51, (-1., 1., 16.), (0, 4.6, 2.6), -14., 42, 6.3)])
    def fn(f): t = T_(f); k = pc(t); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 1, 0)); k['up'] = tuple((u-d*u.dot(d)).normalized()); k['focus'] = (0, 0, 2.); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.16, contrast=1.12, sat=1.03)
