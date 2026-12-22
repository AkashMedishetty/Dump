"""342-624. One take. White hall, full daylight. The badges stand up in the wave the hairs made; the camera follows the crest round the bend, climbing.
Then a tihai, one phrase played three times: P, h, E. Four strokes and a dot, four strokes and a dot, four strokes and ... the dot does not come.
On 450 the picture turns the right way up and goes flat: it was the mark all along, one dot short. Then we fall out of the sky to where the
film began, and on 498 the chair opens in the gap."""
from remember.world import *
PH, ST = (384, 408, 432), (0, 6, 9, 12, 18)
HIT = [p+s for p in PH for s in ST][:-1]                                                      # 384 390 393 396 402 | 408 414 417 420 426 | 432 438 441 444 (450 is the one that is missing)
CLACK, DIVE, S = 498, 482, np.array([*DOT['E'], 45.3])
lin_ = lambda t: t
def fall(f, hit, n, z0, p=1.7): return z0*(1-ramp(f, hit-n, hit)**p)
def hop(f, hit, a, w=1.0, d=2.2): x = f-hit; return a*abs(math.sin(x*w))*math.exp(-x/d) if x > 0 else 0.
# ------------------------------------------------------------------ P
UP = lambda f: float(keys(f, [(341, -12), (346, 58, in2), (380, 668, lin_)]))
CUT = (-60, 150, 300, 450, 700)
def badges(b, f):
    d = np.clip((UP(f)-b.s-4*b.jit[:, 0])/70., 0, 1); t = d-1; A = b.REST+(90-b.REST)*(1+2.9*t**3+1.9*t**2)
    for a, c, h in zip(CUT[:-1], CUT[1:], HIT[:4]):
        if f < h-5: continue
        fr = a+(min(c, 640)-a+40)*ramp(f, h-4.4, h); d = np.clip((fr-b.s)/34., 0, 1); k = 90-(90-b.REST)*d**1.9+hop(f, h, 7., 1.3, 1.6); m = (b.s >= a) & (b.s < c); A[m] = np.minimum(A, k)[m]
    return A
_A = [0.]
for i in range(1, 400): _A.append(_A[-1]+.1*.62/math.sqrt(max(.012, .34*max(0., 1-i/240)**.7)))
def tray(t, f):
    if f < 402: k = ramp(f, 392, 402); return t.spun(.34+.75*(1-k), -.6-2.2*(1-k), 640*(1-k**1.7))
    x = f-402; return t.spun(.34*max(0., 1-x/24)**.7, -.6+_A[min(int(x*10), 399)], 0)
