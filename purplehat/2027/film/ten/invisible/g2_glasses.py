"""The glasses. In front: a tower of champagne coupes, and light runs down through it. Behind: one coupe of the lowest row is missing. A roll of blue tape stands in its place, exactly as high."""
from ten.invisible.things import *
BOUNCES = (12, 2); GH, GR, SP = 12.6, 5.3, 10.75; N5 = 5
def coupe_():
    o = principled('g-crystal', '#FFFFFF', rough=0., trans=1., ior=1.46, spec=.5); a = lathe('coupe', [(0, 0), (3.4, 0), (3.5, .12), (3.35, .26), (1.2, .55), (.42, 1.3), (.36, 6.2), (.62, 7.2), (2.2, 8.2), (4.3, 9.9), (5.15, 11.7), (GR, GH), (GR-.13, GH+.02), (4.98, 11.75), (4.12, 10.05), (2.1, 8.45), (.5, 7.75), (0, 7.7)], o, 56); me = a.data; bpy.data.objects.remove(a); return me
def wine_():
    a = lathe('wine', [(0, 7.74), (.48, 7.8), (2.05, 8.48), (4.05, 10.08), (4.72, 11.2), (0, 11.2)], None, 40); me = a.data; bpy.data.objects.remove(a); return me
def wine_mat(name, FR, fn):
    """Champagne lit from within: bright in the middle of the bowl, deep amber where the glass turns away, fine bubbles."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); from kill_the_lights.plate import node_kit; N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .45; P = N('ShaderNodeNewGeometry').outputs['Position']; c = N('ShaderNodeValToRGB'); K_(lw.outputs['Facing'], c.inputs[0]); e = c.color_ramp.elements; e[0].color, e[1].color = (*lin('#FFE09A'), 1), (*lin('#A85A0A'), 1); x = e.new(.55); x.color = (*lin('#F7AE33'), 1); v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), list(FR), [float(fn(f)) for f in FR]); em = N('ShaderNodeEmission'); K_(c.outputs[0], em.inputs[0]); K_(M('MULTIPLY', v.outputs[0], M('ADD', .85, rng(noise(P, 7., 2, .5), .60, .70, 0, 1.6, True))), em.inputs[1]); g = N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03; mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = .10; K_(em.outputs[0], mx.inputs[1]); K_(g.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); K_(mx.outputs[0], o.inputs[0]); return m
def spots():
    """[(layer from below, x, y, z)], the point of every triangle looks to +y."""
    L = []
    for q in range(N5):
        n = N5-q; y0 = -(N5-1)*SP*.866/3+q*SP*.866/3
        for r in range(n):
            for c in range(n-r): L.append((q, (c-(n-r-1)/2)*SP, y0+r*SP*.866, q*(GH-.05)))
    return L
def build(F):
    FR = list(F); sd, T = times(FR); cam = begin(60); back_ = sd == 'b'; clear_ = bpy.context.scene.cycles; clear_.transmission_bounces = 12; clear_.transparent_max_bounces = 12; world('#2A62FF', '#0B2A9C', .55 if not back_ else .8)
    tb = coat('g-cloth', '#F4F6FB', .30, .04, spec=.5); lathe('table', [(0, 0), (62, 0), (63.4, -.6), (63.4, -5), (0, -5)], tb, 96); cl = principled('g-skirt', '#F1F4FA', rough=.8, sheen=.3); a = np.linspace(0, 2*math.pi, 240, endpoint=False); V = [((63+q*(1.2+2.6*math.sin(14*t)))*math.cos(t), (63+q*(1.2+2.6*math.sin(14*t)))*math.sin(t), z) for q, z in ((0, -2.), (.5, -14), (1, -40), (1.2, -90)) for t in a]; mesh_obj('skirt', V, [(i*240+j, i*240+(j+1) % 240, (i+1)*240+(j+1) % 240, (i+1)*240+j) for i in range(3) for j in range(240)], cl, True)
    me, wm = coupe_(), wine_(); S = spots(); hole = max((s for s in S if s[0] == 0), key=lambda s: s[2]); wob = lambda f: (.35*math.sin(T[f]*1.1)*math.exp(-max(T[f]-24, 0)/6.) if back_ and T[f] >= 24 else 0.); root = empty('tower')
    if back_: bake(root, FR, [Matrix.Translation((.10*wob(f), 0, 0)) @ Matrix.Rotation(math.radians(.35*wob(f)), 4, 'Y') for f in FR])
    for q in range(N5):
        run = lambda f, q=q: 0.10+(1.3*math.exp(-max(T[f]-8-(N5-1-q)*5.5, 0)/13.)+.62)*smooth(ramp(T[f], 4+(N5-1-q)*5.5, 9+(N5-1-q)*5.5)) if not back_ else .62
        wn = wine_mat('g-wine%d' % q, FR, run)
        for s in S:
            if s[0] != q: continue
            if s is hole or s == hole: continue
            o = link(bpy.data.objects.new('coupe', me), root); o.location = s[1:]; o.visible_shadow = False; w = link(bpy.data.objects.new('wine', wm), root); w.location = s[1:]; w.data = wm.copy(); w.data.materials.clear(); w.data.materials.append(wn); w.visible_shadow = False
        lt = area('run%d' % q, (0, 0, q*GH+9.5), (0, 0, q*GH-20), 26-q*4, 1., '#FFC25C'); lt.visible_camera = lt.visible_glossy = False; vary_(lt.data, FR, lambda f, run=run: 900*run(f))
    r = roll_on_edge(GH, 4.8); r.matrix_world = Matrix.Translation((hole[1], hole[2], 0)) if not back_ else Matrix(); 
    if back_: bake(r, FR, [Matrix.Translation((hole[1]+.35*wob(f), hole[2], 0)) @ Matrix.Translation((0, 0, GH/2)) @ Matrix.Rotation(math.radians(3.2*wob(f)), 4, 'Y') @ Matrix.Translation((0, 0, -GH/2)) for f in FR])
    drape(900, 620, 330, folds=26, amp=11, z0=-200); bokeh(26, (-150, 150, 180, 300, 10, 190), 4, (2.2, 5.), .7, 5.)
    if back_:                                                                             # the other side: a plain wall, crates for the glasses, a working lamp
        quad('wall', [(-600, -210, -200), (600, -210, -200), (600, -210, 400), (-600, -210, 400)], coat('g-wall', '#1F5BEA', .7, .04)); cr = coat('g-crate', '#EEF2FB', .5, .05); [(rbox('crate', 52, 40, 27, 1.5, cr if (i+j) % 3 else coat('g-crate2', '#1C55EE', .5, .05), loc=(x+hash1(i, j)*4, -172, -84+j*28)), rbox('slot', 16, .8, 4.4, .4, principled('g-slot', '#0D2268', rough=.8), loc=(x+hash1(i, j)*4, -151.8, -78+j*28))) for i, x in enumerate((-92, -36, 24, 84)) for j in range((6, 4, 5, 3)[i])]
        area('work', (90, 150, 130), (0, 0, 25), 34, 1.5e5, '#FFF3E0'); area('work2', (-110, 120, 60), (0, 0, 20), 50, 5e4, '#A9C6FF'); area('wallwash', (0, -90, 210), (0, -210, 40), 120, 2.4e5, '#CFE0FF')
    else: area('key', (-110, -90, 150), (0, 0, 30), 60, 1.0e5, '#FFF0DA'); area('rim', (120, 90, 90), (0, 0, 34), 50, 1.6e5, '#FFC67A'); area('rim2', (-120, 100, 60), (0, 0, 30), 50, 1.0e5, '#7FAEFF'); area('drapewash', (0, 90, 260), (0, 330, 60), 200, 9e5, '#CFE0FF')
    C = (0, 0, 27.)
    front = path_cam([(-9, (-26, -186, 62), (0, 0, 40), -1.5, 60, 5.6), (0, (-22, -180, 58), (0, 0, 38), -1., 60, 5.6), (54, (12, -152, 30), (0, 0, 27), .6, 60, 5.6), (60, (14, -150, 29), (0, 0, 27), .7, 60, 5.6)])
    rear = path_cam([(-3, (-12, 158, 40), (0, 0, 42), 0., 60, 8.), (0, (-11, 156, 39), (0, 0, 41), 0., 60, 8.), (12, (-4, 140, 27), (0, 0, 27), 0., 60, 8.), (21, (1, 132, 18), (0, 0, 17), .5, 62, 8.), (29, (4, 104, 9.5), (0, hole[2], 9.2), 1., 72, 8.), (54, (7, 98, 9.), (0, hole[2], 9.2), 1.6, 72, 8.), (58, (7.4, 97, 9.), (0, hole[2], 9.2), 1.7, 72, 8.)])
    def fn(f): k = (rear if back_ else front)(T[f]); k['focus'] = (0, -14, 27) if not back_ else (0, hole[2]+2, 9); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.20, thr=1.15, vig=.18, contrast=1.08, sat=1.03, clean=1.)
