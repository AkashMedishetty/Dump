"""0-72: "There's an app in applause." White tiles with single letters stand on a sunlit blue floor, a run of blank ones leads to them. It falls, and they fall; three of blue glass jump, become one tile and come down on the lens.
690-720: at a late clap they all stand up again."""
from ten.app.things import *
BOUNCES = (8, 2); PITCH_ = 5.75; ROW = 11.6; TH_ = 1.7
LINES = ((("T", "h", "e", "r", "e", "'s", None, "a", "n"), 1), (("a", "p", "p", None, "i", "n"), 0), (("*a", "*p", "*p", "l", "a", "u", "s", "e."), -1))
HIT = 19.; JUMP = 27.; FUSE = 47.
def layout():
    out = []
    for S, r in LINES:
        w = sum(.62 if s is None else 1. for s in S); x = -w/2*PITCH_
        for s in S:
            d = .62 if s is None else 1.
            if s is not None: out.append((s, x+d*PITCH_/2, r*ROW, r))
            x += d*PITCH_
    return out
def run_(pts, step=3.7):
    P, u = along(bez(*[(x, y, 0) for x, y in pts], n=30), step); d = np.gradient(P, axis=0); return [(p[0], p[1], math.degrees(math.atan2(-q[0], q[1]))) for p, q in zip(P, d)]
def fall(u, end=90., T=6.5):
    """Degrees, u frames after the push."""
    if u <= 0: return 0.
    return end*(u/T)**2.4 if u < T else end-end*.07*abs(math.sin((u-T)*1.0))*math.exp(-(u-T)/1.8)
