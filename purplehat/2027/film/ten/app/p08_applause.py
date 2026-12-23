"""486-594: applause. Two tiles clap. Four. Sixteen. Then a whole house of them, tier above tier, claps in waves, the late sun flashes on every face, and the lens flies over their heads to the stage."""
from ten.app.things import *
A = START['p08_applause']; BOUNCES = (6, 2); CLAP = [9, 18, 22.5, 27]+[27+4.5*i for i in range(1, 40)]; TW2 = 12.; HERO = (0., -150.)
def pair_mesh():
    """Two tiles that meet: left and right half, hinge on y at the floor. Low, for thousands."""
    P = sq(TW2, n=3)+[0, TW2/2]; return slab_part(P, .06, 1.9, .3, 2)
RUN_, RISE_, ROWS_ = 16.5, 11.5, 21
def seats():
    """Tiers in a horseshoe round the stage at 0, 0: x, y, z, turn, row."""
    out = []
    for row in range(ROWS_):
        r = 150.+row*RUN_; n = int(math.radians(200)*r/16.6)
        for i in range(n+1): a = math.radians(-90)+math.radians(200)*((i+.5*(row % 2))/n-.5); out.append((r*math.cos(a), r*math.sin(a), row*RISE_, a+math.pi/2, row))
    return np.array(out)
def open_(t, ph, hold=0.):
    """How far two hands are apart, degrees: they swing out, and meet on the beat."""
    u = ((t-ph)/9.) % 1.; return 30*math.sin(math.pi*u)**.8*(1-hold)
