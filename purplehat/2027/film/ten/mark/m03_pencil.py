"""144-224: a pencil as big as a tower draws along a brass ruler. The lens lies on the paper; the point comes by, crumbs jump, the line shines, a shaving rolls over the sheet like a wave. The line is the upright of the h."""
from ten.mark.things import *
A = START['m03_pencil']; BOUNCES = (4, 2); Y0, Y1 = -5.2, 5.6; S0, S1 = 2, 50
def pos(t): return float(spline(t, [(-6, Y0-1.), (S0, Y0), (10, -3.1), (16, -2.4), (22, .1), (32, 2.6), (40, 4.4), (S1, Y1), (90, Y1)]))
def gauge():
    m, k = fresh('m-gauge', '#F0BE62', rough=.24, metal=1.)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = noise(mapping(P, (30., .5, 30.)), 1.6, 5, .7); s = noise(mapping(P, (3., 40., 3.)), .5, 3, .7); st = noise(P, .9, 6, .65); K_(rng(M('ADD', M('MULTIPLY', a, .72), M('MULTIPLY', st, .28)), .35, .65, .14, .38), b.inputs['Roughness']); K_(bump(M('ADD', a, M('MULTIPLY', rng(s, .68, .74, 0, 1), -.7)), .16, .004), b.inputs['Normal']); K_(mix_(rng(st, .52, .8, 0, .4, True), '#F2C168', '#C08A3C'), b.inputs['Base Color']); return m
def tip(hex_='#1F5BEA'):
    """A sharpened pencil on its point, its axis up: lead with facets, scalloped lacquer, the grain of the cedar."""
    root = empty('pencil'); n = 144; a = np.arange(n)/n*2*math.pi; r = .37; hexr = r*math.cos(math.pi/6)/np.cos((a+math.pi/6) % (math.pi/3)-math.pi/6); hexr = np.minimum(hexr, r*.985); sl = .165; lead_ = .115
    m, k = fresh('m-cedar', '#D8A271', rough=.62, spec=.2); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; g = noise(mapping(P, (16., 16., .8)), 1.4, 5, .65); kn = noise(mapping(P, (5., 5., 26.)), .9, 3, .6); K_(mix_(rng(g, .34, .66, 0, 1, True), '#B87A48', '#E9BE8E'), b.inputs['Base Color']); K_(bump(M('ADD', g, M('MULTIPLY', kn, .5)), .45, .012), b.inputs['Normal'])
    ld, k = fresh('m-lead', '#262B3C', rough=.30, spec=.6, metal=.5); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(mapping(P, (20., 20., 60.)), 1.2, 4, .7), .5, .01), b.inputs['Normal'])
    lac = principled('m-lacq', hex_, rough=.30, coat=.35, coat_rough=.10, spec=.3); V, F, MI = [], [], []
    rad = lambda z: .030+sl*z
    zl = lead_/sl; rows = [(np.full(n, .012), 0., 0), (np.full(n, .030), .012, 0), (np.full(n, rad(zl)), zl, 0), (np.full(n, rad(zl)), zl, 1)]+[(None, z, 1) for z in np.linspace(zl+.02, 2.25, 30)]
    for rr, z, mi in rows: q = np.minimum(rad(z), hexr-.012) if rr is None else rr; V += [(q[j]*math.cos(a[j]), q[j]*math.sin(a[j]), z) for j in range(n)]
    for i in range(len(rows)-1):
        for j in range(n): F.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)); MI.append(rows[i+1][2])
    F.append(tuple(range(n))[::-1]); MI.append(0); o = mesh_obj('wood', V, F, [ld, m], True, root); o.data.polygons.foreach_set('material_index', MI)
    zc = (hexr-.030)/sl+.035*np.sin(a*17)+.025*np.sin(a*29+1); V = [(hexr[j]*math.cos(a[j]), hexr[j]*math.sin(a[j]), z) for z in (0, 1) for j in range(n)]; V = [((hexr[j]-.014)*math.cos(a[j]), (hexr[j]-.014)*math.sin(a[j]), zc[j]-.02) for j in range(n)]+[(hexr[j]*math.cos(a[j]), hexr[j]*math.sin(a[j]), zc[j]+.012) for j in range(n)]+[(hexr[j]*math.cos(a[j]), hexr[j]*math.sin(a[j]), z) for z in (2.45, 17.) for j in range(n)]; lq = mesh_obj('lacquer', V, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in (0, 1, 2) for j in range(n)], lac, True, root)
    fo = principled('m-foil', '#FFFFFF', rough=.4, spec=.5); t = text('PhE', .1, fo) if False else None; return root