def rise(u, end=90., T=10.):
    return end*(1-back(clamp(u/T), 1.25)) if u < T else 0.
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= 360; Tt = (lambda f: f-720.) if late else (lambda f: float(f)); cam = begin(50); s_ = daylight(az=146, el=38, power=5.6, hex_='#FFE6C2', angle=.5); gobo(s_, (2, 4, 0), 130, (2, 3), (36., 36.), 2.0, 34, 6, 22, (6, 4), 420)
    fl = plane_('floor', -500, 500, -400, 500, floor_blue())
    # the run of blank tiles: in from the front, out at the back
    A_ = run_(((-30, -96), (-21, -76), (-3, -62), (13, -50), (12, -36), (1.5, -26), (0, -18.6))); B_ = run_(((0, 25), (-4, 37), (-20, 47), (-24, 62), (-2, 74), (24, 84), (30, 104), (8, 124), (-24, 140)))
    me = {}
    def blank():
        if 'm' not in me: o = slab_('blank', sq(5.2, 7.4, 1.15, 8)+[0, 3.7], 0, TH_, white_(), .26, None, 5); me['m'] = o.data; return o
        return link(bpy.data.objects.new('blank', me['m']))
    nA = len(A_)
    for i, (x, y, yaw) in enumerate(A_): o = blank(); t0 = HIT-1.5-(nA-1-i)*.62; t1 = -30+(nA-1-i)*.45+13; bake(o, FR, [stand_(x, y, rise(Tt(f)-t1, 64.) if late else fall(Tt(f)-t0, 64., 4.5), yaw) for f in FR])
    for i, (x, y, yaw) in enumerate(B_): o = blank(); t0 = HIT+11+i*.62; t1 = -30+3+i*.25; bake(o, FR, [stand_(x, y, rise(Tt(f)-t1, 64.) if late else fall(Tt(f)-t0, 64., 4.5), yaw) for f in FR])
    blue = []
    for s, x, y, r in layout():
        g = s[0] == '*'; o = letter_tile(s.strip('*'), glass=g); t0 = HIT+(r+1)*4.2+abs(x)*.13; t1 = -28+(1-r)*3.4+abs(x)*.12
        if g and not late: blue.append((o, x, y)); continue
        bake(o, FR, [stand_(x, y, rise(Tt(f)-t1) if late else fall(Tt(f)-t0)) for f in FR])
    if not late:
        C_ = np.array([1., -14., 34.])
        for i, (o, x, y) in enumerate(blue):
            M, vis = [], []; P0 = np.array([x, y+.85, 3.7]); j0 = JUMP+1.2*i-4
            for f in FR:
                t = Tt(f); u = ramp(t, j0, FUSE); sq_ = math.sin(math.pi*ramp(t, j0-4, j0))*.0; e = 1-(1-u)**2; p = P0+(C_+[(i-1)*2.2*(1-u), 0, 0]-P0)*np.array([smooth(u), smooth(u), 1-(1-u)**2.2]); a = 360*2*smooth(u)*(1 if i != 1 else -1); sp = 14*(i-1)*math.sin(math.pi*u)
                M.append(Matrix.Translation(tuple(p)) @ Matrix.Rotation(math.radians(sp), 4, 'Y') @ Matrix.Rotation(math.radians(90-a*.5), 4, 'X') @ Matrix.Rotation(math.radians(a*.25*(i-1)), 4, 'Y') @ Matrix.Translation((0, -3.7, -.85))); vis.append(t < FUSE)
            put(o, FR, M, vis)
        big = glass_tile(rim=.36); M = []; vis = []
        for f in FR:
            t = Tt(f); u = ramp(t, FUSE, 70); g = 1+0*u; p = C_+[0, 0, 3*math.sin(math.pi*ramp(t, FUSE, FUSE+10))]; k = pose_(t); d = (np.array(k['loc'])-C_); d /= np.linalg.norm(d); p = p+d*(np.linalg.norm(np.array(k['loc'])-C_)-13.5)*in2(ramp(t, FUSE+4, 72)); q = facing(-Vector(d), (0, 0, 1)).to_matrix().to_4x4(); w = 1-out3(ramp(t, FUSE, FUSE+17)); M.append(Matrix.Translation(tuple(p)) @ q @ Matrix.Rotation(math.radians(-430*w), 4, 'Y') @ Matrix.Rotation(math.radians(80*w), 4, 'X') @ Matrix.Rotation(math.radians(-16*(1-ramp(t, 58, 71))), 4, 'Z') @ Matrix.Translation((0, 0, -TH/2))); vis.append(t >= FUSE)
        put(big, FR, M, vis)
    global WHERE; WHERE = dict(mid=(fl, (0, 0, 0)))
    area('strip', (-60, 40, 80), (0, 0, 0), 20, 30000., '#FFFFFF', 120); area('front', (30, -140, 60), (0, 0, 0), 80, 52000., '#BFD2FF')
    Cam(cam, lambda f: pose_(Tt(f)), FR); return None, lambda f: dict(bloom=.08, vig=.14, contrast=1.10, sat=1.03)
def pose_(t):
    if t <= 0: return path_cam([(-34, (9., -78., 70.), (0, 6., 2.), -7., 46, 5.6), (-18, (3., -92., 78.), (0, 2., 1.5), -2., 46, 7.), (-7, (0, -95., 79.), (0, 1.5, 1.), 0., 46, 8.), (0, (0, -95., 79.), (0, 1.5, 1.), 0., 46, 8.), (1, (0, -95., 79.), (0, 1.5, 1.), 0., 46, 8.)])(t)
    return path_cam([(-1, (0, -95., 79.), (0, 1.5, 1.), 0., 46, 8.), (9, (0, -95., 79.), (0, 1.5, 1.), 0., 46, 8.), (HIT, (-1., -91., 76.), (0, 1., 1.), .5, 46, 8.), (32, (-12., -70., 66.), (-1., -2., 8.), 6., 40, 6.3), (FUSE, (-13., -52., 76.), (.6, -10., 27.), 8., 36, 5.6), (60, (-4., -50., 80.), (1., -13., 33.), 3., 40, 6.3), (73, (0, -46., 84.), (1., -14., 35.), 0., 44, 8.)])(t)
