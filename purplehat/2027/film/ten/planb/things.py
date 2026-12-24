"""The garden of "Plan B is a plan.": lawn, blue garden wall, a cloud, a long white table that can glide, blue chairs that can hop, a string of bulbs, a glasshouse, and rain. 1 unit = 1 cm.
The cloud stands behind the wall at -y; the glasshouse waits at +y."""
from ten.company.things import *
_CACHE = {}
YW, YG, ZF, HW = -560., 820., 34., 250.                      # garden wall; front of the glasshouse, its floor (two steps up), half its width
ZT, TW, TL = 75., 92., 262.                                  # top of the table, its width and length
def wall_paint(name, hex_, low): 
    m, k = fresh(name, hex_, rough=.82, spec=.2)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .02, 6, .6); f = noise(P, .5, 6, .7); st = noise(mapping(P, (.05, .05, .004)), 1., 5, .6); K_(mix_(rng(M('ADD', M('MULTIPLY', n, .5), M('MULTIPLY', st, .5)), .38, .62, 0, 1, True), low, hex_), b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', f, .7), M('MULTIPLY', n, 2.)), .35, .5), b.inputs['Normal']); return m
def lawn(x0=-460, x1=460, y0=-560, y1=800, seed=4, per=9., gone=None, h0=(3.2, 6.8)):
    """Mown grass: one patch of a metre, turned and laid many times. gone(x, y): no grass there."""
    g = np.random.default_rng(seed); S = 100.; m, k = fresh('b-grass', '#7C8A2C', rough=.55, spec=.25)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; geo = N('ShaderNodeNewGeometry'); z = N('ShaderNodeSeparateXYZ'); K_(geo.outputs['Position'], z.inputs[0]); big = noise(mapping(geo.outputs['Position'], (.012, .012, 0)), 1., 3, .5); tip = rng(z.outputs[2], 0, 6.5, 0, 1, True); rn = geo.outputs['Random Per Island'] if 'Random Per Island' in geo.outputs else big; c = mix_(rn, '#4E6E22', '#9A9A3A'); c = mix_(tip, '#1E3A1C', c); c = mix_(rng(big, .4, .62, 0, .35, True), c, '#C2AE4C'); K_(c, b.inputs['Base Color']); nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = .38; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    pats = []
    for q in range(3):
        n = int(S*S*per/10); x, y = g.uniform(-S/2, S/2, n), g.uniform(-S/2, S/2, n); h = g.uniform(*h0, n)*(1+.5*(g.random(n) < .04)); a = g.uniform(0, 6.28, n); w = g.uniform(.10, .19, n); l = g.uniform(.2, .8, n)*h; b_ = g.uniform(0, 6.28, n); qx, qy = np.cos(a)*w, np.sin(a)*w; dx, dy = np.cos(b_)*l, np.sin(b_)*l; V = np.empty((n*5, 3)); V[0::5] = np.c_[x-qx, y-qy, 0*x-.3]; V[1::5] = np.c_[x+qx, y+qy, 0*x-.3]; V[2::5] = np.c_[x+qx*.8+dx*.35, y+qy*.8+dy*.35, h*.62]; V[3::5] = np.c_[x-qx*.8+dx*.35, y-qy*.8+dy*.35, h*.62]; V[4::5] = np.c_[x+dx, y+dy, h]; i = np.arange(n)*5; pats.append(link_out(mesh_obj('patch', V, np.c_[i, i+1, i+2, i+3].tolist()+np.c_[i+3, i+2, i+4].tolist(), m, False)))
    root = empty('lawn')
    for cx in np.arange(x0+S/2, x1, S):
        for cy in np.arange(y0+S/2, y1, S):
            if gone and gone(cx, cy): continue
            o = link(bpy.data.objects.new('g', pats[int(g.integers(3))]), root); o.location = (cx, cy, 0); o.rotation_euler = (0, 0, int(g.integers(4))*math.pi/2); o.visible_shadow = False
    mesh_obj('earth', [(-1600, -1400, 0), (1600, -1400, 0), (1600, 1500, 0), (-1600, 1500, 0)], [(0, 1, 2, 3)], principled('b-earth', '#3C4A1E', rough=.95, spec=.1), False); return root
def leaf_part(g, c, r, n, s=(5., 9.)):
    """A handful of leaves in a ball round c: points and faces."""
    d = g.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = np.asarray(c)+d*(r*g.uniform(.55, 1., n)**.6)[:, None]*[1, 1, .9]; a = g.normal(0, 1, (n, 3))+d*.8; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, d+g.normal(0, .5, (n, 3))); b /= np.maximum(np.linalg.norm(b, axis=1), 1e-6)[:, None]; l = g.uniform(*s, n)[:, None]; V = np.empty((4*n, 3)); V[0::4] = p-a*l*.5; V[1::4] = p+b*l*.26; V[2::4] = p+a*l*.5; V[3::4] = p-b*l*.26; i = np.arange(n)*4; return V, np.c_[i, i+1, i+2, i+3]
def leaf_mat(name='b-leaf', a='#2F5A2C', b_='#7E9A3C'):
    m, k = fresh(name, a, rough=.45, spec=.35)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; geo = N('ShaderNodeNewGeometry'); c = mix_(geo.outputs['Random Per Island'], a, b_); K_(c, b.inputs['Base Color']); nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = .35; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def bush(blobs, seed=1, name='bush', dens=1., s=(5., 9.), mat=None):
    """blobs: [(x, y, z, r), ...]"""
    g = np.random.default_rng(seed); V, F, k = [], [], 0
    for x, y, z, r in blobs: v, f = leaf_part(g, (x, y, z), r, int(dens*r*r*.9), s); V.append(v); F += (f+k).tolist(); k += len(v)
    return mesh_obj(name, np.vstack(V), F, mat or leaf_mat(), False)
