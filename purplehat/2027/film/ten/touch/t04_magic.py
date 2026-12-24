"""252-336: a bowl of black liquid that feels a magnet. The hand hovers and never touches; under it a crown of spikes grows and follows the fingers. They close: a smooth drop. They open: it springs."""
from ten.touch.things import *
from ten.touch.hand import turned as turned_hand
A = START['t04_magic']; BOUNCES = (4, 1); TREE = True; RB = 11.; SHUT, SPRING = 42, 56; Z0 = 3.0
def close_(t): return smooth(ramp(t, 32, SHUT))*(1-back(ramp(t, SPRING-1, SPRING+5), 1.4)) if t < SPRING+5 else 0.
def pose_(t): b = blend(HOVER, dict(HOVER, I=(2, 14, 8, 9), M=(2, 14, 9, 1), R=(2, 15, 9, -6), P=(-2, 14, 9, -14), T=(0, 8, 6, 10)), smooth(ramp(t, SPRING, SPRING+6))); w = lambda i: 5*math.sin(t*.30+i*1.1)*(1-close_(t)); q = {k: ((v[0]+w(i), v[1]+.8*w(i), v[2], v[3]) if k in 'IMRP' else v) for i, (k, v) in enumerate(b.items())}; return blend(q, dict(FIST, W=HOVER['W']), .92*max(min(close_(t), 1.08), -.12))
def where_(t):
    u = 1-out3(ramp(t, -4, 16)); o = in2(ramp(t, 74, 84)); a = 24+9*math.sin(t*.07); r = turned_hand(a, -7-10*u, 5*math.sin(t*.09+1)); c = r.to_3x3() @ Vector((.4, 4.2, 0)); return Matrix.Translation((.8*math.sin(t*.075)-c.x+10*u, .8*math.cos(t*.06)-c.y+4*u, 12.0+.5*math.sin(t*.11)+.4*close_(t)+13*u+10*o-c.z)) @ r
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(38); world('#10236E', '#05061C', .5); vl = principled('t-velvet', '#1C1470', rough=.9, spec=.1, sheen=.7, sheen_tint='#5A7BFF'); mesh_obj('table', [(-160, -160, 0), (160, -160, 0), (160, 200, 0), (-160, 200, 0)], [(0, 1, 2, 3)], vl, False)
    turned_('bowl', [(0, .2), (7, .2), (9.5, 1.0), (RB+.1, Z0-.6), (RB+.25, Z0+.55), (RB+.45, Z0+.75), (RB+.85, Z0+.75), (RB+1.0, Z0+.5), (RB+.75, Z0-.8), (10.2, .6), (8, 0), (0, 0)], goldish(.14), 160)
    # the liquid
    n = 400; q = np.linspace(-RB, RB, n); X, Y = np.meshgrid(q, q); rad = np.hypot(X, Y); ok = rad < RB+.08; idx = -np.ones((n, n), int); idx[ok] = np.arange(ok.sum()); Q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); Q = Q[(Q >= 0).all(1)]; P = np.stack([X[ok], Y[ok]], 1); rad = rad[ok]
    pi = 1.42; I, J = np.meshgrid(np.arange(-12, 13), np.arange(-14, 15)); L = np.stack([(I+.5*(J % 2)).ravel()*pi, J.ravel()*pi*.866], 1); L = L[np.hypot(*L.T) < RB-1.2]; from scipy.spatial import cKDTree; dn, near = cKDTree(L).query(P); JP, JR = [None]*2, None
    def tips(t):
        p = pose_(t); M = np.array(where_(t)); out = [(M @ np.r_[pad_point(p, k)[0], 1])[:3] for k in 'IMRPT']; c = (M @ np.array([.4, 1.2, -1.6, 1]))[:3]; return np.array(out), c
    def field(t, X_):
        tp, c = tips(t); cl = max(min(close_(t), 1.), 0); g = lambda p, s, a: a*np.exp(-((X_-p[:2])**2).sum(1)/s**2)*math.exp(-max(p[2]-8.5, 0)/7.); f = sum(g(p, 2.1, .62) for p in tp[:4])+g(tp[4], 1.9, .5)+g(c, 3.6, .95); return np.minimum(f, 1.15), tp.mean(0), cl
    def V(t):
        S, mid, cl = field(t, L); gr = smooth(ramp(t, 0, 14)); sp = settle(t, SPRING+2, .75, 5., .55) if t > SPRING+2 else 0; amp = np.clip(S-.20, 0, 1)*6.2*gr*(1-cl)*(1+sp)*(1+.05*np.sin(t*1.3+np.arange(len(L)))); a = amp[near]; w = .36+.05*a; h = a*np.exp(-(dn/w)**1.32); S2, _, _ = field(t, P); h = h+S2*.75*gr*(1-cl)+cl*2.9*np.maximum(1-((P-mid[:2]*.6)**2).sum(1)/3.5**2, 0)**.75*(1-.06*math.sin(t*.9))+.02*np.sin(rad*2.2-t*.5)
        h = h*np.clip((RB-.6-rad)/2., 0, 1)**.7; men = .22*np.exp(-(RB-rad)/.35); d = L[near]-mid[:2]; lean = d/np.maximum(np.linalg.norm(d, axis=1), 1.)[:, None]*(.17*np.clip(h-.4, 0, 9))[:, None]*(1-cl); return np.c_[P+lean, Z0+h+men]
    me = bpy.data.meshes.new('fluid'); me.from_pydata(V(T_(FR[0])).tolist(), [], Q.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(principled('t-ferro', '#04050C', rough=.07, spec=.9, coat=1., coat_rough=.02)); o = link(bpy.data.objects.new('fluid', me)); shape_anim(o, FR, [V(T_(f)) for f in FR])
    Hand(FR, lambda f: pose_(T_(f)), lambda f: where_(T_(f)), 3, sleeve=44.)
    # a ring of white light above, gold from one side, blue from the other
    rg = tube('ring', [(19*math.cos(b), 3+19*math.sin(b), 44) for b in np.linspace(0, 2*math.pi, 90)], 1.5, emission('t-ringlight', '#F4F7FF', 24.), 14, 2); rg.visible_camera = False; rg.visible_diffuse = False; a_ = area('top', (0, 3, 46), (0, 0, 4), 40, 20000., '#EEF3FF'); a_.visible_glossy = False
    area('gold', (44, 30, 24), (0, 0, 5), 7, 30000., '#FFB25A', 24); area('blue', (-46, 12, 20), (0, 0, 5), 16, 40000., '#2D6BFF', 44); area('warm', (-20, -44, 30), (2, 2, 9), 9, 14000., '#FFD2A0'); area('back', (0, 70, 26), (0, 10, 4), 50, 60000., '#2A55FF', 12)
    global WHERE; WHERE = dict(bowl=(o, (0, 0, Z0)))
    pc = path_cam([(-3, (12., -24., 15.), (2., 0., 9.), 10., 36, 7.), (8, (4., -29., 11.), (.6, 0., 6.4), 3., 36, 7.), (24, (-14., -26., 9.5), (0., 0., 5.8), -4., 36, 7.), (42, (-24., -15., 11.5), (0., 0., 5.8), -5., 36, 7.), (56, (-21., -23., 15.), (0., 0., 5.0), 0., 36, 7.), (72, (-6., -27., 20.), (0., 0., 4.), 5., 36, 7.), (87, (0., -9., 25.), (0., 0., 4.), 9., 36, 7.)])
    def fn(f): t = T_(f); k = pc(t); tp, c = tips(max(t, 6)); k['focus'] = (0, -1.5, 5.2); k['at'] = (k['at'][0]+.2, k['at'][1], k['at'][2]-2.2); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.16, thr=1.1, vig=.16, contrast=1.10, sat=1.04)
