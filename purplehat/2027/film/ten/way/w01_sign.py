"""0-66: "Right this way." A heavy enamel arrow on a blue wall in low sun. One of its two bolts lets go; the arrow swings round the other one and points straight down the wall. The lens believes it.
650-704: the last dot of the mark is the cap of that bolt. Back out: the first frame."""
from ten.way.things import *
A, B = START['w01_sign'], START['w10_back']; BOUNCES = (4, 2); WALL = 5.; X_, Y_ = -51., 0.; X2 = 46.; TH = 2.2; GO = 22                       # the bolt that holds; the one that lets go
D0, Z0 = 348., 8.
def enamel(name='y-enamel'):
    """White vitreous enamel: thick, wavy, glossy; at the rim and round the bolts it has chipped down to the iron."""
    m, k = fresh(name, '#F7F8FA', rough=.16, coat=.8, coat_rough=.05, spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); x, y = sp.outputs[0], sp.outputs[1]
    def near(cx, cy, r): return M('MULTIPLY', M('SUBTRACT', r, M('SQRT', M('ADD', M('POWER', M('SUBTRACT', x, cx), 2.), M('POWER', M('SUBTRACT', y, cy), 2.)))), 1/r)
    n = noise(P, .42, 5, .6); q = None
    for cx, cy, r in ((X_+3.4, Y_-2.6, 4.2), (X2-2.8, Y_+3.0, 4.6), (60.5, -1.5, 5.), (-61., -23., 5.), (17., 43., 4.4)): v = M('ADD', near(cx, cy, r), M('MULTIPLY', M('SUBTRACT', n, .5), 2.4)); q = v if q is None else M('MAXIMUM', q, v)
    iron = rng(q, .60, .64, 0, 1, True); rim = M('SUBTRACT', rng(q, .48, .54, 0, 1, True), iron); c = mix_(rim, '#F7F8FA', '#C9CEDA'); c = mix_(iron, c, mix_(rng(noise(P, 1.6, 4, .6), .4, .62, 0, 1), '#17131C', '#5A3420')); K_(c, b.inputs['Base Color']); K_(rng(iron, 0, 1, .16, .7), b.inputs['Roughness']); K_(rng(iron, 0, 1, .8, 0.), b.inputs['Coat Weight']); K_(bump(M('SUBTRACT', M('MULTIPLY', noise(P, .11, 3, .5), 1.1), M('MULTIPLY', iron, .35)), .35, .6), b.inputs['Normal']); return m
def outline():
    return fillet([(-62, -26), (13, -26), (13, -45), (63, 0), (13, 45), (13, 26), (-62, 26)], [5, 2.5, 5, 5, 5, 2.5, 5], 8)
def bolt(name, parent=None):
    """A big domed cap, painted blue, on a white collar; a hexagon under it. Axis z."""
    r = empty(name, (0, 0, 0), parent); bl = coat('y-cap', PATH, .30, .05, spec=.5); lathe('cap', [(0, 1.5), (1.6, 1.42), (2.6, 1.15), (3.05, .75), (3.2, .3), (3.2, 0), (0, 0)][::-1], bl, 96, r); lathe('collar', [(0, .0), (4.3, .0), (4.3, .16), (4.05, .30), (3.2, .34)], chrome('y-collar', '#D8DCE4', .22), 96, r); return r
def angle(t):
    """How far the arrow has turned, in degrees. It falls, hits its stop, trembles."""
    if t < GO: return sum(a*math.exp(-(t-h)/2.2)*math.sin((t-h)*1.9) for h, a in ((11, .5), (16.5, .8)) if t > h)
    u = t-GO; T = 10.
    if u < T: return 97.*(u/T)**1.9
    q = u-T; return 90.+7.*math.exp(-q/7.)*math.cos(q*.62)
