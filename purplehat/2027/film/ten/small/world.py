"""Everything the sets of "It starts small." share: photographed skies and surfaces, scanned things (Poly Haven, CC0), water, dust, light in the air. 1 unit = 1 m."""
import sys, os, math, time
import numpy as np, bpy
from ten.kit import *
from phe3d import grade as G
from phe3d.core import *
from mathutils import Vector, Matrix
smooth01 = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
def np_mesh(name, V, Q, mats, uv=None, smooth=False, mi=None, col=None):
    """Quads (n, 4) or triangles (n, 3) straight from arrays."""
    V = np.asarray(V, np.float32); Q = np.asarray(Q, np.int32); me = bpy.data.meshes.new(name); k = Q.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, k, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(Q), smooth))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats] if mats is not None else []): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    if uv is not None: u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if col is not None: a = me.attributes.new('tint', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.asarray(col, np.float32))
    me.update(calc_edges=True); return link(bpy.data.objects.new(name, me))
def nodes_of(m): nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); return nt, b, (lambda t, **k: (lambda n: ([setattr(n, a, v) for a, v in k.items()], n)[1])(nt.nodes.new(t))), nt.links.new
def boxes(C, S, Z0, Z1, N=None, lean=None):
    """Upright blocks. C centres (n, 2), S half sizes (n, 2), Z0 floor, Z1 roof; N: the up direction of each (n, 3), P: where it stands (n, 3). Gives V, Q, UV in metres, roof flag."""
    n = len(C); sx, sy = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1]); L = np.zeros((n, 8, 3)); h = Z1-Z0
    for k in range(4): L[:, k, 0] = L[:, k+4, 0] = sx[k]*S[:, 0]; L[:, k, 1] = L[:, k+4, 1] = sy[k]*S[:, 1]; L[:, k+4, 2] = h
    if N is None: V = L.copy()
    else: X = np.cross(np.tile([0, 1., 0], (n, 1)), N); X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(N, X); V = L[..., 0:1]*X[:, None]+L[..., 1:2]*Y[:, None]+L[..., 2:3]*N[:, None]
    V[..., 0] += C[:, 0:1]; V[..., 1] += C[:, 1:2]; V[..., 2] += Z0[:, None]; b = (np.arange(n)*8)[:, None]; Q, U, R = [], [], []
    for a, c, w in ((0, 1, S[:, 0]), (1, 2, S[:, 1]), (2, 3, S[:, 0]), (3, 0, S[:, 1])): Q.append(b+np.array([a, c, c+4, a+4])); z = np.zeros(n); U.append(np.stack([np.stack([z, z], 1), np.stack([2*w, z], 1), np.stack([2*w, h], 1), np.stack([z, h], 1)], 1)); R.append(np.zeros(n))
    Q.append(b+np.array([4, 5, 6, 7])); U.append(np.zeros((n, 4, 2))-5); R.append(np.ones(n)); return V.reshape(-1, 3), np.concatenate(Q), np.concatenate(U), np.concatenate(R)
