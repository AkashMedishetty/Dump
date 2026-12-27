"""The flat: one set for the shots 01 and 08 to 13. 1 unit = 1 cm, z up. The wall between the two rooms stands on y = 0; the kitchen lies above it (y > 0), the bedroom below (y < 0). Seen from above there is nothing between the two telephones but that wall, and they are exactly 5 metres apart.
In the kitchen's own pictures 'up' is -x: the counter runs through the picture from top to bottom."""
from ten.kit import *
from ten.nextroom.lights import flakes, RO, LENS8, D8
from ten.nextroom.prepare import CACHE, SPAN
import ten.nextroom.moves as _mv
from ten.nextroom.moves import ZC, ROTI_Z
W2, KY, BY, WT, HT = 170., 330., -330., 6., 262.                                          # half the rooms' width, the outer walls, half the thickness of the wall, how high the walls are
FIRE = Vector((*_mv.FIRE, ZC))                                                # the burner the roti sits on; how high the roti's rim is above the stone
MA = Vector((*_mv.MA, ZC)); YOU = _mv.YOU                                               # the two telephones: 5.00 m on the plan
DOOR = (-140., -60.)
def tex(name, colour=True):
    im = bpy.data.images.load(CACHE+name)
    if not colour: im.colorspace_settings.name = 'Non-Color'
    return im
def picture_node(k, im, uv=True):
    b, N, K_ = k[:3]; t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; K_(N('ShaderNodeUVMap').outputs[0], t.inputs[0]) if uv else None; return t.outputs[0]
# ------------------------------------------------------------------ materials
def steel(name='f-steel', rough=.16, hex_='#D5D8DD', turn=True):
    """Kitchen steel: bright, with fine rings from the polishing and a thousand small scratches."""
    m, k = fresh(name, hex_, metal=1., rough=rough)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes_ = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); cx = N('ShaderNodeCombineXYZ'); K_(M('MULTIPLY', r, 9.), cx.inputs[0]); K_(M('MULTIPLY', sp.outputs[2], 9.), cx.inputs[1]); ring_ = noise(cx.outputs[0], 1.3, 3, .7); hand = noise(P, .25, 6, .65); scr = noise(mapping(P, (3., .3, 3.)), 1.4, 7, .8, 2.)
    K_(M('ADD', rng(hand, .35, .65, rough-.06, rough+.12), M('MULTIPLY', rng(scr, .60, .70, 0, 1, True), .10)), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', ring_, 1. if turn else 0.), M('MULTIPLY', scr, .35)), .10, .012), b.inputs['Normal']); return m
def iron(name='f-iron'):
    m, k = fresh(name, '#14161B', rough=.55, spec=.35)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, 5., 6, .7); K_(bump(n, .5, .05), b.inputs['Normal']); K_(rng(n, .35, .65, .42, .72), b.inputs['Roughness']); K_(mix_(rng(noise(P, .5, 5, .6), .45, .75, 0, 1, True), '#121419', '#2A221E'), b.inputs['Base Color'])
    return m
def stone_mat():
    """Black Galaxy, a granite from Andhra Pradesh: black, polished, full of small golden mica. The mica are objects (stone())."""
    m, k = fresh('f-stone', '#06070A', rough=.08, spec=.4)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; c = noise(P, .9, 7, .7, .6); K_(mix_(rng(c, .40, .75, 0, 1, True), '#040507', '#12151C'), b.inputs['Base Color']); s = noise(P, .10, 6, .62); K_(rng(s, .35, .68, .05, .085), b.inputs['Roughness']); K_(bump(noise(P, .06, 3, .5), .05, .4), b.inputs['Normal'])
    return m
def plank_(name, a, b_, axis=0, rough=.42, s=1.): return walnut(name, a, b_, axis, rough, s)
def cotton_(name, hex_, light='#FFFFFF', pitch=70., rough=.88, back=None):
    m, k = fresh(name, hex_, rough=rough, spec=.12, sheen=.35, sheen_tint=light)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); w = M('MULTIPLY', M('SINE', M('MULTIPLY', sp.outputs[0], pitch)), M('SINE', M('MULTIPLY', sp.outputs[1], pitch))); p_ = 2*math.pi/pitch; d_ = N('ShaderNodeCameraData').outputs['View Distance']; w = M('MULTIPLY', w, rng(d_, 170*p_, 340*p_, 1, 0, True)); K_(bump(M('ADD', M('MULTIPLY', w, .35), M('MULTIPLY', M('MULTIPLY', noise(P, 5., 5, .7), .65), rng(d_, 50, 170, 1, .3, True))), .35, .03), b.inputs['Normal'])   # the weave ends where its threads would be finer than the pixels
    if k and back: g_ = N('ShaderNodeNewGeometry'); K_(mix_(g_.outputs['Backfacing'], hex_, back), b.inputs['Base Color'])
    return m
def razai_(back):
    """The quilt: printed cotton outside, plain blue inside, stitched in lozenges (prepare.quilt)."""
    m, k = fresh('f-razai', '#E3E9F6', rough=.86, spec=.12, sheen=.30, sheen_tint='#FFFFFF')
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; uv = N('ShaderNodeUVMap'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/24.,)*3; K_(uv.outputs[0], mp.inputs[0]); T = []
        for n, c in (('quilt', True), ('quilt-h', False)): t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(CACHE+n+'.png'); t.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; t.interpolation = 'Cubic'; K_(mp.outputs[0], t.inputs[0]); T.append(t)
        K_(mix_(N('ShaderNodeNewGeometry').outputs['Backfacing'], T[0].outputs[0], back), b.inputs['Base Color']); d_ = N('ShaderNodeCameraData').outputs['View Distance']; K_(bump(M('ADD', M('MULTIPLY', T[1].outputs[0], 1.), M('MULTIPLY', noise(N('ShaderNodeTexCoord').outputs['Object'], 5., 5, .7), rng(d_, 50, 170, .04, .0, True))), .8, .75), b.inputs['Normal'])
    return m
# ------------------------------------------------------------------ the counter
def at_fire(px, py, z=0.): return (FIRE.x-py, FIRE.y+px, FIRE.z+z)                        # the picture's right and up (cm round the roti) -> the room
def stone(x0=-W2, x1=W2):
    """The slab with its rounded front edge, and the mica: thousands of small mirrors lying in the stone, each a little askew."""
    o = rbox('slab', x1-x0, KY-262., 3.2, .7, stone_mat(), loc=((x0+x1)/2, (KY+262.)/2, ZC-1.6)); X, Y, s, b, c = flakes(); g = np.random.default_rng(2); parts = [[], [], []]; V = [[], [], []]
    for i in range(len(X)):
        x, y, z = at_fire(X[i], Y[i], .012); r = s[i]*1.05
        if not (x0+1 < x < x1-1 and 263.2 < y < KY-.5): continue
        n = 6; a = np.sort(g.uniform(0, 2*math.pi, n)); q = r*g.uniform(.55, 1.15, n); tx, ty = g.normal(0, .16, 2); m = 0 if c[i] < .25 else 1 if c[i] < .8 else 2; k = len(V[m]); V[m] += [(x+q[j]*math.cos(a[j]), y+q[j]*math.sin(a[j]), z+tx*q[j]*math.cos(a[j])*.5+ty*q[j]*math.sin(a[j])*.5) for j in range(n)]; parts[m].append(tuple(range(k, k+n)))
    for m, (hx, ro) in enumerate((('#F3F0E8', .20), ('#E8C48A', .24), ('#C98A45', .28))): mesh_obj('mica', V[m], parts[m], principled('f-mica%d' % m, hx, metal=.75, rough=ro+.18, spec=.6, emit=.05, emit_hex=hx), False)
    return o
def burner(c, lit=False, arms=True):
    """A brass burner set straight into the stone, and the iron cross that carries the pan."""
    root = empty('burner', c); br = brass('f-brass', '#D9A44A', .20); ir = iron(); lathe('well', [(6.6, .0), (6.7, .35), (6.35, .55), (5.9, .30), (5.6, .05), (0, .05)], steel('f-rim', .22), 96, root); V, F = [], []; n = 36; prof = [(0, 2.05), (3.1, 2.05), (3.75, 1.9), (4.15, 1.55), (4.2, 1.1), (3.9, .9), (3.9, .1)]; lathe('cap', prof, br, 144, root); lathe('lid', [(0, 2.45), (2.9, 2.42), (3.2, 2.25), (3.2, 2.04)], ir, 96, root)
    if arms:
        for k in range(4):
            a = math.radians(45+90*k); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); P = [(*(u*11.4), .25), (*(u*11.2), 2.4), (*(u*10.4), 3.7), (*(u*8.2), 4.05), (*(u*4.8), 4.05)]; tube('arm', bez(*P, n=10), .42, ir, 14, 5, root)
        tube('ring', [(11.2*math.cos(t), 11.2*math.sin(t), .5) for t in np.linspace(0, 2*math.pi, 121)], .42, ir, 14, 2, root)
    return root
def dough_mat(pic='roti'):
    m, k = fresh('f-'+pic, '#E9CF9C', rough=.82, spec=.18, sss=.22, sss_radius=(1., .55, .25))
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; b.inputs['Subsurface Scale'].default_value = .5; c = picture_node(k, tex(pic+'.png')); h = picture_node(k, tex(pic+'-h.png', False)); K_(c, b.inputs['Base Color']); K_(rng(h, .2, .9, .88, .60), b.inputs['Roughness']); P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(M('ADD', h, M('MULTIPLY', noise(P, 9., 5, .7), .16)), .55, .10), b.inputs['Normal'])
    return m
def dome(r, puff, seed=3):
    """Height of a roti over its radius (0..1): a thin disc when puff = 0, a balloon with a seam when it is 1."""
    r = np.clip(r, 0, 1); flat = .16+.10*np.sqrt(np.clip(1-r**6, 0, 1)); return flat*(1-puff)+puff*(3.3*np.sqrt(np.clip(1-r**2.6, 0, 1))+.12)
