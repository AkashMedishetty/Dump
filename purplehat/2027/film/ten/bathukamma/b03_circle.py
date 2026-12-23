"""192-288: evening in the courtyard. Dozens of them stand in circles on a white pattern of rice flour; the lens swings round, low, in time with the claps. The dancers are only shadows that pass over the flowers."""
from ten.bathukamma.things import *
A = START['b03_circle']; BOUNCES = (4, 2)
def muggu():
    """The pattern on the ground: rings of petals round every circle, drawn with rice flour."""
    m = paper('b-flour', '#FFFFFF', '#F2F3F8', scale=.8); a = np.linspace(0, 2*np.pi, 721)
    for R, k, d, w in ((68, 0, 0, 2.2), (132, 24, 9, 2.0), (132, 24, -9, 2.0), (205, 0, 0, 2.6), (214, 0, 0, 1.4), (246, 36, 11, 2.2), (246, 36, -11, 2.2)): r = R+d*np.sin(k/2*a); ribbon('flour', np.stack([r*np.cos(a), r*np.sin(a)], 1), w, m, .06+.01*abs(d)+(.03 if d < 0 else 0))
    V, F = [], []
    for R, n, s in ((100, 36, 1.7), (132, 24, 2.8), (228, 72, 1.8), (246, 36, 2.8)):
        for i in range(n): c = 2*np.pi*i/n; b = len(V); V += [(R*math.cos(c)+s*math.cos(q), R*math.sin(c)+s*math.sin(q), .11) for q in np.linspace(0, 2*np.pi, 15)[:-1]]; F.append(tuple(range(b, b+14)))
    mesh_obj('dots', V, F, m, False)
def dancer(F, fn, clap):
    """Only a shadow: a full skirt, a bent back, two arms that meet. fn(f) -> x, y, heading; clap(f) 0 open, 1 together."""
    m = principled('gobo', '#000000'); g = empty('dancer'); o = turned_('body', [(0, 0), (36, 0), (33, 20), (24, 70), (14, 98), (13, 104), (19, 128), (18, 138), (7, 144), (6, 149), (10, 154), (11.5, 163), (9, 172), (0, 175)], m, 28, g); bun = ball('bun', 6.5, m, (-11, 0, 165), 14, g); shade_only(o); shade_only(bun); arms = []
    for s in (-1, 1):
        q = empty('arm', (0, s*17, 135), g); t = tube('arm', [(0, 0, 0), (15, s*7, -15), (28, s*3, -8), (40, 0, 4), (52, -s*1, 10)], 4.2, m, 10, 4, q); shade_only(t); bake(q, F, [Matrix.Translation((0, s*17, 135)) @ Matrix.Rotation(-s*(.36*clap(f)-.55*(1-clap(f))), 4, 'Z') @ Matrix.Rotation(-.55*clap(f), 4, 'Y') for f in F])
    bake(g, F, [Matrix.Translation((*fn(f)[:2], 3.5*abs(math.sin(math.pi*(f-A)/12.)))) @ Matrix.Rotation(fn(f)[2], 4, 'Z') @ Matrix.Rotation(.16*clap(f), 4, 'Y') for f in F])
def clap(f): d = (f-A) % 12; return max(smooth(ramp(d, 7, 12)), 1-smooth(ramp(d, 1, 7)))
def build(F):
    FR = list(F); cam = begin(30); s_ = daylight(az=207, el=18, power=7.6, hex_='#FFDFA2', sky_hex='#4C86FF', sky=.75, angle=.7)
    mesh_obj('yard', [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], paper('b-yard', '#2460F0', '#1B4FDA', rough=.75, scale=.35), False); muggu(); K = kinds(); T = [tower('tower%d' % i, K, i*3) for i in range(3)]; tm = brass('b-brass', '#E8B04A', .22); g = np.random.default_rng(5); base = tray(33., tm); bpy.context.scene.collection.objects.unlink(base); [t.objects.link(base) for t in T]
    P = [(0, 0, 1.75)]+[(98*math.cos(a), 98*math.sin(a), 1.*g.uniform(.72, .95)) for a in np.arange(7)*2*math.pi/7+.2]+[(176*math.cos(a), 176*math.sin(a), g.uniform(.66, 1.18)) for a in np.arange(13)*2*math.pi/13+.1]+[(292*math.cos(a), 292*math.sin(a), g.uniform(.7, 1.15)) for a in np.arange(20)*2*math.pi/20+.05]
    for i, (x, y, s) in enumerate(P):
        if math.hypot(x, y) > 150 and 172 < math.degrees(math.atan2(y, x)) % 360 < 276: continue
        drop_in(T[i % 3], Matrix.Translation((x, y, .1)) @ Matrix.Rotation(g.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(s, 4))
    # they walk round the flowers, anticlockwise, a step on every beat
    for i in range(11):
        a0 = 2*math.pi*i/11
        def fn(f, a0=a0): t = (f-A)/12.; a = a0+.115*(math.floor(t)+smooth(t % 1.)); return 385*math.cos(a), 385*math.sin(a), a+math.pi+.5
        x, y, _ = fn(FR[0]); dancer(FR, fn, clap)
    WR = 455.; mesh_obj('wall', [(WR*math.cos(a), WR*math.sin(a), z) for a in np.linspace(-1.15, 1.72, 73) for z in (0, 560)], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(72)], paper('b-yard', '#2460F0', '#1B4FDA'), False)
    # a garland of marigolds along the wall
    n = 0
    for j in range(-3, 6):
        for i in range(38): u = i/38; a = .30*(j+u); z = 268-52*(1-(2*u-1)**2); put_(K['gold' if (i//5) % 2 else 'orange'][n % 4], stance(((WR-6)*math.cos(a), (WR-6)*math.sin(a), z), (-math.cos(a), -math.sin(a), .5*hash1(n)-.2), n*1.3, 1.05)); n += 1
        for i in range(17): a = .30*j; put_(K['white' if i in (15, 16) else 'gold'][n % 4], stance(((WR-6)*math.cos(a), (WR-6)*math.sin(a), 266-4.6*i), (-math.cos(a), -math.sin(a), 0), n*1.3, 1.05)); n += 1
    def pose(f):
        t = f-A; sw = math.sin(2*math.pi*(t-3)/48.); az = float(spline(t, [(-3, 199.), (0, 200.), (48, 222.), (96, 252.), (99, 254.)])); R = float(spline(t, [(-3, 176), (0, 180), (40, 192), (96, 206), (99, 207)])); z = 27+9*sw+.05*t; a = math.radians(az); return dict(loc=(R*math.cos(a), R*math.sin(a), z), at=(-14*math.cos(a+1.57), -14*math.sin(a+1.57), 4.+3*sw), roll=3.4*math.sin(2*math.pi*t/48.), lens=31., fstop=6.3, focus=(60*math.cos(a), 60*math.sin(a), 26.))
    Cam(cam, pose, FR); return None, lambda f: dict(bloom=.10, vig=.12, contrast=1.04, sat=1.05, ev=.0)