def facade(name, wall, glass, floor=3.6, col=3.2, win=.62, lit=0., lit_hex='#FFC46B', rough=.5, lit_part=.0):
    """Walls with rows of windows, drawn from metres (UV), a different tone for each house."""
    m = principled(name, wall, rough=rough, spec=.35)
    if m.get('done'): return m
    m['done'] = 1; nt, b, N, K = nodes_of(m); uv = N('ShaderNodeUVMap'); sp = N('ShaderNodeSeparateXYZ'); K(uv.outputs[0], sp.inputs[0])
    def M(op, a, c=None): n = N('ShaderNodeMath', operation=op); (K(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)); (c is not None) and (K(c, n.inputs[1]) if not isinstance(c, (int, float)) else setattr(n.inputs[1], 'default_value', c)); return n.outputs[0]
    fu, fv = M('FRACT', M('DIVIDE', sp.outputs[0], col)), M('FRACT', M('DIVIDE', sp.outputs[1], floor)); wx = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', fu, .5)), win/2); wy = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', fv, .52)), win/2+.04); w = M('MULTIPLY', M('MULTIPLY', wx, wy), M('GREATER_THAN', sp.outputs[1], 0.))
    cell = N('ShaderNodeCombineXYZ'); K(M('FLOOR', M('DIVIDE', sp.outputs[0], col)), cell.inputs[0]); K(M('FLOOR', M('DIVIDE', sp.outputs[1], floor)), cell.inputs[1]); t = N('ShaderNodeAttribute', attribute_name='tint'); K(M('MULTIPLY', t.outputs['Fac'], 977.), cell.inputs[2]); wn = N('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); K(cell.outputs[0], wn.inputs['Vector'])
    mx = N('ShaderNodeMix', data_type='RGBA'); K(w, mx.inputs['Factor']); hv = N('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = (*lin(wall), 1); K(M('ADD', .80, M('MULTIPLY', t.outputs['Fac'], .32)), hv.inputs['Value']); K(hv.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin(glass), 1); K(mx.outputs[2], b.inputs['Base Color']); K(M('SUBTRACT', rough, M('MULTIPLY', w, rough-.12)), b.inputs['Roughness'])
    if lit: b.inputs['Emission Color'].default_value = (*lin(lit_hex), 1); K(M('MULTIPLY', M('MULTIPLY', w, M('LESS_THAN', wn.outputs['Value'], lit_part)), M('MULTIPLY', lit, M('ADD', .35, M('MULTIPLY', M('FRACT', M('MULTIPLY', wn.outputs['Value'], 91.7)), 1.3)))), b.inputs['Emission Strength'])
    return m
def haze(m, hex_, D, start=0., most=.94):
    """Air between the lens and the thing: the farther, the more of the sky's colour. Works with blur and motion."""
    nt = m.node_tree
    if m.get('air'): return m
    m['air'] = 1; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; N = lambda t, **k: (lambda n: ([setattr(n, a, v) for a, v in k.items()], n)[1])(nt.nodes.new(t)); K = nt.links.new
    cd = N('ShaderNodeCameraData'); a = N('ShaderNodeMath', operation='SUBTRACT'); K(cd.outputs['View Distance'], a.inputs[0]); a.inputs[1].default_value = start; b = N('ShaderNodeMath', operation='MULTIPLY'); K(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = -1./D; c = N('ShaderNodeMath', operation='EXPONENT'); K(b.outputs[0], c.inputs[0]); d = N('ShaderNodeMath', operation='SUBTRACT', use_clamp=True); d.inputs[0].default_value = 1.; K(c.outputs[0], d.inputs[1]); e = N('ShaderNodeMath', operation='MULTIPLY'); K(d.outputs[0], e.inputs[0]); e.inputs[1].default_value = most
    lp = N('ShaderNodeLightPath'); f = N('ShaderNodeMath', operation='MULTIPLY'); K(e.outputs[0], f.inputs[0]); K(lp.outputs['Is Camera Ray'], f.inputs[1]); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*lin(hex_), 1); em.inputs[1].default_value = 1.; mx = N('ShaderNodeMixShader'); K(f.outputs[0], mx.inputs[0]); K(src, mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], out.inputs[0]); return m
def rays(A, uv, k=.5, reach=.9, thr=.8, tint=(1., .86, .66), tall=1.):
    """Light that hangs in the air: what is bright near the sun is drawn out away from it (linear light in, linear light out)."""
    import cv2; h, w = A.shape[:2]; sw, sh = 270, int(270*h/w); L = A.max(2); m = cv2.resize(np.minimum(np.maximum(L-thr, 0), 2.5), (sw, sh), interpolation=cv2.INTER_AREA); cx, cy = uv[0]*sw, uv[1]*sh; Y, X = np.mgrid[0:sh, 0:sw].astype(np.float32); m = m*np.exp(-(np.hypot(X-cx, (Y-cy))/(sw*.75))**2); q = reach/40
    for _ in range(7): z = 1+q; M = np.float32([[z, 0, (1-z)*cx], [0, z, (1-z)*cy]]); m = .5*(m+cv2.warpAffine(m, M, (sw, sh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)); q *= 2
    r = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC); return A+np.maximum(r, 0)[..., None]*k*np.float32(tint)
def flare(A, uv, k=1., tint=(1., .74, .42)):
    """The sun in the glass: a veil, a star of six thin points, and a faint chain of ghosts through the middle."""
    h, w = A.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); x, y = X/w*1.-uv[0], (Y/h-uv[1])*h/w; r = np.hypot(x, y)+1e-4; a = np.arctan2(y, x); v = .10*np.exp(-r/.30)+.22*np.exp(-(r/.055)**1.2)+.9*np.exp(-(r/.013)**2); st = sum(np.abs(np.cos(a-math.pi*i/6-.22))**420 for i in (0, 2, 4)); v += .20*st*np.exp(-r/.13); o = np.float32(tint)*v[..., None]
    for f, s, c in ((.55, .030, (.35, .55, 1.)), (1.35, .055, (.9, .55, .25)), (1.62, .022, (.3, .6, 1.)), (2.05, .085, (.5, .45, .9))): gx, gy = x-f*(.5-uv[0]), y-f*(.5-uv[1])*h/w; q = np.hypot(gx, gy); o += np.float32(c)*(.018*np.clip((s-q)/(.10*s)+.5, 0, 1)*(.55+.45*np.clip(q/s, 0, 1)**3))[..., None]
    return A+o*k