def roti(FR, puff, turn=0.):
    """The roti on the fire. puff(f): 0..1. Its picture is the earth's (prepare.py)."""
    nr, nt = 110, 288; r = np.linspace(0, 1, nr)**.85; a = np.linspace(0, 2*math.pi, nt, endpoint=False); R_, A_ = np.meshgrid(r, a, indexing='ij'); im = cv2_height(); u, v = R_*np.cos(A_), R_*np.sin(A_); wob = 1+.010*np.sin(3*A_+1.)+.007*np.sin(5*A_+.4)+.004*np.sin(11*A_); H = im(u, v); low = fbm_(u*1.7, v*1.7)
    def shape(p):
        z = dome(R_, p)*(1+.10*low*p)+(H-.35)*(.10+.10*p)*np.clip((1-R_)*9, 0, 1); x, y = u*RO*wob*(1-.018*p), v*RO*wob*(1-.018*p); return np.stack([-y, x, z], -1).reshape(-1, 3)
    idx = np.arange(nr*nt).reshape(nr, nt); q = np.stack([idx[:-1], np.roll(idx, -1, 1)[:-1], np.roll(idx, -1, 1)[1:], idx[1:]], -1).reshape(-1, 4)[:, ::-1]; o = mesh_obj('roti', shape(puff(FR[0])), q, dough_mat(), True); o.location = FIRE+Vector((0, 0, ROTI_Z-.2)); uvs(o, np.stack([(u/SPAN+1)/2, (v/SPAN+1)/2], -1).reshape(-1, 2)); bot = shape(0.); bot[:, 2] = -.05-.0*bot[:, 2]
    if len(FR) > 1: shape_anim(o, FR, [shape(puff(f)) for f in FR])
    return o
