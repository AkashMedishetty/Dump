"""0-91, 273-520: the wall with the two brass pegs. Arjun and Leela hang side by side in warm sun; at the end of the day the thread comes back here; then the threads of the whole wall make the mark, and the sun comes up again."""
from ten.kit import *
from ten.meet.things import *
from ten.meet import act
from reels.kit import path, W as MW, DOT, RD
A2, A4, A5 = START['m02_say'], START['m04_clink'], START['m05_mark']; BOUNCES = (4, 2)
PX = 6.1; LC = 8.4; PZ = -(LC+HK)                                                           # the pegs stand at x = -PX and PX, z = 0; length of the cord; there the card hangs
MARK = (0., 131., 144.)                                                                     # middle of the mark on the wall, its width
LIKE = 'old maps'
def day(f):
    """1: the sun is up. 0: evening."""
    if f < 200: return 1.
    return smooth(ramp(f, 497, 517))
def hang(f, w):
    """Matrix of the peg's end of the cord, of the hook, and of the card itself."""
    a, b, y = act.pose(f, w); P = Matrix.Translation((-PX if w == 'A' else PX, -3.6, 0)) @ Matrix.Rotation(math.radians(-a), 4, 'Y'); return P, P @ Matrix.Translation((0, 0, PZ)) @ Matrix.Rotation(math.radians(y), 4, 'Z'), P @ Matrix.Translation((0, 0, PZ)) @ Matrix.Rotation(math.radians(y), 4, 'Z') @ Matrix.Rotation(math.radians(-b), 4, 'Y')
def loop_(L_, r=.81, h=.23):
    """A cord from a ferrule at z = -L_, round the peg, back down."""
    a = np.linspace(math.pi+.12, -.12, 26); up = np.stack([r*np.cos(a), 0*a, r*np.sin(a)], 1); s = np.linspace(0, 1, 40)[:, None]; e = s*s*(3-2*s); g = lambda x0, x1: np.concatenate([x0+(x1-x0)*(.35*s+.65*e), 0*s, -L_+(L_-.09)*s], 1); l = g(-h, up[0, 0]); q = g(h, up[-1, 0])[::-1]; return np.vstack([l[:-1], up, q[1:]])
# ------------------------------------------------ the net on the wall
def lanes(n=9):
    """The strokes of the mark as fine threads side by side: together they have exactly its outline. [(points (k, 2), order in time 0..1), ...] in cm on the wall, and the three dots as coils."""
    k = MARK[2]/840.; out = []; o = np.array([MARK[0], MARK[1]]); T0 = {'P': 0., 'h-stem': .28, 'h-arch': .42, 'E-top': .60, 'E-bowl': .68}
    for id_, t0 in T0.items():
        u, q, t, nn = path(id_, 4.); h = MW/2
        for j in range(n):
            d = (j-(n-1)/2)/(n/2.)*h; x = math.sqrt(max(h*h-(abs(d)+h/n*.6)**2, 0)); P = np.vstack([[q[0]-t[0]*x], q, [q[-1]+t[-1]*x]]); N_ = np.vstack([nn[:1], nn, nn[-1:]]); out.append(((P+N_*d)*k+o, t0+.004*j, id_))
    dots = []
    for c in DOT.values(): m = 5; a = np.linspace(0, m*2*math.pi, 60*m); r = RD*(1-1/(2*m))*a/a[-1]; dots.append(np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a)], 1)*k+o)
    return out, dots, MW/n*k/2