def lamp_():
    """A white wall lamp on a bent arm above the sign."""
    en = coat('y-lampw', '#F4F5F8', .28, .05, spec=.5); bl = coat('y-lampb', PATH, .35, .05); r = empty('lamp', (0, WALL, 78)); P = bez((0, 0, 0), (0, -9, 1), (0, -22, 14), (0, -36, 19), (0, -47, 11), (0, -49, 3), n=14); tube('arm', P, 1.25, en, 20, 6, r); turned_('rose', [(0, 0), (6.5, 0), (6.5, .8), (5.4, 1.7), (2.2, 2.4), (0, 2.4)], en, 64, r).rotation_euler = (math.pi/2, 0, 0)
    turned_('shade', [(1.9, 5.), (2.6, 3.4), (3.4, 1.), (7., -1.4), (15., -5.6), (20.5, -10.4), (21.4, -11.2), (21.2, -11.6), (20.4, -11.2), (14.8, -6.4), (6.6, -2.4), (0, -1.6)], en, 96, r, (0, -49, 0)); turned_('neck', [(0, 6.), (2.1, 6.), (2.1, 3.), (0, 3.)], bl, 48, r, (0, -49, 0)); ball('bulb', 4.2, principled('y-bulb', '#FFF3DC', rough=.2, emit=.6, emit_hex='#FFE2B0'), (0, -49, -7.4), 32, r)
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= B-10; T = (lambda f: f-B) if late else (lambda f: f); cam = begin(50); s_ = daylight(az=230, el=35, power=5.2, hex_='#FFEBD2', angle=.5, sky=.44); gobo(s_, (14., WALL, 10.), 420, (2, 3), (112., 122.), 7., 120, 5, 120, (18, 14), 0); sl = principled('gobo', '#000000')
    for i in range(26): shade_only(boxes([(-900, 900, -1.2, 1.2, -13., 13.)], sl, 'slat')).matrix_world = Matrix.Translation(Vector((0, WALL, -560-190*i))-Vector(s_['dir'])*160)
    m, k = fresh('y-wall', '#1F5BEA', rough=.75, spec=.25)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; n1, n2 = noise(P, .22, 6, .7), noise(P, .018, 4, .55); K_(mix_(rng(M('ADD', M('MULTIPLY', n1, .4), M('MULTIPLY', n2, .6)), .36, .66, 0, 1, True), '#1A50D8', '#2563EB'), b.inputs['Base Color']); K_(bump(M('ADD', n1, M('MULTIPLY', noise(P, 1.3, 3, .6), .3)), .42, .7), b.inputs['Normal'])
    mesh_obj('wall', [(-6000, WALL, -9000), (6000, WALL, -9000), (6000, WALL, 3000), (-6000, WALL, 3000)], [(0, 1, 2, 3)], m, False); lamp_()
    piv = empty('pivot', (X_, 0, Y_)); face = Matrix.Rotation(math.pi/2, 4, 'X'); sg = empty('sign', (0, 0, 0), piv); en = enamel(); ink = coat('y-ink', '#24107A', .26, .05, spec=.5)
    sg.matrix_basis = face @ Matrix.Translation((-X_, -Y_, 0)); O = outline(); slab(O, -TH, 0, .55, en, 'plate', sg, 6)
    rm = fillet([(-62+3.4, -26+3.4), (13+3.0, -26+3.4), (13+3.0, -45+10.2), (63-5., 0), (13+3.0, 45-10.2), (13+3.0, 26-3.4), (-62+3.4, 26-3.4)], [2.4, 4, 2.4, 2.4, 2.4, 4, 2.4], 8); c = bpy.data.curves.new('rim', 'CURVE'); c.dimensions = '3D'; sp = c.splines.new('POLY'); sp.points.add(len(rm)-1); [setattr(p, 'co', (x, y, 0, 1)) for p, (x, y) in zip(sp.points, rm)]; sp.use_cyclic_u = True; c.bevel_depth = .62; c.materials.append(ink); ro = link(bpy.data.objects.new('rim', c), sg); ro.scale = (1, 1, .45)
    SZ = 76./advance('this way.', 1.); global WHERE; L = []
    for s, y in (('Right', 2.4), ('this way.', -17.8)):
        for ch, o, x, w in solid(s, SZ, ink, .55, .16): o.parent = sg; o.location = (-44.5+x-w/2, y, .45); L.append(o)
    WHERE = dict(a=(L[0], (0, 0, 1)), b=(L[-1], (0, 0, 1)))
    b1 = bolt('bolt', sg); b1.location = (X_, Y_, .02); b2 = bolt('bolt2'); M = []
    for f in FR:
        t = T(f) if not late else -99; u = max(0., t-GO+3); out_ = .5*back(ramp(t, 11, 13.5))+.8*back(ramp(t, 16.5, 19)); w = 14.*in2(ramp(t, GO-3, GO))+ (t > GO)*22*(t-GO); d = max(0., t-GO); M.append(Matrix.Translation((X2+1.6*d, -.02-out_-1.2*ramp(t, GO-3, GO)-7.*d, Y_+3.*d-1.7*d*d)) @ Matrix.Rotation(math.radians(w), 4, 'Y') @ Matrix.Rotation(math.radians(9*d), 4, 'X') @ face)
    bake(b2, FR, M, [late or T(f) < GO+20 for f in FR]); bake(piv, FR, [Matrix.Translation((X_, 0, Y_)) @ Matrix.Rotation(math.radians(0 if late else angle(T(f))), 4, 'Y') for f in FR]); hole = turned_('hole', [(0, .05), (1.1, .05), (1.3, .02)], principled('y-hole', '#0B0A18', rough=.8), 40, sg, (X2, Y_, 0)); dw = turned_('plug', [(0, 0), (1.9, 0), (1.9, .3), (0, .3)], principled('y-plug', '#0E2F96', rough=.7), 40, None, (X2, WALL, Y_)); dw.rotation_euler = (math.pi/2, 0, 0)
    area('low', (30, -300, -260), (0, 0, 0), 240, 1.1e5, '#8FB2FF'); area('strip', (-240, -190, 60), (0, 0, 0), 40, 1.6e5, '#FFFFFF', 460)
    H = dict(loc=(0, -D0, Z0), at=(0, 0, Z0))
    pc = path_cam([(-3, H['loc'], H['at'], 0., 50, 8.), (18, (0, -D0+8, Z0), (0, 0, Z0), 0., 50, 8.), (27, (-14, -D0+44, -6), (-22, 0, -14), 7., 47, 8.), (36, (-38, -230, -52), (-49, 0, -54), -5., 44, 8.), (46, (-46, -142, -70), (-51, 0, -86), 0., 38, 8.), (54, (-51, -74, -104), (-51, -6, -178), 0., 32, 8.), (60, (-51, -40, -300), (-51, WALL, -346), 0., 26, 8.), (69, (-51, -14, -1500), (-51, WALL, -1515), 0., 24, 8.)])
    pb = path_cam([(-3, (X2-.2, -8.6, Y_), (X2, 0, Y_), -24., 50, 11.), (3, (X2-.4, -13., Y_+.2), (X2, 0, Y_), -18., 50, 11.), (14, (X2-6., -58., 6), (X2-7., 0, 1.), -9., 50, 9.), (28, (8, -230, 10), (9, 0, 5), -2., 50, 8.), (42, (0, -D0+6, Z0), (0, 0, Z0), 0., 50, 8.), (56, H['loc'], H['at'], 0., 50, 8.)])
    def fn(f):
        t = T(f); k = (pb if late else pc)(t); e = 0. if late else smooth(ramp(t, 47, 59)); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 0, 1)).lerp(Vector((0, -1, 0)), e); k['up'] = tuple((u-d*u.dot(d)).normalized()); k['focus'] = k['at']; return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.02)