def cv2_height():
    import cv2
    h = cv2.imread(CACHE+'roti-h.png', cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; h = cv2.GaussianBlur(h, (0, 0), 7); n = h.shape[0]; return lambda u, v: cv2.remap(h, ((u/SPAN+1)/2*n-.5).astype(np.float32), ((1-(v/SPAN+1)/2)*n-.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def fbm_(x, y):
    from ten.nextroom.lights import fbm
    return fbm(np.stack([x, y, np.zeros_like(x)], -1).astype(np.float32)+np.float32([5, 9, 2]), 4)
def flame_light(FR, k):
    """What the flame throws on the stone, the iron and the edge of the roti. The flame itself is drawn in fx.py."""
    m = glow('f-flame', '#2E6BFF', FR, lambda f: 26.*k(f)); r = RO+.55; o = tube('flame', [(FIRE.x+r*math.cos(t), FIRE.y+r*math.sin(t), ZC+ROTI_Z-1.5) for t in np.linspace(0, 2*math.pi, 97)], .34, m, 8, 1); o.visible_camera = False; o.visible_glossy = True; return o
# ------------------------------------------------------------------ Ma's things
def on_top(x, y, z=0.): return (x, y, ZC+z)
def powder(name, hex_, dark):
    m, k = fresh(name, hex_, rough=.95, spec=.05)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, 7., 6, .75); K_(mix_(rng(n, .35, .68, 0, 1, True), dark, hex_), b.inputs['Base Color']); K_(bump(M('ADD', n, M('MULTIPLY', noise(P, 1.1, 4, .6), 1.6)), .8, .12), b.inputs['Normal'])
    return m
def cooker(x, y, turn=30.):
    """The pressure cooker: from above, its lid with the weight in the middle, the black handle to one side."""
    root = empty('cooker', on_top(x, y, 4.1)); root.rotation_euler = (0, 0, math.radians(turn)); st = steel('f-cook', .20, '#C9CDD3'); bk = principled('f-bake', '#101218', rough=.32, spec=.5, coat=.2); turned('pot', [(0, 0), (10.2, 0), (11.2, .8), (11.5, 3), (11.5, 14), (11.9, 14.3), (12.1, 14.9), (11.7, 15.3), (11.0, 15.4), (10.6, 15.0), (10.2, 15.6), (8.0, 16.9), (4., 17.6), (0, 17.8)], st, 144, 1, parent=root)
    turned('weight', [(0, 21.8), (.7, 21.8), (.95, 21.5), (.95, 20.6), (1.25, 20.4), (1.25, 19.2), (.6, 18.9), (.55, 17.6)], bk, 48, 1, parent=root); turned('collar', [(1.5, 17.6), (1.45, 18.2), (.6, 18.35)], st, 48, 1, parent=root); turned('valve', [(0, 18.4), (.7, 18.4), (.8, 18.1), (.8, 17.0)], principled('f-valve', '#8E1F1B', rough=.4), 32, 1, parent=root).location = (5.2, 2.4, -.35)
    rbox('grip', 15.5, 2.9, 2.3, 1.0, bk, loc=(18.6, 0, 16.0), parent=root); rbox('grip2', 13.5, 2.5, 1.6, .7, bk, loc=(17.6, 0, 13.4), parent=root); rbox('bracket', 5.5, 2.2, .35, .15, st, loc=(10.4, 0, 16.9), parent=root); rbox('ear', 4.2, 4.6, 1.5, .7, bk, loc=(-12.6, 0, 13.2), parent=root); return root
def dusting(cx, cy, r, n, seed=1, z=.02):
    """Flour that has fallen: many small grains, denser near the middle."""
    g = np.random.default_rng(seed); q = r*np.abs(g.normal(0, .5, n)); a = g.uniform(0, 6.28, n); V, F = [], []
    for i in range(n): x, y = cx+q[i]*math.cos(a[i]), cy+q[i]*math.sin(a[i]); s = .018*(1-g.random())**-.45; s = min(s, .11); b = len(V); m = 5; t = g.uniform(0, 6.28); V += [(x+s*g.uniform(.6, 1.2)*math.cos(t+j*1.2566), y+s*g.uniform(.6, 1.2)*math.sin(t+j*1.2566), ZC+z) for j in range(m)]+[(x, y, ZC+z+s*.6)]; F += [(b+j, b+(j+1) % m, b+m) for j in range(m)]
    return mesh_obj('flour', V, F, principled('f-flour', '#F2EDE2', rough=.95, spec=.05), True)
def board(x, y):
    """The rolling board with a half rolled roti on it, and the pin."""
    root = empty('chakla', on_top(x, y)); wd = plank_('f-chakla', '#B98450', '#7E5128', 0, .55, 1.6); turned('disc', [(0, .8), (11.6, .8), (12.4, 1.1), (12.6, 1.7), (12.3, 2.3), (11.6, 2.45), (0, 2.45)], wd, 128, 1, parent=root); dm, k = fresh('f-dough', '#EFDDB9', rough=.72, spec=.2, sss=.25, sss_radius=(1., .6, .3))
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .9, 6, .65); K_(mix_(rng(n, .42, .66, 0, 1, True), '#E4CFA4', '#F6EBD2'), b.inputs['Base Color']); K_(bump(M('ADD', n, M('MULTIPLY', noise(P, 6., 5, .7), .4)), .5, .10), b.inputs['Normal'])
    nr, nt = 26, 160; V, F = [], []; g = np.random.default_rng(4)
    for i in range(nr):
        r_ = (i/(nr-1))**.8
        for j in range(nt): a = 2*math.pi*j/nt; R = 7.9*(1+.035*math.sin(2*a+.5)+.02*math.sin(3*a+2)+.008*math.sin(9*a)); V.append((R*r_*math.cos(a)-.6, R*r_*math.sin(a)+.4, 2.46+.22*math.sqrt(max(0, 1-r_**10))+.03*math.sin(5*r_*math.cos(a)+3*r_*math.sin(a))))
    F = [(i*nt+j, (i+1)*nt+j, (i+1)*nt+(j+1) % nt, i*nt+(j+1) % nt) for i in range(nr-1) for j in range(nt)]; mesh_obj('dough', V, F, dm, True, root)
    pin = lathe('belan', [(0, -16.4), (.75, -16.2), (1.0, -15.4), (.95, -13.6), (.7, -12.2), (1.15, -11.4), (1.62, -10.2), (1.78, 0), (1.62, 10.2), (1.15, 11.4), (.7, 12.2), (.95, 13.6), (1.0, 15.4), (.75, 16.2), (0, 16.4)], plank_('f-belan', '#C4935C', '#8E5F30', 2, .42, 1.3), 64, root); pin.rotation_euler = (math.pi/2, 0, math.radians(62)); pin.location = (6.4, -4.2, 2.45+1.78+.2); return root
def dabba(x, y, r=10.2):
    """The round spice box, open: seven small bowls. Every kitchen in India has one."""
    root = empty('dabba', on_top(x, y)); st = steel(); turned('box', [(0, .0), (r-.5, 0), (r, .5), (r, 5.4), (r+.12, 5.55), (r-.1, 5.7), (r-.25, 5.4), (r-.25, .5), (0, .35)], st, 144, 1, parent=root); sp = (('#E3A51C', '#B97A0E'), ('#A5230F', '#6E1408'), ('#7A4A22', '#4F2C12'), ('#C9B27A', '#8E7A45'), ('#F1EDE4', '#D5CDBD'), ('#2F2117', '#160F0A'), ('#8F9A3A', '#5E6A22'))
    for i, (h, d) in enumerate(sp):
        a = math.radians(60*(i-1)+12); c = (0, 0) if i == 0 else (6.55*math.cos(a), 6.55*math.sin(a)); q = empty('b', (*c, .4), root); turned('bowl', [(0, .1), (2.4, .1), (2.85, .6), (2.95, 3.9), (3.05, 4.0), (2.85, 4.1), (2.75, 3.8), (2.7, 1.), (0, .8)], st, 64, 1, parent=q); nr, nt = 14, 40; g = np.random.default_rng(i); V = [(2.76*(k/(nr-1))*math.cos(t), 2.76*(k/(nr-1))*math.sin(t), 2.9+.75*(1-(k/(nr-1))**1.6)+.10*math.sin(3*t+i)*(k/(nr-1))) for k in range(nr) for t in np.linspace(0, 2*math.pi, nt, endpoint=False)]; F = [(k*nt+j, (k+1)*nt+j, (k+1)*nt+(j+1) % nt, k*nt+(j+1) % nt) for k in range(nr-1) for j in range(nt)]; mesh_obj('spice', V, F, powder('f-sp%d' % i, h, d), True, q)
    sn = tube('spoon', bez((2.2, -.8, 4.6), (3.4, -2.6, 5.0), (5.4, -5.6, 6.0), (7.4, -8.4, 6.7), n=8), .13, st, 10, 3, root); return root
def thali(x, y, n=4, r=10.6):
    """A steel plate with finished rotis under a corner of cloth."""
    root = empty('thali', on_top(x, y)); turned('plate', [(0, .3), (r-2.2, .3), (r-1.5, .5), (r-.9, 1.5), (r-.2, 1.75), (r, 1.6), (r-.3, 1.3), (r-1., .9), (r-1.8, .1), (0, 0)], steel(), 128, 1, parent=root); g = np.random.default_rng(9); m = dough_mat('roti2'); nr, nt = 40, 120
    for i in range(n):
        ph = g.uniform(0, 6.28); dx, dy = g.normal(0, .35, 2); V, U = [], []
        for k in range(nr):
            q = (k/(nr-1))**.85
            for t in np.linspace(0, 2*math.pi, nt, endpoint=False): V.append((7.3*q*math.cos(t)+dx, 7.3*q*math.sin(t)+dy, .35+.42*i+.30*math.sqrt(max(0, 1-q**8))+.16*math.sin(3*t+ph)*q*q+.10*math.sin(2*t-ph)*q)); U.append(((q*math.cos(t+ph)/SPAN+1)/2, (q*math.sin(t+ph)/SPAN+1)/2))
        uvs(mesh_obj('done', V, [(k*nt+j, (k+1)*nt+j, (k+1)*nt+(j+1) % nt, k*nt+(j+1) % nt) for k in range(nr-1) for j in range(nt)], m, True, root), U)
    return root
def glasses(x, y, turn=0.):
    """Reading glasses, folded open, lying on the stone."""
    root = empty('specs', on_top(x, y)); root.rotation_euler = (0, 0, math.radians(turn)); fr = brass('f-frame', '#C89A4A', .18); gl = principled('f-lens', '#FFFFFF', rough=.0, trans=1., ior=1.45, spec=.5); ts = principled('f-tip', '#2A1710', rough=.35, coat=.4)
    for s in (-1, 1):
        P = [(s*3.35+2.55*math.cos(t)*(1+.05*math.cos(2*t)), 0+.0, 2.05+1.95*math.sin(t)) for t in np.linspace(0, 2*math.pi, 73)]; tube('rim', P, .10, fr, 10, 1, root); L_ = lathe('glass', [(0, .10), (1.5, .07), (2.42, 0)], gl, 48, root); L_.location = (s*3.35, 0, 2.05); L_.rotation_euler = (math.pi/2, 0, 0); L_.scale = (1.05, .78, 1); tube('arm', bez((s*5.95, .1, 2.9), (s*6.1, 4., 2.8), (s*6.0, 9.4, 2.4), n=8), .10, fr, 8, 3, root); tube('tip', bez((s*6.0, 9.2, 2.42), (s*5.95, 12., 1.7), (s*5.8, 13.6, .35), n=8), .19, ts, 10, 4, root)
    tube('bridge', bez((-.85, 0, 2.5), (0, .1, 2.95), (.85, 0, 2.5), n=8), .11, fr, 8, 3, root); return root
def bangles(x, y):
    """Glass bangles, taken off before the dough."""
    root = empty('bangles', on_top(x, y)); cols = (('#1E50E0', 0), ('#1E50E0', 0), ('#D9A23C', 1), ('#0F2F9E', 0), ('#1E50E0', 0), ('#D9A23C', 1)); g = np.random.default_rng(12)
    for i, (h, gold) in enumerate(cols): m = brass('f-bg', '#DFA83E', .14) if gold else principled('f-bangle-'+h[1:], h, rough=.05, coat=1., coat_rough=.02, spec=.6, trans=.35); a = math.radians(6*i); o = tube('bangle', [(3.05*math.cos(t), 3.05*math.sin(t), 0) for t in np.linspace(0, 2*math.pi, 97)], .16, m, 12, 1, root); o.location = (g.normal(0, .5)+.35*i, g.normal(0, .4), .18+.30*i); o.rotation_euler = (g.normal(0, .05)+.03*i, g.normal(0, .05), 0)
    return root
def tongs(x, y, turn=0.):
    """Chimta: one band of steel, bent over and lying on its side a little open."""
    root = empty('chimta', on_top(x, y)); root.rotation_euler = (0, 0, math.radians(turn)); st = steel()
    for s in (-1, 1):
        P = np.array(bez((0, 0), (2.5, s*.8), (10., s*2.1), (20., s*2.2), (29., s*1.5), n=14)); n_ = len(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; N_ = np.stack([-d[:, 1], d[:, 0]], 1); q = np.linspace(0, 1, n_); wd = (.62+.10*np.sin(q*3))*np.sqrt(np.clip((1-q)*16, 0, 1)); L_, R_ = P+N_*wd[:, None], P-N_*wd[:, None]; zt = .42+.10*np.sin(q*9); rows = [np.c_[L_, zt-.09], np.c_[L_, zt], np.c_[P, zt+.05], np.c_[R_, zt], np.c_[R_, zt-.09]]; V = np.vstack(rows); mesh_obj('blade', V, [(j*n_+i, j*n_+i+1, (j+1)*n_+i+1, (j+1)*n_+i) for j in range(4) for i in range(n_-1)], st, True, root)
    tube('bend', [(.8*math.cos(t)-.2, 1.1*math.sin(t), .42) for t in np.linspace(math.pi*.55, math.pi*1.45, 20)], .34, st, 12, 3, root); return root
def towel(x, y, w=19., h=26., turn=0., seed=5):
    """A checked kitchen cloth, folded, with real folds."""
    from ten.nextroom.lights import fbm
    m, k = fresh('f-check', '#F0F1F4', rough=.9, spec=.1, sheen=.3)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeUVMap').outputs[0], sp.inputs[0]); f = lambda c: M('LESS_THAN', M('FLOORED_MODULO', c, 2.6), 1.3); a, c = f(sp.outputs[0]), f(sp.outputs[1]); K_(mix_(M('MULTIPLY', M('ADD', a, c), .5), '#EFF1F6', '#2A56C8'), b.inputs['Base Color']); P = N('ShaderNodeUVMap').outputs[0]; w_ = M('MULTIPLY', M('SINE', M('MULTIPLY', sp.outputs[0], 60.)), M('SINE', M('MULTIPLY', sp.outputs[1], 60.))); K_(bump(w_, .3, .03), b.inputs['Normal'])
    nx, ny = 90, 120; X, Y = np.meshgrid(np.linspace(-w/2, w/2, nx), np.linspace(-h/2, h/2, ny)); n = fbm(np.stack([X*.10+seed, Y*.07, X*0], -1).astype(np.float32), 4); Z = 1.1+.75*np.maximum(n, -1.1)+.35*np.sin(Y*.55+n*2)*np.exp(-((X/w)**2)*3); e = np.minimum(np.minimum(w/2-np.abs(X), h/2-np.abs(Y)), 1.2)/1.2; Z = Z*np.sqrt(np.clip(e, 0, 1))+.05; X = X+.5*np.sin(Y*.23)+n*.4; o = mesh_obj('towel', np.stack([X, Y, Z], -1).reshape(-1, 3), [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)], m, True); uvs(o, np.stack([X, Y], -1).reshape(-1, 2)); o.location = on_top(x, y); o.rotation_euler = (0, 0, math.radians(turn)); return o
def bowl(x, y, r=7.6, what='flour'):
    root = empty('bowl', on_top(x, y)); turned('b', [(0, .1), (r*.45, .1), (r*.7, 1.0), (r*.93, 3.6), (r, 5.2), (r+.12, 5.35), (r-.12, 5.4), (r*.90, 3.7), (r*.66, 1.3), (0, .6)], steel(), 128, 1, parent=root); fl = principled('f-flour', '#F2EDE2', rough=.95, spec=.05)
    if what == 'flour':
        from ten.nextroom.lights import fbm
        nr, nt = 40, 120; q, t = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, 2*math.pi, nt, endpoint=False), indexing='ij'); X, Y = q*np.cos(t), q*np.sin(t); n = fbm(np.stack([X*2.2+3, Y*2.2, X*0], -1).astype(np.float32), 5); Z = 3.4+1.7*(1-q**1.7)+.38*n-1.5*np.exp(-((X-.25)**2+(Y+.2)**2)/.05); mesh_obj('heap', np.stack([X*r*.89, Y*r*.89, Z], -1).reshape(-1, 3), [(k*nt+j, (k+1)*nt+j, (k+1)*nt+(j+1) % nt, k*nt+(j+1) % nt) for k in range(nr-1) for j in range(nt)], fl, True, root)
    return root
def balls(L):
    dm = principled('f-dough', '#EFDDB9'); 
    for i, (x, y, r) in enumerate(L): V, F = ball_part((0, 0, 0), r, (1, 1, .72), 20, 40); g = np.random.default_rng(i); V = np.asarray(V); V = V*(1+.03*np.sin(V[:, :1]*2+i)+.02*np.sin(V[:, 1:2]*3)); o = mesh_obj('ball', V, F, dm, True); o.location = on_top(x, y, r*.70)
