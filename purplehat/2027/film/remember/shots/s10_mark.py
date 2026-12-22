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
def lift(f, k, h=None, n=6.):
    """Height of a part of the finished mark: up, and down on its note. From far above only its shadow tells."""
    h = h or (190. if k[0] == 'd' else 60. if k in ('name', 'tag') else 130.); return sum(4*h*x*(1-x) for q in LIFT[k] for x in [ramp(f, q-n, q)]) if f > 549 else 0.
def pop(f, k): q = LIFT[k][0]; return 1+.10*settle(f, q, 1.5, 2.2) if f >= q else 1.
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
def laid(f):
    """How far the fallen cards cover the floor: an indigo strip follows them, so that from above the stroke is one dark tone with true round ends."""
    x = -W/2
    for a, c, h in zip(CUT[:-1], CUT[1:], HIT[:4]):
        if f >= h-5: x = float(np.clip(a+(min(c, 640)-a+40)*ramp(f, h-4.4, h)-38, max(a, -W/2), min(c, length('P')+W/2)))
    return x
def part(o, nw, a, b):
    """Keep columns a to b of a band."""
    V = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(2, -1, nw, 3)[:, :, a:b+1]; n, m = V.shape[1:3]; q = grid(n, m); me = o.data; mt = me.materials[0]; me.clear_geometry(); me.from_pydata(V.reshape(-1, 3).tolist(), [], np.vstack([q+n*m, q[:, ::-1]]).tolist()); me.update(); return o
