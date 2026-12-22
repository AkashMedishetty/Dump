"""Shared by all sets of the services film. The rule of the film: every line is made of what it talks about. 1 unit = 1 cm."""
import os
from reels.kit import *
from kill_the_lights.plate import node_kit
from room.edit import START
from PIL import Image, ImageDraw, ImageFont
TTF = '/opt/phe/ttf/AnekLatin-%s.ttf'; FACE = 'AnekLatin-ExpandedSemiBold'
def ink_mask(lines, px, y, x=.5, face='ExpandedSemiBold', lead=1.1, al='m', w=1080, h=1920, ss=1):
    """The lines as a picture the size of the frame (0..1): first baseline at y, x is the middle (al m) or the left edge (al l). px is the type size in pixels."""
    im = Image.new('L', (w*ss, h*ss), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(TTF % face, int(px*ss))
    for i, t in enumerate(lines): d.text((x*w*ss, (y*h+i*lead*px)*ss), t, 255, font=f, anchor=al+'s')
    return np.asarray(im, np.float32)/255
def ink_points(mask, n, seed=1, jit=.45):
    """About n points spread evenly over the ink, as picture positions 0..1."""
    h, w = mask.shape; a = float((mask > .5).sum()); s = math.sqrt(a/n); g = np.random.default_rng(seed); X, Y = np.meshgrid(np.arange(0, w, s), np.arange(0, h, s)); X[1::2] += s/2; P = np.stack([X.ravel(), Y.ravel()], 1)+g.uniform(-jit, jit, (X.size, 2))*s; q = P.astype(int); ok = (q[:, 0] >= 0) & (q[:, 0] < w) & (q[:, 1] >= 0) & (q[:, 1] < h); P, q = P[ok], q[ok]; P = P[mask[q[:, 1], q[:, 0]] > .5]; return P/[w, h]
def floor_points(k, P, z=0.):
    """on_floor for many picture positions at once."""
    l, m, f = eye(k); d = np.stack([(P[:, 0]-.5)*1080/f, -(P[:, 1]-.5)*1920/f, -np.ones(len(P))], 1) @ m.T; t = (z-l[2])/d[:, 2]; return l+d*t[:, None]
def flat_text(s, size, face=FACE, wide=1e9):
    """A line of type as a flat mesh, centred on x, standing on its baseline. Returns points (n, 2) and faces."""
    return letters(s, size, 0., face, wide)
def solid_text(name, s, size, mat, depth, bevel, loc=(0, 0, 0), rot=(0, 0, 0), al='CENTER', face=FACE, parent=None): return text(s, size, mat, loc, rot, face, depth, al, parent, bevel)
def merged(name, parts, mats, smooth=True, parent=None):
    """parts: [(points (n, 3), faces, material number), ...] as one object."""
    V, F, MI, b = [], [], [], 0
    for v, f, mi in parts: v = np.asarray(v, float); V.append(v); F += [tuple(int(i)+b for i in q) for q in f]; MI += [mi]*len(f); b += len(v)
    o = mesh_obj(name, np.vstack(V), F, mats, smooth, parent); o.data.polygons.foreach_set('material_index', MI); return o
def tube_part(p, q, r, seg=40, r2=None):
    """A straight tube between two points as (points, faces)."""
    p, q = np.asarray(p, float), np.asarray(q, float); d = (q-p)/np.linalg.norm(q-p); u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); a = 2*math.pi*np.arange(seg)/seg; ring = np.cos(a)[:, None]*u+np.sin(a)[:, None]*v; return np.vstack([p+r*ring, q+(r2 or r)*ring]), [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)]
def ball_part(c, r, sq=(1, 1, 1), n=8, m=12):
    """A small ball (or a squashed one) as (points, faces)."""
    t = np.linspace(0, math.pi, n+1)[1:-1]; a = 2*math.pi*np.arange(m)/m; V = [np.array([0, 0, 1.])]+[np.array([math.sin(b)*math.cos(e), math.sin(b)*math.sin(e), math.cos(b)]) for b in t for e in a]+[np.array([0, 0, -1.])]; F = [(0, 1+i, 1+(i+1) % m) for i in range(m)]+[(1+j*m+i, 1+(j+1)*m+i, 1+(j+1)*m+(i+1) % m, 1+j*m+(i+1) % m) for j in range(n-2) for i in range(m)]+[(1+(n-2)*m+(i+1) % m, 1+(n-2)*m+i, len(V)-1) for i in range(m)]; return np.asarray(c)+np.array(V)*r*np.asarray(sq), F