def shaving(name='shaving'):
    """A curl from the sharpener: a cone of thin cedar wound two and a half times, its rim scalloped and blue."""
    n, m = 260, 12; th = np.linspace(0, 2*math.pi*2.3, n); w = np.linspace(0, 1, m); V = []
    for i, a in enumerate(th):
        r0 = .30+.050*a; sc = .06*abs(math.sin(a*3.1)); wd = 1.05*min(1, (i/n+.12)*3, (1-i/n)*5+.15)
        for v in w: q = v*(wd+sc); rr = r0+q*.30; V.append((rr*math.cos(a), rr*math.sin(a), q*.95+.03*a))
    F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)]; md = principled('m-shave', '#F1D2A6', rough=.6, sss=.0); nt = md.node_tree
    if not md.get('tr'): o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = nt.nodes.new('ShaderNodeBsdfTranslucent'), nt.nodes.new('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin('#F6CB93'), 1); mx.inputs[0].default_value = .42; nt.links.new(nodes(md).outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface']); md['tr'] = 1
    ob = mesh_obj(name, V, F, [md, principled('m-lacq', '#1F5BEA', rough=.16, coat=.9)], True); ob.data.polygons.foreach_set('material_index', [1 if j >= m-3 else 0 for i in range(n-1) for j in range(m-1)]); so = ob.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012; return ob
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); s_ = daylight(az=28, el=24, power=8.0, hex_='#FFE6C4', sky_hex='#6F9CFF', sky=.50, angle=.45); gobo(s_, (-.5, 1.5, 0), 60, (3, 2), (11., 9.5), .7, 20, 12, 8, (.6, -.6), 260)
    # the line on the paper: the tooth of the sheet takes the graphite
    m = cotton('m-cotton', '#FFFFFF', '#F0EEEA'); nt = m.node_tree; b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']; s = N('ShaderNodeSeparateXYZ'); K_(P, s.inputs[0]); v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), FR, [pos(T_(f)) for f in FR]); hw = .12
    wob = M('MULTIPLY', M('SUBTRACT', noise(mapping(P, (0., 1., 0.)), 1.5, 4, .6), .5), .035); x = M('ABSOLUTE', M('ADD', s.outputs[0], wob)); im = next(q for q in nt.nodes if q.type == 'TEX_IMAGE').outputs[0]; press = rng(x, hw*.45, hw*1.25, 1., 0., True); gr = noise(P, 34., 4, .8); tooth = M('ADD', M('MULTIPLY', im, .75), M('MULTIPLY', gr, .45)); k = rng(M('ADD', tooth, M('MULTIPLY', press, .62)), .82, 1.0, 0, 1, True); k = M('MULTIPLY', k, M('MULTIPLY', M('GREATER_THAN', press, .001), M('MULTIPLY', M('LESS_THAN', s.outputs[1], v.outputs[0]), M('GREATER_THAN', s.outputs[1], Y0))))
    old = b.inputs['Base Color'].links[0].from_socket; K_(mix_(k, old, mix_(gr, '#1C2133', '#565D74')), b.inputs['Base Color']); K_(rng(k, 0, 1, .92, .30), b.inputs['Roughness']); K_(M('MULTIPLY', k, .55), b.inputs['Metallic']); K_(rng(k, 0, 1, .1, .6), b.inputs['Specular IOR Level'])
    XX, YY = mesh_xy((-16, 20, -24, 12), 300); w = gaussian_filter(np.random.default_rng(6).normal(0, 1, XX.shape), 18); field('sheet', XX, YY, w/w.std()*.015, m); lint(420, (-3.5, 3, -6, 9), principled('m-hair', '#FFFFFF', rough=.9), r=.0028, seed=3)
    # construction lines, thin, that were there before
    pl = principled('m-guide', '#7F9BE8', rough=.9)
    for y in (Y0, Y1): mesh_obj('guide', [(-20, y-.012, .012), (20, y-.012, .012), (20, y+.012, .012), (-20, y+.012, .012)], [(0, 1, 2, 3)], pl, False)
    # ruler: bevelled brass, engraved
    br = gauge(); W_ = 3.0; x0 = -.42; prof = [(x0, .0), (x0, .045), (x0-.75, .19), (x0-W_, .19), (x0-W_, 0)]; mesh_obj('ruler', [(x, y, z+.01) for y in (-17, 23) for x, z in prof], [(i, i+1, i+6, i+5) for i in range(4)]+[(0, 5, 9, 4)], br, False); dk = principled('m-engr', '#2A1A08', rough=.7); V, Fc = [], []; zf = lambda x: .012+.045+(x0-x)/.75*.145 if x > x0-.75 else .203
    for i in range(-80, 161):
        y = i*.1; l = .62 if i % 10 == 0 else .44 if i % 5 == 0 else .28; q = len(V); V += [(x0-.06, y-.0065, zf(x0-.06)), (x0-.06-l, y-.0065, zf(x0-.06-l)), (x0-.06-l, y+.0065, zf(x0-.06-l)), (x0-.06, y+.0065, zf(x0-.06))]; Fc.append((q, q+3, q+2, q+1))
    mesh_obj('ticks', V, Fc, dk, False)
    for i in range(-7, 15): text(str(i+8), .50, dk, (x0-1.12, i*1., .204), (0, 0, math.pi/2), 'AnekLatin-SemiBold', 0.)
    room_(18.); blue_far()
    # the pencil
    pc_ = tip(); lean = Matrix.Rotation(math.radians(-24), 4, 'Y') @ Matrix.Rotation(math.radians(0), 4, 'X') if False else Matrix.Rotation(math.radians(27), 4, Vector((.88, .48, 0)))
    def Mp(f):
        t = T_(f); v = pos(t+.5)-pos(t-.5); up_ = 7.*in2(ramp(t, S1+1, S1+9)); return Matrix.Translation((.004*math.sin(t*2.7)*min(1, v*8)+1.6*in2(ramp(t, S1+1, S1+9)), pos(t), .004+.006*abs(math.sin(t*1.9))*min(1, v*8)+up_)) @ lean @ Matrix.Rotation(math.radians(6*math.sin(t*.13)), 4, 'Z')
    bake(pc_, FR, [Mp(f) for f in FR])
    # crumbs: born at the point, they jump aside and stay
    g = np.random.default_rng(5); gm = principled('m-crumb', '#1D2234', rough=.35, spec=.6, metal=.4); pts = [(g.uniform(0, 6.28), g.uniform(.10, .55)*g.choice([1, 1, 1, 1.8]), g.uniform(.006, .022), g.uniform(S0, S1)) for _ in range(150)]
    for i, (a, d, r, tb) in enumerate(pts):
        V, Fc = ball_part((0, 0, 0), r, (1, g.uniform(.5, 1), g.uniform(.5, .9)), 4, 6); o = mesh_obj('crumb', V, Fc, gm, False); y = pos(tb); dx, dy = d*abs(math.cos(a)), d*math.sin(a)*.6
        bake(o, FR, [Matrix.Translation((dx*out3(ramp(T_(f), tb, tb+6)), y+dy*out3(ramp(T_(f), tb, tb+6)), r*.6+.32*d*math.sin(math.pi*ramp(T_(f), tb, tb+6)))) @ Matrix.Rotation(3*a+8*out3(ramp(T_(f), tb, tb+7)), 4, 'X') for f in FR], [T_(f) >= tb for f in FR])
    # the shaving rolls in
    sh = shaving(); bake(sh, FR, [Matrix.Translation((mix(5.4, 1.75, out3(ramp(T_(f), 20, 58))), 3.5+.5*smooth(ramp(T_(f), 20, 58)), .92)) @ Matrix.Rotation(math.radians(-250*(1-out3(ramp(T_(f), 20, 58)))+20), 4, 'Y') @ Matrix.Rotation(math.radians(82), 4, 'X') @ Matrix.Rotation(math.radians(30), 4, 'Z') for f in FR]); sh2 = shaving(); sh2.matrix_world = Matrix.Translation((3.2, -1.2, .80)) @ Matrix.Rotation(math.radians(70), 4, 'Y') @ Matrix.Scale(.8, 4)
    area('front', (20, -26, 20), (0, 0, 0), 18, 1500., '#DCE7FF'); area('strip', (-26, 14, 22), (0, 1, 0), 34, 4200., '#FFFFFF', 8)
    area('over', (6, -2, 46), (0, -1, 0), 44, 5200., '#FFF6E6', 30)
    global WHERE; WHERE = dict(tip=(pc_, (0, 0, 0)))
    pc = path_cam([(-3, (1.5, Y0+3.4, .34), (.1, Y0+.2, .5), 0., 30, 16.), (8, (1.25, -1.9, .30), (.05, -3.3, .62), 4., 30, 16.), (17, (1.15, -1.0, .32), (.0, -2.2, .7), 7., 30, 16.), (25, (1.35, -1.2, .55), (.0, 1.0, .75), 2., 28, 16.), (34, (1.7, -1.9, 1.5), (.1, 3.2, .5), -5., 28, 16.), (45, (1.25, -4.2, 6.8), (.15, 1.9, 0.), -6., 32, 14.), (56, (1.7, -4.2, 20.6), (1.65, -3.5, 0.), -2., 35, 13.), (74, (1.65, -3.8, 20.), (1.65, -3.45, 0.), 0., 35, 13.), (82, (-1.2, -1.6, 9.), (-3.4, .2, 0.), 12., 35, 13.)])
    def fn(f): t = T_(f); k = pc(t); k['focus'] = (0, pos(t), .25) if t < 34 else k['at']; return level(k, tuple(mix(np.array([0, 0, 1.]), np.array([0, 1., 0]), smooth(ramp(t, 30, 44)))))
    Cam(cam, fn, FR); return None, lambda f: dict(ev=.16, bloom=.05, vig=.14, contrast=1.13, sat=1.03)
