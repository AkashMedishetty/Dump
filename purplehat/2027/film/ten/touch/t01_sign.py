"""0-84: a museum label on a blue wall. "Please do not touch." A finger flicks the last letter of "not"; it knocks the others off. "touch." jumps up to its "Please". The d hangs on by the brass rim, thinks about it, and goes: the lens goes with it."""
from ten.touch.things import *
A = START['t01_sign']; BOUNCES = (4, 2); HIT = 28; LOOSE = {4: 28., 3: 29.6, 2: 31.2, 1: 32.8, 0: 34.4}; CLICK = 42; TIP = 63; LIFT = 62
def dee(f):
    """The d after it has come loose: x, y of its foot, how far off the face, three turns."""
    x, y = X0, ROW[1]; t = f-LOOSE[0]; w = advance('d', SZ)
    if t < 0: return (x, y, 0, 0, 0, 0)
    g = .62; T = math.sqrt(2*(y-RIM)/g)
    if t < T: return (x+.05*t, y-g*t*t/2, .9*ramp(t, 0, 2), -4*t, 0, 0)
    u = t-T; b = 1.1*abs(math.sin(u*.62))*math.exp(-u/3.2)
    if f < TIP: a = -15+13*math.sin(u*.42)*math.exp(-u/16.); return (x+.05*T+.02*a, RIM+.05+b*.8+.012*abs(a), .62, a, 0, 9*math.sin(u*.42+1.)*math.exp(-u/18.)*.6)
    v = f-TIP; a0 = -15+13*math.sin((TIP-34.4-T)*.42)*math.exp(-(TIP-34.4-T)/16.); d = max(v-4., 0); q = in2(ramp(v, 0, 6)); return (x+.05*T-.3+.06*d, RIM+.05-.9*q-.085*d*d, .62+1.0*q+.40*d+.010*d*d, a0-3*v-2.*d, 14*q+9.5*d, 4*q+3*d)
def build(F):
    FR = list(F); cam = begin(50); sunny(); wall(); root = plaque(); L = letters(); 
    for (j, i), (o, x, y, w) in L.items():
        M, vis = [], []; r = lambda k: hash1(i+10*j, k)-.5; c = crooked(i) if j == 1 else (0, 0, 0)
        for f in FR:
            v = True; m = at_plaque(x+c[0], y+c[1], 0, w, c[2])
            if j == 0: k = settle(f, CLICK, .9, 3.2, .16) if f >= CLICK else 0.; m = at_plaque(x, y+k*(1 if f > CLICK else 0), 0, w)
            elif j == 2:
                u = ramp(f, 37.5-0*i, CLICK); up = (ROW[1]-ROW[2])*(in2(u) if f < CLICK else 1); k = -settle(f, CLICK, .9, 3.2, .22) if f > CLICK else 0; lag = .10*math.sin(math.pi*u)*(i-2.5); m = at_plaque(x, y+up+k+lag, 0, w); v = f < LIFT or f > 400
            elif i == 0: X, Y, Z, a, b, e = dee(f); m = at_plaque(X+c[0]*(f < LOOSE[0]), Y+c[1]*(f < LOOSE[0]), Z, w, a+c[2]*(f < LOOSE[0]), b, e)
            elif f >= LOOSE[i]:
                t = f-LOOSE[i]; g = .62; y0 = y+c[1]; vx, vz = -.16+.3*r(1), .55+.35*r(2); up = .55; T = (up+math.sqrt(up*up+2*g*(y0-RIM-.1)))/g
                if t < T: X, Y, Z = x+vx*t, y0+up*t-g*t*t/2, min(vz*t, .7); R_ = (r(3)*60*t/T+c[2], 6*t, r(4)*14*t)
                else: q = t-T; vy = 2.0+.6*r(5); X, Y, Z = x+vx*T+(vx*1.6+.35*r(6))*q, RIM+.1+vy*q-g*q*q/2, .7+(.95+.5*r(7))*q; R_ = (r(3)*60+r(8)*44*q, 6*T+(17+14*r(9))*q, r(4)*14*T+r(5)*30*q)
                m = at_plaque(X, Y, Z, w, *R_); v = t < 26
            M.append(m); vis.append(v)
        bake(o, FR, M, None if all(vis) else vis)
    # the hand: in from the right, a flick, out again
    tx = L[1, 4][1]+L[1, 4][3]*.8; T_ = (tx, -.55, ROW[1]+1.1); R0 = Matrix.Rotation(math.radians(34), 4, 'Y') @ turned(52, 6, 4)
    if FR[0] < 50:
        def pose(f): u = smooth(ramp(f, 21, 26)); k = ramp(f, 26.6, 28.4); p = blend(POINT, FLICK, u*(1-k)); return blend(p, REST, .5*smooth(ramp(f, 31, 40)))
        def where(f):
            u = 1-out3(ramp(f, 4, 23)); q = in2(ramp(f, 30, 44)); w = smooth(ramp(f, 24, 27))*(1-ramp(f, 27, 28.6)); return Matrix.Translation((26*u+30*q+.9*w-.5*ramp(f, 27, 28.4)*(1-q), -12*u-9*q-1.6*w, -9*u-9*q+.2*math.sin(f*.3))) @ at_tip(POINT, Matrix.Rotation(math.radians(-10*u-12*q), 4, 'Y') @ R0, T_, 'I', .55, .55)
        Hand(FR, pose, where, 3, vis=lambda f: 3 < f < 45)
    global WHERE; WHERE = dict(t0=(L[2, 0][0], (0, 0, DEP)), t1=(L[2, 4][0], (L[2, 4][3], 0, DEP)), top=(L[2, 0][0], (0, SZ*TYPE_K, DEP)), tip=(L[1, 4][0], (L[1, 4][3]*.5, 1., DEP)))
    pc = path_cam([(-3, (-3.2, -D0+1.5, -1.8), (.1, 0, -1.9), 0., 50, 8.), (22, (-2.9, -D0+2.5, -1.7), (.1, 0, -1.8), 0., 50, 8.), (30, (-2.2, -D0+5, -1.6), (.2, 0, -1.7), -1.2, 50, 8.), (44, (-1.6, -D0+3, -1.5), (0, 0, -1.6), 0., 50, 8.), (61, (-1.4, -D0+4, -1.7), (0, 0, -1.7), 0., 50, 8.), (69, (-2.4, -27, -7.), (-3.6, 0, -6.2), -5., 46, 7.), (77, (-3.8, -17, -9.), (-3.6, -2., -11.5), -10., 40, 7.), (87, (-4.6, -13, -17.), (-3.0, -8., -33.), -16., 34, 7.)])
    def fn(f):
        k = pc(f); X, Y, Z, *_ = dee(f); u = smooth(ramp(f, 63, 72)); d = np.array([X+1.1, -Z-.3, Y+.9]); a = np.array(k['at']); a = a*(1-u)+d*u; k['at'] = tuple(a); k['focus'] = tuple(np.array([0, -.2, -1])*(1-u)+d*u)
        if u > 0: v = smooth(ramp(f, 67, 84)); q = np.array([X+1.6, -Z-9.5+3.*v, Y+1.5+6*v]); k['loc'] = tuple(np.array(k['loc'])*(1-u)+q*u)
        return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.02)