def telephone(where, turn, pic, k=1., cover=True, name='hers'):
    """A telephone on its back; turn 90: its top towards -x. pic: a picture's name in CACHE. Returns root and the screen's material."""
    root, mt = phone(CACHE+pic+'.png', k=k); root.location = where; root.rotation_euler = (0, 0, math.radians(turn))
    if cover: le = pile_cloth('f-cover', '#16204E'); rbox('flap', 7.7, 15.9, .22, .10, le, loc=(-8.6, 0, .12), parent=root); rbox('back', 7.8, 16., .20, .09, le, loc=(0, 0, -.06), parent=root); rbox('hinge', 1.3, 15.6, .16, .07, le, loc=(-4.5, 0, .02), parent=root)
    return root, mt
def chai(x, y, seed=1):
    """Tea in a small glass, from above: the glass, the tea with its skin and the foam at its rim."""
    q = empty('chai', (x, y, ZC)); gl = principled('f-tglass', '#FFFFFF', rough=.02, trans=1., ior=1.45); turned('g', [(0, .02), (2.2, .02), (2.35, .25), (3.0, 7.6), (3.08, 7.8), (2.86, 7.8), (2.2, 1.0), (0, .9)], gl, 72, 1, parent=q).visible_shadow = False; m, k = fresh('f-ttea', '#B07B4C', rough=.16, spec=.5, coat=.5, coat_rough=.05)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .55, 5, .6, .8), .35, .7, 0, 1, True), '#A87446', '#BC8A5A'), b.inputs['Base Color'])
    turned('t', [(0, .95), (2.18, 1.02), (2.80, 6.7), (0, 6.62)], m, 72, 1, parent=q); g = np.random.default_rng(seed); n = 70; merged('foam', [(*ball_part(((2.62-abs(g.normal(0, .16)))*math.cos(a), (2.62-abs(g.normal(0, .16)))*math.sin(a), 6.70), r, (1, 1, .5), 5, 8), 0) for a, r in zip(g.uniform(0, 6.3, n), g.uniform(.04, .15, n))], [principled('f-tfoam', '#DDBD94', rough=.35, spec=.5)], True, q)
def cup(x, y, turn=0., seed=1, biscuits=0):
    """A cup of tea on its saucer: white china with a blue line, milky tea with its skin, one or two glucose biscuits."""
    q = empty('cup', (x, y, ZC)); q.rotation_euler = (0, 0, math.radians(turn)); wh, bl = principled('f-china', '#EEF1F5', rough=.13, spec=.5, coat=.6, coat_rough=.04), principled('f-chinab', '#1E49B8', rough=.18, spec=.5, coat=.6, coat_rough=.04); turned('saucer', [(0, .3), (2.6, .3), (2.9, .10), (3.1, .12), (4.7, .72), (6.0, 1.32), (6.2, 1.50), (6.1, 1.58), (5.9, 1.50), (4.6, .95), (3.0, .55), (2.7, .50), (0, .50)], wh, 128, 2, parent=q); turned('line', [(5.55, 1.36), (5.72, 1.445), (5.86, 1.51)], bl, 128, 1, parent=q); turned('line', [(2.95, .56), (3.12, .61)], bl, 96, 1, parent=q)
    turned('cup', [(0, .55), (2.1, .55), (2.25, .50), (2.45, .62), (2.75, 1.5), (3.55, 3.5), (3.98, 5.6), (4.10, 6.55), (4.04, 6.70), (3.92, 6.60), (3.80, 5.6), (3.36, 3.6), (2.5, 1.6), (2.0, 1.1), (0, 1.0)], wh, 128, 2, parent=q); turned('line', [(4.11, 6.30), (4.125, 6.58), (4.05, 6.725), (3.93, 6.64)], bl, 128, 1, parent=q); tube('ear', bez((3.85, 0, 5.75), (5.6, 0, 6.5), (6.9, 0, 5.2), (6.0, 0, 3.3), (4.6, 0, 2.6), (3.15, 0, 2.55), n=14), .40, wh, 20, 4, q)
    m, k = fresh('f-ttea', '#B4814F', rough=.10, spec=.5, coat=.5, coat_rough=.03)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .42, 5, .6, 1.2), .38, .68, 0, 1, True), '#A97544', '#C0935F'), b.inputs['Base Color']); K_(bump(noise(P, .9, 3, .5, .6), .03, .08), b.inputs['Normal'])
    turned('t', [(0, 5.50), (3.70, 5.50), (3.80, 5.56)], m, 96, 1, parent=q); g = np.random.default_rng(seed); n = 90; f = [(3.66-abs(g.normal(0, .13)), a, r) for a, r in zip(np.r_[g.normal(1.1, .5, n//2), g.uniform(0, 6.3, n-n//2)], g.uniform(.03, .13, n))]; merged('foam', [(*ball_part((d*math.cos(a), d*math.sin(a), 5.53), r, (1, 1, .55), 6, 10), 0) for d, a, r in f], [principled('f-tfoam', '#D9B68B', rough=.25, spec=.5)], True, q)
    bm, k = fresh('f-biscuit', '#C48A48', rough=.8, spec=.2)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .35, 6, .7), .35, .7, 0, 1, True), '#B97A38', '#D6A566'), b.inputs['Base Color']); K_(bump(noise(P, 3.2, 5, .75), .35, .06), b.inputs['Normal'])
    for i in range(biscuits):
        w = empty('bis', (-4.7-.5*i, .9-1.6*i, 1.72+.62*i), q); w.rotation_euler = (math.radians(2*i), math.radians(9), math.radians(82+17*i)); rbox('slab', 6.1, 3.7, .58, .16, bm, loc=(0, 0, 0), parent=w); merged('holes', [(*ball_part((u, v, .285), .11, (1, 1, .25), 5, 8), 0) for u in np.linspace(-2.3, 2.3, 5) for v in (-.75, .75)], [principled('f-hole', '#5E3510', rough=.9)], True, w); merged('teeth', [(*ball_part((u, s*1.84, 0), .24, (1, .55, 1.1), 6, 8), 0) for u in np.linspace(-2.85, 2.85, 13) for s in (-1, 1)], [bm], True, w)
    return q
def kitchen_things(chimta=True):
    burner((FIRE.x-38, FIRE.y, ZC)); cooker(FIRE.x-38, FIRE.y, 214); board(71, 290); dusting(71, 290, 17, 900, 3); dusting(56, 279, 8, 200, 5); bowl(97, 312); balls(((92.5, 279.5, 2.2), (97.4, 281.6, 2.1), (94.6, 285., 2.15))); thali(27, 316.5); towel(62, 318, 15, 21, 78); bangles(54.0, 273.5); chimta and tongs(-7, 270.5, 6); dabba(-76, 303)
# ------------------------------------------------------------------ the rooms
def box(x0, x1, y0, y1, z0, z1, mat, name='box', b=0.):
    if b: return rbox(name, x1-x0, y1-y0, z1-z0, b, mat, loc=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]; return mesh_obj(name, V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], mat, False)
def plaster(name, hex_, rough=.92):
    m, k = fresh(name, hex_, rough=rough, spec=.12)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .35, 7, .7); K_(bump(M('ADD', M('MULTIPLY', n, .6), M('MULTIPLY', noise(P, 2.4, 4, .6), .4)), .22, .10), b.inputs['Normal'])
    return m
def tiles():
    """Cement tiles, handmade: no two quite the same, worn where one stands, with dark joints."""
    m, k = fresh('f-tiles', '#E9DFC8', rough=.6, spec=.10)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; uv = N('ShaderNodeUVMap').outputs[0]; t = N('ShaderNodeTexImage'); t.image = tex('tile.png'); t.interpolation = 'Cubic'; t.extension = 'REPEAT'; K_(uv, t.inputs[0]); sp = N('ShaderNodeSeparateXYZ'); K_(uv, sp.inputs[0]); fx_, fy_ = M('FRACT', sp.outputs[0]), M('FRACT', sp.outputs[1]); e = M('MINIMUM', M('MINIMUM', fx_, M('SUBTRACT', 1., fx_)), M('MINIMUM', fy_, M('SUBTRACT', 1., fy_))); joint = rng(e, .004, .011, 1, 0, True); wn = N('ShaderNodeTexWhiteNoise'); cb = N('ShaderNodeCombineXYZ'); K_(M('FLOOR', sp.outputs[0]), cb.inputs[0]); K_(M('FLOOR', sp.outputs[1]), cb.inputs[1]); K_(cb.outputs[0], wn.inputs['Vector']); P = N('ShaderNodeTexCoord').outputs['Object']; w1 = noise(P, .035, 7, .68)
        c = mix_(M('ADD', M('MULTIPLY', wn.outputs[0], .18), .16), t.outputs[0], '#6E6553'); c = mix_(M('MULTIPLY', rng(w1, .45, .75, 0, 1, True), .30), c, '#B9AC92'); K_(mix_(joint, c, '#4A443B'), b.inputs['Base Color']); K_(rng(w1, .35, .7, .38, .66), b.inputs['Roughness']); K_(bump(M('SUBTRACT', M('MULTIPLY', noise(P, .4, 4, .6), .25), joint), .35, .08), b.inputs['Normal'])
    return m
