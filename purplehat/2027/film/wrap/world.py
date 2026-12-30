"""The wrap-up as one flight through living splat clouds. A film is a list of shots (JSON, private); every shot is a cloud of cloud.py or a running clip; between two shots one cloud becomes the other (bend.py).
FPS=60 python wrap/world.py <film.json> <from-to or a,b,c> <height> <folder>        numbers and names of files count pictures of FPS; times in the film count 24 a second (12 are a beat)
A shot: "name"; "a" (it ends where the next begins); "in": [kind of the way in, its length]; "D": distance of what the lens turns round, "piv": where it is in the picture; "th", "ph", "k", "z", "roll": [from, to] degrees to the side, degrees up, nearness, zoom, degrees of roll;
"slow": pictures of the clip that pass while time crawls; "live": so long the clip runs at its own speed before time stops; "frost": how much the room behind the people darkens; "words": [[text, size, u, v]], "y", "enter", "say", "mat", "cap": [text, size, u, v]; "cut": [[from, to, step]] other pictures inside the people."""
import os, sys, json, math, time, glob, pickle, hashlib, numpy as np, cv2; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_)]; os.environ.setdefault('NUMBA_CACHE_DIR', '/opt/phe/cache/numba')
from wrap import hdr, pic, splat as S, bend as B, type3, more
V = os.environ.get('WRAP', '/opt/phe/work/wrap'); V2, V3 = V+'/v2/', V+'/v3/'; WIDE, ASP = 1.389, 9/16.; F0 = 1080*WIDE; FPS = float(os.environ.get('FPS', 24)); STEP = 24/FPS; SHUT = .46 if FPS < 30 else .30
lin = hdr.lin; BLUE, FACE = lin('#1450F0')*1.35, lin('#1247E6')*1.45; TTF = '/opt/phe/ttf/AnekLatin-%s.ttf'; NAVY = lin('#0A1A55'); CRAWL = 15.                 # while time crawls, nothing moves farther than so many points of 1080
clamp = lambda x: min(1., max(0., x)); st = lambda x: (lambda t: t*t*(3-2*t))(clamp(x)); q5 = lambda x: (lambda u: u*u*u*(u*(6*u-15)+10))(clamp(x)); mixf = lambda a, b, k: a*(1-k)+b*k
KIND = dict(marble=1, globe=2, roll=3, tube=4, galaxy=5, warp=6, burst=7, letters=8); SOLID = ('marble', 'globe', 'roll', 'tube')
def ground(H, C={}):
    """The space round the rooms: deep blue, a little lighter in the middle."""
    if H not in C: C.clear(); W = int(round(H*ASP)); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x/W-.5)*.9, y/H-.48); C[H] = np.float32(NAVY*(.22+.62*np.exp(-(r/.34)**2))[..., None])
    return C[H]
def side(X, Z, ax):
    """The step from point to point along ax, towards the side where the distance changes less: a splat never spans a gap."""
    a = np.diff(X, axis=ax); z = np.abs(np.diff(np.log(Z), axis=ax)); pad = lambda q, w_: np.concatenate([q, q.take([-1], ax)] if w_ else [q.take([0], ax), q], ax); f, b, zf, zb = pad(a, 1), pad(a, 0), pad(z, 1), pad(z, 0); both = (np.maximum(zf, zb) < .02)[..., None]; return np.where(both, (f+b)*.5, np.where((zf <= zb)[..., None], f, b)).astype(np.float32)
