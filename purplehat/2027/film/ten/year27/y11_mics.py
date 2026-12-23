"""540-588 November. A whole field of conference microphones. On the beat they lean over together to the one who speaks; the ones with a white wind shield and a lit blue ring are the digits."""
from ten.year27.things import *
A = START['y11_mics']; K_ = .125; EL = 42.; TREE = True
def foam(name, hex_, tint):
    m, k = fresh(name, hex_, rough=.95, spec=.1, sheen=.5, sheen_tint=tint)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 9., 3, .8), .8, .06), b.inputs['Normal'])
    return m
def mic(white):
    fo = foam('y-foam1', '#FBFBF9', '#FFFFFF') if white else foam('y-foam0', '#1A4FE0', '#6FA0FF'); mt = principled('y-mic', '#0C1236', rough=.32, metal=.6); ring = emission('y-ring1', '#2F7BFF', 9.) if white else principled('y-ring0', '#12309A', rough=.25, coat=.5); r = empty('mic')
    parts = []; pf = [(0, 5.4), (.9, 5.25), (1.5, 4.8), (1.82, 4.0), (1.88, 3.0), (1.72, 1.6), (1.35, .9), (0, .9)]; a = np.linspace(0, 2*math.pi, 25)[:-1]
    def lat(p, mi): V = [(q*math.cos(t), q*math.sin(t), z) for t in a for q, z in p]; m = len(p); parts.append((V, [(i*m+j, ((i+1) % 24)*m+j, ((i+1) % 24)*m+j+1, i*m+j+1) for i in range(24) for j in range(m-1)], mi))
    lat(pf, 0); lat([(0, .85), (1.15, .85), (1.15, .2), (1.0, .1), (1.0, -.0), (0, 0)], 1); lat([(0, -.0), (1.42, -.0), (1.62, -.2), (1.62, -.75), (1.42, -.95), (0, -.95)], 2); lat([(0, -.95), (1.05, -.95), (.7, -2.2), (.42, -3.), (.42, -30), (0, -30)], 1); bpy.data.objects.remove(r); return link_out(merged('mic', parts, [fo, mt, ring], True))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); e = math.radians(EL); L = Lens(K_, 50, (0, -math.cos(e), math.sin(e)), at=(0, 0, 0), fstop=6.3, size=.9); s_ = daylight(az=150, el=42, power=2.4, hex_='#FFE2B8', sky_hex='#3F74FF', sky=.34, angle=1.)
    mesh_obj('floor', [(-600, -600, -30), (600, -600, -30), (600, 900, -30), (-600, 900, -30)], [(0, 1, 2, 3)], principled('y-dark', '#0A1C80', rough=.4), False); C = field(37., (-720, 720), (-1330, 900), True, .03, 4); inn = dist(C) > 1; W = L.ground(C); me = [mic(False), mic(True)]; g = np.random.default_rng(3); off_ = link_out(mesh_obj('x', me[1].vertices and [v.co[:] for v in me[1].vertices], [tuple(p.vertices) for p in me[1].polygons], None, True)); LEN = 26.; print('mics', len(C), inn.sum())
    for i, (p, q) in enumerate(zip(C, W)):
        o = link(bpy.data.objects.new('m', me[int(inn[i])])); ph = g.uniform(0, 6); j = g.normal(0, 1, 2); dl = (p[0]+500)/1000*4+g.uniform(0, 1.2); sc = g.uniform(.96, 1.04); M = []
        for f in FR:
            t = T_(f)-dl; a = 34*(1-back(ramp(t, -3, 7), 1.9)); b_ = 0.
            for b0, am, s in ((24, 9., 1), (36, 6., -1)): dd = t-b0; b_ += s*am*math.exp(-dd/6.)*math.sin(dd*.55) if dd > 0 else 0
            M.append(Matrix.Translation((q[0], q[1], q[2]-LEN)) @ Matrix.Rotation(math.radians(-a+b_+j[0]*1.5+.7*math.sin(t*.2+ph)), 4, 'Y') @ Matrix.Rotation(math.radians(10+.5*a+j[1]*2), 4, 'X') @ Matrix.Translation((0, 0, LEN-2.6)) @ Matrix.Scale(sc, 4))
        bake(o, FR, M)
    area('top', (-60, -120, 200), (0, 0, 0), 60, 90000., '#FFFFFF'); area('rim', (120, 200, 90), (0, 0, 0), 60, 70000., '#FFC98A'); L.go(cam, FR); return None, lambda f: dict(bloom=.12, vig=.14, contrast=1.08, sat=1.03)
