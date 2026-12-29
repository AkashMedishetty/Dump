"""The wrap-up: one flight through the frozen moments of a year. Rooms from take.py, letters from Blender's own type, drawn by pic.py, type3.py, more.py and new.py. All light is HDR (hdr.py).
python wrap/film.py <rooms.json> <from-to or a,b,c> <height in points> <folder> [looks per picture]        rooms.json stays private: it names the events
Times in rooms.json count 24 to the second (12 are a beat). FPS=60 draws 60 pictures a second: then from, to and the names of the files count those. Files: 10-bit AVIF (HLG, BT.2020), or JPEG for ordinary screens with JPG=1.
A room: "name" (folder of layers.py), "a" (first picture), "stop" (time stands still), "go" (the dive begins), "b" (first picture of the next room); "y" (distance of the words in metres); "words": [[text, size, u, v]] with u, v = where in the picture (0..1); "door": [which word, which hole];
"caption": [[text, size, u, v]]; "swing": [right, up, forward] in shares of the nearest distance; "aim": [u, v].
"exit", the way to the next event: "letter" (through the hole of a letter), "wave" (the wave comes back and brings the next event with it), "right", "left", "up", "down" (the lens turns fast, and the next event is there), "wall" (into the wall of light; "wall": its four corners in the picture)."""
import sys, os, time, json, math, numpy as np, cv2, bpy; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_)]; os.environ.setdefault('NUMBA_CACHE_DIR', '/opt/phe/cache/numba')
from mathutils import Matrix, Vector, Quaternion
from phe3d.core import text, font, reset
from wrap import pic, more, new, hdr, type3
V2 = os.environ.get('WRAP', '/opt/phe/work/wrap')+'/v2/'; WIDE = 1.389; ASP = 9/16.; DOOR = 1.06; FPS = float(os.environ.get('FPS', 24)); STEP = 24/FPS; SHUT = .46 if FPS < 30 else .30; RATE = 60/24.
lin = hdr.lin; BLUE = lin('#1450F0')*1.35; FACE = lin('#1247E6')*1.45                                          # brighter than paper blue can be: it shines
clamp = lambda x: min(1., max(0., x)); smooth = lambda x: (lambda t: t*t*(3-2*t))(clamp(x)); ramp = lambda f, a, b: clamp((f-a)/(b-a))
def picture(p, C={}):
    """A picture file, linear, RGB."""
    if p not in C:
        while C and sum(q.nbytes for q in C.values()) > 480e6: C.pop(next(iter(C)))
        C[p] = hdr.read(p).astype(np.float16)
    return np.float32(C[p])
class Room:
    def __init__(s, name):
        d = np.load(V2+name+'/room.npz'); s.name = name; s.w, s.h = map(int, d['size']); s.f = s.w*WIDE; s.z, s.cuts, s.n = d['z'], [float(c) for c in d['cuts']], int(d['n']); s.L = [s.load(i, d['z%d' % i], int(d['pads'][i])) for i in range(s.n)]
    def P(s, u, v, z): return np.stack([(u-s.w/2)/s.f*z, z, -(v-s.h/2)/s.f*z], -1)
    def at(s, u, v, y): return Vector([float(q) for q in s.P(np.float64(u*s.w), np.float64(v*s.h), np.float64(y))])
    def load(s, i, Z, pad):
        I = cv2.imread('%s%s/L%d.png' % (V2, s.name, i), -1); bw = cv2.imread('%s%s/L%d-bw.png' % (V2, s.name, i), -1); H, W = Z.shape; v, u = np.mgrid[0:H, 0:W].astype(np.float32); T = np.zeros((H, W, 9), np.float32); T[..., :3] = hdr.T16[I[..., 2::-1]]; T[..., :3] = crisp(T[..., :3], .30, 1.3) if BIG > H-2*pad+1 else T[..., :3]; T[..., 3] = I[..., 3]/65535.; T[..., 4] = hdr.T16[bw]; q = cv2.GaussianBlur(Z, (0, 0), 3.*s.w/1080); P = s.P(u-pad, v-pad, q); a, b = np.gradient(P, axis=1), np.gradient(P, axis=0); n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-9; n *= np.sign(-(n*P).sum(-1, keepdims=True)); T[..., 5:8] = n; T[..., 8] = np.linalg.norm(s.P(u-pad, v-pad, Z), axis=-1)
        st = max(2, int(round(s.w/(170. if i < s.n-1 else 130.)))); G = np.float32(s.P(u[::st, ::st]-pad, v[::st, ::st]-pad, Z[::st, ::st])); k = T[::st, ::st, 3].shape; big = cv2.dilate(T[..., 3], np.ones((2*st+1, 2*st+1), np.uint8))[::st, ::st]; keep = np.maximum.reduce([big[:-1, :-1], big[1:, 1:], big[1:, :-1], big[:-1, 1:]]) > .006
        return dict(T=T, P=G.reshape(-1, 3), uv=np.float32(np.stack([u[::st, ::st], v[::st, ::st]], -1)).reshape(-1, 2), n=k[0], k=k[1], keep=keep, Z=Z, pad=pad, far=1e9 if i == s.n-1 else s.cuts[i]*.9)
    def need(s, M, z, m=3.):
        """How much longer the lens has to be, so that nothing beyond the margin is seen from here."""
        o = np.array(M.to_translation()); R = np.array(M.to_3x3()); t = np.linspace(-1, 1, 9); E = np.concatenate([np.stack([t, np.full(9, v)], 1) for v in (-1, 1)]+[np.stack([np.full(9, v), t], 1) for v in (-1, 1)])
        def out(k):
            fx = s.f*z*k; d = np.stack([E[:, 0]*s.w/2/fx, E[:, 1]*s.h/2/fx, -np.ones(len(E))], 1)@R.T; bad = 0
            for q in s.L:
                Z, A, pad = q['Z'], q['T'][..., 3], q['pad']; y = np.full(len(E), float(np.median(Z)))
                for _ in range(10): p = o+d*((y-o[1])/d[:, 1])[:, None]; u = p[:, 0]/p[:, 1]*s.f+s.w/2+pad; v = -p[:, 2]/p[:, 1]*s.f+s.h/2+pad; ui, vi = np.clip(u, 0, Z.shape[1]-1).astype(int), np.clip(v, 0, Z.shape[0]-1).astype(int); y = Z[vi, ui]
                bad |= (((u < m) | (v < m) | (u > Z.shape[1]-1-m) | (v > Z.shape[0]-1-m)) & (A[vi, ui] > .1)).any()
            return bad
        if not out(1.): return 1.
        a, b = 1., 2.4
        for _ in range(8): c = (a+b)/2; a, b = (c, b) if out(c) else (a, c)
        return b
