"""0-78: a telephone on a white table in the morning. Its cord writes: call. It rings, the handset jumps up, and the word is pulled out of the table.
520-728: the handset comes home. The dial runs back; in its middle is the mark. Then the cord lies down and writes the word again."""
from ten.call.things import *
A, B = START['g01_ring'], START['g07_good']; BOUNCES = (4, 2); PX, TILT = 26., math.radians(25); KY = PX*math.cos(TILT); LAND = 26                   # pixels to a centimetre; how far the lens leans; when the handset lands (from B)
SZ = 190/PX/TYPE_K; X0, Y1, Y2 = -17.3, 18.9, 8.1; PH = Vector((0, -11.6, 0)); KW = 4.75; CX = -10.2
def letters_call():
    """The word as one line: x, y in heights of a small letter, z in centimetres. It crosses itself, so the later stroke lies on top."""
    c = [(-.75, -.30, 0), (-.30, .02, 0), (.16, .62, 0), (.52, .97, 0), (.80, .90, .3), (.74, .72, .5), (.52, .92, .9), (.22, .90, 1.0), (.03, .52, 1.0), (.16, .10, .2), (.55, -.02, 0), (.95, .22, 0)]
    a = [(1.32, .74, 0), (1.72, .99, 0), (1.42, 1.0, .5), (1.12, .74, .9), (1.10, .32, .9), (1.32, .0, .3), (1.62, .20, 0), (1.86, .70, 0), (1.95, 1.0, .5), (1.93, .46, 1.0), (2.04, .06, .3), (2.32, .06, 0)]
    l = [(.40, .58, 0), (.72, 1.30, 0), (.74, 1.82, 0), (.52, 1.94, .3), (.36, 1.56, .8), (.33, .80, 1.05), (.42, .18, .5), (.68, -.02, 0), (1.0, .12, 0)]
    return c+a+[(2.32+x, y, z) for x, y, z in l]+[(3.30+x, y, z) for x, y, z in l]
def written(hs):
    """The way of the cord when it lies on the table. hs: where it goes into the handset."""
    return [(-10.4, -7.5, 1.2), (-14.5, -7., .6), (-18.6, -3.4, .6), (-19.2, 2.4, .6), (-16.6, 5.5, .6), (-14.6, 6.2, .6)]+[(CX+x*KW, Y2+y*KW, .6+z) for x, y, z in letters_call()]+[(12.2, 9.5, .6), (16.2, 8.4, .6), (18.4, 3.6, .6), (17.8, -3.2, .8), (15.4, -6.8, 3.4), (12.6, -7.3, 9.), tuple(hs)]
def pulled(hs, sag=0.):
    p = np.array((-10.4, -7.5, 1.2)); q = np.array(hs); u = np.linspace(0, 1, 30)[:, None]; P = p+(q-p)*u; P[:, 0] += -7*np.sin(np.pi*u[:, 0])*(1-.4*u[:, 0]); P[:, 2] += -sag*np.sin(np.pi*u[:, 0]); return [tuple(x) for x in P]
