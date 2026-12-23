"""The flight of drums and the three balls. Everything repeats every PX cm to the right and PZ cm up, and its finishes every three times."""
from ten.kit import *
G_ = 980.; RB = 4.5; DIP = 1.15; BEAT_S = .5; WALL = 84.
DIA = (40.6, 38., 35.5, 33., 30.5, 28., 25.4); DEEP = (27., 25., 23., 21., 19., 16., 12.); RISE = (24., 25., 26., 27., 28., 30., 80.); STEP = (43., 41., 38.5, 36., 34., 32., 75.5)
PX, PZ = sum(STEP), sum(RISE); XD = tuple(sum(STEP[:k]) for k in range(7)); ZD = tuple(sum(RISE[:k]) for k in range(7)); YD = (-9., -3., 4., 9., 7., 1., -6.)                    # the eighth place is air
def drum_at(m):
    """Middle of the skin of drum m (m = 8 turn + k, k < 7)."""
    n, k = divmod(m, 8); return np.array([n*PX+XD[k], YD[k], n*PZ+ZD[k]])
F0 = 36                                                                                                    # the film begins in the middle of a flight of drums
def hit_at(m, j): return 12*m+8*j-F0                                                                          # frame of the contact of ball j
def spot(m, j):
    """Where on the skin: never quite the middle."""
    n, k = divmod(m, 8); a = 6.28*hash1(k+8*(n % 3), j+3); r = 1.+2.2*hash1(k+8*(n % 3), j+9); return drum_at(m)+[r*math.cos(a), r*math.sin(a), 0]
def ball_at(f, j):
    """Free fall from contact to contact, nothing else."""
    u = (f+F0-8*j)/12.; m = math.floor(u+1e-9); L = 1; m0 = m
    if m % 8 == 7: m0 = m-1
    if m0 % 8 == 6: L = 2
    a, b = spot(m0, j), spot(m0+L, j); T = L*BEAT_S; t = (u-m0)*BEAT_S; p = a+(b-a)*t/T; p[2] = a[2]+((b[2]-a[2])/T+G_*T/2)*t-G_*t*t/2+RB-DIP; return p
def middle(f):
    """The heart of the group, without the bounces: what the lens follows."""
    X = Z = 0
    for w, d in ((1, -12), (2, -6), (3, 0), (2, 6), (1, 12)):
        for j in range(3): u = (f+F0+d-8*j)/12.; m = math.floor(u); n, k = divmod(m, 8); q = k+u-m; q_ = (0, 1, 2, 3, 4, 5, 6, 8); X += w*(n*PX+float(np.interp(q, q_, XD+(PX,))))/27.; Z += w*(n*PZ+float(np.interp(q, q_, ZD+(PZ,))))/27.
    t = (f+F0-68) % 96; Z += 74*math.sin(math.pi*t/50.)**2 if t < 50 else 0.                         # the long flight: the lens looks after them
    return np.array([X, 0., Z])
# ------------------------------------------------------------------ materials
def lacquer(name, hex_, rough=.16): return coat(name, hex_, rough, .03, spec=.5) if False else principled(name, hex_, rough=rough, coat=1., coat_rough=.03, spec=.5)
def skin():
    """Coated drum head: warm white, a fine tooth, and light comes through it."""
    m, k = fresh('u-skin', '#F6F3EC', rough=.48, spec=.35)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; t = noise(P, 5., 5, .7); w = noise(P, .16, 5, .65); K_(mix_(rng(w, .42, .66, 0, 1, True), '#F8F6F0', '#E9E4D8'), b.inputs['Base Color']); K_(bump(t, .22, .03), b.inputs['Normal']); nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin('#FFE9C8'), 1); mx.inputs[0].default_value = .36; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def finishes(): return dict(blue=lacquer('u-blue', '#1C55EE'), white=lacquer('u-white', '#F7F8FB', .2), chrome=chrome('u-chrome', '#E2E5EA', .06), brass=brass('u-brass', '#E3B25C', .15), walnut=walnut('u-walnut', axis=2, rough=.24, s=.8))
SETS = (('blue', 'white', 'walnut', 'blue', 'white', 'brass', 'chrome'), ('white', 'blue', 'white', 'walnut', 'blue', 'white', 'brass'), ('walnut', 'white', 'blue', 'white', 'brass', 'blue', 'chrome'))
# ------------------------------------------------------------------ one drum
NR, NS = 26, 72
def disc(R): r = R*np.linspace(0, 1, NR+1)[1:]; a = 2*math.pi*np.arange(NS)/NS; V = np.vstack([[0, 0, 0]]+[np.stack([q*np.cos(a), q*np.sin(a), 0*a], 1) for q in r]); F = [(0, 1+i, 1+(i+1) % NS) for i in range(NS)]+[(1+k*NS+i, 1+(k+1)*NS+i, 1+(k+1)*NS+(i+1) % NS, 1+k*NS+(i+1) % NS) for k in range(NR-1) for i in range(NS)]; return V, F
def sag(V, R, H, f):
    """The skin at frame f: under a ball it gives like a skin under a finger, then it rings out. H: contacts (frame, x, y)."""
    z = np.zeros(len(V)); r = np.hypot(V[:, 0], V[:, 1])
    for h, x, y in H:
        d = f-h
        if d < 0 or d > 22: continue
        k = 1. if d == 0 else .62*math.exp(-d/4.2)*math.cos(math.pi*d*.86); q = np.hypot(V[:, 0]-x, V[:, 1]-y); p = np.clip(np.log((R+2)/np.maximum(q, 1.6))/math.log((R+2)/1.6), 0, 1) if d == 0 else np.cos(np.clip(r/R, 0, 1)*math.pi/2); z -= DIP*k*p*np.clip((R-r)/2., 0, 1)
    return np.c_[V[:, :2], z]
