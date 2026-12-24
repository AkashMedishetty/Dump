"""The carpet. In front: it rolls out towards the lens, electric blue, and lies as if it had grown there. Two steps further back: a seam, forty strips of tape, and what lies on its end."""
from ten.invisible.things import *
W_, YE, YB = 150., -70., 880.; BOUNCES = (4, 2)
def carpet_mat():
    m, k = fresh('g-carpet', '#1550EE', rough=.9, spec=.08, sheen=.7, sheen_tint='#8FB4FF')
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; K_(mix_(rng(noise(P, .05, 5, .6), .35, .65, 0, 1, True), '#1047DA', '#2060F6'), b.inputs['Base Color']); K_(bump(noise(P, 1.6, 4, .7), .5, .35), b.inputs['Normal'])
    return m
def glowdoor():
    """Light behind frosted panes: brighter in the middle, with the shadows of a party in it."""
    m = bpy.data.materials.new('g-door'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); from kill_the_lights.plate import node_kit; N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); dz = M('MULTIPLY', M('SUBTRACT', sp.outputs[2], 330.), .55); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', dz, dz))); g = rng(r, 10., 210., 1., 0., True); s = rng(noise(mapping(P, (1., 1., .28)), .022, 3, .5), .42, .62, 0, 1, True); e = N('ShaderNodeEmission'); K_(mix_(g, '#D9852A', '#FFDFA0'), e.inputs[0]); K_(M('MULTIPLY', M('ADD', .55, M('MULTIPLY', g, 2.6)), M('ADD', .72, M('MULTIPLY', s, .4))), e.inputs[1]); o = N('ShaderNodeOutputMaterial'); K_(e.outputs[0], o.inputs[0]); return m
def head(t): u = ramp(t, -9, 44); return mix(YB-90, YE-30, 1-(1-u)**1.45)          # where the roll lies
def rolled(FR, T, mat):
    """The roll that gets thinner on its way, and the sheet behind it."""
    th = 1.1; seg, turns = 64, 1
    def shape(t):
        y = max(head(t), YE); left = max(y-YE, 0); r = math.sqrt(4.2**2+left*th/math.pi); V = []; a = np.linspace(0, 2*math.pi*3, seg*3)
        for s in (-1, 1): V += [(s*W_/2, YB, .9), (s*W_/2, y, .9)]
        rr = r-(a/(2*math.pi))*th*1.2; rr = np.maximum(rr, 1.); on = left > 1
        for s in (-1, 1): V += [(s*W_/2, y+(-math.sin(q)*p if on else 0), .9+(r-math.cos(q)*p if on else 0)) for q, p in zip(a, rr)]
        return np.array(V, float)
    n = seg*3; F = [(0, 1, 3, 2)]+[(4+i, 4+i+1, 4+n+i+1, 4+n+i) for i in range(n-1)]; S = [shape(T[f]) for f in FR]; o = mesh_obj('carpet', S[0], F, mat, True); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .85; so.offset = 0; shape_anim(o, FR, S); return o
def post(x, y, g, parent=None):
    r = empty('post', (x, y, 0), parent); lathe('p', [(0, 0), (15.5, 0), (16, .6), (15.6, 1.8), (6, 3.6), (2.7, 5.4), (2.35, 8), (2.35, 86), (3.4, 87), (3.6, 88.5), (3.4, 90), (2.5, 91), (2.5, 94), (4., 95.4), (4.6, 98.4), (4., 101.4), (1.6, 103.2), (0, 103.5)], g, 48, r); return r
def cord_(a, b, sag, mat, gold):
    u = np.linspace(0, 1, 40); P = np.array(a)[None]*(1-u[:, None])+np.array(b)[None]*u[:, None]; P[:, 2] -= sag*4*u*(1-u); tube('cord', P, 2.3, mat, 16, 4); [tube('cap', P[i:j], 2.75, gold, 16, 3) for i, j in ((0, 3), (37, 40))]
def sandbag(M):
    m, k = fresh('g-bag', '#16225E', rough=.8, spec=.2, sheen=.3)
    if k: b, N, K_, Mx, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 1.8, 5, .7), .5, .2), b.inputs['Normal'])
    r = empty('bag'); a, b_ = np.meshgrid(np.linspace(-math.pi/2, math.pi/2, 24), np.linspace(0, 2*math.pi, 48, endpoint=False), indexing='ij'); c = np.cos(a)**.55; V = np.stack([17*np.sign(np.cos(b_))*np.abs(np.cos(b_))**.7*c, 10.5*np.sign(np.sin(b_))*np.abs(np.sin(b_))**.8*c, 6.2+6.2*np.sin(a)+.5*np.sin(b_*5+a*3)*c], -1); V[..., 2] = np.maximum(V[..., 2], .05)
    for x in (-19, 19): o = mesh_obj('sack', (V+[x, 0, 0]).reshape(-1, 3), [(i*48+j, i*48+(j+1) % 48, (i+1)*48+(j+1) % 48, (i+1)*48+j) for i in range(23) for j in range(48)], m, True, r)
    tube('strap', bez((-20, 0, 12), (-8, 0, 20), (8, 0, 20), (20, 0, 12)), 1.4, principled('g-strap', '#F2F4FA', rough=.6), 12, 3, r); r.matrix_world = M; return r
