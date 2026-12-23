"""300-390. Three knocks. A crack jumps over the wall, it branches, and at the third the middle breaks towards us. Behind it: a hall full of light, and the lens dives in."""
from ten.wall.things import *
from room.night import shaft
A = START['a05_fourth']; K3 = 30; YL, WL, HL, ZL = 1640., 1400., 1500., 60.
def shards():
    """Small splinters (convex) that belong to larger pieces, so that the edges are ragged. Returns cells, piece of each, middle of each piece."""
    from scipy.spatial import Voronoi, cKDTree
    g = np.random.default_rng(17); X0, X1, Z0, Z1 = -420., 420., -40., 1210.; n = 640; P = np.c_[g.uniform(X0, X1, n), g.uniform(Z0, Z1, n)]
    k = np.exp(-(((P[:, 0])/230)**2+((P[:, 1]-430)/300)**2)); P = P[g.random(n) < .42+.58*k]; P = np.vstack([P, np.c_[g.normal(0, 150, 170), g.normal(430, 190, 170)]]); P = P[(np.abs(P[:, 0]) < 419) & (P[:, 1] > Z0+1) & (P[:, 1] < Z1-1)]
    for _ in range(1): pass
    m = [P]+[np.c_[2*a-P[:, 0], P[:, 1]] for a in (X0, X1)]+[np.c_[P[:, 0], 2*a-P[:, 1]] for a in (Z0, Z1)]; v = Voronoi(np.vstack(m)); C = []
    for i in range(len(P)): q = v.vertices[v.regions[v.point_region[i]]]; c = q.mean(0); C.append(q[np.argsort(np.arctan2(q[:, 1]-c[1], q[:, 0]-c[0]))])
    G = np.vstack([np.c_[g.normal(0, 125, 58), g.normal(420, 165, 58)], np.c_[g.uniform(-420, 420, 26), g.uniform(-40, 1200, 26)]]); d, gi = cKDTree(G).query(P); return C, gi, G, P
SIDES = [[(-790, -60), (-420, -60), (-420, 1450), (-790, 1450)], [(420, -60), (790, -60), (790, 1450), (420, 1450)], [(-420, 1210), (420, 1210), (420, 1450), (-420, 1450)]]
def hole(x, z): return math.hypot(x/215., (z-425)/300.)
CR1 = ((-420, 760), (-260, 640), (-150, 660), (-60, 540), (30, 560), (120, 420), (230, 400), (420, 250))              # the first crack, from left to right
def side(x, z, L): X, Z = zip(*L); return 1. if z > np.interp(x, X, Z) else -1.
CR2 = (((-140, 1220), (-130, 900), (-60, 540), (-120, 300), (-60, -40)), ((190, 1220), (110, 800), (70, 500), (150, 260), (90, -40)))
def side2(x, z, L): X, Z = zip(*sorted(L, key=lambda p: p[1])); return 1. if x > np.interp(z, Z, X) else -1.
def led():
    """What the wall of light at the back of the hall shows: white arches on blue, one in the other, that come towards us."""
    m = bpy.data.materials.new('w-led'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new
    from kill_the_lights.plate import node_kit
    N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); g = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); K_(g.outputs['Position'], sp.inputs[0]); x, y, z = sp.outputs; dz = M('MAXIMUM', M('SUBTRACT', z, 560.), 0.); r = M('SQRT', M('ADD', M('MULTIPLY', x, x), M('MULTIPLY', dz, dz))); ph = N('ShaderNodeValue'); ph.name = 'ph'; q = M('FRACT', M('SUBTRACT', M('DIVIDE', r, 84.), ph.outputs[0])); line_ = M('MULTIPLY', rng(q, .02, .07, 0, 1, True), rng(q, .20, .25, 1, 0, True)); e = N('ShaderNodeEmission'); K_(mix_(line_, '#0F3CF5', '#FFFFFF'), e.inputs[0]); K_(rng(line_, 0, 1, 1.5, 2.6), e.inputs[1]); o = N('ShaderNodeOutputMaterial'); K_(e.outputs[0], o.inputs[0]); return m, ph
