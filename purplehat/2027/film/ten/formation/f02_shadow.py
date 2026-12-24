"""96-192: a bare plateau with standing stones, knee to man high. Their long shadows are a tangle. The sun climbs, the shadows turn and shorten.
192-288: for one bar every shadow fits. The lens stands exactly above: 2 June.
The stones are solved backwards: the letters are cut into strips along the shadow's direction; at the sunward end of every strip stands a stone just as high as its shadow has to be long, and its upper edge is cut so that the shadow ends on the outline of the letter."""
from ten.formation.rock import *
from PIL import ImageFont
A, D_ = START['f02_shadow'], START['f03_date']; BOUNCES = (3, 2); CX, CY = C_DATE; FIT = 208; PHI, EL = 38., 37.          # the frame at which it fits; where the shadows point then, how high the sun stands
W_ = 1440.; TOPZ = 2750.; YC = -150.                                                         # width of "June"; the lens above; the middle of the picture against the middle of the word
def letters_mask(res=.5):
    """The date as a picture: (mask with y up, x0, y0, cm per pixel)."""
    f = ImageFont.truetype('/opt/phe/ttf/AnekLatin-ExpandedExtraBold.ttf', 1000); k = W_/f.getlength('June'); px = int(1000*k*res); F_ = ImageFont.truetype('/opt/phe/ttf/AnekLatin-ExpandedExtraBold.ttf', px); w, h = int((W_+200)*res), int(1500*res); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); lead = int(px*.80); y0 = int(h*.5+px*.72)
    d.text((100*res, y0), 'June', font=F_, fill=255, anchor='ls'); d.text((100*res, y0-lead), '2', font=F_, fill=255, anchor='ls'); return np.asarray(im)[::-1] > 127, -w/2/res, -h/2/res, 1/res
def solve(seed=4):
    """Strips -> stones: [(u, a, b)], u across, a and b along the shadow: where it begins and ends."""
    m, x0, y0, c = letters_mask(); ph = math.radians(PHI); d = np.array([math.cos(ph), math.sin(ph)]); e = np.array([-d[1], d[0]]); g = np.random.default_rng(seed); st = 4.; V = np.arange(-1300, 1300, 2.); act, out = [], []
    for u in np.arange(-1300, 1300, st):
        p = u*e+V[:, None]*d; i = ((p[:, 0]-x0)/c).astype(int); j = ((p[:, 1]-y0)/c).astype(int); ok = (i >= 0) & (j >= 0) & (i < m.shape[1]) & (j < m.shape[0]); r = np.zeros(len(V), bool); r[ok] = m[j[ok], i[ok]]; q = np.diff(np.r_[0, r.astype(int), 0]); I = [(V[s], V[t-1]+2.) for s, t in zip(np.nonzero(q > 0)[0], np.nonzero(q < 0)[0])]; new = []; used = set()
        for a in act:
            hit = [k for k, (s, t) in enumerate(I) if s < a['b'][-1] and t > a['a'][-1]]; full = (len(a['u'])-1)*st >= a['w']
            if len(hit) == 1 and hit[0] not in used and not full and sum(1 for o in act if I[hit[0]][0] < o['b'][-1] and I[hit[0]][1] > o['a'][-1]) == 1 and abs(I[hit[0]][0]-a['a'][-1]) < 26 and abs(I[hit[0]][1]-a['b'][-1]) < 26: k = hit[0]; used.add(k); a['u'].append(u); a['a'].append(I[k][0]); a['b'].append(I[k][1]); new.append(a)
            else:
                if full and len(hit) == 1: k = hit[0]; a['u'].append(u); a['a'].append(I[k][0] if abs(I[k][0]-a['a'][-1]) < 26 else a['a'][-1]); a['b'].append(I[k][1] if abs(I[k][1]-a['b'][-1]) < 26 else a['b'][-1])          # closes flush with the next
                out.append(a)
        for k, (s, t) in enumerate(I):
            if k not in used: new.append(dict(u=[u], a=[s], b=[t], w=g.uniform(34, 66)))
        act = new
    out += act; S = []
    for s in out:
        u, a, b = (np.array(s[k], float) for k in 'uab')
        if len(u) < 2: u = np.r_[u, u+st]; a = np.r_[a, a]; b = np.r_[b, b]
        L_ = (b-a).mean(); n = 1 if L_ < 95 else int(g.choice([1, 2], p=[.35, .65])) if L_ < 210 else int(g.choice([1, 2, 3], p=[.25, .45, .3])); cut = np.sort((np.arange(1, n)/n)+g.uniform(-.13, .13, n-1)); c_ = np.r_[0, cut, 1]
        for i in range(n): S.append((u, a+(b-a)*c_[i], a+(b-a)*c_[i+1]+(16. if i < n-1 else 0.), i == 0))
    return S, d, e