# ------------------------------------------------------------------ materials
def fresh(name, hex_, **k):
    """A principled material and its node helpers, or (material, None) when it is made already."""
    m = principled(name, hex_, **k)
    if m.get('done'): return m, None
    m['done'] = 1; return m, (nodes(m),)+tuple(node_kit(m))
def alu(name='r-alu', hex_='#C6CAD2', rough=.30, axis=0, grain=1.):
    """Raw drawn aluminium: fine lines along the tube, soft stains, a few handling scratches."""
    m, k = fresh(name, hex_, metal=1., rough=rough)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; s = [9., 9., 9.]; s[axis] = .12; line = noise(mapping(P, tuple(s)), 1., 4, .7); big = noise(P, .22, 5, .6); t = [2.2, 2.2, 2.2]; t[axis] = .5; scr = noise(mapping(P, tuple(t)), .9, 8, .78, 1.2)
    K_(M('ADD', rng(M('ADD', M('MULTIPLY', line, .55), M('MULTIPLY', big, .45)), .35, .65, rough-.10, rough+.16), M('MULTIPLY', rng(scr, .66, .72, 0, 1, True), .18)), b.inputs['Roughness']); K_(mix_(rng(big, .35, .7, 0, 1, True), hex_, '#AEB4C0'), b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', line, .8), M('MULTIPLY', scr, .4)), .16*grain, .02), b.inputs['Normal']); return m
def chrome(name='r-chrome', hex_='#DDE0E6', rough=.07): return anodised(name, hex_, rough=rough, wear=.05, scale=.8, metal=1., streak=(1, 1, 1), bump=.01)
def twill(name, hex_, light, pitch=.30, rough=.34, coat_=.5, depth=.05):
    """Woven composite under clear lacquer: a real two-over-two twill in colour and relief."""
    m, k = fresh(name, hex_, rough=rough, coat=coat_, coat_rough=.10, spec=.4)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0]); u, v = M('DIVIDE', sp.outputs[0], pitch), M('DIVIDE', sp.outputs[1], pitch); s = M('LESS_THAN', M('FLOORED_MODULO', M('ADD', M('FLOOR', u), M('FLOOR', v)), 4.), 1.5); a, c = M('ABSOLUTE', M('SINE', M('MULTIPLY', u, math.pi))), M('ABSOLUTE', M('SINE', M('MULTIPLY', v, math.pi))); h = M('ADD', M('MULTIPLY', a, s), M('MULTIPLY', c, M('SUBTRACT', 1., s))); K_(mix_(M('MULTIPLY', M('ADD', M('MULTIPLY', s, .7), M('MULTIPLY', h, .3)), 1.), hex_, light), b.inputs['Base Color']); K_(bump(h, .55, depth), b.inputs['Normal']); return m
def rubber(name='r-rubber', hex_='#0B0A2E', rough=.55):
    m, k = fresh(name, hex_, rough=rough, spec=.35)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(rng(noise(P, .6, 6, .65), .35, .65, rough-.1, rough+.15), b.inputs['Roughness']); K_(bump(noise(P, 14., 3, .6), .12, .02), b.inputs['Normal']); return m

# ------------------------------------------------------------------ staging: a set is built as if the lens looked along +y, then turned and moved into the light
class Place:
    def __init__(s, at_, psi): s.M = Matrix.Translation(at_) @ Matrix.Rotation(math.radians(psi-90), 4, 'Z'); s.root = empty('place', at_); s.root.rotation_euler = (0, 0, math.radians(psi-90))
    def cam(s, k): q = dict(k); q.update({n: tuple(s.M @ Vector(k[n])) for n in ('loc', 'at', 'focus') if n in k and not isinstance(k[n], (int, float))}); return q
def lit_for(p, colour='blue'):
    """Where the window patch has to lie on the floor so that its light passes through the point p."""
    s = SUN[colour]; a, c = math.radians(s['az']), p[2]/math.tan(math.radians(s['el'])); return (p[0]-math.cos(a)*c, p[1]-math.sin(a)*c)