def light_mat(name, F, hex_='#FFE9C4', k=6., base='#7FA2F0'):
    """A glass fibre. The vertex attribute 'at' holds the frame on which light arrives there, 'to' how bright it stays. Dark, it is only a fine pale line. 71 frames later a second pulse runs along it."""
    m = principled(name, base, rough=.25, spec=.5, coat=.5); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N = nt.nodes.new; v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [float(f) for f in F]); at_ = N('ShaderNodeAttribute'); at_.attribute_name = 'at'; to = N('ShaderNodeAttribute'); to.attribute_name = 'to'
    def M(op, a, b_=None):
        q = N('ShaderNodeMath'); q.operation = op
        for i, x in enumerate((a, b_)):
            if x is None: continue
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: nt.links.new(x, q.inputs[i])
        return q.outputs[0]
    d = M('SUBTRACT', v.outputs[0], at_.outputs['Fac']); on = M('MINIMUM', M('MAXIMUM', d, 0.), 1.); fl = M('MULTIPLY', on, M('EXPONENT', M('MULTIPLY', d, -.22))); pu = M('DIVIDE', M('SUBTRACT', d, 71.), 3.); pu = M('EXPONENT', M('MULTIPLY', M('MULTIPLY', pu, pu), -1.)); e = M('ADD', M('ADD', M('MULTIPLY', on, to.outputs['Fac']), M('MULTIPLY', fl, 1.6)), M('MULTIPLY', pu, .9)); g = N('ShaderNodeValue'); g.label = 'gain'; s = M('MULTIPLY', M('MULTIPLY', e, k), g.outputs[0]); g.outputs[0].default_value = 1.; b.inputs['Emission Color'].default_value = (*lin(hex_), 1); nt.links.new(s, b.inputs['Emission Strength']); return m, (nt, g.outputs[0].path_from_id('default_value'))
def fibres(name, L_, r, mat, seg=6):
    """Many threads as one mesh. L_: [(points (n, 3), frames (n,), brightness)]."""
    V, Q, AT, TO, b = [], [], [], [], 0; a = np.linspace(0, 2*math.pi, seg, endpoint=False)
    for i_, (P, at_, to) in enumerate(L_):
        P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; s = np.cross(T, [.11, 1., .07]); s /= np.maximum(np.linalg.norm(s, axis=1), 1e-9)[:, None]; w = np.cross(s, T); ri = r if np.isscalar(r) else r[i_]; V.append((P[:, None]+ri*(np.cos(a)[None, :, None]*s[:, None]+np.sin(a)[None, :, None]*w[:, None])).reshape(-1, 3)); i = np.arange(n*seg).reshape(n, seg)+b; j = np.roll(i, -1, 1); Q.append(np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)); AT.append(np.repeat(at_, seg)); TO.append(np.repeat(np.broadcast_to(to, n), seg)); b += n*seg
    o = mesh_obj(name, np.vstack(V), np.vstack(Q).tolist(), mat, True)
    for nm, x in (('at', AT), ('to', TO)): o.data.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate(x).astype(np.float32))
    o.visible_shadow = False; return o
# ------------------------------------------------ the threads near the two
def ends(f):
    """Where the thread leaves Arjun's card and where it reaches Leela's: lower inner corners."""
    a, l = hang(f, 'A')[2], hang(f, 'L')[2]; return np.array(a @ Vector((BW/2-.5, -.05, TOP-BH+.1))), np.array(l @ Vector((-BW/2+.5, -.05, TOP-BH+.1)))
WAY = bez((-6., -.55, -21.5), (-2.4, -.6, -20.2), (1.5, -.7, -18.4), (6., -.7, -19.4), (11., -1., -22.6), (16.5, -2.2, -20.6), (24., -5., -18.8), (36., -9., -21.), (60., -14., -20.), (120., -20., -20.), n=24)          # out from behind Arjun, straight past Leela, away
WAY, WU = along(WAY, .3)
GO = 73                                                                                      # it sets off
def head_(f): return 0. if f < GO else 1.1*(f-GO)+.62*max(f-GO-2, 0)**1.72
def cut_(P, u, a, b): b = max(b, a+1e-3); q = np.linspace(a, min(b, u[-1]), 90); return np.stack([np.interp(q, u, P[:, i]) for i in range(3)], 1)
def thread(f):
    if f < GO: return None
    if f < 200: return cut_(WAY, WU, 0, head_(f))
    if f < A4-3 or f >= 380: return None
    a, l = ends(f); t = f-A4; c = smooth(ramp(t, 0, 20)); up_ = back(ramp(t, 41, 47), 1.6); go = in2(ramp(t, 47, 52))                             # it comes home, hangs its head, looks up, and it is only a hand's breadth away
    tip = np.array([mix(26., 2.6, out3(ramp(t, -3, 20))), mix(-7., -4.4, c), mix(-20., -30.3, c)])+np.array([.5*math.sin(t*.24), 0, .35*math.sin(t*.19+1)])*(1-go); tip = tip+np.array([-.2, 0, 3.1])*up_*(1-go); tip = tip*(1-go)+l*go; sag = mix(3.4, 1.0, max(go, .5*up_)); lift = 1.5*(1-c)
    return bez(tuple(a), tuple(a*.72+tip*.28+[0, -.3, -sag+lift]), tuple(a*.3+tip*.7+[0, -.3, -sag*.86+lift*1.4]), tuple(tip), n=30)