def toolbox(M):
    r = empty('box'); b = coat('g-tool', '#F5F7FB', .34, .06, spec=.5); s = steel_(); d = principled('g-dark', '#101B4C', rough=.4); rbox('body', 46, 21, 17, 1.2, b, loc=(0, 0, 8.6), parent=r); rbox('lid', 47, 22, 6.5, 1.6, coat('g-tool2', '#1C55EE', .32, .06), loc=(0, 0, 20.6), parent=r); [rbox('latch', 4, .8, 6, .3, s, loc=(x, -11.2, 17.2), parent=r) for x in (-14, 14)]; tube('grip', bez((-10, 0, 23.5), (-10, 0, 28.5), (0, 0, 29.6), (10, 0, 28.5), (10, 0, 23.5)), 1.1, d, 16, 4, r); r.matrix_world = M; return r
def build(F):
    FR = list(F); sd, T = times(FR); cam = begin(35); back_ = sd == 'b'; g = gold_(); wh = coat('g-white', '#F3F5FA', .42, .04)
    world('#2A62FF', '#0B2A9C', .34); floor_('#DCE4F6', rough=.10, vein='#A9BDEB')
    # the house: a white portico in front of blue velvet, warm doors
    drape(1500, 760, YB+250, folds=34, amp=13); [rbox('pier', 74, 60, 640, 2., wh, loc=(s*x, YB+60, 320)) for s in (-1, 1) for x in (178, 420)]; rbox('beam', 1300, 74, 64, 2., wh, loc=(0, YB+60, 672)); rbox('step', 330, 90, 15, 2., wh, loc=(0, YB+30, 7.5)); quad('glowdoor', [(-140, YB+205, 15), (140, YB+205, 15), (140, YB+205, 560), (-140, YB+205, 560)], glowdoor()).visible_diffuse = False; [rbox('jamb', 7, 8, 548, .8, g, loc=(x, YB+200, 288)) for x in (-140, -47, 47, 140)]; [rbox('bar', 284, 6, 6, .8, g, loc=(0, YB+199, z)) for z in (200, 380, 558)]
    for s in (-1, 1):
        for x in (178, 420): lathe('sconce', [(0, 0), (6, 1), (11, 22), (11.5, 24), (0, 24)], emission('g-sconce', '#FFD08A', 9.), 32, None, (s*x, YB+18, 330)); area('sc', (s*x, YB+4, 370), (s*x, YB+10, 640), 20, 9e4, '#FFC678', 20)
    rolled(FR, T, carpet_mat()) if not back_ else rolled(FR, {f: 54 for f in FR}, carpet_mat()); cm = velvet('g-cord', '#F2F5FF', '#FFFFFF'); Y = [118+172*i for i in range(5)]
    for s in (-1, 1):
        [post(s*112, y, g) for y in Y]
        for y0, y1 in zip(Y[:-1], Y[1:]): cord_((s*112, y0, 91), (s*112, y1, 91), 26, cm, g)
    area('doorlight', (0, YB+150, 300), (0, 0, 20), 280, 2.6e7, '#FFC27A', 420).visible_glossy = False; area('top', (-260, 60, 620), (0, 260, 0), 260, 7e6, '#DCE7FF'); area('rim', (420, 250, 420), (0, 300, 60), 200, 5e6, '#FFD9A6')
    # and what holds it
    tp = tapes(); gn = np.random.default_rng(3)
    for i in range(24): strip_((-W_/2+3+i*(W_-6)/23., 34+gn.normal(0, 1.2), 0), 4.9, gn.uniform(17, 25), 90+gn.normal(0, 7), tp, 1.35, seed=i)
    quad('seam', [(-W_/2, 33.4, 1.37), (W_/2, 33.4, 1.37), (W_/2, 34.6, 1.37), (-W_/2, 34.6, 1.37)], principled('g-gap', '#071242', rough=.9))
    for i in range(16): s = -1 if i % 2 else 1; strip_((s*(W_/2+1), 20-i//2*12.+gn.normal(0, 1.5), 0), 4.9, gn.uniform(16, 24), gn.normal(0, 8), tp, 1.2, seed=40+i)
    sandbag(Matrix.Translation((-43, -44, 1.35)) @ Matrix.Rotation(.18, 4, 'Z')); toolbox(Matrix.Translation((8, -36, 1.35)) @ Matrix.Rotation(-.22, 4, 'Z')); from remember.hero import base; chair214(FR, Matrix.Translation((50, -32, 1.35)) @ base(0, 0, math.radians(-62)))
    if back_: area('work', (-190, -330, 330), (0, -20, 0), 70, 2.4e6, '#FFFFFF'); area('work2', (260, -260, 180), (0, -20, 20), 60, 6e5, '#9DBEFF')
    P0 = ((0, 96, 62), (0, 800, 128)); front = path_cam([(-12, (-10, 60, 34), (0, 800, 140), -1.2, 30, 5.6), (0, (-8, 66, 36), (0, 800, 138), -1., 30, 5.6), (30, (4, 88, 54), (0, 800, 130), .4, 30, 5.6), (56, P0[0], P0[1], 0., 30, 5.6), (60, P0[0], P0[1], 0., 30, 5.6)])
    rear = path_cam([(-3, P0[0], P0[1], 0., 30, 8.), (6, P0[0], P0[1], 0., 30, 8.), (15, (0, -190, 150), (0, 70, 40), 0., 28, 8.), (22, (-14, -268, 176), (0, 10, 40), -1.5, 28, 8.), (45, (12, -262, 170), (2, 6, 38), .6, 28, 8.), (48, (14, -261, 169), (2, 6, 38), .7, 28, 8.)])
    def fn(f): k = (rear if back_ else front)(T[f]); k['focus'] = float(np.interp(T[f], (0, 40, 54), (520, 260, 400))) if not back_ else float(np.interp(T[f], (0, 8, 16), (400, 300, 270))); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.16, thr=1.1, vig=.18, contrast=1.09, sat=1.03, clean=.6)