def hall_(FR, T_):
    from line.crowd import bodies
    from room.night import chords
    g = np.random.default_rng(7); fl = principled('w-hallfloor', '#0A1140', rough=.16, spec=.5); mesh_obj('hfloor', [(-3000, 40, 0), (3000, 40, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], fl, False); m, ph = led(); vary(m.node_tree, ph.outputs[0].path_from_id('default_value'), FR, lambda f: T_(f)*.045)
    o = mesh_obj('led', [(-WL/2, YL, ZL), (WL/2, YL, ZL), (WL/2, YL, ZL+HL), (-WL/2, YL, ZL+HL)], [(0, 1, 2, 3)], m, False); o.visible_diffuse = False; dk = principled('w-dark', '#07103C', rough=.6); [mesh_obj('hw', [(s*1150, 40, 0), (s*1150, 2400, 0), (s*1150, 2400, 1700), (s*1150, 40, 1700)], [(0, 1, 2, 3)], dk, False) for s in (-1, 1)]; mesh_obj('hb', [(-1150, YL+60, 0), (1150, YL+60, 0), (1150, YL+60, 1700), (-1150, YL+60, 1700)], [(0, 1, 2, 3)], dk, False); mesh_obj('roof', [(-1150, 32, 1700), (1150, 32, 1700), (1150, 2400, 1700), (-1150, 2400, 1700)], [(0, 1, 2, 3)], dk, False)
    me = bodies(((1, 'rest'), (2, 'clap'), (3, 'rest'), (4, 'clap'), (5, 'rest'), (6, 'clap'), (7, 'rest'), (8, 'rest'), (11, 'rest'), (12, 'phone')), ('#0B0E30', '#131C5E', '#07091E', '#1D2C74', '#0E1238', '#2A2A3A'))
    for r in range(19):
        y = 330+r*62.
        for c in range(-10, 11): o = link(bpy.data.objects.new('p', me[int(g.integers(len(me)))])); o.location = (c*56+(26 if r % 2 else 0)+g.normal(0, 7), y+g.normal(0, 10), 0); o.scale = (100*g.uniform(.95, 1.05),)*3; o.rotation_euler = (0, 0, g.normal(0, .12))
    al = alu('l-truss', '#C9CFDC', .28, 2, .5); tr = chords((-1100, 900, 1240), (1100, 900, 1240), 34, 2.6, 1.2, 36)+chords((-1100, YL-60, 1330), (1100, YL-60, 1330), 34, 2.6, 1.2, 36); merged('truss', tr, [al]); ks = []
    for i, (x, tx, ty) in enumerate(((-820, -380, 300), (820, 380, 300), (-520, -40, 420), (520, 40, 420), (-260, -640, 340), (260, 640, 340), (-980, -760, 200), (980, 760, 200))):
        ks.append(shaft((x, 900 if i > 1 else YL-70, 1215 if i > 1 else 1300), (tx, ty, 0), 10, 95, 'w-shaft%d' % (i//2), ('#CFE0FF', '#7FA6FF', '#FFD9A0', '#CFE0FF')[i//2])); q = ball('lens', 13, emission('w-lens%d' % i, '#FFFFFF', 16.), (x, 897 if i > 1 else YL-73, 1212 if i > 1 else 1297), 16)
    for k in ks: k.default_value = 2.6
    a = area('wall', (0, YL-30, ZL+HL/2), (0, 0, 200), WL, 6.5e6, '#4F86FF', HL); a.visible_glossy = False; a = area('warm', (0, 900, 1180), (0, 560, 0), 800, 6.e6, '#FFBE7A', 200); a.visible_glossy = False; [setattr(area('sd', (s*1000, 800, 500), (0, 800, 100), 240, 2.4e6, '#7FA6FF', 300), 'visible_glossy', False) for s in (-1, 1)]
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); M = plasters(); M[1] = plaster_('w-break', '#EEF1F8', '#C9D4EE', 0, up=2.6); S = solids(); C, gi, G, P = shards(); Q = cut(S, C, 'shards5'); [piece('side', q, M) for q in cut(S, SIDES, 'sides5') if q]; ground(); hall_(FR, T_)
    s = day(205, 40, 6.6); s.data.use_shadow = True
    lk = glow('w-leak', '#DCE9FF', FR, lambda f: 0. if T_(f) < 0 else (5.+14*math.exp(-(T_(f) % 15)/3.)) if T_(f) < K3+2 else 0.); o = mesh_obj('leak', [(-420, 178, -30), (420, 178, -30), (420, 178, 1200), (-420, 178, 1200)], [(0, 1, 2, 3)], lk, False); bake_vis(o, FR, [T_(f) < K3+1 for f in FR])
    from ten.wall.edit import HITS as _
    g = np.random.default_rng(6)
    for j in range(len(G)):
        V, Fc, MI, n = [], [], [], 0; ids = [i for i in range(len(C)) if gi[i] == j and Q[i]]
        if not ids: continue
        c = P[ids].mean(0); fly = hole(*c) < 1.; inner_ = []
        for i in ids: v, f, m = Q[i]; V.append(v); Fc += [tuple(a+n for a in q) for q in f]; MI += m; n += len(v)
        V = np.vstack(V); o = piece('shard', (V, Fc, MI), M); h = hole(*c); cx, cz = c; pv = Vector((cx, float(np.clip(np.median(V[:, 1]), 0, 90)), cz)); a1, a2, a3 = side(cx, cz, CR1), side2(cx, cz, CR2[0]), side2(cx, cz, CR2[1]); ax = Vector(g.normal(0, 1, 3)).normalized(); w = g.uniform(1.4, 4.4)*(1.3 if len(ids) < 4 else .8); rd = Vector((cx/215., 0, (cz-425)/300.)); sp = g.uniform(.75, 1.3); K = []; r3 = g.normal(0, 1, 3)
        out_ = Vector((rd.x*230+g.normal(0, 18), -(250+260*(1-min(h, 1))*sp+g.uniform(0, 90)), rd.z*220+g.normal(0, 18)+16))
        if rd.length < .42: out_ += Vector((rd.x, 0, rd.z)).normalized()*170 if rd.length > .02 else Vector((170, 0, 0))
        for f in FR:
            t = T_(f); u = Vector((0, 0, 0)); ro = 0.; k1 = out5(ramp(t, 0, 2.5)); k2 = out5(ramp(t, 15, 17.5)); jit = math.exp(-max(t-30, 0)/3.)
            u += Vector((.8*a1, 0, 2.6*a1))*k1+Vector((2.2*(a2+a3), 0, .5*a2))*k2+Vector((0, -4.*max(0, 1-h*.8), 0))*k2
            if t >= K3:
                d = t-K3
                if fly: q = .52*(1-math.exp(-d/3.6))+.013*d+.00042*max(d-14, 0)**2; u += out_*q; u.z -= .010*d*d*(1 if h > .6 else .5); ro = w*(14*(1-math.exp(-d/4.))+1.1*d)
                else: e = math.exp(-(h-1)*1.3); u += Vector((rd.x*7, -7*e, rd.z*6))*out5(ramp(d, 0, 4))*e; ro = 1.6*r3[0]*e*out5(ramp(d, 0, 4))
            K.append(Matrix.Translation(pv+u) @ Matrix.Rotation(math.radians(ro), 4, ax) @ Matrix.Translation(-pv))
        bake(o, FR, K)
    g = np.random.default_rng(9); V, Fc = [], []; crumbs = [mesh_obj('crumb', *box_(-.5, .5, -.5, .5, -.5, .5), M[1], False) for _ in range(150)]                              # crumbs
    for o in crumbs:
        a, r = g.uniform(0, 6.28), g.uniform(.2, 1.); p0 = Vector((215*r*math.cos(a), -5, 425+300*r*math.sin(a))); v = Vector((130*r*math.cos(a)+g.normal(0, 40), -g.uniform(150, 620), 150*r*math.sin(a)+g.normal(0, 40))); ax = Vector(g.normal(0, 1, 3)).normalized(); s0 = g.uniform(2, 9); sh = Matrix.Diagonal((s0*g.uniform(.6, 1.6), s0*g.uniform(.4, 1), s0, 1)); K = []
        for f in FR: d = max(T_(f)-K3, 0); q = .6*(1-math.exp(-d/3.4))+.012*d; K.append(Matrix.Translation(p0+v*q+Vector((0, 0, -.05*d*d))) @ Matrix.Rotation(d*.12*s0/4, 4, ax) @ sh)
        bake(o, FR, K, [T_(f) >= K3 for f in FR])
    pc = path_cam([(-3, (0, -898, 420.), (0, 0, 420.), 0., 35, 11.), pose(0, P300), (14, (20., -880., 415.), (0, 0, 425.), 1., 35, 11.), (29, (-24., -850., 408.), (0, 0, 430.), -1.5, 35, 11.), (40, (-20., -800., 400.), (0, 40, 432.), -3., 32, 9.), (54, (10., -520., 400.), (0, 300, 430.), 3., 28, 9.), (66, (6., -110., 340.), (0, 900, 420.), 6., 24, 8.), (78, (0., 330., 262.), (0, 1500, 560.), 2., 23, 8.), (90, (0., 900., 330.), (0, 1640, 620.), 0., 24, 8.), (94, (0., 1060., 370.), (0, 1640, 640.), 0., 24, 8.)])
    def fn(f): t = T_(f); k = pc(t); k['focus'] = float(np.interp(t, (0, 40, 60, 78, 92), (880, 760, 700, 900, 900))); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10+.10*ramp(T_(f), 40, 60), thr=1.1, vig=.16, contrast=1.10, clean=.5)