def garden_wall(wet=False):
    """The blue wall with a white coping, roses and olive in front of it, trees behind."""
    w = wall_paint('b-wall', '#1F5BEA', '#1748C6'); c = principled('b-coping', '#EFEDE6', rough=.8); rbox('wall', 2600, 26, 236, 1.2, w, loc=(0, YW, 118)); [rbox('cop', 118, 38, 9, 1.6, c, loc=(-1180+119.*i, YW, 240)) for i in range(21)]; g = np.random.default_rng(3); B = []
    for i in range(34): x = -900+i*55+g.uniform(-16, 16); B.append((x, YW+44+g.uniform(-8, 12), g.uniform(16, 34), g.uniform(26, 44)))
    B += [(sx*(330+g.uniform(-60, 90)), YW+26, z, g.uniform(26, 44)) for sx in (-1, 1) for z in np.linspace(60, 262, 11)]; bush(B, 5, 'border', .8); wh = principled('b-rose', '#FFF6EA', rough=.6, sss=.3); P = []
    for i in range(150): q = B[int(g.integers(len(B)))]; d = g.normal(0, 1, 3); d[1] = abs(d[1])+.2; d /= np.linalg.norm(d); P.append((*ball_part(np.array(q[:3])+d*q[3]*.98, g.uniform(1.8, 3.4), (1, 1, .8), 5, 7), 0))
    merged('roses', P, [wh]); bush([(sx*g.uniform(330, 900), YW-g.uniform(120, 260), g.uniform(230, 330), g.uniform(60, 105)) for sx in (-1, 1) for _ in range(6)], 8, 'trees', .16, (13., 22.))
def backdrop(y=1760., seed=6):
    """A tall clipped hedge behind the glasshouse, and trees."""
    g = np.random.default_rng(seed); n = 15000; x, z = g.uniform(-1500, 1500, n), g.uniform(0, 1, n)**.9*330; d = np.c_[x, y+g.uniform(-22, 22, n)-30, z]; a = g.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(0, 1, (n, 3))+[0, -1.5, .6]); b /= np.linalg.norm(b, axis=1)[:, None]; l = g.uniform(16, 30, n)[:, None]; V = np.empty((4*n, 3)); V[0::4], V[1::4], V[2::4], V[3::4] = d-a*l*.5, d+b*l*.3, d+a*l*.5, d-b*l*.3; i = np.arange(n)*4; mesh_obj('hedge', V, np.c_[i, i+1, i+2, i+3].tolist(), leaf_mat('b-hedge', '#27502A', '#5F8434'), False); mesh_obj('hback', [(-1500, y, -5), (1500, y, -5), (1500, y, 320), (-1500, y, 320)], [(0, 1, 2, 3)], principled('b-hback', '#1C3A20', rough=.9), False); bush([(sx*g.uniform(280, 1300), y+g.uniform(150, 300), g.uniform(330, 470), g.uniform(110, 190)) for sx in (-1, 1) for _ in range(7)], 9, 'trees2', .06, (24., 40.))
def sides(y0=-560, y1=800, seed=16):
    """Clipped hedges left and right: the garden is closed."""
    g = np.random.default_rng(seed); n = 9000
    for sx in (-1, 1):
        y, z = g.uniform(y0, y1, n), g.uniform(0, 1, n)**.9*214; d = np.c_[sx*(440+g.uniform(-14, 14, n)), y, z]; top = g.random(n) < .16; d[top, 2] = 214+g.uniform(-6, 6, top.sum()); d[top, 0] = sx*g.uniform(440, 520, top.sum()); a = g.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(0, 1, (n, 3))+[-1.5*sx, 0, .6]); b /= np.linalg.norm(b, axis=1)[:, None]; l = g.uniform(9, 17, n)[:, None]; V = np.empty((4*n, 3)); V[0::4], V[1::4], V[2::4], V[3::4] = d-a*l*.5, d+b*l*.32, d+a*l*.5, d-b*l*.32; i = np.arange(n)*4; mesh_obj('side', V, np.c_[i, i+1, i+2, i+3].tolist(), leaf_mat('b-hedge', '#27502A', '#5F8434'), False).visible_shadow = False; rbox('sback', 70, y1-y0, 208, 4, principled('b-hback', '#1C3A20', rough=.9), loc=(sx*480, (y0+y1)/2, 104)).visible_shadow = False          # they would swallow the low sun
