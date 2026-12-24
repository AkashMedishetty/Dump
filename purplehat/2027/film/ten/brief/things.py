"""Metal type, a card of thick cotton board, the stick, the press: everything of "Five lines.". 1 unit = 1 cm.
A sort is built as it prints: face down at z = 0, readable from above, body upwards to 2.33 cm. Turned over, face up, it is a mirror image, as real type is."""
from ten.kit import *
from remember.things import shape_anim, grid, uvs
from ten.brief.edit import *
from ten.brief import card as CARD
UIP = '/opt/phe/work/ten/brief/ui/'; SZ, LEAD, HT = CARD.SIZE, CARD.LEAD, 2.33; CW, CH, CT = CARD.CW, CARD.CH, .32; DESC, FACE_ = .52, 'AnekLatin-ExpandedExtraBold'; HID = []; _Cam = Cam
def Cam(cam, fn, FR):
    """What hangs on a hidden thing is hidden too."""
    def down(o): return [x for c in o.children for x in [c]+down(c)]
    seen = set()
    for o, F, vis in HID:
        for c in down(o):
            if c.name not in seen: seen.add(c.name); bake_vis(c, F, vis)
    HID.clear(); _Cam(cam, fn, FR)
def put_(o, FR, fn):
    """fn(f) -> matrix or None (not there)."""
    M = [fn(f) for f in FR]; vis = [m is not None for m in M]; last = next((m for m in M if m is not None), Matrix()); R = []
    for m in M: last = m if m is not None else last; R.append(last)
    bake(o, FR, R, None if all(vis) else vis); all(vis) or HID.append((o, list(FR), vis)); return o
RX, RY, RZ, TR = (lambda a: Matrix.Rotation(math.radians(a), 4, 'X')), (lambda a: Matrix.Rotation(math.radians(a), 4, 'Y')), (lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')), (lambda *p: Matrix.Translation(p))

# ------------------------------------------------------------------ materials
def typemetal(name='b-type', wet=None):
    """Lead, tin and antimony: a bright worn face, hairlines, dull flanks, and years of dried ink where the face meets the shoulder. wet: the face carries fresh ink of this colour."""
    m, k = fresh(name, '#A9AEB8', metal=1., rough=.34)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; oi = N('ShaderNodeObjectInfo').outputs['Random']; off = N('ShaderNodeVectorMath'); off.operation = 'ADD'; K_(P, off.inputs[0]); cb = N('ShaderNodeCombineXYZ'); [K_(M('MULTIPLY', oi, q), cb.inputs[i]) for i, q in enumerate((31., 17., 5.))]; K_(cb.outputs[0], off.inputs[1]); Q = off.outputs[0]
    sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); z = sp.outputs[2]; big, fine, hair = noise(Q, 1.1, 6, .62), noise(Q, 9., 5, .7), noise(mapping(Q, (1., 14., 1.)), 2.4, 4, .72); top = rng(z, .012, .03, 1, 0, True); neck = M('MULTIPLY', rng(z, .02, .07, 0, 1, True), rng(M('ADD', z, M('MULTIPLY', big, .5)), .55, .95, 1, 0, True)); stain = M('MULTIPLY', neck, rng(M('ADD', M('MULTIPLY', big, .65), M('MULTIPLY', fine, .35)), .40, .58, .25, 1, True))
    c = mix_(rng(big, .35, .7, 0, 1, True), '#8E94A0', '#B9BEC8'); c = mix_(top, c, '#D9DCE2'); c = mix_(stain, c, '#120A3E'); r = M('ADD', rng(hair, .35, .7, .24, .46), M('MULTIPLY', stain, .22)); r = M('SUBTRACT', r, M('MULTIPLY', top, .07)); me = M('SUBTRACT', 1., M('MULTIPLY', stain, .92))
    if wet: w = M('MULTIPLY', top, rng(fine, .25, .34, .55, 1, True)); c = mix_(w, c, wet); r = M('SUBTRACT', r, M('MULTIPLY', w, .10)); me = M('MULTIPLY', me, M('SUBTRACT', 1., w))
    K_(c, b.inputs['Base Color']); K_(r, b.inputs['Roughness']); K_(me, b.inputs['Metallic']); K_(bump(M('ADD', M('MULTIPLY', hair, .5), M('MULTIPLY', fine, .5)), .22, .012), b.inputs['Normal']); return m