def tip_at(f): P = thread(f); return Vector(P[-1]) if P is not None else Vector((-6, -1, -21))
def glow_(f):
    """How strong the thread between them is."""
    if f < 200: return 1.
    t = f-A4; return mix(1., .34, smooth(ramp(t, 0, 22)))+.5*smooth(ramp(t, 41, 45))+1.2*smooth(ramp(t, 51, 54))
def warm(f, w):
    """How much light stands in the card."""
    if f < 200: return 0.
    t = f-A4; k = smooth(ramp(t, 45, 54) if w == 'A' else ramp(t, 51, 57)); k = k*(.75+.7*math.exp(-max(t-65, 0)/7.)*(t >= 64)); return k*(1-smooth(ramp(f, 470, 505)))
def crowd():
    """The other guests on the wall: pegs below, at the sides, on top; none where the mark and the words are."""
    g = np.random.default_rng(11); out = []
    for j, z in enumerate((-62., -96., -130., 264., 302., 340.)):
        for i in range(-9, 10):
            x = i*17.5+(8.75 if j % 2 else 0)+g.uniform(-1.6, 1.6); out.append((x, z+g.uniform(-6, 6), 9.))
    for s in (-1, 1):
        for z in (-28., 6., 40., 74., 108., 142., 176., 212.):
            for x in ((90., 107.) if 30 < z < 200 else (72., 89., 106.) if z < 30 else (86., 103.)): out.append((s*(x+g.uniform(-1, 1)), z+g.uniform(-7, 7), 9.))
    return out
