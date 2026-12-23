"""The table of "Hi.": blue cloth, sun through a window, a phone with real keys, chai, spectacles, biscuits, a marigold, and everything made of paper. 1 unit = 1 cm.
Where things lie: the phone at the origin, the map in a horseshoe round it, chai at its left, the stage behind."""
from ten.kit import *
from remember.things import shape_anim, grid, uvs
from ten.hi.edit import *
UIP = '/opt/phe/work/ten/hi/ui/'; TOP = 7.73; TH = .82                                    # the prints (ui.js); upper edge of the phone, its thickness
CHAI, SPEC, BISC, GOLDF = (-9.4, 1.4), (11.4, 40.), (1., 26.6), (-15.5, 42.); XR, XL, YT, TILE = 11.4, -9.4, 31.2, 10.4
STAGE = 72.; FLIP = ('h-badge', 'h-back')

# ------------------------------------------------------------------ materials
def sheetm(name, hex_='#FBFBFA', through=.42, shade=.30, image=None, rough=.8):
    """Thick crisp paper. through: light that comes through the sheet; shade: how much sun its shadow lets pass (print lets none). image: the print, on uv."""
    if name in _M_():
        return _M_()[name]
    m = principled(name, hex_, rough=rough, spec=.12); nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; b = nodes(m); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx, lp, tp, m2 = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'), N('ShaderNodeLightPath'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader')
    tr.inputs[0].default_value = (*lin(hex_), 1); mx.inputs[0].default_value = through; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = shade; K(lp.outputs['Is Shadow Ray'], mu.inputs[0]); fac = mu.outputs[0]
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5.; n.inputs['Detail'].default_value = 4; tc = N('ShaderNodeTexCoord'); K(tc.outputs['Object'], n.inputs[0]); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .16; bp.inputs['Distance'].default_value = .03; K(n.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    if image:
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(UIP+image); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; w = N('ShaderNodeMix'); w.data_type = 'RGBA'; w.blend_type = 'MULTIPLY'; w.inputs['Factor'].default_value = 1.; w.inputs[7].default_value = (*lin(hex_), 1); ge, wb = N('ShaderNodeNewGeometry'), N('ShaderNodeMix'); wb.data_type = 'RGBA'; mb = N('ShaderNodeMath'); mb.operation = 'MULTIPLY'; mb.inputs[1].default_value = .90; bf = ge.outputs['Backfacing']
        if name in FLIP: inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.; K(bf, inv.inputs[1]); bf = inv.outputs[0]
        K(bf, mb.inputs[0]); K(mb.outputs[0], wb.inputs['Factor']); wb.inputs[7].default_value = (1, 1, 1, 1); K(t.outputs[0], wb.inputs[6]); K(wb.outputs[2], w.inputs[6]); K(w.outputs[2], b.inputs['Base Color']); K(w.outputs[2], tr.inputs[0]); bw = N('ShaderNodeSeparateColor'); K(t.outputs[0], bw.inputs[0]); m3 = N('ShaderNodeMath'); m3.operation = 'MULTIPLY'; K(bw.outputs[0], m3.inputs[0]); K(fac, m3.inputs[1]); fac = m3.outputs[0]
    K(b.outputs[0], mx.inputs[1]); K(tr.outputs[0], mx.inputs[2]); K(fac, m2.inputs[0]); K(mx.outputs[0], m2.inputs[1]); K(tp.outputs[0], m2.inputs[2]); K(m2.outputs[0], o.inputs['Surface']); _M_()[name] = m; return m
def _M_():
    from phe3d import core
    for k in [k for k, v in core._M.items() if not _ok(v)]: del core._M[k]
    return core._M
def _ok(m):
    try: m.name; return True
    except ReferenceError: return False
def white(): return sheetm('h-white')
def blue(): return sheetm('h-blue', '#1C55EE', .30, .12)
def inkm(): return principled('h-ink', '#1C55EE', rough=.6, spec=.2)
def cloth_mat():
    """Electric-blue cotton, ironed: a fine weave, and the creases of having been folded in a cupboard."""
    m, k = fresh('h-cloth', '#1C58F0', rough=.72, spec=.22, sheen=.12, sheen_tint='#7FA2FF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); x, y = sp.outputs[0], sp.outputs[1]
    w = M('MULTIPLY', M('SINE', M('MULTIPLY', x, 42.)), M('SINE', M('MULTIPLY', y, 42.))); wr = noise(P, .10, 5, .55, .6)
    def fold(v, p, o): d = M('ABSOLUTE', M('SUBTRACT', M('FLOORED_MODULO', M('ADD', v, o), p), p/2)); return M('MAXIMUM', M('SUBTRACT', 1., M('MULTIPLY', d, 1.6)), 0.)
    f = M('MAXIMUM', fold(x, 26., 6.5), fold(y, 27., 4.)); h = M('ADD', M('ADD', M('MULTIPLY', w, .010), M('MULTIPLY', f, .085)), M('MULTIPLY', wr, 1.1)); K_(bump(h, .75, 1.), b.inputs['Normal']); K_(mix_(M('MULTIPLY', f, .25), '#1C58F0', '#4C80FF'), b.inputs['Base Color']); return m

# ------------------------------------------------------------------ paper as geometry
def leaf(name, outer, holes=(), th=.07, mat=None, parent=None, rim=None):
    """A flat sheet in the x-y plane, face up at z = th/2, with cut edges th thick, open below: the sun can shine through one layer."""
    from mathutils.geometry import delaunay_2d_cdt as cdt
    L_ = [np.asarray(outer, float)]+[np.asarray(h, float) for h in holes]; V = [Vector(p) for q in L_ for p in q]; F, b = [], 0
    for q in L_: F.append(tuple(range(b, b+len(q)))); b += len(q)
    v, _, f, *_ = cdt(V, [], F, 3, 1e-5); v = np.array([p[:] for p in v]); n = len(v); A2 = lambda t: sum(v[t[i]][0]*v[t[(i+1) % 3]][1]-v[t[(i+1) % 3]][0]*v[t[i]][1] for i in range(3)); f = [tuple(t) if A2(t) > 0 else tuple(t)[::-1] for t in f]; f = [t for t in f if not any(_in(h, v[list(t)].mean(0)) for h in L_[1:])]; E = {(t[i], t[(i+1) % 3]) for t in f for i in range(3)}
    P = [(x, y, 0.) for x, y in v]+[(x, y, s*th/2) for s in (1, -1) for x, y in v]; Q = list(f)+[(i+n, j+n, j+2*n, i+2*n)[::-1] for i, j in E if (j, i) not in E]; o = mesh_obj(name, P, Q, [mat or white()], False, parent); return o
def _in(H_, p):
    a = np.asarray(H_); b = np.roll(a, -1, 0); c = (a[:, 1] > p[1]) != (b[:, 1] > p[1]); d = np.where(c, b[:, 1]-a[:, 1], 1.); return bool((c & (p[0] < (b[:, 0]-a[:, 0])*(p[1]-a[:, 1])/d+a[:, 0])).sum() % 2)
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def archp(x, w, h, y0=.0, n=14, r=None):
    """An opening with a round top, standing on y0, clockwise or not does not matter."""
    r = w/2 if r is None else r; return [(x-w/2, y0), (x+w/2, y0)]+[(x+w/2-r+r*math.cos(a), y0+h-r+r*math.sin(a)) for a in np.linspace(0, math.pi/2, n)]+[(x-w/2+r-r*math.sin(a), y0+h-r+r*math.cos(a)) for a in np.linspace(.01, math.pi/2, n)]
def hinge(x, y, z, yaw, ang): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(ang), 4, 'X')          # a sheet that reaches along its own +y, turned up round its lower edge
def mapuv(o, fn):
    u = o.data.uv_layers.new(name='uv') if not o.data.uv_layers else o.data.uv_layers[0]; co = np.array([fn(*v.co) for v in o.data.vertices]); u.data.foreach_set('uv', co[[l.vertex_index for l in o.data.loops]].ravel().astype(np.float32)); return o
def put_(o, FR, fn):
    """fn(f) -> matrix or None (not there)."""
    M = [fn(f) for f in FR]; vis = [m is not None for m in M]; last = next((m for m in M if m is not None), Matrix()); R = []
    for m in M: last = m if m is not None else last; R.append(last)
    bake(o, FR, R, None if all(vis) else vis); (all(vis) or HID.append((o, list(FR), vis))); return o
HID = []; _Cam = Cam
def Cam(cam, fn, FR):
    def down(o): return [x for c in o.children for x in [c]+down(c)]
    seen = set()
    for o, F, vis in HID:
        for c in down(o):
            if c.name not in seen: seen.add(c.name); bake_vis(c, F, vis)
    HID.clear(); _Cam(cam, fn, FR)

# ------------------------------------------------------------------ the room
def room(az=158., el=36., power=6.0, at_=(0, 14, 0), leaves=34, pitch=(27., 30.), bars=(2, 3), hex_='#FFEBCB', seed=5, sky=.62, shift=(0, 0), walls=(0, 1, 2, 3), dist=120, bar=1.7, spread=40):
    s_ = daylight(az=az, el=el, power=power, hex_=hex_, sky_hex='#C4D6FF', sky=sky, angle=.45); gobo(s_, at_, dist, bars, pitch, bar, leaves, seed, spread, shift, 420)
    if walls:
        w = shine('h-wall', 'wall.png', .85); R = 230.; next(n for n in w.node_tree.nodes if n.type == 'TEX_IMAGE').extension = 'REPEAT'
        if 0 in walls: o = mesh_obj('ceiling', [(-400, -400, 419), (400, -400, 419), (400, 400, 419), (-400, 400, 419)], [(0, 1, 2, 3)], emission('h-ceil', '#2E6BF2', .8), False); o.visible_shadow = o.visible_diffuse = False
        for a in walls: o = mesh_obj('wall', [(-R*1.5, R, -30), (R*1.5, R, -30), (R*1.5, R, 420), (-R*1.5, R, 420)], [(0, 1, 2, 3)], w, False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', [q+(-.28 if a == 0 and i % 2 == 0 else 0) for i, q in enumerate((0, 0, 1, 0, 1, 1.35, 0, 1.35))]); o.rotation_euler = (0, 0, a*math.pi/2); o.visible_shadow = o.visible_diffuse = False
    return s_
def shine(name, image, k):
    """A picture that gives its own light."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, e, o = N('ShaderNodeTexImage'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); t.image = bpy.data.images.load(UIP+image); t.extension = 'EXTEND'; e.inputs[1].default_value = k; K(t.outputs[0], e.inputs[0]); K(e.outputs[0], o.inputs[0]); return m
def sky_(d, r=520., w=900.):
    """The sky round the sun, for a lens that looks up into it. d: towards the sun."""
    d = Vector(d).normalized(); o = mesh_obj('heaven', [(-w, -w*1.225, 0), (w, -w*1.225, 0), (w, w*.775, 0), (-w, w*.775, 0)], [(0, 1, 2, 3)], shine('h-sky', 'sky.png', 1.15), False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); z = -d; x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x); o.matrix_world = Matrix.Translation(d*r) @ Matrix((x, y, z)).transposed().to_4x4(); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def cloth(FR=None, height=None):
    """The table. height(f, X, Y): the cloth lifts itself."""
    m = cloth_mat()
    if height is None: return mesh_obj('table', [(-140, -90, 0), (140, -90, 0), (140, 150, 0), (-140, 150, 0)], [(0, 1, 2, 3)], m, False)
    x = np.r_[-140, np.linspace(-34, 34, 60), 140]; y = np.r_[-90, np.linspace(0, 100, 170), 150]; Y, X = np.meshgrid(y, x); S = [np.stack([X, Y, height(f, X, Y)], -1).reshape(-1, 3) for f in FR]; o = mesh_obj('table', S[0], grid(len(x), len(y)), m); shape_anim(o, FR, S); return o
def tumbler():
    """Thin clear glass that lets the sun in: ribs show as bright lines."""
    m = glass_('h-tumbler'); nt = m.node_tree; next(n for n in nt.nodes if n.type == 'BSDF_TRANSPARENT').inputs[0].default_value = (.90, .95, .97, 1); return m
def chai_(FR, ring=None, lift=None, level=0., steam=True, flag=None):
    """Chai with steam. ring(f): how strongly the tea rings (0..1) and since when; lift(f): height; flag(f): 0..1, a paper flag stands up at the rim."""
    root = chai((0, 0, 0)); root.location = (*CHAI, 0); g_ = next(o for o in root.children if o.name.startswith('glass')); g_.data.materials[0] = tumbler(); te = next(o for o in root.children if o.name.startswith('tea')); te.data.materials[0] = principled('h-tea', '#93502A', rough=.2, sss=.3, sss_radius=(1., .45, .2), spec=.5, emit=.07, emit_hex='#C8651E')
    if lift: put_(root, FR, lambda f: Matrix.Translation((*CHAI, 0)) @ lift(f))
    if ring:
        n, m = 40, 72; r = np.linspace(0, 2.80, n); a = np.linspace(0, 2*math.pi, m, endpoint=False); R, A_ = np.meshgrid(r, a, indexing='ij'); q = [((i)*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n-1) for j in range(m)]
        S = [np.stack([R*np.cos(A_), R*np.sin(A_), 6.80+ring(f, R)], -1).reshape(-1, 3) for f in FR]; o = mesh_obj('ripple', S[0], q, principled('h-tea', '#C8742C'), True, root); shape_anim(o, FR, S)
    if steam: steam_(FR, root)
    if flag:
        st = tube('stick', [(0, 0, 0), (0, 0, 12.2)], .10, principled('h-stick', '#F2D9A8', rough=.6), 10, 3); fl = leaf('flag', [(0, 0), (5.6, 0), (4.7, 1.35), (5.6, 2.7), (0, 2.7)], (), .05, blue(), st); fl.rotation_euler = (math.pi/2, 0, 0); fl.location = (0, 0, 9.4)
        for sg in (1,): t = text('Hall B', 1.35/TYPE_K, principled('h-wink', '#FFFFFF', rough=.6, spec=.2), (2.45, 1.32, .03), (0, 0, 0), 'AnekLatin-ExpandedExtraBold', 0., 'CENTER', fl)
        t2 = text('Hall B', 1.35/TYPE_K, principled('h-wink', '#FFFFFF', rough=.6, spec=.2), (2.45, 1.32, -.03), (0, math.pi, 0), 'AnekLatin-ExpandedExtraBold', 0., 'CENTER', fl)
        put_(st, FR, lambda f: (Matrix.Translation((*CHAI, 0)) @ (lift(f) if lift else Matrix()) @ flag(f)) if flag(f) is not None else None)
    return root
def steam_(FR, root):
    """Three thin veils of steam that turn slowly to the lens and climb."""
    m = bpy.data.materials.new('h-steam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc, mp, no, sep, o = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeOutputMaterial'); K(tc.outputs['UV'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1.2, .75, 1.); no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 4; no.inputs['Distortion'].default_value = .7; K(mp.outputs[0], no.inputs[0]); K(tc.outputs['UV'], sep.inputs[0])
    def M(op, a, b=None): e = N('ShaderNodeMath'); e.operation = op; [K(v, e.inputs[i]) if hasattr(v, 'links') else setattr(e.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return e.outputs[0]
    u, v = sep.outputs[0], sep.outputs[1]; edge = M('MULTIPLY', M('MULTIPLY', u, M('SUBTRACT', 1., u)), 4.); fade = M('MULTIPLY', M('MULTIPLY', v, M('POWER', M('SUBTRACT', 1., v), 1.4)), 5.2); d = M('MULTIPLY', M('MAXIMUM', M('MULTIPLY', M('SUBTRACT', no.outputs[0], .40), 2.0), 0.), M('MULTIPLY', M('POWER', edge, 1.5), fade)); cl = M('MINIMUM', M('MULTIPLY', d, .42), .45)
    e, t, x = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); e.inputs[0].default_value = (1, .98, .94, 1); e.inputs[1].default_value = .95; K(cl, x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); bake_value(nt, mp.inputs['Location'].path_from_id('default_value'), FR, [-.022*f for f in FR], 1)
    for a in (20, 95, 155):
        a = math.radians(a); q = mesh_obj('steam', [(-2.5*math.cos(a), -2.5*math.sin(a), 6.9), (2.5*math.cos(a), 2.5*math.sin(a), 6.9), (3.1*math.cos(a), 3.1*math.sin(a), 19), (-3.1*math.cos(a), -3.1*math.sin(a), 19)], [(0, 1, 2, 3)], m, False, root); l = q.data.uv_layers.new(name='uv'); l.data.foreach_set('uv', [a/3, 0, 1, 0, 1, 1, 0, 1] if False else [0, 0, 1, 0, 1, 1, 0, 1]); q.visible_shadow = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False
def spectacles(loc=(*SPEC, 0), rot=8., F=None):
    """Folded reading glasses with gold rims, lying on their arms."""
    root = empty('spectacles', loc); root.rotation_euler = (0, 0, math.radians(rot)); g = brass('h-gold', '#F0B848', .14); gl = lens_(); tilt = empty('front', (0, 0, .35), root); tilt.rotation_euler = (math.radians(78), 0, 0)
    for s in (-1, 1):
        P = [(s*3.35+2.75*np.sign(math.cos(a))*abs(math.cos(a))**.86, 2.3+2.25*np.sign(math.sin(a))*abs(math.sin(a))**.92, 0) for a in np.linspace(0, 2*math.pi, 64)]; tube('rim', P, .15, g, 14, 2, tilt); mesh_obj('lens', P[:-1], [tuple(range(63))], gl, False, tilt); x = s*6.15; tube('hinge', [(x-.1*s, 3.3, 0), (x+.25*s, 3.35, -.1), (x+.3*s, 3.3, -.5)], .16, g, 12, 4, tilt)
        L_ = [(x+.25*s, 3.3, -.45), (x-1.5*s, 3.25-.1*s, -.75-.2*(s > 0)), (x-9.*s, 2.9-.3*s, -.85-.25*(s > 0)), (x-11.2*s, 2.0-.2*s, -.85-.2*(s > 0)), (x-12.2*s, .6, -.8-.2*(s > 0))]; tube('arm', bez(*L_, n=12), .13, g, 12, 4, tilt)
        for q in (0,): tube('pad', [(s*.75, 1.5, -.25), (s*.62, 2.1, -.3)], .17, principled('h-pad', '#FFFFFF', rough=.2, spec=.5, alpha=1.), 10, 4, tilt)
    tube('bridge', bez((-.75, 2.9, 0), (0, 3.35, .05), (.75, 2.9, 0), n=10), .14, g, 12, 3, tilt); return root
def glass_(name='i-glass'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, g, x, f, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (.80, .90, 1., 1); g.inputs['Roughness'].default_value = .03; ge, io = N('ShaderNodeNewGeometry'), N('ShaderNodeMix'); K(ge.outputs['Backfacing'], io.inputs[0]); io.inputs[2].default_value = 1.45; io.inputs[3].default_value = 1/1.45; K(io.outputs[0], f.inputs[0]); K(f.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def lens_():
    m = glass_('h-lens'); next(n for n in m.node_tree.nodes if n.type == 'BSDF_TRANSPARENT').inputs[0].default_value = (.93, .96, 1., 1); return m
def biscuits(n=3):
    """Glucose biscuits, a little pile: a rim of notches, holes pricked in, crumbs."""
    m, k = fresh('h-biscuit', '#D99A4E', rough=.75, spec=.2)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a, c = noise(P, 1.1, 5, .6), noise(P, 7., 5, .7); K_(mix_(rng(a, .35, .68, 0, 1, True), '#C67F36', '#EDB76C'), b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', c, .7), M('MULTIPLY', a, .4)), .5, .06), b.inputs['Normal'])
    seg, R, H_ = 192, 3.3, .82; root = empty('biscuits', (*BISC, 0)); rs = [0, .5, 1., 1.5, 2., 2.45, 2.6, 2.75, 3.0, 3.2, 3.3]; hs = [.72, .72, .72, .72, .72, .72, .74, .82, .82, .74, .55]; V, F = [], []; dots = [(0, 0)]+[(1.05*math.cos(a), 1.05*math.sin(a)) for a in np.arange(6)*math.pi/3]+[(2.0*math.cos(a), 2.0*math.sin(a)) for a in np.arange(12)*math.pi/6]
    prof = [(r, z) for r, z in zip(rs, hs)]+[(3.3, .2), (3.2, .04), (3.0, 0), (0, 0)]
    for r, z in prof:
        for j in range(seg): a = 2*math.pi*j/seg; q = r*(1-.028*(r > 2.9)*(.5+.5*math.cos(28*a))); V.append((q*math.cos(a), q*math.sin(a), z))
    F = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j)[::-1] for i in range(len(prof)-1) for j in range(seg)]; dk = principled('h-prick', '#8A5220', rough=.9)
    for i in range(n):
        o = mesh_obj('biscuit', V, F, m, True, root); o.location = ((0, .25, -.2)[i % 3], (0, -.2, .15)[i % 3], i*.83); o.rotation_euler = (0, 0, i*1.3)
        if i == n-1: merged('pricks', [(*ball_part((x, y, .715), .095, (1, 1, .35), 5, 8), 0) for x, y in dots], [dk], True, o)
    return root
def marigold(loc=(*GOLDF, 0), s=1.):
    """One marigold head: a dome of frilled petals."""
    root = empty('marigold', loc); g = np.random.default_rng(4); V, F, MI = [], [], []; ms = [sheetm('h-mari%d' % i, h, .35, .0, None, .6) for i, h in enumerate(('#FF9C10', '#FFB528', '#F98A0A'))]; nu, nv = 5, 9; N_ = 210
    for q in range(N_):
        u0 = (q+.5)/N_; el = math.radians(88-92*u0**.62); a = q*2.39996; R = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-el, 3, 'Y'); b = len(V); w = .46+.16*u0; ph = g.uniform(0, 6); L_ = .85+.35*u0; base = Vector((math.cos(a)*math.cos(el)*1.75, math.sin(a)*math.cos(el)*1.75, 1.15+math.sin(el)*1.0)); curl = .5+.5*u0
        for i in range(nu):
            for j in range(nv): u, v = i/(nu-1), (j/(nv-1)-.5)*2; p = Vector((u*L_-.35, w*(.45+.6*u)*v, .10*math.sin(v*9+ph)*u-curl*.55*u*u+.16*v*v)); q_ = base+R @ p; V.append((q_.x*s, q_.y*s, max(q_.z, .03)*s))
        F += [(b+i*nv+j, b+(i+1)*nv+j, b+(i+1)*nv+j+1, b+i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; MI += [int(g.integers(0, 3))]*((nu-1)*(nv-1))
    o = mesh_obj('petals', V, F, ms, True, root); o.data.polygons.foreach_set('material_index', MI); return root
def props(FR, **k):
    chai_(FR, **k); spectacles(); biscuits(); marigold(); return

# ------------------------------------------------------------------ the phone
KW, KH, KX, KR = .607, .74, .684, (-4.06, -4.93, -5.80); SENDP = (2.57, -2.72); ROWS = ('qwertyuiop', 'asdfghjkl', 'zxcvbnm')
def keypos(c):
    for r, s in enumerate(ROWS):
        if c in s: return (s.index(c)-(len(s)-1)/2)*KX, KR[r]
def phone_(FR, screens=(('s0', 0),), press=None):
    """The phone and its keys, which are real: white blocks that stand on the glass and go down. screens: (picture, from frame); press(key, f): 0..1."""
    root, mt = phone(UIP+screens[0][0]+'.png', k=.80); g0 = next(o for o in root.children if o.name.startswith('screen')); press = press or (lambda c, f: 0.)
    for i, (n, a) in enumerate(screens):
        o = g0
        if i: o = bpy.data.objects.new('screen', g0.data.copy()); link(o, root); o.data.materials.clear(); o.data.materials.append(screen(UIP+n+'.png', .80, 'h-scr%d' % i))
        z = screens[i+1][1] if i+1 < len(screens) else 1e9
        if len(screens) > 1: bake_vis(o, FR, [a <= f < z for f in FR])
    w = principled('h-key', '#FDFDFC', rough=.38, spec=.4, coat=.3, coat_rough=.15); ik = principled('h-keyink', '#1B0850', rough=.5, spec=.3); bl = principled('h-send', '#1C55EE', rough=.32, spec=.4, coat=.4, coat_rough=.12); me = None; hk = .30; z0 = TH+.01
    def key(P, m, c, sz):
        o = slab(np.array(P), 0, hk, .07, m, 'key', root); return o
    for r, s in enumerate(ROWS):
        for c in s:
            x, y = keypos(c); o = key([(a, b-KH/2) for a, b in rounded(KW, KH, .13, 8)], w, c, 0)if me is None else link(bpy.data.objects.new('key', me), root); me = me or o.data; t = text(c, .46/TYPE_K, ik, (0, .02, hk+.004), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., 'CENTER', o); put_(o, FR, lambda f, c=c, x=x, y=y: Matrix.Translation((x, y, z0-.20*press(c, f))))
    for x, wd in ((-2.75, 1.0), (.0, 3.9), (2.75, 1.0)): o = key([(a, b-KH/2) for a, b in rounded(wd, KH, .13, 8)], w, '', 0); o.location = (x, KR[2]-.87, z0)
    o = key([(.41*math.cos(a), .41*math.sin(a)) for a in np.linspace(0, 2*math.pi, 40, endpoint=False)], bl, '', 0); put_(o, FR, lambda f: Matrix.Translation((*SENDP, z0-.20*press('>', f)))); tube('up', [(0, -.18, hk+.0), (0, .17, hk+.0)], .035, principled('h-wink', '#FFFFFF', rough=.6, spec=.2), 8, 3, o); tube('up', [(-.14, .04, hk), (0, .18, hk), (.14, .04, hk)], .035, principled('h-wink', '#FFFFFF'), 8, 3, o); return root
def finger(FR, tip, seen=False):
    """A pointing hand, there only as a shadow. tip(f) -> where its fingertip is, or None."""
    q = np.load(os.path.join(os.path.dirname(__file__), '..', '..', 'room', 'hand.npz')); V = q['open'].astype(float); QF = [tuple(map(int, f)) for f in q['faces']]; T0 = V[np.argmax(np.where(V[:, 0] < .0, V[:, 1], -99))]+[0, -.25, .55]
    other = (V[:, 0] > .05+.03*(V[:, 1]-5)) & (V[:, 1] > 1.); z0 = V[other & (V[:, 1] < 4)][:, 2].mean()
    for y0, a in ((4.6, 84), (7.6, 92)):                                                     # the other fingers close round the palm
        d = np.clip(V[:, 1]-y0, 0, None)*other; w = np.clip(d/.9, 0, 1); an = np.radians(a)*w
        if y0 > 5: continue
        y, z = V[:, 1]-y0, V[:, 2]-z0; V[:, 1] = np.where(other & (y > 0), y0+y*np.cos(an)-z*np.sin(an)*-1*0, V[:, 1]); V[:, 2] = np.where(other & (y > 0), z0+z+np.clip(y, 0, 3.4)*np.sin(an), V[:, 2])
    V -= T0; o = mesh_obj('hand', V, QF, principled('h-skin', '#6B4028', rough=.5, sss=.1), True); a = np.linspace(0, 2*math.pi, 24, endpoint=False); S = [((2.9+1.6*u)*math.cos(t)-1.1+T0[0]*0, -19-34*u, (2.4+1.5*u)*math.sin(t)-1.) for u in np.linspace(0, 1, 6) for t in a]; sl = mesh_obj('sleeve', S, [(i*24+j, i*24+(j+1) % 24, (i+1)*24+(j+1) % 24, (i+1)*24+j) for i in range(5) for j in range(24)], principled('h-sleeve', '#0B1440'), True, o)
    R = Matrix.Rotation(math.radians(-66), 4, 'Z') @ Matrix.Rotation(math.radians(-24), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Y')
    put_(o, FR, lambda f: (Matrix.Translation(tip(f)) @ R) if tip(f) is not None else None)
    for x in (o, sl): (None if seen else shade_only(x))
    return o

# ------------------------------------------------------------------ the badge
BL, BW_ = 10.0, 6.4
def badge_(FR, feed, sway=None, over=None):
    """A strip of card that is pushed out of the phone's upper edge and rises like a receipt. feed(f): how many cm are out. over(f): 0..1, it leans on over the lens."""
    n, m = 64, 16; s = np.linspace(0, BL, n); x = np.linspace(-BW_/2, BW_/2, m+1); m_ = sheetm('h-badge', '#FFFFFF', .40, .28, 'badge.png'); X, S_ = np.meshgrid(x, s, indexing='ij'); q = [tuple(t) for t in grid(m+1, n)]; hole = lambda i, j: abs((x[i]+x[i+1])/2) < .85 and BL-1.05 < (s[j]+s[j+1])/2 < BL-.62
    Q = [t for t, (i, j) in zip(q, ((i, j) for i in range(m) for j in range(n-1))) if not hole(i, j)]
    def shape(f):
        a = feed(f); o = over(f) if over else 0.; w = sway(f) if sway else 0.; u = np.linspace(0, BL+2, 200); du = u[1]
        th = np.radians(4+(72+w)*np.clip(u/5.2, 0, 1)**1.1*(1-0*o)-(14+34*o)*np.clip((u-4.4)/6., 0, 1)); y = np.r_[0, np.cumsum(np.cos(th))[:-1]*du]; z = np.r_[0, np.cumsum(np.sin(th))[:-1]*du]; d = a-(BL-s); Y = np.where(d > 0, np.interp(d, u, y), d); Z = np.where(d > 0, np.interp(d, u, z), 0.); side = .010*np.clip(d, 0, 9)*(X/3.2)**2*3
        return np.stack([X, TOP-.02+np.broadcast_to(Y, X.shape)-side*.6, .40+np.broadcast_to(Z, X.shape)], -1).reshape(-1, 3)
    S = [shape(f) for f in FR]; o = mesh_obj('badge', S[0], Q, m_); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .07; md.offset = 0; md.use_rim_only = True; u_ = o.data.uv_layers.new(name='uv'); co = np.stack([.5-X/BW_, S_/BL], -1).reshape(-1, 2).astype(np.float32); u_.data.foreach_set('uv', co[[l.vertex_index for l in o.data.loops]].ravel()); max(np.abs(v-S[0]).max() for v in S) > 1e-5 and shape_anim(o, FR, S); return o, shape
def ribbon_(FR, shape, grow, w=1.3):
    """The blue ribbon: comes from the left, goes through the slot, forms its loop. grow(f): 0..1."""
    m = weave('h-ribbon', '#1C55EE', .16); N = 150; FRS = []
    for f in FR:
        V = shape(f).reshape(17, 64, 3); c = V[8, 56]; e = V[8, 63]-V[8, 50]; e /= np.linalg.norm(e); nrm = np.array([0, e[2], -e[1]]); c = c+e*.0; g = grow(f)
        K = [c+np.array([-13, -2, -.5])+nrm*5, c+np.array([-7, 0, 1.2])+nrm*3.4, c+np.array([-2.2, 0, .5])+nrm*2.4, c+nrm*.9+e*.1, c-nrm*.9+e*.1, c+np.array([2.0, 0, 1.6])-nrm*2.6, c+np.array([5.5, 0, 3.4])-nrm*2.0, c+np.array([12, 0, 3.])-nrm*1.]
        P = bez(*K, n=30); P, u = along(P, .1); L = u[-1]; h, t = L*min(1, g*1.0), 0.; q = np.linspace(t, max(h, .02), N); C = np.stack([np.interp(q, u, P[:, i]) for i in range(3)], 1); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; W = np.cross(T, e); W = np.cross(T, W/np.maximum(np.linalg.norm(W, axis=1), 1e-9)[:, None]); near = np.exp(-(np.linalg.norm(C-c, axis=1)/1.6)**2)[:, None]; A = np.cross(T, nrm); side = np.array([1., 0, 0]); 
        B = e*(1-near)+side*near*0+e*near*.35; B = B/np.linalg.norm(B, axis=1)[:, None]; FRS.append(np.vstack([C+B*w/2, C-B*w/2]))
    o = mesh_obj('ribbon', FRS[0], [(i, i+1, N+i+1, N+i) for i in range(N-1)], m); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .08; d = np.linspace(0, 26, N); uvs(o, np.vstack([np.c_[np.zeros(N), d], np.c_[np.full(N, w), d]])); shape_anim(o, FR, FRS); return o

# ------------------------------------------------------------------ the stage
def chair_(FR, x, y, up, m, tag=None, me={}):
    """A paper chair that stands up out of the page: legs, seat and back are one linkage. up(f): 0 flat .. 1."""
    L, w = 2.5, 3.3; parts = {}
    key = m.name; me = CH_.setdefault(key, {}) if _live(key) else CH_.__setitem__(key, {}) or CH_[key]
    def get(n, mk):
        if n in me: return link(bpy.data.objects.new(n, me[n]))
        o = mk(); me[n] = o.data; return o
    leg = lambda: leaf('leg', rect(-w/2, w/2, 0, L), [archp(0, w-1.0, L-.65, .02, 8, .5)], .10, m); seat = lambda: leaf('seat', [(a, b) for a, b in rounded(w, 3.0, .18, 5)], (), .12, m); bk = lambda: leaf('back', [(a, b) for a, b in rounded(w, 3.7, .9, 8)], [[(a, b+2.75) for a, b in rounded(1.5, .42, .20, 5)]], .12, m); A_ = [get('leg', leg), get('leg', leg), get('seat', seat), get('back', bk)]
    def pose(k):
        def fn(f):
            u = up(f)
            if u <= .001: return None
            th = math.radians(90*min(u, 1.12)); dy, dz = -L*math.cos(th), L*math.sin(th)
            if k < 2: return Matrix.Translation((x, y+(1.45 if k else -1.45), .06)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(th, 4, 'X')
            if k == 2: return Matrix.Translation((x, y-1.5+dy, dz+.08))
            return Matrix.Translation((x, y-1.5+dy, dz+.16)) @ Matrix.Rotation(math.radians(100*clamp(u*1.0, 0, 1.15)), 4, 'X')
        return fn
    for k, o in enumerate(A_): put_(o, FR, pose(k))
    if tag: t = text(tag, .47/TYPE_K, principled('h-wink', '#FFFFFF', rough=.6, spec=.2), (0, 1.85, .09), (0, 0, 0), 'AnekLatin-ExpandedExtraBold', 0., 'CENTER', A_[3])
    return A_
CH_ = {}
def _live(k):
    try: return all(m.name for m in CH_.get(k, {}).values()) and k in CH_
    except ReferenceError: return False
HER = (-2.2, 53.5); ROWS_ = [(x, 57.9+4.6*r) for r in range(0)]
def stage_(FR, up, curt=lambda f: 1., lamp=lambda f: 1., flat=False):
    """The pop-up stage on its page. up(f, k): how far part k has stood up (0 flat, 1 upright); curt(f): curtains 0 shut .. 1 open."""
    y0 = STAGE; W = white(); B = blue(); O = []
    pg = leaf('page', rect(-23, 23, y0-3, y0+19), (), .08, W); O.append(put_(pg, FR, lambda f: hinge(0, 0, .02, 0, 0) if up(f, 0) > .0 else None))
    bk = leaf('backdrop', [(-19, 0), (19, 0), (19, 27.5), (-19, 27.5)], (), .10, sheetm('h-back', '#FFFFFF', .42, .3, 'back.png')); mapuv(bk, lambda x, y, z: (.5-x/36.667, y/27.5)); O.append(bk); put_(bk, FR, lambda f: (Matrix.Translation((0, y0+15, .1)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(max(0., 90*up(f, 1))), 4, 'X')) if up(f, 1) > .001 else None)
    top = [(22, 0), (22, 25)]+[(22*math.cos(a), 25+9.5*math.sin(a)) for a in np.linspace(.05, math.pi-.05, 48)]+[(-22, 25), (-22, 0)]
    a0 = archp(0, 27, 26, .0, 24, 13.5); ar = leaf('arch', top, [a0[1:]+[]] if False else [], .14, W) if False else leaf('arch', [(-22, 0), (-13.5, 0)]+a0[2:][::-1]*0+arcs(13.5, 26, True)+[(13.5, 0)]+top, [[(sx*17.8+.95*math.cos(t), 4.5+4.0*j+.95*math.sin(t)) for t in np.linspace(0, 2*math.pi, 20, endpoint=False)] for sx in (-1, 1) for j in range(6)], .14, W)
    P = [np.array(arcs(r, 26+(r-13.5), True)) for r in (13.9, 15.1)]; tr = leaf('trim', [(-15.1, 0), (-13.9, 0)]+P[0].tolist()+[(13.9, 0), (15.1, 0)]+P[1].tolist()[::-1], (), .10, B, ar); tr.location = (0, 0, -.14); O += [ar, tr]
    stand_ = lambda y, k: (lambda f: (Matrix.Translation((0, y, .1)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(max(0., 90*up(f, k))), 4, 'X')) if up(f, k) > .001 else None); put_(ar, FR, stand_(y0, 2))
    a2 = leaf('arch2', [(-19.5, 0), (-11.8, 0)]+arcs(11.8, 23.2, True)+[(11.8, 0), (19.5, 0), (19.5, 28.5), (-19.5, 28.5)], (), .12, W); O.append(a2); put_(a2, FR, stand_(y0+8.6, 3))
    t2 = leaf('trim', [(-12.9, 0), (-12.1, 0)]+arcs(12.1, 23.5, True)+[(12.1, 0), (12.9, 0)]+arcs(12.9, 24.3, True)[::-1], (), .08, B, a2); t2.location = (0, 0, -.13); O.append(t2)
    # floor of the stage: a lid that comes up on its riser
    L = 2.2; ri = leaf('riser', rect(-16, 16, 0, L), (), .10, B); fl = leaf('floor', rect(-16, 16, 0, 11.6), (), .10, W); O += [ri, fl]
    put_(ri, FR, lambda f: Matrix.Translation((0, y0+1.4, .1)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(90*up(f, 4)), 4, 'X') if up(f, 4) > .001 else None); put_(fl, FR, lambda f: Matrix.Translation((0, y0+1.4-L*math.cos(math.radians(90*up(f, 4))), .1+L*math.sin(math.radians(90*up(f, 4))))) if up(f, 4) > .001 else None)
    # curtains: pleated blue paper
    np_ = 15
    for sg in (-1, 1):
        def shp(f):
            u = curt(f); wd = mix(14.2, 3.4, u); h = 26.5*clamp(up(f, 2), 0.02, 1.0); xs = np.linspace(0, 1, np_*2+1); dep = mix(.55, .85, u); V = []
            for zz in (0, 1):
                for i, a in enumerate(xs): V.append((sg*(14.6-wd*a*(1 if zz else 1-.10*u)), y0+4.6+(dep if i % 2 else -dep), .3+h*zz))
            return np.array(V)
        S = [shp(f) for f in FR]; k = np_*2+1; o = mesh_obj('curtain', S[0], [(i, i+1, k+i+1, k+i) for i in range(k-1)], sheetm('h-curtain', '#1C55EE', .40, .10), False); max(np.abs(v-S[0]).max() for v in S) > 1e-5 and shape_anim(o, FR, S); bake_vis(o, FR, [up(f, 2) > .25 for f in FR]); O.append(o)
    # three paper spotlights on the arch, with real light
    for i, x in enumerate((-10.5, 0, 10.5)):
        r = empty('spot', (x, y0-1.6, 30.2+2.6*(i == 1))); d = (Vector((-x*.32, y0+15, 10.))-Vector(r.location)).normalized(); Mr = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); hs = 8; prof = [(1.0, -2.2), (1.25, -.2), (1.9, 1.7)]; V = [(q*math.cos(2*math.pi*j/hs), q*math.sin(2*math.pi*j/hs), z) for q, z in prof for j in range(hs)]; F_ = [(a*hs+j, a*hs+(j+1) % hs, (a+1)*hs+(j+1) % hs, (a+1)*hs+j) for a in range(2) for j in range(hs)]+[tuple(range(hs))[::-1]]; o = mesh_obj('lantern', V, F_, B, False, r); e = glow('h-spot%d' % i, '#FFE2AE', FR, lambda f, i=i: 16.*lamp(f)*(up(f, 5+i) > .9)); q = mesh_obj('bulb', [(1.7*math.cos(2*math.pi*j/hs), 1.7*math.sin(2*math.pi*j/hs), 1.3) for j in range(hs)], [tuple(range(hs))], e, False, r); q.visible_diffuse = False
        put_(r, FR, lambda f, i=i, p=Vector(r.location), Mr=Mr: Matrix.Translation(p) @ Matrix.Rotation(math.radians(110*(1-up(f, 5+i))), 4, 'X') @ Mr if up(f, 5+i) > .001 else None); l = bpy.data.lights.new('sp', 'SPOT'); l.color = lin('#FFD9A0'); l.spot_size = math.radians(34); l.spot_blend = .35; l.shadow_soft_size = .5; l.use_custom_distance = False if hasattr(l, 'use_custom_distance') else None; lo = link(bpy.data.objects.new('sp', l)); lo.location = Vector(r.location)+d*2.4; aim(lo, tuple(Vector(r.location)+d*10)); bake_value(l, 'energy', FR, [9000.*lamp(f)*(up(f, 5+i) > .9) for f in FR]); O.append(r)
    return O
def arcs(r, h, left=True, n=26):
    """The round top of an opening of half width r and height h, from left to right."""
    q = min(r, 13.5); return [(-r, h-q)]+[(-r*math.cos(a), h-q+q*math.sin(a)) for a in np.linspace(.03, math.pi-.03, n*2)]+[(r, h-q)]
def chairs_(FR, up, nx=8, ny=4):
    """Rows of chairs; row 0 stands nearest to the stage. up(f, row, col). Her chair, blue, is the last one, at the front."""
    O = []
    for r in range(ny):
        for c in range(nx):
            x, y = (c-(nx-1)/2)*4.3, 66.-4.7*r; her = r == ny-1 and c == 3; O += chair_(FR, x, y, lambda f, r=r, c=c: up(f, r, c), blue() if her else white(), 'Ammamma' if her else None)
    return O
HERX = (3-3.5)*4.3, 66.-4.7*3

# ------------------------------------------------------------------ the map
TILES = [(XR, 0.), (XR, 10.4), (XR, 20.8), (XR, 31.2), (1., 31.2), (XL, 31.2), (XL, 20.8), (XL, 10.4)]
DIRS = [(0, 1), (0, 1), (0, 1), (0, 1), (-1, 0), (-1, 0), (0, -1), (0, -1)]                 # how tile k is thrown over from the one before
def disc(x, y, r, n=64): return [(x+r*math.cos(a), y+r*math.sin(a)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)]
WALLS = [  # tile, (x, y) of the lower left end, yaw (the wall runs along +x of its own frame, folds towards its +y), length, openings
    (0, (8.7, -5.2), 90, 10.4, 'dw'), (0, (14.1, 5.2), -90, 10.4, 'wd'), (1, (8.7, 5.2), 90, 10.4, 'ww'), (1, (14.1, 15.6), -90, 10.4, 'dw'), (2, (8.7, 15.6), 90, 12.9, 'dww'), (2, (14.1, 26.), -90, 10.4, 'wd'), (3, (14.1, 33.9), -90, 7.9, 'w'),
    (4, (8.4, 33.9), 180, 12.2, 'dwd'), (4, (8.7, 28.5), 0, -4.2, 'w'), (5, (-3.8, 33.9), 180, 8.3, 'w'), (5, (-12.1, 33.9), -90, 7.9, 'w'), (5, (-6.7, 28.5), 0, 4., ''), (6, (-12.1, 26.), -90, 10.4, 'dw'), (6, (-6.7, 15.6), 90, 12.9, 'wd'), (7, (-12.1, 15.6), -90, 10.4, 'wd'), (7, (-6.7, 5.2), 90, 10.4, 'ww')]
WH = 3.7
def wall_(L, op):
    """A wall panel, lying from x = 0 to L, y = 0 to WH."""
    H_ = []; n = max(len(op), 1); s = L/n
    for i, c in enumerate(op):
        x = s*(i+.5)
        if c == 'd': H_.append(archp(x, 1.9, 2.75, .05, 8, .95))
        if c == 'w': H_ += [rect(x+dx-.62, x+dx+.62, 1.35, 2.75) for dx in (-.78, .78)]
    return leaf('wall', rect(0, L, 0, WH), H_, .10, white())
def map_(FR, fold, wall):
    """The hall map, eight squares. fold(f, k): 0 (still on the pile) .. 1 (lies); wall(f, k): 0..1 its walls. The pile rides on the square that is being thrown."""
    m = sheetm('h-map', '#FFFFFF', .30, .25, 'map.png'); O = []; h = TILE/2
    for k, (cx, cy) in enumerate(TILES):
        H_ = [disc(BISC[0]-cx, BISC[1]-cy, 3.55)] if k == 4 else []; sq = rect(-h, h, -h, h)
        if k == 4: a = [p for p in disc(BISC[0]-cx, BISC[1]-cy, 3.6, 120) if p[1] > -h]; a = sorted(a, key=lambda p: p[0]); sq = [(-h, -h), (a[0][0], -h)]+a+[(a[-1][0], -h), (h, -h), (h, h), (-h, h)]
        o = leaf('tile', sq, (), .09, m); mapuv(o, lambda x, y, z, cx=cx, cy=cy: ((x+cx+14.6)/31.2, (y+cy+5.2)/41.6)); O.append(o)
        def pose(f, k=k):
            j = next((i for i in range(8) if fold(f, i) < 1.), 8)                              # the square that is in the air (or about to go)
            if k < j: return Matrix.Translation((*TILES[k], .05+.004*k))
            j = min(j, 7); u = fold(f, j); th = .11; (x, y), (dx, dy) = TILES[j], DIRS[j]; pz = .05+th*(8-j)/2; lift = Matrix.Translation((x-dx*h, y-dy*h, pz)) @ Matrix.Rotation(-math.pi*(1-u), 4, Vector((-dy, dx, 0))) @ Matrix.Translation((dx*h, dy*h, -pz)); return lift @ Matrix.Translation((0, 0, .05+th*(k-j)))
        put_(o, FR, lambda f, k=k: pose(f) if True and fold(f, 0) > 0 else None)
    for k, (x, y), yaw, L, op in WALLS:
        if L < 0: continue
        o = wall_(L, op); O.append(o); put_(o, FR, lambda f, k=k, x=x, y=y, yaw=yaw: hinge(x, y, .12, yaw, 90*wall(f, k)) if wall(f, k) > .001 else None)
    for s, x, y, z, rz, k in (('Hall A', 8.78, 21.9, 3.15, 90, 2), ('Hall B', -6.78, 23.5, 3.15, -90, 6)): pass
    return O
def arrow_mesh(k):
    """k = 0: an arrow of folded paper, k = 1: a dart. Points along +y, a crease along its back."""
    A_ = np.array([(0, 2.7, 0), (1.95, .35, 0), (.85, .35, 0), (.85, -2.3, 0), (0, -2.3, 0)]); D = np.array([(0, 3.6, 0), (1.9, -1.9, 0), (1.35, -2.2, 0), (.35, -2.5, 0), (0, -2.5, 0)]); return A_*(1-k)+D*k
def arrow_(FR, pose, fold, morph=lambda f: 0.):
    """The folded blue arrow. fold(f): how steep its two halves stand (degrees). morph(f): 0 arrow .. 1 dart."""
    def shp(f):
        P = arrow_mesh(morph(f)); a = math.radians(fold(f)); c, s = math.cos(a), math.sin(a); V = []
        for sg in (1, -1): V += [(sg*x*c, y, -x*s) for x, y, _ in P]
        return np.array(V)
    S = [shp(f) for f in FR]; o = mesh_obj('arrow', S[0], [(0, 4, 3, 2, 1), (5, 6, 7, 8, 9)], sheetm('h-arrow', '#1C55EE', .30, .08), False); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .10; md.offset = 0; md.use_rim_only = True; max(np.abs(v-S[0]).max() for v in S) > 1e-5 and shape_anim(o, FR, S); put_(o, FR, pose); return o

# ------------------------------------------------------------------ the certificate and the mark
CW2, CH2 = 19., 13.
def cert_(FR, pose, bend, fold=lambda f: 0.):
    """The certificate. bend(f): curl across its width in degrees; fold(f): 1 folded in three, 0 open."""
    n, m = 48, 13; x = np.linspace(-CW2/2, CW2/2, n+1); y = np.linspace(-CH2/2, CH2/2, m); X, Y = np.meshgrid(x, y, indexing='ij')
    def shp(f):
        b = math.radians(bend(f)); k = fold(f); th = b*(x/(CW2/2))*1.0; w = CW2/6; th = th+np.where(x > w, 1, 0)*math.radians(168)*k*1.-np.where(x < -w, 1, 0)*math.radians(168)*k; i0 = n//2; dx = x[1]-x[0]; tm = (th[1:]+th[:-1])/2; px = np.r_[0, np.cumsum(np.cos(tm)*dx)]; pz = np.r_[0, np.cumsum(np.sin(tm)*dx)]; px -= px[i0]; pz -= pz[i0]; return np.stack([np.broadcast_to(px[:, None], X.shape), Y, np.broadcast_to(pz[:, None], X.shape)], -1).reshape(-1, 3)
    S = [shp(f) for f in FR]; o = mesh_obj('cert', S[0], [tuple(t) for t in grid(n+1, m)], sheetm('h-cert', '#FFFFFF', .46, .55, 'cert.png')); u = o.data.uv_layers.new(name='uv'); co = np.stack([X/CW2+.5, Y/CH2+.5], -1).reshape(-1, 2).astype(np.float32); u.data.foreach_set('uv', co[[l.vertex_index for l in o.data.loops]].ravel()); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .07; md.offset = 0; md.use_rim_only = True; max(np.abs(v-S[0]).max() for v in S) > 1e-5 and shape_anim(o, FR, S); put_(o, FR, pose); return o
CERT_AT = Matrix.Translation((11.2, 39.6, 2.9)) @ Matrix.Rotation(math.radians(9), 4, 'Z') @ Matrix.Rotation(math.radians(17), 4, 'X') @ Matrix.Rotation(math.radians(-3), 4, 'Y')          # where it lies: on the spectacles
one = lambda *a: 1.
def everything(FR, leave=None, lift=None):
    """The table as it stands when all has come out of the phone. Returns the paper."""
    O = []; b, _ = badge_(FR, lambda f: BL); O.append(b); O += stage_(FR, one, one, one); O += chairs_(FR, one); O += map_(FR, one, one); O.append(cert_(FR, lambda f: CERT_AT, lambda f: 9.)); return O
