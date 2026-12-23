"""350-542: the wind has it again. Up, up, until all kites stand still for a breath: seen from below, the white ones are the strokes of the PhE mark, three blue ones its dots, ours is the last. Then the lens drops down the thread."""
import json
from ten.lookup.things import *
from ten.lookup.u2_straight import AZ, EL
A = START['u7_all']; BOUNCES = (4, 2); MK = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'type', 'mark.json'))); D = 2250.; KU = 940./439.
V = Vector(dir_(76, 58)); RT = V.cross(Vector((0, 0, 1))).normalized(); UP = RT.cross(V).normalized()
def at_(x, y, d): return np.array(RT)*x+np.array(UP)*y+np.array(V)*d
def spots(step=13.6):
    """Places of the kites on the strokes of the mark, evenly spaced, one at each end."""
    out = []
    for id_, P in MK['mid'].items(): P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(round(d[-1]/step))+1); u = np.linspace(0, d[-1], n); out += [(np.interp(a, d, P[:, 0]), np.interp(a, d, P[:, 1])) for a in u]
    return [((x-219.5)*KU, -(y-79.92)*KU+262) for x, y in out], [((p['x']-219.5)*KU, -(p['y']-79.92)*KU+262) for p in MK['parts'] if p['kind'] == 'dot']
QX = at_(112., -260., 520.)                                                                 # a point of our thread; the lens goes there at the end
def ours_at(t, home): u = smooth(ramp(t, 2, 40))**.9; w = np.array([10., 30., 235.]); e = np.array([*home, D]); q = w*(1-u)+e*u; q = q+np.array([-190*math.sin(u*math.pi)*(1-u*.4), 120*math.sin(u*math.pi), 0]); return q
def lens(t):
    r = float(spline(t, [(-3, -16), (10, 9), (26, -5), (38, 0), (174, 0)])); k = dict(loc=tuple(at_(0, float(spline(t, [(-3, -60), (12, -10), (30, 0)])), float(spline(t, [(-3, -20), (30, 0), (176, 60)])))), roll=r, lens=35., fstop=11., up=tuple(UP)); a = at_(0, 0, D); k['at'] = tuple(a); k['focus'] = tuple(at_(0, 0, float(spline(t, [(-3, 220), (6, 400), (30, D)]))))
    t -= 80                                                                                 # the question and the button (ten/CTA.md) stand before the lens lets go
    if t > 92:
        u = in3(ramp(t, 92, 111.5))*.92+.08*smooth(ramp(t, 92, 111)); P0 = np.array(k['loc']); E_ = QX-np.array(V)*1.25-np.array(UP)*.0; L = P0*(1-u)+E_*u; dq = 523.*math.exp(-6.1*ramp(t, 92, 111)**1.35); u = max(0., 1-(dq-1.2)/522.); L = P0*(1-u)+E_*u; h = smooth(ramp(t, 92, 104)); aim_ = np.array(a)*(1-h)+QX*h if t < 104 else QX; dv = (aim_-L); k.update(loc=tuple(L), at=tuple(L+dv), focus=float(max(1.0, np.linalg.norm(QX-L)-.3)) if t > 100 else float(np.linalg.norm(aim_-L)), roll=70*in2(ramp(t, 94, 112)), lens=35.+15*ramp(t, 100, 112), fstop=11+8*ramp(t, 100, 112))
    return k
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); s_ = heaven(AZ, EL, 6.6, amb=.7); P = papers(); g = np.random.default_rng(12); W_, DOT = spots(); eye = lambda f: lens(T_(f))['loc']
    vs = [kite('v%d' % i, *P['white'], FR, n=56, seed=3+i, amp=.9)[0] for i in range(4)]; face = lambda q, a, b, k=1.22: pose(q, UP+RT*a, V+RT*b+UP*.10) @ Matrix.Scale(k, 4); wl = principled('k-line', '#FFFFFF', rough=.8); ln = []
    for i, (x, y) in enumerate(W_+DOT[:2]):
        blue = i >= len(W_); r = clone(vs[i % 4]) if not blue else ours('b%d' % i, FR, P, n=60, seed=20+i, amp=.9)[0]; t0 = 3+20*g.random()+(6 if blue else 0); an = math.atan2(y-262, x)+g.normal(0, .5); R_ = g.uniform(1100, 1700); z0 = g.uniform(-700, 500); M = []; pos = []
        for f in FR: t = T_(f); u = out3(ramp(t, t0-6, t0+15)); b = (bob(f, i, 5.)*(1.-.62*smooth(ramp(t, 30, 40)))); q = np.array([x+R_*math.cos(an+1.1*(1-u))*(1-u), y+R_*.9*math.sin(an+1.1*(1-u))*(1-u), D+z0*(1-u)+2.*(i%3)+(9.*(i%5)-18.)*smooth(ramp(t, 24, 38))]); sw = (1-u); M.append(face(at_(*(q+np.array(b)*[1, 1, 2])), .9*sw*math.sin(t*.3+i)+.05*math.sin(f*.21+i), .8*sw*math.cos(t*.25+i)+.10*math.sin(f*.17+2*i), 1.5 if blue else 1.22)); pos.append(q)
        for c in r.children: c.visible_shadow = 'paper' not in c.name and 'tail' not in c.name          # sheet behind sheet: every one keeps its own sun, no grit where they overlap
        bake(r, FR, M); ln.append((i, M))
    for v in vs:
        for c in v.children: c.hide_render = True
    ro, _ = ours('our', FR, P, n=100, seed=2, amp=1.2); M = []
    for f in FR: t = T_(f); u = smooth(ramp(t, 2, 40)); M.append(face(at_(*(ours_at(t, DOT[2])+np.array(bob(f, 77, 3.)))), .55*math.sin(t*.20)*(1-u)+.05*math.sin(f*.21), .5*math.sin(t*.23+1)*(1-u), 1.22+.28*u))
    bake(ro, FR, M); u = np.linspace(0, 1, 50)[:, None]
    for i, m in ln:
        if i % 7 != 3 and i < len(W_): continue
        foot = at_((W_+DOT[:2])[i][0]*.42, -2300, 900+200*g.random()); mv = lambda f, m=m, foot=foot: (lambda a: a*(1-u)+foot*u-np.array(UP)*(120*np.sin(u*math.pi)))(np.array(m[FR.index(f)] @ Vector((0, 0, -20)))); String('l%d' % i, mv(FR[0]), .05, wl if i < len(W_) else cotton('t-blue', pitch=.16), FR, eye, (.0005 if i < len(W_) else .0009), seg=5, moving=mv)
    end = at_(70., -520., -200.); u2 = np.r_[np.linspace(0, .7, 60), np.linspace(.705, 1.3, 120)][:, None]; mo = lambda f: (lambda a: np.where(u2 < 1, a*(1-u2)+QX*u2, QX+(end-QX)*(u2-1)/.3))(np.array(M[FR.index(f)] @ Vector((0, 0, -20)))); String('our-line', mo(FR[0]), .42, cotton('t-blue', pitch=.16), FR, eye, .0014, moving=mo)
    print(len(W_), 'white kites'); area('front', tuple(at_(-500, 200, -300)), tuple(at_(0, 200, D)), 900, 2.2e7, '#DCE8FF').visible_glossy = False; Cam(cam, lambda f: lens(T_(f)), FR)
    return None, lambda f: dict(bloom=.07, vig=.12, contrast=1.10, sat=1.08)