def build(F):
    FR = list(F); f0 = FR[len(FR)//2]; wide = f0 >= A5-1; cam = begin(50); s_ = daylight(az=232, el=36, power=5.2, hex_='#FFEBD0', angle=.5); gobo(s_, (1., 0, -21.), 95, (2, 3), (21., 23.), 1.3, 26, 5, 15, (4, 3), 0); eve = lambda f: 1-day(f); big(s_)
    bake_value(s_.data, 'energy', FR, [5.2*day(f)+1.5*(1-day(f)) for f in FR]); hot, cold = lin('#FFEBD0'), lin('#6E9BFF'); [bake_value(s_.data, 'color', FR, [mix(cold[c], hot[c], day(f)) for f in FR], c) for c in range(3)]; bg = bpy.context.scene.world.node_tree.nodes['Background']; sky = [.42*day(f)+.46*eve(f) for f in FR]; bake_value(bpy.context.scene.world.node_tree, bg.inputs[1].path_from_id('default_value'), FR, sky)
    wall(); cm = cord_mat(); hk = hook_mesh(); WH = {}
    for w, nm, no in (('A', 'Arjun', 14), ('L', 'Leela', 15)):
        x = -PX if w == 'A' else PX; peg(x, 0); c = cord('cord', [loop_(LC)], .21, cm, 20); h = put_('hook', hk); b = put_('badge', badge_mesh(nm, '', no)); H = [hang(f, w) for f in FR]; bake(c, FR, [q[0] for q in H]); bake(h, FR, [q[1] for q in H]); bake(b, FR, [q[2] for q in H]); bake_value(b, 'color', FR, [warm(f, w) for f in FR], 0); WH[w] = b
        # what they like: written letter by letter
        x0, y0, z0 = (lambda q: (q[0], q[2], q[1]))(where_like()); pen = principled('q-pen'+w, '#1448E0', rough=.5, spec=.3); e = next(n for n in pen.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); e.inputs['Emission Color'].default_value = (*lin('#FF9200'), 1); gl = [(smooth(ramp(f, 55, 57))*(1-smooth(ramp(f, 76, 86))) if w == 'A' else 0)+(0 if f < 200 else smooth(ramp(f-A4, 45, 47.5) if w == 'A' else ramp(f-A4, 51, 53.5))) for f in FR]; bake_value(pen.node_tree, e.inputs['Emission Strength'].path_from_id('default_value'), FR, [1.25*q for q in gl]); bl = lin('#1448E0'); x = x0
        for c in range(3): bake_value(pen.node_tree, e.inputs['Base Color'].path_from_id('default_value'), FR, [bl[c]*(1-min(q, 1)) for q in gl], c)
        for i, ch in enumerate(LIKE):
            wd = advance(ch, 1.62/TYPE_K, 'AnekLatin-ExpandedSemiBold')
            if ch != ' ':
                o = text(ch, 1.62/TYPE_K, pen, (x, y0, z0), (math.pi/2, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., 'LEFT', b); o.data.align_y = 'TOP_BASELINE'; vis = [(f >= 57+1.6*i if w == 'A' else f > 100) and f < 484 for f in FR]
                if not all(vis): bake_vis(o, FR, vis)
            x += wd
    # the thread
    if any(thread(f) is not None for f in FR):
        m = emission('q-fire', GOLD, 9.); e = next(q for q in m.node_tree.nodes if q.type == 'EMISSION'); bake_value(m.node_tree, e.inputs[1].path_from_id('default_value'), FR, [9.*glow_(f) for f in FR]); moving('thread', FR, thread, .085, m); tp = ball('tip', .22, m, seg=20); bake(tp, FR, [Matrix.Translation(tip_at(f)) for f in FR], [thread(f) is not None for f in FR]); tp.visible_shadow = False
        point('ember', FR, lambda f: tip_at(f)+Vector((0, -1.2, 0)), lambda f: (0 if thread(f) is None else (6000. if f < 200 else 2400.)*glow_(f)), FIRE, .6)
    if f0 >= A4-3:
        for l, k in ((area('cool', (-46, -62, 40), (0, 0, -20), 50, 26000., '#A9C4FF'), 26000.), (area('rim', (44, -16, 2), (0, -3, -20), 14, 7000., '#DCE8FF', 40), 7000.)): bake_value(bpy.data.objects['cool' if k > 10000 else 'rim'].data, 'energy', FR, [k*eve(f) for f in FR])
    else: area('low', (10, -44, -66), (0, 0, -20), 40, 2600., '#8FB2FF'); area('strip', (-36, -30, -14), (0, -3, -20), 5, 5200., '#FFFFFF', 70)
    if f0 >= A5-8: net(FR)
    global WHERE; WHERE = dict(A=(WH['A'], (0, 0, -6)), L=(WH['L'], (0, 0, -6)), foot=(WH['A'], (0, 0, -13.4)))
    D = 75.
    H_ = -22.6                                                                                # the middle of the picture: the cards stand high, the words have room below
    K1 = [(-3, (-.7, -D, H_), (-.7, 0, H_), 0., 50, 8.), (13, (.2, -D+1.5, H_), (.1, 0, H_), 0., 50, 8.), (36, (.4, -D+5, H_), (.2, 0, H_), 0., 50, 8.), (50, (-1.5, -D+8, -23.2), (-1., -2, -23.), -.5, 50, 7.), (62, (-9.4, -49., -29.), (-6.0, -3.6, -26.4), -5., 50, 6.3), (73, (-8.2, -47., -28.8), (-5.0, -3.6, -26.2), -4., 50, 6.3), (82, (-2.5, -48., -27.), (2.4, -2.6, -25.), 2., 46, 6.3), (88, (6., -46., -23.8), (14., -2.5, -22.4), 5., 42, 5.6), (95, (24., -42., -21.), (58., -4., -20.), 6., 36, 5.6)]
    K4 = [(-3, (9., -66., -21.), (4., -3., -23.), 2.5, 50, 5.6), (14, (2.2, -75., -24.6), (.6, -3., -24.6), 0., 50, 5.6), (42, (.2, -73., -24.4), (.1, -3., -24.4), 0., 50, 5.6), (55, (0, -86., -24.), (0, -3., -24.), 0., 50, 5.6), (66, (0, -76., -24.2), (0, -3., -24.2), 0., 50, 5.6), (80, (-.3, -70., -24.4), (0, -3., -24.4), .4, 50, 5.6), (89, (0., -72., -23.), (0, -2., -22.), 0., 48, 6.3), (100, (0., -190., 30.), (0, 0, 28.), 0., 42, 11.), (112, (0., -352., 86.), (0, 0, 86.), 0., 40, 16.), (124, (0, -372., 93.), (0, 0, 93.), 0., 40, 16.), (214, (0, -357., 93.), (0, 0, 93.), 0., 40, 16.), (222, (0, -352., 92.), (0, 0, 92.), 0., 40, 16.), (234, (0, -190., 18.), (0, 0, 17.), 0., 44, 11.), (243, (-.6, -86., -20.4), (-.6, 0, -20.4), 0., 49, 8.), (247, (-.7, -D-.6, H_), (-.7, 0, H_), 0., 50, 8.), (250, (-.7, -D, H_), (-.7, 0, H_), 0., 50, 8.)]
    c1, c4 = path_cam(K1), path_cam(K4)
    Cam(cam, lambda f: c1(f) if f < 200 else c4(f-A4), FR); return None, lambda f: dict(bloom=.07+.07*(eve(f) if f > 200 else 0), vig=.13, contrast=1.08, sat=1.02)
def big(s):
    """Tall window bars, far from the lens: they cross the wall round the two, never them."""
    d = Vector(s['dir']); c = Vector((12., 0, 50.))-d*620; M = Matrix.Translation(c) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); V, F = [], []
    for x0, x1, y0, y1 in [(x-3.5, x+3.5, -500, 500) for x in (-155, -62, 62, 155)]+[(-500, 500, y-3.5, y+3.5) for y in (-250, -150, 55, 160, 265)]: b = len(V); V += [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]; F.append((b, b+1, b+2, b+3))
    o = mesh_obj('bars', V, F, principled('gobo', '#000000'), False); o.matrix_world = M; shade_only(o)
def front(FR, ms, hk, cm):
    """Guests on long cords between the wall and the lens, at the edge of the picture."""
    for i, (x, y, z) in enumerate(((-45, -196, 26), (47, -208, 44), (-52, -150, 88), (55, -160, 128), (50, -214, 178), (-47, -204, 158), (-60, -120, -8), (62, -118, 4))):
        P = [Matrix.Translation((x, y, z+240)) @ Matrix.Rotation(math.radians(.5*math.sin(f*.08+i*1.7)), 4, 'Y') for f in FR]; bake(cord('fc', [np.array([(0, 0, 0), (0, 0, -120), (0, 0, -240+HK)], float)], .24, cm, 10), FR, P)
        for me in (hk, ms[i % len(ms)]):
            o = put_('f', me); bake(o, FR, [p @ Matrix.Translation((0, 0, -240)) @ Matrix.Rotation(math.radians(30*math.sin(i*2.3)+7*math.sin(f*.06+i)), 4, 'Z') for f, p in zip(FR, P)])
            if me is not hk: bake_value(o, 'color', FR, [.5*smooth(ramp(f, 385, 392))*(1-smooth(ramp(f, 486, 506))) for f in FR], 0)
def net(FR):
    """Threads from the guests at the edge run into the strokes of the mark."""
    g = np.random.default_rng(4); C = crowd(); nm = (('Zoya', 'bees'), ('Kiran', 'chess'), ('Meera', 'filter coffee'), ('Kabir', 'bridges'), ('Divya', 'night trains'), ('Imran', 'cricket')); ms = [badge_mesh(a, b, 20+i, False) for i, (a, b) in enumerate(nm)]; hk = hook_mesh(False); cm = cord_mat(); ct = link_out(cord('c', [loop_(LC)[::4]], .21, cm, 6)); pm = link_out(peg(0, 0)); pts_ = []
    for i, (x, z, l) in enumerate(C):
        M = [Matrix.Translation((x, -3.6, z)) @ Matrix.Rotation(math.radians(1.6*math.sin(f*.13+i*2.1)+.6*math.sin(f*.21+i)), 4, 'Y') for f in FR]; y = g.uniform(-16, 16); o = put_('peg', pm); o.rotation_euler = (math.pi/2, 0, 0); o.location = (x, 0, z); bake(put_('c', ct), FR, M); T = Matrix.Translation((0, 0, PZ)) @ Matrix.Rotation(math.radians(y), 4, 'Z'); on = A5+8+14*hash1(i, 2)
        for me in (hk, ms[int(g.integers(len(ms)))]):
            o = put_('b', me); bake(o, FR, [m @ T for m in M])
            if me is not hk: bake_value(o, 'color', FR, [.55*smooth(ramp(f, on, on+6))*(1-smooth(ramp(f, 486, 506))) for f in FR], 0)
        pts_.append((x, z+PZ-6))
    P0 = np.array(pts_); L_, dots, r = lanes(); m, (nt, gain) = light_mat('q-net', FR, '#FFDFA6', 1.35); bake_value(nt, gain, FR, [1-smooth(ramp(f, 484, 500)) for f in FR]); T0 = A5+3.; out, lead = [], []
    for i, (P, t0, id_) in enumerate(L_):
        a = T0+5+15*t0; P, u = along(P, .8); y = -.55-(.22 if id_ == 'h-arch' else 0.); Q = np.stack([P[:, 0], np.full(len(P), y), P[:, 1]], 1); out.append((Q, a+u/(u[-1]/8.), 1.)); p = P[0]; o_ = [q for q in P0 if q[1] > 75 and 40 < np.hypot(*(q-p)) < 135]; s = o_[int(g.integers(len(o_)))] if i else np.array([0., -30.]); mid = (s+p)/2+g.normal(0, 11, 2); W_ = bez((s[0], -1.5, s[1]), (mid[0], -1.2-3*g.uniform(), mid[1]), (p[0], y, p[1]), n=30); U = np.linspace(0, 1, len(W_)); lead.append((W_, a-9+9*U, .05))
    for i, P in enumerate(dots): a = T0+23+3*i; Q = np.stack([P[:, 0], np.full(len(P), -.6), P[:, 1]], 1); out.append((Q, a+np.linspace(0, 3, len(Q)), 1.))
    for i in range(230):                                                                      # guests among themselves
        a, b = g.integers(len(P0), size=2); a, b = P0[a], P0[b]; d = np.hypot(*(a-b))
        if d > 95 or d < 5 or (min(a[1], b[1]) < 215 and max(a[1], b[1]) > -30 and abs(a[0]+b[0]) < 120): continue
        c = (a+b)/2-[0, .1*d]; W_ = bez((a[0], -1.5, a[1]), (c[0], -2., c[1]), (b[0], -1.5, b[1]), n=16); t = A5+4+22*g.uniform(); lead.append((W_, t+8*np.linspace(0, 1, len(W_)), .55))
    fibres('mark', out, r*.80, m); m2, (n2, g2) = light_mat('q-net2', FR, '#FFB84A', 2.6, '#2A5FE6'); bake_value(n2, g2, FR, [1-smooth(ramp(f, 484, 500)) for f in FR]); bake_vis(fibres('net', lead, .19, m2), FR, [f < 503 for f in FR]) if FR[-1] >= 503 else fibres('net', lead, .19, m2); front(FR, ms, hk, cm)