# ------------------------------------------------------------------ h
def stem(c, f): return 23+(c.L-23)*ramp(f, 402, 408)**1.5
def arch(f): return np.array([ramp(f, HIT[6+i//4]-5.2+.35*(i % 4 == 2), HIT[6+i//4]+.3*(i % 4 == 1))**1.25 for i in range(12)])
# ------------------------------------------------------------------ E
def bar(s, f):
    k = ramp(f, 423, 432); return Matrix.Translation((0, 0, 620*(1-k**1.7)+hop(f, 432, 2.2))) @ s.rest @ Matrix.Rotation(-1.5*(1-k)**1.2, 4, 'Z') @ Matrix.Rotation(.42*(1-k), 4, 'X') @ Matrix.Rotation(.16*(1-k)+.02*settle(f, 432, 1.7, 2.), 4, 'Y')
def lane(o, F):
    """The indigo strip of the queue shoots round the bowl in three goes."""
    V = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(2, -1, 9, 3); c = V[0, :, 4]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; L_ = d[-1]; n = len(d); out = []
    for f in F:
        x = float(keys(f, [(433, 0), (438, .36, in2), (441, .68, smooth), (444, 1., smooth)]))*L_; i = np.interp(x, d, np.arange(n)); j = np.minimum(np.arange(n), i); a = np.floor(j).astype(int); b = np.minimum(a+1, n-1); u = (j-a)[None, :, None, None]; out.append((V[:, a]*(1-u)+V[:, b]*u).reshape(-1, 3))
    shape_anim(o, F, out); return L_
def queue(q, F):
    hit = [HIT[11+i//3] for i in range(q.N)]; go = [max(hit[i], hit[i+1])+.4+.5*(i % 3) for i in range(q.N-1)]; lane(bpy.data.objects['lane'], F)
    for i, (e, a) in enumerate(zip(q.root, q.a)):
        r = math.radians; bake(e, F, [Matrix.Translation((*q.p[i], .37+fall(f, hit[i], 7+.6*(i % 3), 620)+hop(f, hit[i], 1.6))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(r(9*(1-ramp(f, hit[i]-7, hit[i]))+(2.4*settle(f, hit[i], 1.7, 2.6) if f > hit[i] else 0)), 4, 'Y') for f in F])
    for i, (o, c, a, b) in enumerate(q.belt):
        K = [ramp(f, go[i], go[i]+2.4)**.8 for f in F]; vis = [f >= go[i]-.4 for f in F]; shape_anim(o, F, [q.strip(a, b, k, 40, 1.2*settle(f, go[i]+2.4, 2.3, 2.4)*(f > go[i]+2.4), f*1.9) for k, f in zip(K, F)]); bake(o, F, [Matrix.Identity(4)]*len(F), vis); bake(c, F, [q.clip(i, k) for k in K], vis)
# ------------------------------------------------------------------ the chair
def chair(h, F):
    """It drops into the dashed ring, shut, and opens as it lands: the same chair, the same angle as in the first shot. Clack: the last dot."""
    B = on_dot(DOT['E'], math.radians(-60)); M = [[], [], []]
    for f in F:
        x = f-CLACK; q = 1-ramp(f, CLACK-4.2, CLACK)**1.7 if x < 0 else -.018*math.exp(-x/2.2)*math.sin(x*1.9); z = fall(f, CLACK, 7.5, 330, 1.8) if x < 0 else hop(f, CLACK, 1.6, 1.05, 2.4); P = pose(q, 0., z, -.10*(1-ramp(f, CLACK-6, CLACK)))
        for k in range(3): M[k].append(B @ P[k])
    for o, m, back_ in zip(h.ob, M, (1, 0, 0)): bake(o, F, m, [f >= CLACK-8 and not (back_ and 551 <= f < 614) for f in F])   # far above, the back would bite a piece out of the last dot
def names(w, F):
    """Names and slots go quiet as the P lies down: from far above the stroke has to be one dark tone."""
    m = coat('m-names', '#FFFFFF', .5); b = nodes(m).inputs['Base Color']; d = lin(DEEP)
    for i in range(3): bake_value(m.node_tree, b.path_from_id('default_value'), F, [mix(1., mix(1., d[i], .80), smooth(ramp(f, 384, 400))) for f in F], i)
    for me in w.badges.me: me.materials[2] = m
    for k in ('main', 'gloss', 'band', 'rubber'):                                              # and the shine goes, or the sky turns the indigo grey
        b = nodes(w.C[k]).inputs['Specular IOR Level']; v = b.default_value; bake_value(w.C[k].node_tree, b.path_from_id('default_value'), F, [mix(v, .04, smooth(ramp(f, 384, 420))) for f in F])
# ------------------------------------------------------------------ light: the day runs past while the mark is built, and stops with it
LAST = [f+o for f in (558, 582) for o in ST]                                                   # the figure once more, whole: the sun steps round the mark like the hand of a clock
def step(f): return sum(ramp(f, h-.5, h+1.2)-.10*settle(f, h+1.2, 1.5, 1.7)*(f > h+1.2) for h in LAST)
AZ = lambda f: float(keys(f, [(342, 66), (378, 72, in2), (449, 128, smooth), (482, 128), (506, 124, smooth), (541, 130, lin_), (700, 130)]))+7.*step(f)
EL = lambda f: float(keys(f, [(342, 38), (384, 43, smooth), (449, 60, smooth), (482, 60), (506, 75, smooth), (541, 77, lin_), (557, 68, smooth), (700, 68)]))-1.6*step(f)
BARS = [(120, -900, 74), (252, -680, 30), (420, 760, 74), (520, 980, 30)]
def light(w, F):
    def rot(f): a, e = math.radians(AZ(f)), math.radians(EL(f)); return (-Vector((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)))).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    R = [rot(f) for f in F]; bake(w.H.key, F, R); bake_value(w.H.key.data, 'energy', F, [4.45/math.sin(math.radians(EL(f))) for f in F]); e0 = w.H.fill.data.energy; bake_value(w.H.fill.data, 'energy', F, [e0*float(keys(f, [(342, 1.), (366, .8, smooth), (410, .12, smooth), (446, 0., smooth)])) for f in F])
    g = empty('gobo'); bake(g, F, R); blk = principled('blk', '#05060A', rough=.9); far = [f if f < 380 else 380 for f in F]
    def strip(o, wd, z, along='Y', vis=None):
        q = [(-wd/2, -3000, 0), (wd/2, -3000, 0), (wd/2, 3000, 0), (-wd/2, 3000, 0)]; q = q if along == 'Y' else [(y, x, 0) for x, y, _ in q]; b = mesh_obj('bar', q, [(0, 1, 2, 3)], blk); b.parent = g; b.visible_camera = b.visible_diffuse = b.visible_glossy = b.visible_transmission = False; bake(b, F, [Matrix.Translation((v, 0, z) if along == 'Y' else (0, v, z)) for v in o], vis)
    for a, b, wd in BARS: strip([mix(a, b, quint(ramp(f, 366, 447))) for f in F], wd, 1500)
    for a, b, wd in ((92, 1500, 15), (-64, -1500, 15)): strip([mix(a, b, in2(ramp(f, 346, 420))) for f in F], wd, 1500, 'X')
# ------------------------------------------------------------------ the camera: target, width of floor in the picture, pitch, heading, roll, lens
KEY = [(342, (-396, -6, 2, math.log(93), 31, 93, -15, 30)), (350, (-394, 34, 2, math.log(118), 34, 88, -8, 28)), (358, (-350, 96, 2, math.log(165), 40, 62, -2, 27)), (366, (-268, 86, 1, math.log(235), 47, 28, 1, 27)), (376, (-240, 46, 0, math.log(330), 55, 6, 0, 27)),
       (386, (-234, 18, 0, math.log(392), 61, 0, 0, 27)), (402, (-190, 4, 0, math.log(446), 69, 0, 0, 27)), (426, (-62, 0, 0, math.log(520), 81, 0, 0, 27)), (440, (-4, 0, 0, math.log(560), 90, 0, 0, 28))]
FLAT, T0_, T1_ = 79.5, np.array([0, -40., 0]), np.array([0, -92., 0])
def low(f):
    """The opening shot again, in white: same chair, same angle."""
    h = ramp(f, 494, 512); return np.array([S[0]+6., S[1]-14., 36.]), mix(158., 144., h), mix(15.4, 16.6, h), 40.
def shot(f):
    """target, width of floor in the picture, pitch, heading, roll, lens"""
    if f <= 439: v = spline(f, KEY); return v[:3], math.exp(v[3]), v[4], v[5], v[6], v[7]
    if f < 450: v = spline(439, KEY); e = quint(ramp(f, 438.4, 450.4)); return mix(v[:3], T0_, e), math.exp(mix(v[3], math.log(1075), e)), mix(v[4], 90, e), 90*e, 0., math.exp(mix(math.log(v[7]), math.log(FLAT), e))
    a = math.log(mix(1075, 1052, ramp(f, 450, DIVE)))
    if f < 507:                                                                               # out of the sky, down to the ring
        T, k, th, le = low(f); e = quint(ramp(f, DIVE-1, 497)); p = (T-T0_)/math.exp(a)*(1-out3(ramp(f, DIVE-1, 494))); w_ = math.exp(mix(a, math.log(k), e)); return T-p*w_, w_, mix(90, th, quint(ramp(f, 484, 498.5))), 90, -7*math.sin(math.pi*ramp(f, DIVE, 497)), math.exp(mix(math.log(FLAT), math.log(le), smooth(ramp(f, DIVE, 494))))
    if f < 540:                                                                               # up and over the seat
        T, k, th, le = low(f); e = quint(ramp(f, 506, 519)); return mix(T, S, out3(ramp(f, 506, 517))), math.exp(mix(math.log(k), math.log(43.), e))*(1+.16*math.sin(math.pi*ramp(f, 506, 519)))*(1-.05*ramp(f, 518, 541)), mix(th, 90, smooth(ramp(f, 505.5, 518.5))), 90, mix(0, -2.5, e)+3.5*ramp(f, 516, 541), mix(le, 50, e)
    b2 = math.log(43*.95); c = math.log(mix(1082, 1046, ramp(f, 556, 612)))
    if f < 612: e = smooth(ramp(f, 539, 541.5))*(1-(1-ramp(f, 539, 559))**3.2); p = (S-T1_)/math.exp(c)*in2(ramp(f, 540, 557))**.8; k = math.exp(mix(b2, c, e)); return mix(S-p*k, T1_, ramp(f, 556, 558)), k, 90, 90, 1.*(1-e), mix(50, FLAT, e)
    e = in2(ramp(f, 611, 624.5)); p = (S-T1_)/math.exp(c)*(1-out3(ramp(f, 611, 621))); k = math.exp(mix(c, math.log(6), e)); return S-p*k, k, 90, 90, -10*e, mix(FLAT, 40, e)
def cam(f):
    T, k, th, ps, roll, lens = shot(f); j = sum(settle(f, h, 1.9, 2.) for h in HIT+[CLACK] if h <= f)+.4*sum(settle(f, h, 1.9, 2.) for h in LAST if h <= f); k *= 1+.011*j; th, ps = math.radians(th), math.radians(ps); D = k*lens/20.25; d = np.array([math.cos(th)*math.cos(ps), math.cos(th)*math.sin(ps), -math.sin(th)]); u = (math.sin(th)*math.cos(ps), math.sin(th)*math.sin(ps), math.cos(th))
    return dict(loc=T-d*D, at=T, up=u, lens=lens, roll=roll+.35*settle(f, 342, 1.9, 2.4)+.25*j, fstop=float(keys(f, [(342, .9), (384, 2.), (430, 8.), (486, 8.), (495, .5), (506, .5), (518, 3.), (545, 3.), (556, 8.)], smooth)), focus=float(D))
def build(F):
    F = list(F); w = World('white', ('badges', 'carpet', 'cable', 'sign', 'queue', 'tray', 'reel'), chair=F[-1] >= 485, ring=True, lit=(-396, 10), az=66, el=36, fill=1.5, room=False); M = w.M; n = len(F)
    for o in w.H.obs+[bpy.data.objects.get('out')]:
        if o: o.visible_shadow = o.visible_diffuse = False; bake(o, F, [o.matrix_basis.copy()]*n, [f < 395 or 490 <= f < 515 for f in F])
    names(w, F); light(w, F); w.badges.bake(F, lambda f: badges(w.badges, f)); bake(w.tray.root, F, [tray(w.tray, f) for f in F], [f >= 392 for f in F])
    c = w.carpet; c.bake(F, lambda f: stem(c, f)); bake(c.ob, F, [Matrix.Translation((0, 0, fall(f, 402, 9, 640)+hop(f, 408, .8))) for f in F], [f >= 393 for f in F])
    A = np.array([arch(f) for f in F])
    for i, (o, p) in enumerate(zip(w.cable.ob, w.cable.plug)):
        o.data.bevel_factor_end = 1.; bake_value(o.data, 'bevel_factor_start', F, np.clip(1-A[:, i], 0, .9999)); bake(o, F, [Matrix.Identity(4)]*n, [a > 0 for a in A[:, i]])
        for q in [p]+list(p.children): q.hide_render = True
    r = w.reel; x, y = DOT['h']; bake(r.root, F, [Matrix.Translation((x, y, fall(f, 426, 9, 620)+hop(f, 426, 3.))) @ Matrix.Rotation(.36*(1-ramp(f, 417, 426)), 4, 'X') for f in F]); bake(r.spin, F, [Matrix.Rotation(5.5*(1-math.exp(-(f-417)/11)) if f > 417 else 0, 4, 'Z') for f in F])
    for o in [r.root]+list(r.root.children_recursive): o.hide_render = F[-1] < 417
    w.sign.bake(F, lambda f: bar(w.sign, f)); queue(w.queue, F)
    if w.chair:
        chair(w.chair, F); vis = [508 <= f < 549 for f in F]
        bake(w.chair.word, F, [w.chair.word.matrix_basis.copy()]*n, vis)
    bake(w.ring, F, [Matrix.Identity(4)]*n, [f < 520 for f in F]); x0 = C(0, 0)[0]
    for body, size, xx, yy, face, a, b in (('You forgot the chair.', 836, x0-2, -304, 'AnekLatin-ExpandedSemiBold', 442, 491), ('PurpleHat Events', 700, x0-4, -318, 'AnekLatin-ExpandedSemiBold', 526, 999), ('We compose experiences.', 700, x0-3, -416, 'AnekLatin-ExpandedMedium', 526, 999)):
        o = text(body, 60, M['ink'], (xx, yy, .06), align='LEFT', face=face); bpy.context.view_layer.update(); o.data.size *= size/o.dimensions.x; bake(o, F, [o.matrix_basis.copy()]*n, [a <= f < b for f in F])
    w.camera(cam, F); return None, grade(w, haze=0., bloom=.03, thr=2.4, halo=0., ev=.04)
