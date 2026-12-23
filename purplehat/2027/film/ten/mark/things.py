"""What the sets of "Make your mark." share: cotton paper with real fibres, ink that soaks in, pressed relief, and the true parts of the mark. 1 unit = 1 cm; paper lies in the x-y plane, up on it is +y."""
import cv2, numpy as np
from ten.kit import *
import remember.rig as _rig
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
LW, LH, LR, LD = LOGO['width'], LOGO['height'], LOGO['w']/2, LOGO['rd']; TEX = '/opt/phe/work/ten/mark/tex/'; os.makedirs(TEX, exist_ok=True)
DOTS = {d['id']: (d['x'], d['y']) for d in LOGO['dots']}
def part(id_, k=1., at_=(0, 0), flip=False, o=(LW/2, LH/2)):
    """Middle line of a stroke in cm: k cm to a unit of the logo, the logo's point o standing at at_."""
    p = np.array(stroke(id_)['pts'], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, d[-1], int(d[-1]/.8)+2); q = np.stack([np.interp(u, d, p[:, i]) for i in (0, 1)], 1)
    return np.stack([(q[:, 0]-o[0])*k*(-1 if flip else 1)+at_[0], -(q[:, 1]-o[1])*k+at_[1]], 1)
def spot(id_, k=1., at_=(0, 0), flip=False, o=(LW/2, LH/2)): x, y = DOTS[id_]; return np.array([(x-o[0])*k*(-1 if flip else 1)+at_[0], -(y-o[1])*k+at_[1]])
def cached(name, fn):
    p = TEX+name+'.npy'
    if not os.path.exists(p): a = fn(); q = p+'.%d.npy' % os.getpid(); np.save(q, a); os.replace(q, p)
    return np.load(p)
def mesh_xy(box, n): x0, x1, y0, y1 = box; m = int(round(n*(y1-y0)/(x1-x0))); return np.meshgrid(np.linspace(x0, x1, n), np.linspace(y1, y0, m))          # first row on top
def near(P, X, Y):
    """Distance of every place to a line, and how far along the line (cm) that is."""
    Q, u = along(P, .01 if np.ptp(P, 0).max() < 30 else .1); t = cKDTree(Q); d, i = t.query(np.stack([X.ravel(), Y.ravel()], 1), workers=2); return d.reshape(X.shape).astype(np.float32), u[i].reshape(X.shape).astype(np.float32)
def type_sdf(lines, box, n, face='ExpandedExtraBold'):
    """Signed distance (cm, inside < 0) to lines of type: (string, size in cm, x left, baseline y)."""
    X, Y = mesh_xy(box, n); s = n/(box[1]-box[0]); im = Image.new('L', (X.shape[1]*2, X.shape[0]*2)); d = ImageDraw.Draw(im)
    for t, z, x, y in lines: d.text(((x-box[0])*s*2, (box[3]-y)*s*2), t, 255, ImageFont.truetype(TTF % face, z*s*2), anchor='ls')
    a = np.asarray(im) > 127; e = (distance_transform_edt(~a)-distance_transform_edt(a))/(2*s); return e[::2, ::2].astype(np.float32)
def image(name, a, ext='EXTEND'):
    """A numpy picture (h, w[, 3]), any numbers, first row on top."""
    a = np.asarray(a, np.float32); a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a; h, w, c = a.shape; im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True, is_data=True); q = np.ones((h, w, 4), np.float32); q[..., :c] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); return im