def build(F):
    bpy.context.scene.render.motion_blur_shutter = .28
    FR = list(F); T_ = lambda f: f-A; cam = begin(32); s_ = daylight(az=52, el=37, power=5.4, hex_='#FFE4BE', angle=.5); S = seats(); g = np.random.default_rng(3)
    # the house: white tiers, a blue wall behind
    wt = white_('a-tier', '#F1F2F4', .5); prof = [(122., -3.)]
    for row in range(ROWS_): r = 150.+row*RUN_-RUN_/2; prof += [(r, prof[-1][1]), (r, row*RISE_)]
    prof += [(prof[-1][0]+RUN_+14, prof[-1][1])]; n = 160; a = np.linspace(math.radians(-196), math.radians(16), n); ring_ = lambda name, pr, m_: mesh_obj(name, [(p*math.cos(b), p*math.sin(b), z) for b in a for p, z in pr], [(i*len(pr)+j, (i+1)*len(pr)+j, (i+1)*len(pr)+j+1, i*len(pr)+j+1) for i in range(n-1) for j in range(len(pr)-1)], m_, False)
    ring_('house', prof, wt); ring_('back', [prof[-1], (prof[-1][0], 900.)], floor_blue('a-back', '#1F5BEA', .5))
    st = blue_('a-stage', '#1C55EE', .16); turned_('stage', [(0, -3), (118, -3), (118, 7), (116, 9), (0, 9)], st, 120); plane_('ground', -900, 900, -900, 900, wt, -3.1); gobo(s_, (0, -250, 80), 900, (3, 3), (260., 260.), 14., 46, 23, 190, (0, 40), 0)
    # the crowd
    Vp, Fp = pair_mesh(); hero = np.argmin(np.hypot(S[:, 0]-HERO[0], S[:, 1]-HERO[1])); near = np.hypot(S[:, 0]-S[hero, 0], S[:, 1]-S[hero, 1]); order = np.argsort(near); start = np.full(len(S), 0.); rank = np.empty(len(S), int); rank[order] = np.arange(len(S)); wh_ = g.random(len(S)) < .13; wh_[hero] = False
    begin_ = np.where(rank == 0, 0., np.where(rank < 2, 13.5, np.where(rank < 4, 18., np.where(rank < 16, 22.5, 27.+near/34.)))); ph = np.where(rank < 4, 0., (S[:, 0]*.012+S[:, 4]*.22)*1.0+g.normal(0, .5, len(S)))
    jit = g.normal(0, .025, len(S))
    def pose(t):
        out = []
        for i, (x, y, z, w, row) in enumerate(S):
            e = clamp((t-begin_[i])/4.5); solo = open_(t, 0. if rank[i] < 4 else ph[i])*e+(1-e)*4.; hs = .9*abs(math.sin(math.pi*(t/9.)))*e                     # first everybody for himself
            u = (t/18.-(w-0.)*1.15+.012*row+jit[i]) % 1.; q = math.sin(math.pi*min(u/.55, 1.))**1.2; m = smooth(ramp(t, 31, 42)); out.append((mix(solo, 2.+40.*q, m), mix(hs, 5.5*q, m)))          # then a wave runs round the house: up, open, clap
        return np.array(out)
    PS = [pose(T_(f)) for f in FR]; yaw = S[:, 3]+g.uniform(.30, .62, len(S))*np.where((np.arange(len(S))//1) % 2, -1, 1); yaw[order[:16]] += .5*np.where(np.arange(16) % 2, -1, 1)
    def crowd(idx, name, mat):
        nV = len(Vp); Fc = np.concatenate([np.array([i for i in range(1)])]) if False else None; c, s = np.cos(yaw[idx]), np.sin(yaw[idx]); faces = [tuple(int(q)+k*nV for q in f) for k in range(2*len(idx)) for f in Fp]
        def shape(P):
            o = np.radians(P[idx, 0]); out = np.empty((2*len(idx), nV, 3))
            for h, sd in enumerate((-1, 1)):
                # a tile standing on its foot, face outwards to its side, leaning out by o
                X = sd*(Vp[:, 2][None]*np.cos(o)[:, None]+Vp[:, 1][None]*np.sin(o)[:, None]); Z = Vp[:, 1][None]*np.cos(o)[:, None]-Vp[:, 2][None]*np.sin(o)[:, None]+P[idx, 1][:, None]; Y = np.broadcast_to(Vp[:, 0][None], X.shape)*(-sd); out[h::2, :, 0] = S[idx, 0][:, None]+X*c[:, None]-Y*s[:, None]; out[h::2, :, 1] = S[idx, 1][:, None]+X*s[:, None]+Y*c[:, None]; out[h::2, :, 2] = S[idx, 2][:, None]+Z+.3
            return out.reshape(-1, 3)
        o = mesh_obj(name, shape(PS[0]), faces, mat, True)
        if len(FR) > 1: shape_anim(o, FR, [shape(p) for p in PS])
        return o
    I = np.arange(len(S)); near8 = order[:16]; far = np.setdiff1d(I, near8); crowd(far[~wh_[far]], 'blue', blue_('a-crowd', '#1C55EE', .14)); crowd(far[wh_[far]], 'white', white_('a-crowdw', '#FBFBF9', .2))
    for i in near8:                                                                            # true glass near the lens
        x, y, z, w, row = S[i]
        for sd in (-1, 1):
            o = glass_tile('hand', w=TW2, th=1.95); M = []
            for f, p in zip(FR, PS): op, hop = p[i]; M.append(Matrix.Translation((x, y, z+.3+hop)) @ Matrix.Rotation(yaw[i], 4, 'Z') @ Matrix.Rotation(math.radians(sd*op), 4, 'Y') @ Matrix.Rotation(sd*math.pi/2, 4, 'Z') @ Matrix.Rotation(math.pi/2, 4, 'X') @ Matrix.Translation((0, TW2/2, .06)))
            bake(o, FR, M)
    hx, hy, hz = S[hero, :3]; global WHERE; WHERE = dict(mid=(bpy.data.objects['stage'], (0, 0, 9)))
    area('front', (hx+30, hy+60, hz+50), (hx, hy, hz+6), 30, 16000., '#DCE6FF').visible_glossy = False; area('strip', (hx-40, hy+30, hz+30), (hx, hy, hz+6), 5, 12000., '#FFFFFF', 60)
    pc = path_cam([(-4, (12., -114., 26.), (0., -150., 3.), -6., 40, 9.), (9, (15., -108., 21.), (0., -151., 3.), -4., 40, 9.), (20, (22., -92., 24.), (0., -154., 4.), -2., 36, 9.), (28, (28., -52., 38.), (0., -170., 4.), 3., 28, 16.), (40, (38., 14., 82.), (0., -208., 14.), 5., 25, 16.), (64, (-20., 44., 104.), (0., -212., 6.), 2., 25, 16.), (88, (-46., 30., 108.), (-4., -214., 2.), -3., 26, 16.), (99, (-24., -100., 150.), (-6., -340., 116.), -3., 28, 16.), (111, (0., -250., 230.), (0., -460., 236.), 0., 30, 16.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.12, vig=.16, contrast=1.10, sat=1.03)
