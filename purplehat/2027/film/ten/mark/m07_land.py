"""432-512: a roof against deep-blue sky. White letters, five metres high, say "here"; the full stop is still in the air. The lens comes down with it on its cable, it sits with a thud, and the lens goes on into its white. It is the dot of the E."""
from ten.mark.things import *
A = START['m07_land']; BOUNCES = (4, 2); HIT = 48; EM = 760./TYPE_K; R = 74.; DEP = 95.; ZR = 1500.                      # cm: size of the letters, half the ball, half their depth, height of the roof
def stucco():
    m, k = fresh('m-facade', '#F7F8FB', rough=.85, spec=.12)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = noise(P, .06, 6, .7); st = noise(mapping(P, (.03, .03, .002)), 1., 5, .7); K_(mix_(rng(st, .5, .8, 0, .5, True), '#F9FAFC', '#CFD6E4'), b.inputs['Base Color']); K_(bump(M('ADD', a, M('MULTIPLY', noise(P, .4, 4, .7), .3)), .25, 1.2), b.inputs['Normal']); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); s_ = daylight(az=-128, el=39, power=5.6, hex_='#FFEBCB', sky_hex='#3E7BFF', sky=.55, angle=.5); w = bpy.context.scene.world; w.use_nodes = True
    nt = w.node_tree; bg = next(q for q in nt.nodes if q.type == 'BACKGROUND'); N, K_ = nt.nodes.new, nt.links.new; lp = N('ShaderNodeLightPath'); tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K_(tc.outputs['Generated'], sp.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = -.05; mr.inputs[2].default_value = .75; K_(sp.outputs[2], mr.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lin('#5B95FF'), 1); mx.inputs[7].default_value = (*lin('#0B3BCB'), 1); K_(mr.outputs[0], mx.inputs['Factor']); b2 = N('ShaderNodeBackground'); b2.inputs[1].default_value = .95; K_(mx.outputs[2], b2.inputs[0]); ms = N('ShaderNodeMixShader'); K_(lp.outputs['Is Camera Ray'], ms.inputs[0]); K_(bg.outputs[0], ms.inputs[1]); K_(b2.outputs[0], ms.inputs[2]); K_(ms.outputs[0], next(q for q in nt.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
    wh = coat('m-sign', '#F8F9FC', .42, .05, spec=.4, scale=.02); fa = stucco(); X0 = -.5*(2.8755*760); L = []; root = empty('sign', (0, 0, ZR+62.))
    for ch, o, x, w_ in solid('here', EM, wh, DEP/2, 3.5): o.parent = root; o.location = (X0+x-w_/2, -DEP/2, 0); o.rotation_euler = (math.pi/2, 0, 0); L.append((x, w_))
    px = X0+L[-1][0]+L[-1][1]/2+R+34; bp = np.array([px, -DEP/2, ZR+62+R])
    # frame under and behind the letters, painted steel; the feet of the ball
    st = anodised('m-frame', '#C6CEDD', rough=.4, wear=.1, scale=.02, metal=1.); xs = np.arange(X0-40, px+R+60, 118.)
    for z in (ZR+18, ZR+54): rbox('beam', px+R-X0+130, 12, 12, 1.2, st, loc=((X0+px+R)/2, -DEP/2, z))
    for x in xs: rbox('post', 9, 9, 62, 1, st, loc=(x, -DEP/2, ZR+31)); tube('brace', [(x, DEP*.4, ZR+330), (x, DEP*2.6, ZR+2)], 4.5, st, 10, 3); tube('diag', [(x, -DEP/2, ZR+18), (x+118, -DEP/2, ZR+54)], 2.6, st, 8, 2)
    # the house: white, deep windows, a parapet
    W0, W1 = X0-330., px+R+330.; rbox('parapet', W1-W0+70, 900, 46, 5, fa, loc=((W0+W1)/2, 385, ZR-23)); rbox('lip', W1-W0+30, 860, 34, 4, fa, loc=((W0+W1)/2, 385, ZR-62)); nx, nz = 7, 3; cw = (W1-W0)/nx; ch_ = 330.; holes = []; zt = ZR-150
    for i in range(nx):
        for j in range(nz): xa, xb, zb, za = W0+cw*(i+.23), W0+cw*(i+.77), zt-j*ch_-215, zt-j*ch_; a = np.linspace(0, math.pi, 13); r = (xb-xa)/2; holes.append(np.array([(xa, zb), (xb, zb)]+[(xb-r+r*math.cos(t), za-r+r*math.sin(t)) for t in a])[::-1])
    cut_sheet('front', np.array([(W0, -1400), (W1, -1400), (W1, ZR-60), (W0, ZR-60)]), holes, 58, [fa, fa], 1); gl = principled('m-pane', '#123A9E', rough=.06, spec=.9, coat=1., coat_rough=.02); mesh_obj('panes', [(W0, 52, -1400), (W1, 52, -1400), (W1, 52, ZR-60), (W0, 52, ZR-60)], [(0, 1, 2, 3)], gl, False)
    fr = coat('m-win', '#1F5BEA', .4)
    for i in range(nx):
        for j in range(nz): x = W0+cw*(i+.5); zb = zt-j*ch_-215; rbox('mull', 7, 8, 214, 1, fr, loc=(x, 47, zb+107)); rbox('rail', cw*.54, 8, 7, 1, fr, loc=(x, 47, zb+112)); rbox('sill', cw*.62, 34, 11, 2, fa, loc=(x, -10, zb-5))
    for sx, x in ((-1, W0), (1, W1)): mesh_obj('side', [(x, 0, -1400), (x, 800, -1400), (x, 800, ZR-60), (x, 0, ZR-60)], [(0, 1, 2, 3)], fa, False)
    mesh_obj('roof', [(W0, 0, ZR-1), (W1, 0, ZR-1), (W1, 800, ZR-1), (W0, 800, ZR-1)], [(0, 1, 2, 3)], fa, False)
    # the ball on its cable
    b = empty('ball'); ball('dot', R, wh, seg=128, parent=b); ch = chrome(); turned_('seam', [(R*math.cos(q)+.7, R*math.sin(q)) for q in np.linspace(-.012, .012, 5)], st, 128, b); turned_('boss', [(0, R-3), (15, R-3), (15, R+5), (9, R+9), (0, R+9)], st, 40, b); tube('eye', [(9*math.cos(q), 0, R+17+9*math.sin(q)) for q in np.linspace(-1.5, 4.7, 30)], 2.6, ch, 14, 4, b); cab = empty('cable'); tube('rope', [(0, 0, R+44), (0, 0, 5200)], 2.4, st, 12, 2, cab); rbox('block', 20, 15, 34, 5, coat('m-block', '#1F5BEA', .35), loc=(0, 0, R+62), parent=cab); tube('hook', [(0, 0, R+46), (0, 0, R+38), (7, 0, R+31), (6, 0, R+23), (0, 0, R+20), (-6, 0, R+24)], 2.8, ch, 14, 4, cab)
    def pose(t):
        h = 1150*(1-smooth(ramp(t, -14, 40)))**1.1+34*(1-in2(ramp(t, 38, HIT))) if t < HIT else 0.; h += 5.*abs(math.sin((t-HIT)*.8))*math.exp(-(t-HIT)/2.4) if t > HIT else 0; k = min(1., (h/300.)**.8) if t < HIT else 0.; return np.array([bp[0]+210*math.sin(t*.105+.2)*k, bp[1]-260*k, bp[2]+h]), math.degrees(.05*math.cos(t*.105+.2))*k
    M1, M2 = [], []
    for f in FR: p, a = pose(T_(f)); q = Matrix.Translation(p); M1.append(q @ Matrix.Rotation(math.radians(a*3), 4, 'Y') @ Matrix.Rotation(.5-.03*min(T_(f), HIT), 4, 'Z')); d = T_(f)-HIT; M2.append(q @ Matrix.Translation((0, 0, 60*in2(ramp(d, 6, 16))*6)) @ Matrix.Rotation(math.radians(a), 4, 'Y'))
    bake(b, FR, M1); bake(cab, FR, M2); area('kick', (-1500, -3400, 300), (0, 0, ZR), 1800, 2.2e7, '#DCE7FF')
    global WHERE; WHERE = dict(ball=(b, (0, 0, 0)))
    def fn(f):
        t = T_(f); p, _ = pose(t); c = path_cam([(-3, (-190., -420., -150.), (20., 0, 30.), 10., 24, 40.), (10, (-330., -640., -260.), (-60., 0, -40.), 6., 24, 40.)])(t) if False else None
        L_ = spline(t, [(-3, np.array([-150., -330., -190.])), (10, np.array([-260., -560., -330.])), (24, np.array([-520., -1050., -420.])), (40, np.array([-1150., -3150., -1050.])), (54, np.array([-1330., -3780., -1250.])), (66, np.array([-1290., -3600., -1200.])), (74, np.array([-150., -900., -180.])), (81, np.array([-4., -150., 14.]))]); at_ = spline(t, [(-3, np.array([20., 0, 40.])), (10, np.array([-30., 0, 10.])), (24, np.array([-330., 0, -120.])), (40, np.array([-1020., 0, -480.])), (66, np.array([-1110., 0, -640.])), (74, np.array([-90., 0, -10.])), (81, np.array([0., 0, 6.]))]); q = smooth(ramp(t, 14, 42)); base = p*(1-q)+bp*q; ro = float(spline(t, [(-3, 11.), (12, 7.), (30, -5.), (44, 0.), (66, 1.), (80, -8.)])); le = float(spline(t, [(-3, 22.), (24, 23.), (42, 28.), (66, 28.), (80, 30.)])); return dict(loc=tuple(base+L_), at=tuple(base+at_), roll=ro, lens=le, fstop=200.)
    Cam(cam, fn, FR); return None, lambda f: dict(ev=.06, bloom=.05, vig=.13, contrast=1.12, sat=1.03)
