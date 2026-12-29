"""The end of the wrap-up: hundreds of small pictures of the year hang in the dark (words may stand among them: "says": [[text, height in the picture, when]]), then they fly together and are the PhE mark. A question, a button. t counts from the first picture of this scene; a beat is 12 pictures."""
import os, math, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
from wrap import pic, hdr
from wrap.film import Word, lin, smooth, ramp, clamp, WIDE, ASP, V2, SHUT, DOOR
TTF = '/opt/phe/ttf/AnekLatin-%s.ttf'; HIT, NAME, ASKS, BTN, PRESS, LONG = 48, 58, 74, 90, 114, 150; MX, MY, MW = 540, 800, 780                    # middle and width of the mark in a picture of 1080 x 1920
DARK, WHITE, DOT = lin('#06080F'), np.float32([1, 1, 1])*.97, lin('#2F6BFF')
out3 = lambda x: 1-(1-clamp(x))**3; inout = lambda x: (lambda u: u*u*u*(u*(6*u-15)+10))(clamp(x))
class Swarm:
    def __init__(s, X, thumbs=None, n=1500):
        s.X, s.a = X, X['a']; g = np.random.default_rng(7); d = thumbs or V2+'thumbs/'; I = [hdr.read(d+q) for q in sorted(os.listdir(d)) if q.endswith(('.avif', '.jpg'))]; size = lambda w: np.stack([cv2.resize(q, (w, w*16//9), interpolation=cv2.INTER_AREA) for q in I]); s.A = [size(w) for w in (180, 54, 18)]
        M = cv2.imread(V2+'mark.png'); st, dt = M[..., 2] > 127, (M[..., 0] > 127) & (M[..., 2] < 127); ys, xs = np.nonzero(st | dt); s.k = MW/(xs.max()-xs.min()); c = ((xs.min()+xs.max())/2, (ys.min()+ys.max())/2); s.M, s.c = M, c; D = 10.; px = D/WIDE/1080; s.D = D
        def inside(m, count, e): m = cv2.erode(np.uint8(m), np.ones((3, 3), np.uint8), iterations=e); v, u = np.nonzero(m); j = g.permutation(len(u)); P = np.stack([u[j], v[j]], 1).astype(float); r = math.sqrt(len(u)/count)*.78; T = []; cell = {}; [(cell.setdefault((int(p[0]//r), int(p[1]//r)), []).append(p), T.append(p)) for p in P if len(T) < count and all((p[0]-q[0])**2+(p[1]-q[1])**2 > r*r for a in (-1, 0, 1) for b in (-1, 0, 1) for q in cell.get((int(p[0]//r)+a, int(p[1]//r)+b), ()))]; return np.array(T)
        T1, T2 = inside(st, int(n*.94), 6), inside(dt, int(n*.06), 6); T = np.concatenate([T1, T2]); n = len(T); s.n = n; s.col = np.float32(np.concatenate([np.tile(WHITE, (len(T1), 1)), np.tile(DOT, (len(T2), 1))])); X_ = MX+(T[:, 0]-c[0])*s.k; Y_ = MY+(T[:, 1]-c[1])*s.k; s.fx_ = X_/1080; s.T = np.stack([(X_-540)*px, np.full(n, D)+g.normal(0, .03, n), (960-Y_)*px], 1)
        y = 1.6+24*g.random(n)**.8; s.S = np.stack([g.uniform(-.62, .62, n)*y*1.0+g.normal(0, .3, n), y, g.uniform(-1.05, 1.05, n)*y*.72], 1); near = np.abs(s.S[:, 0]) < .16*y; s.S[near & (y < 5), 0] += np.sign(s.S[near & (y < 5), 0]+1e-9)*.9; s.t0 = 23+10*g.random(n)+5*(y/26); s.du = g.uniform(13, 16, n); s.t0 = np.minimum(s.t0, HIT-1-s.du); s.s0 = g.uniform(.17, .30, n)*(1+.02*y); s.s1 = 5.6*px*g.uniform(.95, 1.2, n); s.tilt = g.uniform(-1.1, 1.1, (n, 3)); s.pic = g.integers(0, len(I), n); s.spin = g.choice([-1, 1], n, p=[.2, .8])*g.uniform(1.2, 2.6, n)
        q = 6.; k = q/WIDE; s.words = [(Word(t, .36*k, depth=.03), np.float32([0, q, (.5-v)*16/9*k]), at) for t, v, at in X.get('says', [])]
    def text(s, H):
        """The flat things of the last picture, as masks in the size of the film."""
        if getattr(s, 'H', 0) == H: return
        s.H = H; W = int(round(H*ASP)); k = W/1080; A = 2
        def put(t, face, size, y, spread=0.): f = ImageFont.truetype(TTF % face, int(round(size*k*A))); im = Image.new('L', (W*A, H*A), 0); d = ImageDraw.Draw(im); w = d.textlength(t, font=f); d.text(((W*A-w)/2, y*k*A), t, font=f, fill=255, anchor='ls'); return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)/255
        s.t_name = put('PurpleHat Events', 'ExpandedSemiBold', 50, 1052); s.t_line = put('We compose experiences.', 'ExpandedMedium', 34, 1112); q = s.X.get('ask', ['See you', 'in 2027?']); s.t_ask = [put(t, 'ExpandedSemiBold', 88, 430+i*97) for i, t in enumerate(q)]; f = ImageFont.truetype(TTF % 'ExpandedSemiBold', int(54*k*A)); t = 'DM us your date'; bw = ImageDraw.Draw(Image.new('L', (8, 8))).textlength(t, font=f)/A+116*k; s.bw = bw; im = Image.new('L', (W*A, H*A), 0); ImageDraw.Draw(im).text((W*A/2, 1349*k*A), t, font=f, fill=255, anchor='ms'); s.t_btn = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)/255; im = Image.new('L', (W*A, H*A), 0); ImageDraw.Draw(im).rounded_rectangle(((W-bw)/2*A, (1330-59)*k*A, (W+bw)/2*A, (1330+59)*k*A), radius=59*k*A, fill=255); s.b_btn = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)/255
        z = s.k*k; Mx = np.float32([[z, 0, MX*k-s.c[0]*z], [0, z, MY*k-s.c[1]*z]]); fit = lambda m: cv2.warpAffine(cv2.GaussianBlur(np.float32(m), (0, 0), .5/z), Mx, (W, H), flags=cv2.INTER_LINEAR); s.m_st, s.m_dt = fit(s.M[..., 2]/255.), fit(np.clip(s.M[..., 0]/255.-s.M[..., 2]/255., 0, 1)); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x/W-.5)*1.0, (y/H-.43)*1.35); s.bg = DARK*(1+1.6*np.exp(-(r/.42)**2))[..., None]
    def picture(s, f, H, K=12, only=None):
        W = int(round(H*ASP)); s.text(H); t_ = f-s.a; F = np.zeros((H, W, 3), np.float32); fx = W*WIDE*(1+(DOOR-1)*(1-smooth(t_/10.)) if t_ > 0 else 1.); cx, cy = W/2-.5, H/2-.5; J = lambda i, b: sum(((i//b**q) % b)/b**(q+1) for q in range(8)); K1 = int(2.5*K) if t_ < HIT else (K if t_ < HIT+10 else 1); R = np.float32([[1, 0, 0], [0, 0, -1], [0, 1, 0]]); B = np.zeros((H, W, 7), np.float32)
        for i in range(K1):
            t = max(0., t_+((i+.5)/K1-.5)*SHUT); G = s.bg.copy(); jx, jy = (J(i+1, 2)-.5, J(i+1, 3)-.5) if K1 > 1 else (0, 0)
            if t < HIT+11:
                u = np.array([inout((t-a)/d) for a, d in zip(s.t0, s.du)]); v = 1-u; S = s.S-np.float32([0, .055*t+.9*(1-math.exp(-t/5.)), 0]); an = s.spin*v*(1-v)*1.9; d = (S-s.T)*v[:, None]; ca, sa = np.cos(an), np.sin(an); P = s.T+np.stack([d[:, 0]*ca-d[:, 2]*sa, d[:, 1], d[:, 0]*sa+d[:, 2]*ca], 1); pop = 1+.16*math.exp(-max(0, t-HIT)/3.)*(t >= HIT); beat = 1+.42*max([math.exp(-(t-q)/2.6)*min(1., (t-q)/.5) if t > q else 0. for q in (6, 12, 18)]); h = (s.s0*v*beat+s.s1*u*pop)/2*2; ti = s.tilt*v[:, None]*(1+.02*t); a, b, c = ti.T; ca, sa, cb, sb, cc, sc = np.cos(a*.5), np.sin(a*.5), np.cos(b), np.sin(b), np.cos(c*.35), np.sin(c*.35)
                X = np.stack([cb*cc, sb*cc, sc], 1)*h[:, None]*.5; Y = np.stack([-sc*cb+sa*sb*.3, sa, cc*ca], 1); Y /= np.linalg.norm(Y, axis=1, keepdims=True); Y = Y*h[:, None]*.5*16/9; m = np.array([smooth((t-HIT-1-6*x)/4.) for x in s.fx_]); order = np.argsort(-P[:, 1]); far = order[P[order, 1] >= 6.]; close = order[P[order, 1] < 6.]; o = np.zeros(3, np.float32); a_ = [np.float32(q) for q in (P, X, Y)]
                pic.tiles(*a_, s.pic, np.float32(m), s.col, far, R, o, fx, cx+jx, cy+jy, G, *s.A, 60.)
                for w, L, at in s.words:
                    k = out3((t-at)/4.); q = 1-smooth((t-35)/7.)
                    if t < at or q <= 0: continue
                    V = w.V*(1+.5*(1-k))*(.6+.4*q)+L+np.float32([0, 9*(1-q), 0]); Q = np.zeros_like(V); pic.project(V, R, o, fx, cx+jx, cy+jy, Q); pic.solid(Q, np.concatenate([w.N, np.float32(V)], 1), w.F, B, W, H); pic.letters(B, G, o, WHITE, 1., .35, np.float32([[-3, 2, 5, 1.]]), .1, min(1., q*1.4))
                pic.tiles(*a_, s.pic, np.float32(m), s.col, close, R, o, fx, cx+jx, cy+jy, G, *s.A, 60.)
            k = smooth((t-HIT-6)/4.)
            if k > 0: E = s.bg*(1-s.m_st[..., None])+WHITE*s.m_st[..., None]; E = E*(1-s.m_dt[..., None])+DOT*s.m_dt[..., None]; G = G*(1-k)+E*k
            F += G/K1
        t = float(t_); over = lambda F, m, c, a: F+(np.float32(c)-F)*(m*a)[..., None]; k = W/1080; move = lambda m, dy: cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, dy*k]]), (W, H)) if abs(dy) > .01 else m
        for m, at, c in ((s.t_name, NAME, WHITE), (s.t_line, NAME+5, lin('#7FA8FF'))):
            u = out3((t-at)/9.); F = over(F, move(m, 16*(1-u)), c, u) if u > 0 else F
        for i, m in enumerate(s.t_ask): u = out3((t-ASKS-4*i)/9.); F = over(F, move(m, 34*(1-u)), WHITE, u) if u > 0 else F
        u = clamp((t-BTN)/9.); z = (1+2.5*(u-1)**3+1.5*(u-1)**2) if u > 0 else 0
        if z > 0:
            z *= 1-.075*(math.exp(-(t-PRESS)/2.6) if t >= PRESS else 0); Mz = np.float32([[z, 0, 540*k*(1-z)], [0, z, 1330*k*(1-z)]]); b, x = [cv2.warpAffine(m, Mz, (W, H), flags=cv2.INTER_LINEAR) for m in (s.b_btn, s.t_btn)]
            for e, l in ((0, 9), (4, 6)):
                v = (t-PRESS-e)/15.
                if 0 < v < 1: q = out3(v)*46*k; im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).rounded_rectangle(((W-s.bw)/2-q, (1330-59)*k-q, (W+s.bw)/2+q, (1330+59)*k+q), radius=59*k+q, outline=255, width=max(1, int(l*k*(1-v*.5)))); F = over(F, np.asarray(im, np.float32)/255, WHITE, 1-v)
            F = over(over(F, b, WHITE, 1.), x, lin('#2A0D6E'), 1.)
        return F
