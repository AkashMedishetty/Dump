"""The year in four seconds: a flight through a winding tunnel of living pictures, one month on every beat; at its end hangs the next room, and the lens flies into it.
A room of kind "tunnel": "a", "b", "says": the months, "clips": names in v2/tun (default: all)."""
import os, math, numpy as np, cv2
from wrap import pic, hdr, type3, new
from wrap.film import Word, lin, smooth, clamp, WIDE, ASP, V2, SHUT, FACE, BLUE, moment, look_pose
from mathutils import Vector
ease = lambda u: (lambda x: x-.62*math.sin(2*math.pi*x)/(2*math.pi))(clamp(u))
class Tunnel:
    N, STEP, R = 84, .50, 1.34
    def __init__(s, X, nxt):
        s.X, s.nxt, s.a, s.L = X, nxt, X['a'], X['b']-X['a']; g = np.random.default_rng(11); names = X.get('clips') or sorted(q[:-4] for q in os.listdir(V2+'tun') if q.endswith('.npy')); s.names = [n for n in names if n != 'ihc']+(['ihc'] if 'ihc' in names else []); s.M = [np.load(V2+'tun/'+n+'.npy', mmap_mode='r') for n in s.names]; s.T8 = np.float32(hdr.light(np.arange(256)/255.)); s.len = s.N*s.STEP+2.6
        s.C, s.U, s.V, s.pi, s.ph = [], [], [], [], []; seq = []
        while len(seq) < s.N: seq += list(g.permutation(len(s.M)))
        for i in range(s.N):
            d = 1.6+i*s.STEP; p, f, r, u = s.frame(d); an = i*2.39996+.5; e = r*math.cos(an)+u*math.sin(an); t = r*-math.sin(an)+u*math.cos(an); rr = s.R*(1+.10*g.uniform(-1, 1)); c = p+e*rr; n = (-e*.62-f*.78).normalized()                       # every screen looks half to the middle, half to the lens that comes
            up = (Vector((0, 0, 1))-n*n.z).normalized(); x = up.cross(n)*1.; h = 1.16*g.uniform(.86, 1.18); s.C.append(c); s.U.append(x*h*ASP/2); s.V.append(up*h/2); s.pi.append(seq[i]); s.ph.append(int(g.integers(0, 70)))
        s.C, s.U, s.V = [np.float32(q) for q in (s.C, s.U, s.V)]; p, f, r, u = s.frame(s.len); h = 1.5; s.end = (p, f, r, u, h); s.P = [p-r*h*ASP/2+u*h/2, p+r*h*ASP/2+u*h/2, p+r*h*ASP/2-u*h/2, p-r*h*ASP/2-u*h/2]; s.dist = h*WIDE*ASP
        s.words = []; W_ = X.get('says', [])
        for k, t in enumerate(W_):                                                            # each passes the lens on its beat
            w = Word(t, .74, 'AnekLatin-CondensedSemiBold', .07, .010); at = 6.+10.*k; d = s.way(at)+.45; p, f, r, u = s.frame(d); side = (-1, 1)[k % 2]; s.words.append((w, p+r*side*.30+u*(.20, -.30, .28, -.22)[k % 4], (r, f, u)))
        s.E = type3.sky(np.float32([.5, .55, .8])*np.linspace(.9, .1, 192, dtype=np.float32)[:, None, None]*np.ones((1, 108, 1), np.float32)); s.cache = {}
    def bend(s, d): return Vector((1.5*math.sin(d*.115)+.5*math.sin(d*.31+1), d, .8*math.sin(d*.15+2)-.8*math.sin(2)))
    def frame(s, d):
        """Place, way ahead, right and up of the tunnel after d metres."""
        p = s.bend(d); f = (s.bend(d+.05)-s.bend(d-.05)).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); return p, f, r, r.cross(f)
    def way(s, t): return ease(t/(s.L-.7))*(s.len-s.dist)
    def lens(s, t):
        d = s.way(t); u = clamp(t/(s.L-.7)); p, f, r, up = s.frame(d); k = smooth((u-.80)/.20); at = s.bend(d+1.6*(1-k)+.02); q = look_pose(p, p+f if k > .999 else p.lerp(at, 1.)+(f*.001), 26*math.sin(math.pi*2*u)*(1-k)) if k < .999 else look_pose(p, p+s.end[1]); return p, q
    def pictures(s, f):
        """Every clip as it is at this moment, in three sizes."""
        A = [np.zeros((len(s.M), h, h*9//16, 3), np.float32) for h in (640, 208, 80)]
        for i, m in enumerate(s.M): n = len(m); x = int((f-s.a)*30/24.+13*i) % max(1, 2*n-2) if n > 1 else 0; x = x if x < n else 2*n-2-x; I = s.T8[m[x]]; A[0][i] = I; A[1][i] = cv2.resize(I, (117, 208), interpolation=cv2.INTER_AREA); A[2][i] = cv2.resize(I, (45, 80), interpolation=cv2.INTER_AREA)
        return A
    def picture(s, f, H, K=12, only=None):
        W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); fx = W*WIDE; cx, cy = W/2-.5, H/2-.5; J = lambda i, b: sum(((i//b**q) % b)/b**(q+1) for q in range(8)); K1 = int(3*K); A = s.pictures(f); nx = s.nxt; I = moment(nx, f-nx['stop'], H) if 'stop' in nx else None; B = np.zeros((H, W, 7), np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x/W-.5)*.9, y/H-.5); bg = np.float32(BLUE)*(.12+.30*np.exp(-(r/.16)**2))[..., None]; t_ = f-s.a; pi, zero = np.array(s.pi), np.zeros(s.N, np.float32); night = np.tile(np.float32(BLUE)*.10, (s.N, 1)).astype(np.float32)
        for i in range(K1):
            t = max(0., t_+((i+.5)/K1-.5)*SHUT); p, M = s.lens(t); R3, o = np.float32(M.to_3x3()), np.float32(p); G = bg.copy(); jx, jy = J(i+1, 2)-.5, J(i+1, 3)-.5; d = (s.C-o)@R3[:, 2]*-1; order = np.argsort(-d); order = order[(d[order] > -.4) & (d[order] < 30)]
            dim = np.clip((d-.6)/3.4, 0, 1); dim = 1-(.10+.52*dim*dim*(3-2*dim))
            def flat(q):
                if len(q): pic.tiles(s.C, s.U*1.035, s.V*1.02, pi, zero+1., np.tile(np.float32(BLUE)*.55, (s.N, 1)).astype(np.float32), q, R3, o, fx, cx+jx, cy+jy, G, *A, 1e9); pic.tiles(s.C, s.U, s.V, pi, np.float32(dim), night, q, R3, o, fx, cx+jx, cy+jy, G, *A, 13.)
            if I is not None: C = np.float32([list(q) for q in s.P]); Q = np.zeros_like(C); pic.project(C, R3, o, fx, cx+jx, cy+jy, Q); pic.quad(Q, G, I, 1., 1., 0.)
            cuts = sorted([(float((np.float32(L)-o)@R3[:, 2]*-1), w, L, ax) for w, L, ax in s.words], key=lambda q: -q[0]); rest = list(order); 
            for dw, w, L, ax in cuts:
                if dw < -.1 or dw > 26: continue
                k = len([q for q in rest if d[q] > dw]); 
                for q in rest[:k]: flat(np.array([q]))
                rest = rest[k:]; m = np.float32(np.stack([ax[0], ax[1], ax[2]], 1)); V = w.V@m.T+np.float32(L); Q = np.zeros_like(V); pic.project(V, R3, o, fx, cx+jx, cy+jy, Q); type3.solid(Q, np.concatenate([np.float32(type3.ready(w)@m.T), V], 1), w.F, B, W, H, -1e9, 1e9, -1e9, 1e9); type3.paint(B, G, G[:1], s.E, R3, o, FACE, 0, w.size, fx, np.float32([[float(o[0]), float(o[1])-1, float(o[2])+1.5, 1.]]), 1.)
            for q in rest: flat(np.array([q]))
            F += G/K1
        return F