def board(k):
    """The cotton board with k lines printed: its colour, the gloss of the ink, the finest fibres."""
    m, q = fresh('b-card%d' % k, '#FBFAF6', rough=.92, spec=.12)
    if not q: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = q; uv = N('ShaderNodeTexCoord').outputs['UV']; t, i = N('ShaderNodeTexImage'), N('ShaderNodeTexImage'); t.image = bpy.data.images.load(UIP+'card%d.png' % k); i.image = bpy.data.images.load(UIP+'card%d-ink.png' % k); i.image.colorspace_settings.name = 'Non-Color'; [K_(uv, n.inputs[0]) for n in (t, i)]; t.interpolation = i.interpolation = 'Cubic'; P = N('ShaderNodeTexCoord').outputs['Object']; K_(t.outputs[0], b.inputs['Base Color'])
    K_(rng(i.outputs[0], 0, 1, .92, .56), b.inputs['Roughness']); K_(rng(i.outputs[0], 0, 1, .12, .22), b.inputs['Specular IOR Level']); f1, f2 = noise(mapping(P, (1., .22, 1.)), 16., 5, .7), noise(mapping(P, (.22, 1., 1.)), 18., 5, .7); K_(bump(M('ADD', f1, f2), .55, .012), b.inputs['Normal']); return m
def bed_iron(name='b-iron', hex_='#1C55EE'):
    """Cast iron under electric-blue enamel, rubbed bright at the edges by hands."""
    return coat(name, hex_, .30, .10, wear=.25, spec=.5)

# ------------------------------------------------------------------ type
_F = {}
def pil(sz=1000):
    from PIL import ImageFont
    return _F.setdefault(sz, ImageFont.truetype(CARD.FACE, sz))
def adv(s, size=SZ): return pil().getlength(s)/1000*size
_S = {}
def sort_mesh(ch, size=SZ, mat=None):
    """One letter as a mesh, face at z = 0, foot at HT. Origin: left end of the baseline."""
    mat = mat or typemetal(); key = (ch, round(size, 3), mat.name)
    try:
        if key in _S and _S[key].name: return _S[key]
    except ReferenceError: pass
    w = max(adv(ch, size), .32*size); k = size/SZ; y0, y1 = -DESC*k, (LEAD-DESC)*k; d = .36; V, F = [], []
    if ch != ' ':
        o = text(ch, size/TYPE_K, mat, (0, 0, 0), (0, 0, 0), FACE_, d/2-.02*k, 'LEFT', None, .02*k); o.data.align_y = 'TOP_BASELINE'; o.data.bevel_resolution = 1; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = np.array([v.co[:] for v in me.vertices]); q[:, 2] -= q[:, 2].min(); V = q.tolist(); F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o)
    # the body: a cast block with a nick across its belly and a groove between its feet
    c = .025; g = .012; prof = [(y0+g+c, .33), (y1-g-c, .33), (y1-g, .33+c), (y1-g, HT-c), (y1-g-c, HT), (mix(y0, y1, .62), HT), (mix(y0, y1, .60), HT-.12), (mix(y0, y1, .40), HT-.12), (mix(y0, y1, .38), HT), (y0+g+c, HT), (y0+g, HT-c), (y0+g, 1.75), (y0+g+.10, 1.68), (y0+g+.10, 1.52), (y0+g, 1.45), (y0+g, .33+c)]; n = len(prof); b = len(V); xs = ((g, .6), (g+c, 1.), (w-g-c, 1.), (w-g, .6)); cy, cz = (y0+y1)/2, 1.33
    for x, e in xs: s = c if e < 1 else 0; V += [(x, y+(s if y < cy else -s)*(1 if abs(y-cy) > .45*(y1-y0) else 0), z+(s if z < cz else -s)*(1 if (z < .34 or z > HT-.01) else 0)) for y, z in prof]
    for i in range(3): F += [(b+i*n+j, b+i*n+(j+1) % n, b+(i+1)*n+(j+1) % n, b+(i+1)*n+j)[::-1] for j in range(n)]
    F += [tuple(b+j for j in range(n)), tuple(b+3*n+j for j in range(n))[::-1]]; o = mesh_obj('sort', V, F, mat, False); me = o.data; bpy.data.objects.remove(o); _S[key] = me; return me
def sort(ch, size=SZ, mat=None, parent=None): return link(bpy.data.objects.new('sort', sort_mesh(ch, size, mat)), parent)
def line(s, size=SZ, mat=None, parent=None):
    """A line of set type as it prints: [(sort, x, width)], x from 0."""
    return [(sort(c, size, mat, parent), adv(s[:i], size), adv(c, size)) for i, c in enumerate(s)]
def on_card(r): """Left end of the baseline of row r on the card, whose middle is the origin."""; return CARD.X0-CW/2, CH/2-CARD.base(r)
def num_at(r): return 1.0-CW/2, CH/2-CARD.base(r)
def forme(r, mat, root):
    """Number and word of row r, lying on the card at z = 0. root: an empty at the row's place."""
    a, s = CARD.ROWS[r]; x, y = on_card(r); out = []
    for o, u, w in line(s, SZ, mat, root): o.location = (x+u, y, 0); out.append(o)
    if a: o = sort(a, .73, mat, root); o.location = (1.0-CW/2, y, 0); out.append(o)
    return out

