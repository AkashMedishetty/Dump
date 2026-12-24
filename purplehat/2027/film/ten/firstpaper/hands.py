"""Two hands for "First paper.": the jointed generic hand of the WebXR input profiles (MIT, Amazon 2019, see room/LICENSE-hand.md), turned so that the fingers run along +y, the back of the hand looks up and the wrist is the origin. 1 unit = 1 cm.
Here it gets joints that can be posed, fingers that find their own way to a point, nails, creases, finger prints and skin that takes light."""
from ten.kit import *
from mathutils.bvhtree import BVHTree
from scipy.optimize import least_squares
_D = np.load(os.path.join(os.path.dirname(__file__), 'hand.npz')); V0, F0, W0, J0 = _D['V'].astype(float), [tuple(int(i) for i in f if i >= 0) for f in _D['F']], _D['W'].astype(float), _D['J'].astype(float)
def _arm(V, F, W, L=15., n=7):
    """The mesh ends in a flat cut behind the wrist: open it and let the forearm go on."""
    y0 = V[:, 1].min(); cut = {i for i, v in enumerate(V) if v[1]-.354*v[2] < -1.25}; keep = [f for f in F if not all(i in cut for i in f)]; E = {}
    for f in keep:
        for a, b in zip(f, f[1:]+f[:1]): E[a, b] = 1
    nxt = {b: a for a, b in E if (b, a) not in E}; s0 = next(iter(nxt)); loop = [s0]
    while nxt[loop[-1]] != s0: loop.append(nxt[loop[-1]])
    used = sorted({i for f in keep for i in f}); mp = {j: i for i, j in enumerate(used)}; V2 = V[used]; W2 = W[used]; F2 = [tuple(mp[i] for i in f) for f in keep]; R = V[loop]; c = R.mean(0); prev = [mp[i] for i in loop]; m = len(loop); a = np.arctan2(R[:, 2]-c[2], R[:, 0]-c[0])
    for k in range(1, n+1):
        u = k/n; q = u*u*(3-2*u); w, h = 2.95+1.35*q, 2.15+1.55*q; r = np.hypot(R[:, 0]-c[0], R[:, 2]-c[2]); e = w*h/np.sqrt((h*np.cos(a))**2+(w*np.sin(a))**2); rr = r*(1-smooth(u*1.6))+e*smooth(u*1.6); P = np.stack([c[0]+rr*np.cos(a), R[:, 1]*(1-u)+(y0-L)*u, c[2]+rr*np.sin(a)], 1); b = len(V2); V2 = np.vstack([V2, P]); W2 = np.vstack([W2, np.tile(np.eye(W.shape[1])[0], (m, 1))]); cur = list(range(b, b+m)); F2 += [(prev[i], prev[(i+1) % m], cur[(i+1) % m], cur[i]) for i in range(m)]; prev = cur
    return V2, F2, W2
V0, F0, W0 = _arm(V0, F0, W0)
DIG = dict(thumb=(1, 2, 3, 4), index=(5, 6, 7, 8, 9), middle=(10, 11, 12, 13, 14), ring=(15, 16, 17, 18, 19), pinky=(20, 21, 22, 23, 24)); NM = tuple(DIG); PAR = {0: None}
for q in DIG.values(): PAR.update({j: (q[i-1] if i else 0) for i, j in enumerate(q)})
LOCAL = {j: (J0[j] if p is None else np.linalg.inv(J0[p]) @ J0[j]) for j, p in PAR.items()}; INV = np.linalg.inv(J0)
LIM = dict(thumb=((-35, 35), (-25, 45), (-15, 60), (-20, 75)), finger=((-16, 16), (-22, 88), (0, 105), (-4, 70)))
def rot(ax, a): c, s = math.cos(a), math.sin(a); m = np.eye(4); i, j = [(1, 2), (2, 0), (0, 1)][ax]; m[i, i] = m[j, j] = c; m[i, j], m[j, i] = -s, s; return m
def joints(pose):
    """pose: {digit: (spread, bend, bend, bend)} in degrees, spread away from the middle of the hand; thumb: (across the palm, bend at the root, bend, bend). Returns the 25 joint matrices."""
    G = {0: J0[0]}
    for n, q in DIG.items():
        p = pose.get(n, (0, 0, 0, 0)); r = np.radians(p)
        if n == 'thumb': L = [rot(1, -r[0]) @ rot(0, -r[1]) @ rot(2, math.radians(pose.get('twist', 0))), rot(0, -r[2]), rot(0, -r[3]), np.eye(4)]
        else: L = [np.eye(4), rot(1, r[0]*(1 if n in ('index',) else -1 if n != 'middle' else 1)) @ rot(0, -r[1]), rot(0, -r[2]), rot(0, -r[3]), np.eye(4)]
        for j, l in zip(q, L): G[j] = G[PAR[j]] @ LOCAL[j] @ l
    return np.array([G[i] for i in range(25)])