def wrap_x(V, F, R, lift=.02, cuts=22):
    """Lay flat type (x, y) round a tube along x: y = 0 comes to the front (towards -y), up is up."""
    import bmesh
    bm = bmesh.new(); vs = [bm.verts.new((*v, 0)) for v in V]
    for f in F:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    y0, y1 = V[:, 1].min(), V[:, 1].max()
    for y in np.linspace(y0, y1, cuts)[1:-1]: bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), plane_co=(0, y, 0), plane_no=(0, 1, 0))
    bm.verts.index_update(); P = np.array([v.co[:] for v in bm.verts]); G_ = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); a = P[:, 1]/R; r = R+lift; return np.stack([P[:, 0], -r*np.cos(a), r*np.sin(a)], 1), [g[::-1] if False else g for g in G_]
MONO = dict(W=(1.06, [[(0, 1), (.27, 0), (.53, .80), (.79, 0), (1.06, 1)]]), e=(.70, [[(.02, .35), (.70, .35)]+[(.35+.35*math.cos(a), .35+.35*math.sin(a)) for a in np.radians(np.linspace(6, 318, 40))]]), l=(.02, [[(.01, 1), (.01, 0)]]), i=(.02, [[(.01, .70), (.01, 0)], [(.01+.03*math.cos(a), .95+.03*math.sin(a)) for a in np.radians(np.linspace(0, 330, 10))]]), g=(.70, [[(.70, .70), (.70, -.06)]+[(.36+.34*math.cos(a), -.06+.34*math.sin(a)) for a in np.radians(np.linspace(-6, -160, 22))], [(.35+.35*math.cos(a), .35+.35*math.sin(a)) for a in np.radians(np.linspace(0, 360, 44))]]), h=(.62, [[(0, 1), (0, 0)], [(0, .39)]+[(.31+.31*math.cos(a), .39+.31*math.sin(a)) for a in np.radians(np.linspace(174, 0, 24))]+[(.62, 0)]]), t=(.48, [[(.18, .97), (.18, .20)]+[(.38+.20*math.cos(a), .20+.20*math.sin(a)) for a in np.radians(np.linspace(186, 290, 14))], [(0, .70), (.46, .70)]]))
MONO['.'] = (.06, [[(.03+.03*math.cos(a), .03+.03*math.sin(a)) for a in np.radians(np.linspace(0, 330, 10))]])
def mono(line, size, gap=.24, space=.42):
    """A line in single strokes, drawn like the PhE mark: one line per stroke, round corners. Returns [points (n, 2), ...], centred on x, and its width."""
    x, out = 0., []
    for c in line:
        if c == ' ': x += space-gap; continue
        w_, S = MONO[c]; out += [np.array(s, float)+[x, 0] for s in S]; x += w_+gap
    x -= gap; return [(s-[x/2, 0])*size for s in out], x*size
def along(P, step):
    """The same path in even steps."""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], max(2, int(d[-1]/step)+1)); return np.stack([np.interp(u, d, P[:, i]) for i in range(P.shape[1])], 1), u
def dimmer(w):
    """All daylight of the hall on one slider: returns set(k)."""
    wn = bpy.context.scene.world.node_tree.nodes; bg = [n for n in wn if n.type == 'BACKGROUND']; b0 = [n.inputs['Strength'].default_value for n in bg]; key, fill = w.H.key.data, w.H.fill.data; e0, e1 = key.energy, fill.energy; em = [n for m in bpy.data.materials if m.name.startswith(('out', 'lamp')) and m.use_nodes for n in m.node_tree.nodes if n.type == 'EMISSION']; g0 = [n.inputs['Strength'].default_value for n in em]
    def set_(k, sky=None, glass=None):
        key.energy, fill.energy = e0*k, e1*(k if sky is None else sky)
        for n, v in zip(bg, b0): n.inputs['Strength'].default_value = v*(k if sky is None else sky)
        for n, v in zip(em, g0): n.inputs['Strength'].default_value = v*(k if glass is None else glass)
    return set_
