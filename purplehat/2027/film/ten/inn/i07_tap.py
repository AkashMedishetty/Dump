"""336-384: tap in. A badge against a round reader in the dark: its ring turns blue, and the light runs off through the hall, frame after frame.
384-468: walk in. Glass gates swing open ahead of us, one row after the other, on the beat; then the great doors, and the morning behind them."""
from ten.kit import *
from ten.inn.i06_clip import badge, BH
A, W0 = START['i07_tap'], START['i08_walk']; BOUNCES = (4, 2); TAP = 14; ROWS = (150., 520., 890.); PITCH = 118.; RX, RZ = 46., 101.; DOOR = 1560.      # gates: how far away; reader; the doors
OPEN = (30, 54, 72); DOORS = (84, 116)
def strips(boxes, mat, name='strip'):
    V, F = [], []
    for x0, x1, y0, y1, z0, z1 in boxes: b = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F += [tuple(b+i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh_obj(name, V, F, mat, False)
def glass(name='i-glass'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, g, x, f, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (.80, .90, 1., 1); g.inputs['Roughness'].default_value = .03; f.inputs[0].default_value = 1.55; K(f.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); world('#0A1440', '#04071C', .55); fl, k = fresh('i-floor', '#070B26', rough=.12, spec=.55); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; K_(rng(noise(P, .02, 4, .6), .35, .7, .07, .20), b.inputs['Roughness']); K_(bump(noise(P, .05, 2, .5), .05, 1.), b.inputs['Normal']); mesh_obj('floor', [(-900, -400, 0), (900, -400, 0), (900, 4200, 0), (-900, 4200, 0)], [(0, 1, 2, 3)], fl, False)
    since = lambda f, y: T_(f)-TAP-1.-(y+30)/115.                                           # the light runs 27 m a second
    on = lambda f, y: 0. if since(f, y) < 0 else 1.+1.1*math.exp(-since(f, y)/3.)
    # frames of light, one behind the other
    ys = list(np.arange(-90., DOOR-60, 122.))
    for i, y in enumerate(ys):
        w, h, r = 330., 392., 2.0; m = glow('i-fr%d' % i, '#DDE8FF' if i % 3 else '#2D6BFF', FR, lambda f, y=y, i=i: (4.2 if i % 3 else 9.)*on(f, y)); o = strips([(-w-r, -w+r, y-r, y+r, 0, h), (w-r, w+r, y-r, y+r, 0, h), (-w, w, y-r, y+r, h-r, h+r)], m, 'frame'); o.visible_diffuse = False
    wl = coat('i-wallb', '#0D1C66', .5, .05); mesh_obj('left', [(-345, -400, 0), (-345, 4000, 0), (-345, 4000, 410), (-345, -400, 410)], [(0, 1, 2, 3)], wl, False); mesh_obj('right', [(345, -400, 0), (345, -400, 410), (345, 4000, 410), (345, 4000, 0)], [(0, 1, 2, 3)], wl, False); mesh_obj('ceil', [(-345, -400, 410), (345, -400, 410), (345, 4000, 410), (-345, 4000, 410)], [(0, 1, 2, 3)], wl, False)
    for y in (200, 640, 1080, 1420): a = area('fill', (0, y, 398), (0, y, 0), 420, 1., '#8FB2FF', 220); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.3e5+1.05e6*min(on(f, y), 1.6) for f in FR])
    # gates: posts with a light on top, two glass wings between them
    wh = coat('i-post', '#F3F6FC', .30, .04, spec=.5); gl = glass(); ed = emission('i-edge', '#5E93FF', 3.2); posts = [-2.5*PITCH+PITCH*j for j in range(6)]
    for r, y in enumerate(ROWS):
        for x in posts: rbox('post', 13., 128., 97., 5., wh, loc=(x, y+64, 50.)); ln = glow('i-top%d%g' % (r, x), '#2D6BFF', FR, lambda f, y=y, r=r: .6+7.*on(f, y)); q = strips([(x-1.1, x+1.1, y+8, y+120, 98.6, 99.2)], ln, 'light'); q.visible_diffuse = False
        op = lambda f, r=r: 88*back(ramp(T_(f), OPEN[r]-2, OPEN[r]+9), .9)
        for x in posts[:-1]:
            for sd in (-1, 1):
                hx = x+6.8 if sd < 0 else x+PITCH-6.8; g = empty('wing', (hx, y+64, 0)); gw = PITCH/2-8.4; mesh_obj('pane', [(0, 0, 14), (-sd*gw, 0, 14), (-sd*gw, 0, 92), (0, 0, 92)], [(0, 1, 2, 3)], gl, False, g); e = strips([(min(-sd*gw, -sd*(gw-.8)), max(-sd*gw, -sd*(gw-.8)), -.4, .4, 14, 92), (min(0, -sd*gw), max(0, -sd*gw), -.4, .4, 91.4, 92.2)], ed, 'rim'); e.parent = g; e.visible_diffuse = False
                bake(g, FR, [Matrix.Translation((hx, y+64, 0)) @ Matrix.Rotation(math.radians(-sd*op(f)*-1), 4, 'Z') for f in FR])
    # the reader on the right-hand post of our lane
    y0 = ROWS[0]+24; bl = principled('i-lens', '#05060F', rough=.08, coat=1., coat_rough=.02, spec=.6); turned_('dish', [(0, 0), (7.4, 0), (7.4, 1.5), (7.0, 2.0), (6.2, 2.1), (0, 2.1)], bl, 96, None, (posts[3], y0, 98.6)); rg = glow('i-ring', '#4F8BFF', FR, lambda f: 1.6+1.2*math.sin(T_(f)*.5) if T_(f) < TAP else 24.+60.*math.exp(-(T_(f)-TAP)/3.)); o = turned_('ring', [(5.4, 2.1), (5.4, 2.32), (6.3, 2.32), (6.3, 2.1)], rg, 96, None, (posts[3], y0, 98.6))
    global WHERE; WHERE = dict(ring=(o, (0, 0, 2.3)))
    lp = area('lit', (posts[3], y0, 103.), (posts[3], y0, 160), 13, 1., '#4F8BFF'); bake_value(lp.data, 'energy', FR, [900. if T_(f) < TAP else 1.4e4+3.4e4*math.exp(-(T_(f)-TAP)/3.) for f in FR])
    # our badge
    bd = badge(); M = []
    for f in FR:
        t = T_(f); u = out3(ramp(t, -3, TAP)); e = ramp(t, TAP, TAP+2); away = in2(ramp(t, 22, 40)); kn = .9*math.exp(-(t-TAP)/2.4)*math.cos((t-TAP)*1.6) if t >= TAP else 0; M.append(Matrix.Translation((posts[3]-1.5+17*(1-u)+34*away, y0-3.-13.*(1-u)-46*away, 102.4+16.*(1-u)*(1-.2*u)+kn+30*away)) @ Matrix.Rotation(math.radians(-16-22*(1-u)-30*away), 4, 'Z') @ Matrix.Rotation(math.radians(-58+24*(1-u)+20*away), 4, 'X') @ Matrix.Translation((0, 0, -3.)))
    bake(bd, FR, M, [T_(f) < 40 for f in FR]); s1 = area('soft', (posts[3]-70, y0-90, 190), (posts[3], y0, 104), 60, 6.0e4, '#DCE8FF'); area('warm', (posts[3]+80, y0+30, 150), (posts[3], y0, 104), 30, 3.4e4, '#FFB970')
    # the doors, and the light behind them
    dm = coat('i-door', '#1A4FE0', .38, .05, spec=.4); gd = brass(); sw = lambda f: 104*quint(ramp(T_(f), DOORS[0], DOORS[1])); mesh_obj('jamb', [(-345, DOOR, 0), (-190, DOOR, 0), (-190, DOOR, 410), (-345, DOOR, 410), (190, DOOR, 0), (345, DOOR, 0), (345, DOOR, 410), (190, DOOR, 410), (-190, DOOR, 370), (190, DOOR, 370), (190, DOOR, 410), (-190, DOOR, 410)], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], wl, False)
    for sd in (-1, 1):
        g = empty('leaf', (sd*190, DOOR, 0)); rbox('door', 188, 9, 368, 1.5, dm, loc=(-sd*94.6, 0, 185), parent=g); [rbox('panel', 140, 2, h, 1., dm, loc=(-sd*94.6, -5.0, z), parent=g) for h, z in ((120, 80), (170, 250))]; tube('bar', [(-sd*176, -13, 90), (-sd*176, -13, 170)], 2.0, gd, 20, 6, g); bake(g, FR, [Matrix.Translation((sd*190, DOOR, 0)) @ Matrix.Rotation(math.radians(-sd*sw(f)*-1), 4, 'Z') for f in FR])
    sky = glow('i-morning', '#EAF2FF', FR, lambda f: 5.5); mesh_obj('morning', [(-2600, DOOR+900, -400), (2600, DOOR+900, -400), (2600, DOOR+900, 1500), (-2600, DOOR+900, 1500)], [(0, 1, 2, 3)], sky, False).visible_diffuse = False; op_ = lambda f: math.sin(math.radians(min(sw(f), 90))); a = area('dawn', (0, DOOR+60, 200), (0, 0, 60), 360, 1., '#FFF1DC', 340); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.+5.2e7*op_(f) for f in FR])
    from phe3d.stage import person
    dk = principled('i-people', '#0B1A5C', rough=.8, spec=.1)                                                # and the people who are in already
    for q, (x, y, a) in enumerate(((-150, 330, .3), (-96, 520, -.2), (-60, 260, .1), (-24, 640, .4), (30, 700, -.3), (66, 300, -.15), (104, 480, .25), (150, 360, -.4), (-126, 760, .2), (0, 900, 0.), (88, 820, .1), (190, 620, -.1), (-190, 600, .1))): p = person(3+q, 'stand', dk, .016); k_ = 100. if max(p.dimensions) < 4 else 1.; p.scale = (k_,)*3; p.location = (x, DOOR+y, 0); p.rotation_euler = (0, 0, a)
    st = lambda t: 2.2*abs(math.sin(math.pi*(t-48)/12.))*ramp(t, 44, 56); cx = posts[2]+PITCH/2
    pc = path_cam([(-3, (posts[3]-20, y0-30, 121.), (posts[3]+1, y0-1, 101.), -14., 46, 9., (posts[3], y0-4, 104.)), (8, (posts[3]-17, y0-26, 116.), (posts[3]+.5, y0-1, 100.8), -9., 46, 9., (posts[3], y0-4, 104.)), (TAP+2, (posts[3]-15, y0-24.5, 113.), (posts[3], y0-1, 100.2), -5., 46, 9., (posts[3], y0-4, 104.)), (28, (posts[3]-24, y0-66, 124.), (posts[3]-14, y0+60, 100.), 3., 36, 8., (posts[3]-6, y0+40, 100.)), (40, (cx+10, 26., 142.), (cx+2, 400., 128.), 2., 25, 8., (cx, 260., 110.)), (52, (cx-4, 110., 146.), (cx, 700., 138.), -2.5, 23, 8., (cx, 420., 120.)), (72, (cx+4, 420., 148.), (cx, 1000., 146.), 2.5, 23, 8., (cx, 800., 120.)), (92, (cx-3, 800., 150.), (cx, 1400., 156.), -2., 24, 8., (cx, 1300., 140.)), (112, (cx, 1190., 152.), (cx, 1800., 168.), 1., 25, 8., (cx, 1560., 150.)), (135, (cx, 1640., 158.), (cx, 2300., 186.), 0., 26, 8., (cx, 2200., 160.))])
    def fn(f): t = T_(f); k = pc(t); q = st(t); k['loc'] = (k['loc'][0]+.8*math.sin(math.pi*(t-48)/12.)*ramp(t, 44, 56), k['loc'][1], k['loc'][2]+q); k['at'] = (k['at'][0], k['at'][1], k['at'][2]+q); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.18+.34*in2(ramp(T_(f), 100, 131)), thr=1.1, halo=0., vig=.18*(1-ramp(T_(f), 104, 128)), contrast=1.06, ev=1.3*in3(ramp(T_(f), 108, 131)))