def terrazzo():
    m, k = fresh('f-terrazzo', '#B9B7B2', rough=.22, spec=.45, coat=.3, coat_rough=.12)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = .55; K_(P, v.inputs['Vector']); v2 = N('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = 1.3; K_(P, v2.inputs['Vector']); sp = N('ShaderNodeSeparateColor'); K_(v.outputs['Color'], sp.inputs[0]); sp2 = N('ShaderNodeSeparateColor'); K_(v2.outputs['Color'], sp2.inputs[0]); c = mix_(rng(v2.outputs['Distance'], .22, .30, 1, 0, True), '#8F8D8A', mix_(rng(sp2.outputs[1], .3, .7, 0, 1), '#5C5A5C', '#D8D3C8')); c = mix_(M('MULTIPLY', rng(v.outputs['Distance'], .42, .52, 1, 0, True), M('GREATER_THAN', sp.outputs[0], .45)), c, mix_(rng(sp.outputs[1], .3, .7, 0, 1), '#3F4552', '#C9BFB0')); K_(c, b.inputs['Base Color']); K_(rng(noise(P, .03, 6, .65), .35, .65, .12, .34), b.inputs['Roughness'])
    return m
def curtain(x, y0, y1, z0, z1, turn=0, seed=1):
    """A thin curtain in pleats; light comes through."""
    m, k = fresh('f-curtain', '#C9D6F5', rough=.8, spec=.1)
    if k: nt = m.node_tree; N_, K_ = nt.nodes.new, nt.links.new; o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N_('ShaderNodeBsdfTranslucent'), N_('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin('#BFD0FF'), 1); mx.inputs[0].default_value = .55; K_(k[0].outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    g = np.random.default_rng(seed); ny, nz = 220, 26; Y, Z = np.meshgrid(np.linspace(0, 1, ny), np.linspace(0, 1, nz)); ph = Y*(y1-y0)/7.2*2*math.pi+.8*np.sin(Y*9+seed); X = x+(2.3+1.2*(1-Z))*np.sin(ph+.25*np.sin(Z*3+seed))+.8*np.sin(ph*.37+Z*2); V = np.stack([X, y0+Y*(y1-y0)+1.2*np.cos(ph), z0+Z*(z1-z0)], -1).reshape(-1, 3); return mesh_obj('curtain', V, [(j*ny+i, j*ny+i+1, (j+1)*ny+i+1, (j+1)*ny+i) for j in range(nz-1) for i in range(ny-1)], m, True)
def pillow(x, y, z, turn, w=62., h=40., t=15., hex_='#E9EEFB', seed=1):
    from ten.nextroom.lights import fbm
    n = 72; U, V = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); b = np.clip((1-np.abs(U)**3.4)*(1-np.abs(V)**3.4), 0, 1)**.42; w1 = fbm(np.stack([U*1.6+seed, V*1.3, U*0], -1).astype(np.float32), 4, .55); P = []
    for s_ in (1, -1): k = 1-.075*(np.abs(U)*np.abs(V))**1.5; X, Y = U*w/2*(1-.05*(1-np.abs(V)**2))*k, V*h/2*(1-.06*(1-np.abs(U)**2))*k; P.append(np.stack([X, Y, s_*b*t/2*(1+.16*w1)+(.55*w1*b if s_ > 0 else 0)], -1).reshape(-1, 3))
    F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(n-1) for i in range(n-1)]; o = mesh_obj('pillow', np.vstack(P), F+[tuple(q+n*n for q in f[::-1]) for f in F], cotton_('f-pillow'+hex_[1:], hex_, pitch=40.), True); o.location = (x, y, z+t*.42); o.rotation_euler = (0, 0, math.radians(turn)); return o
def slipper(x, y, turn, left=True):
    """A rubber slipper: white footbed, blue sole and strap. The most worn shoe of India."""
    root = empty('chappal', (x, y, 0)); root.rotation_euler = (0, 0, math.radians(turn)); s = -1 if left else 1; t = np.linspace(0, 2*math.pi, 72, endpoint=False); v = np.sin(t); u = np.cos(t); W = np.where(v > 0, 4.9+.35*np.sin(v*math.pi), 3.9)*(1-.10*np.exp(-((v-.05)/.35)**2)); P = np.stack([u*W+s*.5*v*np.abs(v)-s*.35*np.exp(-((v+.1)/.4)**2), v*13.2], 1); slab(P, 0, 1.15, .22, principled('f-sole', '#1F4FD8', rough=.6), 'sole', root); slab(P*.985, 1.10, 1.75, .28, principled('f-foot', '#ECEFF5', rough=.75), 'bed', root); st = principled('f-strap', '#1C49CC', rough=.42, spec=.5)
    for q in (-1, 1): tube('strap', bez((s*-.7, 7.2, 1.7), (s*-.7+q*1.0, 6.4, 3.3), (q*3.0, 2.6, 4.4), (q*4.15, -1.2, 3.0), (q*4.0, -2.4, 1.6), n=10), .62, st, 12, 4, root)
    return root
def fan(x, y, z, FR, speed=52., phase=10.):
    """The ceiling fan, seen from above when the lens passes it."""
    root = empty('fan', (x, y, z)); br = principled('f-fan', '#DDE3F0', rough=.4, coat=.3, coat_rough=.2); gd = brass('f-fanb', '#C9A05A', .25); turned('motor', [(0, 5.5), (5., 5.2), (9.5, 3.6), (11., 1.), (10.6, -2.2), (7.5, -4.6), (0, -5.2)], br, 96, 1, parent=root); turned('ringb', [(9.6, 3.75), (10.1, 3.6), (10.1, 3.2), (9.6, 3.2)], gd, 96, 1, parent=root); tube('rod', [(0, 0, 5), (0, 0, 24)], 1.1, br, 20, 2, root)
    for k in range(3):
        b = empty('blade', (0, 0, 0), root); b.rotation_euler = (0, 0, 2*math.pi*k/3); P = np.array([(10., -2.6), (17., -3.6), (30., -7.0), (58., -7.8), (62.5, -6.4), (63.5, 0), (62.5, 6.4), (58., 7.4), (30., 5.6), (17., 3.6), (10., 2.6)]); o = slab(P, -.35, .15, .1, br, 'wing', b); o.rotation_euler = (math.radians(9), 0, 0)
    bake(root, FR, [Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(phase+speed*f), 4, 'Z') for f in FR]); return root
def door(open_=0.):
    """The door between the two rooms, hinged at its left (x = DOOR[0]), opening into the kitchen. open_: degrees."""
    x0, x1 = DOOR; root = empty('door', (x0+1, 2., 0)); root.rotation_euler = (0, 0, math.radians(open_)); wd = plank_('f-door', '#8A5A34', '#4E2E18', 2, .38, .8); w = x1-x0-2; slabx = lambda a, b, c, d, y0, y1, mt, r=.25: rbox('p', b-a, y1-y0, d-c, r, mt, loc=((a+b)/2, (y0+y1)/2, (c+d)/2), parent=root); slabx(0, w, 1.5, 203, -1.6, 1.6, wd, .3)
    for a, b, c, d in ((9, w/2-3, 20, 92), (w/2+3, w-9, 20, 92), (9, w/2-3, 108, 192), (w/2+3, w-9, 108, 192)):
        for q in (-1, 1): slabx(a, b, c, d, q*1.75-.35, q*1.75+.35, wd, .3)
    br = brass('f-knob', '#D0A255', .22)
    for q in (-1, 1): tube('handle', [(w-6, q*1.6, 100), (w-6, q*6., 100), (w-17, q*6.2, 100)], .85, br, 18, 5, root); r_ = lathe('rose', [(0, .5), (2.3, .5), (2.5, .2), (2.5, 0), (0, 0)], br, 40, root); r_.location = (w-6, q*1.6, 100); r_.rotation_euler = (-q*math.pi/2, 0, 0)
    fr = plank_('f-frame-d', '#7A4C2A', '#43260F', 2, .42, .8); box(x0-5, x0, -7.4, 7.4, 0, 208, fr); box(x1, x1+5, -7.4, 7.4, 0, 208, fr); box(x0-5, x1+5, -7.4, 7.4, 203.6, 209, fr); return root
