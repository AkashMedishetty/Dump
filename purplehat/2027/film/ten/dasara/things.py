"""The tools of a crew, worn and clean, in their road case; marigolds on strings; the hand with the sandal paste; the morning. 1 unit = 1 cm.
The foam's upper side is z = 0, x to the right, y away from us. The case stands on a blue floor."""
from ten.kit import *
from ten.bathukamma.things import marigold, mum, petal_mat, put_, stance
from ten.dasara.edit import LAND, DOTS
CW, CD, ZB, ZR, LIDH = 50., 72., -17., 2.6, 19.                                               # the case: width, depth, floor, rim of the lower half, height of the lid
S1, ROLL, DRILL, MEAS, MIC, TORCH, WT, BITS = (17.2, 17.), (.2, 20.), (-7.5, -4.5), (-14.5, 23.5), (-9.5, -29.2), (12.5, -29.2), (12., -9.), (9.6, 14.2)

# ------------------------------------------------------------------ materials: used for years, wiped yesterday
def worn(name, paint, under='#C9CED8', rough=.36, wear=.5, metal=0., s=1., coat_=.25, dirt='#1A1F33', under_metal=1.):
    """Paint with scratches in two directions and chips down to the metal, and the soft dullness of hands."""
    m, k = fresh(name, paint, rough=rough, metal=metal, coat=coat_, coat_rough=.25, spec=.45)
    if not k: return m
    b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; line = lambda q, sc, a, c: rng(noise(mapping(P, q), sc, 4, .62, .4), a, c, 0, 1, True)
    l1 = line((2.6*s, .10*s, 1.4*s), 1.9, .655, .675); l2 = line((.13*s, 2.3*s, 1.2*s), 1.7, .665, .685); gate = rng(noise(P, .22*s, 3, .6), .42, .62, 0, 1, True); chip = rng(noise(P, 1.5*s, 8, .72), .665-.05*wear, .675-.05*wear, 0, 1, True); w = M('MINIMUM', 1., M('ADD', M('MULTIPLY', M('MAXIMUM', l1, l2), M('MULTIPLY', gate, .75*wear+.2)), chip)); hand = noise(P, .5*s, 6, .65); grime = rng(noise(P, .8*s, 7, .7), .52, .78, 0, .34, True)
    K(mix_(w, mix_(grime, paint, dirt), under), b.inputs['Base Color']); K(M('MAXIMUM', metal, M('MULTIPLY', w, under_metal)), b.inputs['Metallic']); K(rng(hand, .3, .7, rough-.12, rough+.20), b.inputs['Roughness']); K(bump(M('SUBTRACT', M('MULTIPLY', noise(P, 6.*s, 3, .6), .15), w), .35, .02), b.inputs['Normal']); return m
def steel_(name='d-steel', hex_='#C4CAD6', rough=.24, s=1.): return worn(name, hex_, '#F2F4F8', rough, .35, 1., s, 0., '#6E7688')
def rubber_(name='d-rubber', hex_='#0C1236'): return worn(name, hex_, '#49557F', .62, .30, 0., 1., 0., '#2A3358', 0.)
def foam_mat():
    m, k = fresh('d-foam', '#1D5BF0', rough=.95, spec=.10, sheen=.25, sheen_tint='#86AEFF')
    if k: b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; q = noise(P, 9., 3, .65); K(bump(q, .55, .05), b.inputs['Normal']); K(mix_(rng(q, .35, .65, 0, 1, True), '#1546D6', '#2D6BFF'), b.inputs['Base Color'])
    return m
def floor_mat():
    """Painted boards: electric blue, years of cases dragged over them."""
    m, k = fresh('d-floor', '#1F5BEA', rough=.42, spec=.4)
    if not k: return m
    b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K(P, sp.inputs[0]); fr = M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('DIVIDE', sp.outputs[0], 19.)), .5)); gap = rng(fr, .487, .496, 0, 1, True); bd = M('FLOOR', M('DIVIDE', sp.outputs[0], 19.)); tone_ = M('FRACT', M('MULTIPLY', M('SINE', M('MULTIPLY', bd, 12.9)), 437.5)); g = noise(mapping(P, (1.3, .05, 1.)), 1.1, 6, .66, .4); scr = rng(noise(mapping(P, (.9, .045, 1.)), 1.3, 7, .75, .5), .655, .675, 0, .55, True); sc2 = rng(noise(mapping(P, (.05, .8, 1.)), .9, 7, .75, .5), .675, .69, 0, .5, True)
    c = mix_(M('MULTIPLY', tone_, .5), '#1F5BEA', '#2A68F4'); c = mix_(rng(g, .45, .75, 0, .35, True), c, '#1748CC'); c = mix_(M('MAXIMUM', scr, sc2), c, '#8FB4FF'); c = mix_(gap, c, '#0A2478'); K(c, b.inputs['Base Color']); K(rng(noise(P, .06, 5, .6), .3, .7, .30, .52), b.inputs['Roughness']); K(bump(M('SUBTRACT', M('MULTIPLY', g, .4), M('MULTIPLY', gap, 2.)), .3, .08), b.inputs['Normal']); return m
def sandal(): return principled('d-sandal', '#F0D9A4', rough=.75, sss=.15, bump=(9., .5, .03))