# ------------------------------------------------------------------ paper
def fibres():
    """A tile of matted cotton: thirty thousand hairs laid over each other. 2048 pixels, meant to be 4 cm wide."""
    n = 2048; g = np.random.default_rng(5); H = np.zeros((n, n), np.float32); N = 26000
    for i in range(N):
        L = g.uniform(60, 420); m = 14; a = g.uniform(0, 6.28)+np.cumsum(g.normal(0, .20, m)); P = np.cumsum(np.stack([np.cos(a), np.sin(a)], 1)*L/m, 0)+g.uniform(0, n, 2); w = int(g.choice([2, 3, 4, 5], p=[.35, .35, .2, .1])); h = float(.25+.75*i/N+g.normal(0, .06)); lo, hi = P.min(0), P.max(0)
        for ox in (0, -n, n):
            for oy in (0, -n, n):
                if hi[0]+ox < -8 or lo[0]+ox > n+8 or hi[1]+oy < -8 or lo[1]+oy > n+8: continue
                cv2.polylines(H, [np.int32((P+[ox, oy])*8)], False, h, w, cv2.LINE_AA, 3)
    a = gaussian_filter(H, 1.0, mode='wrap'); b = gaussian_filter(H, 14, mode='wrap'); return np.clip(.5+(a-b)*1.6, 0, 1)
