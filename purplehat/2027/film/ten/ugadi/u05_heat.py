"""192-240: heat. A green chilli, bent until it gives: on the beat it breaks, and seeds and juice fly out of the wet inside."""
from ten.ugadi.things import *
A = START['u05_heat']; BOUNCES = (6, 2); SNAP = 8
def bendy(t): return 26*in2(ramp(t, -6, SNAP)) if t < SNAP else 26+20*(1-math.exp(-(t-SNAP)/3.))+.35*(t-SNAP)
def apart(t): return 0. if t < SNAP else 1.15*(1-math.exp(-(t-SNAP)/2.6))+.012*(t-SNAP)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); s_ = daylight(az=-118, el=42, power=7.0, hex_='#FFE8C2', sky_hex='#7FA8FF', sky=.8, angle=.6); golden(); leaf_gobo(s_, (4, 34, -6), 60, F=FR, T=T_, rows=((11, 0.),)); g = np.random.default_rng(3); up_ = 10.
    c = cloth(flat=0., folds=1.6, seed=8); c.location = (0, 6, 0); curtain(60.); H = {}
    for tip in (False, True):
        r = chilli_half(tip, 6.4 if tip else 5.4, .98); r2 = empty('arm'); r.parent = r2; sg = 1 if tip else -1; M_ = []
        for f in FR: t = T_(f); dr = -.004*max(0, t-26)**2; M_.append(Matrix.Translation((sg*apart(t), 0, up_+(.55 if tip else -.25)*apart(t)+.25*math.sin(t*.09+tip)+dr)) @ Matrix.Rotation(math.radians(sg*(bendy(t)*.60-4)), 4, 'Y') @ Matrix.Rotation(math.radians(sg*((-4+(56 if tip else 34)*(1-math.exp(-max(0, t-SNAP)/6.)))+.25*max(0, t-SNAP))), 4, 'Z') @ (Matrix.Identity(4) if tip else Matrix.Rotation(math.pi, 4, 'Z')))
        bake(r2, FR, M_); H[tip] = r2
    sm = [seed_mesh(.23, i) for i in range(2)]; jd = wet('u-drop', '#F4FFE0', 1.35, 0., shadow='#F0FFD8'); bd = bpy.data.objects.get('x') or None; dm = ball('dr', .10, jd, seg=16); dme = dm.data; bpy.data.objects.remove(dm)
    sl = lambda t: 5.2*(1-math.exp(-(t-SNAP)/4.2))+.16*(t-SNAP)
    for i in range(120):
        seed = i < 46; d = Vector((g.normal(0, .55), g.normal(-.35, .75), g.normal(.45, .7))); d *= g.uniform(.35, 1.25)/max(.5, d.length); p0 = Vector((g.normal(0, .25), g.normal(0, .35), g.normal(0, .35))); ax, w = spin(g, 1.1); k = g.uniform(.8, 1.2) if seed else g.uniform(.35, 1.4)**1.6; o = inst_of('fly', sm[i % 2] if seed else dme); M_ = []
        for f in FR: t = T_(f); e = sl(t) if t > SNAP else 0.; q = max(0, t-SNAP); M_.append(Matrix.Translation(Vector((0, 0, up_+.2))+p0+d*e*1.15-Vector((0, 0, .0052*q*q))) @ rot(ax, w*e) @ (Matrix.Rotation(i, 4, 'Z') if seed else Matrix.Diagonal((1, 1, 1+.5*math.exp(-q/5.), 1))) @ Matrix.Scale(k, 4))
        bake(o, FR, M_, [T_(f) > SNAP for f in FR])
    a = area('fill', (-24, -34, 22), (0, 0, up_), 24, 3400., '#DCE8FF'); a.visible_glossy = True; area('strip', (16, -16, 26), (0, 0, up_), 3, 1500., '#FFFFFF', 26); area('under', (0, -10, 0), (0, 0, up_), 12, 1300., '#FFFFFF')
    mo = area('mouth', (-2.5, -15, up_+4.), (1.2, 0, up_+.4), 3.5, 1500., '#FFF4DC'); mo.visible_glossy = True
    pc = path_cam([(-3, (-3.6, -20., 14.6), (.4, 0, up_-1.1), 7., 60, 11., (0, -.8, up_)), (SNAP-1, (-1.8, -17., 13.4), (0, 0, up_-1.0), 4., 60, 11., (0, -.8, up_)), (SNAP+4, (-3.4, -15.6, 13.4), (.1, 0, up_-1.2), -2., 60, 12., (0, -.9, up_+.3)), (28, (-1.6, -13.4, 13.4), (.7, 0, up_-1.0), 3., 60, 12., (1.2, -.9, up_+.4)), (50, (1.7, -8.4, 12.7), (1.6, 0, up_-.40), 9., 60, 13., (1.4, -.9, up_+.5))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.04)
