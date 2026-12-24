"""392-504: the blue back of the plaque, close: the PhE mark let into it, brass and white enamel, and one empty hole. A fingertip brings the last dot. Click: light runs back through every stroke.
504-728: the lens rises. The mark, the name. The plaque turns: "Keep in touch." The words change places, a finger pushes "do not" back in, a little crooked: the first picture of the film."""
from ten.touch.things import *
from ten.touch.hand import turned as turned_hand
A, B = START['t06_finish'], START['t07_keep']; BOUNCES = (4, 2); SET_ = 42; FLIP = 98; SWAP, DROP, PUSH = 168, 182, 208; K = 9.6/LW; MY = 1.35
def px(p): return ((p[0]-LW/2)*K, MY-(p[1]-LH/2)*K)
RUN = [('E-bowl', -1), ('E-top', -1), ('h-arch', -1), ('h', 0), ('h-stem', -1), ('P', -1), ('P', 0)]
HOLE = px([(d['x'], d['y']) for d in LOGO['dots'] if d['id'] == 'E'][0]); RD_ = LOGO['rd']*K
def shine(name, hex_, FR, L_, base=0.):
    """White enamel; the light has come as far as L_(f) along the attribute u."""
    m, k = fresh(name, hex_, rough=.26, spec=.5, coat=.5, coat_rough=.05); b, N, K_, M, rng, noise, mix_, *_ = k; q = N('ShaderNodeAttribute'); q.attribute_name = 'u'; v = N('ShaderNodeValue'); bake_value(m.node_tree, v.outputs[0].path_from_id('default_value'), FR, [L_(f) for f in FR]); d = M('SUBTRACT', v.outputs[0], q.outputs['Fac']); e = M('MULTIPLY', M('GREATER_THAN', d, 0.), M('ADD', M('MULTIPLY', M('EXPONENT', M('MULTIPLY', d, -.42)), 7.), .34)); K_(e, b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*lin('#E9F1FF'), 1); K_(mix_(rng(d, -.1, .6, 0, 1, True), '#4F7BE6', hex_), b.inputs['Base Color']); return m
def run_u(o, u): a = o.data.attributes.new('u', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(u, np.float32))
def mark_(par, FR):
    br = goldish(.12); r = LOGO['w']/2*K; L_ = lambda f: -1. if f < A+SET_ else .64*(f-A-SET_); en = shine('t-white', '#F8FAFF', FR, L_); s0 = .4
    for id_, way in RUN:
        if way:
            p = np.array([px(q) for q in stroke(id_)['pts']], float)[::way]; p, u = along(p, .04); P = np.c_[p[:, 0], 0*u, p[:, 1]]
            for rr, h, m, nm in ((r+.055, .20, br, 'rim'), (r, .34, en, 'enamel')):
                o = tube(nm, P, rr, m, 28, 10, par); o.scale = (1, h, 1)
                if nm == 'enamel': V = np.array([v.co[:] for v in o.data.vertices]); from scipy.spatial import cKDTree; run_u(o, s0+u[cKDTree(P).query(V)[1]])
            s0 += u[-1]+.6
        else:
            c = px([(d['x'], d['y']) for d in LOGO['dots'] if d['id'] == id_][0]); [setattr(o, 'scale', (1, h, 1)) for o, h in ((ball('rimd', RD_+.055, br, (c[0], 0, c[1]), 48, par), .20),)]; o = ball('dot', RD_, en, (c[0], 0, c[1]), 48, par); o.scale = (1, .36, 1); run_u(o, [s0]*len(o.data.vertices)); s0 += .8
    tg = turned_('hole', [(RD_+.10, 0), (RD_+.09, .055), (RD_+.05, .075), (RD_+.012, .055), (RD_+.01, -.0)], br, 64, par, (HOLE[0], 0, HOLE[1])); tg.rotation_euler = (math.pi/2, 0, 0); h = mesh_obj('deep', [((RD_+.03)*math.cos(a), -.004, (RD_+.03)*math.sin(a)) for a in np.linspace(0, 2*math.pi, 49)[:-1]], [tuple(range(48))], principled('t-deep', '#050B2E', rough=.6), False, par); h.location = (HOLE[0], 0, HOLE[1])
    ink, k = fresh('t-white2', '#FFFFFF', rough=.4, spec=.3); b, N, K_, M, rng, noise, mix_, *_ = k; v = N('ShaderNodeValue'); bake_value(ink.node_tree, v.outputs[0].path_from_id('default_value'), FR, [smooth(ramp(f, B-2, B+9)) for f in FR]); K_(mix_(v.outputs[0], '#1748DC', '#FFFFFF'), b.inputs['Base Color'])          # the name comes up when the words have gone
    for s, sz, y, face in (('PurpleHat Events', .98, -2.12, 'AnekLatin-ExpandedSemiBold'), ('We compose experiences.', .78, -3.34, 'AnekLatin-ExpandedMedium')): text(s, sz/TYPE_K, ink, (0, -.012, y), (math.pi/2, 0, 0), face, .008, 'CENTER', par); bake_vis(bpy.context.scene.collection.objects[-1], FR, [f >= B-2 for f in FR])