def cotton(name='m-cotton', hi='#FCFBF8', lo='#EAE6DC', tooth=1., lump=1., ink=None, F=None, through=0., scale=1.):
    """Thick cotton paper. ink: dict(img, box, head(f) in cm along the line, soak, col, dry) paints what the picture (distance, place on the line) describes. Returns the material and its kit."""
    m, k = fresh(name, hi, rough=.92, spec=.10)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree; P = N('ShaderNodeTexCoord').outputs['Object']; im = image('fibres', cached('fibres', fibres))
    def tile(s, rot):
        t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; q = N('ShaderNodeMapping'); q.inputs['Scale'].default_value = (s, s, s); q.inputs['Rotation'].default_value = (0, 0, rot); K_(P, q.inputs[0]); K_(q.outputs[0], t.inputs[0]); return t.outputs[0]
    f1, f2 = tile(.42*scale, .3), tile(.155*scale, 1.4); big = noise(P, 1.1*scale, 4, .6); h = M('ADD', M('ADD', M('MULTIPLY', f1, .62), M('MULTIPLY', f2, .5)), M('MULTIPLY', big, .8*lump)); fib = M('ADD', M('MULTIPLY', f1, .65), M('MULTIPLY', f2, .35))
    c = mix_(rng(fib, .34, .60, 0, 1, True), lo, hi); nrm = bump(h, .85*tooth, .035/scale); K_(c, b.inputs['Base Color']); K_(nrm, b.inputs['Normal'])
    if ink: soaked(m, k, ink, F, P, c, h, fib)
    if through:
        o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def soaked(m, k, q, F, P, c, h, fib):
    """Ink on that paper: a wet glossy front, behind it the colour creeps into the hairs and dries dull."""
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; x0, x1, y0, y1 = q['box']; t = N('ShaderNodeTexImage'); t.image = image('ink', q['img']); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-x0/(x1-x0), -y0/(y1-y0), 0); mp.inputs['Scale'].default_value = (1/(x1-x0), 1/(y1-y0), 1); K_(P, mp.inputs[0]); K_(mp.outputs[0], t.inputs[0]); s = N('ShaderNodeSeparateColor'); K_(t.outputs[0], s.inputs[0]); d, u = s.outputs[0], s.outputs[1]
    v = N('ShaderNodeValue'); bake_value(m.node_tree, v.outputs[0].path_from_id('default_value'), F, [float(q['head'](f)) for f in F]); age = M('SUBTRACT', v.outputs[0], u); on = rng(age, 0., .06, 0, 1); crept = M('POWER', M('MAXIMUM', M('MULTIPLY', age, 1/q.get('slow', 9.)), 0.), .5, clamp=True); vein = noise(P, 5., 4, .75, 1.2)
    edge = M('ADD', M('MULTIPLY', crept, M('MULTIPLY', M('SUBTRACT', M('ADD', M('MULTIPLY', fib, 1.2), M('MULTIPLY', vein, .9)), .72), q.get('soak', .16))), .008); a = M('MULTIPLY', rng(M('SUBTRACT', d, edge), -.022, .018, 1, 0, True), on); wet = M('MULTIPLY', a, rng(age, q.get('dry', 5.), 0., 0, 1, True)); rim = rng(d, -.13, .0, 0, 1, True); pool = rng(M('ADD', noise(P, .8, 5, .65, .8), M('MULTIPLY', fib, .18)), .48, .78, 0, 1, True); deep = mix_(M('MINIMUM', M('ADD', M('MULTIPLY', rim, .55), M('MULTIPLY', pool, .8)), 1.), q.get('col', '#1C55EE'), q.get('col2', '#0A2BB0'))
    K_(mix_(a, c, deep), b.inputs['Base Color']); K_(M('SUBTRACT', .92, M('ADD', M('MULTIPLY', a, .30), M('MULTIPLY', wet, .56))), b.inputs['Roughness']); K_(M('ADD', .1, M('MULTIPLY', a, .35)), b.inputs['Specular IOR Level']); K_(M('MULTIPLY', wet, .9), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .05; nr = N('ShaderNodeBump'); nr.inputs['Distance'].default_value = .035; K_(M('SUBTRACT', .85, M('MULTIPLY', wet, .62)), nr.inputs['Strength']); K_(h, nr.inputs['Height']); K_(nr.outputs[0], b.inputs['Normal'])
def lint(n, box, mat, r=.0022, L=(.06, .35), seed=1, z=0., lift=.05, name='lint'):
    """Loose hairs that stand up from the sheet and throw their own small shadows."""
    g = np.random.default_rng(seed); parts = []; m, s = 9, 3; a = np.linspace(0, 2*math.pi, s, endpoint=False); V, Fc = [], []
    for i in range(n):
        l = g.uniform(*L); th = g.uniform(0, 6.28)+np.cumsum(g.normal(0, .32, m)); x = np.cumsum(np.stack([np.cos(th), np.sin(th)], 1)*l/m, 0)+[g.uniform(box[0], box[1]), g.uniform(box[2], box[3])]; hz = z+lift*l/.3*np.sin(np.linspace(0, math.pi*g.uniform(.5, 1.05), m))*g.uniform(.2, 1.)+r*.5; b = len(V); q = r*g.uniform(.6, 1.5)
        for j in range(m): nx, ny = -math.sin(th[j]), math.cos(th[j]); V += [(x[j, 0]+q*math.cos(e)*nx, x[j, 1]+q*math.cos(e)*ny, hz[j]+q*math.sin(e)) for e in a]
        Fc += [(b+j*s+e, b+j*s+(e+1) % s, b+(j+1)*s+(e+1) % s, b+(j+1)*s+e) for j in range(m-1) for e in range(s)]
    return mesh_obj(name, V, Fc, mat, True)
def field(name, X, Y, Z, mat, parent=None):
    """A surface over a grid, built fast. Rows from top to bottom."""
    n, m = X.shape; me = bpy.data.meshes.new(name); co = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); i = np.arange(n*m).reshape(n, m); Q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1).astype(np.int32); k = len(Q)//4; me.vertices.add(n*m); me.vertices.foreach_set('co', co.ravel()); me.loops.add(4*k); me.loops.foreach_set('vertex_index', Q); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, 4*k, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(k, bool)); me.materials.append(mat); me.update(calc_edges=True); return link(bpy.data.objects.new(name, me), parent)
def morph(o, X, Y, shapes, F):
    """Heights between which the surface goes: shapes = [(Z, fn(f) 0..1), ...], measured from the first form of the mesh."""
    o.shape_key_add(name='b'); kd = o.data.shape_keys; act = _rig._bag(kd)
    for i, (Z, fn) in enumerate(shapes):
        key = o.shape_key_add(name='k%d' % i); key.slider_min, key.slider_max = -2, 3; key.data.foreach_set('co', np.stack([X, Y, Z], -1).reshape(-1).astype(np.float32)); _rig.curve(act, kd, 'key_blocks["k%d"].value' % i, 0, list(F), [float(fn(f)) for f in F])