def grow(o, F, fn, nw=9):
    """Uncover a band along its stroke: fn(f) = centimetres from its round start."""
    V = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(2, -1, nw, 3); c = V[0, :, nw//2]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = len(d); out = []
    for f in F: i = np.interp(fn(f, d[-1]), d, np.arange(n)); j = np.minimum(np.arange(n), i); a = np.floor(j).astype(int); b = np.minimum(a+1, n-1); u = (j-a)[None, :, None, None]; out.append((V[:, a]*(1-u)+V[:, b]*u).reshape(-1, 3))
    shape_anim(o, F, out)
def tray(t, f):
    if f < 402: k = ramp(f, 392, 402); return t.spun(.34+.75*(1-k), -.6-2.2*(1-k), 640*(1-k**1.7))
    x = f-402; return t.spun(.34*max(0., 1-x/24)**.7, -.6+_A[min(int(x*10), 399)], 0)
# ------------------------------------------------------------------ h
def stem(c, f): return 23+(c.L-23)*ramp(f, 402, 408)**1.5
def arch(f): return np.array([ramp(f, HIT[6+i//4]-5.2+.35*(i % 4 == 2), HIT[6+i//4]+.3*(i % 4 == 1))**1.25 for i in range(12)])
# ------------------------------------------------------------------ E
def bar(s, f):
    k = ramp(f, 423, 432); return Matrix.Translation((0, 0, 620*(1-k**1.7)+hop(f, 432, 2.2)+s.t/2)) @ s.rest @ Matrix.Rotation(math.pi*k**1.4, 4, 'X') @ Matrix.Translation((0, 0, -s.t/2)) @ Matrix.Rotation(-1.5*(1-k)**1.2, 4, 'Z') @ Matrix.Rotation(.42*(1-k), 4, 'X') @ Matrix.Rotation(.16*(1-k)+.02*settle(f, 432, 1.7, 2.), 4, 'Y')
def lane(o, F):
    """The indigo strip of the queue shoots round the bowl in three goes."""
    grow(o, F, lambda f, L_: L_*float(keys(f, [(433, 0), (438, .36, in2), (441, .68, smooth), (444, 1., smooth)])))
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
    m = principled('m-rim', '#F4F5F9', rough=.4, spec=.2); nt = m.node_tree; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*lin('#F4F5F9'), 1); x.inputs[7].default_value = (*lin(BLUE), 1); nt.links.new(x.outputs[2], nodes(m).inputs['Base Color'])
    bake_value(nt, x.inputs[0].path_from_id('default_value'), F, [float(f >= 551) for f in F]); h.ob[2].data.materials[3] = m                                    # the seat's white rim turns blue once the seat is a dot like the other two
    c = Vector((*DOT['E'], 0)); k = RD/22.1; flat = Matrix.Translation(c) @ Matrix.Diagonal((k, k, 1, 1)) @ Matrix.Translation(-c-Vector((0, 0, 43.)))   # seen from far above only the seat is left: as large as the other two dots, flat on the floor like them
    for o, m, part_ in zip(h.ob, M, (0, 0, 1)): bake(o, F, [Matrix.Translation((0, 0, lift(f, 'dE'))) @ Matrix.Translation(c) @ Matrix.Diagonal((pop(f, 'dE'),)*2+(1, 1)) @ Matrix.Translation(-c) @ flat @ a if f >= 551 else a for a, f in zip(m, F)], [f >= CLACK-8 and (part_ or f < 551) for f in F])
def names(w, F):
    """Names and slots go quiet as the P lies down: from far above the stroke has to be one dark tone."""
    m = coat('m-names', '#FFFFFF', .5); b = nodes(m).inputs['Base Color']; d = lin(DEEP); shine = lambda f, v: v*float(keys(f, [(384, 1.), (416, 0., smooth), (486, 0.), (497, 1., smooth), (540, 1.), (551, 0., smooth), (700, 0.)]))
    for i in range(3): bake_value(m.node_tree, b.path_from_id('default_value'), F, [mix(1., mix(1., d[i], .94), smooth(ramp(f, 384, 400))) for f in F], i)
    for me in w.badges.me: me.materials[2] = m
    for q in [m]+[w.C[k] for k in ('main', 'gloss', 'band', 'rubber')]:                       # and the shine goes, or the sky turns the indigo grey
        b = nodes(q).inputs['Specular IOR Level']; v = b.default_value; bake_value(q.node_tree, b.path_from_id('default_value'), F, [shine(f, v) for f in F])
# ------------------------------------------------------------------ light: the day runs past while the mark is built, and stops with it
LAST = [558, 564, 567, 570, 576, 582, 588, 591, 594, 597, 600]                                # the figure once more, whole: on every hit the sun steps on like the hand of a clock,
LIFT = {'P': (558, 582), 'h-stem': (564, 582), 'h-arch': (567, 582), 'E-top': (570, 582), 'E-bowl': (576, 582), 'name': (588,), 'tag': (591,), 'dP': (594,), 'dh': (597,), 'dE': (600,)}   # and one part of the mark comes down on its own note; the three dots are the last three
def step(f): return 6.4*sum(ramp(f, h-.5, h+1.2)-.10*settle(f, h+1.2, 1.5, 1.7)*(f > h+1.2) for h in LAST)
# as we fall it runs back to the morning the film began in; then forward again, one step on every hit
AZ = lambda f: float(keys(f, [(342, 66), (378, 72, in2), (449, 128, smooth), (482, 128), (499, 24, smooth), (541, 26, lin_), (558, 50, smooth), (700, 50)]))+step(f)
EL = lambda f: float(keys(f, [(342, 38), (384, 43, smooth), (449, 78, smooth), (482, 78), (499, 50, smooth), (541, 51, lin_), (558, 78, smooth), (700, 78)]))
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
FLAT, T0_, T1_ = 200., np.array([0, -40., 0]), np.array([0, -92., 0])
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
    e = in2(ramp(f, 611, 624.5)); S_ = np.array([S[0], S[1], 2.4]); p = (S_-T1_)/math.exp(c)*(1-out3(ramp(f, 611, 621))); k = math.exp(mix(c, math.log(6), e)); return S_-p*k, k, 90, 90, -10*e, mix(FLAT, 40, e)
def cam(f):
    T, k, th, ps, roll, lens = shot(f); j = sum(settle(f, h, 1.9, 2.) for h in HIT+[CLACK] if h <= f)+.4*sum(settle(f, h, 1.9, 2.) for h in LAST if h <= f); k *= 1+.011*j; th, ps = math.radians(th), math.radians(ps); D = k*lens/20.25; d = np.array([math.cos(th)*math.cos(ps), math.cos(th)*math.sin(ps), -math.sin(th)]); u = (math.sin(th)*math.cos(ps), math.sin(th)*math.sin(ps), math.cos(th))
    return dict(loc=T-d*D, at=T, up=u, lens=lens, roll=roll+.35*settle(f, 342, 1.9, 2.4)+.25*j, fstop=float(keys(f, [(342, .9), (384, 2.), (430, 8.), (486, 8.), (495, .5), (506, .5), (518, 3.), (545, 3.), (556, 8.)], smooth)), focus=float(D))
def build(F):
    F = list(F); w = World('white', ('badges', 'carpet', 'cable', 'sign', 'queue', 'tray', 'reel'), chair=F[-1] >= 485, ring=True, lit=(-396, 10), az=66, el=36, fill=1.5, room=False); M = w.M; n = len(F)
    for o in w.H.obs+[bpy.data.objects.get('out')]:
        if o: o.visible_shadow = o.visible_diffuse = False; bake(o, F, [o.matrix_basis.copy()]*n, [f < 395 or 490 <= f < 515 for f in F])
    names(w, F); light(w, F); b_ = w.badges; L_ = length('P')
    for i, o in enumerate(b_.ob):                                                             # a card that would stick out of the round end stays away
        off = abs((b_.lane[i]-1.5)*LANE)+BW/2; o.hide_render = bool(b_.s[i]+BH > L_+math.sqrt(max(0, (W/2)**2-min(off, W/2)**2))+2.2)
    w.badges.bake(F, lambda f: badges(w.badges, f)); bake(w.tray.root, F, [Matrix.Translation((0, 0, lift(f, 'dP'))) @ tray(w.tray, f) @ Matrix.Diagonal((pop(f, 'dP'),)*2+(1, 1)) for f in F], [f >= 392 for f in F])
    c = w.carpet; c.bake(F, lambda f: stem(c, f)); bake(c.ob, F, [Matrix.Translation((0, 0, fall(f, 402, 9, 640)+hop(f, 408, .8))) for f in F], [f >= 393 for f in F])
    A = np.array([arch(f) for f in F])
    for i, (o, p) in enumerate(zip(w.cable.ob, w.cable.plug)):
        o.data.bevel_factor_end = 1.; bake_value(o.data, 'bevel_factor_start', F, np.clip(1-A[:, i], 0, .9999)); bake(o, F, [Matrix.Identity(4)]*n, [a > 0 for a in A[:, i]])
        for q in [p]+list(p.children): q.hide_render = True
    r = w.reel; x, y = DOT['h']; bake(r.root, F, [Matrix.Translation((x, y, fall(f, 426, 9, 620)+hop(f, 426, 3.)+lift(f, 'dh'))) @ Matrix.Rotation(.36*(1-ramp(f, 417, 426)), 4, 'X') @ Matrix.Diagonal((pop(f, 'dh'),)*2+(1, 1)) for f in F]); bake(r.spin, F, [Matrix.Rotation(5.5*(1-math.exp(-(f-417)/11)) if f > 417 else 0, 4, 'Z') for f in F])
    for o in [r.root]+list(r.root.children_recursive): o.hide_render = F[-1] < 417
    w.sign.arrow[1].hide_render = True; w.sign.bake(F, lambda f: bar(w.sign, f)); queue(w.queue, F)
    for q in w.reel.sw.children_recursive: q.hide_render = True                              # from above a dot is a dot
    und = principled('under', DEEP, rough=.7, spec=.04); o = band('under-P', 'P', .016, und); grow(o, F, lambda f, L_: laid(f)+W/2); w.cam.data.clip_end = 14000
    for k in range(3): o = band('under-h%d' % k, 'h-arch', .016, und, nw=13); part(o, 13, 4*k, 4*k+4); grow(o, F, lambda f, L_, k=k: L_*max(0, float(arch(f)[4*k:4*k+4].min())-.05*(f < HIT[6+k]+1)), 5)
    if F[-1] > 549:                                                                           # every stroke hangs on its own thread
        ob = bpy.data.objects; q = w.queue; G_ = {'P': list(w.badges.ob)+[ob['under-P']], 'h-stem': [w.carpet.ob], 'h-arch': list(w.cable.ob)+[ob['under-h%d' % k] for k in range(3)], 'E-top': [w.sign.root], 'E-bowl': list(q.root)+[x for b in q.belt for x in b[:2]]+[ob['lane']]}
        for k, L in G_.items():
            e = empty('lift-'+k); bake(e, F, [Matrix.Translation((0, 0, lift(f, k))) for f in F])
            for o in L: assert o.parent is None, o.name; o.parent = e
    if w.chair:
        chair(w.chair, F); vis = [508 <= f < 549 for f in F]
        bake(w.chair.word, F, [w.chair.word.matrix_basis.copy()]*n, vis)
    c = Vector((*DOT['E'], 0)); bake(w.ring, F, [Matrix.Translation(c) @ Matrix.Rotation(-math.radians(2.2*max(0, f-450)), 4, 'Z') @ Matrix.Translation(-c) for f in F], [f < 511 for f in F]); x0 = C(0, 0)[0]   # the ring turns while it waits
    for body, size, xx, yy, face, a, b, k in (('You forgot the chair.', 836, x0-2, -304, 'AnekLatin-ExpandedSemiBold', 442, 491, None), ('PurpleHat Events', 836, x0-5, -334, 'AnekLatin-ExpandedSemiBold', 526, 999, 'name'), ('We compose experiences.', 836, x0-4, -452, 'AnekLatin-ExpandedMedium', 526, 999, 'tag')):
        o = text(body, 60, M['ink'], (xx, yy, .06), align='LEFT', face=face); bpy.context.view_layer.update(); o.data.size *= size/o.dimensions.x; m = o.matrix_basis.copy(); bake(o, F, [Matrix.Translation((0, 0, lift(f, k) if k else 0)) @ m for f in F], [a <= f < b for f in F])
    g = grade(w, haze=0., bloom=.03, thr=2.4, halo=0.)
    def gr(f):                                                                              # as the lens drops into the last dot the picture opens up to the blue the film starts with: the loop has no seam
        k = smooth(ramp(f, 612, 622)); return dict(g(f), ev=.04+.95*k, contrast=mix(1.08, 1.16, k), sat=mix(1., 1.06, k), fade=mix(.42, .12, k), desat=mix(.10, .06, k), sky=k)
    w.camera(cam, F); return None, gr