def look_pose(loc, at, roll=0.): q = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll)); return Matrix.LocRotScale(Vector(loc), q, Vector((1, 1, 1)))
def ramp_(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
class Word:
    """A word as triangles: right, away, up; its middle is 0, 0, 0."""
    def __init__(s, t, size, face='AnekLatin-CondensedSemiBold', depth=.045, bevel=.006, align='CENTER'):
        o = text(t, 1., None, (0, 0, 0), (0, 0, 0), face, depth, align, bevel=bevel) if False else s.make(t, face, depth, align, bevel); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.vertices); V = np.zeros(n*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); t3 = np.zeros(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', t3); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); N = np.zeros(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); mk = np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mk); s.holes = s.find(V, me); e.to_mesh_clear(); bpy.data.objects.remove(o)
        turn = lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1); s.V = turn(V[lv[t3]])*size; s.N = np.float32(turn(N[t3])); s.F = np.arange(len(t3), dtype=np.int32).reshape(-1, 3); s.size = size; s.holes = [(Vector((x*size, 0, y*size)), w*size, h*size) for x, y, w, h in s.holes]; s.box = (s.V.min(0), s.V.max(0)); s.n = len(t); s.K = mk; s.Ki = [np.repeat(mk == k, 3) for k in range(s.n)]; s.has = [bool(q.any()) for q in s.Ki]; s.lo, s.hi = [np.float32([f(s.V[q], 0) if q.any() else np.zeros(3) for q in s.Ki]) for f in (np.min, np.max)]; s.c = (s.lo+s.hi)/2
    def make(s, t, face, depth, align, bevel):
        c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = 1.; c.font = font(face); c.align_x = align; c.align_y = 'CENTER'; c.extrude = depth; c.bevel_depth = bevel; c.bevel_resolution = 2; c.resolution_u = 8; [c.materials.append(None) for _ in t]; [setattr(q, 'material_index', i) for i, q in enumerate(c.body_format)]; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); return o
    def find(s, V, me, px=300):
        """The holes in the letters from left to right: middle, width, height."""
        lo = V[:, :2].min(0)-.05; W, H = np.int32((V[:, :2].max(0)-lo+.05)*px)+1; A = np.zeros((H, W), np.uint8)
        for p in me.polygons:
            if abs(p.normal.z) > .9: cv2.fillPoly(A, [np.int32((V[list(p.vertices), :2]-lo)*px)], 1)
        n, L, S, C = cv2.connectedComponentsWithStats(1-A, connectivity=4); return [(lo[0]+(S[k][0]+S[k][2]/2)/px, lo[1]+(S[k][1]+S[k][3]/2)/px, S[k][2]/px, S[k][3]/px) for k in sorted(range(1, n), key=lambda k: S[k][0]) if S[k][0] > 0 and S[k][1] > 0 and S[k][0]+S[k][2] < W and S[k][1]+S[k][3] < H and S[k][4] > 60]
FIRST = lambda n, C={}: C.setdefault(n, min(int(f[:4]) for f in os.listdir(V2+n+'/live')))
def live(n, f): """The clip n, f of its pictures (60 a second) before (minus) or at the moment when it stops."""; return V2+'%s/live/%04d.avif' % (n, max(1000+min(0, int(f)), FIRST(n)))
def sheared(X, d, H, far=30.):
    """The clip with its lines at different moments: the lower a line, the older it is, in soft waves; the nearer time stops, the less."""
    k0 = -min(0., d)*RATE; amp = far*min(1., (-min(0., d)/22.))**1.35; first = 1000-FIRST(X['name']); g = lambda i: picture(live(X['name'], -min(i, first))); N = g(0).shape[0]; w = .5+.5*np.sin(2*np.pi*(np.arange(N)/N*1.15)-.9+.10*d); q = k0*.55+amp*w; lo, hi = int(q.min()), int(q.max())+1; O = np.zeros((N, g(0).shape[1], 3), np.float32); i0 = np.clip(np.floor(q).astype(int), lo, max(lo, hi-1)); a = (q-i0)[:, None, None].astype(np.float32)
    for i in range(lo, hi+1):
        m, n = i0 == i, i0 == i-1; I = g(i) if m.any() or n.any() else None
        if m.any(): O[m] += I[m]*(1-a[m])
        if n.any(): O[n] += I[n]*a[n]
    return area(O, H)
def moment(X, d, H):
    """The clip of a room as the shutter sees it, d pictures before (minus) time stops: it runs, hurries, and slows down."""
    if X.get('pace') == 'wave' and d < -.05: return sheared(X, d, H)
    I = [area(picture(live(X['name'], -q)), H) for q in more.when(X.get('pace', 'ramp'), min(0, d))]; return I[0] if len(I) == 1 else np.mean(I, 0, dtype=np.float32)