def cloud_plate(FR, move, name='cloud', W=1900., path=None):
    """The cloud, taken once as a picture (cloud.png, see cloud.py), stands behind the wall. move(f) -> (x, y, z, scale)."""
    p = path or os.path.join(os.path.dirname(__file__), 'cloud.png'); im = bpy.data.images.load(p); m = bpy.data.materials.new('b-cloud'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; t = N('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'; e, tr, mx, o_ = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); tn = N('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.inputs['Factor'].default_value = 1.; K_(t.outputs[0], tn.inputs[6]); tn.inputs[7].default_value = (.50, .62, .98, 1); K_(tn.outputs[2], e.inputs[0]); e.inputs[1].default_value = .85; K_(t.outputs[1], mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o_.inputs[0]); h = W*im.size[1]/im.size[0]; o = mesh_obj(name, [(-W/2, 0, 0), (W/2, 0, 0), (W/2, 0, h), (-W/2, 0, h)], [(0, 1, 2, 3)], m, False); uvs(o, np.array([(1, 0), (0, 0), (0, 1), (1, 1)], float)); o.visible_shadow = o.visible_diffuse = False; bake(o, FR, [Matrix.Translation(move(f)[:3]) @ Matrix.Scale(move(f)[3], 4) for f in FR]); return o
# ------------------------------------------------------------------ table and what stands on it
def wineglass(water=8.6):
    """A stemmed glass, 19 high, water in it. Origin at its foot."""
    key = 'wg'
    try:
        if key in _CACHE: _CACHE[key][0].name; return _CACHE[key]
    except ReferenceError: pass
    gm = principled('b-glass', '#FFFFFF', rough=0., trans=1., ior=1.5, spec=.5); wm = principled('b-water', '#EAF3FF', rough=0., trans=1., ior=1.33, spec=.5); O = [(0, 0), (3.4, .02), (3.5, .16), (3.2, .30), (1.2, .62), (.48, 1.4), (.40, 3.), (.42, 6.4), (.75, 7.4), (2.1, 8.6), (3.45, 10.6), (3.95, 13.), (3.85, 16.), (3.45, 19.)]; I = [(3.33, 19.06), (3.22, 19.), (3.62, 16.), (3.72, 13.), (3.22, 10.75), (1.9, 8.95), (.6, 8.2), (0, 8.1)]
    q = bez(*[(a, b, 0) for a, b in O[2:]], n=7)[:, :2]; prof = O[:2]+[tuple(p) for p in q]+I[:2]+[tuple(p) for p in bez(*[(a, b, 0) for a, b in I[1:]], n=6)[1:, :2]]; prof = [(max(0, a), b) for a, b in prof]; g = link_out(lathe('wg', prof, gm, 72)); zz = 13.6; W = [(0, 8.16), (.6, 8.26), (1.86, 9.0), (3.18, 10.78), (3.67, 13.), (3.68, zz+.06), (3.55, zz), (0, zz)]; w = link_out(lathe('ww', W, wm, 72)); _CACHE[key] = (g, w); return g, w
def glass_at(loc, parent=None):
    r = empty('glass', loc, parent)
    for me in wineglass(): o = put(me, parent=r); o.visible_shadow = False
    return r
def flame_mat():
    m = bpy.data.materials.get('b-flame')
    if m: return m
    m = bpy.data.materials.new('b-flame'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; s = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], s.inputs[0]); r = N('ShaderNodeValToRGB'); mr = N('ShaderNodeMapRange'); mr.inputs[2].default_value = 4.; K_(s.outputs[2], mr.inputs[0]); K_(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (.25, .4, 1., 1); e[1].color = (1, .52, .16, 1); q = e.new(.16); q.color = (1, .62, .22, 1); q = e.new(.45); q.color = (1, .80, .45, 1); em = N('ShaderNodeEmission'); K_(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 16.; o = N('ShaderNodeOutputMaterial'); K_(em.outputs[0], o.inputs[0]); return m
def candle_(loc, parent=None, h=13., k=0):
    """A white pillar candle on a small brass dish. Returns root and the flame (its foot is the wick)."""
    r = empty('candle', loc, parent); wx = principled('b-wax', '#FBF3E2', rough=.45, sss=1., sss_radius=(1.6, 1., .5), spec=.4); nodes(wx).inputs['Subsurface Scale'].default_value = .9; br = brass('b-brass', '#E9B45C', .16); lathe('dish', [(0, 0), (4.4, 0), (5.4, .5), (5.5, .9), (5.2, .95), (4.3, .5), (0, .5)], br, 72, r); n = 60; V = lathe('wax', [(0, .5), (2.7, .5), (2.75, 1.), (2.7, h-.5), (2.45, h), (2.1, h-.12), (1.4, h-.55), (0, h-.65)], wx, n, r); tube('wick', [(0, 0, h-.7), (.03, 0, h), (.12, 0, h+.5)], .08, principled('b-wick', '#1A1310', rough=.9), 10, 3, r); f = empty('fl', (.1, 0, h+.25), r); o = lathe('flame', [(0, 0), (.28, .1), (.46, .55), (.50, 1.05), (.40, 1.8), (.22, 2.8), (.08, 3.6), (0, 4.0)], flame_mat(), 28, f); o.visible_shadow = o.visible_diffuse = False; return r, f
def hat_(parent=None):
    """The candle's glass hat: a tall bell with a knob. Origin at its foot, 23 high."""
    g = bpy.data.materials.get('b-hatm') or hat_mat(); O = [(5.0, 0), (5.05, 14.), (4.9, 17.5), (4.1, 20.4), (2.4, 22.), (.7, 22.5), (.5, 22.9), (.95, 23.5), (1.05, 24.2), (.7, 24.9), (0, 25.1)]; I = [(4.8, 14.), (4.65, 17.3), (3.9, 20.1), (2.2, 21.6), (0, 22.)]; q = [tuple(p) for p in bez(*[(a, b, 0) for a, b in O], n=6)[:, :2]]; q = [(max(0, a), b) for a, b in q]; r = empty('hat', parent=parent); o = lathe('bell', [(4.8, 0)]+q[:], g, 72, r); o.visible_shadow = False; k_ = principled('b-knob', '#FFFFFF', rough=0., trans=1., ior=1.45); b_ = ball('knob', 1.05, k_, (0, 0, 24.0), 24, r); b_.visible_shadow = False; tube('foot', [(5.*math.cos(a), 5.*math.sin(a), .14) for a in np.linspace(0, 2*math.pi, 49)], .16, k_, 10, 1, r).visible_shadow = False; return r
def cloth_verts(n=(61, 121), tight=0.):
    """The cloth: flat on the table, hanging 34 with soft folds; tight 1: pulled up close under the edge."""
    hw, hl, D = TW/2, TL/2, 34.; u = np.linspace(-hw-D, hw+D, n[0]*2-1); v = np.linspace(-hl-D, hl+D, n[1]*2-1); U, V_ = np.meshgrid(u, v); ox, oy = np.maximum(np.abs(U)-hw, 0), np.maximum(np.abs(V_)-hl, 0); o = np.hypot(ox, oy); sx, sy = np.sign(U), np.sign(V_); c = np.where(o > 0, ox/np.maximum(o, 1e-6), 0); s = np.where(o > 0, oy/np.maximum(o, 1e-6), 0); a = np.where(ox >= oy, V_*.21, U*.23)+c*s*6; f = np.clip(o/22, 0, 1)**1.3*(1-.86*tight); out = f*(2.6+2.4*np.sin(a*1.3)+1.3*np.sin(a*2.9+1.)); drop = o*(1-.36*tight); x = np.clip(U, -hw, hw)+sx*c*(np.minimum(o, 1.)+out-1.6*tight*np.clip(o/10, 0, 1)); y = np.clip(V_, -hl, hl)+sy*s*(np.minimum(o, 1.)+out-1.6*tight*np.clip(o/10, 0, 1)); z = -np.maximum(drop-.8, 0); return np.stack([x, y, z], -1).reshape(-1, 3), n[0]*2-1
SEATS = [(sd, y) for y in (-84, 0, 84) for sd in (-1, 1)]
CANDLES = ((3., -96.), (-4., -28.), (4., 40.), (-3., 104.))
class Table:
    """The long table as one thing: T.root glides; everything on it is its child. Top at z = 0 of the root."""
    def __init__(s, tight=0., FR=None, cloth=None, hats=False, set_=True, spread=1.):
        s.root = empty('table', (0, 0, ZT)); V, m = cloth_verts(tight=tight); n = len(V)//m; Q = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)]; s.cloth = mesh_obj('cloth', V, Q, linen('b-linen', wrinkle=.5, crease=48., through=.12), True, s.root)
        if cloth and FR: shape_anim(s.cloth, FR, [cloth_verts(tight=cloth(f))[0] for f in FR])
        wd = walnut('b-leg', '#7A4A2A', '#3B1F10', axis=2, rough=.4); rbox('top', TW-3, TL-3, 3.4, .6, wd, loc=(0, 0, -2.4), parent=s.root)
        for sx in (-1, 1):
            for sy in (-1, 1): rbox('leg', 6.5, 6.5, ZT-4, .8, wd, loc=(sx*(TW/2-7), sy*(TL/2-10), -ZT/2-1.6), parent=s.root)
        s.glass, s.cut, s.candle, s.hat = [], [], [], []; pl, nap = plate_(13.5), napkin_('#1F5BEA', 9., 14.); fk, kn = silver('fork'), silver('knife')
        for i, (sd, y) in enumerate(SEATS):
            M = Matrix.Translation((sd*27, y, .15)) @ Matrix.Rotation(math.radians(90*sd), 4, 'Z'); put(pl, M, parent=s.root); put(nap, M @ Matrix.Translation((0, 0, .7)), parent=s.root); a, b = put(fk, M @ Matrix.Translation((-17.2, 0, .05)), parent=s.root), put(kn, M @ Matrix.Translation((17., 0, .05)), parent=s.root); s.cut.append((M, a, b)); s.glass.append(glass_at(tuple(M @ Vector((11.5, 18.5, 0))), s.root))
        for i, (x, y) in enumerate(CANDLES): s.candle.append(candle_((x, y, .1), s.root, (13., 15.5, 12., 14.5)[i], i))
        if hats: s.hat = [hat_(s.root) for _ in CANDLES]; [setattr(h, 'location', (*c, .7)) for h, c in zip(s.hat, CANDLES)]
        w = principled('b-white', '#FFFFFF', rough=.6); bowl = lathe('bowl', [(0, 0), (4., 0), (4.4, .4), (8., 4.4), (9.2, 7.), (8.9, 7.1), (7.6, 4.8), (4., 1.), (0, .8)], coat('b-bowl', '#1F5BEA', .2, .04), 72, s.root, (0, 6, .1)); g = np.random.default_rng(2); rl = roll_(1); [put(rl, Matrix.Translation((2.6*math.cos(a), 6+2.6*math.sin(a), 3.6+(3.4 if i == 3 else 0))) @ Matrix.Rotation(a*2, 4, 'Z') @ Matrix.Scale(.8, 4), parent=s.root) for i, a in enumerate((0, 2.1, 4.2, 1.))]
    def flames(s, FR, still=lambda f: 0.):
        """Every flame lives; still(f) 1: it holds its breath."""
        for i, (_, f) in enumerate(s.candle):
            z0 = f.location.copy(); bake(f, FR, [Matrix.Translation(z0) @ Matrix.Rotation((1-still(q))*(.11*math.sin(q*.41+i*2.1)+.06*math.sin(q*1.07+i)), 4, 'Y') @ Matrix.Rotation((1-still(q))*.08*math.sin(q*.33+i*1.3), 4, 'X') @ Matrix.Diagonal((1, 1, 1+(1-still(q))*(.13*math.sin(q*.77+i*1.7)+.05*math.sin(q*1.9+i)), 1)) for q in FR])
def chair_kids():
    """The bentwood chair, all in blue paint with a white cushion edge: its meshes with their places (origin on the ground, sitting direction +y)."""
    if 'ch' in _CACHE:
        try: _CACHE['ch'][0][0].name; return _CACHE['ch']
        except ReferenceError: pass
    r = chair((0, 0, 0), 90., seat='#F2F4FA', wood=coat('b-chair', '#1C55EE', .28, .05, spec=.5)); [o.data.materials.__setitem__(0, cotton_()) for o in r.children if o.name.startswith('cushion')]; L = [(o.data, o.matrix_basis.copy()) for o in r.children]; [bpy.data.objects.remove(o) for o in list(r.children)]; bpy.data.objects.remove(r); _CACHE['ch'] = L; return L
def chair_(parent=None):
    r = empty('chair', parent=parent); [put(me, M, parent=r) for me, M in chair_kids()]; return r
def bulbs(P, n, parent=None, k=9., on=True):
    """A wire along the points P with n bulbs hanging from it."""
    P = np.asarray(P, float); th = principled('b-wire', '#141A3A', rough=.6); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at_ = lambda s: np.array([np.interp(s, u, P[:, i]) for i in range(3)]); tube('wire', [tuple(p) for p in P], .28, th, 8, 2, parent); A, B = [], []
    for i in range(n): p = at_((i+.5)/n*u[-1]); A.append((*ball_part(p-[0, 0, 4.6], 2.1, (1, 1, 1.25), 10, 16), 0)); B.append((*tube_part(p, p-[0, 0, 2.7], .72, 12), 0))
    b = merged('bulbs', A, [emission('b-bulb', '#FFC56B', k)], parent=parent); b.visible_diffuse = b.visible_shadow = False; merged('caps', B, [th], parent=parent); return b
# ------------------------------------------------------------------ glasshouse
def house(FR=None, door=None, glass=True, inside=1., front_wet=False):
    """White steel and panes, two stone steps, a pair of sliding doors. door(f): how far each leaf is open, 0..1 of its 78 cm."""
    st = principled('b-steel', '#F3F4F6', rough=.38, coat=.4, coat_rough=.15); gm = bpy.data.materials.get('b-pane') or pane_mat(); Y0, Y1, E, R = YG, YG+760., ZF+262., ZF+392.; B = []; bar = lambda p, q, r=2.2: B.append((*tube_part(p, q, r, 4), 0)); DX = 84.
    xs = [-HW, -HW+83, -DX, DX, HW-83, HW]
    for y in (Y0, Y1):
        for x in xs: bar((x, y, ZF), (x, y, E+(R-E)*(1-abs(x)/HW)), 3. if abs(x) in (HW, DX) else 2.)
        for z in (ZF+3, ZF+88, ZF+218, E): bar((-HW, y, z), (-DX, y, z), 1.8); bar((DX, y, z), (HW, y, z), 1.8)
        bar((-HW, y, E), (HW, y, E), 2.8); bar((-HW, y, E), (0, y, R), 3.2); bar((0, y, R), (HW, y, E), 3.2); bar((-DX, y, ZF+218), (DX, y, ZF+218), 3.)
    for x in (-HW, HW):
        for y in np.linspace(Y0, Y1, 10): bar((x, y, ZF), (x, y, E), 2.); bar((x, y, E), (0, y, R), 1.8)
        for z in (ZF+3, ZF+88, E): bar((x, Y0, z), (x, Y1, z), 2.2)
    bar((0, Y0, R), (0, Y1, R), 3.4); [bar((sx*HW*k, Y0, R-(R-E)*k), (sx*HW*k, Y1, R-(R-E)*k), 1.6) for sx in (-1, 1) for k in (.5,)]; merged('steel', B, [st], False)
    if glass:
        G = [[(-HW, Y0, ZF), (-DX, Y0, ZF), (-DX, Y0, ZF+218), (-HW, Y0, ZF+218)], [(DX, Y0, ZF), (HW, Y0, ZF), (HW, Y0, ZF+218), (DX, Y0, ZF+218)], [(-HW, Y0, ZF+218), (HW, Y0, ZF+218), (HW, Y0, E), (0, Y0, R), (-HW, Y0, E)], [(-HW, Y0, ZF), (-HW, Y1, ZF), (-HW, Y1, E), (-HW, Y0, E)], [(HW, Y0, ZF), (HW, Y1, ZF), (HW, Y1, E), (HW, Y0, E)], [(-HW, Y0, E), (0, Y0, R), (0, Y1, R), (-HW, Y1, E)], [(HW, Y0, E), (0, Y0, R), (0, Y1, R), (HW, Y1, E)], [(-HW, Y1, ZF), (HW, Y1, ZF), (HW, Y1, E), (0, Y1, R), (-HW, Y1, E)]]
        for q in G: o = mesh_obj('pane', q, [tuple(range(len(q)))], gm, False); o.visible_shadow = False
    fl, k = fresh('b-tile', '#E9E4D8', rough=.42, spec=.4)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); c = M('FLOORED_MODULO', M('ADD', M('FLOOR', M('DIVIDE', sp.outputs[0], 40.)), M('FLOOR', M('DIVIDE', sp.outputs[1], 40.))), 2.); K_(mix_(c, '#EDE8DC', '#1F55D8'), b.inputs['Base Color']); K_(rng(noise(P, .05, 6, .6), .35, .65, .26, .5), b.inputs['Roughness'])
    s1 = principled('b-stone', '#D9D3C6', rough=.7); rbox('plinth', 2*HW+24, Y1-Y0+24, ZF, 1.5, s1, loc=(0, (Y0+Y1)/2, ZF/2-.6)); mesh_obj('tiles', [(-HW, Y0-6, ZF+.05), (HW, Y0-6, ZF+.05), (HW, Y1, ZF+.05), (-HW, Y1, ZF+.05)], [(0, 1, 2, 3)], fl, False); rbox('step', 260, 44, ZF/2, 1.2, stone(), loc=(0, Y0-34, ZF/4))
    leaf = []
    for sx in (-1, 1):
        r = empty('leaf', (0, Y0-5, ZF)); w = DX; L = [(*tube_part((sx*2, 0, 3), (sx*2, 0, 216), 2., 4), 0), (*tube_part((sx*w, 0, 3), (sx*w, 0, 216), 2., 4), 0)]+[(*tube_part((sx*2, 0, z), (sx*w, 0, z), 1.8, 4), 0) for z in (3, 88, 216)]; merged('lf', L, [st], False, r); o = mesh_obj('pane', [(sx*2, 0, 3), (sx*w, 0, 3), (sx*w, 0, 216), (sx*2, 0, 216)], [(0, 1, 2, 3)], gm, False, r); o.visible_shadow = False; tube('grip', [(sx*8, -3.4, 92), (sx*8, -3.4, 124)], 1., brass('b-brass', '#E9B45C', .16), 14, 4, r); leaf.append(r)
        if FR: bake(r, FR, [Matrix.Translation((sx*(door(f) if door else 1.)*80, Y0-5-.0, ZF)) for f in FR])
    if inside:
        W = [(0+0*u, u, R-26-18*math.sin(math.pi*((u-Y0)/760*3 % 1))) for u in np.linspace(Y0+20, Y1-20, 80)]; bulbs(W, 18, k=10.)
        [setattr(area('warm%d' % i, (0, y, R-60), (0, y, ZF), 130, 6.5e5*inside, '#FFBE74'), 'visible_glossy', False) for i, y in enumerate((Y0+150, Y0+400, Y0+640))]
        g = np.random.default_rng(9); pot = coat('b-pot', '#1F5BEA', .35, .06)
        for i, (x, y) in enumerate(((-HW+40, Y0+60), (HW-40, Y0+70), (-HW+42, Y0+330), (HW-42, Y0+350), (-HW+40, Y0+600), (HW-40, Y0+610))): lathe('pot', [(0, 0), (15, 0), (21, 34), (22.5, 35), (22.5, 38), (20, 38), (19, 34), (0, 34)], pot, 48, None, (x, y, ZF)); tube('stem', [(x, y, ZF+30), (x+2, y, ZF+70), (x-1, y+1, ZF+112)], 1.7, principled('b-bark', '#5A4028', rough=.9), 10, 3); bush([(x, y, ZF+140, 34), (x+12, y-8, ZF+122, 22), (x-13, y+6, ZF+126, 22)], 20+i, 'tree', 1.5, (4.5, 7.5))
    return leaf
def stone(wet=0.): return principled('b-step', '#CFC8BA', rough=.6)
def hat_mat():
    """Thin blown glass: clear in front, a bright line where it turns away."""
    m = bpy.data.materials.new('b-hatm'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; t, g, l, p, mx, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeLayerWeight'), N('ShaderNodeMath'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (.96, .98, 1, 1); g.inputs[0].default_value = (1, 1, 1, 1); g.inputs['Roughness'].default_value = .02; l.inputs[0].default_value = .5; p.operation = 'MULTIPLY_ADD'; q = N('ShaderNodeMath'); q.operation = 'POWER'; K_(l.outputs['Facing'], q.inputs[0]); q.inputs[1].default_value = 2.1; K_(q.outputs[0], p.inputs[0]); p.inputs[1].default_value = .92; p.inputs[2].default_value = .06; K_(p.outputs[0], mx.inputs[0]); K_(t.outputs[0], mx.inputs[1]); K_(g.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); return m
def pane_mat(name='b-pane'):
    """A thin pane: nearly clear, mirrors the sky where the eye grazes it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; t, g, f, mx, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeFresnel'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (.93, .97, 1, 1); g.inputs['Roughness'].default_value = .01; f.inputs[0].default_value = 1.5; K_(f.outputs[0], mx.inputs[0]); K_(t.outputs[0], mx.inputs[1]); K_(g.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); return m
def light(k=1., el=17., az=35.):
    """The evening: golden sun from the front right (seen from the wall towards the house), blue sky. k 0: the cloud has come."""
    s = daylight(az=az, el=el, power=8.6*k, hex_='#FFD295', sky_hex='#5E93FF', sky=.5, angle=.7); evening(k=.62+.12*k); return s
def cotton_():
    """White outdoor cloth for the cushions."""
    m, k = fresh('b-cushion', '#F4F5F8', rough=.8, spec=.2, sheen=.3, sheen_tint='#FFFFFF')
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); K_(bump(M('ADD', M('MULTIPLY', M('SINE', M('MULTIPLY', sp.outputs[0], 34.)), M('SINE', M('MULTIPLY', sp.outputs[1], 34.))), M('MULTIPLY', noise(P, .3, 4, .6), 5.)), .35, .05), b.inputs['Normal'])
    return m
# ------------------------------------------------------------------ the move, in frames of the film
GO, IN = 226, 362; YEND = 1180.; HOP = 7                                                     # the table lifts and leaves; it stands inside; frames to a hop
_v = np.array([0. if f < GO+4 else (.16*smooth(ramp(f, GO+4, GO+16))+.84*smooth(ramp(f, GO+16, GO+84)))*(1-.93*smooth(ramp(f, IN-22, IN))) for f in range(0, 700)]); _y = np.cumsum(_v); _y = _y/_y[IN]*YEND; _y[IN:] = YEND
def ty(f): return float(np.interp(f, range(700), _y))
def tz(f): y = ty(f); return 3.2*back(ramp(f, GO, GO+6), 2.2)*(1-smooth(ramp(f, IN-6, IN)))+(ZF+.05)*smooth(ramp(y, 560, 730))+.35*math.sin(f*.23)*ramp(f, GO+4, GO+12)*(1-ramp(f, IN-8, IN))
def tilt(f): d = ramp(ty(f), 540, 600)*(1-ramp(ty(f), 690, 750)); return .035*smooth(d)          # up the steps, nose first
def table_m(f): return Matrix.Translation((0, ty(f), ZT+tz(f))) @ Matrix.Rotation(tilt(f), 4, 'X')
def hopz(f, k=0, h=7.5): u = ((f-GO-k)/HOP) % 1.; return h*4*u*(1-u)
def ground(y): return ZF*smooth(ramp(y, 742, 806))
def follow(k):
    """Chair k (0 first) behind the table: hops in step with the others, lands on the beat."""
    def fn(f):
        n = (f-GO)/HOP; i = math.floor(n); u = n-i; e = smooth(ramp(u, .12, .92)); yt = lambda j: ty(GO+j*HOP)-196-68*k; y = mix(yt(i), yt(i+1), e); x = 40*math.sin((ty(f)-y)*.0125+.4)*ramp(f, GO+20, GO+50)*(1-smooth(ramp(y, 380, 600))); return Matrix.Translation((x, y, ground(y)+hopz(f)*(1 if ty(f) > 1 else 0))) @ Matrix.Rotation(-.10*math.sin(2*math.pi*u), 4, 'X')
    return fn
def dragon(FR, n=16, L=430., lead=150.):
    """The string of bulbs flies along above the chairs, like a tail of the table."""
    th = principled('b-wire', '#141A3A', rough=.6); em = emission('b-bulbd', '#FFC56B', 9.); sg = 8; a = 2*math.pi*np.arange(sg)/sg; S = np.linspace(0, L, 90); P0 = lambda f, s: np.stack([46*np.sin(s*.013+f*.05)*np.clip(s/120, 0, 1)-16, ty(f)-lead-s, 128+tz(f)+38*np.clip(s/140, 0, 1)+16*np.sin(s*.021-f*.11)], -1)
    def wire(f): P = P0(f, S); return np.concatenate([P+[0, 0, 0]+np.stack([np.cos(b)*.3+0*S, 0*S, np.sin(b)*.3+0*S], -1) for b in a])
    m = len(S); F = [(j*m+i, j*m+i+1, ((j+1) % sg)*m+i+1, ((j+1) % sg)*m+i) for j in range(sg) for i in range(m-1)]; o = mesh_obj('wire', wire(FR[0]), F, th, True); shape_anim(o, FR, [wire(f) for f in FR]); B = np.linspace(14, L-8, n); v, fc = ball_part((0, 0, -4.8), 2.2, (1, 1, 1.25), 9, 14); c, fk = tube_part((0, 0, 0), (0, 0, -2.8), .75, 10); bv = lambda f, q: (P0(f, B)[:, None]+q[None]).reshape(-1, 3)
    for q, fq, mt in ((v, fc, em), (c, fk, th)): F = [tuple(int(i)+k*len(q) for i in t) for k in range(n) for t in fq]; o = mesh_obj('bulbs', bv(FR[0], q), F, mt, True); shape_anim(o, FR, [bv(f, q) for f in FR]); o.visible_shadow = o.visible_diffuse = False
# ------------------------------------------------------------------ water
def rain(FR, on, box=(-420, 420, -300, 900), H=620., n=5200, seed=3, L=17., w=.10, k=1., speed=39., name='rain'):
    """Streaks that fall. on(f): 0..1 how much of it is there (the first drops come alone)."""
    g = np.random.default_rng(seed); x, y, z = g.uniform(box[0], box[1], n), g.uniform(box[2], box[3], n), g.uniform(0, H, n); l = L*g.uniform(.7, 1.3, n); ww = w*g.uniform(.6, 1.4, n); m = bpy.data.materials.new('b-rain'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; e, t, mx, o_ = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin('#BFD6FF'), 1); e.inputs[1].default_value = .95*k; mx.inputs[0].default_value = .36; K_(t.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o_.inputs[0]); V0 = np.empty((n*6, 3)); a = g.uniform(0, 3.14, n)
    for j, (b, zz) in enumerate(((0, 0), (2.1, 0), (4.2, 0), (0, 1), (2.1, 1), (4.2, 1))): V0[j::6] = np.stack([x+ww*np.cos(a+b), y+ww*np.sin(a+b), zz*l], 1)
    i = np.arange(n)*6; F = np.concatenate([np.c_[i, i+1, i+4, i+3], np.c_[i+1, i+2, i+5, i+4], np.c_[i+2, i, i+3, i+5]]).tolist(); late = g.random(n)
    def S(f): V = V0.copy(); zz = (z-speed*f) % H; zz = np.where(late < on(f), zz, -900.); V[:, 2] += np.repeat(zz, 6); return V
    o = mesh_obj(name, S(FR[0]), F, m, False); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o.cycles.use_motion_blur = False; return o, S
def set_verts(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def splashes(P, on, seed=5, life=6., size=1., name='splash'):
    """Small crowns where drops hit: at the points P (n, 3), each again and again. Returns object and its shape at a frame."""
    g = np.random.default_rng(seed); n = len(P); per = g.uniform(6.5, 15., n); ph = g.uniform(0, 1, n); q = 7; a = g.uniform(0, 6.28, (n, q)); v = g.uniform(.5, 1.25, (n, q)); up = g.uniform(1.1, 2.3, (n, q)); r = g.uniform(.10, .26, (n, q))*size; T = np.array([(1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1)])/1.5; m = principled('b-drops', '#E9F1FF', rough=.08, spec=.8, emit=.16, emit_hex='#BFD6FF'); jit = g.normal(0, 1, (n, 400, 2))
    def S(f):
        c = f/per+ph; k = np.floor(c).astype(int); t = (c-k)*per; al = (t < life) & (on(f) > .5); J = jit[np.arange(n), k % 400]*7.*size; tt = t[:, None]; x = P[:, 0:1]+J[:, :1]+np.cos(a)*v*tt*.75*size; y = P[:, 1:2]+J[:, 1:]+np.sin(a)*v*tt*.75*size; z = P[:, 2:3]+np.maximum(up*tt-.36*tt*tt, -.5)*size; C = np.stack([x, y, z], -1); C[~al] = [0, 0, -900.]; return (C[:, :, None]+T[None, None]*(r*(1-.10*tt))[..., None, None]).reshape(-1, 3)
    i = np.arange(n*q)*4; F = np.concatenate([np.c_[i, i+1, i+2], np.c_[i, i+3, i+1], np.c_[i, i+2, i+3], np.c_[i+1, i+3, i+2]]).tolist(); o = mesh_obj(name, S(0.), F, m, True); o.visible_shadow = o.visible_diffuse = False; o.cycles.use_motion_blur = False; return o, S
def wet_stone(FR, T, name='b-wet', a='#8F98AE', b_='#4A5470', rain_=lambda f: 1.):
    """Stone under water: dark, mirrors, puddles with rings that run out where drops fall."""
    m, k = fresh(name, a, rough=.2, spec=.6, coat=1., coat_rough=.02)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; pud = rng(noise(P, .012, 4, .55), .44, .56, 0, 1, True); n = noise(P, .12, 6, .65); sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); jx = M('ABSOLUTE', M('SUBTRACT', M('PINGPONG', sp.outputs[0], 30.), 0.)); jy = M('PINGPONG', M('ADD', sp.outputs[1], 14.), 30.); joint = M('MINIMUM', rng(jx, .3, 1.1, 0, 1, True), rng(jy, .3, 1.1, 0, 1, True)); c = mix_(rng(n, .35, .65, 0, 1, True), b_, a); c = mix_(M('MULTIPLY', pud, .6), c, '#2B3350'); K_(mix_(joint, '#20263C', c), b.inputs['Base Color']); K_(mix_(pud, '#5A5A5A', '#050505'), b.inputs['Roughness']) if 0 else K_(rng(pud, 0, 1, .34, .03), b.inputs['Roughness']); tv = N('ShaderNodeValue'); bake_value(m.node_tree, tv.outputs[0].path_from_id('default_value'), FR, [T(f)/9. for f in FR]); amp = N('ShaderNodeValue'); bake_value(m.node_tree, amp.outputs[0].path_from_id('default_value'), FR, [float(rain_(f)) for f in FR]); H = []
    for sc, off in ((.055, 0.), (.075, 3.7), (.10, 8.1)):
        v = N('ShaderNodeTexVoronoi'); v.voronoi_dimensions = '2D'; v.inputs['Scale'].default_value = sc; mp = N('ShaderNodeMapping'); mp.inputs[1].default_value = (off*31, off*17, 0); K_(P, mp.inputs[0]); K_(mp.outputs[0], v.inputs['Vector']); cs = N('ShaderNodeSeparateColor'); K_(v.outputs['Color'], cs.inputs[0]); ph = M('FRACT', M('ADD', tv.outputs[0], cs.outputs[0])); d = M('DIVIDE', v.outputs['Distance'], sc); R = M('MULTIPLY', ph, 8.5); q = M('DIVIDE', M('SUBTRACT', d, R), .75); H.append(M('MULTIPLY', M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MULTIPLY', q, q), -1.)), M('SINE', M('MULTIPLY', q, 2.6))), M('SUBTRACT', 1., ph)))
    rings = M('MULTIPLY', M('ADD', M('ADD', H[0], H[1]), H[2]), M('MULTIPLY', amp.outputs[0], .30)); K_(bump(M('ADD', M('MULTIPLY', rings, M('ADD', .25, M('MULTIPLY', pud, .75))), M('MULTIPLY', M('MULTIPLY', M('SUBTRACT', 1., pud), M('ADD', n, M('MULTIPLY', joint, 1.2))), .14)), 1., 1.), b.inputs['Normal']); K_(b.inputs['Normal'].links[0].from_socket, b.inputs['Coat Normal']); return m
def terrace(mat=None): rbox('terrace', 760, 380, 14, 1.2, mat or principled('b-terr', '#CFC8BA', rough=.75), loc=(0, YG-202, -5.6))          # from y = 428 to the house, its top at 1.4
def pane_drops(x0, x1, z0, z1, y, n, seed, side=-1, r=(.25, .9), mat=None, name='pd'):
    """Drops that sit on a pane in the x-z plane."""
    g = np.random.default_rng(seed); P = []; q = g.uniform(0, 1, n)**2.2
    for i in range(n): rr = r[0]+(r[1]-r[0])*q[i]; P.append((*ball_part((g.uniform(x0, x1), y, g.uniform(z0, z1)), rr, (1, .42, 1.15+.5*g.random()), 5, 8), 0))
    m = mat or principled('b-pdrop', '#FFFFFF', rough=0., trans=1., ior=1.33, spec=.5); o = merged(name, P, [m]); o.visible_shadow = o.visible_diffuse = False; return o
def dusk(k=1.):
    """The cloud is overhead: deep blue, even light."""
    world('#2C55C4', '#7FA2E8', .42*k)
