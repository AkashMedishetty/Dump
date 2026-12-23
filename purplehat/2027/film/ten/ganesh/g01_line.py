"""One floor, one morning. 0-84: flour runs from above: a straight line, then a loop round a dot. 84-196: the pattern goes on by itself, the lens rides with the falling flour. 196-308: gifts take their places.
308-462: the lens goes up; in the middle of the pattern stands the mark. 462-504: the floor is washed, and dotted again for the next one."""
from ten.ganesh.things import *
from ten.ganesh import gifts
BOUNCES = (4, 2)
C1, C2, C3, C4 = (START[s] for s in ('g01_line', 'g02_pattern', 'g03_gifts', 'g04_mark')); TOOTH = kolam.centre((0, -1)); FALL = 5.2; Z0 = .5*G*FALL**2
def line():
    """The path, turned so that the first line begins on a straight piece that runs up to the dot at the top. Returns points, length, and where the loop's top is."""
    P, u = kolam.path(.12); P = P[:-1]; i = int(np.argmin(np.hypot(P[:, 0]-TOOTH[0], P[:, 1]-(TOOTH[1]+kolam.R_IN*kolam.D)))); n0 = int(30/.12); P = np.roll(P, -(i-n0), 0); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return P, d, d[n0]
def ride_s(P):
    """How far along the lens' way (top middle, corner, down the side, bottom middle) a place lies; both sides alike."""
    K = np.array([(0, 84), (40, 77), (43, 70), (43, -70), (38, -77), (0, -77)], float); s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; q = np.c_[np.abs(P[:, 0]), P[:, 1]]; best = np.full(len(q), 1e9); s = np.zeros(len(q))
    for a, b, l in zip(K[:-1], K[1:], s0): d = b-a; L = np.linalg.norm(d); t = np.clip(((q-a)@d)/L**2, 0, 1); e = np.linalg.norm(q-a-t[:, None]*d, axis=1); w = e < best; best[w] = e[w]; s[w] = l+t[w]*L
    return s, s0[-1]
SPEED = 1.98
def head(t): return float(spline(t, [(-12, 5.), (0, 11.), (10, 15.), (34, 24.), (42, 27.4), (52, 32.6), (62, 38.), (84, 58.), (90, 66.)]))          # cm of line that has run out
def when(P, d):
    """The frame at which each place of the line is poured."""
    tt = np.linspace(-12, 90, 800); hh = np.array([head(t) for t in tt]); s, S = ride_s(P); T = 80+s/SPEED+1.2*np.sin(P[:, 0]*.9)*np.sin(P[:, 1]*.7); own = d < 62; T[own] = np.minimum(np.interp(d[own], hh, tt), T[own]+99); return T
