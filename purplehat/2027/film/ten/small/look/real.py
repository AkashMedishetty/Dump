"""Real things: photographed skies, surfaces and scanned objects from Poly Haven (CC0). 1 unit = 1 m."""
from base import *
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
def lacquer(name='lacquer', hex_='#0F3FD8', dust=.0, reflect=None):
    """The dot: car paint in electric blue, three coats, with the fine scratches of something that has travelled, and a little dust."""
    m = principled(name, hex_, rough=.30, coat=1., coat_rough=.02, spec=.55, metal=.0); nt, b, N, K = nodes_of(m); t = N('ShaderNodeTexCoord').outputs['Object']
    def noise(s, d=6, r=.6): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; K(t, n.inputs['Vector']); return n.outputs[0]
    def rng(v, a, b_, c, d): n = N('ShaderNodeMapRange', clamp=True); K(v, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, b_, c, d; return n.outputs[0]
    K(rng(noise(3.1, 8, .7), .40, .80, .004, .055), b.inputs['Coat Roughness'])
    fl = N('ShaderNodeTexVoronoi'); fl.inputs['Scale'].default_value = 420.; K(t, fl.inputs['Vector']); mx = N('ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*lin(hex_), 1); mx.inputs[7].default_value = (*lin('#3D76FF'), 1); K(rng(fl.outputs['Color'], .72, 1., 0., .75), mx.inputs['Factor']); col = mx.outputs[2]
    if dust: g = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); K(g.outputs['Normal'], sp.inputs[0]); d = N('ShaderNodeMath', operation='MULTIPLY'); K(rng(noise(2.3, 9, .72), .44, .70, 0., 1.), d.inputs[0]); d.inputs[1].default_value = dust; m2 = N('ShaderNodeMix', data_type='RGBA'); K(d.outputs[0], m2.inputs['Factor']); K(col, m2.inputs[6]); m2.inputs[7].default_value = (*lin('#B08A66'), 1); col = m2.outputs[2]; a = N('ShaderNodeMath', operation='SUBTRACT'); a.inputs[0].default_value = 1.; K(d.outputs[0], a.inputs[1]); K(a.outputs[0], b.inputs['Coat Weight'])
    K(col, b.inputs['Base Color']); sc = N('ShaderNodeTexNoise'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (90, 3, 3); mp.inputs['Rotation'].default_value = (.3, .6, .2); K(t, mp.inputs[0]); K(mp.outputs[0], sc.inputs['Vector']); sc.inputs['Detail'].default_value = 3; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .012; bp.inputs['Distance'].default_value = .01; K(sc.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Coat Normal']); return m

def sun_at(cam, d):
    """The sun's place in the picture (x, y in 0..1), also when it is outside of it; None behind the lens."""
    bpy.context.view_layer.update(); return sun_uv(cam, d)
def motes(n, box, size, hex_='#FFE7C4', k=6., seed=3, name='mote'):
    """Dust in the light: points of a tenth of a millimetre to a few millimetres that the sun catches."""
    g = np.random.default_rng(seed); P = np.stack([g.uniform(a, b, n) for a, b in box], 1); s = size[0]+(size[1]-size[0])*g.random(n)**4; V0 = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]); T0 = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); o = np_mesh(name, (P[:, None]+V0[None]*s[:, None, None]).reshape(-1, 3), (T0[None]+np.arange(n)[:, None, None]*6).reshape(-1, 3), emission(name, hex_, k)); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; return o
def water(name='water', deep='#010D12', crest='#07535B', glow='#1FA6A0', k=.10, foam_hex=(.80, .85, .88), scale=1.):
    """Sea water with foam. The mesh brings 'foam' and 'crest' (0..1, per point)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = lambda t, **a: (lambda n: ([setattr(n, x, v) for x, v in a.items()], n)[1])(nt.nodes.new(t)); K = nt.links.new; out = N('ShaderNodeOutputMaterial'); A = lambda a: N('ShaderNodeAttribute', attribute_name=a).outputs['Fac']; tc = N('ShaderNodeTexCoord')
    def rng(v, a, b_, c, e): q = N('ShaderNodeMapRange', clamp=True); K(v, q.inputs[0]); [setattr(q.inputs[i+1], 'default_value', x) for i, x in enumerate((a, b_, c, e))]; return q.outputs[0]
    def mixc(f, a, c): q = N('ShaderNodeMix', data_type='RGBA'); K(f, q.inputs['Factor']); q.inputs[6].default_value, q.inputs[7].default_value = (*lin(a), 1), (*lin(c), 1); return q.outputs[2]
    w = N('ShaderNodeBsdfPrincipled'); w.inputs['Roughness'].default_value = .05; w.inputs['IOR'].default_value = 1.34; K(mixc(A('crest'), deep, crest), w.inputs['Base Color']); w.inputs['Emission Strength'].default_value = k; K(mixc(A('crest'), '#000406', glow), w.inputs['Emission Color']); bn = None
    for sc_, st in ((1.6, .24), (5.5, .18), (19., .12)):
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = sc_/scale; nz.inputs['Detail'].default_value = 5; nz.inputs['Distortion'].default_value = .7; K(tc.outputs['Object'], nz.inputs['Vector']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = .5*scale/sc_; K(nz.outputs[0], bp.inputs['Height']); (bn is not None) and K(bn.outputs[0], bp.inputs['Normal']); bn = bp
    K(bn.outputs[0], w.inputs['Normal']); f = N('ShaderNodeBsdfPrincipled'); f.inputs['Base Color'].default_value = (*foam_hex, 1); f.inputs['Roughness'].default_value = .75; z = []
    for sc_, d_, wg in ((.9, 9, 1.), (4.2, 8, .6)): nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = sc_/scale; nz.inputs['Detail'].default_value = d_; nz.inputs['Roughness'].default_value = .72; nz.inputs['Distortion'].default_value = 1.6; K(tc.outputs['Object'], nz.inputs['Vector']); q = N('ShaderNodeMath', operation='MULTIPLY'); K(nz.outputs[0], q.inputs[0]); q.inputs[1].default_value = wg; z.append(q)
    ad = N('ShaderNodeMath', operation='ADD'); K(z[0].outputs[0], ad.inputs[0]); K(z[1].outputs[0], ad.inputs[1]); th = N('ShaderNodeMath', operation='ADD'); K(rng(A('foam'), 0., 1., -.62, .78), th.inputs[0]); K(ad.outputs[0], th.inputs[1]); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .06*scale; K(ad.outputs[0], bp.inputs['Height']); K(bp.outputs[0], f.inputs['Normal']); s = N('ShaderNodeMixShader'); K(rng(th.outputs[0], .72, .98, 0., 1.), s.inputs[0]); K(w.outputs[0], s.inputs[1]); K(f.outputs[0], s.inputs[2]); K(s.outputs[0], out.inputs[0]); return m
