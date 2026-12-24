"""560-704: a pane of the glasshouse, misted by the warm room, rain on it. The drops run down and wipe the mark clear: behind it the light is on. At the end the rain is over and the sun is back."""
from ten.planb.things import *
import cv2
from scipy.ndimage import gaussian_filter
A = START['p06_mark']; BOUNCES = (5, 2); D0 = 60.; LENS = 50.; HH = D0*18/LENS; HW = HH*.5625; TW_, TH_ = 1080, 1920                     # the pane fills the picture; one texel a pixel
MX, MY, MK = 540., 800., 500./439.                                                       # the mark: middle and scale, in pixels
CLEAR = 146
def ways():
    """Every stroke of the mark is the way of one or two drops: points in pixels, first frame, frames."""
    J = json.load(open(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'type', 'mark.json'))); return J
def mark_mask():
    """The mark as a picture, white on black, and for each pixel the moment at which a drop has passed it."""
    from phe3d.core import LOGO, L; import json as js; k = MK*439./LOGO['width'] if False else 500./LOGO['width']; X = lambda p: np.array([(p[0]-LOGO['width']/2)*k+MX, (p[1]-LOGO['height']/2)*k+MY]); T = np.full((TH_, TW_), 1e6, np.float32); R = LOGO['w']/2*k; heads = []; Y_, X_ = np.mgrid[:TH_, :TW_].astype(np.float32)
    order = sorted(LOGO['strokes'], key=lambda s: min(p[0] for p in s['pts']))
    for i, s in enumerate(order):
        P = np.array([X(p) for p in s['pts']], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.arange(0, d[-1], 1.5); Q = np.stack([np.interp(q, d, P[:, c]) for c in (0, 1)], 1); t0 = 8+4.5*i; dur = max(9., d[-1]/34.); tt = t0+dur*(q/d[-1])**.9
        for (x, y), t in zip(Q[::2], tt[::2]):
            x0, x1, y0, y1 = int(x-R-3), int(x+R+4), int(y-R-3), int(y+R+4); b = (X_[y0:y1, x0:x1]-x)**2+(Y_[y0:y1, x0:x1]-y)**2 < (R+.5)**2; T[y0:y1, x0:x1][b] = np.minimum(T[y0:y1, x0:x1][b], t)
        heads.append((Q, tt, R))
    for i, d in enumerate(LOGO['dots']): x, y = X((d['x'], d['y'])); r = LOGO['rd']*k; T[(X_-x)**2+(Y_-y)**2 < r*r] = 36+3*i
    return T, heads
class Pane:
    """The water on the glass: height (for the bump) and mist, painted anew for every frame."""
    def __init__(s):
        g = np.random.default_rng(21); s.T, s.heads = mark_mask(); s.keep = gaussian_filter((s.T < 1e5).astype(np.float32), 26); n = 5200; s.x, s.y = g.uniform(0, TW_, n), g.uniform(0, TH_, n); s.r = np.clip(g.lognormal(1.05, .55, n), 1.2, 15); s.t0 = np.where(g.random(n) < .4, -99, g.uniform(-10, 70, n)); far = s.keep[np.clip(s.y.astype(int), 0, TH_-1), np.clip(s.x.astype(int), 0, TW_-1)]; s.big = far < .02; s.fog = gaussian_filter(g.normal(0, 1, (TH_, TW_)), 60); s.fog /= s.fog.std(); s.fine = gaussian_filter(g.normal(0, 1, (TH_, TW_)), 1.1); s.fine /= s.fine.std()
        # runners: big drops that slide down in jerks and leave a clean lane
        s.run = []
        for i in range(24):
            low = i > 13; x = g.uniform(60, 1020) if low else (g.uniform(14, 150) if i % 2 else g.uniform(930, 1066)); t0 = g.uniform(-50, 100); v = g.uniform(7, 19); w = gaussian_filter(np.cumsum(g.normal(0, 1., 500)), 7); w -= np.linspace(w[0], w[-1], 500); y0 = g.uniform(1480, 1660) if low else g.uniform(-60, 1300); st = np.maximum(gaussian_filter(np.maximum(g.normal(.8, 1., 300), 0), 2.5), .05); s.run.append((x, y0, t0, np.r_[0, np.cumsum(st*v)], w*.7, g.uniform(6., 11.)))
    def paint(s, t):
        H = np.zeros((TH_, TW_), np.float32); W = np.zeros((TH_, TW_), np.float32)                    # height, wiped
        def blob(x, y, rx, ry, h=1.):
            x0, x1, y0, y1 = max(0, int(x-rx-1)), min(TW_, int(x+rx+2)), max(0, int(y-ry-1)), min(TH_, int(y+ry+2))
            if x1 <= x0 or y1 <= y0: return
            Y, X = np.mgrid[y0:y1, x0:x1]; q = 1-((X-x)/rx)**2-((Y-y)/ry)**2; b = np.sqrt(np.clip(q, 0, 1))*min(rx, ry)*h; np.maximum(H[y0:y1, x0:x1], b, out=H[y0:y1, x0:x1])
        lanes = np.zeros((TH_, TW_), np.float32)
        for x, y0, t0, S, w, r in s.run:
            if t < t0: continue
            q = min(t-t0, 298.); i = int(q); y1 = y0+S[i]+(S[i+1]-S[i])*(q-i); yy = np.arange(max(0, y0), min(y1, TH_-1), 3.); xx = x+w[np.clip((yy/4).astype(int), 0, 499)]*3
            for a, b in zip(xx, yy): cv2.circle(lanes, (int(a), int(b)), max(2, int(r*(.42+.16*math.sin(b*.05+x)))), float(np.clip(1-(y1-b)/520., .12, .85)), -1)
            for a, b in list(zip(xx, yy))[::14]: hh = hash1(int(b), int(x)); hh > .35 and blob(a+(hh-.7)*7, b, 1.6+3.4*hh, 1.8+4.*hh)
            if y1 < TH_+30: blob(x+w[min(499, int(max(y1, 0)/4))]*3, y1, r, r*1.45)
        lanes = cv2.GaussianBlur(lanes, (0, 0), 2.2); c = np.clip((t-s.T)/1.2+.5, 0, 1)*np.float32(1); c = cv2.GaussianBlur(c, (0, 0), 1.0); W = np.maximum(lanes, c)
        ok = (s.t0 < t) & s.big; free = lanes[np.clip(s.y.astype(int), 0, TH_-1), np.clip(s.x.astype(int), 0, TW_-1)] < .3
        for x, y, r in zip(s.x[ok & free], s.y[ok & free], s.r[ok & free]): blob(x, y, r, r*1.08, .9)
        for Q, tt, R in s.heads:                                                              # the drops that write
            if tt[0]-4 < t < tt[-1]+10: e = np.interp(t, tt, np.arange(len(tt))); x, y = Q[int(e)]; f = 1-smooth(ramp(t, tt[-1], tt[-1]+9)); f > .05 and blob(x, y, R*1.06*f, R*1.18*f, .55)
        edge = cv2.GaussianBlur(c, (0, 0), 5.); H = np.maximum(H, np.clip(edge*(1-c)*4, 0, 1)*2.2*(c.max() > 0)*(1-smooth(ramp(t, 114, 128)))); return cv2.GaussianBlur(H, (0, 0), .7), np.clip(W, 0, 1), H > .6, c
def sheet_mat(img, bg_):
    """The pane: what stands behind it is a painted, soft picture; water bends it (looked up at a shifted place), mist hides it."""
    m = bpy.data.materials.new('g-wetpane'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t = N('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'; K(N('ShaderNodeTexCoord').outputs['UV'], t.inputs[0]); e, g, x, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); K(t.outputs[0], e.inputs[0]); K(e.outputs[0], o.inputs[0]); return m
def dawn_():
    im = cv2.imread(os.path.join(os.path.dirname(__file__), 'dawn.jpg'))[..., ::-1].astype(np.float32)/255; im = cv2.resize(im, (TW_, TH_), interpolation=cv2.INTER_CUBIC); return np.clip(im, 0, 1)**2.2
def lamp_room():
    """What is behind the pane, out of focus: bulbs, candles, the white table, blue chairs. (h, w, 3), linear, as bright as the light is."""
    g = np.random.default_rng(6); im = np.zeros((TH_, TW_, 3), np.float32); y = np.linspace(0, 1, TH_)[:, None]; im += np.array([1.0, .56, .22])*(.30+.22*np.exp(-((y-.50)/.20)**2))[..., None]; L_ = []
    def disc(x, yy, r, c, a=1.):
        q = np.zeros((TH_, TW_), np.float32); cv2.circle(q, (int(x), int(yy)), int(r), 1., -1, cv2.LINE_AA); q = cv2.GaussianBlur(q, (0, 0), 3.5); e = np.clip(q-cv2.GaussianBlur(q, (0, 0), 9)*.35, 0, 1); im[:] += (q*.75+e*.5)[..., None]*np.array(c)*a
    for row, (y0, dip, n, r) in enumerate(((110, 100, 9, 54), (20, 60, 12, 34))):
        for i in range(n): u = (i+.5)/n; disc(-40+1160*u+row*20, y0+dip*4*u*(1-u), r, (2.1, 1.30, .55), .75-.12*row)
    white = np.zeros((TH_, TW_), np.float32); cv2.fillPoly(white, [np.array([(60, 1920), (300, 1440), (780, 1440), (1020, 1920)])], 1.); white = cv2.GaussianBlur(white, (0, 0), 28)[..., None]; im = im*(1-white*.8)+white*np.array([1.25, .92, .58])*.95
    for x, yy, s_ in ((40, 1500, 1.), (1040, 1500, 1.), (200, 1430, .6), (880, 1430, .6)): q = np.zeros((TH_, TW_), np.float32); cv2.ellipse(q, (x, yy), (int(110*s_), int(190*s_)), 0, 180, 360, 1., int(26*s_), cv2.LINE_AA); q = cv2.GaussianBlur(q, (0, 0), 14)[..., None]; im = im*(1-q)+q*np.array([.03, .14, .85])
    for x, yy, r in ((540, 1590, 48), (462, 1500, 32), (616, 1490, 28), (548, 1446, 22)): disc(x, yy, r, (2.8, 1.75, .75))
    return im
_BG = {}
def picture_(P, t):
    """One frame of the pane as a finished picture, linear."""
    if 'a' not in _BG: _BG['a'] = lamp_room(); _BG['s'] = cv2.GaussianBlur(_BG['a'], (0, 0), 22); d_ = dawn_(); _BG['d'] = [cv2.GaussianBlur(d_, (0, 0), q) for q in (46, 14)]
    sun = smooth(ramp(t, 116, 134)); r_ = smooth(ramp(t, 128, 144)); a = _BG['a']*(1-sun)+(_BG['d'][0]*(1-r_)+_BG['d'][1]*r_)*sun; soft = _BG['s']; H, W, D, C = P.paint(t); gy, gx = np.gradient(H); Y, X = np.mgrid[:TH_, :TW_].astype(np.float32); drop = np.clip(H/2.2, 0, 1)
    sway = 10*math.sin(t*.05); lens = cv2.remap(a, np.clip(X-gx*330*drop+sway, 0, TW_-1).astype(np.float32), np.clip(Y-gy*420*drop, 0, TH_-1).astype(np.float32), cv2.INTER_LINEAR)                                                            # a drop turns the room upside down
    mist = np.array([.026, .125, .80])*(1+.10*P.fog[..., None])+np.array([.012, .02, .05])*P.fine[..., None]*.5; mist = mist*(.80+.35*Y[..., None]/TH_); lu = np.clip((soft-np.array([.55, .31, .12]))[..., :1]*.85, 0, 1); mist = mist*(1-.92*lu)+np.array([1.45, .90, .22])*lu*.60; clr = smooth(ramp(t, 116, 140)); W = np.maximum(W, clr); C = C*(1-smooth(ramp(t, 114, 130)))
    w = W[..., None]; out = mist*(1-w)+a*w*1.0; hot = np.maximum(C, 0)[..., None]; out = out*(1-hot)+(a*.16+np.array([1.05, 1.0, .90])*.92)*hot; d = drop[..., None]; dk = 1-.55*np.clip(np.hypot(gx, gy)*1.1-.35, 0, 1)[..., None]*d; out = out*(1-d*.92)+(lens*.80+np.array([.10, .24, .62])*.35)*dk*d*.92; L_ = np.clip(-(gx*.55+gy*.83)*1.15-.55, 0, 1)*drop; out += (L_**2)[..., None]*np.array([.9, 1.1, 1.5])*1.5; G2 = np.clip((gx*.4+gy*.9)-.75, 0, 1)*drop; out += G2[..., None]*np.array([1.5, .95, .45])*.9*(1-.5*sun)
    return np.clip(out, 0, 12).astype(np.float32)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(LENS); world('#0A1E7A', None, .5); P = Pane(); im = bpy.data.images.new('pane', TW_, TH_, alpha=False, float_buffer=True, is_data=True); q4 = np.ones((TH_, TW_, 4), np.float32); k = 1.10; o = mesh_obj('pane', [(-HW*k, 0, -HH*k), (HW*k, 0, -HH*k), (HW*k, 0, HH*k), (-HW*k, 0, HH*k)], [(0, 1, 2, 3)], sheet_mat(im, None), False); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32))
    def each(f): q4[..., :3] = picture_(P, float(T_(f)))[::-1]; im.pixels.foreach_set(q4.ravel()); im.update()
    global WHERE; WHERE = dict(mid=(o, (0, 0, 0)))
    def fn(f): t = T_(f); q = 1.05*D0*mix(1.0, .952, smooth(ramp(t, 0, 144))); return dict(loc=(.5*math.sin(t*.02), -q, 0), at=(.5*math.sin(t*.02), 0, 0), roll=0., lens=LENS, fstop=11., focus=(0, 0, 0))
    Cam(cam, fn, FR); return each, lambda f: dict(bloom=.12, vig=.14, contrast=1.05, sat=1.03, ev=0.)