class Cloud:
    """The splats of a room. dec: every dec-th point in both directions."""
    def __init__(s, name, dec=1):
        O = V3+name+'/'; d = np.load(O+'room.npz'); n = int(d['n']); pads = [int(q) for q in d['pads']]; s.name, s.dec, s.n = name, dec, n; s.F = np.float32(d['F'])/32.; q = np.linalg.norm(s.F, axis=-1, keepdims=True)/CRAWL; s.F *= np.tanh(q)/np.maximum(q, 1e-6); s.still = np.float32(d['still']); s.T = len(s.F); who = np.float32(cv2.imread(O+'who.png', 0)); o = {q: [] for q in ('P', 'U', 'V', 'C', 'A', 'L', 'u', 'v', 'W', 'E')}
        for i in range(n):
            q = pads[i]; c = hdr.T10[np.minimum(cv2.imread(O+'c%d.avif' % i, -1)[..., ::-1], 1023)]; a = np.float32(cv2.imread(O+'a%d.png' % i, 0))/255.; Z = np.exp(np.float32(cv2.imread(O+'z%d.png' % i, -1))/65535.*7.2-2.4); hid = cv2.imread(O+'h%d.png' % i, 0) > 0
            if dec > 1: sz = (a.shape[1]//dec, a.shape[0]//dec); a2 = cv2.resize(a, sz, interpolation=cv2.INTER_AREA); c = cv2.resize(c*a[..., None], sz, interpolation=cv2.INTER_AREA)/np.maximum(a2, 1e-3)[..., None]; a = a2; Z = cv2.resize(Z, sz, interpolation=cv2.INTER_NEAREST); hid = cv2.resize(np.uint8(hid), sz, interpolation=cv2.INTER_NEAREST) > 0
            hh, ww = Z.shape; v, u = np.mgrid[0:hh, 0:ww].astype(np.float32); u = (u+.5)*dec-.5-q; v = (v+.5)*dec-.5-q; X = np.float32(np.stack([(u-539.5)/F0*Z, Z, -(v-959.5)/F0*Z], -1)); g = [side(X, Z, 1), side(X, Z, 0)]; base = Z/F0*dec; stp = np.zeros_like(Z)
            for e in g: l = np.linalg.norm(e, axis=-1); stp = np.maximum(stp, l/base); e *= np.minimum(1., 16.*base/np.maximum(l, 1e-9))[..., None]
            a = np.where(a > .965, 1., a); a = np.where((stp > 9) & (a < .9), 0., a); E = np.maximum.reduce([-u, u-1079, -v, v-1919, np.zeros_like(u)])/q; w_ = cv2.remap(who, np.clip(u, 0, 1079), np.clip(v, 0, 1919), cv2.INTER_LINEAR) if i == 0 else np.zeros_like(u); yy, xx = np.mgrid[0:hh, 0:ww]
            more = []
            if True:                                                                   # where something near stands before something far of the same layer (feet on a floor), the far one goes on a little behind it
                r_ = int((26 if i < n-1 else 70)/dec); lz = np.log(Z); in_ = a > .5; hi = np.where(in_, lz, -9.).astype(np.float32); e3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
                for _ in range(max(2, r_//2)): hi = np.where(in_, cv2.dilate(hi, e3), -9.).astype(np.float32)                 # only over the layer itself, not across a gap
                far = np.float32((a > .5) & (lz > hi-.07)); far = cv2.erode(far, np.ones((11//dec+1,)*2, np.uint8));                 # not the last points before the edge: they carry the colour of the near thing
                hole = cv2.dilate(np.uint8((a > .3) & (hi-lz > .10)), np.ones((3, 3), np.uint8)) > 0
                if hole.any():
                    J = np.zeros_like(c); w0 = np.zeros_like(a)
                    for sg_ in (r_*.16, r_*.4, r_): g_ = cv2.GaussianBlur(far, (0, 0), sg_); k_ = np.clip(g_*6, 0, 1)*(1-w0); J += cv2.GaussianBlur(c*far[..., None], (0, 0), sg_)/np.maximum(g_, 1e-4)[..., None]*k_[..., None]; w0 += k_
                    J /= np.maximum(w0, 1e-3)[..., None]; hh_, ww_ = Z.shape; ok = hole & (w0 > .4) & (np.mgrid[0:hh_, 0:ww_].sum(0) % 2 == 0); z_ = np.exp(hi); X_ = np.float32(np.stack([(u-539.5)/F0*z_, z_, -(v-959.5)/F0*z_], -1)); b_ = (z_/F0*dec*1.45*.62)[ok]; N = int(ok.sum()); more = [X_[ok], np.stack([b_, 0*b_, 0*b_], 1).astype(np.float32), np.stack([0*b_, 0*b_, -b_], 1).astype(np.float32), J[ok], np.ones(N, np.float32), np.full(N, i*2+1, np.uint8), np.float32(u[ok]), np.float32(v[ok]), np.zeros(N, np.uint8), np.float32(E[ok])]
                    [o[q].append(m_) for q, m_ in zip(('P', 'U', 'V', 'C', 'A', 'L', 'u', 'v', 'W', 'E'), more)]
            for sel, m in ((~hid & (a > .02), 1.), ((cv2.dilate(np.uint8(hid), np.ones((5, 5), np.uint8)) > 0) & (a > .02) & (yy % 2 == 0) & (xx % 2 == 0), 2.)):
                N = int(sel.sum()); o['P'].append(X[sel]); o['U'].append(g[0][sel]*m*.62); o['V'].append(g[1][sel]*m*.62); o['C'].append(c[sel]); o['A'].append(np.float32(a[sel])); o['L'].append(np.full(N, i*2+(m > 1), np.uint8)); o['u'].append(np.float32(u[sel])); o['v'].append(np.float32(v[sel])); o['W'].append(np.uint8(w_[sel])); o['E'].append(np.float32(E[sel]))
        [setattr(s, k, np.concatenate(x)) for k, x in o.items()]; s.N = len(s.P); s.r = np.random.default_rng(5).random(s.N, np.float32); s.lay = s.L//2; s.sel = [np.flatnonzero((s.lay == q) & (s.E < .02+1.05*s.r**.8)).astype(np.int64) for q in range(n)]; w = s.W > 128; s.box = np.float32([s.u[w].min(), s.v[w].min(), s.u[w].max(), s.v[w].max()]) if w.any() else np.float32([0, 0, 1079, 1919])
        s.back = None
    def scene(s):
        """The picture of what is behind the people, small and grey-blue, for mirrors."""
        if s.back is None: I = hdr.T10[np.minimum(cv2.imread(V3+s.name+'/c%d.avif' % (s.n-1), -1)[..., ::-1], 1023)]; I = cv2.resize(I[260:-260, 260:-260], (216, 384), interpolation=cv2.INTER_AREA); s.back = type3.sky((I@hdr.LUMA)[..., None]*np.float32([.55, .62, .80]))
        return s.back
class Sheet:
    """A running clip as a flat sheet of splats, 3 m away."""
    def __init__(s, dec=2, D=3.):
        h, w = 1920//dec, 1080//dec; v, u = np.mgrid[0:h, 0:w].astype(np.float32); u = ((u+.5)*dec-.5).ravel(); v = ((v+.5)*dec-.5).ravel(); s.N = len(u); s.dec, s.n, s.T, s.name = dec, 1, 1, ''; s.u, s.v = u, v; s.P = np.float32(np.stack([(u-539.5)/F0*D, np.full(s.N, D), -(v-959.5)/F0*D], 1)); s.U = np.tile(np.float32([D/F0*dec*.62, 0, 0]), (s.N, 1)); s.V = np.tile(np.float32([0, 0, -D/F0*dec*.62]), (s.N, 1)); s.A = np.ones(s.N, np.float32); s.L = np.full(s.N, 2, np.uint8); s.W = np.zeros(s.N, np.uint8); s.lay = np.zeros(s.N, np.uint8); s.r = np.random.default_rng(6).random(s.N, np.float32); s.sel = [np.arange(s.N)]; s.F = np.zeros((1, 4, 4, 2), np.float32); s.still = np.zeros((1, 3, 2), np.float32); s.size = (w, h); s.C = None; s.box = np.float32([0, 0, 1079, 1919])
    def show(s, I): s.C = cv2.resize(I, s.size, interpolation=cv2.INTER_AREA).reshape(-1, 3); return s
def rig(piv, th, ph, k=1., roll=0.):
    """The lens on its way round a point: its directions (right, ahead, up as columns) and its place. The point stays where it is in the picture."""
    t, p, r = [math.radians(q) for q in (th, ph, roll)]; ct, st_, cp, sp, cr, sr = math.cos(t), math.sin(t), math.cos(p), math.sin(p), math.cos(r), math.sin(r); R = np.array([[ct, -st_, 0], [st_, ct, 0], [0, 0, 1]])@np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]]); return np.float32(R@np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])), np.float32(np.array(piv)+R@(-np.array(piv))*k)
FIRST = lambda n, C={}: C.setdefault(n, sorted(int(f[:4]) for f in os.listdir(V2+n+'/live') if f[0] != '.'))
def frame(n, k, C={}):
    """Picture k of a clip (1000: the frozen one), light."""
    L = FIRST(n); k = min(max(int(round(k)), L[0]), L[-1]); p = V2+'%s/live/%04d.avif' % (n, k)
    if p not in C:
        while C and sum(q.nbytes for q in C.values()) > 420e6: C.pop(next(iter(C)))
        C[p] = hdr.read(p).astype(np.float16)
    return np.float32(C[p])
def between(n, x, C={}):
    """The picture of a clip at a moment between two of its pictures, by optical flow."""
    k = math.floor(x); t = x-k; L = FIRST(n)
    if t < .05 or k+1 > L[-1] or k < L[0]: return frame(n, k)
    if t > .95: return frame(n, k+1)
    a, b = frame(n, k), frame(n, k+1); h, w_ = a.shape[:2]; key = (n, k)
    if key not in C: g = [cv2.cvtColor(np.uint8(np.clip(hdr.signal(cv2.resize(q, (w_//2, h//2), interpolation=cv2.INTER_AREA)), 0, 1)*255), cv2.COLOR_RGB2GRAY) for q in (a, b)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); C.clear(); C[key] = [cv2.resize(d.calc(*q, None), (w_, h))*2 for q in ((g[0], g[1]), (g[1], g[0]))]
    p, q = C[key]; y, x_ = np.mgrid[0:h, 0:w_].astype(np.float32); f0 = -t*(1-t)*p+t*t*q; f1 = (1-t)**2*p-t*(1-t)*q; m = lambda I, f: cv2.remap(I, x_+f[..., 0], y+f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return m(a, f0)*np.float32(1-t)+m(b, f1)*np.float32(t)
def crisp(I, k, r): return np.maximum(I+k*(I-cv2.GaussianBlur(I, (0, 0), r)), 0)
def fit(I, H, z=1., cx=.5, cy=.5):
    """A picture as the whole film picture, z times enlarged round a point of it."""
    W = int(round(H*ASP)); h, w = I.shape[:2]; k = H/h*z; J = cv2.warpAffine(I, np.float32([[k, 0, W/2-.5-(cx*w-.5)*k+(cx-.5)*W], [0, k, H/2-.5-(cy*h-.5)*k+(cy-.5)*H]]), (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) if k > .7 else cv2.resize(I, (W, H), interpolation=cv2.INTER_AREA); return crisp(J, .25, 1.2*k) if k > 1.3 else J
class Word:
    """The mesh of a word, from Blender's type, kept in a file."""
    @staticmethod
    def get(t, size, **k):
        p = V3+'words/%s.pkl' % hashlib.md5(json.dumps([t, k], sort_keys=True).encode()).hexdigest()[:12]
        if not os.path.exists(p): from wrap import film; from phe3d.core import reset; reset(); w = film.Word(t, 1., **k); w.holes = []; os.makedirs(V3+'words', exist_ok=True); pickle.dump({q: v for q, v in w.__dict__.items()}, open(p+'.%d' % os.getpid(), 'wb')); os.replace(p+'.%d' % os.getpid(), p)
        s = Word(); s.__dict__.update(pickle.load(open(p, 'rb'))); s.V = s.V*np.float32(size); s.box = tuple(q*size for q in s.box); s.lo, s.hi, s.c = s.lo*size, s.hi*size, s.c*size; s.size = size; return s
def at(u, v, y): return np.float32([(u*1080-539.5)/F0*y, y, -(v*1920-959.5)/F0*y])
def plate(t, C={}):
    """The small line as a picture: white on blue. Light 3, opacity."""
    if t not in C: from PIL import Image, ImageDraw, ImageFont; f = ImageFont.truetype(TTF % 'CondensedSemiBold', 150); w = int(ImageDraw.Draw(Image.new('L', (8, 8))).textlength(t, font=f)); im = Image.new('L', (w+96, 216), 0); ImageDraw.Draw(im).text((48, 108), t, font=f, fill=255, anchor='lm'); m = np.asarray(im, np.float32)[..., None]/255; C[t] = np.float32(FACE*(1-m)+1.1*m)
    return C[t]
def pictures(names=None, C={}):
    """Small running clips (V3/mini/<name>.npy), HLG in 8 bit: for tunnels, cutouts and islands."""
    if 'L' not in C: C['L'] = {os.path.basename(p)[:-4]: np.load(p, mmap_mode='r') for p in sorted(glob.glob(V3+'mini/*.npy'))}; C['T'] = np.float32(hdr.light(np.arange(256)/255.)); col = {n: float((lambda I: (I.max(-1)-I.min(-1)).mean()/max(20., I.mean())+.4*I.std()/60.)(np.float32(m[1][300:760:6, 110:430:6]))) for n, m in C['L'].items()}; best = sorted(col, key=lambda n: -col[n])[:52]; C['L'] = {n: C['L'][n] for n in sorted(best, key=lambda n: hashlib.md5(n.encode()).hexdigest())}
    return C['L'], C['T']
class Shot:
    """live: so long the clip runs before time stops; go: so many units after the beginning time runs on; kind "clip": only a running clip, "rate": [[unit, speed], ...], 1 is its own speed, "from": first picture."""
    def __init__(s, q, b, dec):
        s.q, s.a, s.b, s.dec = q, q['a'], b, dec; s.kind = q.get('kind', 'cloud'); s.live = q.get('live', 0); s.go = q.get('go', 0); D = q.get('D', 3.); s.piv = at(*q.get('piv', (.5, .5)), D); s.D = D; s.t1 = s.a+s.live; s.t2 = s.a+s.go if s.go else 1e9; s._c = None; s.lin, s.lout = 0, 0; s.words = None; s.kout = None; s.t0 = s.a; s.t9 = b
        t = np.arange(-40., b-s.a+60, .1); r = q.get('rate', [[0, 1.]]); s._k = (t, np.cumsum(np.interp(t, *zip(*r)))*.25); s._k = (t, s._k[1]-np.interp(0, *s._k))
    @property
    def c(s):
        if s._c is None: s._c = Cloud(s.q['name'], s.dec)
        return s._c
    def s_(s, f):
        """How many pictures of the clip are left until time stops (less than 0: so many have passed since time runs on)."""
        if s.kind == 'clip': return -(s.q.get('from', 0)+float(np.interp(f-s.a, *s._k)))
        if f > s.t2 and s.q.get('map'): return 1000-float(np.interp(f, *zip(*s.q['map'])))                          # time goes to and fro: [[unit of the film, picture], ...]
        if f > s.t2: t = f-s.t2; return -2.5*(t-3*(1-math.exp(-t/3.)))*s.q.get('fast', 1.)
        if s.live: r = s.q.get('speed', 1.); return r*((s.t1-f)*2.5+8) if f < s.t1 else r*8*math.exp(-(f-s.t1)/3.2)
        e = s.t2 if s.go else s.t9; x = clamp((f-s.t0)/max(1., e-s.t0)); return s.q.get('slow', 10.)*(1-x)**1.3
    def way(s, f):
        """0..1: how far the lens is on its way."""
        e = s.t2 if s.go else s.t9
        if s.live: x = (f-s.t1+2)/max(1., e-s.t1+2); return 0. if x <= 0 else q5(x*(1. if s.go else .86))/q5(1. if s.go else .86)
        x = clamp((f-s.t0)/max(1., e-s.t0)); e = s.q.get('ramp', .70); return 1-(1-x)**2 if s.go else x+e/(2*math.pi)*math.sin(2*math.pi*x)          # fast, slow while one reads the name, fast again
    def eye(s, f):
        if s.kind == 'clip' or f > s.t2: return np.eye(3, dtype=np.float32), np.zeros(3, np.float32), 1.
        q, x = s.q, s.way(f); g = lambda n, d: (lambda v: v if not isinstance(v, (list, tuple)) else mixf(v[0], v[1], x) if len(v) == 2 else mixf(v[0], v[1], st(2*x)) if x < .5 else mixf(v[1], v[2], st(2*x-1)))(q.get(n, d)); M, o = rig(s.piv, g('th', 0.), g('ph', 0.), g('k', 1. if s.go else [1., .92]), g('roll', 0.)); z = g('z', 1.); t = f-s.t1 if s.live else 1e9; z *= 1+.05*math.exp(-t/2.6)*min(1., max(0., t/.8)) if 0 < t < 30 else 1.; return M, o, z
    def still(s, f):
        if s.kind == 'clip': return 0.
        for a, b, *_ in s.q.get('cut', []):
            if a-3 < f < b+3: return mixf(s.still_(f), 1.15, st((f-a+3)/4.)*st((b+3-f)/4.))
        return s.still_(f)
    def still_(s, f): t0 = s.t1 if s.live else s.a+2; return s.q.get('frost', .56)*st((f-t0)/7.)*st((s.t2-f)/8.)
    def flat(s, f): return s.kind == 'clip' or s.live and s.s_(f) > 3.*s.q.get('speed', 1.) or f >= s.t2
    def light(s, f, H):
        """The running clip as the shutter sees it; when it is slowed down, with pictures made in between."""
        n = s.q['name']; L = FIRST(n); z = 1000; a, b = s.s_(f-SHUT/2), s.s_(f+SHUT/2); m = max(1, int(round(abs(a-b)*1.05)))
        if abs(a-b) < .34: return between(n, z-(a+b)/2)
        I = [frame(n, z-(a+(b-a)*(i+.5)/m)) for i in range(m)]; return I[0] if m == 1 else np.mean(I, 0, dtype=np.float32)
    def signs(s):
        """The words and the small line: meshes, places."""
        if s.words is None:
            q = s.q; y = q.get('y', s.D*1.4); k = y/WIDE; s.words = []; s.y = y
            for i, (t, size, u, v) in enumerate(q.get('words', [])): how = q.get('enter', 'beam'); s.words.append((Word.get(t, size*k, face='AnekLatin-CondensedSemiBold', depth=q.get('deep', .045), bevel=.006), at(u, v, y), q.get('say', 4.)+1.4*i, how if isinstance(how, str) else how[i % len(how)]))
            r = q.get('ring'); s.ring = None
            if r: s.ring = type3.Ring(r['text'], r['r'], r['size'], lambda c: Word.get(c, r['size'], face='AnekLatin-CondensedSemiBold', depth=.06, bevel=.009)); s.ringat = at(r['u'], r['v'], r['y'])
            c = q.get('cap'); s.cap = None
            if c: yc = q.get('ycap', y*.985); I = plate(c[0]); h = c[1]*yc/WIDE*1.44; w = h*I.shape[1]/I.shape[0]; s.cap = (I, at(c[2], c[3], yc), w, h)
        return s.words, s.cap
def colours(sh, f, sel, H, fade=1.):
    c = sh.c; C = np.empty((len(sel), 3), np.float32); B.tint(c.C, c.L, c.W, sel, np.float32(sh.still(f)*fade), np.float32(sh.q.get('dark', .60)), np.float32(sh.q.get('own', 1.08)), C)
    for i, (a, b, step) in enumerate(sh.q.get('cut', [])):                                      # inside the people: another picture of the year on every step, all equally bright
        if not a <= f < b: continue
        L, T8 = pictures(); names = sh.q.get('with') or list(L); j = int((f-a)/step); x = min(1., f-a-j*step+.25); x = x*x*(3-2*x); out = min(1., (b-f)/2.5)
        for l, k in ((j-1, 1.), (j, x)):                                                        # each picture comes out of the one before it, never through the person again (no flicker)
            if l >= 0 and (l == j or x < 1): m = L[names[(l*7+i*3+sh.q.get('seed', 0)) % len(names)]]; B.window(C, c.W, c.u, c.v, sel, c.box, even(T8[m[int((f-a)*1.25) % len(m)]]), np.float32(k*out), C)
    return C
def even(T, to=.34):
    """The same light everywhere in a picture, large areas only: when pictures change ten times a second, colours and shapes change, not the brightness (no flashes)."""
    Y = cv2.resize(T@hdr.LUMA, (54, 96), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(Y, (0, 0), 5.5, borderType=cv2.BORDER_REPLICATE); return np.minimum(T*cv2.resize((to/(b+.035))[..., None].astype(np.float32), (T.shape[1], T.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None], 2.2)
def where(sh, f, sel, edges=False, src=None):
    c = src or sh.c; M, o, z = sh.eye(f); sv = max(0., sh.s_(f)) if src is None else 0.; i = min(int(sv), c.T-1); j = min(i+1, c.T-1); n = len(sel); P = np.empty((n, 3), np.float32); U, W = (np.empty((n, 3), np.float32), np.empty((n, 3), np.float32)) if edges else (np.zeros((1, 3), np.float32),)*2; B.place(c.P, c.U, c.V, c.L, c.u, c.v, c.F[i], c.F[j], np.float32(sv-int(sv)), c.still[i], c.still[j], np.float32(F0), M, o, sel, P, U, W, edges); return (P, U, W, z) if edges else (P, z)
def looks(n): J = lambda i, b: sum(((i//b**q) % b)/b**(q+1) for q in range(8)); return [((i+.5)/n, J(i+1, 2)-.5, J(i+1, 3)-.5) for i in range(n)]
def letters(p, sh, f, K, part=0):
    """Words of a shot into the picture: drawn K times while the shutter is open, laid over what is there."""
    W_, cap = sh.signs(); t = f-(sh.t1 if sh.live else sh.a); T_ = min(sh.t2-3, sh.t9-sh.lout+dict(burst=6, galaxy=4, letters=4, warp=4).get(sh.kout, 1) if sh.kout in KIND else 1e9); back = lambda x: (T_-x)*2.1
    if back(f) <= 0: return
    parts = []; far = sh.D*3; L_ = [q for q in W_ if t > q[2]-2]
    if not L_ and not sh.ring and not (cap and t > sh.q.get('say', 4.)+3): return
    if part and not sh.ring: return
    acc = np.zeros((p.H, p.W, 3), np.float32); cov = np.zeros((p.H, p.W), np.float32); mat = sh.q.get('mat', 'lacquer'); E = sh.c.scene(); n = sh.D*.6
    for x, jx, jy in looks(K):
        tf = f+(x-.5)*SHUT; M, o, z = sh.eye(tf); R3 = np.float32(np.stack([M[:, 0], M[:, 2], -M[:, 1]], 1)); fx = p.fx*z; cx, cy = p.W/2-.5+jx, p.H/2-.5+jy; lamps = np.float32([[-1.1*n, -.1*n, 1.0*n, 1.15*n*n], [.9*n, .2*n, .5*n, .22*n*n]]); ti = tf-(sh.t1 if sh.live else sh.a)
        for w, L, late, how in ([] if part else L_)+([(sh.ring, sh.ringat, 1., 'ring')] if sh.ring else []):
            tt = min(ti-late, back(tf))
            if tt <= 0: continue
            yl, yh = (-1e9, 1e9) if how != 'ring' else (-1e9, float(sh.ringat[1])) if part else (float(sh.ringat[1]), 1e9)
            if how == 'ring': r = sh.q['ring']; P = w.at(L, tt, r.get('turn', .034), r.get('tilt', .14), r.get('front', 15.))
            elif how == 'beam': P = type3.beam(w, L, tt, far)
            elif how == 'slice': P = type3.slices(w, L, tt)
            elif how == 'echo': e = 1+1.4*(1-type3.out5(tt/8.)); P = type3.echo(w, L, tt, 1./e)
            elif tt > more.LAND+.42*w.n+7: P = [(w.V+L, type3.ready(w), w.F, 1., type3.NOZ)]
            else: V_, N_, on = more.enter(how, w, sh.y, tt, 1); P = [(V_+L, N_*np.float32(1+np.clip((-w.N[:, 1:2]-.80)/.17, 0, 1)), w.F[np.isin(w.K, np.flatnonzero(on & np.array(w.has)))], 1., type3.NOZ)]
            for V_, N_, F3, fade, zz, *_ in P:
                if not len(F3): continue
                Q = np.zeros_like(V_); pic.project(V_, R3, o, fx, cx, cy, Q); g = Q[:, 2] > 0
                if not g.any(): continue
                x0, x1, y0, y1 = max(0, int(Q[g, 0].min())-2), min(p.W, int(Q[g, 0].max())+3), max(0, int(Q[g, 1].min())-2), min(p.H, int(Q[g, 1].max())+3)
                if x1 <= x0 or y1 <= y0: continue
                Q[:, 0] -= x0; Q[:, 1] -= y0; b = np.zeros((y1-y0, x1-x0, 7), np.float32); type3.solid(Q, np.concatenate([N_, V_], 1), F3, b, x1-x0, y1-y0, yl, yh, zz[0], zz[1]); G = np.zeros((y1-y0, x1-x0, 3), np.float32); type3.paint(b, G, np.zeros((1, 1, 3), np.float32), E, R3, o, FACE, type3.KIND[mat], w.size, fx, lamps, 1., -1.25+.062*max(0., ti-3.)); m = (b[..., 0] > 0)*np.float32(fade/K); acc[y0:y1, x0:x1] = acc[y0:y1, x0:x1]*(1-(b[..., 0] > 0)*np.float32(fade*0))[..., None]+G*np.float32(fade/K); cov[y0:y1, x0:x1] += m
        if cap and not part:
            I, L, w, h = cap; r = type3.out5(min((ti-sh.q.get('say', 4.)-3)/7., back(tf)/9.))
            if r > .01: C = np.float32([L, L+[w*r, 0, 0], L+[w*r, 0, -h], L+[0, 0, -h]]); Q = np.zeros_like(C); pic.project(C, R3, o, fx, cx, cy, Q); J = I[:, :max(2, int(I.shape[1]*r))]; one = np.zeros((p.H, p.W, 3), np.float32) if False else None; more.plate(Q, acc, J, np.ones(J.shape[:2], np.float32), 1., 0.) if K == 1 else add(acc, cov, Q, J, 1./K)
    cov = np.minimum(cov, 1.)[..., None]; p.F *= 1-cov; p.F += acc
def add(acc, cov, Q, I, w):
    """A flat picture on four corners, added with the weight w."""
    x0, x1, y0, y1 = max(0, int(Q[:, 0].min())-1), min(acc.shape[1], int(Q[:, 0].max())+2), max(0, int(Q[:, 1].min())-1), min(acc.shape[0], int(Q[:, 1].max())+2)
    if x1 <= x0 or y1 <= y0 or (Q[:, 2] <= 0).any(): return
    q = Q.copy(); q[:, 0] -= x0; q[:, 1] -= y0; G = np.zeros((y1-y0, x1-x0, 3), np.float32)-1.; more.plate(q, G, I, np.ones(I.shape[:2], np.float32), 1., 0.); m = G[..., 0] >= 0; acc[y0:y1, x0:x1] += np.where(m[..., None], G, 0)*np.float32(w); cov[y0:y1, x0:x1] += m*np.float32(w)
def shown(sh, f, H, K):
    """A shot by itself, whatever kind it is."""
    if sh.kind in ('cloud', 'clip'): return rest(sh, f, H, K)
    from wrap import extra; return extra.scene(None, sh, f, H, K)
def rest(sh, f, H, K):
    """A shot by itself."""
    if sh.flat(f): punch = 1+sum(.055*math.exp(-(f-h_)/2.6)*min(1., (f-h_)/.5) for h_ in sh.q.get('strikes', []) if 0 < f-h_ < 16); t = f-(sh.t2 if f >= sh.t2 else sh.a); zz = sh.q.get('zoom', [1., 1.05]) if sh.kind == 'clip' else [1., 1.] if f < sh.t2 else [1., 1.045]; return fit(sh.light(f, H), H, mixf(zz[0], zz[1], clamp(t/max(1., sh.t9-(sh.t2 if f >= sh.t2 else sh.t0)))) *punch if sh.kind == 'clip' or f >= sh.t2 else 1.+.012*(t/max(1., sh.live)), *sh.q.get('aim', (.5, .5)))
    c = sh.c; lens = sh.q.get('dof', .010)*st((f-(sh.t1 if sh.live else sh.a-6))/8.); M, o, z = sh.eye(f); rk = sh.q.get('rack'); x_ = sh.way(f); p = S.Picture(H, ground(H), focus=float(np.linalg.norm(sh.piv-o)) if not rk else math.exp(mixf(math.log(rk[0]), math.log(rk[1]), q5((x_-.16)/.40))), lens=lens*z); p.fx0 = p.fx; at_ = sh.q.get('front', 1); W_ = [q for q in range(c.n-1, -1, -1)]
    sel = np.concatenate(c.sel); n0 = [0]+list(np.cumsum([len(q) for q in c.sel])); P0, z0 = where(sh, f-SHUT/2, sel); P1, U, W, z1 = where(sh, f+SHUT/2, sel, True); C = colours(sh, f, sel, H); A = c.A[sel]; fx = p.fx; p.fx = fx*z; P0[:, [0, 2]] *= z0/z; P1[:, [0, 2]] *= z1/z; Q, Zz = p.eye(P0, P1, U, W); p.fx = fx
    for k in W_:
        if k == min(at_, c.n)-1: letters(p, sh, f, K)
        p.solid(Q, Zz, C, A, np.arange(n0[k], n0[k+1]))
    if at_ == 0: letters(p, sh, f, K)
    if sh.q.get('ring'): letters(p, sh, f, K, 1)
    if sh.go and f > sh.t2-2: k = st((f-sh.t2+2)/2.); p.F = p.F*(1-k)+fit(frame(sh.q['name'], 1000), H)*k
    r_ = sh.q.get('speed', 1.)
    if sh.live and f < sh.t2 and sh.s_(f) > 1.2*r_: k = st((sh.s_(f)-1.2*r_)/(1.8*r_)); p.F = p.F*(1-k)+fit(sh.light(f, H), H, 1.012)*k
    return p.F
def shape(kind, u, L, side, A_=None):
    """How far a cloud is bent and the numbers of the shape, u (0..1) into the transition of L pictures; side 0 leaves, 1 arrives. Both sides meet in the same shape."""
    A = A_ or {}; one = A.get('one', 1 if kind in ('tube', 'roll') else 0); m = A.get('hold', 1. if one == 1 else 0. if one == 2 else .5); k = clamp(u/max(m, 1e-6)) if side == 0 else clamp((1-u)/max(1e-6, 1-m)); T = u*L
    if kind == 'marble': return k, [A.get('D', 2.3), A.get('R', .30), (A.get('turn', 4.2)*q5(u))-(A.get('turn', 4.2) if side else 0.)]
    if kind == 'globe': R = A.get('R', .62); return k, [R, A.get('turn', 4.4)*(q5(u)-(1. if side else 0.)), A.get('d', 1.45), .32*math.sin(math.pi*u)]
    if kind == 'roll': return 1. if side else clamp(u/.3), [A.get('D', 3.), A.get('R', .17), -1.02+2.55*q5((u-.10)/.90), side, A.get('level', 0)]
    if kind == 'tube': g = A.get('go', 8.0); return k, [A.get('R', .95), g*q5(u) if side == 0 else g*(q5(u)-1.), A.get('turn', 1.6)*(u-(1. if side else 0.)), A.get('long', 8.)]
    if kind == 'galaxy': return k, [A.get('D', 2.9), A.get('R', 1.05), A.get('turn', 3.4)*(q5(u)-(1. if side else 0.)), A.get('lean', .42)]
    if kind == 'warp': g = A.get('go', 26.); x = u-math.sin(2*math.pi*u)/(2*math.pi); return k, [2.4, g*x if side == 0 else g*(1-x), side]
    if kind == 'burst': D = A.get('D', 2.6); hx, hy = A.get('hit', (.5, .55)); x, z = (hx-.5)/WIDE, -(hy-.5)/WIDE/ASP; return k, [x*D, D, z*D, A.get('power', 1.15), A.get('fall', .35), T*.02, x, z]
    return k, [A.get('swing', .8)]
def turn(X, Y, kind, u, L, f, H, A, dec, K):
    """One shot becomes the next. X leaves, Y arrives."""
    num = KIND[kind]; solid = kind in SOLID; one = A.get('one', 1 if kind in ('tube', 'roll') else 0); G = ground(H); m = A.get('hold', 1. if one == 1 else 0. if one == 2 else .5); w = A.get('swap', .13); sets = []; du = SHUT/L
    if one == 1:                                                                       # only the old room moves, the next one is already there behind it (in a tube: at its end)
        I = shown(Y, f, H, K); G = I
        if kind == 'tube':
            R_, go, lg = A.get('R', .95), A.get('go', 8.0), A.get('long', 8.); end = lambda x: WIDE*ASP*H*R_/max(.05, .8+lg-go*q5(x)); r1, r0 = end(1.), end(u)*st(u/.22); h_, w_ = I.shape[:2]; z = max(1e-3, min(1., r0*1.06/(w_/2))); M = np.float32([[1/z, 0, (w_-1)/2*(1-1/z)], [0, 1/z, (h_-1)/2*(1-1/z)]]); a = cv2.warpAffine(I, M, (w_, h_), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); y_, x_ = np.mgrid[0:h_, 0:w_].astype(np.float32); on = np.clip((r0*1.04-np.hypot(x_-(w_-1)/2, y_-(h_-1)/2))/2+.5, 0, 1)[..., None]; G = ground(H)*(1-on)+a*on
    if one == 2: G = shown(X, f, H, K) if X else ground(H)
    p = S.Picture(H, G, focus=2.6, lens=0.)
    for side, sh in ((0, X), (1, Y)):
        if one and side == one % 2: continue
        k = shape(kind, u, L, side, A)[0]
        if kind != 'roll' and not one and (side == 0 and u > m+w or side == 1 and u < m-w): continue
        src = None
        if sh.flat(f) or sh.kind == 'clip': src = Sheet.__dict__.get('one'); src = src if src is not None and src.dec == dec else Sheet(dec); Sheet.one = src; src.show(sh.light(f, H))
        c = src or sh.c; al_ = np.concatenate(c.sel)
        if kind != 'roll' and not one: g = .72*c.v[al_]/1920.+.28*B_hash(al_); e = clamp((u-m+w)/(2*w)); al_ = al_[g > e*1.02-.01] if side == 0 else al_[g <= e*1.02-.01]
        k_, a_ = shape(kind, u, L, side, A); a_ = np.float64(a_+[0.]*(8-len(a_)))
        if solid: parts = [(al_, False)]
        else:                                                                          # what has not left yet is a closed surface, the rest flies
            P, z = where(sh, f, al_, src=src); P[:, [0, 2]] *= z; E = np.empty(len(al_), np.float32); B.when(num, P, al_, k_, a_, E); off = E > .004; parts = [(al_[~off], False), (al_[off & (c.r[al_] < A.get('keep', .42)+.5*np.maximum(0, .12-E)/.12)], True)]
        for sel, free in parts:
            if len(sel) < 40: continue
            T = target(A, len(c.r), sel) if num == 8 else np.zeros((1, 3), np.float32); pos = []
            for d in (-.5, .5): P, z = where(sh, f+d*SHUT, sel, src=src); P[:, [0, 2]] *= z; k1, a1 = shape(kind, u+d*du, L, side, A); o = np.empty_like(P); B.bend(num, P, sel, k1, np.float64(a1+[0.]*(8-len(a1))), T, o); pos.append(o)
            P, U, W, z = where(sh, f, sel, True, src=src); [q.__setitem__((slice(None), [0, 2]), q[:, [0, 2]]*z) for q in (P, U, W)]
            if src is None: C = colours(sh, f, sel, H, 1-.85*st(k/.35))
            else: C = c.C[sel]
            if free:
                E = np.empty(len(sel), np.float32); B.when(num, P, sel, k_, a_, E); U, W = U.copy(), W.copy(); B.loose(E, (pos[0]+pos[1])*.5, U, W, c.r[(sel*7+3) % len(c.r)], 1.35/math.sqrt(A.get('keep', .42)), A.get('size', 1.5)/F0*c.dec, 1.)
                C = C*(1+np.float32(A.get('glow', 2.6))*(c.r[(sel*3+1) % len(c.r)] > .975)*E)[:, None]                 # a few of them glitter
            else: o = np.empty_like(P); B.bend(num, P, sel, k_, a_, T, o); oU, oW = np.empty_like(P), np.empty_like(P); B.bend(num, P+U, sel, k_, a_, T, oU); B.bend(num, P+W, sel, k_, a_, T, oW); U, W = oU-o, oW-o; del oU, oW
            if num == 8 and free: q = np.float32(np.clip((E-.5)/.4, 0, 1)*A.get('ink', .5))[:, None]; C = C*(1-q)+np.float32(A.get('colour', FACE*1.25))*q*(.6+.8*np.float32(c.r[sel]))[:, None]
            al = c.A[sel].copy()
            if free and one == 1: al *= 1-np.clip((E-A.get('gone', .50))/(1-A.get('gone', .50)), 0, 1)**1.5                                     # what flew away first has gone first
            if kind == 'roll' and side == 1: t = a_[2]*(B.HH if a_[4] < .5 else B.HW)*a_[0]*1.12; al *= (o[:, 2 if a_[4] < .5 else 0] < t)
            sets.append((pos[0], pos[1], np.float32(U), np.float32(W), C, al, c.lay[sel] if src is None and c.n > 1 else np.zeros(len(sel), np.uint8), free, side))
    for free in (False, True):
        S_ = [q for q in sets if q[7] == free]
        if not S_: continue
        P0, P1, U, W, C, al = [np.concatenate([q[i] for q in S_]) for i in range(6)]; far = np.concatenate([q[6] for q in S_]); sd = np.concatenate([np.full(len(q[4]), q[8]) for q in S_]); Q, Z = p.eye(P0, P1, U, W)
        if free: p.free(Q, Z, C, al, np.arange(len(al)), A.get('hard', .55))
        elif kind == 'roll' and not one: [p.solid(Q, Z, C, al, np.flatnonzero((sd == e) & (far == g))) for e in (1, 0) for g in range(int(far.max()), -1, -1)]
        else: [p.solid(Q, Z, C, al, np.flatnonzero(far == g)) for g in range(int(far.max()), -1, -1)]
    if kind == 'marble' and .30 < u < .70:                                              # glass: a light in it and a bright rim
        g = st((.5-abs(u-.5))/.5*3.2-2.05); D_, R_ = A.get('D', 2.3), A.get('R', .30)*1.03; r_ = p.fx*R_/math.sqrt(D_*D_-R_*R_); y_, x_ = np.mgrid[0:H, 0:p.W].astype(np.float32); dx, dy = (x_-(p.W-1)/2)/r_, (y_-(H-1)/2)/r_; d = np.hypot(dx, dy); in_ = np.clip((1.02-d)*r_/2, 0, 1); a_, b_ = (dx+.40)*.8+(dy+.46)*.6, -(dx+.40)*.6+(dy+.46)*.8; hl = np.exp(-((a_/.10)**2+(b_/.26)**2)**1.6)*1.5+.35*np.exp(-(((dx-.45)/.16)**2+((dy-.52)/.10)**2)); rim = np.exp(-((d-.985)/.055)**2)*.9; p.F = p.F+(in_*g)[..., None]*(hl[..., None]*np.float32([1, 1, 1.05])+rim[..., None]*BLUE)
    return p.F
def B_hash(i): x = np.sin(i*12.9898+7*78.233)*43758.5453; return np.float32(x-np.floor(x))
def target(A, N, sel, C={}):
    """Places on the letters of a word (lens space), one for every splat."""
    key = (A['text'], N)
    if key not in C:
        from PIL import Image, ImageDraw, ImageFont; T = A['text'].split('/'); f = ImageFont.truetype(TTF % 'CondensedSemiBold', 400); g = ImageDraw.Draw(Image.new('L', (8, 8))); w = max(int(g.textlength(t, font=f)) for t in T); im = Image.new('L', (w+40, 330*len(T)+60), 0); d = ImageDraw.Draw(im); [d.text(((w+40)/2, 300+330*i), t, font=f, fill=255, anchor='ms') for i, t in enumerate(T)]; m = np.asarray(im) > 127; y, x = np.nonzero(m); r = np.random.default_rng(3); j = r.integers(0, len(x), N); D = A.get('D', 3.); s = A.get('wide', .86)*D/WIDE/(w+40); s = min(s, A.get('high', .5)*D/WIDE/ASP/(330*len(T)+60)); C.clear(); C[key] = np.float32(np.stack([(x[j]+r.random(N)-(w+40)/2)*s, D+(r.random(N)-.5)*.10*A.get('thick', 1.), (m.shape[0]/2-y[j]-r.random(N))*s+A.get('up', .06)*D], 1))
    return C[key][sel]
def half(draw, H, *a): I = draw(H//2, *a); return np.maximum(crisp(cv2.resize(I, (int(round(H*ASP)), H), interpolation=cv2.INTER_CUBIC), .2, 2.2), 0)
def finish(A, f, split=0.):
    """The last touch, still in light: the colours part a little towards the rim when something strikes, a little glow round what shines, fine grain."""
    H, W = A.shape[:2]; s = H/1920.
    if split > 2e-4: part = lambda c, z: cv2.warpAffine(c, np.float32([[z, 0, (W-1)/2*(1-z)], [0, z, (H-1)/2*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); A = np.dstack([part(A[..., 0], 1+split), A[..., 1], part(A[..., 2], 1-split*.8)])
    g = np.minimum(np.maximum(A-1.02, 0), 2.6); b = sum(k*cv2.GaussianBlur(cv2.resize(g, (W//4, H//4), interpolation=cv2.INTER_AREA), (0, 0), max(.6, r*s/4)) for r, k in ((8, .14), (30, .10), (90, .06))); A = A+cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR); r = np.random.default_rng(1000+int(f*10)); n = cv2.GaussianBlur(np.float32(r.normal(size=(H, W))), (0, 0), .6)*.018; Y = np.maximum(A@hdr.LUMA, 0); return np.float32(np.maximum(A*(1+n*(1-.55*np.clip(Y, 0, 1)))[..., None]+n[..., None]*.0025, 0))
class Film:
    def __init__(s, q, H):
        s.q, s.H = q, H; s.dec = 2 if H <= 1000 else 1; L = q['shots']; s.S = [Shot(x, L[i+1]['a'] if i+1 < len(L) else q['end'], s.dec) for i, x in enumerate(L)]; s.T = []
        for i, x in enumerate(L):
            if i and x.get('in'): k, l, *o = x['in']; t0 = x['a']-l*(o[0].get('cut', .5) if o else .5); s.T.append((t0, l, k, o[0] if o else {}, i)); s.S[i].lin = l; s.S[i-1].lout = l; s.S[i-1].kout = k; s.S[i].t0 = t0; s.S[i-1].t9 = t0+l
    def picture(s, f):
        H = s.H; K = 6 if H < 1300 else 9
        b = s.q['shots'][0].get('birth')
        if b and f < b[1]*(1-b[3]): return turn(None, s.S[0], b[0], b[3]+f/b[1], b[1], f, H, dict(b[2], one=2), s.dec, K)                      # [kind, length, numbers, where it begins]
        for t0, l, k, A, i in s.T:
            if t0 <= f < t0+l:
                u = (f-t0)/l; X, Y = s.S[i-1], s.S[i]; big = H > 2200 and .10 < u < .90
                if k in KIND: I = half(lambda h: turn(X, Y, k, u, l, f, h, A, 2, K), H) if big else turn(X, Y, k, u, l, f, H, A, s.dec, K)
                else: from wrap import extra; I = extra.turn(s, X, Y, k, u, l, f, H, A, K)
                break
        else: i = max(j for j, x in enumerate(s.S) if x.a <= f or j == 0); x = s.S[i]; I = (half(lambda h: rest(x, f, h, 6), H) if H > 2200 and os.environ.get('FINE', '1') == '0' else rest(x, f, H, K)) if x.kind in ('cloud', 'clip') else __import__('wrap.extra', fromlist=['x']).scene(s, x, f, H, K)
        for x in list(s.S): x._c = None if x._c is not None and (f > x.t9+1 or f < x.t0-1) else x._c
        return I
    def split(s, f): o = 0.; return max([o]+[.0065*math.exp(-(f-t)/2.2)*min(1., (f-t)/.6) for t in s.q.get('hits', []) if 0 < f-t < 14]+[.0035*math.sin(math.pi*(f-t0)/l)**2 for t0, l, *_ in s.T if t0 < f < t0+l])
EXT = 'jpg' if os.environ.get('JPG') else 'avif'
def main(film, F, H, out):
    s = Film(json.load(open(film)), H); os.makedirs(out, exist_ok=True)
    for n in F:
        p = '%s/%04d.%s' % (out, n, EXT)
        if os.path.exists(p): continue
        f = n*STEP; t = time.process_time(); I = finish(s.picture(f), f, s.split(f)); q = '%s/.%04d-%d.%s' % (out, n, os.getpid(), EXT); cv2.imwrite(q, hdr.see(I), [1, 93]) if EXT == 'jpg' else hdr.write(q, I, int(os.environ.get('Q', 90)), 8); os.rename(q, p); print(n, '%.1f s' % (time.process_time()-t), flush=True)
if __name__ == '__main__': import resource, atexit; atexit.register(lambda: print('memory %.1f GB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6), flush=True)); a = sys.argv; main(a[1], list(range(*map(int, a[2].split('-')))) if '-' in a[2] else [int(x) for x in a[2].split(',')], int(a[3]), a[4])