def lathe_part(prof, seg=96, ang=0.):
    m = len(prof); a = ang+2*math.pi*np.arange(seg)/seg; P = np.array(prof, float); V = np.stack([np.outer(np.cos(a), P[:, 0]), np.outer(np.sin(a), P[:, 0]), np.tile(P[:, 1], (seg, 1))], -1).reshape(-1, 3); return V, [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)]
def box_part(c, u, sx, sy, sz, e=.18):
    """A small block with eased edges, u: its outward direction (angle)."""
    P = []; F = []
    for z, k in ((-sz/2, e), (-sz/2+e, 0), (sz/2-e, 0), (sz/2, e)): x, y = sx/2-k, sy/2-k; P += [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    for i in range(3): F += [(4*i+q, 4*i+(q+1) % 4, 4*i+4+(q+1) % 4, 4*i+4+q) for q in range(4)]
    F += [(3, 2, 1, 0), (12, 13, 14, 15)]; P = np.array(P); q = np.stack([P[:, 0]*math.cos(u)-P[:, 1]*math.sin(u), P[:, 0]*math.sin(u)+P[:, 1]*math.cos(u), P[:, 2]], 1); return q+np.asarray(c), F
MADE = {}
def drum_meshes(k, M):
    """Shell, steel and hoops of size k: meshes that all drums of this size share."""
    R, D = DIA[k]/2, DEEP[k]; n = 8 if k < 5 else 6; ch = [];
    hoop = lambda z, s: [(R+.15, z-1.7*s), (R+.95, z-1.7*s), (R+1.35, z-1.55*s), (R+1.42, z-1.3*s), (R+1.3, z-1.05*s), (R+.55, z-.95*s), (R+.45, z-.6*s), (R+.48, z+.75*s), (R+.8, z+1.0*s), (R+.82, z+1.15*s), (R+.55, z+1.22*s), (R+.2, z+1.1*s), (R+.12, z+.8*s), (R+.12, z-1.7*s)]
    ch += [(*lathe_part(hoop(0, 1), 120), 0), (*lathe_part(hoop(-D, -1), 120), 0)]
    for i in range(n):
        a = 2*math.pi*(i+.5)/n; c, s = math.cos(a), math.sin(a); P = lambda r, z: (r*c, r*s, z); L = min(6.5, D*.3); zt, zb = -min(9., D*.36), -D+min(9., D*.36)
        for z0, z1 in ((.1, zt), (-D-.1, zb)): ch += [(*tube_part(P(R+1.05, z0), P(R+1.05, z1), .27, 10), 0), (*tube_part(P(R+1.05, z0+(.75 if z0 > -1 else -.75)), P(R+1.05, z0-(.3 if z0 > -1 else -.3)), .5, 6), 0)]
        ch += [(*box_part(P(R+.75, zt-L/2+1.2 if D > 24 else (zt+zb)/2), a, 1.7, 1.5, L if D > 24 else abs(zb-zt)+2.4, .3), 0)]
        if D > 24: ch += [(*box_part(P(R+.75, zb+L/2-1.2), a, 1.7, 1.5, L, .3), 0)]
    sh = [(*lathe_part([(R, -.5), (R, -D+.5)], 120), 0), (*lathe_part([(R-.75, -D+.5), (R-.75, -.5), (R-.35, -.05), (R, -.5)], 120), 1), (*lathe_part([(R, -D+.5), (R-.35, -D+.05), (R-.75, -D+.5)], 120), 1)]; return ch, sh
def turn_drum(m, M, F, near=True):
    n, k = divmod(m, 8); R, D = DIA[k]/2, DEEP[k]; c = drum_at(m); a = math.pi/2; e = empty('drum', tuple(c)); e.rotation_euler = (0, 0, .3+.13*k); fin = SETS[n % 3][k]
    if (k, fin) not in MADE:
        ch, sh = drum_meshes(k, M); h = merged('hoops', ch, [M['chrome']]); s = merged('shell', sh, [M[fin], M['inside']]); MADE[k, fin] = (h.data, s.data); h.parent = s.parent = e
    else:
        for me in MADE[k, fin]: link(bpy.data.objects.new('part', me), e)
    # the skin stands in the world's directions, so that a ball's place on it is simply x, y
    V, Q = disc(R+.1); H = [(hit_at(m, j), *(spot(m, j)-c)[:2]) for j in range(3)]; o = mesh_obj('skin', V, Q, M['skin'], True); o.location = c
    if len(F) > 1 and near and any(h-1 <= F[-1] and h+23 >= F[0] for h, *_ in H): shape_anim(o, F, [sag(V, R, H, f) for f in F])
    # its two arms to the wall, a flange with four screws at the end
    A = []; z = -min(D*.5, 13.)
    for x in (-5.5, 5.5):
        y0 = math.sqrt(R*R-x*x)-.2; A += [(*tube_part((c[0]+x, c[1]+y0, c[2]+z), (c[0]+x, WALL, c[2]+z), .95, 24), 0), (*tube_part((c[0]+x, WALL-3.4, c[2]+z), (c[0]+x, WALL-1.2, c[2]+z), 1.5, 24), 0)]
    A += [(*box_part((c[0], c[1]+R+.6, c[2]+z), math.pi/2, 1.7, 15., 5., .4), 0), (*box_part((c[0], WALL-.6, c[2]+z), math.pi/2, 1.3, 19., 8., .35), 0)]
    for x in (-8., 8.): A += [(*ball_part((c[0]+x, WALL-1.3, c[2]+z+zz), .55, (1, .6, 1), 6, 12), 0) for zz in (-2.4, 2.4)]
    merged('arm', A, [M['chrome']]); return e
def hop(f, H, T, h0=0.):
    """Something light on the skin jumps at each contact and falls back: height at frame f. T: how long it flies, frames, per contact."""
    for (h, t) in zip(H[::-1], T[::-1]):
        d = f-h
        if d >= 0: return 0. if d >= t else .5*G_*(d/24.)*((t-d)/24.)
    return 0.
def chalk(m, F, mat, n=46):
    """Grains of chalk on the skin."""
    H = [hit_at(m, j) for j in range(3)]
    if len(F) < 2 or H[0]-90 > F[-1] or H[-1]+60 < F[0]: return
    nn, k = divmod(m, 8); g = np.random.default_rng(100+k+8*(nn % 3)); R = DIA[k]/2; c = drum_at(m); r = R*.88*np.sqrt(g.uniform(.02, 1, n)); a = g.uniform(0, 6.283, n); s = g.uniform(.07, .16, n); TT = g.uniform(2.5, 7.6, (n, 3))*np.clip(1.25-r/R*.7, .4, 1.2)[:, None]; dr = g.uniform(-.4, 1.7, (n, 3)); da = g.normal(0, .07, (n, 3)); B, Q = ball_part((0, 0, 0), 1., (1, 1, .8), 3, 5); FA = [tuple(i+len(B)*q for i in t) for q in range(n) for t in Q]
    def at(f):
        out = []
        for i in range(n):
            q = [min(1., max(0., (f-h)/TT[i, j])) for j, h in enumerate(H)]; rr = min(R-1., r[i]+sum(x*y for x, y in zip(q, dr[i]))); aa = a[i]+sum(x*y for x, y in zip(q, da[i])); z = hop(f, H, list(TT[i])); out.append(B*s[i]+[rr*math.cos(aa), rr*math.sin(aa), z+s[i]*.8])
        return np.vstack(out)
    o = mesh_obj('chalk', at(F[0]), FA, mat, True); o.location = c; shape_anim(o, F, [at(f) for f in F]); return o
def sticks(m, F, mat):
    """A pair of sticks that somebody left on the rim."""
    n, k = divmod(m, 8); c = drum_at(m); R = DIA[k]/2; H = [hit_at(m, j) for j in range(3)]; prof = [(.01, -20.3), (.45, -20.2), (.72, -19.6), (.74, -18.5), (.74, 9), (.60, 13), (.36, 17.4), (.33, 18.2), (.48, 18.8), (.56, 19.5), (.46, 20.2), (.01, 20.5)]
    for i, (off, tu, T) in enumerate(((R*.62, 24., (5.2, 6.0, 7.4)), (R*.62+2.6, 31., (6.2, 5.0, 6.6)))):
        a = math.radians(-118+tu); o = turned_('stick', prof, mat, 32, None); M_ = []
        for f in F:
            z = hop(f, H, list(T)); w = 0.
            for h, t in zip(H, T):
                d = f-h
                if 0 <= d < t: w = math.sin(math.pi*d/t)*(9 if i else -7)
            M_.append(Matrix.Translation((c[0]+off*math.cos(a), c[1]+off*math.sin(a), c[2]+1.22+.74+z)) @ Matrix.Rotation(a+math.pi/2+math.radians(w*.8), 4, 'Z') @ Matrix.Rotation(math.radians(90+w), 4, 'Y'))
        bake(o, F, M_)
def balls(F, M):
    for j, mt in enumerate(('ball', 'steel', 'ball')):
        o = ball('ball', RB, M[mt], seg=112); X = []
        for f in F: p = ball_at(f, j); u = (f+F0-8*j)/96.; X.append(Matrix.Translation(tuple(p)) @ Matrix.Rotation(2*math.pi*(3*u), 4, 'Y') @ Matrix.Rotation(.5+j, 4, 'X'))
        bake(o, F, X)