# ------------------------------------------------------------------ building
def solid2(name, outer, holes, th, bevel, mat, z=0., parent=None, res=3):
    """A plate from an outline with holes, lying flat, its underside at z, all edges rounded."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = th/2-bevel; c.bevel_depth = bevel; c.bevel_resolution = res; c.offset = -bevel
    for P in [outer]+list(holes): s = c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u = True; [setattr(p, 'co', (x, y, 0, 1)) for p, (x, y) in zip(s.points, P)]
    o = link(bpy.data.objects.new(name, c), parent); c.materials.append(mat); o.location = (0, 0, z+th/2); return o
def circ(r, cx=0., cy=0., n=48, a0=0., a1=2*math.pi): return [(cx+r*math.cos(a), cy+r*math.sin(a)) for a in np.linspace(a0, a1, n, endpoint=abs(a1-a0) < 6.28)]
def rr(w, h, r, cx=0., cy=0., n=8): return [(x+cx, y-h/2+cy) for x, y in rounded(w, h, r, n)]
def round_poly(P, r, n=6):
    """A polygon with every corner rounded; r a number or one for each corner."""
    P = [np.array(p, float) for p in P]; out = []
    for i, p in enumerate(P):
        a, b = P[i-1]-p, P[(i+1) % len(P)]-p; la, lb = np.linalg.norm(a), np.linalg.norm(b); q = min(r[i] if isinstance(r, (list, tuple)) else r, la*.48, lb*.48); s, e = p+a/la*q, p+b/lb*q
        out += [tuple((1-t)**2*s+2*t*(1-t)*p+t*t*e) for t in np.linspace(0, 1, n)]
    return out

# ------------------------------------------------------------------ the tools. Each is built at the origin
def spanner(L=25.):
    """A combination spanner: open jaw above, ring below."""
    g = empty('spanner'); m = steel_('d-span', '#BCC3D0', .22); h = L/2; w = .95; R1, R2 = 2.75, 2.05
    a = np.radians(np.linspace(-62, 242, 40)); top = np.array([0, h-R1]); jaw = np.radians(15); J = lambda x, y: (top[0]+x*math.cos(jaw)-y*math.sin(jaw), top[1]+x*math.sin(jaw)+y*math.cos(jaw)); jw = 1.18
    head = [(R1*math.cos(t), R1*math.sin(t)) for t in np.linspace(math.radians(-60), math.radians(62), 18)]+[(jw, 2.35), (jw, -.45), (jw*.55, -.95), (-jw*.55, -.95), (-jw, -.45), (-jw, 2.35)]+[(R1*math.cos(t), R1*math.sin(t)) for t in np.linspace(math.radians(118), math.radians(240), 18)]
    out = [(w, -h+R2+1.9)]+[(w*.82, 0)]+[(w, h-R1-3.)]+[J(x, y) for x, y in head]+[(-w, h-R1-3.), (-w*.82, 0), (-w, -h+R2+1.9)]+[(R2*math.cos(t), -h+R2+R2*math.sin(t)) for t in np.linspace(math.radians(118), math.radians(422), 40)]
    ring = [(1.18*(1+.10*math.cos(12*t))*math.cos(t), -h+R2+1.18*(1+.10*math.cos(12*t))*math.sin(t)) for t in np.linspace(0, 2*math.pi, 96, endpoint=False)]
    solid2('span', out, [ring], .82, .20, m, -.35, g); solid2('panel', rr(1.05, 11.5, .5, 0, 0), [], .10, .04, steel_('d-span2', '#A4ACBC', .34), .43, g); t = text('19', 1.05/TYPE_K, principled('d-eng', '#39415A', rough=.5), (0, 3.4, .545), (0, 0, -math.pi/2), 'AnekLatin-ExpandedSemiBold', 0., parent=g); text('19', 1.05/TYPE_K, principled('d-eng', '#39415A'), (0, -3.6, .545), (0, 0, -math.pi/2), 'AnekLatin-ExpandedSemiBold', 0., parent=g); return g
def roll_():
    """White gaffer tape, half used: the cloth in fine rings, a thumbprint of dirt, the loose end torn."""
    g = tape_roll((0, 0, 0), 5.5, 3.85, 4.8, '#F1F2F4', 'd-tape'); m = bpy.data.materials['d-tape']; n = next((x for x in m.node_tree.nodes if x.type == 'MIX' and x.outputs[2].links and x.outputs[2].links[0].to_socket.name == 'Base Color'), None)
    if n: n.inputs[6].default_value = (*lin('#E3E6EC'), 1); n.inputs[7].default_value = (*lin('#FAFAF8'), 1)
    a = np.linspace(.2, 1.25, 26); r = 5.5+.05+.55*np.clip((a-.55)/.7, 0, 1)**1.8; V = []
    for i, (t, q) in enumerate(zip(a, r)): V += [(q*math.cos(t), q*math.sin(t), .06+(.10*hash1(i, 1) if i == 25 else 0)), (q*math.cos(t), q*math.sin(t), 4.74)]
    o = mesh_obj('end', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(25)], m, True, g); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .05; return g
def drill():
    """A cordless drill lying on its side: nose to the left, handle down."""
    g = empty('drill'); bl = worn('d-dblue', '#1C55EE', '#9FB6F2', .40, .55, 0., .8, .2, '#0B1B5E', 0.); dk = rubber_(); wh = worn('d-dwhite', '#ECEFF5', '#8D97B0', .42, .5, 0., .9, .1, '#7C86A4', 0.); st = steel_('d-chuck', '#9EA6B6', .28)
    turned_('motor', [(0, -4.6), (2.2, -4.6), (3.0, -4.3), (3.45, -3.4), (3.5, 2.6), (3.3, 3.3), (0, 3.3)], bl, 72, g, (2.6, 4.2, 1.5), 'x'); turned_('gear', [(0, -3.2), (2.7, -3.2), (3.05, -2.6), (3.2, 1.2), (3.35, 1.6), (0, 1.6)], wh, 72, g, (-3.4, 4.2, 1.5), 'x'); turned_('band', [(3.52, -.35), (3.62, -.25), (3.62, .25), (3.52, .35)], dk, 72, g, (-1.4, 4.2, 1.5), 'x')
    turned_('chuck', [(0, -4.6), (.8, -4.6), (1.2, -4.2), (1.75, -3.0), (1.95, -2.4), (1.95, 0), (2.1, .2), (2.1, 1.4), (1.5, 1.6), (0, 1.6)], st, 60, g, (-8., 4.2, 1.5), 'x'); [rbox('rib', 1.9, .16, .16, .05, dk, 2, (-9.2, 4.2+1.96*math.cos(a), 1.5+1.96*math.sin(a)), g) for a in np.linspace(0, 2*math.pi, 26, endpoint=False)]; turned_('bit', [(0, -4.4), (.32, -4.4), (.34, 0), (0, 0)], steel_(), 16, g, (-12.4, 4.2, 1.5), 'x')
    H = round_poly([(.2, 4.6), (5.4, 4.6), (6.6, .5), (5.7, -4.5), (5.9, -9.2), (.9, -9.2), (1.3, -5.), (.5, -1.6)], [.3, .3, 1.6, 2., .5, .5, 2., 1.2], 10); solid2('grip', H, [], 4.2, .45, bl, -.75, g, 5); solid2('rubber', round_poly([(3.9, 1.4), (6.75, .5), (5.95, -4.5), (6.05, -8.4), (4.2, -8.4), (3.9, -4.4)], .7), [], 4.5, 1.2, dk, -.9, g, 5)
    solid2('trigger', round_poly([(-.5, .2), (1.2, .2), (1.6, -2.4), (.5, -2.6), (-.4, -1.2)], .35), [], 1.7, .4, dk, .5, g); solid2('battery', rr(11.2, 5.2, .9, 2.6, -12.), [], 6.2, .8, dk, -1.75, g, 5); solid2('bat2', rr(9.4, 1.5, .5, 3., -9.9), [], 5.4, .6, bl, -1.35, g, 4); solid2('lab', rr(6.4, 2.6, .3, 2.6, -12.3), [], .06, .02, wh, 4.44, g); text('18 V', 1.5/TYPE_K, principled('d-ink', '#1B0850', rough=.6), (2.6, -12.3, 4.52), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., parent=g)
    for i in range(5): rbox('vent', .28, 1.9, .3, .1, principled('d-hole', '#070B22', rough=.8), 3, (4.+.75*i-1.2, 4.2, 4.93), g)
    return g
    s = solid2('strip', rr(5.4, 1.9, .12, .4, 6.), [], .05, .02, wh, 4.62, g); s.rotation_euler = (-.36, 0, .02); s.location = (0, .75, 5.0); t = text('Crew 2', 1.25/TYPE_K, principled('d-ink', '#1B0850'), (.4, 6.55, 4.50), (-.36, 0, .02), 'AnekLatin-ExpandedSemiBold', 0., parent=g); return g
def micro():
    """A stage microphone that has been dropped now and then."""
    g = empty('mic'); bd = worn('d-mbody', '#141C48', '#B9C2D6', .34, .6, 0., 1.1, .3); st = steel_('d-mring', '#C2C8D4', .2); turned_('body', [(0, -9.6), (.95, -9.6), (1.05, -9.4), (1.12, -8), (1.5, 2.6), (1.75, 3.6), (2.25, 4.4), (2.35, 4.7), (0, 4.7)], bd, 72, g, axis='x'); turned_('ring', [(2.38, 4.6), (2.5, 4.7), (2.5, 5.3), (2.38, 5.4)], st, 72, g, axis='x'); turned_('sw', [(1.2, -1), (1.25, -1), (1.25, 1), (1.2, 1)], bd, 24, g, axis='x')
    m, k = fresh('d-grille', '#C9CFDB', rough=.30, metal=1.)
    if k: b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; a = N('ShaderNodeAttribute'); a.attribute_name = 'uvw'; sp = N('ShaderNodeSeparateXYZ'); K(a.outputs['Vector'], sp.inputs[0]); w = M('MULTIPLY', M('ABSOLUTE', M('SINE', M('MULTIPLY', M('ADD', sp.outputs[0], sp.outputs[1]), 62.))), M('ABSOLUTE', M('SINE', M('MULTIPLY', M('SUBTRACT', sp.outputs[0], sp.outputs[1]), 62.)))); K(bump(w, 1., .06), b.inputs['Normal']); K(mix_(rng(w, .02, .32, 0, 1, True), '#1B2238', '#D5DAE4'), b.inputs['Base Color']); K(rng(w, .02, .3, 0, 1, True), b.inputs['Metallic'])
    nu, nv = 40, 80; V, U = [], []
    for i in range(nu):
        t = math.pi*(.0+i/(nu-1)*.78); r, x = 2.62*math.sin(t), 7.5+2.75*math.cos(t)
        for j in range(nv): p = 2*math.pi*j/nv; V.append((x, r*math.cos(p), r*math.sin(p))); U.append((t, p*.42 if p < math.pi else (2*math.pi-p)*.42, 0))
    o = mesh_obj('grille', V, quads_(nu, nv), m, True, g); at_ = o.data.attributes.new('uvw', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.array(U, np.float32).ravel()); turned_('belt', [(2.66, 7.0), (2.78, 7.05), (2.78, 7.55), (2.66, 7.6)], st, 72, g, axis='x'); return g
def quads_(nu, nv): return [(i*nv+j, i*nv+(j+1) % nv, (i+1)*nv+(j+1) % nv, (i+1)*nv+j) for i in range(nu-1) for j in range(nv)]
def torch():
    """An aluminium torch, the anodising gone where it is held."""
    g = empty('torch'); m = worn('d-torch', '#2148C8', '#DDE2EC', .30, .75, .6, 1.3, .1); st = steel_(); turned_('tail', [(0, -7), (1.2, -7), (1.45, -6.8), (1.45, -5.4), (1.35, -5.2), (1.35, 2.2), (1.6, 2.6), (2.1, 3.9), (2.15, 6.6), (2.0, 6.9), (1.75, 6.9), (1.7, 6.2), (0, 6.)], m, 72, g, axis='x'); turned_('lens', [(0, 6.35), (1.7, 6.35), (1.7, 6.45), (0, 6.45)], principled('d-lens', '#DCE8FF', rough=.05, spec=.8, coat=1.), 48, g, axis='x')
    V, F, b = [], [], 0
    for i in range(12):
        for j in range(26): a = 2*math.pi*(j+.5*(i % 2))/26; p = (-4.6+i*.48, 1.36*math.cos(a), 1.36*math.sin(a)); v, f = ball_part(p, .15, (1, 1, 1), 4, 6); V.append(v); F += [tuple(q+b for q in t) for t in f]; b += len(v)
    mesh_obj('knurl', np.vstack(V), F, m, True, g); [turned_('groove', [(2.17, x), (2.2, x+.1), (2.17, x+.2)], st, 60, g, axis='x') for x in (4.5, 5.2)]; rbox('button', 1., .8, .3, .12, rubber_(), 4, (-.0, 0, 1.4), g); return g
BLADE_W = 1.9
def measure(FR=None, out=None):
    """A tape measure standing on its foot, mouth towards us (-y). out(f): how many cm of the blade are out. Returns root."""
    g = empty('measure'); wh = worn('d-meas', '#F1F3F7', '#97A1BA', .34, .55, 0., 1.1, .25, '#8089A6', 0.); bl = rubber_('d-mrub', '#1746D8'); st = steel_()
    prof = round_poly([(-3.7, 0), (3.6, 0), (3.6, 4.2), (1.6, 6.4), (-1.9, 6.4), (-3.7, 4.6)], [.5, .8, 1.6, 1.4, 1.4, 1.3], 8); o = solid2('body', prof, [], 3.7, .55, wh, 0, g, 5); o.matrix_basis = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); [setattr(q, 'matrix_basis', Matrix.Translation((sx*1.75, 0, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))) for sx, q in ((s, solid2('bump', round_poly([(-3.75, -.02), (3.65, -.02), (3.65, 1.5), (-3.75, 1.5)], .5), [], .7, .2, bl, 0, g)) for s in (-1, 1))]
    for sx in (-1, 1): turned_('disc', [(0, 0), (2.05, 0), (2.15, .06), (2.0, .16), (0, .18)][::1], bl, 60, g, (sx*1.86, -.1, 3.1), 'x').scale = (1, 1, sx)
    rbox('lock', 1.5, 1.6, .7, .25, bl, 4, (0, -1.6, 6.45), g); rbox('mouth', 2.3, .3, .8, .08, principled('d-hole', '#070B22', rough=.8), 3, (0, -3.62, .55), g); q = empty('blade', (0, 0, 0), g); L = 7.1; n = 30
    V = [(BLADE_W/2*u, y, .14+.18*u*u) for y in np.linspace(0, L, n) for u in np.linspace(-1, 1, 7)]; ye = principled('d-blade', '#FFF7DC', rough=.35, coat=.3); mesh_obj('blade', V, [(i*7+j, i*7+j+1, (i+1)*7+j+1, (i+1)*7+j) for i in range(n-1) for j in range(6)], ye, True, q); ik = principled('d-ink', '#1B0850', rough=.6); T = []
    for i in range(1, int(L*2)): y = i*.5; w = .75 if i % 2 == 0 else .42; T.append((np.array([(-BLADE_W/2+.02, y-.03, .33), (-BLADE_W/2+w, y-.03, .20), (-BLADE_W/2+w, y+.03, .20), (-BLADE_W/2+.02, y+.03, .33)]), [(0, 1, 2, 3)], 0))
    merged('ticks', T, [ik], False, q)
    for i in range(1, 7): text(str(i), .78/TYPE_K, ik, (.38, i, .215), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., parent=q)
    rbox('hook', BLADE_W+.2, .10, .95, .04, st, 3, (0, -.05, -.05), q); place = lambda e: Matrix.Translation((0, -3.75-e, .10))
    q.matrix_basis = place(0.)
    if out: bake(q, FR, [place(out(f)) for f in FR])
    return g
def bits(tiny=True):
    """Five screwdriver bits standing in the foam, the last one much smaller than the rest."""
    g = empty('bits'); st = steel_('d-bit', '#AEB6C6', .25)
    for i, (r, h) in enumerate(((.46, 3.1), (.46, 3.1), (.42, 2.8), (.40, 2.5), (.26, 1.75))):
        y = 4.2-2.1*i; turned_('shank', [(r*1.0, -1.5), (r*1.0, h*.45), (r*.62, h*.55), (r*.62, h*.92), (r*.30, h), (0, h)], st, 6, g, (0, y, 0)); turned_('collar', [(r*1.02, h*.20), (r*1.12, h*.24), (r*1.12, h*.36), (r*1.02, h*.40)], worn('d-col%d' % (i % 2), ('#1C55EE', '#F0F2F7')[i % 2], s=3., under_metal=1.), 24, g, (0, y, 0))
    return g
AER, KNOB = (1.55, .2), (-1.35, .2)
def walkie(FR=None, led=None, turn=None, disp=None):
    """A radio standing in the foam up to its waist, face towards us. led(f), disp(f): how bright, turn(f): the volume knob in degrees."""
    g = empty('walkie'); FR = FR or [0]; bd = worn('d-wbody', '#10183F', '#7C89AE', .44, .62, 0., 1.2, .1, '#2B3763', 0.); ru = rubber_('d-wrub', '#0A0F2C'); wh = worn('d-dwhite', '#ECEFF5', '#8D97B0', .42, .5, 0., .9, .1, '#7C86A4', 0.)
    prof = round_poly([(-3.0, -5.), (3.0, -5.), (3.1, 7.2), (2.6, 8.), (-2.6, 8.), (-3.1, 7.2)], [.8, .8, .8, .8, .8, .8]); X = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); o = solid2('body', prof, [], 3.3, .5, bd, -1.65, g, 5); o.matrix_basis = X
    up = lambda q, y=-1.68: setattr(q, 'matrix_basis', Matrix.Translation((0, y, 0)) @ X); up(solid2('face', round_poly([(-2.45, .3), (2.45, .3), (2.5, 7.0), (-2.5, 7.0)], .5), [], .16, .06, ru, 0, g)); [rbox('slot', 3.6, .10, .22, .05, principled('d-hole', '#070B22', rough=.8), 2, (0, -1.80, .9+.46*i), g) for i in range(5)]
    e = glow('d-disp', '#9CC4FF', FR, lambda f: .10+3.6*(disp(f) if disp else 0.)); rbox('win', 3.7, .10, 2.0, .10, ru, 3, (0, -1.80, 5.3), g); q = mesh_obj('disp', [(-1.65, -1.862, 4.5), (1.65, -1.862, 4.5), (1.65, -1.862, 6.1), (-1.65, -1.862, 6.1)], [(0, 1, 2, 3)], e, False, g); q.visible_diffuse = False; text('Hall B', .92/TYPE_K, principled('d-ink2', '#0A1A6A', rough=.6), (0, -1.87, 5.3), (math.pi/2, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., parent=g)
    up(solid2('strip', rr(4.6, 1.05, .10, 0, 3.75), [], .05, .02, wh, 0, g), -1.80); text('Crew 1', .72/TYPE_K, principled('d-ink', '#1B0850', rough=.6), (0, -1.862, 3.75), (math.pi/2, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., parent=g); rbox('ptt', .5, 1.5, 2.6, .2, ru, 4, (-3.15, 0, 4.4), g)
    turned_('foot', [(0, 7.8), (1.05, 7.8), (1.05, 8.4), (.85, 8.7), (0, 8.7)], ru, 40, g, (*AER, 0)); turned_('aerial', [(.80, 8.6), (.72, 9.2), (.66, 12.), (.55, 16.6), (.50, 17.1), (.32, 17.35), (0, 17.4)], ru, 40, g, (*AER, 0)); [turned_('rib', [(.70, z), (.84, z+.08), (.84, z+.22), (.70, z+.3)], ru, 32, g, (*AER, 0)) for z in (9.3, 9.75, 10.2)]
    kn = empty('knob', (*KNOB, 8.0), g); turned_('knob', [(0, 0), (1.0, 0), (1.05, .1), (.92, 1.45), (.80, 1.62), (0, 1.64)], ru, 48, kn); [rbox('grip', .12, .20, 1.2, .05, ru, 2, (.98*math.cos(a), .98*math.sin(a), .75), kn).__setattr__('rotation_euler', (0, 0, a)) for a in np.linspace(0, 2*math.pi, 18, endpoint=False)]; rbox('mark', .16, .62, .06, .02, wh, 2, (0, .45, 1.65), kn)
    if turn: bake(kn, FR, [Matrix.Translation((*KNOB, 8.0)) @ Matrix.Rotation(math.radians(turn(f)), 4, 'Z') for f in FR])
    for i in range(6): a = math.radians(225-i*45*1.2); t = text(str(i) if i else '0', .46/TYPE_K, principled('d-print', '#DCE4F6', rough=.6), (KNOB[0]+1.36*math.cos(a), KNOB[1]+1.36*math.sin(a), 8.02), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., parent=g)
    el = glow('d-led', '#5FA0FF', FR, lambda f: .3+30.*(led(f) if led else 0.)); b = ball('led', .24, el, (.15, -1.05, 8.02), 20, g); b.visible_diffuse = False; return g

# ------------------------------------------------------------------ the case
def lid_angle(f): return 0.
def case(FR, open_, latch=None):
    """The road case. open_(f): degrees the lid is open. latch(f): 0 shut .. 1 the latches are up. Returns (root, lid)."""
    g = empty('case'); lam = worn('d-lam', '#F2F4F8', '#8F9AB6', .44, .8, 0., .30, .15, '#7E89A8', 0.); al = worn('d-alu', '#CDD3DE', '#F6F8FC', .32, .5, 1., .5, 0., '#8992A6'); st = steel_('d-corner', '#D2D7E1', .22); fo = foam_mat(); W, D = CW/2, CD/2; T = 1.0
    root = g; lid = empty('lid', (0, D, ZR), g)
    def shell(p, z0, z1, dy, dz, low):
        [rbox('wall', *s, .12, lam, 2, (x, y+dy, z+dz), p) for s, (x, y, z) in (((CW, T, z1-z0), (0, -D+T/2, (z0+z1)/2)), ((CW, T, z1-z0), (0, D-T/2, (z0+z1)/2)), ((T, CD-.2, z1-z0), (-W+T/2, 0, (z0+z1)/2)), ((T, CD-.2, z1-z0), (W-T/2, 0, (z0+z1)/2)), ((CW-.2, CD-.2, T), (0, 0, z0+T/2 if low else z1-T/2)))]
        e = 2.3
        for z in (z0, z1): s_ = 1 if z == z0 else -1; [rbox('edge', CW+.7, e, .35, .1, al, 2, (0, sy*(D-e/2+.35)+dy, z-.12*s_+dz), p) for sy in (-1, 1)]; [rbox('edge', CW+.7, .3, e, .1, al, 2, (0, sy*(D+.2)+dy, z+s_*e/2+dz), p) for sy in (-1, 1)]; [rbox('edge', .3, CD+.7, e, .1, al, 2, (sx*(W+.2), dy, z+s_*e/2+dz), p) for sx in (-1, 1)]; [rbox('edge', e, CD+.7, .35, .1, al, 2, (sx*(W-e/2+.35), dy, z-.12*s_+dz), p) for sx in (-1, 1)]
        for sx in (-1, 1):
            for sy in (-1, 1): rbox('post', .3, e, z1-z0, .1, al, 2, (sx*(W+.2), sy*(D-e/2+.3)+dy, (z0+z1)/2+dz), p); rbox('post', e, .3, z1-z0, .1, al, 2, (sx*(W-e/2+.3), sy*(D+.2)+dy, (z0+z1)/2+dz), p); b = ball('corner', 3.0, st, (sx*(W-.9), sy*(D-.9)+dy, (z0+.9 if low else z1-.9)+dz), 28, p)
    shell(g, ZB, ZR, 0, 0, True); shell(lid, ZR, ZR+LIDH, -D, -ZR, False)
    # latches: two butterfly plates in front
    for sx in (-1, 1):
        x = sx*13.5; rbox('dish', 9.4, .35, 7.6, .8, al, 5, (x, -D-.28, ZR-4.4), g); rbox('plate', 7.6, .25, 5.8, .6, steel_('d-corner', '#D2D7E1', .22), 4, (x, -D-.42, ZR-4.5), g); w = empty('wing', (x, -D-.75, ZR-4.4), g); turned_('hub', [(0, -.35), (1.25, -.35), (1.3, .2), (1.0, .45), (0, .5)][::1], st, 40, w, axis='y'); rbox('wingl', 5.6, .28, 1.7, .12, st, 4, (0, -.35, 0), w); rbox('claw', 2.6, .5, 4.4, .2, st, 4, (0, .1, 2.4), w); rbox('keep', 4.2, .5, 1.3, .2, st, 4, (x, -CD-.45, 1.6), lid)
        if latch: bake(w, FR, [Matrix.Translation((x, -D-.75-.5*latch(f), ZR-4.4-.9*latch(f))) @ Matrix.Rotation(math.radians(-sx*90*latch(f)), 4, 'Y') for f in FR])
    hd = rbox('hdish', 15., .35, 6., .8, al, 5, (0, -D-.28, ZR-11.6), g); tube('handle', bez((-5.2, -D-.6, ZR-10.4), (-5., -D-1.3, ZR-13.2), (0, -D-1.5, ZR-13.7), (5., -D-1.3, ZR-13.2), (5.2, -D-.6, ZR-10.4), n=10), .55, steel_(), 20, 6, g)
    ik = principled('d-stencil', '#1C49D8', rough=.65); t = text('Crew tools', 6.3/TYPE_K, ik, (0, -CD-.06, 8.9), (math.pi/2, 0, 0), 'AnekLatin-ExpandedExtraBold', 0., parent=lid)
    # foam: cut out for every tool; in the lid an egg-box of foam
    box = lambda w, h, r, x, y, a=0.: [(x+p*math.cos(a)-q*math.sin(a), y+p*math.sin(a)+q*math.cos(a)) for p, q in rr(w, h, r)]
    H = [circ(3.6, S1[0], S1[1]+9.9, 40), box(3.4, 14.5, 1.2, S1[0], S1[1]+.2), circ(2.8, S1[0], S1[1]-10.4, 40), circ(6.1, *ROLL, 64), round_poly([(DRILL[0]+a, DRILL[1]+b) for a, b in ((-18., 5.4), (-13.8, 5.4), (-13.8, 6.8), (-7.2, 6.8), (-7., 8.4), (7., 8.4), (7.2, 0), (7.2, -8.2), (9., -8.4), (9., -15.4), (-3.8, -15.4), (-3.8, -8.4), (.2, -8.2), (.2, -4.), (-1.2, .2), (-7., .2), (-7.2, 1.6), (-13.8, 1.6), (-13.8, 3.), (-18., 3.))], .7), box(4.5, 8.4, .6, *MEAS), round_poly([(MIC[0]+a, MIC[1]+b) for a, b in ((-10.2, 1.6), (2.6, 2.1), (4.4, 3.1), (10.8, 3.1), (10.8, -3.1), (4.4, -3.1), (2.6, -2.1), (-10.2, -1.6))], .9), round_poly([(TORCH[0]+a, TORCH[1]+b) for a, b in ((-7.5, 1.9), (2.4, 1.9), (3.6, 2.6), (7.4, 2.6), (7.4, -2.6), (3.6, -2.6), (2.4, -1.9), (-7.5, -1.9))], .6), box(6.9, 4.1, .8, *WT)]
    [H.append(circ(.55, BITS[0], BITS[1]+4.2-2.1*i, 16)) for i in range(5)]
    H = [h[::-1] for h in H]; o = cut_sheet('foam', rr(CW-2*T, CD-2*T, .5), H, 2.6, [fo, fo], 1, g); o.matrix_basis = Matrix.Rotation(-math.pi/2, 4, 'X') @ Matrix.Diagonal((1, 1, 1, 1)); o.matrix_basis = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); mesh_obj('under', [(-W+T, -D+T, -2.55), (W-T, -D+T, -2.55), (W-T, D-T, -2.55), (-W+T, D-T, -2.55)], [(0, 1, 2, 3)], principled('d-under', '#0E36B4', rough=.95), False, g)
    nx, ny = 61, 89; X, Y = np.linspace(-W+T+.1, W-T-.1, nx), np.linspace(-CD+T+.1, -T-.1, ny); V = [(x, y, LIDH-T-3.2-1.1*math.sin(x*1.05)*math.sin(y*1.05)) for y in Y for x in X]; mesh_obj('egg', V, [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)], fo, True, lid)
    bake(lid, FR, [Matrix.Translation((0, D, ZR)) @ Matrix.Rotation(math.radians(-open_(f)), 4, 'X') for f in FR]); return g, lid
def tools(FR, **k):
    """Everybody in his place."""
    T = {}; T['spanner'] = o = spanner(); o.location = (*S1, -.1); T['roll'] = o = roll_(); o.location = (*ROLL, -2.3); T['drill'] = o = drill(); o.location = (*DRILL, -.7); T['mic'] = o = micro(); o.location = (*MIC, .2); T['torch'] = o = torch(); o.location = (*TORCH, .1); T['bits'] = o = bits(); o.location = (*BITS, 0); T['measure'] = o = measure(FR, k.get('out')); o.location = (*MEAS, -.05); T['walkie'] = o = walkie(FR, k.get('led'), k.get('turn'), k.get('disp')); o.location = (*WT, 0); return T

# ------------------------------------------------------------------ marigolds on a string
def kinds_(): 
    g = petal_mat('d-gold', '#E87400', '#FFB000', '#FFD23A', .38); o = petal_mat('d-orange', '#C43A00', '#F96A00', '#FF9A1E', .38); return [marigold(i, g, 1., 120) for i in range(4)]+[marigold(20+i, o, 1., 120) for i in range(4)]
def loop_(kind):
    """The rest line of each garland (points, closed or open) and how large its flowers are."""
    a = np.linspace(0, 2*math.pi, 73)
    if kind == 'spanner': x, y = S1; r = 1.12; t = a; return np.stack([x+4.3*np.sin(t)*(1-.18*np.cos(t)), y+2.2-6.6*np.cos(t)*1., .75+.55*np.cos(t/2)**4*0+.7*np.exp(-((t-math.pi)/.45)**2)], 1), r
    if kind == 'drill': x, y = DRILL; r = 1.22; return np.stack([x+.2+3.7*np.sin(a)*(1-.10*np.cos(a)), y+2.2-6.9*np.cos(a), 1.2+4.3*np.exp(-((a-math.pi)/1.1)**2)+3.2*np.exp(-(np.minimum(a, 2*math.pi-a)/.75)**2)], 1), r
    if kind == 'roll': return np.stack([ROLL[0]+6.75*np.cos(a), ROLL[1]+6.75*np.sin(a), 1.0+.25*np.sin(3*a)], 1), 1.22
    if kind == 'mic': x, y = MIC; return np.stack([x+3.0+2.0*np.sin(a)*1.0-1.2*np.cos(a), y-.2-4.6*np.cos(a), .9+1.9*np.exp(-((a-1.57)/.9)**2)+1.9*np.exp(-((a-4.71)/.9)**2)], 1), .92
    if kind == 'torch': x, y = TORCH; return np.stack([x+1.6+1.5*np.sin(a), y-3.7*np.cos(a), .75+1.6*np.exp(-((a-1.57)/.9)**2)+1.6*np.exp(-((a-4.71)/.9)**2)], 1), .80
    if kind == 'measure': x, y = MEAS; return np.stack([x+3.1*np.cos(a), y+4.95*np.sin(a), .85+0*a], 1), .82
    if kind == 'bit': x, y = BITS[0], BITS[1]-4.2; return np.stack([x+.62*np.cos(a), y+.62*np.sin(a), .85+0*a], 1), .24
_REST = {}
def drape(kinds=tuple(LAND)):
    """Where every flower of every garland comes to lie: straight down on whatever is under it. Call it when the tools stand and nothing else hangs above them."""
    sc = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for k in kinds:
        P, r = loop_(k); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]; n = max(6, int(round(s[-1]/(r*1.55)))); u = (np.arange(n)+.5)/n; Q = np.stack([np.interp(u*s[-1], s, P[:, j]) for j in range(3)], 1); Z = []
        for x, y, _ in Q:
            h = [sc.ray_cast(dg, Vector((x+a, y+b, 11.)), Vector((0, 0, -1))) for a, b in ((0, 0), (.5*r, 0), (-.5*r, 0), (0, .5*r), (0, -.5*r))]; Z.append(max([max(q[1].z, 0.) if q[0] else 0. for q in h]))
        Z = np.array(Z); W = np.array([max(Z[i], .62*Z[i-1], .62*Z[(i+1) % n]) for i in range(n)]); Q[:, 2] = W+r*.50; _REST[k] = (Q, r, u)
def string_mat(): return principled('d-string', '#F4EBD2', rough=.85)
def garland(kind, FR, K, t0=None, seed=1, fly=(26., -34., 46.)):
    """Flowers on a string. They fly in as a swinging loop, touch down one after the other, bounce a little and lie."""
    Q, r, u = _REST[kind]; n = len(Q); g = np.random.default_rng(seed); at = LAND[kind] if t0 is None else t0; T_ = np.roll(Q, -1, 0)-np.roll(Q, 1, 0); c = Q.mean(0); T = 9.
    for i in range(n):
        me = K[int(g.integers(4))+(4 if i % 2 else 0)]; o = put_(me, Matrix(), name='flower'); lag = 2.2*abs(((u[i]*2+.5) % 2)-1); q0 = Vector(T_[i]).normalized().to_track_quat('Z', 'Y'); up = Vector(((Q[i]-c)[0]*.16+g.normal(0, .25), (Q[i]-c)[1]*.16+g.normal(0, .25)-.35, 1.)); q1 = up.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), g.uniform(0, 6.28)); sc = r*(.94+.14*g.random()); M, V = [], []
        for f in FR:
            t = f-at-lag; v = clamp(-t/T); e = v*v*(3-2*v)*.35+.65*v**1.6; w = c+(Q[i]-c)*(1-.35*e); p = Vector((w[0]+fly[0]*e+3.*math.sin(v*5+i*.35)*v, w[1]+fly[1]*e, w[2]+fly[2]*e+4.5*math.sin(v*3.1)*abs(u[i]-.5)*-2+(.9*math.sin(math.pi*min(t/5., 1)) if 0 < t < 5 else 0)*r)); sq = 1-.22*math.exp(-max(t, 0)/1.8)*(1 if t >= 0 else 0)*abs(math.cos(max(t, 0)*1.1)); M.append(Matrix.Translation(p) @ q0.slerp(q1, 1-v*.7).to_matrix().to_4x4() @ Matrix.Diagonal((sc*(2-sq), sc*(2-sq), sc*sq, 1))); V.append(f > at-T-3)
        bake(o, FR, M, V if not all(V) else None)
def ring_on_aerial(FR, K, z, seed=9, tilt=None):
    """A small ring of flowers round the aerial of the radio. z(f): its height."""
    g = np.random.default_rng(seed); n, r, R = 9, .82, 1.75; root = empty('ringlet'); x, y = WT[0]+AER[0], WT[1]+AER[1]
    for i in range(n): a = 2*math.pi*i/n; o = put_(K[int(g.integers(4))+(4 if i % 2 else 0)], Matrix(), root); o.parent = root; o.matrix_basis = Matrix.Translation((R*math.cos(a), R*math.sin(a), 0)) @ Vector((math.cos(a), math.sin(a), .75)).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(g.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(r*(.92+.16*g.random()), 4)
    bake(root, FR, [Matrix.Translation((x, y, z(f))) @ Matrix.Rotation(math.radians((tilt(f) if tilt else 9.)), 4, Vector((.8, .5, 0)).normalized()) @ Matrix.Rotation(.35*z(f), 4, 'Z') for f in FR]); return root
def tilak(p, n=(0, 0, 1), r=.62, FR=None, t0=None):
    """A round dab of sandal paste on a tool, with the soft rim a fingertip leaves."""
    d = turned_('tilak', [(r*1.02, 0), (r, .05), (r*.86, .11), (r*.6, .085), (r*.3, .10), (0, .13)], sandal(), 32); d.matrix_basis = stance(p, n)
    if t0 is not None: bake_vis(d, FR, [f >= t0 for f in FR])
    return d
TILAK = dict(spanner=((S1[0], S1[1]-1.2, .56), (0, 0, 1)), drill=((DRILL[0]+3., DRILL[1]+4.0, 4.33), (0, 0, 1)), roll=((ROLL[0]+4.65, ROLL[1]-.3, 2.52), (0, 0, 1)), mic=((MIC[0]-1.2, MIC[1], 1.58), (0, 0, 1)), torch=((TORCH[0]+5.6, TORCH[1], 2.27), (0, 0, 1)), walkie=((WT[0], WT[1]-1.87, 7.05), (0, -1, 0)), measure=((MEAS[0], MEAS[1]+.9, 6.42), (0, 0, 1)))

# ------------------------------------------------------------------ morning
def morning(at_=(0, 0, 0), az=212., el=44., power=6.4, dist=150., leaves=64, seed=4, sky=.46, sway=None, FR=None, win=(2, 3)):
    """Hard warm sun through a window with leaves in front of it, a blue wall, a painted floor."""
    s = daylight(az=az, el=el, power=power, hex_='#FFE2B8', sky_hex='#7FA6FF', sky=sky, angle=.5); w, l = gobo(s, at_, dist, win, (44., 48.), 2.4, leaves, seed, 60, (6, 4), 700)
    if sway and l and FR: M = l.matrix_world.copy(); bake(l, FR, [M @ Matrix.Rotation(math.radians(sway(f)), 4, 'Z') for f in FR])
    mesh_obj('floor', [(-600, -700, ZB), (600, -700, ZB), (600, 190, ZB), (-600, 190, ZB)], [(0, 1, 2, 3)], floor_mat(), False); mesh_obj('wall', [(-600, 190, ZB), (600, 190, ZB), (600, 190, 500), (-600, 190, 500)], [(0, 1, 2, 3)], paper('d-wall', '#1F5BEA', '#1A50D6', scale=.2), False); rbox('skirt', 1200, 2, 12, .4, coat('d-skirt', '#F2F5FB', .4, .04), 3, (0, 188.6, ZB+6)); return s

# ------------------------------------------------------------------ the hand that sets the sandal paste
FING = dict(index=(-1.15, 12.2, -1.35, 5.4), middle=(1.55, 13.2, 1.0, 5.2), ring=(4.5, 11.7, 3.1, 4.7), little=(6.05, 9.0, 4.3, 3.8))          # tip x, y; root x, y
def hand_(bend=dict(index=.10, middle=.30, ring=.62, little=.22)):
    """A relaxed hand, the ring finger lowest: that is the one that sets the dot. Returns points, faces, and for each finger where its tip is and which way it runs."""
    q = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'room', 'hand.npz')); V = q['open'].astype(float); O = V.copy(); F = [tuple(map(int, f)) for f in q['faces']]; N_ = list(FING); D = []
    for n in N_: tx, ty, rx, ry = FING[n]; a, b = np.array([rx, ry]), np.array([tx, ty]); u = b-a; L = np.linalg.norm(u); u = u/L; w = V[:, :2]-a; t = w @ u; D.append((np.linalg.norm(w-np.clip(t, 0, L)[:, None]*u, axis=1), t, u, L, a))
    who = np.argmin(np.stack([d[0] for d in D]), 0); up_ = V[:, 1] > 3.; T = {}
    for k, n in enumerate(N_):
        _, t, u, L, a = D[k]; A = bend[n]; m = up_ & (who == k) & (t > -.6); zc = float(np.median(V[m & (t > 1), 2])); s = np.clip((t+.6)/(L+.6), 0, 1); th = A*(s*1.35); c, sn = np.cos(th), np.sin(th)
        ss = np.linspace(0, 1, 200); cx = np.r_[0, np.cumsum(np.cos(A*1.35*ss))[:-1]]*(L+.6)/200; cz = -np.r_[0, np.cumsum(np.sin(A*1.35*ss))[:-1]]*(L+.6)/200; o_ = np.maximum(t-L, 0); X = np.interp(s, ss, cx)-.6+o_*c; Z = np.interp(s, ss, cz)-o_*sn; h = V[:, 2]-zc; X2, Z2 = X+h*sn, zc+Z+h*c; lat = (V[:, :2]-a)-t[:, None]*u; P = np.c_[a+X2[:, None]*u+lat, Z2]; O[m] = P[m]; e = A*1.35; T[n] = (np.r_[a+(cx[-1]-.6+.75*math.cos(e))*u, zc+cz[-1]-.75*math.sin(e)], np.r_[u*math.cos(e), -math.sin(e)], np.r_[u*math.sin(e), math.cos(e)])
    return O, F, T
def finger_(FR, tip, d=(-.80, .25, -.40), mirror=False):
    """A hand whose ring finger sets the dot. tip(f) -> where the pad of that finger is, or None. d: the way the hand comes from."""
    from remember.arm import mat_skin; from mathutils.bvhtree import BVHTree
    V, Q, T = hand_(); mi = -1. if mirror else 1.; V[:, 0] *= mi; Q = [q[::-1] for q in Q] if mirror else Q; T = {k: tuple(v*np.array([mi, 1, 1]) for v in t) for k, t in T.items()}; d = Vector(d).normalized(); n = (Vector((0, 0, 1))-d*d.z).normalized(); x = d.cross(n).normalized(); R = Matrix((x, d, n)).transposed().to_4x4(); c, a, w = T['ring']
    near = V[np.linalg.norm(V-c, axis=1) < 1.3]; pad = near[np.argmin(np.array([(R.to_3x3() @ Vector(p)).z for p in near]))]; W_ = V-pad; sk = mat_skin('d-skin', '#7A4A30', '#5A3320'); nodes(sk).inputs['Subsurface Weight'].default_value = .22; o = mesh_obj('hand', W_, Q, sk); o.modifiers.new('s', 'SUBSURF').render_levels = 2
    tr = BVHTree.FromPolygons(W_.tolist(), Q); nm = principled('d-nail', '#C08C76', rough=.24, coat=.6, coat_rough=.08, spec=.5); P = []
    for k, (c, a, w) in T.items():
        c = c-pad; a = a/np.linalg.norm(a); w = w/np.linalg.norm(w); b = np.cross(a, w); wd0 = dict(index=.50, middle=.52, ring=.50, little=.40)[k]; nu, nv = 17, 21; G = []
        for u in np.linspace(-1, 1, nu):
            for s in np.linspace(0, 1, nv):
                wd = wd0*(1-.10*s)*(math.sqrt(max(0., 1-(1-s/.26)**2)) if s < .26 else 1.)*(1. if s < .8 else math.sqrt(max(0., 1-((s-.8)/.23)**2))); p = c+a*(-1.12+1.10*s)+b*u*wd; h = tr.ray_cast(Vector(p+w*3), Vector(-w)); z = np.array(h[0][:]) if h[0] else p; G.append(z+w*(.03*(1-u**4)+.012+(.05*max(0, s-.8)/.2)))
        P.append((np.array(G), [(i*nv+j, i*nv+j+1, (i+1)*nv+j+1, (i+1)*nv+j) for i in range(nu-1) for j in range(nv-1)], 0))
    nail = merged('nails', P, [nm], True, o); so = nail.modifiers.new('s', 'SOLIDIFY'); so.thickness = .03; g = Vector((0, 0, 0)); ps = turned_('paste', [(0, -.05), (.44, -.04), (.42, .12), (.24, .20)], sandal(), 24, o); ps.matrix_basis = R.inverted()
    P_ = [tip(f) for f in FR]; vis = [p is not None for p in P_]; bake(o, FR, [Matrix.Translation(p or (0, 0, 200)) @ R for p in P_], vis); [bake_vis(q, FR, vis) for q in (nail, ps)]; return o
def reach(t0, at_, back=(16., -3., 12.), a=11., b=9.):
    """The way of a fingertip: it comes, touches at t0 (4 frames), goes. back: where from."""
    p, q = Vector(at_), Vector(back)
    def tip(f):
        t = f-t0
        if t < -a-1 or t > 4+b: return None
        u = 1-out3(ramp(t, -a, 0)) if t < 0 else in2(ramp(t, 4, 4+b)) if t > 4 else 0.; return p+q*u+Vector((0, 0, 1.6*math.sin(math.pi*min(u*2, 1))*(u < .5)))+Vector((.10*math.sin(max(0, min(t, 4))*1.5), 0, 0))
    return tip
def motes(FR, box, n=70, seed=2, r=.045):
    """Dust that hangs in the sun."""
    g = np.random.default_rng(seed); m = principled('d-mote', '#FFFFFF', rough=.6, emit=.7); me = None
    for i in range(n):
        o = ball('mote', r, m, (0, 0, 0), 8) if me is None else link(bpy.data.objects.new('mote', me)); me = o.data; p = [g.uniform(a, b) for a, b in box]; ph, k = g.uniform(0, 6.28), g.uniform(.4, 1.6); o.visible_shadow = False; bake(o, FR, [Matrix.Translation((p[0]+1.4*math.sin(f*.021*k+ph), p[1]+.6*math.sin(f*.03+ph*2), p[2]+1.6*math.sin(f*.017*k+ph*3)-.004*(f % 400))) @ Matrix.Scale(k*.7, 4) for f in FR])
def flowers_on(FR, skip=(), seed0=0):
    """All garlands and dots as they are at these frames."""
    drape(); K = kinds_(); [garland(q, FR, K, seed=seed0+i) for i, q in enumerate(LAND) if FR[-1] > LAND[q]-13 and q not in skip]
    for q, v in TILAK.items():
        t0 = {'spanner': 107, 'drill': 163, 'measure': 9999}.get(q, 176)
        if FR[-1] >= t0: tilak(*v, FR=FR, t0=t0)
    return K
def shots(K):
    lin_ = lambda t: t
    def fn(t):
        if t <= K[0][0]: a = b = K[0]; e = 0.
        elif t >= K[-1][0]: a = b = K[-1]; e = 0.
        else: j = next(j for j in range(1, len(K)) if t < K[j][0]); a, b = K[j-1], K[j]; e = (b[7] or lin_)((t-a[0])/(b[0]-a[0]))
        v = [np.asarray(a[k], float)*(1-e)+np.asarray(b[k], float)*e for k in range(1, 7)]; v[3] = 1/((1-e)/float(a[4])+e/float(b[4])); return dict(loc=tuple(v[0]), at=tuple(v[1]), roll=float(v[2]), lens=float(v[3]), fstop=float(v[4]), focus=tuple(v[5]))
    return fn
def north(k, e=1.):
    """Looking down, away from us stays up."""
    d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 1, .02)); k['up'] = tuple((u-d*u.dot(d)).normalized()); return k