def flow(t): return t if t < 480 else t-504.                                              # after the wash the next floor begins
def wash(f): return -400. if f < 110 else 200. if f < 460 else mix(96., -400., ramp(f, 461, 520)**.9)          # where the front of the water stands
def damp(f): return mix(1., .0, smooth(ramp(f, 4, 96))) if f < 200 else 1.
def build(F):
    FR = list(F); mid = FR[len(FR)//2]; cam = begin(40); again = mid >= 482                 # again: the floor is clean, new dots
    s_ = daylight(az=-52, el=26, power=6.6, hex_='#FFE9CB', sky_hex='#6F9CFF', sky=.44, angle=.5); sky_(); court()
    boughs(s_, BOUGHS, 95., FR, flow)
    now = lambda f: flow(f); wsh = (lambda f: wash(f) if f > 300 else 200.) if not again else (lambda f: 200.)
    fl = flour('g-flour', FR, now, wsh); mesh_obj('floor', [(-420, -420, 0), (420, -420, 0), (420, 420, 0), (-420, 420, 0)], [(0, 1, 2, 3)], stone(FR, wash, damp), False)
    P, d, dtop = line(); T = when(P, d); V, Q, E = mound(P, d, .62, .15, 3); o = fast('muggu', V, Q, fl); attr_(o, 'T', np.repeat(T, 15)); attr_(o, 'E', E)
    g = np.random.default_rng(5); C = np.array([kolam.centre(c) for c in sorted(kolam.cells())]); na, nr = 40, 11; V, Q, k = [], [], 0; a = np.linspace(0, 2*math.pi, na, endpoint=False)
    for c in C:                                                                           # the dots: a pinch of flour each
        r = np.linspace(1, 0, nr)[:, None]; w = .80*(1+.07*np.sin(2*a+g.uniform(0, 6))+.05*np.sin(5*a+g.uniform(0, 6))+.03*g.normal(0, 1, na)); X = r*np.cos(a)*w; Y = r*np.sin(a)*w; Z = .24*np.maximum(1-(r/.72)**2, 0)**.9*(1+.09*g.normal(0, 1, (nr, na)))+.012*(1-r**4)+.003; e = g.normal(0, .10, 2); V.append(np.stack([X+c[0]+e[0], Y+c[1]+e[1], Z], -1).reshape(-1, 3)); Q.append(grid_faces(nr, na, True)[:, ::-1]+k); k += nr*na
    o = fast('dots', np.vstack(V), np.vstack(Q), fl); attr_(o, 'T', np.full(k, -99.)); attr_(o, 'E', np.tile(np.repeat(np.clip((np.linspace(1, 0, nr)-.6)/.4, 0, 1), na), len(C)))
    # grains that jumped aside and stayed
    n = 62000; i = g.integers(0, len(P), n); off = g.normal(0, 1, (n, 2))*np.where(g.random(n) < .75, .42, 1.0)[:, None]; r = np.clip(g.lognormal(math.log(.024), .4, n), .010, .075); q = np.c_[P[i]+off, r*.6]; o = fast('spill', grains(q, r, 2), grain_faces(n), fl, False); attr_(o, 'T', np.repeat(T[i]+1.5, 6))
    i = g.integers(0, len(C), 9000); off = g.normal(0, .75, (9000, 2)); r = g.uniform(.010, .030, 9000); o = fast('spill2', grains(np.c_[C[i]+off, r*.6], r, 3), grain_faces(9000), fl, False); attr_(o, 'T', np.full(54000, -99.))
    # the mark, poured in the same flour: strokes and dots of the real one
    MP, MT = [], []
    if FR[-1] > 330 and not again:
        r = LOGO['w']/2*MK
        for id_, t0, n_ in (('P', 336, 16), ('h-stem', 344, 9), ('h-arch', 350, 9), ('E-top', 354, 8), ('E-bowl', 356, 12)):
            q = np.array(stroke(id_)['pts'], float); q = np.stack([(q[:, 0]-LW/2)*MK, -(q[:, 1]-LH/2)*MK+MY], 1); e = lambda a_, b_: a_+(a_-b_)/np.linalg.norm(a_-b_)*r; q = np.vstack([e(q[0], q[min(3, len(q)-1)]), q, e(q[-1], q[max(-4, -len(q))])]); q, u = along(q, .10); w = r*np.sqrt(np.clip(1-np.clip(1-u/r, 0, 1)**2, 0, 1))*np.sqrt(np.clip(1-np.clip(1-(u[-1]-u)/r, 0, 1)**2, 0, 1))+.01; V, Q, E = mound(q, u, w*1.05, .34*np.minimum(1, w/r+.1), 9, 31, 0., .95, .10); T_ = t0+n_*u/u[-1]; o = fast('mark', V, Q, fl); attr_(o, 'T', np.repeat(T_, 31)); attr_(o, 'E', E*.9); i = g.integers(0, len(q), 26*int(u[-1])); MP.append(q[i]+g.uniform(-.9, .9, (len(i), 2))*w[i][:, None]); MT.append(T_[i])
        for x_, y_, t0 in ((d_['x'], d_['y'], t_) for d_, t_ in zip(LOGO['dots'], (364, 366, 368))): R_ = LOGO['rd']*MK; c = ((x_-LW/2)*MK, -(y_-LH/2)*MK+MY); rr = np.linspace(1, 0, 18)[:, None]; b_ = np.linspace(0, 2*math.pi, 60, endpoint=False); X = rr*np.cos(b_)*R_*1.03+c[0]; Y = rr*np.sin(b_)*R_*1.03+c[1]; Z = .36*np.maximum(1-rr**3, 0)*(1+.06*g.normal(0, 1, (18, 60)))+.004; o = fast('markdot', np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(18, 60, True)[:, ::-1], fl); attr_(o, 'T', np.full(1080, t0)); attr_(o, 'E', np.repeat(np.clip((np.linspace(1, 0, 18)-.93)/.07, 0, 1), 60)); MP.append(np.array(c)+g.normal(0, .8, (900, 2))); MT.append(np.full(900, t0*1.))
    # flour in the air: every grain lands where the line is at that moment, hops once, rests
    lo, hi = flow(FR[0])-9, flow(FR[-1])+5; own = d < 62; dense = np.r_[np.repeat(np.arange(own.sum()), 120), np.repeat(np.nonzero(~own)[0], 7)]; dense = dense[(T[dense] > lo) & (T[dense] < hi)]
    Pa, Ta, Oa = P[dense], T[dense], own[dense]
    if MP: q, t_ = np.vstack(MP), np.concatenate(MT); w = (t_ > lo) & (t_ < hi); Pa, Ta, Oa = np.vstack([Pa, q[w]]), np.r_[Ta, t_[w]], np.r_[Oa, np.zeros(w.sum(), bool)]
    if len(Pa):
        n = len(Pa); tl = Ta+g.uniform(-.5, .5, n); hand_ = Oa; sp_ = np.where(hand_, .10, .16)[:, None]*g.normal(0, 1, (n, 2)); r = np.clip(g.lognormal(math.log(.030), .35, n), .014, .075); hop = g.uniform(.1, .9, n)**2; vx = g.normal(0, .16, (n, 2)); S = []
        for f in FR:
            t = flow(f)-tl; z = np.where(t < 0, Z0-.5*G*(t+FALL)**2, 0); up_ = np.clip(t, 0, 6); h = np.maximum(hop*(up_*1.0-.5*.42*up_**2)*.55, 0); x = Pa+sp_+vx*np.minimum(up_, 4)[:, None]; gone = (t < -FALL) | (t > 7); S.append(grains(np.c_[x, np.where(gone, -4., z+h+r*.6)], r, 4))
        o = fast('falling', S[0], grain_faces(n), principled('g-dust', '#FFFFFF', rough=1., spec=.02), False); shape_anim(o, FR, S) if len(FR) > 1 else None
    if FR[0] < 300 or again: gifts.waiting() if FR[0] < 230 else None
    if FR[-1] > 186 and not again: offer(FR)
    global WHERE; WHERE = dict(tooth=(o, tuple(TOOTH)+(0,)))
    K = LENS(); pc = path_cam(K)
    def fn(f): k = pc(f); u = smooth(ramp(f, 316, 346))*(1-smooth(ramp(f, 474, 490))); dd = (Vector(k['at'])-Vector(k['loc'])).normalized(); w = Vector((0, 0, 1)).lerp(Vector((0, 1, 0)), u); k['up'] = tuple((w-dd*w.dot(dd)).normalized()); return k
    lampbits = [o for o in bpy.data.objects if o.name.split('.')[0] in ('lampbody', 'oil', 'lip', 'wick', 'char')]
    def each(f):                                                                          # from above its shadow would lie where the words stand
        for o in lampbits: o.visible_shadow = f < 328
    Cam(cam, fn, FR); return each, lambda f: dict(ev=.06-.12*smooth(ramp(f, 196, 214))*(1-smooth(ramp(f, 318, 344))), bloom=.06, vig=.15, contrast=1.20, sat=1.04)
BOUGHS = ((-20, 98, 20, 50), (34, 92, 200, 40), (-92, 62, -15, 62), (-88, 8, 20, 60), (-86, -60, 25, 66), (62, -78, 165, 62), (70, 0, 170, 46), (74, 58, 190, 50), (-30, -112, 30, 50))
MK, MY = .1300, 16.                                                                         # the mark: cm to a unit of the logo, and where its middle lies
FLOWERS = ((-10.6, -49., 0), (10.8, -50., 3), (-19.5, -53., 5), (19., -52., 7), (-13., -62.5, 9), (13.5, -62., 11), (-26., -44., 12), (26.5, -45., 14), (-27., -60., 16), (27., -59., 18))
def offer(FR):
    """Flowers roll in and stop (210-238), grass and the leaf with modaks are laid down (224, 231), the lamp is set down (238) and lit (252)."""
    fw = gifts.tagetes(); g = np.random.default_rng(12); late = 214
    for i, (x, y, dt) in enumerate(FLOWERS):
        o = gifts.inst_of('flower', fw); sd = 1 if x > 0 else -1; R_ = 2.2*g.uniform(.85, 1.08); az = g.uniform(0, 6.28); M = []
        for f in FR: u = ramp(f, 192+dt*.9, 192+dt*.9+32); k = 1-out3(u)-.04*math.sin(math.pi*ramp(u, .72, 1.)); s = sd*k*52.; M.append(Matrix.Translation((x+s, y-6.*k*math.sin(i), .02+R_*.62*min(1, abs(k)*9))) @ Matrix.Rotation(s/R_*.9, 4, 'Y') @ Matrix.Rotation(az, 4, 'Z') @ Matrix.Scale(R_/2.2, 4))
        bake(o, FR, M, [f > 192+dt*.9 for f in FR])
    low = lambda f, t0, n=12, h=30.: h*(1-smooth(ramp(f, t0-n, t0)))**1.6
    for (x, y, a), t0, sd in (((-20.5, -65.5, 38), 224, 3), ((21., -65., -36), 227, 4)): d_ = gifts.durva(seed=sd); bake(d_, FR, [Matrix.Translation((x, y, .1+low(f, t0))) @ Matrix.Rotation(math.radians(a+14*(1-smooth(ramp(f, t0-11, t0)))), 4, 'Z') @ Matrix.Rotation(math.radians(-16*(1-smooth(ramp(f, t0-11, t0)))), 4, 'X') @ Matrix.Translation((0, 0, 0)) for f in FR], [f > t0-11 for f in FR]); [bake_vis(q, FR, [f > t0-11 for f in FR]) for q in d_.children]
    pl = gifts.plate(); dg = gifts.dough(); [setattr(q, 'parent', pl) for q in ()]; me = [gifts.modak(s) for s in range(3)]
    for i, (x, y, z, s) in enumerate(((-2.4, -1.5, .25, 1.), (2.5, -1.6, .25, .98), (0., 2.6, .25, 1.02), (-4.6, 2.2, .28, .9), (4.7, 2.1, .28, .92), (0., -4.9, .28, .9))): V, Q = me[i % 3]; o = fast('modak', V*s*.88, Q, dg, True, pl); o.location = (x, y, z); o.rotation_euler = (0, 0, i*1.1)
    bake(pl, FR, [Matrix.Translation((0, -58.5, .05+low(f, 231))) @ Matrix.Rotation(math.radians(9*(1-smooth(ramp(f, 219, 231)))), 4, 'X') for f in FR], [f > 220 for f in FR])
    L_ = gifts.lamp(FR, lambda f: smooth(ramp(f, 250, 258))); bake(L_, FR, [Matrix.Translation((0, -43., .05+low(f, 238, 14, 36.))) @ Matrix.Rotation(math.radians(5*(1-smooth(ramp(f, 225, 238)))), 4, 'Y') for f in FR], [f > 225 for f in FR])
    kids = lambda o: [q for c in o.children for q in [c]+kids(c)]
    for o, t0 in ((pl, 219), (L_, 224)): [bake_vis(q, FR, [f > t0 for f in FR]) for q in kids(o) if q.name[:5] != 'flame']
    if FR[0] < 330: st = gifts.steam(FR, lambda f: f, (0, -58., 2.4)); [bake_vis(o, FR, [233 < f < 330 for f in FR]) for o in st]
def LENS():
    x, y = TOOTH
    return [(-3, (x+9.4, y+4.2, 5.9), (x+7.9, y-13.2, .7), 4., 40, 12.), (0, (x+9.1, y+4.4, 5.8), (x+7.6, y-13., .7), 4., 40, 12.), (20, (x+5.6, y+8.2, 5.8), (x+3.4, y-7.4, -.2), 1., 40, 12.), (40, (x+.8, y+15., 6.6), (x-.3, y-1.6, -2.4), -3., 40, 12.), (60, (x-4.5, y+15., 9.), (x+.3, y-2.6, -4.6), -7., 36, 12.), (74, (x-12., y+16., 11.), (x-7., y-4., -3.), -10., 32, 11.), (82, (x-26., y+10., 11.5), (x-30., y-7., 2.), -8., 29, 9.),
        (91, (-39., 86., 11.), (-68., 74., 5.), -4., 28, 8.),
        (101, (-43., 52., 9.), (-45., 84., 1.2), 4., 28, 7.), (126, (-43., 0., 8.5), (-41., 32., -1.2), -3., 28, 7.), (152, (-43., -52., 8.5), (-43., -20., -1.4), 3., 28, 7.), (174, (-42., -94., 9.), (-34., -62., -1.8), 4., 30, 6.), (198, (-28., -121., 9.2), (-10., -62., 0.), 3., 35, 5.),
        (216, (-17., -126., 9.), (-3., -58., -1.), 0., 40, 4.5), (252, (3., -122., 9.), (.5, -56., -3.2), 0., 47, 4.5), (300, (14., -118., 10.6), (0., -54., -4.4), 1.5, 53, 4.5), (322, (8., -96., 62.), (0., -34., 0.), 4., 38, 8.), (348, (0., -4., TOPH), (0., 2.4, 0.), 0., 40, 11.), (366, (0., 2.3, TOPH-7.), (0., 2.5, 0.), 0., 40, 11.), (460, (0., 2.3, TOPH-13.), (0., 2.5, 0.), 0., 40, 11.),
        (474, (0., 3., TOPH-22.), (0., 4., 0.), 1., 40, 11.), (486, (7., 58., 62.), (5., 56., 0.), 9., 38, 11.), (496, (x+9.8, y+6., 11.), (x+8.2, y-12.4, .7), 6., 40, 12.), (501, (x+9.2, y+4.4, 6.1), (x+7.8, y-13.1, .7), 4., 40, 12.), (504, (x+9.1, y+4.4, 5.8), (x+7.6, y-13., .7), 4., 40, 12.), (507, (x+8.7, y+4.8, 5.8), (x+7.1, y-12.4, .7), 3.6, 40, 12.)]
TOPH = 166.