def pressed(d, depth, slope=.07, puff=.18):
    """Height of paper into which a form (signed distance d) was pressed: a rounded wall, and a soft swelling round it."""
    u = np.clip((d+slope*.5)/slope, 0, 1); w = u*u*(3-2*u); return -depth*(1-w)+depth*puff*np.exp(-np.maximum(d, 0)/.16)*w
def solid_line(name, P, r, h, mat, bevel=.04, seg=5, parent=None, z0=0., caps=True):
    """A stroke of the mark as a flat solid with round ends and eased edges, lying on z0: outline from the true middle line."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); a0 = math.atan2(T[-1, 1], T[-1, 0]); a1 = math.atan2(-T[0, 1], -T[0, 0]); e = np.linspace(math.pi/2, -math.pi/2, 17)[1:-1]
    def ring(q): return np.vstack([P+N*q, [P[-1]+q*np.array([math.cos(a0+t), math.sin(a0+t)]) for t in e], (P-N*q)[::-1], [P[0]+q*np.array([math.cos(a1+t), math.sin(a1+t)]) for t in e]])
    L_ = [np.c_[ring(r), np.full(2*len(P)+30, z0)]]
    for t in np.linspace(0, math.pi/2, seg+1): L_.append(np.c_[ring(r-bevel*(1-math.cos(t))), np.full(2*len(P)+30, z0+h-bevel+bevel*math.sin(t))])
    n = 2*len(P)+30; V = np.vstack(L_); F = [(i*n+(j+1) % n, i*n+j, (i+1)*n+j, (i+1)*n+(j+1) % n) for i in range(len(L_)-1) for j in range(n)]; b = (len(L_)-1)*n; k = len(P); c = len(e)          # the top: strips across the stroke, fans at the ends
    top = [(b+i, b+2*k+c-1-i, b+2*k+c-2-i, b+i+1) for i in range(k-1)]+[tuple([b+k-1]+[b+k+c]+[b+k+j for j in range(c)][::-1])]+[tuple([b+2*k+c-1]+[b+0]+[b+2*k+c+j for j in range(c)][::-1])]
    o = mesh_obj(name, V, F+top, mat, True, parent); m = o.modifiers.new('n', 'WEIGHTED_NORMAL') if False else None; return o
def head_on(fn_up=None): return Vector((0, 1, 0))
def level(k, up=(0, 1, 0)):
    """The picture's 'up' is a direction on the sheet, not the sky: safe when looking straight down."""
    d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector(up); k['up'] = tuple((u-d*u.dot(d)).normalized()); return k

def room_(y=16., z=-.4, w=60., back_='#1F5BEA'):
    """Electric blue behind the sheet: a table that goes over into a wall, so that no picture ends in an empty sky."""
    m = principled('m-room', back_, rough=.95, spec=.05, emit=.30, emit_hex=back_); r = 5.; a = np.linspace(0, math.pi/2, 12); P = [(-w, z)]+[(y-r+r*math.sin(t), z+r-r*math.cos(t)) for t in a]+[(y, z+90.)]; V = [(x, p, q) for x in (-w, w) for p, q in P]; n = len(P); o = mesh_obj('room', V, [(i, i+1, n+i+1, n+i) for i in range(n-1)][::1], m, True); o.visible_shadow = False; return o

def blue_far(hex_='#1F5BEA', k=.85):
    """Where the lens looks past everything there is electric blue; the light of the sky stays what it is."""
    nt = bpy.context.scene.world.node_tree; bg = next(q for q in nt.nodes if q.type == 'BACKGROUND'); N, K_ = nt.nodes.new, nt.links.new; b = N('ShaderNodeBackground'); b.inputs[0].default_value = (*lin(hex_), 1); b.inputs[1].default_value = k; m = N('ShaderNodeMixShader'); K_(N('ShaderNodeLightPath').outputs['Is Camera Ray'], m.inputs[0]); K_(bg.outputs[0], m.inputs[1]); K_(b.outputs[0], m.inputs[2]); K_(m.outputs[0], next(q for q in nt.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