def skin_(pose, V=V0, W=W0):
    T = joints(pose) @ INV; H = np.c_[V, np.ones(len(V))]; return np.einsum('ij,jkl,il->ik', W, T, H)[:, :3]
def _fine():
    """The rest shape as it is drawn (twice subdivided), for finding points on the skin."""
    me = bpy.data.meshes.new('t'); me.from_pydata(V0.tolist(), [], F0); o = link(bpy.data.objects.new('t', me)); o.modifiers.new('s', 'SUBSURF').levels = 2; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:] for v in e.vertices]); F = [tuple(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return V, F
_T = {}
def tree():
    if 't' not in _T: _T['t'] = BVHTree.FromPolygons(*[x.tolist() if hasattr(x, 'tolist') else x for x in _fine()])
    return _T['t']
def _hit(j, p, d):
    """From a point p in the frame of joint j along d: where the ray leaves the skin, coming from outside."""
    M = J0[j]; o = M[:3, :3] @ np.asarray(p, float)+M[:3, 3]; d = M[:3, :3] @ np.asarray(d, float); d /= np.linalg.norm(d); c = tree().ray_cast(Vector(o+d*3), Vector(-d)); return np.array(c[0]) if c[0] is not None else None
def pads():
    """The soft middle of every fingertip, in the frame of its last joint."""
    if 'p' not in _T:
        _T['p'] = {}
        for n, q in DIG.items(): j = q[-1]; h = _hit(j, (0, 0, .12), (0, -1, 0)); _T['p'][n] = np.linalg.inv(J0[j]) @ np.r_[h, 1.]
    return _T['p']
def reach(pose, goals, free=None, root=None, soft=.012, n=60):
    """Bend the digits until their pads lie on the goals: {digit: (point, direction the pad looks)} in the space of the hand (or of the world when root, a 4x4 matrix, is given)."""
    P = pads(); out = dict(pose); R = np.linalg.inv(np.array(root)) if root is not None else np.eye(4)
    for n_, g in goals.items():
        p = (R @ np.r_[np.asarray(g[0], float), 1.])[:3]; d = None if len(g) < 2 or g[1] is None else R[:3, :3] @ np.asarray(g[1], float)/np.linalg.norm(g[1]); x0 = np.array(pose.get(n_, (0, 10, 20, 12)), float); lim = np.array(LIM['thumb' if n_ == 'thumb' else 'finger'], float); j = DIG[n_][-1]
        def f(x): G = joints({n_: x, 'twist': pose.get('twist', 0)})[j]; e = (G @ P[n_])[:3]-p; r = [*(e*3)]; r += [] if d is None else [*((G[:3, 1]*-1-d)*.8)]; r += [*(soft*(x-x0))]; r += [] if n_ == 'thumb' else [.02*(x[3]-.62*x[2])]; return r
        s = least_squares(f, np.clip(x0, lim[:, 0]+.1, lim[:, 1]-.1), bounds=(lim[:, 0], lim[:, 1]), max_nfev=n); out[n_] = tuple(s.x)
    return out
def mixp(a, b, u):
    a, b = {**b, **a}, {**a, **b}; return {k: (tuple(np.array(a[k])*(1-u)+np.array(b[k])*u) if k != 'twist' else a.get('twist', 0)*(1-u)+b.get('twist', 0)*u) for k in set(a) | set(b)}

def flesh(name, back, palm, dark, age=0., nail=False):
    """Skin: the back darker, the palm lighter; folds at the joints, a net of fine lines, prints on the tips, a soft sheen. age: more folds and veins."""
    m, k = fresh(name, back, rough=.47, spec=.42, sss=1., sss_radius=(1., .36, .20))
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; b.inputs['Subsurface Scale'].default_value = .16; A = lambda n, o=0: (lambda a: (setattr(a, 'attribute_name', n), a.outputs[o])[1])(N('ShaderNodeAttribute')); R = A('rest', 1); q = N('ShaderNodeSeparateXYZ'); K_(A('dig', 1), q.inputs[0]); al, pal, seen = q.outputs; tp = N('ShaderNodeSeparateXYZ'); K_(A('tip', 1), tp.inputs[0])
    wob = M('MULTIPLY', M('SUBTRACT', noise(R, 1.1, 1, .5), .5), .16); a_ = M('ADD', al, wob); G = lambda c, w: M('EXPONENT', M('MULTIPLY', M('POWER', M('DIVIDE', M('SUBTRACT', a_, c), w), 2.), -1.)); ps, ds = rng(pal, .0, .5, 0, 1, True), rng(pal, -.75, -.25, 1, 0, True)
    add = lambda L: functools.reduce(lambda x, y: M('ADD', x, y), L)
    fold = M('MULTIPLY', ps, add([M('MULTIPLY', G(c, w), s) for c, w, s in ((.985, .016, .8), (1.035, .012, .5), (2.0, .020, .8), (.05, .018, .6))]))           # palm side: one or two clean lines
    wr = M('MULTIPLY', ds, add([M('MULTIPLY', G(c+o, .014 if c < 2 else .018), s*(1+.7*age)) for c, L in ((1.0, ((-.10, .35), (-.055, .7), (-.015, .9), (.03, .8), (.075, .5))), (2.02, ((-.10, .4), (-.03, .75), (.05, .6)))) for o, s in L]))     # knuckles: several
    def cells(sc, st, w): v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = sc; K_(mapping(R, st), v.inputs['Vector']); return rng(v.outputs['Distance'], 0, w, 0, 1, True)
    net = M('ADD', M('MULTIPLY', cells(6.5, (1, .6, 1), .14), .6), M('MULTIPLY', cells(16., (.8, 1, 1), .2), .35)); fine = noise(R, 45., 3, .6)
    r_ = M('SQRT', add([M('POWER', M('MULTIPLY', tp.outputs[0], 1.25), 2.), M('POWER', M('SUBTRACT', tp.outputs[2], .15), 2.), .0004])); pr = M('SINE', M('ADD', M('MULTIPLY', r_, 125.), M('MULTIPLY', noise(R, 1.6, 2, .5), 26.))); prm = M('MULTIPLY', rng(pal, .2, .6, 0, 1, True), rng(al, 2.0, 2.25, 0, 1, True))
    h = add([M('MULTIPLY', fold, -2.6), M('MULTIPLY', wr, -1.5), M('MULTIPLY', net, .30+.12*age), M('MULTIPLY', fine, .24), M('MULTIPLY', M('MULTIPLY', pr, prm), .20)])
    if age: ridge = M('SUBTRACT', 1., M('MULTIPLY', M('ABSOLUTE', M('SUBTRACT', noise(mapping(R, (1.2, .30, 1.2)), .8, 2, .4, .6), .5)), 9.)); h = M('ADD', h, M('MULTIPLY', M('MULTIPLY', rng(ridge, 0, 1, 0, 1, True), rng(al, -.25, -.05, 1, 0, True)), M('MULTIPLY', ds, 2.6*age)))
    K_(bump(h, .85, .018), b.inputs['Normal'])
    red = M('MULTIPLY', rng(al, 2.15, 2.9, 0, 1, True), .42); c = mix_(rng(pal, -.35, .45, 0, 1, True), back, palm); c = mix_(M('MULTIPLY', rng(noise(R, .55, 5, .62), .38, .68, 0, 1, True), .55), c, dark); c = mix_(red, c, '#C4694A'); c = mix_(M('MINIMUM', M('ADD', M('MULTIPLY', fold, .42), M('MULTIPLY', wr, .26)), .6), c, dark); K_(c, b.inputs['Base Color']); K_(rng(noise(R, 3.1, 6, .65), .3, .72, .38, .56), b.inputs['Roughness']); return m
def nailmat(name, hex_='#C98F70', tip='#EAD6C2'):
    """A nail: a pale half moon at its root, the skin shining through, a light free edge, fine lines along it, a clean gloss."""
    m, k = fresh(name, hex_, rough=.26, coat=1., coat_rough=.07, spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; a = N('ShaderNodeAttribute'); a.attribute_name = 'nv'; sp = N('ShaderNodeSeparateXYZ'); K_(a.outputs[1], sp.inputs[0]); u, v, _ = sp.outputs; w = M('ADD', v, M('MULTIPLY', M('MULTIPLY', u, u), .16)); moon = rng(M('ADD', v, M('MULTIPLY', M('MULTIPLY', u, u), .30)), .15, .24, .30, 0, True); free = rng(M('SUBTRACT', v, M('MULTIPLY', M('MULTIPLY', u, u), -.05)), .91, .95, 0, 1, True); side = rng(M('ABSOLUTE', u), .78, 1., 0, .5, True); c = mix_(moon, hex_, tip); c = mix_(side, c, '#9A5F45'); K_(mix_(free, c, tip), b.inputs['Base Color']); K_(bump(M('SINE', M('ADD', M('MULTIPLY', u, 34.), M('MULTIPLY', M('SINE', M('MULTIPLY', u, 9.)), 2.))), .05, .01), b.inputs['Normal']); return m
YOUNG = ('#98694C', '#C8987C', '#734833'); OLD = ('#946244', '#C48D6E', '#6A3F2A')
class Hand:
    """hand = Hand('young', F, pose(f), matrix(f)); side -1: a left hand."""
    NAILS = dict(thumb=(.68, .60, .80), index=(.52, .46, .78), middle=(.54, .48, .80), ring=(.52, .46, .76), pinky=(.42, .38, .62))          # half width, way behind the last joint, way before it
    def __init__(s, name, FR, pose, mat=None, side=1, look=YOUNG, age=0., nail='#BE8A70', long=.07, size=1., only=None):
        s.root = empty(name); s.side = side; sk = flesh('f-skin-'+name, *look, age=age); FR = list(FR); P = [pose(f) for f in FR]; mir = np.array([side, 1, 1.])*size; T = J0; S = [skin_(p)*mir for p in P]; F = F0 if side > 0 else [f[::-1] for f in F0]; o = s.o = mesh_obj('skin', S[0], F, sk, True, s.root); me = o.data
        for n, a in (('rest', V0), ('dig', s.digits()), ('tip', s.tips())): at_ = me.attributes.new(n, 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', a.astype(np.float32).ravel())
        md = o.modifiers.new('s', 'SUBSURF'); md.render_levels = 3; md.levels = 1; moving = len(S) > 1 and max(np.abs(x-S[0]).max() for x in S) > 1e-5
        if moving: shape_anim(o, FR, S)
        nm = nailmat('f-nail-'+name, nail); s.nails = {}; nw = principled('f-nailtip-'+name, '#CFA07E', rough=.36, spec=.5)
        for n, (hw, bk, fw) in s.NAILS.items():
            j = DIG[n][-1]; Vn, Fn, MI = s.nail(j, hw, bk, fw, long); q = np.array(Vn)*mir; ob = mesh_obj('nail', q, Fn if side > 0 else [f[::-1] for f in Fn], [nm, nw], True, s.root); ob.data.polygons.foreach_set('material_index', [0]*len(MI)); nv = ob.data.attributes.new('nv', 'FLOAT_VECTOR', 'POINT'); g_ = [(b_/6-1, a_/14, 0) for a_ in range(15) for b_ in range(13)]*2; nv.data.foreach_set('vector', np.array(g_, np.float32).ravel()); ob.modifiers.new('s', 'SUBSURF').render_levels = 1; Mi = np.diag([side*size, size, size, 1.]); G = [Matrix(Mi @ joints(p)[j] @ np.linalg.inv(Mi)) for p in P]; bake(ob, FR, G); s.nails[n] = ob
        if matrix_ := mat: bake(s.root, FR, [matrix_(f) for f in FR])
    @staticmethod
    def digits():
        """Along the digit: 0 root joint, 1 middle, 2 last, 3 the tip; how much a point looks to the palm side (1) or to the back (-1)."""
        A = np.zeros((len(V0), 3)); own = W0.argmax(1); me = bpy.data.meshes.new('t'); me.from_pydata(V0.tolist(), [], F0); me.update(); Nn = np.array([v.normal[:] for v in me.vertices])
        for n, q in DIG.items():
            q = q[-4:] if n != 'thumb' else (q[0],)+q[1:]; P = [J0[j][:3, 3] for j in q]; idx = np.nonzero(np.isin(own, q if n != 'thumb' else q))[0]
            for i in idx:
                best = None
                for a in range(3):
                    d = P[a+1]-P[a]; L = np.linalg.norm(d); u = (V0[i]-P[a]) @ d/L/L; e = np.linalg.norm(V0[i]-P[a]-d*np.clip(u, 0 if a else -9, 1 if a < 2 else 9))
                    if best is None or e < best[0]: best = (e, a+u, a)
                A[i, 0] = best[1]; A[i, 1] = -Nn[i] @ J0[q[best[2]]][:3, 1]
        w = ~np.isin(own, sum((q if n == 'thumb' else q[1:] for n, q in DIG.items()), ())); A[w, 0] = np.minimum(-.05, (V0[w, 1]-8.6)/6.); A[w, 1] = -Nn[w, 2]; return A
    @staticmethod
    def tips():
        own = W0.argmax(1); A = np.zeros((len(V0), 3))
        for q in DIG.values(): i = np.isin(own, q[-3:]); A[i] = (np.c_[V0[i], np.ones(i.sum())] @ np.linalg.inv(J0[q[-1]]).T)[:, :3]
        return A
    @staticmethod
    def nail(j, hw, bk, fw, long):
        """A plate on the skin of the last joint, in that joint's frame."""
        nu, nv = 13, 15; I = np.linalg.inv(J0[j]); V = np.zeros((nv, nu, 3)); tip = None
        zs = np.linspace(bk, -fw, nv)                                                                        # -z is forward
        for a in range(nv):
            v = a/(nv-1); wv = hw*(1-.10*(1-v)**2-(.18*max(0, (.16-v)/.16)**2)-.13*max(0, (v-.74)/.26)**2)
            for b_ in range(nu):
                u = b_/(nu-1)*2-1; an = u*1.02; x = wv*math.sin(an)/math.sin(1.02); z = zs[a]-.30*hw/.52*abs(u)**2.6*(1-ramp(v, .0, .6)); h = _hit(j, (x*.96, 0, z), (0, 1, 0)); V[a, b_] = (I @ np.r_[h, 1.])[:3] if h is not None else (np.nan,)*3
        ys = V[..., 1]; mid = V[:, nu//2, 1]; good = ~np.isnan(mid); last = np.nonzero(good)[0][-1]
        out = np.zeros_like(V); y0 = V[1, nu//2, 1]; 
        for a in range(nv):
            v = a/(nv-1); src = min(a, last)
            for b_ in range(nu):
                u = b_/(nu-1)*2-1; p = V[a, b_] if not np.isnan(V[a, b_]).any() else np.array([hw*.92*math.sin(u*1.02)/math.sin(1.02), np.nan, zs[a]]); arch = -.42*hw*u*u*1.05; crown = np.nanmax(V[max(0, src-5):src+1, nu//2, 1]); flat = (V[4, nu//2, 1]+(-.10*max(0, v-.35)**1.6))+arch; y = p[1] if not np.isnan(p[1]) else flat; free = smooth(ramp(v, .55, .92)); y = max(y, flat) if free > 0 and v > .5 else y; y = y*(1-free)+max(flat, y if v < .9 else flat)*free; lift = .036*smooth(ramp(v, .02, .14))-.03*(1-smooth(ramp(v, 0, .06)))-.035*smooth(ramp(abs(u), .86, 1.)); out[a, b_] = (p[0], y+lift, zs[a]-.30*hw/.52*abs(u)**2.6*(1-ramp(v, .0, .6))-long*ramp(v, .8, 1)+.34*hw*abs(u)**2.4*ramp(v, .55, 1))
        Vt = [tuple(p) for p in out.reshape(-1, 3)]; n = nu*nv; Vt += [(x, y-.035, z) for x, y, z in Vt]; F, MI = [], []
        for a in range(nv-1):
            for b_ in range(nu-1): i = a*nu+b_; F += [(i, i+1, i+nu+1, i+nu), (n+i, n+i+nu, n+i+nu+1, n+i+1)]; MI += [int(a >= nv-3)]*2
        rim = [b_ for b_ in range(nu)]+[a*nu+nu-1 for a in range(1, nv)]+[(nv-1)*nu+b_ for b_ in range(nu-2, -1, -1)]+[a*nu for a in range(nv-2, 0, -1)]
        for a, b_ in zip(rim, rim[1:]+rim[:1]): F.append((b_, a, n+a, n+b_)); MI.append(1 if a >= (nv-2)*nu else 0)
        return Vt, F, MI
REST = dict(thumb=(0, 5, 10, 12), index=(2, 14, 20, 12), middle=(0, 18, 24, 14), ring=(2, 22, 27, 15), pinky=(4, 24, 28, 15))
def grip(goals, root, pose, keep=(.05, .25), soft=.012, n=80):
    """The whole hand finds its place: wrist and digits move together until the pads lie on the goals {digit: (point, direction the pad looks)}. root: a first guess (Matrix); keep: how unwilling the wrist is to move (a cm) and to turn (a radian). Returns pose, Matrix."""
    P = pads(); R0 = np.array(root); D = list(goals); x0 = np.concatenate([np.zeros(6)]+[np.array(pose.get(d, (0, 10, 20, 12)), float) for d in D]); lo = np.concatenate([np.full(6, -np.inf)]+[np.array(LIM['thumb' if d == 'thumb' else 'finger'], float)[:, 0] for d in D]); hi = np.concatenate([np.full(6, np.inf)]+[np.array(LIM['thumb' if d == 'thumb' else 'finger'], float)[:, 1] for d in D])
    def M(x): return R0 @ rot(2, x[5]) @ rot(1, x[4]) @ rot(0, x[3])+np.array([[0, 0, 0, x[0]], [0, 0, 0, x[1]], [0, 0, 0, x[2]], [0, 0, 0, 0.]])
    def f(x):
        T = M(x); G = joints({**{d: x[6+4*i:10+4*i] for i, d in enumerate(D)}, 'twist': pose.get('twist', 0)}); r = [*(x[:3]*keep[0]), *(x[3:6]*keep[1]), *(soft*(x[6:]-x0[6:]))]
        for i, d in enumerate(D):
            g = T @ G[DIG[d][-1]]; r += [*((g @ P[d])[:3]-np.asarray(goals[d][0], float))*np.array(3.)]
            if len(goals[d]) > 1 and goals[d][1] is not None: v = np.asarray(goals[d][1], float); r += [*((-g[:3, 1]-v/np.linalg.norm(v))*.8)]
            if d != 'thumb': r += [.02*(x[9+4*i]-.62*x[8+4*i])]
        return r
    s = least_squares(f, np.clip(x0, lo+1e-3, hi-1e-3), bounds=(lo, hi), max_nfev=n); x = s.x; return {**pose, **{d: tuple(x[6+4*i:10+4*i]) for i, d in enumerate(D)}}, Matrix(M(x).tolist())
def way(dirn, up=(0, 0, 1), at_=(0, 0, 0)):
    """A wrist at at_, fingers along dirn, the back of the hand towards up."""
    y = Vector(dirn).normalized(); z = Vector(up); z = (z-y*z.dot(y)).normalized(); x = y.cross(z); return Matrix.Translation(at_) @ Matrix((x, y, z)).transposed().to_4x4()
def mirrored(M):
    """The same for a left hand: solve it as a right hand in the mirror x -> -x of the world, then bring the root back. (grip() in the mirrored world, Hand(side=-1).)"""
    S = Matrix.Diagonal((-1, 1, 1, 1)); return S @ M @ S
def sleeve(name, mat, r0=(3.3, 2.7), r1=(4.6, 4.2), n=70, m=64, L=34., y0=-1.2, seed=3, side=1, parent=None, wrinkle=1., hem=.35):
    """A sleeve that runs back from the wrist along -y, in the space of the hand."""
    a = np.linspace(0, 2*math.pi, m, endpoint=False); V = []; g = np.random.default_rng(seed); ph = g.uniform(0, 6, 6)
    prof = [(-.0, -hem*1.6), (-hem*.5, -hem*.9), (0, 0)]                                                          # the hem turns in
    def ringat(y, w, h, k): f_ = wrinkle*k*(.16*np.sin(3*a+.55*y+ph[0])*np.sin(y*.8+ph[1])+.11*np.sin(5*a-.8*y+ph[2])+.09*np.sin(2*a+1.3*y+ph[3])); return [(side*((w+f_[j])*math.cos(a[j])), y+.10*math.sin(2*a[j]+ph[4]), -.25+(h+f_[j])*math.sin(a[j])) for j in range(m)]
    V += ringat(y0-1.2, r0[0]-hem, r0[1]-hem, 0); V += ringat(y0-.05, r0[0]-hem*.7, r0[1]-hem*.7, 0); V += ringat(y0+.05, r0[0]-.12, r0[1]-.12, .2); q = 3
    for i in range(n): u = i/(n-1); y = y0-.12-L*u**1.15; V += ringat(y, mix(r0[0], r1[0], u), mix(r0[1], r1[1], u), min(1, .25+u*6)); q += 1
    F = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(q-1) for j in range(m)]; F = F if side > 0 else [f[::-1] for f in F]; o = mesh_obj(name, V, F, mat, True, parent); o.modifiers.new('s', 'SUBSURF').render_levels = 1; return o
def cotton(name, hex_, low, scale=1., rough=.85, sheen=.3, tint='#FFFFFF'):
    """Woven cloth with a visible twill."""
    m, k = fresh(name, hex_, rough=rough, spec=.2, sheen=sheen, sheen_tint=tint)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); x, y, z = sp.outputs; s = 62.*scale; d = M('SINE', M('MULTIPLY', M('ADD', M('ADD', x, M('MULTIPLY', y, .9)), M('MULTIPLY', z, .8)), s)); e = M('SINE', M('MULTIPLY', M('SUBTRACT', M('ADD', x, M('MULTIPLY', z, .4)), y), s*1.7)); n = noise(P, 9., 4, .65); h = M('ADD', M('ADD', M('MULTIPLY', d, .5), M('MULTIPLY', e, .25)), M('MULTIPLY', n, .5)); K_(bump(h, .5, .014/scale), b.inputs['Normal']); K_(mix_(rng(h, -.3, .8, 0, 1, True), low, hex_), b.inputs['Base Color']); return m