SIDE, FLAT = ('left', 'right', 'up', 'down'), ('shatter', 'badge', 'gallery')+new.NEW
def small(sizes=(360, 120, 40), C={}):
    """All small pictures of the year, linear, in three sizes."""
    if sizes not in C: d = V2+'thumbs/'; I = [hdr.read(d+q) for q in sorted(os.listdir(d)) if q.endswith(('.avif', '.jpg'))]; C[sizes] = [np.stack([cv2.resize(q, (w, w*16//9), interpolation=cv2.INTER_AREA if w < q.shape[1] else cv2.INTER_LINEAR) for q in I]) for w in sizes]
    return C[sizes]
class Scene:
    def __init__(s, X, nxt):
        s.X, s.nxt = X, nxt; s.S, s.B, s.go, s.a, s.exit = X['stop'], X['b'], X['go'], X['a'], X.get('exit', 'letter'); s.R = R = Room(X['name']); near, far = [float(np.quantile(R.z, q)) for q in (.03, .97)]; s.y = y = X['y']; s.near = near; r0, r1, T_ = near*.5, far*1.35, X.get('run', 12.); s.wave = lambda f: r0*(r1/r0)**((f-s.S)/T_) if f >= s.S else -5.; s.hit = lambda d, late=0.: s.S+late+T_*math.log(max(d, r0*1.01)/r0)/math.log(r1/r0); k = y/WIDE; s.W = []
        for i, (t, size, u, v) in enumerate(X['words']): L = R.at(u, v, y); how = X.get('enter', 'ride'); s.W.append((Word(t, size*k, **(dict(depth=.085, bevel=.013) if X.get('windows') else {})), L, X.get('late', 1.2)*i, how if isinstance(how, str) else how[i % len(how)]))
        s.C = [(Word(q[0], q[1]*k, 'AnekLatin-CondensedSemiBold' if len(q) > 4 else 'AnekLatin-ExpandedSemiBold', .002, 0., 'LEFT'), R.at(q[2], q[3], X.get('near', y*.99)), X.get('say', 5.)+s.S+2*i) for i, q in enumerate(X.get('caption', ()))]; s.C = [(Word(q[0], q[1]*X.get('near', y*.99)/WIDE, 'AnekLatin-CondensedSemiBold', .002, 0., 'LEFT'), L, on) for q, (_, L, on) in zip(X.get('caption', ()), s.C)]; I = R.L[-1]['T'][..., 4]; pad = R.L[-1]['pad']; s.E = type3.sky(np.repeat(np.float32(I[pad:-pad, pad:-pad, None]), 3, 2)*np.float32([.92, .97, 1.12])); s.mat = X.get('mat', 'lacquer'); s.far = far
        if X.get('on'):                                                                                          # the word in the plane of a wall: its corners in the picture, upper left first; how far it stands off
            s.panel(X['on']); s.plane = (s.m+s.wn*X.get('off', .05), s.wr, s.wu, s.wn)
        if X.get('ring'): q = X['ring']; s.Ring = type3.Ring(q['text'], q['r'], q['size'], lambda c: Word(c, q['size'], 'AnekLatin-CondensedSemiBold', .022, .004)); s.ringat = R.at(q['u'], q['v'], q['y'])
        if s.exit == 'letter': w, L, *_ = s.W[X.get('door', (0, 0))[0]]; c, dw, dh = w.holes[X.get('door', (0, 0))[1]]; s.m = L+c; s.dw, s.dh = dw, dh
        elif s.exit == 'wall': s.panel([q for q in X['wall']])
        else: s.m, s.dh = Vector((0, y, 0)), .3*y
        q0, q1 = near*.42, far*1.35; s.back = (lambda f: q1*(q0/q1)**clamp((f-s.go)/(s.B-.6-s.go)) if f >= s.go else 1e9) if s.exit == 'wave' else (lambda f: 1e9); s.path(); s.exit == 'letter' and s.hang()
        g = np.random.default_rng(1); n = X.get('dust', 750); ya = .7*near+(max(3., far*.8)-.7*near)*g.random(n)**1.4; s.P = np.float32(R.P(g.uniform(-60, R.w+60, n), g.uniform(-60, R.h+60, n), ya)); hue = g.random(n) < .35; s.D = np.float32(np.concatenate([np.where(hue[:, None], BLUE*1.5, .55), ((.0004+.0016*g.random(n)**5)*(.6+ya/3))[:, None]], 1)); s.Df = np.float32(np.linalg.norm(s.P, axis=1))
    def drift(s, t):
        X, n = s.X, s.near; dx, dz, dy = [q*n for q in X.get('swing', (.16, .05, .16))]; A = s.R.at(*X.get('aim', (.5, .45)), X.get('focus', (n+s.y)/2)); k = (1-math.exp(-t/6.))*.50+.024*36*(1-math.exp(-t/36.)); b = .10*math.sin(min(1., t/14.)*math.pi/2); return look_pose((dx*k*1.12, dy*(k*.9+b), dz*k), Vector((0, 10, 0)).lerp(A*(10/A.y), min(1, k*.5)), X.get('roll', 2.5)*k)
    def panel(s, C):
        """The wall of light: the plane through its corners, and in its middle the next clip, upright."""
        R = s.R; g = np.random.default_rng(0); P = np.float32([[u*R.w, v*R.h] for u, v in C]); M = np.zeros((R.h, R.w), np.uint8); cv2.fillConvexPoly(M, np.int32(P), 1); v, u = np.nonzero(M); j = g.integers(0, len(u), 900); u, v = u[j], v[j]; A = np.stack([u-R.w/2, v-R.h/2, np.ones(900)], 1); q = 1/R.z[v, u]; w = np.ones(900, bool)
        for _ in range(4): c, *_ = np.linalg.lstsq(A[w], q[w], rcond=None); e = np.abs(A@c-q); w = e <= np.quantile(e, .75)
        W = [R.at(a, b, 1/(c[0]*(a-.5)*R.w+c[1]*(b-.5)*R.h+c[2])) for a, b in C]; a, b, c_, d = W; m = (a+b+c_+d)/4; r_ = ((b-a)+(c_-d)).normalized(); t = (a-d)+(b-c_); t = (t-r_*t.dot(r_)).normalized(); n = r_.cross(t); n, r_ = (n, r_) if n.y < 0 else (-n, r_); h = ((a-d).length+(b-c_).length)/2*.985; s.Wall = [q-Vector((0, .02, 0)) for q in W]; s.dh, s.m = h, m+n*.03; s.wn, s.wu, s.wr = n, t, r_; w = h*ASP; s.Panel = [s.m-r_*w/2+t*h/2, s.m+r_*w/2+t*h/2, s.m+r_*w/2-t*h/2, s.m-r_*w/2-t*h/2]
    def path(s):
        """While there is something to read, the lens drifts a little beside the place of the phone; from picture go on it turns to the hole of the letter and dives into it, square to the letter."""
        from scipy.ndimage import maximum_filter1d, gaussian_filter1d; m, F, X = s.m, np.arange(s.S-1, s.B+3), s.X; P, Z = [], []; bez = lambda q, k: q[0]*(1-k)**3+q[1]*3*k*(1-k)**2+q[2]*3*k*k*(1-k)+q[3]*k**3; end = look_pose(m, m+Vector((0, 1, 0))); face = Vector((0, -1, 0))
        if s.exit in SIDE+FLAT+('wave',): return s.turn(F)
        if s.exit == 'wall': D = s.dh*WIDE*ASP; face = s.wn; end = Matrix.LocRotScale(m+face*D, Matrix((s.wr, s.wu, s.wn)).transposed().to_quaternion(), Vector((1, 1, 1))); wall = m; m = m+face*D
        for f in F:
            t = max(0., f-s.S); D = s.drift(t); p0 = D.to_translation(); L = (m-p0).length; hit = 1+.075*math.exp(-t/2.4)*min(1., t/.8); u = clamp((f-s.go)/(s.B-.7-s.go)); k = u**X.get('power', 2.5); w = smooth(u/.62); p = bez((p0, p0.lerp(m, .33), m+face*.42*L, m), k); T = m-face*(.30*L+.02); q0 = D.to_quaternion(); q1 = look_pose(p, T, X.get('twist', 0.)*math.sin(math.pi*u)).to_quaternion() if (T-p).length > 1e-4 else end.to_quaternion(); q1 = -q1 if q0.dot(q1) < 0 else q1; M = Matrix.LocRotScale(p, q0.slerp(q1, w), Vector((1, 1, 1))); z = (1+.05*(1-math.exp(-t/6.)))*hit*(1-w)+w; P.append(M); Z.append(max(z, s.R.need(M, z)*z) if (m-p).length > .25*m.length and not (s.exit == 'wall' and w > .7) else z)
            if s.exit == 'wall' and u >= 1: P[-1], Z[-1] = end, 1.
        Z = np.array(Z); hold = gaussian_filter1d(maximum_filter1d(Z, 5), 2.); q = ramp_(F, s.S, s.S+7); hold = hold*q+1-q; u = ramp_(F, s.B-6, s.B-1); s.F, s.M, s.Zm = F, P, hold*(1-u)+Z*u
    def turn(s, F):
        """The lens stays; at the end it turns fast to the side, where the next clip already stands (or the wave comes back to it)."""
        from scipy.ndimage import maximum_filter1d, gaussian_filter1d; X, P, Z = s.X, [], []; an = dict(right=(-54.4, 0), left=(54.4, 0), up=(0, 76.6), down=(0, -76.6)).get(s.exit, (0, 0)); e = lambda u: 4*u**3 if u < .5 else 1-4*(1-u)**3; p1 = s.drift(s.B-s.S).to_translation(); d = Vector((-math.sin(math.radians(an[0]))*math.cos(math.radians(an[1])), math.cos(math.radians(an[0]))*math.cos(math.radians(an[1])), math.sin(math.radians(an[1])))); E = Matrix.LocRotScale(p1, d.to_track_quat('-Z', 'Y'), Vector((1, 1, 1))); s.End = E; y = s.near*.8; h = y/(WIDE*ASP)/2; s.Panel = [E @ Vector((x*h*ASP, z*h, -y)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        for f in F:
            t = max(0., f-s.S); D = s.drift(t); u = clamp((f-s.go)/(s.B-.7-s.go)); k = e(u) if s.exit in SIDE else 0.; q0, q1 = D.to_quaternion(), E.to_quaternion(); q1 = -q1 if q0.dot(q1) < 0 else q1; M = Matrix.LocRotScale(D.to_translation().lerp(p1, k), q0.slerp(q1, k), Vector((1, 1, 1))); z = (1+.05*(1-math.exp(-t/6.)))*(1+.075*math.exp(-t/2.4)*min(1., t/.8)); P.append(M); Z.append(max(z, s.R.need(M, z)*z) if k < .02 else z)
        Z = np.array(Z); hold = gaussian_filter1d(maximum_filter1d(Z, 5), 2.); q = ramp_(F, s.S, s.S+7); hold = hold*q+1-q; u = ramp_(F, s.go, s.B-1) if s.exit in SIDE else 0.; s.F, s.M, s.Zm = F, P, hold*(1-u)+u
    def lens(s, f):
        """Pose and length of the lens at any moment."""
        x = min(max(f-s.F[0], 0.), len(s.F)-1.001); i = int(x); k = x-i; a, b = s.M[i], s.M[i+1]; q0, q1 = a.to_quaternion(), b.to_quaternion(); q1 = -q1 if q0.dot(q1) < 0 else q1; return Matrix.LocRotScale(a.to_translation().lerp(b.to_translation(), k), q0.slerp(q1, k), Vector((1, 1, 1))), float(s.Zm[i]*(1-k)+s.Zm[i+1]*k)
    def hang(s):
        """The next clip behind the hole: as large as the hole, and as large as the whole picture when the lens is there."""
        H, f1 = [], None
        for f in s.F: M, z = s.lens(f); q = M.inverted() @ s.m; D = max(-q.z, .02); hc = s.dh/D*z*WIDE*ASP*1.12; f1 = f if f1 is None and hc >= 1.02 else f1; hs = hc if f1 is None else 1.02+(DOOR-1.02)*smooth(ramp(f, f1, f1+7)); c = Vector((q.x/D, q.y/D))*smooth((D-.25)/1.1) if D > .05 else Vector((0, 0)); H.append((c.x, c.y, D+.34*min(1, s.dh*1.4)+.02, hs/(z*WIDE*ASP)))
        s.Hang = np.array(H)
    def picture(s, f, H, K=12, only=None):
        W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); X, R = s.X, s.R; J = lambda i, b: sum(((i//b**q) % b)/b**(q+1) for q in range(8)); fx0 = W*WIDE; cx, cy = W/2-.5, H/2-.5
        if f < s.S:                                                                          # the clip itself, a little too large at first and calm when time stops
            z = 1. if X.get('in') == 'flat' else 1+(DOOR-1)*(1-smooth((f-s.a)/(s.S-s.a-2.))) if s.a else 1.+.03*smooth((f-s.a)/(s.S-s.a)); I = moment(X, f-s.S, H); hz = H*z/2; wz = hz*ASP; Q = np.float32([[cx-wz, cy-hz, 1], [cx+wz, cy-hz, 1], [cx+wz, cy+hz, 1], [cx-wz, cy+hz, 1]]); pic.quad(Q, F, I, 1., 1., 0.); return F
        if s.exit in FLAT and f >= s.go: return s.flat(f, H, K) if H < 2200 or not .08 < (f-s.go)/(s.B-s.go) < .93 else half(lambda h, k: s.flat(f, h, k), H, 12)
        B = np.zeros((H, W, 7), np.float32); nx = s.nxt; I = moment(nx, f-nx['stop'], H) if 'stop' in nx else s.ahead(H); A = F; T_ = s.panes(f) if X.get('windows') else None; d = [s.lens(f+q) for q in (-SHUT/2, SHUT/2)]; v = max((np.array(a)-np.array(b)).__abs__().max() for a, b in [[s.spot(M, z) for M, z in d]])*H; new_ = f-s.S; K1 = int(np.clip(v/(H/1920*2.6), max(K, 11 if H > 2200 else 8) if X.get('ring') or new_ < more.LAND+6+.42*max([w.n+q for w, _, q, _ in s.W] or [0]) else K, 64))
        if H > 2200 and K1 > 15: return half(lambda h, k: s.picture(f, h, k), H, 6)
        for i in range(K1):
            tf = f+((i+.5)/K1-.5)*SHUT; tf = max(tf, s.S); M, z = s.lens(tf); R3 = np.float32(M.to_3x3()); o = np.float32(M.to_translation()); fx = fx0*z; jx, jy = J(i+1, 2)-.5, J(i+1, 3)-.5; G = np.zeros_like(F); wv = s.wave(tf); t = tf-s.S; n = s.near; Kq = X.get('key', (-1.1, 1.0, 1.)); lamps = np.float32([[Kq[0]*n*(1.15-.024*t), -.1*n, Kq[1]*n, Kq[2]*1.15*n*n], [.9*n, .2*n, .5*n, .22*n*n]]); draw = []
            for q in R.L: draw.append((q['far'], 'layer', q))
            glow = []; lay = sorted(q['far'] for q in R.L); ti = tf-s.S
            def add(parts, mat, base, size, wj=None, L=None):
                """Pieces of letters, cut where a layer of the room lies between them."""
                for q in parts:
                    V, N, F3, fade, zz = q[:5]; yy = q[5] if len(q) > 5 else (-1e9, 1e9)
                    if not len(F3) or fade <= .003: continue
                    a_, b_ = max(float(V[:, 1].min()), yy[0]), min(float(V[:, 1].max()), yy[1]); lo = -1e9
                    for hi in lay:
                        if a_ < hi and b_ >= lo and b_ > a_-1e-6: draw.append((min(max((max(a_, lo)+min(b_, hi))/2, lo+1e-4), hi-1e-4), 'word', (V, N, F3, max(lo, yy[0]), min(hi, yy[1]), zz, mat, base, size, fade, wj, L)))
                        lo = hi
            for j, (w, L, late, how) in enumerate(s.W):
                bx = w.box[1]-w.box[0]; pw = X.get('glow', .42)*bx[0]*bx[2]/2; t_ = ti-late; L_ = np.float32(L); k, on = s.ride(tf, L, late); P = []; gone = s.back(tf) < L.length                       # the wave that comes back takes the word with it
                if gone: P = [(w.V+np.float32(L*k), type3.ready(w), w.F, 1., type3.NOZ)] if on else []
                elif how == 'beam': P = type3.beam(w, L_, t_, s.far*1.05)
                elif how == 'slice': P = type3.slices(w, L_, t_)
                elif how == 'echo': P = type3.echo(w, L_, t_, k) if on else []
                elif how == 'steps': P = type3.steps(w, *[R.at(*q) for q in X['steps']], t_)
                elif how == 'on': P = type3.on(w, *s.plane, t_, way=X.get('way', 1))
                elif how == 'floor': P = type3.floor(w, L_[0], L_[1], L_[2], t_, X.get('long', 2.2))
                elif how == 'ride' or t_ > more.LAND+.42*w.n+7: P = [(w.V+np.float32(L*k), type3.ready(w), w.F, 1., type3.NOZ)] if on else []
                elif t_ > 0: V, N, o_ = more.enter(how, w, s.y, t_, j); P = [(V+L_, N*np.float32(1+np.clip((-w.N[:, 1:2]-.80)/.17, 0, 1)), w.F[np.isin(w.K, np.flatnonzero(o_ & np.array(w.has)))], 1., type3.NOZ)]
                if X.get('turn') and X['turn']['word'] == j and ti > X['turn']['at'] and P:        # one letter turns round and is another one
                    q = X['turn']; s.new = getattr(s, 'new', None) or Word(q['to'], w.size, depth=.085, bevel=.013); an = math.pi*new.inout((ti-q['at'])/9.); w = s.new if an > math.pi/2 else w; k_ = q['letter']; V, N = w.V.copy(), type3.ready(w).copy(); m = w.Ki[k_]; c_ = w.c[k_]; an = an-math.pi if an > math.pi/2 else an; co, si = math.cos(an), math.sin(an); R_ = np.float32([[co, -si, 0], [si, co, 0], [0, 0, 1]]); V[m] = (V[m]-c_)@R_.T+c_; N[m] = N[m]@R_.T; P = [(V+L_, N, w.F, 1., type3.NOZ)]
                add(P, s.mat, FACE, w.size, j, L)
                if P: q = P[-1][0]; c_ = (q.min(0)+q.max(0))/2 if how != 'beam' else L_; e_ = smooth(t_/6.) if how != 'ride' else (1. if k > .97 else k*k); glow += [[c_[0]+q*bx[0], c_[1]-.05, c_[2], pw*e_] for q in (-.25, .25)]
            if X.get('ring'): q = X['ring']; add(s.Ring.at(s.ringat, ti-q.get('late', 0.), q.get('turn', .052), q.get('tilt', .16), q.get('front', 13.)), q.get('mat', s.mat), FACE, q['size']); glow += [[s.ringat.x+a_*q['r'], s.ringat.y-.5*q['r'], s.ringat.z, X.get('glow', .42)*q['r']*q['size']*smooth(ti/8.)] for a_ in (-.6, .6)]
            glow = np.float32(glow).reshape(-1, 4)
            for w, L, on in s.C:                                                             # the small line: white on a blue plate that opens from the left
                if tf >= on and s.back(tf) > L.length:
                    q = type3.out5((tf-on)/7.); a_, b_ = w.box; p_ = .30*w.size; x0, x1, z0, z1 = a_[0]-p_, a_[0]-p_+(b_[0]-a_[0]+2*p_)*q, -.36*w.size-p_*.45, .36*w.size+p_*.45; V = np.float32([[x0, .004, z0], [x1, .004, z0], [x1, .004, z1], [x0, .004, z1]])+np.float32(L); add([(V, np.float32([[0, -2, 0]]*4), np.int32([[0, 1, 2], [0, 2, 3]]), 1., type3.NOZ)], 'plain', FACE, w.size)
                    add([(w.V+np.float32(L)+np.float32([-.5*w.size*(1-q), -.004, 0]), type3.ready(w), w.F, smooth((tf-on-1.5)/4.), type3.NOZ)], 'plain', np.float32([1., 1., 1.])*1.1, w.size)
            s.exit == 'letter' and tf > (s.hit(s.y)-1 if s.W[X.get('door', (0, 0))[0]][3] == 'ride' else s.S+more.LAND+.9) and draw.append((s.y*1.04, 'door', None)); s.exit == 'wall' and tf > s.on() and draw.append((9e8, 'wall', None)); s.exit in SIDE and f >= s.go and draw.append((9e8, 'plate', None))
            draw += [(s.y*1.05, 'dust', (s.y, 1e9)), (.0, 'dust', (0., s.y))]
            for _, what, q in sorted(draw, key=lambda d: -d[0]):
                if what == 'layer': Q = np.zeros_like(q['P']); pic.project(q['P'], R3, o, fx, cx+jx, cy+jy, Q); pic.grid(Q, q['uv'], q['n'], q['k'], q['keep'], B, W, H); pic.place(B, None, R3, o, fx, cx+jx, cy+jy); pic.layer(B, q['T'], G, o, wv, X.get('own', .42)*(1-.55*smooth((t-X['windows'])/18.) if X.get('windows') else 1.), X.get('relit', 1.), X.get('rim', .13) if q['far'] < 1e8 else 0., X.get('lines', 1.), .10, BLUE, lamps, 1., s.back(tf), I if s.exit == 'wave' else ONE, glow, KEEP(X, q, R))
                elif what in ('wall', 'plate'):
                    if what == 'wall': C = np.float32([list(q_) for q_ in s.Wall]); Q = np.zeros_like(C); pic.project(C, R3, o, fx, cx+jx, cy+jy, Q); pic.quad(Q, G, np.ones((4, 4, 3), np.float32)*BLUE*.55, 1., min(1., (tf-s.on())/3.), 0.)
                    C = np.float32([list(q_) for q_ in s.Panel]); Q = np.zeros_like(C); pic.project(C, R3, o, fx, cx+jx, cy+jy, Q); pic.quad(Q, G, I, 1., 1. if what == 'plate' else min(1., (tf-s.on())/3.), 0.)
                elif what == 'word':
                    V, N, F3, ylo, yhi, zz, mat, base, size, fade, wj, L = q; Q = np.zeros_like(V); pic.project(V, R3, o, fx, cx+jx, cy+jy, Q); type3.solid(Q, np.concatenate([N, V], 1), F3, B, W, H, ylo, yhi, zz[0], zz[1])
                    if T_ is not None and wj is not None: w = s.W[wj][0]; b0 = sum(s.W[q_][0].n for q_ in range(wj)); more.windows(B, G, o, T_[b0:b0+w.n], w.lo[:, [0, 2]], w.hi[:, [0, 2]], w.n, L.x, L.z, np.float32([smooth((t-X['windows']-X.get('step', 2.4)*(b0+q_))/3.5) for q_ in range(w.n)]), FACE, lamps, 1.); continue
                    type3.paint(B, G, G.copy() if mat == 'clear' else ONE, s.E, R3, o, base, type3.KIND[mat], size, fx, lamps, fade, -1.25+.062*max(0., t-3.))
                elif what == 'door':
                    x = min(max(tf-s.F[0], 0), len(s.F)-1.001); j = int(x); a, b, dz, h = s.Hang[j]*(1-x+j)+s.Hang[j+1]*(x-j); h = h*dz/2; w_ = h*ASP; C = np.float32([[a*dz-w_, b*dz+h, -dz], [a*dz+w_, b*dz+h, -dz], [a*dz+w_, b*dz-h, -dz], [a*dz-w_, b*dz-h, -dz]])@R3.T+o; Q = np.zeros_like(C); pic.project(C, R3, o, fx, cx+jx, cy+jy, Q); pic.quad(Q, G, I, 1., 1., 0.)
                else: M2, z2 = s.lens(max(s.S, tf+SHUT/K1)); pic.specks(s.P, s.D, s.Df, R3, o, fx, np.float32(M2.to_3x3()), np.float32(M2.to_translation()), fx0*z2, cx+jx, cy+jy, wv, G, *q)
            A = A+G/K1
        return A
    def on(s): return max(s.hit(s.m.length), s.go-s.X.get('early', 5.))
    def still(s, H, K):
        """The frozen picture as it is when the way out begins."""
        if getattr(s, 'last', (0,))[0] != H: s.last = (H, s.picture(s.go-.01, H, K))
        return s.last[1]
    def flat(s, f, H, K):
        """Three ways out in which the frozen picture becomes a thing: glass, a badge, one of many on a wall."""
        X, nx, t, L = s.X, s.nxt, f-s.go, s.B-s.go; A = s.still(H, K); I = moment(nx, f-nx['stop'], H) if 'stop' in nx else s.ahead(H)
        if s.exit == 'shatter': s.pane = getattr(s, 'pane', None) or more.Shards(X.get('hit', (.5, .42))); return more.shatter(t, L, H, K, A, I, s.pane, BLUE)
        if s.exit == 'badge': s.pair = getattr(s, 'pair', None) or more.Badge([q.get('label', '2026') for q in (X, nx)], H, hdr.S8); return more.badge(t, L, H, K, A, I, s.pair, BLUE)
        if s.exit in new.NEW: return new.draw(s.exit, t, L, H, K, A, I, X, BLUE, small()[0] if s.exit == 'drum' else None, SHUT)
        return more.gallery(t, L, H, K, A, I, small(), X.get('to', (2, 1)))
    def panes(s, f, w=360):
        """For every letter of the room another clip of the year, alive: forward and back again, so that it never jumps."""
        n = sum(q[0].n for q in s.W); C = s.X.get('clips') or s.X['all']; T = np.zeros((n, w*16//9, w, 3), np.float32)
        for k in range(n): c = C[k % len(C)]; m = 1000-FIRST(c); q = ((f-s.S)*RATE*.8+27*k) % (2*m); T[k] = cv2.resize(picture(live(c, -(q if q < m else 2*m-q))), (w, w*16//9), interpolation=cv2.INTER_AREA)
        return T
    def ahead(s, H):
        """The first picture of what comes next, if it is not a clip: the tunnel, or the dark of the end."""
        if s.nxt.get('kind') != 'tunnel': return s.night(H)
        if not hasattr(s, 'way_'): from wrap.tunnel import Tunnel; s.way_ = Tunnel(s.nxt, {}).picture(s.nxt['a'], H, 4)
        return s.way_
    def night(s, H):
        """What is behind the last letter: the dark with the small pictures in it, as it is at the first moment of the end."""
        if not hasattr(s, 'dark'): from wrap.end import Swarm; s.dark = Swarm(s.nxt).picture(s.nxt['a'], H, 4)
        return s.dark
    def spot(s, M, z):
        """Where the hole and a point in the middle of the room are in the picture, in heights: how fast everything moves."""
        o = []
        for p in (s.m, s.m+Vector((s.dh*1.5, 0, s.dh*1.5)), Vector((0, s.near*1.6, 0))): q = M.inverted() @ p; d = max(-q.z, .05); o += [q.x/d*z*WIDE*ASP, q.y/d*z*WIDE*ASP]
        return np.array([max(-4., min(4., q)) for q in o])
    def ride(s, f, L, late):
        """The word rides into the room on the wave, stops at its place with a small swing. Share of the way, visible or not."""
        if f < s.S+late: return 1., False
        y1 = L.length; hit = s.hit(y1, late); b = s.back(f)/y1
        if b < 1.: return max(b, .05), b > .10
        k = min(1., max(.12, s.wave(f-late)/y1)); t = f-hit; return (1.+.035*math.exp(-t/2.6)*math.sin(t*1.05) if t > 0 else k), True
ONE = np.zeros((1, 1, 3), np.float32); BIG = 0                                                 # height of the film, set by main
KEEP = lambda X, q, R: (lambda k: k[min(next(i for i, r in enumerate(R.L) if r is q), len(k)-1)])(X.get('keep', [.92, .06]))        # the people stay in colour, the room behind them does not
def crisp(I, k=.45, r=1.1):
    """What the enlargement takes away in sharpness, given back; light, never below nothing."""
    return np.maximum(I+k*(I-cv2.GaussianBlur(I, (0, 0), r)), 0)
def area(I, H, C={}):
    """Not much larger than needed, so that a small picture of it stays calm; not smaller either: enlarged well once instead of badly many times."""
    k = (id(I), H)
    if k not in C: C.clear() if len(C) > (2 if H > 2200 else 24) else None; h = I.shape[0]; w = int(round(H*ASP)); C[k] = (I, cv2.resize(I, (w, H), interpolation=cv2.INTER_AREA) if h > H*1.05 else crisp(cv2.resize(I, (w, H), interpolation=cv2.INTER_CUBIC), .26, 1.2*H/h) if h < H*.95 else I)
    return C[k][1]
def half(draw, H, K):
    """A fast picture in 4K: drawn in half the size with K looks, then enlarged."""
    A = draw(H//2, K); return np.maximum(crisp(cv2.resize(A, (int(round(H*ASP)), H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
def finish(A, f, frozen=1., split=0.):
    """The last touch, still in light: the colours part a little towards the rim when something strikes (split), a little glow round what shines, fine grain."""
    H, W = A.shape[:2]; s = H/1920.
    if split > 2e-4: part = lambda c, z: cv2.warpAffine(c, np.float32([[z, 0, (W-1)/2*(1-z)], [0, z, (H-1)/2*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); A = np.dstack([part(A[..., 0], 1+split), A[..., 1], part(A[..., 2], 1-split*.8)])
    g = np.minimum(np.maximum(A-1.02, 0), 2.6); b = sum(k*cv2.GaussianBlur(cv2.resize(g, (W//4, H//4), interpolation=cv2.INTER_AREA), (0, 0), max(.6, r*s/4)) for r, k in ((8, .16), (30, .11), (90, .07))); A = A+cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)*(.35+.65*frozen)
    r = np.random.default_rng(1000+int(f*10)); n = cv2.GaussianBlur(np.float32(r.normal(size=(H, W))), (0, 0), .6)*.020; Y = np.maximum(A@hdr.LUMA, 0); return np.float32(np.maximum(A*(1+n*(1-.55*np.clip(Y, 0, 1)))[..., None]+n[..., None]*.0025, 0))
EXT = 'jpg' if os.environ.get('JPG') else 'avif'
def SPLIT(R, f):
    """How far the colours part: at every stop, and while the lens is on its way to the next event."""
    o = 0.
    for x in R:
        if 'stop' not in x: continue
        t = f-x['stop']; o = max(o, .0075*math.exp(-t/2.2)*min(1., t/.6) if t > 0 else 0.); u = (f-x['go'])/max(1e-6, x['b']-x['go']); o = max(o, .0042*math.sin(math.pi*u)**2 if 0 < u < 1 else 0.)
    return o
def main(rooms, F, H, out, K=12):
    global BIG; BIG = H
    from wrap.end import Swarm; from wrap.tunnel import Tunnel; ROOMS = json.load(open(rooms))+[{}]; names = list(dict.fromkeys(x['name'] for x in ROOMS if 'stop' in x)); [x.update(all=names) for x in ROOMS if 'stop' in x]; os.makedirs(out, exist_ok=True); F = [f for f in F if not os.path.exists('%s/%04d.%s' % (out, f, EXT))]
    for i, X in enumerate(ROOMS[:-1]):
        q = [f for f in F if X['a'] <= f*STEP+1e-6 < X['b']]
        if not q: continue
        reset(); t = time.time(); X['in'] = 'door' if i == 0 or ROOMS[i-1].get('exit', 'letter') == 'letter' else 'flat'; kind = X.get('kind'); S = Swarm(X) if kind == 'end' else Tunnel(X, ROOMS[i+1]) if kind == 'tunnel' else Scene(X, ROOMS[i+1]); fast = lambda f: H > 2200 and (kind == 'tunnel' or kind == 'end' and 21 < f-X['a'] < 52); t1 = time.time()
        for n in q: f = n*STEP; I = finish(half(lambda h, k: S.picture(f, h, k), H, 13) if fast(f) else S.picture(f, H, K), f, 1. if f >= X.get('stop', 0) else 0., SPLIT(ROOMS, f)); p = '%s/.%04d-%d.%s' % (out, n, os.getpid(), EXT); cv2.imwrite(p, hdr.see(I), [1, 94]) if EXT == 'jpg' else hdr.write(p, I, int(os.environ.get('Q', 90)), 8); os.rename(p, '%s/%04d.%s' % (out, n, EXT))
        print(X.get('name', 'the end'), 'ready in %.1f s, a picture %.2f s' % (t1-t, (time.time()-t1)/len(q)), flush=True)
if __name__ == '__main__': a = sys.argv; main(a[1], list(range(*map(int, a[2].split('-')))) if '-' in a[2] else [int(x) for x in a[2].split(',')], int(a[3]), a[4], int(a[5]) if len(a) > 5 else 12)