def cut_mat():
    """What the knife shows: bricks between two skins of plaster, bright enough to be read at once."""
    m, k = fresh('f-cut', '#E9E2D6', rough=.95, spec=.05)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); n = noise(P, .8, 6, .65); br = N('ShaderNodeTexBrick'); K_(P, br.inputs['Vector']); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = 21.; br.inputs['Row Height'].default_value = 4.6; br.inputs['Mortar Size'].default_value = .42; br.inputs['Mortar Smooth'].default_value = .2; br.offset = .5; br.inputs['Color1'].default_value = (*lin('#C9A98C'), 1); br.inputs['Color2'].default_value = (*lin('#D9C0A6'), 1); br.inputs['Mortar'].default_value = (*lin('#F3EEE4'), 1); c = mix_(M('MULTIPLY', rng(n, .4, .7, 0, 1, True), .35), br.outputs[0], '#F6F2EA'); ay = M('ABSOLUTE', sp.outputs[1]); c = mix_(M('MULTIPLY', M('GREATER_THAN', ay, 4.5), M('LESS_THAN', ay, 6.6)), c, '#FBF8F2'); K_(c, b.inputs['Base Color']); K_(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .42
    return m
def walls(top=HT):
    """The walls as if a knife had gone through the building: what is cut shows plaster, brick and plaster."""
    k = plaster('f-wall-k', '#C9B48E'); b = plaster('f-wall-b', '#AEBBD6'); cut = cut_mat(); T = 11.
    def wall(x0, x1, y0, y1, z0, z1, mat): box(x0, x1, y0, y1, z0, z1, mat, 'wall'); box(x0, x1, y0, y1, z1, z1+.6, cut, 'cut') if z1 >= top-1 else None
    wall(-W2-T, -W2, WT, KY+T, 0, top, k); wall(W2, W2+T, WT, KY+T, 0, top, k); wall(-W2-T, W2+T, KY, KY+T, 0, top, k); wall(W2, W2+T, BY-T, -WT, 0, top, b); wall(-W2-T, W2+T, BY-T, BY, 0, top, b)
    for x0, x1, z0 in ((-W2-T, DOOR[0]-5, 0), (DOOR[1]+5, W2+T, 0), (DOOR[0]-5, DOOR[1]+5, 209)): box(x0, x1, 0, WT, z0, top, k, 'wall'); box(x0, x1, -WT, 0, z0, top, b, 'wall'); box(x0, x1, -WT, WT, top, top+.6, cut, 'cut')
    wy0, wy1, wz0, wz1 = -168., -36., 84., 226.                                              # the window
    for y0, y1, z0, z1 in ((BY-T, wy0, 0, top), (wy1, -WT, 0, top), (wy0, wy1, 0, wz0), (wy0, wy1, wz1, top)): box(-W2-T, -W2, y0, y1, z0, z1, b, 'wall')
    box(-W2-T, -W2, BY-T, -WT, top, top+.6, cut, 'cut'); wh = principled('f-white', '#E8ECF5', rough=.45); [box(-W2-7, -W2-3, y-1.8, y+1.8, wz0, wz1, wh) for y in (wy0+1.8, (wy0+wy1)/2, wy1-1.8)]; [box(-W2-7, -W2-3, wy0, wy1, z-1.8, z+1.8, wh) for z in (wz0+1.8, wz1-1.8)]; box(-W2-9, -W2+4, wy0-3, wy1+3, wz0-3, wz0, wh, 'sill', .5); ir = principled('f-grille', '#0E1424', rough=.5); [box(-W2-9.6, -W2-8.8, y-.5, y+.5, wz0, wz1, ir) for y in np.linspace(wy0, wy1, 13)[1:-1]]; [box(-W2-9.9, -W2-8.5, wy0, wy1, z-.7, z+.7, ir) for z in np.linspace(wz0, wz1, 5)[1:-1]]
def bedroom(FR, phone_k=1.35, pic='heard', lying=False):
    """Your room at night. Returns the telephone's root and the material of its screen."""
    from ten.nextroom.prepare import BED
    B = BED; wd = plank_('f-bed', '#6E4526', '#3A2110', 0, .4, .7); box(B['x0']-3, B['x1']+3, B['y0']-2, B['y1']+3, 16, 34, wd, 'frame', 1.); box(B['x0']-3, B['x1']+3, BY+.5, BY+5, 16, 108, wd, 'head', 1.2); box(B['x0'], B['x1'], B['y0'], B['y1'], 32, B['z'], cotton_('f-sheet', '#DDE6FA'), 'mattress', 4.); D = np.load(CACHE+('blanket-open.npz' if lying else 'blanket.npz')); P = D['P']; ny, nx = P.shape[:2]; bl = mesh_obj('blanket', P.reshape(-1, 3), [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)], razai_('#2A4FC4'), True); uvs(bl, D['uv'].reshape(-1, 2)); pillow(*((12, -306, B['z']+.3, 11) if lying else (16, -305, B['z']+2, 6)), seed=3); pillow(88, -304, B['z']+(.3 if lying else 2), -7, seed=8)
    stripes = cotton_('f-rug', '#2B3F86', '#A9BCEB', 9., .95); rg = [box(-128+0*i, -46, -262+13.2*i, -262+13.2*i+(9.2 if i % 2 else 13.2), .1, 1.0, stripes if i % 2 else cotton_('f-rug2', '#D8D2C4', '#FFFFFF', 9., .95), 'rug', .3) for i in range(12)]; slipper(-34, -196, 14, True); slipper(-22.5, -193, 3, False)
    tb = plank_('f-table', '#7A4E2C', '#45280F', 0, .4, .9); box(-64, -28, -322, -290, 40, 43, tb, 'top', .6); [box(x-1.6, x+1.6, y-1.6, y+1.6, 0, 40, tb) for x in (-61, -31) for y in (-319, -293)]; notebook((-46, -306, 43), .25, 14, 20, 2.2, False); g_ = principled('f-water', '#FFFFFF', rough=.02, trans=1., ior=1.4); turned('bottle', [(0, 43), (3.4, 43), (3.7, 43.6), (3.7, 58), (3.0, 61), (1.5, 63.5), (1.4, 66), (0, 66)], steel('f-bottle', .22, '#8FA6D8'), 64, 1).location = (-34.5, -297.5, 0)
    wr = plank_('f-ward', '#8C8F98', '#6C707C', 2, .5, .7); box(-168, -112, -326, -222, 0, 212, wr, 'wardrobe', .8); sc = principled('f-case', '#1B2A66', rough=.5, coat=.2); box(-164, -118, -318, -252, 212.5, 236, sc, 'case', 4.); box(-160, -124, -246, -226, 212.5, 224, plank_('f-carton', '#B08A5E', '#8F6C46', 0, .9, .3), 'carton', .4)
    tb2 = plank_('f-desk', '#6B4427', '#3B2212', 1, .42, .8); box(116, 168, -104, -12, 72, 75, tb2, 'desk', .6); [box(x-2, x+2, y-2, y+2, 0, 72, tb2) for x in (120, 164) for y in (-100, -16)]; notebook((146, -66, 75), .12, 15, 21, 2.6, False); notebook((147, -65, 77.7), -.2, 13, 19, 1.8, False); lp = principled('f-laptop', '#59647E', rough=.35, metal=.8); box(126, 158, -50, -27, 75, 76.6, lp, 'laptop', .6); ch = plank_('f-chair', '#7A4E2C', '#4A2B14', 1, .45, .8); box(76, 112, -78, -42, 43, 46, ch, 'seat', 1.2); [box(x-1.7, x+1.7, y-1.7, y+1.7, 0, 43, ch) for x in (79, 109) for y in (-75, -45)]; box(75, 78, -78, -42, 60, 84, ch, 'rest', 1.)
    pile_ = [('#C9D3EA', 0, 0, 4), ('#26408F', 6, 8, 3), ('#E3B45E', -7, 3, 2.6), ('#8794B5', 14, -5, 3.4)]; [towel(94, -60, 24+4*i, 28-3*i, 25*i-20, 20+i) for i in range(3)]; [setattr(o, 'location', (94+2*i, -60+3*i, 46+2.4*i)) for i, o in enumerate([q for q in bpy.data.objects if q.name.startswith('towel')][-3:])]
    for i, o in enumerate([q for q in bpy.data.objects if q.name.startswith('towel')][-3:]): o.data.materials.clear(); o.data.materials.append(cotton_('f-cl%d' % i, ('#C9D3EA', '#26408F', '#D8AE62')[i], pitch=30.))
    curtain(-W2+7, -196, -146, 60, 238, seed=1); curtain(-W2+7, -54, -16, 60, 238, seed=4); tube('rail', [(-W2+7, -202, 240), (-W2+7, -12, 240)], 1.2, brass('f-rail', '#B8945A', .3), 16, 4); None if lying else fan(-14, -165, 238, FR)                       # from above there is no ceiling, so there is no fan
    root, mt = phone(CACHE+pic+'.png', k=phone_k); M = _mv.lying() if lying else _mv.yours(); root.matrix_world = Matrix([list(r) for r in M]); c, n_ = M[:3, 3]+M[:3, 2]*1.1, M[:3, 2]; g = area('screenlight', tuple(c), tuple(c+n_*10), 6.4, 4200*phone_k, '#D6E2FF', 14.); g.visible_camera = False; g.visible_glossy = False; return root, mt
def dinner():
    """The small table in the kitchen: a plate that waits, covered with another one."""
    wd = plank_('f-table', '#7A4E2C', '#45280F'); box(52, 128, 62, 138, 70, 74, wd, 'top', 1.); [box(x-2.4, x+2.4, y-2.4, y+2.4, 0, 70, wd) for x in (57, 123) for y in (67, 133)]; c = towel(90, 100, 60, 60, 0, 11); c.location = (90, 100, 73.6); c.scale = (1, 1, .16); st = steel()
    root = empty('p', (84, 104, 74.4)); turned('under', [(0, .3), (10.2, .3), (11.6, 1.3), (13.2, 1.9), (13.4, 1.7), (12.4, .8), (10.6, 0), (0, 0)], st, 128, 1, parent=root); turned('over', [(0, 6.4), (8.6, 6.3), (10.2, 5.6), (11.4, 3.2), (12.4, 2.6), (12.4, 2.3), (11.2, 2.7), (9.8, 5.2), (0, 6.0)], st, 128, 1, parent=root); turned('glass', [(0, 0), (3.0, 0), (3.3, .4), (3.9, 10.6), (4.1, 10.9), (3.8, 11.), (3.6, 10.6), (3.0, 1.), (0, .8)], st, 96, 1, parent=root).location = (19, 12, 0); tube('spoon', bez((17, -10, .6), (17.5, -2, .8), (18, 4, .9), n=8), .22, st, 10, 3, root)
    for x, y in ((90, 38), (28, 100)): turned('stool', [(0, 45), (15.5, 45), (16.4, 44.4), (16.4, 42.6), (15.5, 42), (0, 42)], plank_('f-stool', '#8A5A34', '#4E2E18', 0, .45, .8), 96, 1).location = (x, y, 0)