def way(P, n=520): P = bez(*P, n=20); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, d[-1], n); return np.stack([np.interp(q, d, P[:, i]) for i in range(3)], 1)
RINGS = ((1, 9), (13, 21)); LIFT = [float(spline(t, [(0, .06), (14, .14), (LAND, .177), (44, .17), (62, .16), (121, .16), (145, .05), (163, 0.), (208, 0.)])) if t < 163 else 0. for t in range(209)]
def beat_(t): return math.cos(math.pi*t/2)                                                                  # six times a second to and fro, with the ends of the swing on whole frames
def ringing(t):
    e = max((smooth(ramp(t, a, a+1.5))*(1-smooth(ramp(t, b-1.5, b))) for a, b in RINGS)); return e
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= 300; cam = begin(50); s_ = daylight(az=146, el=40, power=5.0, hex_='#FFF3E2', angle=.5); gobo(s_, (2, -4, 0), 130, (2, 3), (34., 40.), 2.0, 34, 6, 22, (6, 4), 420)
    mesh_obj('table', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], paper('g-table', '#FBFBFA', '#F3F2EF', scale=.4), False); ph, wheel = telephone(); hd, cups = handset(blue(), principled('g-hole', '#0A0830', rough=.6)); ink = principled('i-ink', '#1B0850', rough=.42, spec=.4, coat=.3, coat_rough=.2)
    M, H_, W_, C_ = [], [], [], {}; home = Matrix.Translation(PH) @ Matrix.Translation(REST); cam_at = Vector((0, -math.sin(TILT)*102, math.cos(TILT)*102)); hold = home.copy()
    for f in FR:
        if not late:
            t = f-A; e = ringing(t); j = e*beat_(t); M.append(Matrix.Translation(PH+Vector((-.16*j, 0, .16*e*(1-abs(beat_(t)))))) @ Matrix.Rotation(math.radians(-2.4*j), 4, 'Z')); u = ramp(t, 24, 58); k = quint(u); up_ = back(ramp(t, 24, 34), 1.4)
            loc = Vector(PH)+Vector(REST)+Vector((.30*j+1.0*k, .25*e*abs(beat_(t))+5.*k, e*(.45+1.15*abs(beat_(t)))+16*up_*(1-k)+58*k)); R_ = Matrix.Rotation(math.radians(7.5*j+24*math.sin(math.pi*ramp(t, 24, 46))+90*k), 4, 'Z') @ Matrix.Rotation(math.radians(9.*j-14*math.sin(math.pi*ramp(t, 24, 40))), 4, 'Y') @ Matrix.Rotation(math.radians(-(180-25)*smooth(ramp(t, 26, 56))), 4, 'X')
            W_.append(0.)
        else:
            t = f-B; d = in2(1-ramp(t, 0, LAND)); a_ = 1-smooth(ramp(t, 0, LAND-3)); s = kick_(t, LAND, 3.); M.append(Matrix.Translation(PH+Vector((0, 0, 0))) @ Matrix.Rotation(math.radians(.9*s*math.sin((t-LAND)*2.4)), 4, 'Z')); e = 0
            loc = Vector(PH)+Vector(REST)+Vector((14*a_, -8*a_, 52*d+1.1*abs(math.sin((t-LAND)*.62))*math.exp(-(t-LAND)/2.6)*(t > LAND))); R_ = Matrix.Rotation(math.radians(-150*a_), 4, 'Z') @ Matrix.Rotation(math.radians(60*a_), 4, 'Y') @ Matrix.Rotation(math.radians(5*s*math.sin((t-LAND)*1.5)), 4, 'Y')
            W_.append(math.radians(-250*smooth(ramp(t, 30, 44))+250*ramp(t, 47, 74)))                                    # the dial: drawn round, and running back
        m = Matrix.Translation(loc) @ R_; H_.append(m); C_[f] = m @ Vector((9.9, 0, -.6))
    bake(ph, FR, M); bake(hd, FR, H_); base = wheel.matrix_basis.copy(); bake(wheel, FR, [Matrix.Rotation(w, 4, 'Z') for w in W_])
    # the cord
    ways = {}; s = np.linspace(0, 1, 520)
    for f in FR:
        hs = tuple(C_[f]); w = way(written(hs)); v = way(pulled(hs, 5.))
        if not late: t = f-A; e = np.clip((t-24.5-(1-s)*13)/11., 0, 1)
        else: t = f-B; e = 1-np.clip((t-138-s*26)/16., 0, 1)
        e = (e*e*(3-2*e))[:, None]; p = w*(1-e)+v*e; q = ringing(t)*np.minimum(1, np.minimum(s, 1-s)*14) if not late else 0*s; p[:, 1] += .30*q*np.sin(s*70+math.pi/2*t); p[:, 0] += .16*q*np.cos(s*52-math.pi/2*t); p[:, 2] += (6*np.sin(np.pi*e)*np.sin(s*22+f*.5)[:, None])[:, 0]*.4; p[:, 2] = np.maximum(p[:, 2], .6); ways[f] = p
    cord('cord', blue('g-cord'), FR, ways, turns=205, r=.50, wire=.185, ends=1.6)
    # the letters
    L = []
    for j, (tx, y) in enumerate((('Give us', Y1), ('a', Y2))): L += [(o, X0+x, y, w, j*7+i) for i, (ch, o, x, w) in enumerate(solid(tx, SZ, ink, .24, .03))]
    for o, x, y, w, i in L:
        Q, vis = [], []; r = lambda k: hash1(i, k)-.5
        for f in FR:
            if not late: t = f-A; u = max(0., t-(27+(12-i)*.75)); j = ringing(t)*beat_(t+i % 2*2); z = .28+4.2*u-.10*u*u+.5*ringing(t)*abs(beat_(t+i % 2)); Q.append(Matrix.Translation((x+(1.6+1.2*r(1))*u, y+(1.0+1.6*r(2))*u+.12*j, z)) @ Matrix.Translation((w/2*(j != 0), 0, 0)) @ Matrix.Rotation(math.radians(r(3)*46*u+(2.2+1.6*r(6))*j), 4, 'Z') @ Matrix.Translation((-w/2*(j != 0), 0, 0)) @ Matrix.Rotation(math.radians((8+r(4)*20)*u), 4, 'X') @ Matrix.Rotation(math.radians(r(5)*30*u), 4, 'Y') @ Matrix.Translation((-w/2, 0, 0))); vis.append(u < 26)
            else: t = f-B; t0 = 168+i*2.1; u = clamp((t0-t)/8.); h = 90*u*u+1.6*abs(math.sin((t-t0)*.75))*math.exp(-(t-t0)/3.)*(t > t0); Q.append(Matrix.Translation((x, y, .28+h)) @ Matrix.Rotation(math.radians(r(3)*70*u), 4, 'Z') @ Matrix.Rotation(math.radians(r(4)*90*u), 4, 'X') @ Matrix.Translation((-w/2, 0, 0))); vis.append(t > t0-8)
        bake(o, FR, Q, None if all(vis) else vis)
    area('strip', (-40, 34, 60), (0, -4, 0), 12, 9000., '#FFFFFF', 80); area('gold', (44, 26, 34), (0, -8, 4), 16, 7000., '#FFC27A')
    global WHERE; WHERE = dict(ear=(cups[1], (0, 0, -2.7)), dial=(wheel, (0, 0, 1)))
    D = 960/PX*50/18; V0 = Vector((0, -math.sin(TILT)*D, math.cos(TILT)*D)); c0 = tuple(V0); dl = PH+Vector(DIAL); n_ = Vector((0, -math.sin(SLOPE), math.cos(SLOPE)))
    if not late:
        def fn(f):
            t = f-A; i = FR.index(f); ear = H_[i] @ Vector((-8.55, 0, -2.4)); k = quint(ramp(t, 26, 62)); d_ = H_[i].to_3x3() @ Vector((0, 0, -1)); far = ear+d_*mix(26., 7.5, smooth(ramp(t, 44, 80))); loc = V0.lerp(far, k); at = Vector((0, 0, 0)).lerp(ear, smooth(ramp(t, 24, 52))); return dict(loc=tuple(loc), at=tuple(at), roll=-10*math.sin(math.pi*ramp(t, 24, 70)), lens=50, fstop=mix(9., 8., k), focus=tuple(at))
    else:
        p1 = dl+n_*46; pc = path_cam([(-3, (-20, -60, 52), tuple(PH+Vector((3, 0, 16))), 10., 44, 8.), (10, (-15.3, -69.6, 59.5), tuple(PH+Vector((1, 0, 12))), 5., 45, 8.), (LAND, (-5.3, -68., 58.2), tuple(PH+Vector((0, 0, 9.))), 1., 46, 8.), (44, tuple(p1+Vector((3, -10, 6))), tuple(dl+Vector((0, -1.0, 2.))), -3., 48, 9.), (62, tuple(dl+n_*34.5), tuple(dl+Vector((0, -1.9, -1.2))), 0., 50, 9.), (121, tuple(dl+n_*31.3), tuple(dl+Vector((0, -1.9, -1.2))), 0., 50, 9.), (141, tuple(dl+n_*40+Vector((-3, -6, 14))), tuple(dl+Vector((0, 4, 0))), 4., 50, 9.), (164, c0, (0, 0, 0), 0., 50, 9.), (188, c0, (0, 0, 0), 0., 50, 9.), (211, c0, (0, 0, 0), 0., 50, 9.)])
        def fn(f): k = pc(f-B); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 1, 0)); k['up'] = tuple((u-d*u.dot(d)).normalized()); return k
    Cam(cam, fn, FR)
    if late: lift(cam, FR, lambda f: float(np.interp(f-B, np.arange(0, 209), LIFT)))
    return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.02)
def kick_(t, h, d): return math.exp(-(t-h)/d) if t >= h else 0.