def velvet(name='r-velvet', hex_='#0A2C9E', light='#7FA6FF', ribs=0.):
    """Cotton velvet: deep colour head-on, a pale bloom where the pile turns away, brushed marks from hands."""
    m, k = fresh(name, hex_, rough=.85, spec=.12, sheen=1., sheen_tint=light)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; hand = noise(P, .085, 5, .62, 1.6); fuzz = noise(P, 9., 4, .75); K_(mix_(rng(hand, .42, .60, 0, 1, True), hex_, '#0E3BC4'), b.inputs['Base Color']); K_(rng(hand, .40, .62, .55, 1.), b.inputs['Sheen Weight']); b.inputs['Sheen Roughness'].default_value = .38; K_(bump(M('ADD', M('MULTIPLY', fuzz, .5), M('MULTIPLY', hand, 1.4)), .34, .22), b.inputs['Normal']); return m
def oak(name='r-oak', hex_='#B98A55', dark='#8A5D31', axis=0, rough=.38):
    """Oiled oak: long grain, pores, a satin coat."""
    m, k = fresh(name, hex_, rough=rough, coat=.25, coat_rough=.22)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; s = [1., 1., 1.]; s[axis] = .055; g1 = noise(mapping(P, tuple(s)), .55, 6, .62, 1.1); s2 = [1., 1., 1.]; s2[axis] = .03; pore = noise(mapping(P, tuple(s2)), 7.5, 3, .6); K_(mix_(M('MULTIPLY', rng(pore, .56, .70, 0, 1, True), .55), mix_(rng(g1, .36, .64, 0, 1, True), dark, hex_), '#6B4522'), b.inputs['Base Color']); K_(bump(M('SUBTRACT', M('MULTIPLY', g1, .4), rng(pore, .56, .70, 0, 1, True)), .20, .03), b.inputs['Normal']); return m
def brass(name='r-solid-brass', hex_='#E0AE55', rough=.13): return anodised(name, hex_, rough=rough, wear=.10, scale=.35, metal=1., streak=(1, 1, 9), bump=.015)
def softbox(P, loc, to, w_, h_, power, hex_='#FFFFFF', seen=True):
    """A white light panel of the set: lights the paint and gives metal something bright to mirror. Never seen by the lens."""
    o = area('box', tuple(P.M @ Vector(loc)), tuple(P.M @ Vector(to)), w_, power, hex_, h_); o.visible_glossy = seen; return o
def picture(name, a):
    """A numpy picture (h, w), 0..1, first row on top, as an image for a shader."""
    h, w_ = a.shape; im = bpy.data.images.new(name, w_, h, alpha=False, float_buffer=True, is_data=True); q = np.ones((h, w_, 4), np.float32); q[..., :3] = a[::-1, :, None]; im.pixels.foreach_set(q.ravel()); im.update(); return im
def mirror(P, loc, to, w_, h_, k, hex_='#FFFFFF', soft=.28):
    """A bright card that only mirrors can see: gives metal and glass a clean white shape to reflect. Bright in the middle, soft at the edges."""
    l, a = P.M @ Vector(loc), P.M @ Vector(to); m = bpy.data.materials.new('r-card'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; tc, sp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'); K_(tc.outputs['UV'], sp.inputs[0]); E = []
    for i in (0, 1): d = N('ShaderNodeMath'); d.operation = 'PINGPONG'; d.inputs[1].default_value = .5; K_(sp.outputs[i], d.inputs[0]); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[2].default_value = soft; K_(d.outputs[0], r.inputs[0]); E.append(r)
    x = N('ShaderNodeMath'); x.operation = 'MULTIPLY'; K_(E[0].outputs[0], x.inputs[0]); K_(E[1].outputs[0], x.inputs[1]); y = N('ShaderNodeMath'); y.operation = 'MULTIPLY'; y.inputs[1].default_value = k; K_(x.outputs[0], y.inputs[0]); e, tr, mx, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin(hex_), 1); e.inputs[1].default_value = k; K_(x.outputs[0], mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0])
    q = mesh_obj('card', [(-w_/2, -h_/2, 0), (w_/2, -h_/2, 0), (w_/2, h_/2, 0), (-w_/2, h_/2, 0)], [(0, 1, 2, 3)], m, False); u = q.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); q.location = l; q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = (a-l).to_track_quat('-Z', 'Y'); q.visible_camera = q.visible_diffuse = q.visible_shadow = q.visible_transmission = False; return q