def kitchen_room(FR):
    """The rest of the kitchen, for the pictures that show more than the counter."""
    w = 2*W2; o = mesh_obj('kfloor', [(-W2, -WT, 0), (W2, -WT, 0), (W2, KY, 0), (-W2, KY, 0)], [(0, 1, 2, 3)], tiles(), False); uvs(o, [(0, 0), (w/20, 0), (w/20, (KY+WT)/20), (0, (KY+WT)/20)]); cb = principled('f-cab', '#17337F', rough=.34, spec=.5, coat=.25, coat_rough=.12); box(-W2, W2, 270, KY, 9, ZC-3.2, cb, 'cabinet'); box(-W2, W2, 276, KY, 0, 9, principled('f-plinth', '#0B0F1C', rough=.5), 'plinth'); hd = steel('f-handle', .2, turn=False); X_ = np.arange(-W2, W2+1, 56.67); [box(x-.35, x+.35, 268.4, 270.1, 9.5, ZC-4, principled('f-gap', '#060914', rough=.8), 'gap') for x in X_]; [rbox('leaf', 55.6, 1.6, ZC-15, .3, cb, loc=((a+b)/2, 269.4, (9+ZC-4)/2+.6)) for a, b in zip(X_[:-1], X_[1:])]; [rbox('bar', 1.1, 1.1, 20, .5, hd, loc=(b-6 if i % 2 == 0 else a+6, 266.6, 66)) for i, (a, b) in enumerate(zip(X_[:-1], X_[1:]))]; fr = principled('f-fridge', '#C4CEDD', rough=.35, metal=.6); box(106, 168, 6, 58, 0, 172, fr, 'fridge', 3.); c = towel(137, 32, 44, 40, 4, 31); c.location = (137, 32, 172); st = steel(); turned('tin', [(0, 172), (7, 172), (7.4, 172.6), (7.4, 186), (7.0, 186.6), (0, 186.8)], st, 96, 1).location = (127, 22, 0); turned('tin2', [(0, 172), (5, 172), (5.4, 172.6), (5.4, 182), (5.0, 182.6), (0, 182.8)], st, 96, 1).location = (147, 43, 0); dinner()
    sk = steel('f-sink', .24); box(-150, -98, 272, 318, ZC-1.0, ZC+.25, sk, 'sink', .6); box(-146, -102, 276, 314, ZC-.2, ZC+.35, principled('f-sinkin', '#6E747E', rough=.3, metal=1.), 'well', .5); tube('tap', bez((-124, 322, ZC), (-124, 322, ZC+16), (-124, 314, ZC+23), (-124, 302, ZC+19), n=10), 1.1, steel('f-tap', .12), 18, 5); bowl(146, 300, 9.5, 'none'); dabba(122, 288, 9.4)
def calendar():
    """A tear-off calendar that nobody has torn off yet: it still says 31."""
    from PIL import Image, ImageDraw; from ten.nextroom.ui import F as FO
    p = CACHE+'calendar.png'
    if not os.path.exists(p):
        im = Image.new('RGB', (720, 1000), '#F6F2E6'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 720, 200), fill='#1E49B8'); d.text((360, 104), 'DECEMBER', fill='#FFFFFF', font=FO('ExpandedExtraBold', 88), anchor='mm'); d.text((360, 520), '31', fill='#B4181D', font=FO('ExpandedExtraBold', 430), anchor='mm'); d.text((360, 820), 'Thursday', fill='#23304E', font=FO('ExpandedSemiBold', 84), anchor='mm'); d.text((360, 920), '2026', fill='#23304E', font=FO('ExpandedMedium', 64), anchor='mm'); im.save(p)
    return p
def kitchen_wall(FR):
    """The wall behind the counter, for the eyes of somebody who stands in the door: tiles, a shelf with steel tins and lentils, ladles on their hooks, a clock, a calendar, switches, the gas."""
    st, al, wd = steel(), principled('f-tin', '#C9CDD3', rough=.17, metal=1.), plank_('f-shelf', '#7A4A28', '#44260F', 0, .45, .8); y = KY-.05; m, k = fresh('f-splash', '#EEF1F4', rough=.16, spec=.5, coat=.5, coat_rough=.06)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); a, c = M('MULTIPLY', sp.outputs[0], .1), M('MULTIPLY', sp.outputs[2], .1); fa, fc = M('FRACT', a), M('FRACT', c); e = M('MINIMUM', M('MINIMUM', fa, M('SUBTRACT', 1., fa)), M('MINIMUM', fc, M('SUBTRACT', 1., fc))); j = rng(e, .012, .03, 1, 0, True); dm = M('ADD', M('ABSOLUTE', M('SUBTRACT', fa, .5)), M('ABSOLUTE', M('SUBTRACT', fc, .5))); pick_ = M('LESS_THAN', M('MODULO', M('ADD', M('FLOOR', M('ADD', a, 100.)), M('MULTIPLY', M('FLOOR', c), 2.)), 5.), .5); c1 = mix_(M('MULTIPLY', pick_, M('MULTIPLY', M('LESS_THAN', dm, .34), M('GREATER_THAN', dm, .16))), '#EEF1F4', '#2553C8'); K_(mix_(j, c1, '#9FA6AE'), b.inputs['Base Color']); K_(bump(M('MULTIPLY', j, -1.), .5, .08), b.inputs['Normal'])
    mesh_obj('splash', [(-W2, y, ZC), (W2, y, ZC), (W2, y, 146), (-W2, y, 146)], [(0, 1, 2, 3)], m, False); rbox('shelf', 214, 24, 3, .6, wd, loc=(-46, KY-12, 170)); [rbox('br', 2, 20, 12, .5, principled('f-brk', '#1B2230', rough=.5), loc=(x, KY-11, 163)) for x in (-140, -46, 48)]; x = -146.
    for r, h in ((11.5, 27), (10.5, 24), (9.4, 21), (8.3, 18), (7.2, 15)): x += r; turned('tin', [(0, 0), (r-.5, 0), (r, .5), (r, h*.78), (r+.2, h*.79), (r+.2, h*.83), (r+.35, h*.84), (r+.35, h*.97), (r-.4, h), (1.6, h+.2), (1.5, h+1.6), (0, h+1.8)], al, 96, 1).location = (x, KY-13, 171.5); x += r+1.2
    gl = principled('f-jar', '#FFFFFF', rough=.03, trans=1., ior=1.45); x += 3
    for c, c2 in (('#E2A62B', '#B97A12'), ('#C9512A', '#8E2F14'), ('#8E9A3C', '#5E6822'), ('#EFE8D6', '#CFC4A8')): x += 6; q = empty('jar', (x, KY-13, 171.5)); turned('g', [(0, 0), (5.2, 0), (5.6, .5), (5.6, 15), (4.6, 16.6), (4.6, 17.4)], gl, 64, 1, parent=q); turned('in', [(0, .5), (5.2, .5), (5.3, 12.4), (3, 12.9), (0, 13.1)], powder('f-dal'+c[1:], c, c2), 48, 1, parent=q); turned('lid', [(0, 19.4), (4.9, 19.3), (5.1, 18.9), (5.1, 17.0), (4.8, 16.9)], principled('f-jl', '#2358C9', rough=.35), 48, 1, parent=q); x += 6.4
    tube('rail', [(64, KY-4, 178), (150, KY-4, 178)], .7, st, 16, 4); [(tube('ladle', bez((x_, KY-4.6, 179), (x_, KY-5.6, 176), (x_, KY-5.6, 160), (x_, KY-5.6, 146), n=8), .45, st, 12, 3), turned('cup', [(0, 0), (2.6, .5), (rr, 2.2), (rr+.15, 3.4), (rr-.1, 3.5), (rr-.3, 2.3), (0, .4)], st, 48, 1).__setattr__('matrix_basis', Matrix.Translation((x_, KY-6.6, 142.5)) @ Matrix.Rotation(math.radians(70), 4, 'X'))) for x_, rr in ((72, 4.2), (84, 5.0), (96, 3.6), (108, 4.6))]; c = towel(132, 0, 26, 40, 0, 9); c.matrix_basis = Matrix.Translation((132, KY-4, 157)) @ Matrix.Rotation(math.pi/2, 4, 'X')
    ck = empty('clock', (-6, KY-.2, 216)); ck.rotation_euler = (math.pi/2, 0, 0); turned('case', [(0, 0), (13, 0), (14, .6), (14.2, 3), (13.4, 3.6), (12.6, 3.), (12.5, 1.6), (0, 1.6)], principled('f-ck', '#1B3FA6', rough=.3, coat=.4), 96, 1, parent=ck); turned('dial', [(0, 1.7), (12.4, 1.7)], principled('f-ckd', '#F5F3EC', rough=.6), 64, 1, parent=ck); bk = principled('f-ckh', '#11151F', rough=.5)
    for i in range(12): a = i*math.pi/6; o = rbox('t', .6, 1.8, .1, .04, bk, loc=(10.6*math.sin(a), 10.6*math.cos(a), 1.85), parent=ck); o.rotation_euler = (0, 0, -a)
    for l_, w_, an, z in ((6.6, 1.0, 1., 2.0), (10.2, .7, 12., 2.2)): a = math.radians(an); o = rbox('hand', w_, l_, .14, .05, bk, loc=(l_*.42*math.sin(a), l_*.42*math.cos(a), z), parent=ck); o.rotation_euler = (0, 0, -a)
    cm, kk = fresh('f-cal', '#FFFFFF', rough=.85, spec=.1)
    if kk: b, N, K_ = kk[:3]; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(calendar()); K_(N('ShaderNodeUVMap').outputs[0], t.inputs[0]); K_(t.outputs[0], b.inputs['Base Color'])
    o = mesh_obj('cal', [(78, y-.6, 192), (102, y-.6, 192), (102, y-.6, 225), (78, y-.6, 225)], [(0, 1, 2, 3)], cm, False); uvs(o, [(0, 0), (1, 0), (1, 1), (0, 1)]); rbox('sw', 19, 1.6, 12, .5, principled('f-sw', '#ECEBE4', rough=.4), loc=(50, KY-.9, 122)); [rbox('sk', 2.8, 1., 4.4, .3, principled('f-sk', '#F8F7F2', rough=.35), loc=(43.5+4*i, KY-2.1, 122)) for i in range(3)]; [turned('ho', [(0, .3), (.5, .3), (.5, 0)], bk, 16, 1).__setattr__('matrix_basis', Matrix.Translation((56+dx, KY-1.6, 122+dz)) @ Matrix.Rotation(math.pi/2, 4, 'X')) for dx, dz in ((-1.4, -1), (1.4, -1), (0, 1.6))]
    rd, k9 = fresh('f-lpg', '#A3130F', rough=.42, spec=.45)
    if k9: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k9; P = N('ShaderNodeTexCoord').outputs['Object']; w = rng(noise(mapping(P, (1., 1., .5)), .16, 8, .72, .6), .62, .70, 0, 1, True); K_(mix_(M('MULTIPLY', w, .8), '#A3130F', '#5B2A20'), b.inputs['Base Color']); K_(rng(noise(P, .22, 5, .6), .3, .7, .34, .55), b.inputs['Roughness']); K_(bump(noise(P, .10, 4, .6), .06, .3), b.inputs['Normal'])
    q = empty('lpg', (52, 246, 0)); turned('cyl', [(0, 3), (14, 3), (16.4, 6), (16.8, 10), (16.8, 40), (15.6, 47), (10, 52), (4, 53.6), (0, 53.8)], rd, 96, 2, parent=q); turned('foot', [(15.4, 0), (15.8, 0), (15.8, 5), (15.4, 5)], rd, 72, 1, parent=q); [tube('col', [(9.5*math.cos(a0+t), 9.5*math.sin(a0+t), 63) for t in np.linspace(0, 1.7, 16)], 1.1, rd, 14, 3, q) for a0 in (.2, 3.35)]; [tube('leg', [(9.5*math.cos(a), 9.5*math.sin(a), 51), (9.5*math.cos(a), 9.5*math.sin(a), 63)], .9, rd, 12, 2, q) for a in (.3, 1.8, 3.45, 4.95)]; turned('valve', [(0, 60.5), (2.2, 60.5), (2.4, 60), (2.4, 57), (1.5, 56.6), (1.5, 53)], brass('f-valve2', '#C99A4A', .25), 32, 1, parent=q); tube('hose', bez((52, 246, 59), (44, 262, 66), (30, 292, 78), (8, 300, 82), n=12), .8, principled('f-hose', '#E0862B', rough=.5), 14, 3)
    # the flame seen from the side: small tongues round the rim, each with its own flicker
    g = np.random.default_rng(4); V, F = [], []
    for i in range(44):
        a = 2*math.pi*i/44+g.normal(0, .02); u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); h = g.uniform(1.4, 2.3); c0 = np.array([FIRE.x, FIRE.y, ZC+ROTI_Z-2.6])+u*(RO-.6); b_ = len(V); V += [tuple(c0+v*.42), tuple(c0-v*.42), tuple(c0+u*.9+np.array([0, 0, h*.55])+v*.34), tuple(c0+u*.9+np.array([0, 0, h*.55])-v*.34), tuple(c0+u*1.25+np.array([0, 0, h]))]; F += [(b_, b_+1, b_+3, b_+2), (b_+2, b_+3, b_+4)]
    o = mesh_obj('tongues', V, F, glow('f-tong', '#3C78FF', FR, lambda f: 7.+1.6*math.sin(f*2.3)+1.2*math.sin(f*5.1)), False); return o