TOUCHED = (28, 84)                                                                       # it answers: a dot lights, the sign gives a little
def nudge(f): return sum(.42*math.exp(-(f-B-h)/4.)*math.cos((f-B-h)*.85) if 0 <= f-B-h < 30 else 0. for h in TOUCHED)
def turn_(f):
    t = f-B; return 180+180*back(ramp(t, FLIP-1, FLIP+13), 1.25)
DOWN = math.radians
def finger(f):
    """The hand in the close shots: where the bead is, and the hand behind it."""
    t = f-A; u = 1-smooth(ramp(t, -3, 33)); p = in2(ramp(t, 34, SET_)); near_ = .75*(1-p); wob = .05*math.sin(t*.35)*(1-ramp(t, 28, 34)); bead = np.array([HOLE[0]+1.9*u+wob, -near_*1.-3.6*u, HOLE[1]-1.5*u+.6*wob]); return bead
def build(F):
    FR = list(F); early = FR[0] < A+90; late = FR[-1] >= B+FLIP-2; end = FR[-1] >= B+SWAP-2; cam = begin(50); sunny(); wall(); root = plaque(); bk = empty('back', (0, CT, 0), root); bk.rotation_euler = (0, 0, math.pi)
    if FR[0] < B+FLIP+16: mark_(bk, FR)
    bake(root, FR, [Matrix.Translation((0, CT/2+nudge(f), 0)) @ Matrix.Rotation(math.radians(-2.2*nudge(f)), 4, 'X') @ Matrix.Rotation(math.radians(turn_(f)), 4, 'Z') @ Matrix.Translation((0, -CT/2, 0)) for f in FR]); global WHERE; WHERE = dict(hole=(bk, (HOLE[0], 0, HOLE[1])))
    # the last dot: blue glass, white once it is lit
    if FR[0] < B+FLIP+16:
        gm, k = fresh('t-bead', '#1C5CFF', rough=.05, spec=.8, coat=1., coat_rough=.02); b, N, K_, M, rng, noise, mix_, *_ = k; v = N('ShaderNodeValue'); lit = lambda f: 0. if f < A+SET_ else 1.; bake_value(gm.node_tree, v.outputs[0].path_from_id('default_value'), FR, [lit(f) for f in FR]); K_(mix_(v.outputs[0], '#1C5CFF', '#FFFFFF'), b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*lin('#3C78FF'), 1); K_(mix_(v.outputs[0], '#2460FF', '#EEF4FF'), b.inputs['Emission Color']); w = N('ShaderNodeValue'); bake_value(gm.node_tree, w.outputs[0].path_from_id('default_value'), FR, [.9 if f < A+SET_ else .34+9*math.exp(-(f-A-SET_)/4.)+sum(7*math.exp(-(f-B-h)/6.) for h in TOUCHED if f >= B+h) for f in FR]); K_(w.outputs[0], b.inputs['Emission Strength'])
        bd = ball('bead', RD_, gm, (0, 0, 0), 64, bk); bake(bd, FR, [Matrix.Translation(tuple(finger(f)) if f < A+SET_ else (HOLE[0], 0, HOLE[1])) @ Matrix.Diagonal((1, .62, 1, 1)) for f in FR])
        if FR[0] < B+20:
            R0 = Matrix.Rotation(math.radians(14), 4, 'Y') @ turned_hand(50, 4, -8); pz = dict(POINT, I=(8, 18, 10, 0), W=(10, 0))
            def where(f): t = f-A; b = finger(min(f, A+SET_)); o = in2(ramp(t, SET_+6, SET_+34)); k = .10*settle(t, SET_, 1.2, 2.5, 1.) if t > SET_ else 0; return Matrix.Translation((20*o, -8*o, -5*o)) @ at_tip(pz, R0 @ Matrix.Rotation(math.radians(-14*o), 4, 'X'), (b[0]+.06, b[1]-.13+k, b[2]-.03), 'I', -.22, .36)
            def soft(f, v):
                m = np.array(where(f)); y = v @ m[1, :3]+m[1, 3]; lim = finger(f)[1]-.15 if f < A+SET_+5 else 9.; d = np.maximum(y-lim, 0)*(np.linalg.norm(v @ m[:3, :3].T+m[:3, 3]-[HOLE[0], 0, HOLE[1]], axis=1) < 9); d = np.minimum(d*.9, .25); return v-d[:, None]*(m[1, :3])
            Hand(FR, lambda f: pz, where, 4 if FR[0] < A+60 else 3, soft=soft, vis=lambda f: f < A+SET_+36)
    if late:
        ink = principled('t-ink', '#1B0850', rough=.42, spec=.4, coat=.3, coat_rough=.2); L = letters(("Please", "do not", "touch."), ROW, root); KE = letters(("Keep in",), ROW[:1], root)
        for (j, i), (o, x, y, w) in list(L.items())+[((9, i), v) for (_, i), v in KE.items()]:
            M_, vis = [], []; r = lambda k_: hash1(i+10*j, k_)-.5; c = crooked(i) if j == 1 else (0, 0, 0)
            for f in FR:
                t = f-B; v = t > FLIP-4
                if j == 9: u = ramp(t, SWAP+i*1.1, SWAP+4+i*1.1); m = at_plaque(x, y, .3*u, w, 0, -92*in2(u)); v = v and u < 1
                elif j == 0: u = ramp(t, SWAP+3+i*1.3, SWAP+10+i*1.3); m = at_plaque(x, y, .3*(1-u), w, 0, 92*(1-back(u, 1.8))); v = u > 0
                elif j == 2: u = ramp(t, DROP-6+i*.5, DROP+i*.5); q = in2(u); k = .55*abs(math.sin((t-DROP-i*.5)*.7))*math.exp(-(t-DROP-i*.5)/2.6) if t > DROP+i*.5 else 0; m = at_plaque(x, mix(ROW[1], ROW[2], q)+k, .25*math.sin(math.pi*u), w)
                else: s = slide(t); jig = (1-ramp(t, PUSH-1, PUSH+1)); m = at_plaque(x+s+c[0]*(1-jig), y+c[1]*(1-.4*jig), 0, w, c[2]*(1-jig)+jig*(4*math.sin(t*1.1+i*2.1)*ramp(s, 0, 3)+c[2]*.4)); v = t > PUSH-24
                M_.append(m); vis.append(v)
            bake(o, FR, M_, None if all(vis) else vis)
        pr = principled('t-print', '#1B0850', rough=.6, spec=.2)
        for i, (s, y) in enumerate((('+91 94913 35814', -3.05), ('info@purplehatevents.in', -4.45))): q = text(s, .85/TYPE_K, pr, (0, 0, 0), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', .008, 'LEFT', root); bake(q, FR, [FACE @ Matrix.Translation((X0+.06, y, .012-.4*smooth(ramp(f-B, DROP-3+i*2, DROP+i*2)))) for f in FR], [FLIP-4 < f-B < DROP+3 for f in FR])
    if end:
        xt, wt = L[1, 4][1], L[1, 4][3]; R1 = Matrix.Rotation(math.radians(34), 4, 'Y') @ turned_hand(52, 6, 4)
        def where2(f): t = f-B; o = in2(ramp(t, PUSH+2, PUSH+13)); a = 1-out3(ramp(t, PUSH-26, PUSH-16)); return Matrix.Translation((25*o+4*a, -9*o-8*a, -9*o-5*a)) @ at_tip(POINT, R1, (xt+wt+.55+slide(t), -.60, ROW[1]+1.0), 'I', .55, .55)
        Hand(FR, lambda f: POINT, where2, 3, vis=lambda f: B+PUSH-27 < f < B+PUSH+13)
    H = np.array([HOLE[0], 0, HOLE[1]])
    pc = path_cam([(-3, tuple(H+(-1.3, -7.6, 2.1)), tuple(H+(1.55, -3.3, -.9)), -16., 50, 13.), (12, tuple(H+(-3.6, -6.6, 2.3)), tuple(H+(.9, -1.7, -.9)), -11., 50, 13.), (30, tuple(H+(-4.8, -4.6, 1.7)), tuple(H+(.1, -.3, -.6)), -7., 50, 13.), (43, tuple(H+(-4.4, -5.2, 1.5)), tuple(H+(-.1, -.1, -.8)), -5., 50, 13.), (54, tuple(H+(-6.6, -6.6, 1.2)), tuple(H+(-1.9, 0, -.6)), -4., 46, 11.), (70, (-4.4, -11., 1.8), (-1.6, 0, .3), 3., 44, 9.), (88, (-2.6, -27., .4), (-.3, 0, -1.2), 1.5, 48, 8.), (112, (-1.6, -39.5, -.9), (0, 0, -1.6), 0., 50, 8.),
        (112+28, (2.2, -D0+2.6, .2), (0, 0, .85), -.8, 50, 8.), (112+56, (4.2, -D0+1.6, 1.8), (0, 0, .95), -.6, 50, 8.), (112+92, (1.2, -D0+.6, 1.2), (0, 0, .95), .3, 50, 8.), (112+107, (1.0, -D0-2., -1.2), (.1, 0, -1.4), 1., 50, 8.), (112+124, (-1.2, -D0+3., -1.7), (.1, 0, -1.7), 0., 50, 8.), (112+150, (-6.4, -D0+5.4, -2.6), (.1, 0, -1.8), 1.4, 50, 8.), (112+172, (-4.6, -D0+4.4, -2.2), (.1, 0, -1.8), .8, 50, 8.), (112+190, (-2.8, -D0+1., -1.8), (.1, 0, -1.9), .8, 50, 8.), (112+221, (-3.2, -D0+1.5, -1.8), (.1, 0, -1.9), 0., 50, 8.), (112+227, (-3.2, -D0+1.5, -1.8), (.1, 0, -1.9), 0., 50, 8.)])
    def fn(f):
        t = f-A; k = pc(t); u = smooth(ramp(t, 44, 66)); b = finger(min(f, A+SET_)); v = 1-smooth(ramp(t, 40, 56)); a_ = .16*math.sin(t*.05); lo = b+[-4.6+1.5*(1-ramp(t, 0, 36)), -4.4-1.*(1-ramp(t, 0, 36)), 1.5]; at = b+[.05, 0, -.95]; k['loc'] = tuple(np.array(k['loc'])*(1-v)+lo*v); k['at'] = tuple(np.array(k['at'])*(1-v)+at*v); k['focus'] = tuple(b*(1-u)+np.array(k['at'])*u); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.13, contrast=1.08, sat=1.02)
def slide(t): return 13*(1-(.5-.5*math.cos(math.pi*ramp(t, PUSH-18, PUSH)))**.8)