def stone(u, a, b, d, e, k, mat, first=True):
    from mathutils import noise as mn
    g = np.random.default_rng(100+k); U = np.linspace(u[0], u[-1], max(4, int((u[-1]-u[0])/5)+1)); a, b = np.interp(U, u, a), np.interp(U, u, b); tn = math.tan(math.radians(EL)); vc = 3.; h = np.maximum(b-a-vc, 1.)*tn; T = np.minimum(np.maximum((b-a)*g.uniform(.42, .68), 14.), g.uniform(48, 78)); nf, nb = 9, 11; R = []; mid = (U[0]+U[-1])/2; hm = h.max()
    for i in range(nf+1): z = i/nf; bl = math.sin(math.pi*min(1, z*1.02))*.6+.4*(1-z); R.append((np.full(len(U), vc*z)-bl*g.uniform(4, 9)*(1. if first else .2)*(.4+.6*np.abs(np.sin(U*.05+k)))*(1-z)**.5, h*z, z))
    for i in range(1, nb+1): v = i/nb; z = np.minimum(h*(1-v**2.6), h-1.10*(T*v)*tn); z = np.maximum(z, 0) if i < nb else 0*z; R.append((vc+T*v, z, 1-v))
    P = []
    for j, (v, z, q) in enumerate(R):
        for i in range(len(U)):
            x = U[i]+(U[i]-mid)*.16*(1-min(1, z[i]/max(hm, 1)))**1.4; w = v[i]; c = Vector((x*.05, w*.05+k*7., z[i]*.05)); low = 1-min(1., z[i]/max(h[i], 1)); s = 3.4*low**.4
            if j != nf: x += s*mn.noise(c*1.3)*1.5; w += s*mn.noise(c*1.3+Vector((9, 2, 4)))*1.6-(1.2+1.6*mn.noise(c*3))*(j < nf)
            p = x*e+(a[i]+w)*d; P.append((CX+p[0], CY+p[1], z[i]-(3. if j in (0, nf+nb) else 0)))
    n = len(U); r = len(R); F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(r-1) for i in range(n-1)]+[tuple(j*n for j in range(r)), tuple(j*n+n-1 for j in reversed(range(r)))]; return P, F
def where(f): u = .47*smooth(ramp(f, 96, 198))**.85+.53*smooth(ramp(f, 194, FIT)); return (PHI+180-34*(1-u)+.004*(f-FIT) if f < 266 else PHI+180+46*in2(ramp(f, 266, 330))), (4.2+(EL-4.2)*u if f < 266 else EL+38*in2(ramp(f, 266, 330)))
def field():
    S, d, e = solve(); m = granite('g-stones', streak=.45, crack=0); parts, n = [], 0
    for k, (u, a, b, fi) in enumerate(S):
        if (b-a).max() < 7: continue
        P, F = stone(u, a, b, d, e, k, m, fi); parts.append((P, F, 0)); n += 1
    o = merged('stones', parts, [m]); o.data.set_sharp_from_angle(angle=math.radians(46)); print('stones', n, 'highest', round(max(v.co.z for v in o.data.vertices))); return o
