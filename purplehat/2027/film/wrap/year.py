"""The finale: the lens pulls back from the last moment; hundreds of moments of the year come into the picture from all sides, near and far, and look like chance, until the lens arrives at the one point from which they are a number. Then they fly together and are the PhE mark (end.py).
A shot of kind "year": "room": the room before, "fly": length of the flight, "hold": how long the number stands, "text": "20/27"."""
import math, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
from wrap import world as w, end, pic, splat as S, hdr
q5, st, mixf, clamp = w.q5, w.st, w.mixf, w.clamp; I3 = np.eye(3, dtype=np.float32); GO = 23
def r3(M): return np.float32(np.stack([M[:, 0], M[:, 2], -M[:, 1]], 1))
class Year(end.Swarm):
    def __init__(s, sh):
        q = sh.q; s.q = q; s.fly, s.hold = q.get('fly', 108), q.get('hold', 20); super().__init__(dict(a=sh.a+s.fly+s.hold-GO, ask=q.get('ask', ['See you', 'in 2027?']))); s.start = sh.a; g = np.random.default_rng(11); n = s.n; T = q.get('text', '20/27').split('/')
        f = ImageFont.truetype(w.TTF % 'CondensedExtraBold' if False else w.TTF % 'CondensedSemiBold', 900); m = Image.new('L', (1080, 1920), 0); d = ImageDraw.Draw(m); wd = max(d.textlength(t, font=f) for t in T); size = min(900*q.get('wide', 800)/wd, q.get('high', 1230)/len(T)/.66); f = ImageFont.truetype(w.TTF % 'CondensedSemiBold', int(size)); lh = size*.735; top = 960-lh*len(T)/2+q.get('up', -90); [d.text((540, top+lh*(i+1)-lh*.10), t, font=f, fill=255, anchor='ms') for i, t in enumerate(T)]; m = np.asarray(m) > 127
        # places on the number, evenly spread: every new one as far as possible from the others
        v, u = np.nonzero(cv2.erode(np.uint8(m), np.ones((9, 9), np.uint8))); B = [np.array([u[0], v[0]], float)]; c = g.integers(0, len(u), n*14); C = np.stack([u[c], v[c]], 1).astype(float); dist = np.hypot(C[:, 0]-B[0][0], C[:, 1]-B[0][1])
        for _ in range(n-1): j = int(dist.argmax()); p = C[j]; B.append(p); dist = np.minimum(dist, np.hypot(C[:, 0]-p[0], C[:, 1]-p[1]))
        B = np.array(B); s.uv = B; a, b = (B[:, 0]-539.5)/w.F0, -(B[:, 1]-959.5)/w.F0; dp = np.exp(g.uniform(math.log(3.2), math.log(46.), n)); size = q.get('card', 34)/w.F0*np.exp(g.normal(0, .16, n))
        # the room we come from is one of them: a place near the middle, not too far away
        i = int(np.argmin(np.hypot(B[:, 0]-q.get('from', (560, 700))[0], B[:, 1]-q.get('from', (560, 700))[1]))); s.i = i; dp[i] = q.get('depth', 9.); size[i] = q.get('card', 34)/w.F0*1.25; s.P = np.stack([a*dp, dp, b*dp], 1); s.w = size*dp; s.size = size
        s.T = s.T; s.S = s.P.copy(); s.s0 = s.w; s.tl = g.uniform(-1, 1, (n, 3))*np.float32([.35, .5, .16]); s.t0 = np.minimum(GO+11*g.random(n)+4*np.clip(np.hypot(B[:, 0]-540, B[:, 1]-960)/900, 0, 1), end.HIT-14.); s.du = np.minimum(g.uniform(13, 16, n), end.HIT-1-s.t0); s._c = {}
        # the colourful ones more often, and a little more colour and light
        sat = np.array([float((I.max(-1)-I.min(-1)).mean()/max(.05, I.mean())) for I in s.A[1]]); best = np.argsort(-sat)[:max(40, len(sat)*7//10)]; s.pic = np.concatenate([g.permutation(best) for _ in range(n//len(best)+1)])[:n]; s.A = [np.float32(np.maximum((lambda Y: Y+(I-Y)*1.22)((I@hdr.LUMA)[..., None]), 0)*1.12) for I in s.A]
        s.D0 = q.get('D', 3.); s.kr = s.w[i]/(.72*s.D0); s.Dr = s.w[i]/.72; s.clear(g)                                                  # scale of the room, distance from which it fills the picture
    def clear(s, g):
        """In the first moments nothing may hang before the room: what would be in the picture then gets another distance."""
        for _ in range(60):
            bad = np.zeros(s.n, bool)
            for t in (0., 1.5, 3.):
                M, o = s.lens(t); Q = (s.P-o)@M; d = np.maximum(Q[:, 1], 1e-3); r = s.w*1.1/d; bad |= (Q[:, 1] > .02) & (s.P[:, 1] < s.P[s.i, 1]+.05) & (np.abs(Q[:, 0]/d) < .36+r) & (np.abs(Q[:, 2]/d) < .64+r*1.78)
            bad[s.i] = False
            if not bad.any(): break
            k = np.flatnonzero(bad); d = np.exp(g.uniform(math.log(3.2), math.log(46.), len(k))); a = s.P[k, 0]/s.P[k, 1]; b = s.P[k, 2]/s.P[k, 1]; s.P[k] = np.stack([a*d, d, b*d], 1); s.w[k] = s.size[k]*d
        s.S = s.P.copy(); s.s0 = s.w
    def lens(s, t):
        """The lens t units after the start: directions and place (the number is read from 0, 0, 0)."""
        x = clamp(t/s.fly); P = s.P[s.i]; far = float(np.linalg.norm(P)); e = x**1.25 if x < .8 else None; y = .5*(x+q5(x)); d = math.exp(mixf(math.log(s.Dr), math.log(far), y)); u = st((x-.08)/.92); n = P/far; dr = np.array([0., 1., 0.])*(1-u)+n*u; dr /= np.linalg.norm(dr); arc = math.sin(math.pi*clamp((x-.05)/.95))**2; yaw = .34*arc; dr = np.array([dr[0]*math.cos(yaw)-dr[1]*math.sin(yaw), dr[0]*math.sin(yaw)+dr[1]*math.cos(yaw), dr[2]+.16*arc]); dr /= np.linalg.norm(dr); o = P-dr*d; M, _ = w.rig((0, 1, 0), math.degrees(yaw*.72), -5*arc, 1., 16*math.sin(math.pi*x)**2*(1-x)); return np.float32(M), np.float32(o)
    def cloud(s, dec):
        if dec not in s._c: s._c = {dec: w.Cloud(s.q['room'], dec)}
        return s._c[dec]
    def room(s, G, t, H):
        """The room we come from: at first as it was, then a small stage that floats."""
        M, o = s.lens(t); P = s.P[s.i]; d = float(np.linalg.norm(P-o)); wide = s.w[s.i]/d*w.WIDE*(H*w.ASP); dec = 1 if wide > H*w.ASP*.60 and H > 1000 else 2 if wide > 420 else 4 if wide > 170 else 8; dec = max(dec, 2 if H <= 1000 else 1); c = s.cloud(dec); D0 = s.D0; e = st(t/16.); Ls = [x[c.E[x] <= 0] for x in c.sel]; sel = np.concatenate(Ls); n0 = [0]+list(np.cumsum([len(x) for x in Ls])); X = c.P[sel]; U, V = c.U[sel], c.V[sel]
        def isl(Q): a, b, y = Q[:, 0]/Q[:, 1], Q[:, 2]/Q[:, 1], Q[:, 1]; r = np.clip(.115*D0*np.log(np.maximum(y, .05)/D0), -.30*D0, .40*D0); J = np.stack([a*D0, D0+r, b*D0], 1); return Q*(1-e)+J*e
        Y = isl(X); U = isl(X+U)-Y; V = isl(X+V)-Y; C = c.C[sel]; k = s.kr; base = P-np.array([0, s.Dr, 0]); p = S.Picture(H, G, lens=0.); L = []
        for dt in (-w.SHUT/2, w.SHUT/2): M_, o_ = s.lens(t+dt); L.append(np.float32((Y*k+np.float32(base)-o_)@M_))
        Q, Z = p.eye(L[0]/k, L[1]/k, np.float32(U@M), np.float32(V@M)); [p.solid(Q, Z, C, c.A[sel], np.arange(n0[g], n0[g+1])) for g in range(c.n-1, -1, -1)]; return p.F
    def tiles(s, G, P, X, Y, m, order, M, o, fx, cx, cy): pic.tiles(np.float32(P), np.float32(X), np.float32(Y), s.pic, np.float32(m), s.col, order, r3(M), np.float32(o), fx, cx, cy, G, *s.A, 300.)
    def picture(s, f, H, K=12):
        t = f-s.start; W = int(round(H*w.ASP)); fx = W*w.WIDE; tb = f-s.a; s.text(H)
        if tb >= end.HIT+11: return super().picture(f, H, K)
        go = t < s.fly+s.hold; J = lambda i, b: sum(((i//b**q) % b)/b**(q+1) for q in range(8)); n = int(K*(2.5 if t > s.fly+s.hold+GO-GO else 2)); F = np.zeros((H, W, 3), np.float32); bg = w.ground(H)*(1-st((t-s.fly*.4)/(s.fly*.6)))+s.bg*st((t-s.fly*.4)/(s.fly*.6)); M0, o0 = s.lens(t); near = None; base = bg.copy(); idx = np.arange(s.n) != s.i; dcam = np.linalg.norm(s.P-o0, axis=1); dr = dcam[s.i]
        flat = dr/s.Dr > 14 or not go; behind = idx & (s.P[:, 1] > s.P[s.i, 1]-.02)
        for q in range(n):
            x = t+((q+.5)/n-.5)*w.SHUT; G = base.copy(); jx, jy = J(q+1, 2)-.5, J(q+1, 3)-.5; M, o = s.lens(x); b = f-s.a+(x-t); u = np.array([end.inout((b-a)/d) for a, d in zip(s.t0, s.du)]) if not go else np.zeros(s.n); v = 1-u; an = s.spin*v*(1-v)*1.9; d = (s.S-s.T)*v[:, None]; ca, sa = np.cos(an), np.sin(an); P = s.T+np.stack([d[:, 0]*ca-d[:, 2]*sa, d[:, 1], d[:, 0]*sa+d[:, 2]*ca], 1); pop = 1+.16*math.exp(-max(0, b-end.HIT)/3.)*(b >= end.HIT); r = clamp(t/s.fly); beat = 1+.10*math.exp(-abs(x-s.fly)/2.2)*(x >= s.fly); h = (s.s0*v*beat+s.s1*u*pop)/2; ti = s.tl*(1-st((r-.45)/.55))+s.tl*np.sin(np.pi*u)[:, None]*2; a, b_, c = ti.T; X = np.stack([np.cos(b_)*np.cos(c), np.sin(b_)*np.cos(c), np.sin(c)], 1); Y = np.stack([-np.sin(c), np.sin(a), np.cos(c)*np.cos(a)], 1); Y -= X*(X*Y).sum(1, keepdims=True); Y /= np.linalg.norm(Y, axis=1, keepdims=True); sh = np.where(idx | flat, 1., 0.); X = X*(h*sh)[:, None]; Y = Y*(h*sh*(v*16/9+u))[:, None]; m = np.array([w.st((b-end.HIT-1-6*xx)/4.) for xx in s.fx_]) if not go else np.zeros(s.n)
            order = np.argsort(-P[:, 1]); g1 = order[behind[order]] if go and not flat else order; s.tiles(G, P, X, Y, m, g1, M, o, fx, W/2-.5+jx, H/2-.5+jy)
            if go and not flat: near = (near if near is not None else []); near.append((P, X, Y, m, order[(idx & ~behind)[order]], M, o, jx, jy))
            k = w.st((b-end.HIT-6)/4.)
            if k > 0: E = s.bg*(1-s.m_st[..., None])+end.WHITE*s.m_st[..., None]; E = E*(1-s.m_dt[..., None])+end.DOT*s.m_dt[..., None]; G = G*(1-k)+E*k
            F += G/n
        if go and not flat:                                                                # the room itself, and in front of it what is nearer
            F = s.room(F, t, H); A1, A2 = np.zeros_like(F), np.zeros_like(F)
            for P, X, Y, m, o1, M, o, jx, jy in near:
                if len(o1): G = np.zeros_like(F); s.tiles(G, P, X, Y, m, o1, M, o, fx, W/2-.5+jx, H/2-.5+jy); A1 += G/n; G = np.ones_like(F)*9.; s.tiles(G, P, X, Y, m, o1, M, o, fx, W/2-.5+jx, H/2-.5+jy); A2 += np.float32(np.all(G == 9., -1))[..., None]/n
                else: A2 += 1./n
            F = F*A2+A1
        for m, at, c in ((s.t_name, end.NAME, end.WHITE), (s.t_line, end.NAME+5, w.lin('#7FA8FF'))): u = end.out3((tb-at)/9.); F = F+(np.float32(c)-F)*(m*u)[..., None] if u > 0 else F
        return F
def draw(film, sh, f, H, K, C={}):
    if sh.a not in C: C.clear(); C[sh.a] = Year(sh)
    return C[sh.a].picture(f, H, K)