# ------------------------------------------------------------------ the card
def card_(k, parent=None, step=None, fine=(0., 1.)):
    """The board with k lines, middle at the origin, top at z = 0. The letters are really pressed in. fine: the part of its height (0 top .. 1 foot) that is seen close; the rest is coarser."""
    z = np.load(UIP+'card%d.npz' % k)['z']; H, W = z.shape; s = step or 1; q = np.arange(0, H); keep = q[(q % 4 == 0) | ((q/H >= fine[0]) & (q/H <= fine[1]) & (q % s == 0))]; keep = np.unique(np.r_[keep, H-1]); kx = np.unique(np.r_[np.arange(0, W, s), W-1]); Z = z[np.ix_(keep, kx)].copy(); X = (kx+.5)/CARD.PX-CW/2; Y = CH/2-(keep+.5)/CARD.PX; X[0], X[-1] = -CW/2, CW/2; Y[0], Y[-1] = CH/2, -CH/2; XX, YY = np.meshgrid(X, Y); e = np.minimum(np.minimum(XX+CW/2, CW/2-XX), np.minimum(YY+CH/2, CH/2-YY)); Z -= .035*np.exp(-e/.03); h, w = XX.shape
    V = np.stack([XX, YY, Z], -1).reshape(-1, 3).astype(np.float32); G = np.arange(h*w).reshape(h, w); Q = np.stack([G[1:, :-1], G[1:, 1:], G[:-1, 1:], G[:-1, :-1]], -1).reshape(-1, 4); ring = np.r_[G[0, :], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:-1]]; b = len(V); n = len(ring); R = V[ring].copy(); R[:, 2] = -CT+.03; V = np.vstack([V, R]); j = np.arange(n); j2 = (j+1) % n; Q = np.vstack([Q, np.stack([ring[j], ring[j2], b+j2, b+j], -1)])
    me = bpy.data.meshes.new('card'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(4*len(Q)); me.loops.foreach_set('vertex_index', Q.ravel().astype(np.int32)); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, 4*len(Q), 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); u = me.uv_layers.new(name='uv'); UV = np.stack([V[:, 0]/CW+.5, V[:, 1]/CH+.5], -1).astype(np.float32); u.data.foreach_set('uv', UV[Q.ravel()].ravel()); me.materials.append(board(k)); me.update(calc_edges=True); return link(bpy.data.objects.new('card', me), parent)