MOOD = [(96, dict(RAY, sky=.75)), (130, MORN), (200, DAY), (330, DAY)]
def surround(horizon):
    """What lies about: loose stones and dry grass round the word, and on the horizon the hills."""
    m = granite('g-loose', streak=.5, crack=0); scatter(m, [(CX-690, CY+640, 74), (CX-560, CY+760, 42), (CX+610, CY+560, 118), (CX+760, CY+430, 48), (CX+300, CY+900, 60), (CX-740, CY-820, 96), (CX-600, CY-930, 40), (CX+650, CY-960, 130), (CX+470, CY-1120, 52), (CX+90, CY-1290, 64), (CX-330, CY-1330, 88), (CX+800, CY-520, 44), (CX-820, CY+1150, 120), (CX+720, CY+1080, 86), (CX-120, CY+1230, 70), (CX-1500, CY-300, 150), (CX-1900, CY+500, 210), (CX-1350, CY+700, 90)])
    g = np.random.default_rng(3); st = principled('g-grass', '#A98647', rough=.8, spec=.1); grass([(CX+x, CY+y, -1) for x, y in ((-640, 560), (-500, 690), (520, 470), (680, 660), (-660, -740), (560, -860), (400, -1030), (-250, -1240), (640, -180), (150, 820), (-80, 1140), (730, -430), (520, -120), (430, -330), (300, -420), (-820, 80))], st, h=(14, 38), n=46)
    if horizon: [hills(granite('g-far', streak=.6, crack=0, haze=('#8FB2F6', .62, .72)), CX, CY, q0, q1, n, sd, a0, a1, sz, False) for q0, q1, n, sd, a0, a1, sz in ((5600, 11000, 15, 8, 118, 160, (260, 700)), (5600, 11000, 13, 5, 203, 250, (260, 700)), (12000, 15000, 14, 3, 155, 208, (260, 520)))]
def build(F):
    FR = list(F); cam = begin(24); daytime(FR, lambda f: hours(f, MOOD), where, .45); gm = granite('g-ground'); field()
    land(gm, None, False); surround(min(FR) < 190)
    top = (CX, CY+YC, TOPZ)
    pc = path_cam([(93, (CX+1190, CY-215, 30), (CX+200, CY-285, 122), 1.5, 24, 11., (CX+700, CY-260, 70)), (120, (CX+1060, CY-300, 34), (CX+200, CY-290, 116), 0., 24, 11., (CX+640, CY-270, 70)), (146, (CX+960, CY-420, 110), (CX+100, CY-250, 60), -2., 24, 11., (CX+560, CY-270, 60)), (172, (CX+560, CY-330, 760), (CX, CY-60, 0), -2., 26, 11., (CX+100, CY-60, 40)), (200, (CX, CY+YC-60, TOPZ-120), (CX, CY+YC, 0), 0., 32, 11., (CX, CY+YC, 0)), (212, top, (CX, CY+YC+.5, 0), 0., 32, 11., (CX, CY+YC+.5, 0)), (270, (CX, CY+YC, TOPZ-60), (CX, CY+YC+.5, 0), 0., 32, 11., (CX, CY+YC+.5, 0)), (300, (CX, CY+YC, TOPZ+100), (CX, CY+YC, 0), 0., 32, 11., (CX, CY+YC, 0))])
    def fn(f): k = pc(f); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 1, 0)) if d.z < -.5 else Vector((0, 0, 1)); w = smooth((-d.z-.35)/.5); u = (Vector((0, 0, 1))*(1-w)+Vector((0, 1, 0))*w); k['up'] = tuple((u-d*u.dot(d)).normalized()); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08+.06*(1-ramp(f, 130, 190)), vig=.14, contrast=1.12, sat=1.05, ev=.75*(1-smooth(ramp(f, 110, 190))))