def rgb8(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)/255

"""Real things: photographed skies, surfaces and scanned objects from Poly Haven (CC0). 1 unit = 1 m."""
PH = '/opt/phe/cache/ph/'
def hdri(i, res='4k', rot=0., k=1., cam_k=None):
    import glob; w = bpy.data.worlds.new('hdri'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes.new; K = nt.links.new; bg = nt.nodes['Background']; e = N('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(glob.glob(PH+'hdri/%s_%s.*' % (i, res))[0]); m = N('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, 0, math.radians(rot)); t = N('ShaderNodeTexCoord'); K(t.outputs['Generated'], m.inputs[0]); K(m.outputs[0], e.inputs[0]); K(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k
    if cam_k is not None: lp = N('ShaderNodeLightPath'); b2 = N('ShaderNodeBackground'); K(e.outputs[0], b2.inputs[0]); b2.inputs[1].default_value = cam_k; mx = N('ShaderNodeMixShader'); K(lp.outputs['Is Camera Ray'], mx.inputs[0]); K(bg.outputs[0], mx.inputs[1]); K(b2.outputs[0], mx.inputs[2]); K(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD').inputs[0])
    return e
def level(i, res='4k'):
    """How bright that sky is in the middle (upper half, without the sun), so that every sky can be set to the same exposure."""
    import cv2, glob; A = cv2.imread(glob.glob(PH+'hdri/%s_%s.*' % (i, res))[0], cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32); A = cv2.resize(A, (512, 256), interpolation=cv2.INTER_AREA); return float(np.median(A[20:122].max(2)))
def sun_in(i, res='4k', rot=0.):
    """Where the sun stands in that sky: direction the light travels."""
    import cv2, glob; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; A = cv2.imread(glob.glob(PH+'hdri/%s_%s.*' % (i, res))[0], cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32); h, w = A.shape[:2]; L = cv2.GaussianBlur(np.minimum(A.max(2), 1e5), (0, 0), 6); y, x = np.unravel_index(L[:h//2].argmax(), (h//2, w)); el = math.pi*(.5-y/h); u = (x+.5)/w; az = -(u*2*math.pi)+math.pi*1.; a = az-math.radians(rot); p = np.array([math.cos(el)*math.cos(a), math.cos(el)*math.sin(a), math.sin(el)]); return -p, float(A[y, x].max()), (math.degrees(el), math.degrees(a) % 360)
def img(p, data=False): im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
def pbr(name, i, res='4k', size=2.5, nor=1., rough=1., tint=None, coords='uv', disp=0.):
    """A photographed surface, size metres to the tile."""
    import glob; m = principled(name, '#808080', rough=.8, spec=.4); nt, b, N, K = nodes_of(m); t = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); K(t.outputs['Object' if coords == 'object' else 'UV'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1/size,)*3
    def T(k, data): f = glob.glob(PH+'tex/%s/%s_%s.*' % (i, k, res)); n = N('ShaderNodeTexImage') if f else None; (n is not None) and (setattr(n, 'image', img(f[0], data)), K(mp.outputs[0], n.inputs[0])); return n
    d, n, r = T('Diffuse', False), T('nor_gl', True), T('Rough', True); c = d.outputs[0]
    if tint: h = N('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = tint; K(c, h.inputs['Color']); c = h.outputs[0]
    K(c, b.inputs['Base Color'])
    if r: K(r.outputs[0], b.inputs['Roughness'])
    if n: q = N('ShaderNodeNormalMap'); q.inputs[0].default_value = nor; K(n.outputs[0], q.inputs[1]); K(q.outputs[0], b.inputs['Normal'])
    return m
def model(i, want=lambda n: True):
    """The objects of a scan, not yet in the scene: {name: object}."""
    p = PH+'model/%s/%s.blend' % (i, i)
    with bpy.data.libraries.load(p) as (a, b): b.objects = [o for o in a.objects if want(o)]
    for im in bpy.data.images:
        if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)): q = PH+'model/%s/textures/%s' % (i, os.path.basename(im.filepath.replace('\\', '/'))); os.path.exists(q) and setattr(im, 'filepath', q)
    return {o.name: o for o in b.objects if o and o.type == 'MESH'}

def sun_at(cam, d):
    """The sun's place in the picture (x, y in 0..1), also when it is outside of it; None behind the lens."""
    bpy.context.view_layer.update(); return sun_uv(cam, d)
def motes(n, box, size, hex_='#FFE7C4', k=6., seed=3, name='mote'):
    """Dust in the light: points of a tenth of a millimetre to a few millimetres that the sun catches."""
    g = np.random.default_rng(seed); P = np.stack([g.uniform(a, b, n) for a, b in box], 1); s = size[0]+(size[1]-size[0])*g.random(n)**4; V0 = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]); T0 = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); o = np_mesh(name, (P[:, None]+V0[None]*s[:, None, None]).reshape(-1, 3), (T0[None]+np.arange(n)[:, None, None]*6).reshape(-1, 3), emission(name, hex_, k)); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; return o
def water(name='water', deep='#010D12', crest='#07535B', glow='#1FA6A0', k=.10, foam_hex=(.80, .85, .88), scale=1.):
    """Sea water with foam. The mesh brings 'foam' and 'crest' (0..1, per point). Foam is lace: a net of bubbles whose holes close where there is more of it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = lambda t, **a: (lambda n: ([setattr(n, x, v) for x, v in a.items()], n)[1])(nt.nodes.new(t)); K = nt.links.new; out = N('ShaderNodeOutputMaterial'); A = lambda a: N('ShaderNodeAttribute', attribute_name=a).outputs['Fac']; tc = N('ShaderNodeTexCoord')
    def put_in(q, i, v): K(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v)
    def rng(v, a, b_, c, e): q = N('ShaderNodeMapRange', clamp=True); K(v, q.inputs[0]); [setattr(q.inputs[i+1], 'default_value', x) for i, x in enumerate((a, b_, c, e))]; return q.outputs[0]
    def ma(op, *v): q = N('ShaderNodeMath', operation=op); [put_in(q, i, x) for i, x in enumerate(v)]; return q.outputs[0]
    def mixc(f, a, c): q = N('ShaderNodeMix', data_type='RGBA'); K(f, q.inputs['Factor']); q.inputs[6].default_value, q.inputs[7].default_value = (*lin(a), 1), (*lin(c), 1); return q.outputs[2]
    def nz(sc_, det=5, dist=.7, ro=.55, vec=None): q = N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc_/scale; q.inputs['Detail'].default_value = det; q.inputs['Distortion'].default_value = dist; q.inputs['Roughness'].default_value = ro; K(vec or tc.outputs['Object'], q.inputs['Vector']); return q
    w = N('ShaderNodeBsdfPrincipled'); w.inputs['Roughness'].default_value = .045; w.inputs['IOR'].default_value = 1.34; cr = ma('POWER', A('crest'), 2.); K(mixc(cr, deep, crest), w.inputs['Base Color']); w.inputs['Emission Strength'].default_value = k; K(mixc(cr, '#000406', glow), w.inputs['Emission Color']); bn = None
    for sc_, st in ((.55, .30), (1.6, .30), (5.5, .22), (19., .13)): q = nz(sc_); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = .5*scale/sc_; K(q.outputs[0], bp.inputs['Height']); (bn is not None) and K(bn.outputs[0], bp.inputs['Normal']); bn = bp
    K(bn.outputs[0], w.inputs['Normal'])
    # the net: cells of three sizes, bent by noise so that no cell is a cell
    bend = nz(1.1, 6, 1.2, .62); wv = N('ShaderNodeVectorMath', operation='SCALE'); sb = N('ShaderNodeVectorMath', operation='SUBTRACT'); K(bend.outputs['Color'], sb.inputs[0]); sb.inputs[1].default_value = (.5, .5, .5); K(sb.outputs[0], wv.inputs[0]); wv.inputs['Scale'].default_value = 1.5*scale; ad = N('ShaderNodeVectorMath', operation='ADD'); K(tc.outputs['Object'], ad.inputs[0]); K(wv.outputs[0], ad.inputs[1]); fo = A('foam'); M_ = []
    for sc_, wd in ((.42, 1.), (1.5, .9), (5.2, .8)):
        v = N('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = sc_/scale; K(ad.outputs[0], v.inputs['Vector']); M_.append(rng(ma('SUBTRACT', ma('MULTIPLY', fo, .47*wd), ma('MULTIPLY', v.outputs['Distance'], 1.15)), -.06, .13, 0., 1.))
    patch = rng(ma('ADD', ma('MULTIPLY', fo, 1.25), ma('SUBTRACT', nz(.7, 9, 1.6, .72).outputs[0], .5)), .30, .72, 0., 1.); lace = ma('MULTIPLY', ma('ADD', ma('MULTIPLY', M_[0], .40), ma('MULTIPLY', ma('MAXIMUM', M_[1], ma('MULTIPLY', M_[2], .75)), .72)), patch); full = rng(fo, .92, 1.2, 0., .45); cov = ma('MINIMUM', ma('ADD', lace, ma('MULTIPLY', full, nz(2.6, 9, 1.2, .75).outputs[0])), .94)
    f = N('ShaderNodeBsdfPrincipled'); f.inputs['Base Color'].default_value = (*foam_hex, 1); f.inputs['Roughness'].default_value = .85; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .12*scale; K(ma('ADD', cov, ma('MULTIPLY', nz(9., 8, .6, .7).outputs[0], .5)), bp.inputs['Height']); K(bp.outputs[0], f.inputs['Normal']); s = N('ShaderNodeMixShader'); K(rng(cov, .10, .80, 0., .96), s.inputs[0]); K(w.outputs[0], s.inputs[1]); K(f.outputs[0], s.inputs[2]); K(s.outputs[0], out.inputs[0]); return m
"""Things that turn to dust and come back. Every grain knows its place on the thing, its colour and the moment it lets go."""
from PIL import Image as PI
def vnoise(P, f, seed=0):
    """Smooth noise in space, quick enough for a million points."""
    g = np.random.default_rng(seed); T = g.random((64, 64, 64)).astype(np.float32); q = P*f; i = np.floor(q).astype(int); a = q-i; a = a*a*(3-2*a); o = 0.
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): o = o+T[(i[:, 0]+x) % 64, (i[:, 1]+y) % 64, (i[:, 2]+z) % 64]*(a[:, 0] if x else 1-a[:, 0])*(a[:, 1] if y else 1-a[:, 1])*(a[:, 2] if z else 1-a[:, 2])
    return o
def curl(P, f, seed=0):
    """A wind without sources: whirls that never pile up."""
    e = .35/f; n = [lambda Q, s=s: vnoise(Q, f, seed+s)+.5*vnoise(Q, f*2.1, seed+s+7) for s in (1, 2, 3)]; X, Y, Z = np.eye(3)*e; d = lambda k, v: (n[k](P+v)-n[k](P-v))/(2*e); return np.stack([d(2, Y)-d(1, Z), d(0, Z)-d(2, X), d(1, X)-d(0, Y)], 1)/f
def grains(ob, M, n, seed=0):
    """n points on the thing: place in the world, normal, colour from its own photograph."""
    g = np.random.default_rng(seed); me = ob.data; me.calc_loop_triangles(); k = len(me.loop_triangles); T, L = np.zeros(k*3, np.int32), np.zeros(k*3, np.int32); me.loop_triangles.foreach_get('vertices', T); me.loop_triangles.foreach_get('loops', L); V = np.zeros(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)@np.array(M.to_3x3()).T+np.array(M.translation); T, L = T.reshape(-1, 3), L.reshape(-1, 3); P = V[T]; c = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); A = np.linalg.norm(c, axis=1); i = g.choice(k, n, p=A/A.sum()); u, v = g.random(n), g.random(n); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]; w = np.stack([1-u-v, u, v], 1); X = (P[i]*w[..., None]).sum(1); N = c[i]/np.maximum(A[i], 1e-9)[:, None]; col = np.full((n, 3), .4, np.float32)
    if me.uv_layers.active:
        U = np.zeros(len(me.loops)*2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); q = (U.reshape(-1, 2)[L[i]]*w[..., None]).sum(1); im = next((n_.image for m in me.materials if m for n_ in m.node_tree.nodes if n_.type == 'TEX_IMAGE' and n_.image and 'diff' in n_.image.name.lower()), None)
        if im is not None: t = np.asarray(PI.open(bpy.path.abspath(im.filepath)).convert('RGB'), np.float32)/255; h, w_ = t.shape[:2]; col = t[((1-q[:, 1] % 1)*(h-1)).astype(int), ((q[:, 0] % 1)*(w_-1)).astype(int)]; col = np.where(col <= .04045, col/12.92, ((col+.055)/1.055)**2.4)
    return X, N, col, A.sum()
def cloud(name, P, R, C, E=None, rough=.9):
    """A cloud of real little balls: place, radius, colour, own light."""
    pc = bpy.data.pointclouds.new(name); pc.resize(len(P)) if hasattr(pc, 'resize') else None; a = pc.attributes; (a.get('position') or a.new('position', 'FLOAT_VECTOR', 'POINT')).data.foreach_set('vector', np.float32(P).ravel()); (a.get('radius') or a.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', np.float32(R)); q = a.new('tone', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', np.float32(np.c_[C, np.ones(len(C))]).ravel()); e = a.new('own', 'FLOAT', 'POINT'); e.data.foreach_set('value', np.float32(np.zeros(len(P)) if E is None else E))
    m = principled('dustm', '#808080', rough=rough, spec=.2); nt, b, N, K = nodes_of(m)
    if not m.get('done'): m['done'] = 1; t = N('ShaderNodeAttribute', attribute_name='tone'); K(t.outputs['Color'], b.inputs['Base Color']); o = N('ShaderNodeAttribute', attribute_name='own'); K(o.outputs['Fac'], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*lin('#FF8A2B'), 1)
    pc.materials.append(m); return link(bpy.data.objects.new(name, pc))
def dissolve(ob, front, T, soft=.0, hot='#FF7A1E', cell=.16):
    """The part of the thing the front has passed is gone; its edge glows. front(P) -> when each point goes."""
    me = ob.data; V = np.zeros(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); M = ob.matrix_world; W = V.reshape(-1, 3)@np.array(M.to_3x3()).T+np.array(M.translation); at = me.attributes.new('go', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.float32(front(W)-T))
    for m in me.materials:
        if m is None or m.get('gone'): continue
        m['gone'] = 1; nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links); src = out.inputs[0].links[0].from_socket; N = lambda t, **a: (lambda n: ([setattr(n, x, v) for x, v in a.items()], n)[1])(nt.nodes.new(t)); K = nt.links.new; a = N('ShaderNodeAttribute', attribute_name='go'); g = N('ShaderNodeNewGeometry'); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1/cell; z.inputs['Detail'].default_value = 6; z.inputs['Roughness'].default_value = .75; K(g.outputs['Position'], z.inputs['Vector']); s = N('ShaderNodeMath', operation='MULTIPLY_ADD'); K(z.outputs[0], s.inputs[0]); s.inputs[1].default_value = 2.4; s.inputs[2].default_value = -1.2; d = N('ShaderNodeMath', operation='ADD'); K(a.outputs['Fac'], d.inputs[0]); K(s.outputs[0], d.inputs[1]); gt = N('ShaderNodeMath', operation='GREATER_THAN'); K(d.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0.
        r = N('ShaderNodeMapRange', clamp=True); K(d.outputs[0], r.inputs[0]); [setattr(r.inputs[i+1], 'default_value', x) for i, x in enumerate((0., .55, 1., 0.))]; pw = N('ShaderNodeMath', operation='POWER'); K(r.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 2.; em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*lin(hot), 1); em.inputs[1].default_value = 7.; mx = N('ShaderNodeMixShader'); K(pw.outputs[0], mx.inputs[0]); K(src, mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); tr = N('ShaderNodeBsdfTransparent'); y = N('ShaderNodeMixShader'); K(gt.outputs[0], y.inputs[0]); K(tr.outputs[0], y.inputs[1]); K(mx.outputs[0], y.inputs[2]); K(y.outputs[0], out.inputs[0])

CACHE = '/opt/phe/cache/small/'; os.makedirs(CACHE, exist_ok=True)
def ss(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def put_at(o, P):
    """New places for the points of a mesh that stays the same otherwise."""
    o.data.vertices.foreach_set('co', np.float32(P).ravel()); o.data.update()

def pane(m, tint='#EAF2FF', rough=.02):
    """Glass that costs nothing: seen through, with the reflections of real glass."""
    nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); a, b, x, f = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'); a.inputs[0].default_value = (*lin(tint), 1); b.inputs['Roughness'].default_value = rough; f.inputs[0].default_value = 1.45; K(f.outputs[0], x.inputs[0]); K(a.outputs[0], x.inputs[1]); K(b.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def fast(cam, f): bpy.context.scene.frame_set(f); return cam.matrix_world.copy()

def facing(u, azimuth, res=None):
    """How far a sky has to be turned so that its column u (0 to 1 from the left) stands at this azimuth (degrees, 0 = +x, 90 = +y)."""
    return 180-360*u-azimuth
HARD = dict(ev=0., bloom=.018, thr=2.2, halo=0., vig=.12, contrast=1.24, sat=1.05, lilac=0, deep=5., ink=.010, grain_amt=.013, ca=.15)
def crisp(A, k=.38, clarity=.14):
    """The opposite of a dreamy lens: edges and local contrast a little stronger, worked out on the light itself."""
    import cv2; h = A.shape[0]/1920.; L = np.log(np.maximum(A.max(2), 1e-4)).astype(np.float32); d = k*np.clip(L-cv2.GaussianBlur(L, (0, 0), max(.6, 1.15*h)), -.5, .5)+clarity*np.clip(L-cv2.GaussianBlur(L, (0, 0), 22*h), -1., 1.); return A*np.exp(d)[..., None]

def bake_all():
    """Every modifier worked out once and for all: as live ones they are worked out again for every picture."""
    dg = bpy.context.evaluated_depsgraph_get(); done = {}
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not len(o.modifiers): continue
        k = (o.data.name, tuple((m.type, getattr(m, 'levels', 0), getattr(m, 'thickness', 0), getattr(m, 'split_angle', 0)) for m in o.modifiers))
        if k not in done: done[k] = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        o.modifiers.clear(); o.data = done[k]
def salt(size=3.2, lo=.12, hi=.50):
    """White cracked salt: the cracks of the photographed mud, without its colour."""
    m = pbr('salt', 'mud_cracked_dry_03', '4k', size, 1.0); nt, b, N, K = nodes_of(m); s = b.inputs['Base Color'].links[0].from_socket; g, r, x = N('ShaderNodeRGBToBW'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); x.data_type = 'RGBA'; K(s, g.inputs[0]); K(g.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = .12, .55; K(r.outputs[0], x.inputs['Factor']); x.inputs[6].default_value = (lo*.96, lo*.98, lo*1.04, 1); x.inputs[7].default_value = (hi*.985, hi, hi*1.02, 1); K(x.outputs[2], b.inputs['Base Color']); return m