# ------------------------------------------------------------------ light and ground
def light(az=150., el=30., power=6., at_=(0, 0, 0), pitch=(17., 19.), bar=1.1, leaves=22, shift=(0, 0), seed=5, spread=30, dist=110, sky=.50, hex_='#FFE2B8', bars=(2, 3)): s_ = daylight(az=az, el=el, power=power, hex_=hex_, sky_hex='#A9C6FF', sky=sky, angle=.40); room_(); gobo(s_, at_, dist, bars, pitch, bar, leaves, seed, spread, shift, 420); return s_
def room_():
    """The workshop far behind: a blue wall with the light of a window on it, out of focus."""
    m = bpy.data.materials.new('b-wall'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; t, e, o = N('ShaderNodeTexImage'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); t.image = bpy.data.images.load(UIP+'wall.png'); t.extension = 'REPEAT'; e.inputs[1].default_value = .85; K_(t.outputs[0], e.inputs[0]); K_(e.outputs[0], o.inputs[0]); R = 170.
    for a in range(4): q = mesh_obj('wall', [(-R*1.3, R, -40), (R*1.3, R, -40), (R*1.3, R, 240), (-R*1.3, R, 240)], [(0, 1, 2, 3)], m, False); q.data.uv_layers.new(name='uv').data.foreach_set('uv', [.10, 0, 1.1, 0, 1.1, 1.3, .10, 1.3]); q.rotation_euler = (0, 0, a*math.pi/2); q.visible_shadow = q.visible_diffuse = False
def table(z=-CT, mat=None): return mesh_obj('table', [(-160, -160, z), (160, -160, z), (160, 160, z), (-160, 160, z)], [(0, 1, 2, 3)], mat or enamel(), False)
def enamel():
    """The imposing stone of this shop: a slab of electric-blue enamel, scratched by a hundred years of metal."""
    m, k = fresh('b-stone', '#1C55EE', rough=.5, spec=.35, coat=.08, coat_rough=.35)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = noise(mapping(P, (1., .05, 1.)), 3., 5, .75); c = noise(mapping(P, (.06, 1., 1.)), 2.6, 5, .75); s = M('MAXIMUM', rng(a, .66, .70, 0, 1, True), rng(c, .67, .71, 0, 1, True)); h = noise(P, .25, 5, .6); K_(mix_(M('MULTIPLY', s, .35), mix_(rng(h, .35, .7, 0, 1, True), '#184BDC', '#2160F4'), '#8FB4FF'), b.inputs['Base Color']); K_(rng(h, .35, .7, .42, .62), b.inputs['Roughness']); K_(bump(M('SUBTRACT', M('MULTIPLY', h, .2), M('MULTIPLY', s, .3)), .2, .02), b.inputs['Normal']); return m
def glints(c=(0, 0, 1), k=1.):
    """What the metal mirrors: a warm strip where the sun is, a cool window, a deep blue wall."""
    x, y, z = c; area('warm', (x-26, y+20, z+15), c, 7, 9000.*k, '#FFC987', 40); area('cool', (x+16, y-20, z+24), c, 16, 5200.*k, '#EAF0FF'); a = area('blue', (x+30, y+10, z+10), c, 24, 7000.*k, '#2D6BFF'); return a
def window_(c, k=1., front=1.):
    """Two large panes of light for metal to look into: one high behind it, for all that faces up, one before it, for all that faces us."""
    x, y, z = c; area('high', (x-8, y+34, z+30), c, 34, 20000.*k, '#FFF1DC', 22); front and area('before', (x-14, y-34, z+15), c, 26, 11000.*front, '#FFF4E4', 16)
def steel(): return anodised('b-steel', '#C9CED8', rough=.24, wear=.10, scale=.5, metal=1., streak=(1, 1, 1), bump=.012)
def brs(): return brass('b-brass', '#E2AE50', .18)

# ------------------------------------------------------------------ the head that prints one line
def head_(FR, r, s, wet='#2A0D6E', up_=30., out=6):
    """The line hangs under a blue iron bar on two chrome rods; it comes down at frame s, rests three frames, goes up again."""
    root = empty('head'); forme(r, typemetal('b-wet', wet), root); 
    if r == 4: forme(5, typemetal('b-wet', wet), root)
    y = CH/2-CARD.base(r)+LEAD/2-DESC; hy = LEAD+.5
    if r == 4: y -= LEAD/2; hy += LEAD
    rbox('bar', 14.2, hy, 1.7, .22, bed_iron(), loc=(0, y, HT+.86), parent=root); rbox('plate', 13.2, hy-.3, .3, .05, brs(), loc=(0, y, HT-.02+.1), parent=root)
    for x in (-5.4, 5.4): turned_('rod', [(0, 0), (.62, 0), (.62, 40), (0, 40)], chrome(), 48, root, (x, y, HT+1.6)); turned_('nut', [(0, 0), (1.0, 0), (1.06, .08), (1.06, .55), (1.0, .62), (0, .62)], steel(), 6, root, (x, y, HT+1.7))
    for x in (-6.75, 6.75): rbox('cheek', .5, hy-.3, HT-.5, .08, steel(), loc=(x, y, HT/2+.35), parent=root)
    def z(t): return up_*(1-in2(ramp(t, s-7, s))) if t < s else -.10 if t < s+3 else -.10+up_*in2(ramp(t, s+3, s+3+out))**.9
    return root, z
def printed_(FR, A, k, s, step=1, fine=(0., 1.)):
    """The card before and after the blow at frame s of the scene."""
    a, b = card_(k-1, None, 2, fine), card_(k, None, step, fine); bake_vis(a, FR, [f-A < s for f in FR]); bake_vis(b, FR, [f-A >= s for f in FR]); return a, b
def shot_card(r, x=None, D=20., h=.60, lens=36, roll=0., dx=1.5, yoff=0., fstop=10.):
    """A pose that reads row r: from the south, h: how steep (0 flat .. 1 from above)."""
    y = CH/2-CARD.base(r)+.4+yoff; x = 0. if x is None else x; a = math.radians(90*h); return dict(loc=(x+dx, y-D*math.cos(a), D*math.sin(a)), at=(x, y, 0), roll=roll, lens=lens, fstop=fstop, focus=(x, y, 0))
def K(t, k): return (t, k['loc'], k['at'], k.get('roll', 0.), k['lens'], k['fstop'], k.get('focus', k['at']))
def out_(k, dx=9., t=0.):
    """The same pose, carried on to the side: the head of a whip pan."""
    q = dict(k); q['loc'] = tuple(np.array(k['loc'])+[dx*.5, 0, 1.]); q['at'] = tuple(np.array(k['at'])+[dx, 0, 0]); q['focus'] = tuple(np.array(k.get('focus', k['at']))+[dx, 0, 0]); return q
G0 = np.array([46., 0., 0.])                                                                # where the little machines stand, to the right of the card
def at_g(k): q = dict(k); [q.__setitem__(n, tuple(np.array(k[n])+G0)) for n in ('loc', 'at', 'focus') if n in k]; return q
def end_shot(r, lens=36, **k):
    """Whip in from the machine, the blow, reading, whip on to the next."""
    return shot_card(r, lens=lens, **k)