def bed_floor(): mesh_obj('bfloor', [(-W2, BY, 0), (W2, BY, 0), (W2, -WT, 0), (-W2, -WT, 0)], [(0, 1, 2, 3)], terrazzo(), False)
# ------------------------------------------------------------------ light. The rule for all of it: small, hard, from one direction, with real shadows and real black; no glow, no haze
def crisp(): bpy.context.scene.render.motion_blur_shutter = .28
LAMP = (-50., 192., 204.)
def pendant(FR, fn=lambda f: 1., k=1.):
    """The kitchen's only lamp: a bulb under an enamel shade on its cord. It is small, so everything it lights has a hard shadow, and what it does not light is black."""
    x, y, z = LAMP; en, wh = principled('f-enamel', '#1B3FA6', rough=.22, coat=.6, coat_rough=.08), principled('f-enamel-w', '#F2F0EA', rough=.35); root = empty('pendant', LAMP); turned('shade', [(2.2, 9.5), (3.4, 9.2), (5.2, 7.2), (9.5, 4.4), (14.6, .4), (15.4, -1.2), (15.7, -1.3)], en, 128, 1, parent=root); turned('inside', [(15.6, -1.4), (14.4, .1), (9.3, 4.1), (5.0, 6.9), (3.2, 8.8), (0, 9.0)], wh, 128, 1, parent=root); turned('cap', [(0, 13.2), (1.5, 13.), (2.1, 12.2), (2.2, 9.5)], brass('f-cap', '#C89B4E', .25), 48, 1, parent=root); tube('cord', [(0, 0, 13), (0, 0, 57)], .28, principled('f-cord', '#0C0E14', rough=.6), 10, 2, root); b = turned('bulb', [(0, -1.4), (1.6, -1.0), (2.7, .4), (2.9, 2.2), (2.3, 4.2), (1.3, 6.0), (1.2, 8.4)], glow('f-bulb', '#FFDDB0', FR, lambda f: 26.*k*fn(f)), 48, 1, parent=root); b.visible_shadow = False; [setattr(q, 'visible_glossy', False) for q in root.children]
    l = bpy.data.lights.new('bulb', 'SPOT'); l.color = lin('#FFDCB2'); l.spot_size = math.radians(152); l.spot_blend = .10; l.shadow_soft_size = 2.4; o = bpy.data.objects.new('bulb-light', l); bpy.context.collection.objects.link(o); o.location = (x, y, z+1.); bake_value(l, 'energy', FR, [float(3100000*k*fn(f)) for f in FR]); o.visible_camera = False; return o
def ceilings(rooms=('k', 'b')):
    """There are ceilings: the light knows them, the lens does not."""
    m = plaster('f-ceil', '#9C968A', .95); O = []
    for n, y0, y1 in (('k', 0, KY+11), ('b', BY-11, 0)):
        if n in rooms: o = mesh_obj('ceiling', [(-W2-11, y0, HT+.7), (W2+11, y0, HT+.7), (W2+11, y1, HT+.7), (-W2-11, y1, HT+.7)], [(0, 1, 2, 3)], m, False); o.visible_camera = False; O.append(o)
    return O
def dim(o, FR, fn): e = o.data.energy; bake_value(o.data, 'energy', FR, [float(e*fn(f)) for f in FR])
# ------------------------------------------------------------------ the lens straight above
def over(x, y, D, lens=LENS8, up=(-1, 0, 0), fstop=11., dx=0., dy=0.): return dict(loc=(x+dx, y+dy, ZC+D), at=(x, y, ZC), up=up, lens=lens, fstop=fstop, focus=float(D-4.5), roll=0.)
def night(FR, k=lambda f: 1., flash=lambda f: 0., gold=lambda f: 0.):
    """What comes through your window: the moon, hard, with the bars of the window in it, a little sky, and the fireworks of the others, just as hard."""
    a = area('sky', (-W2-26, -102, 175), (40, -190, 30), 150, 1, '#A6BDFF', 124); bake_value(a.data, 'energy', FR, [float(130000*k(f)) for f in FR]); a.visible_camera = False; O = [a]
    for n, d, hex_, p, fn in (('moon', (214, -108, -162), '#C3D3FF', 4.6, k), ('blue', (300, 236, -96), '#6E9BFF', 9., flash), ('gold', (330, 205, -120), '#FFC06C', 8., gold)): l = sun(n, Vector(d).normalized(), 1., hex_, .45); bake_value(l.data, 'energy', FR, [float(p*fn(f)) for f in FR]); O.append(l)
    return O
def under_door(k=1., FR=None, fn=None):
    """The line of warm light under the door. She has been there all the time. fn(f): how bright, when the door opens and it is no longer a line."""
    x0, x1 = DOOR; m = emission('f-gaplight', '#FFB45E', 7.*k); mesh_obj('line', [(x0+1.5, -2.4, .1), (x1-1.5, -2.4, .1), (x1-1.5, -2.4, 1.35), (x0+1.5, -2.4, 1.35)], [(0, 1, 2, 3)], m, False); a = area('spill', ((x0+x1)/2, -2.6, 1.1), ((x0+x1)/2, -60, -1.), x1-x0-4, 60000*k, '#FFC07A', 1.0); a.visible_camera = False
    if fn: e = next(q for q in m.node_tree.nodes if q.type in ('EMISSION', 'BSDF_PRINCIPLED')).inputs; e = e['Strength'] if 'Strength' in e else e['Emission Strength']; v = float(e.default_value); bake_value(m.node_tree, e.path_from_id('default_value'), FR, [v*fn(f) for f in FR]); dim(a, FR, fn)
    return a
def outside(FR, T_, go=lambda f: 1.):
    """What is behind the window: a town far away, out of focus, and other people's fireworks over it."""
    g = np.random.default_rng(14); sk = mesh_obj('sky', [(-900, -40, 90), (-900, 660, 90), (-900, 660, 900), (-900, -40, 900)], [(0, 1, 2, 3)], glow('f-sky', '#0C1C4A', FR, lambda f: .55*go(f)), False); sk.visible_shadow = False                                                     # the moon and the fireworks stand behind it
    cols = ('#FFC46E', '#FFDFA8', '#7FA8FF', '#FFFFFF')
    for c in range(4): P = [(*ball_part((-820+g.uniform(-30, 30), g.uniform(-560, 420), g.uniform(-40, 60)), g.uniform(.8, 2.2), (1, 1, 1), 5, 8), 0) for _ in range(46)]; merged('town', P, [glow('f-town%d' % c, cols[c], FR, lambda f: 14.*go(f))], True)
    for i, (t0, y, z, h) in enumerate(((24, 235, 235, '#4F86FF'), (28, 330, 260, '#FFC06A'), (33, 170, 285, '#CFE0FF'), (39, 270, 215, '#FFB04E'), (44, 220, 270, '#4F86FF'))):
        v = g.normal(size=(90, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; m = glow('f-fw%d' % i, h, FR, lambda f, t0=t0: 0. if T_(f) < t0 else 70*go(f)*math.exp(-(T_(f)-t0)/8.)); P = [(*ball_part(tuple(q*(1 if j % 3 else .55)), .030, (1, 1, 1), 4, 6), 0) for j, q in enumerate(v)]; o = merged('burst', P, [m], True); bake(o, FR, [Matrix.Translation((-700, y, z)) @ Matrix.Scale(max(.5, 95*(1-math.exp(-max(0, T_(f)-t0)/5.))), 4) for f in FR])
