"""What the sets of "Everyone looks up." share: a sky with real clouds in it, air that thickens with distance, paper kites, cotton thread. 1 unit = 1 cm."""
import tempfile
from ten.kit import *
from remember.things import shape_anim, grid
from remember.hall import nodes
SEED, COVER = 7, .30; CACHE = '/opt/phe/cache/lookup'; SUN_HEX = '#FFECCE'
def dir_(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)])
# ------------------------------------------------------------------ the sky
ZEN, MID, HOR, WARM = (np.array(lin(h)) for h in ('#0B45CC', '#3A8AF5', '#EDF3F8', '#FFF0D8'))
def clear(D, S):
    """Colour of the clear sky in the directions D (n, 3), sun towards S: electric blue above, pale and warm towards the horizon and the sun."""
    z = np.clip(D[..., 2], 0, 1)[..., None]; c = np.clip(D @ S, -1, 1)[..., None]; h = np.exp(-z/.13); m = np.exp(-z/.40); C = ZEN*.80*(1-m)+MID*.95*m; w = np.clip(.5+.5*c, 0, 1)**1.6; H = HOR*.88*(1-w)+(WARM*1.16)*w; C = C*(1-h)+H*h
    return C+WARM*(.10*np.clip(c, 0, 1)**6+.32*np.clip(c, 0, 1)**40+1.6*np.clip(c, 0, 1)**420+9.*np.clip(c, 0, 1)**9000)
def fbm(g, n, cells, gain=.55, octs=9, aniso=1.):
    """Soft noise, n x n: coarse random grids blown up smoothly and added."""
    import cv2; Z = np.zeros((n, n), np.float32); a = 1.; t = 0; c = cells
    for o in range(octs):
        r, k = int(c)+1, int(c*aniso)+1; q = g.uniform(0, 1, (r+4, k+4)).astype(np.float32); M_ = np.float32([[k/n, 0, 1.5], [0, r/n, 1.5]]); Z += a*cv2.warpAffine(q, M_, (n, n), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); t += a; a *= gain; c *= 2.03
        if c > n/2: break
    return Z/t
def sky_image(az, el, seed=4, cover=.50, kind='soft'):
    """The whole sky as one picture (direction -> colour), clouds lit by the sun: light is dimmed on its way through the cloud, edges towards the sun shine. Kept on disk."""
    os.makedirs(CACHE, exist_ok=True); p = '%s/skyB_%g_%g_%d_%g_%s.exr' % (CACHE, az, el, seed, cover, kind)
    if os.path.exists(p): return p
    import cv2, OpenEXR; S = dir_(az, el).astype(np.float32); n = 4096; R = 7.; g = np.random.default_rng(seed); rm = lambda A, x, y, bo=cv2.BORDER_REFLECT: cv2.remap(A, x.astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR, borderMode=bo); I, J = np.mgrid[:n, :n].astype(np.float32); k = n*.05          # a sheet of cloud at height 1, R heights to every side
    a = rm(fbm(g, n, 9, .56, 10), J+(fbm(g, n, 6, .5, 6)-.5)*k*2, I+(fbm(g, n, 6, .5, 6)-.5)*k*2); big = fbm(g, n, 5, .5, 4); f = a*.72+big*.40; f = (f-f.mean())/f.std(); th = np.quantile(f[::8, ::8], 1-cover); D = np.clip((f-th)/1.9, 0, None)**1.25*2.1
    st = fbm(g, n, 5, .62, 9, 5.); st = (st-st.mean())/st.std(); D = D*np.clip(.8+.35*st, .15, 1.6)+.16*np.clip(st-.35, 0, 2.)*np.clip((big-.42)*6, 0, 1)
    sx, sy = S[0]/max(S[2], .35)*.10, S[1]/max(S[2], .35)*.10; px = n/(2*R); T = np.zeros_like(D); B = cv2.GaussianBlur(D, (0, 0), 2.)
    for i in range(1, 13): u = (i/12.)**1.4; T += rm(B, J+sx*u*px*2.2, I+sy*u*px*2.2)/12
    lit = np.exp(-T*1.25).astype(np.float32); al = (1-np.exp(-D*2.4)).astype(np.float32); W, Hh = 8192, 4096; lo = ((.5-(np.arange(W, dtype=np.float32)+.5)/W)*2*math.pi)[None]; out = np.zeros((Hh, W, 3), np.float16)
    for r in range(0, Hh, 512):
        la = (math.pi/2-(np.arange(r, r+512, dtype=np.float32)+.5)/Hh*math.pi)[:, None]; X = np.stack([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.broadcast_to(np.sin(la), (512, W))], -1); C = clear(X, S); z = np.maximum(X[..., 2], 1e-3)
        if r < Hh//2:
            q = ((X[..., 0]/z)/R*.5+.5)*n, ((X[..., 1]/z)/R*.5+.5)*n; A = rm(al, *q, cv2.BORDER_CONSTANT); L_ = rm(lit, *q); A = A*np.clip((X[..., 2]-.08)/.18, 0, 1)**1.2; c = np.clip(X @ S, 0, 1); A = A*(1-.93*np.exp(-(np.arccos(np.clip(X @ dir_(76, 61).astype(np.float32), -1, 1))/math.radians(27))**4))          # clear blue where the mark will stand
            K = np.float32([1.50, 1.38, 1.20])*(L_*(.95+.9*c**10))[..., None]+np.float32([.34, .47, .74])*(.80-.25*L_[..., None]); h = np.exp(-z/.13)[..., None]; K = K*(1-h)+C*h; C = C*(1-A[..., None])+K*A[..., None]
        out[r:r+512] = np.minimum(C, 60)
    t = '%s.%d.exr' % (p, os.getpid()); OpenEXR.File({'compression': OpenEXR.ZIPS_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGB': out}).write(t); os.rename(t, p); return p
def heaven(az, el, power=5.2, seed=SEED, cover=COVER, amb=.55, angle=.55, gain=1., low='#9DB2CC'):
    """Sun and sky. The lens sees the picture of the sky, everything else gets its plain light."""
    s = sun('key', -Vector(dir_(az, el)), power, SUN_HEX, angle); s['dir'] = tuple(-dir_(az, el)); w = world('#5F98F2', low, amb); nt = w.node_tree; N, K_ = nt.nodes.new, nt.links.new; bg = nt.nodes['Background']; o = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    im = N('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(sky_image(az, el, seed, cover)); im.image.colorspace_settings.name = 'Non-Color'; im.interpolation = 'Cubic'; mp = N('ShaderNodeMapping'); tc = N('ShaderNodeTexCoord'); K_(tc.outputs['Generated'], mp.inputs[0]); mp.inputs['Rotation'].default_value = (0, 0, 0); K_(mp.outputs[0], im.inputs[0]); b2 = N('ShaderNodeBackground'); b2.inputs[1].default_value = gain; K_(im.outputs[0], b2.inputs[0]); lp = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader'); K_(lp.outputs['Is Camera Ray'], mx.inputs[0]); K_(bg.outputs[0], mx.inputs[1]); K_(b2.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'NONE'; s['mp'] = 1; return s
AIR = {}
def air(m, az, el, far=42000., most=.96, start=600.):
    """Haze: the further away, the more a thing takes the colour of the sky at the horizon; golden towards the sun."""
    if m.get('air'): return m
    nt = m.node_tree; N, K_ = nt.nodes.new, nt.links.new; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); l = o.inputs['Surface'].links[0].from_socket
    def M(op, x, y=None): e = N('ShaderNodeMath'); e.operation = op; [K_(v, e.inputs[i]) if hasattr(v, 'links') else setattr(e.inputs[i], 'default_value', v) for i, v in enumerate((x, y)) if v is not None]; return e.outputs[0]
    cd, ge, lp = N('ShaderNodeCameraData'), N('ShaderNodeNewGeometry'), N('ShaderNodeLightPath'); fog = M('SUBTRACT', 1., M('EXPONENT', M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', cd.outputs['View Distance'], start), 0.), -1./far))); fog = M('MULTIPLY', M('MULTIPLY', fog, most), lp.outputs['Is Camera Ray']); dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; K_(ge.outputs['Incoming'], dt.inputs[0]); dt.inputs[1].default_value = tuple(-dir_(az, el)); w = M('POWER', M('MAXIMUM', M('ADD', M('MULTIPLY', dt.outputs['Value'], .5), .5), 0.), 1.6)
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K_(w, mx.inputs['Factor']); mx.inputs[6].default_value = (*(HOR*.88), 1); mx.inputs[7].default_value = (*(WARM*1.16), 1); em = N('ShaderNodeEmission'); K_(mx.outputs[2], em.inputs[0]); ms = N('ShaderNodeMixShader'); K_(fog, ms.inputs[0]); K_(l, ms.inputs[1]); K_(em.outputs[0], ms.inputs[2]); K_(ms.outputs[0], o.inputs['Surface']); m['air'] = 1; m['thrift'] = 1; return m
# ------------------------------------------------------------------ paper kites
KW, KT, KB = 33., 27., 33.                                                                 # half the width, nose above and tail below the cross
def kite_paper(name, hex_, deep, glow_=.62):
    """Thin kite paper: long fibres, clouds in the pulp, fine crinkles; the sun comes through it. Doubled along the edges (attribute 'dbl') it is deeper."""
    m, k = fresh(name, hex_, rough=.62, spec=.30)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']
    f1, f2, f3 = noise(mapping(P, (1.6, .10, 1.)), 1.3, 4, .7, 1.2), noise(mapping(P, (.12, 1.5, 1.)), 1.1, 4, .7, 1.4), noise(mapping(P, (.9, .9, 1.)), 2.6, 5, .75, 2.4); pulp = noise(P, .22, 7, .66); fib = M('ADD', M('MULTIPLY', M('MAXIMUM', f1, f2), .75), M('MULTIPLY', f3, .25))
    a = N('ShaderNodeAttribute'); a.attribute_name = 'dbl'; dbl = a.outputs['Fac']; vein = rng(fib, .56, .70, 0, 1, True); dark = M('MINIMUM', M('ADD', M('ADD', M('MULTIPLY', vein, .55), M('MULTIPLY', rng(pulp, .40, .62, 0, 1, True), .42)), M('MULTIPLY', dbl, .72)), 1.)
    sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); wob = M('MULTIPLY', M('SUBTRACT', noise(P, .3, 3, .6), .5), .5); ln = lambda v, at: M('LESS_THAN', M('ABSOLUTE', M('ADD', M('SUBTRACT', v, at), wob)), .09); pq = M('MULTIPLY', M('ADD', sp.outputs[0], sp.outputs[1]), .7071), M('MULTIPLY', M('SUBTRACT', sp.outputs[0], sp.outputs[1]), .7071); pack = M('MAXIMUM', M('MAXIMUM', ln(pq[0], 9.), ln(pq[0], -12.)), M('MAXIMUM', ln(pq[1], 10.), ln(pq[1], -11.))); dark = M('MINIMUM', M('ADD', dark, M('MULTIPLY', pack, .8)), 1.)
    c = mix_(dark, hex_, deep); K_(mix_(M('MULTIPLY', dark, .5), hex_, deep), b.inputs['Base Color']); cr = noise(mapping(P, (1, 1, 1)), .30, 3, .55, .6); v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .16; K_(P, v.inputs['Vector']); fold = rng(v.outputs['Distance'], 0, .05, 0, 1, True)
    nb = bump(M('ADD', M('ADD', M('MULTIPLY', cr, 1.5), M('MULTIPLY', fold, .17)), M('MULTIPLY', fib, .10)), .85, .8); K_(nb, b.inputs['Normal']); nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); vs = N('ShaderNodeVectorMath'); vs.operation = 'SCALE'; vs.inputs['Scale'].default_value = 1.45; K_(c, vs.inputs[0]); K_(vs.outputs[0], tr.inputs[0]); K_(nb, tr.inputs['Normal']); mx.inputs[0].default_value = glow_; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); m['thrift'] = 1; return m
def bamboo():
    m, k = fresh('k-bamboo', '#D9A964', rough=.42, spec=.4)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, 1.9, 6, .7); K_(mix_(rng(n, .35, .7, 0, 1, True), '#E3B873', '#8A5A28'), b.inputs['Base Color'])
    return m
def outline_(s): return (KT if s > 0 else KB)
def sheet(n, seed=1, billow=2.6):
    """The paper of a kite, face down (0, 0, 0) at the cross of its sticks: nose at +y, x to the right, z away from the thread. Returns points, faces, how far from the edge."""
    u = np.linspace(-1, 1, n); A, B = np.meshgrid(u, u, indexing='ij'); X = (A-B)*.5; Y = (A+B)*.5; d = 1-np.maximum(np.abs(A), np.abs(B)); x, y = X*KW, np.where(Y > 0, Y*KT, Y*KB); g = np.random.default_rng(seed); r = np.abs(X); arc = 1-X*X
    z = billow*(arc*.55+.45*np.sin(np.clip(1-np.abs(X)-np.abs(Y), 0, 1)*math.pi/2))-1.6*np.exp(-(X/.10)**2)*np.clip(.9-np.abs(Y), 0, 1)
    th = np.arctan2(Y, 1.02-np.abs(X)); z = z+np.sin(th*17+g.uniform(0, 6))*.42*np.clip(r-.35, 0, 1)*np.minimum(1, d*7)+.30*np.sin(X*9+Y*13+g.uniform(0, 6))*np.sin(Y*7-X*5+g.uniform(0, 6))*np.minimum(1, d*5); return np.stack([x, y, z], -1).reshape(-1, 3), grid(n, n).tolist(), d.reshape(-1), X.reshape(-1), Y.reshape(-1)
def flutter(V, d, X, Y, f, k, amp=1.):
    """The wind in the paper: waves that run to the edges and most of all to the tail."""
    Z = V.copy(); e = np.clip(1.15-3*d, .12, 1.); Z[:, 2] += amp*(e*(.42*np.sin(9*Y-8*X+f*1.9+k)+.26*np.sin(17*X+5*Y-f*2.7+2*k))+np.clip(-Y-.45, 0, 1)*1.8*np.sin(f*1.55+k+6*Y)); return Z
def bowcurve(n=40): t = np.linspace(-1, 1, n); return np.stack([t*KW, 13.5*(1-t*t)+.0*t, 3.4*(1-t*t)+.35], 1)
def kite(name, mat, mat2,  F=None, n=64, seed=1, amp=1., tail=True, parent=None, bridle=True, sticks=True, bind=None):
    """One kite. mat: its paper, mat2: the patch at the tail and the strips over the sticks. Its thread is tied at (0, 0, -20)."""
    root = empty(name, parent=parent); V, Q, d, X, Y = sheet(n, seed); o = mesh_obj(name+'-paper', V, Q, [mat]+([bind] if bind else []), True, root); q_ = np.array(Q); bind and o.data.polygons.foreach_set('material_index', (d[q_].mean(1) < .075).astype(np.int32)); at = o.data.attributes.new('dbl', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(np.where(d < .055, 1., 0.)+np.where(np.abs(X) < .022, .8, 0.), 0, 1).astype(np.float32)); P = o
    if F is not None and amp: FR = list(F); shape_anim(o, FR, [flutter(V, d, X, Y, f, seed*1.7, amp) for f in FR])
    if sticks:
        bm = bamboo(); tube('spine', [(0, KT*.985, .5), (0, KT*.5, 1.2), (0, 0, 1.5), (0, -KB*.5, 1.2), (0, -KB*.985, .5)], .34, bm, 8, 2, root); tube('bow', bowcurve(), .27, bm, 8, 2, root)
        for y, w, h in ((13.5, 4.6, 3.), (-KB*.80, 3.6, 2.6)): m2 = mesh_obj('patch', [(x*w/2, y+q*h/2, 1.95+.25*(1-x*x)) for x in (-1, 0, 1) for q in (-1, 1)], [(0, 2, 3, 1), (2, 4, 5, 3)], mat2, True, root)
    if tail:
        k = 9; T = [((a-.5)*2*(3.0+3.4*b), -KB*.93-8.8*b, .7+.5*math.sin(a*7)*b) for b in np.linspace(0, 1, k) for a in np.linspace(0, 1, k)]; t = mesh_obj('tail', T, grid(k, k).tolist(), mat2, True, root)
        if F is not None and amp: T = np.array(T); b = np.repeat(np.linspace(0, 1, k), k); shape_anim(t, FR, [T+np.c_[np.zeros(k*k), np.zeros(k*k), amp*2.2*b*np.sin(f*1.9+seed-3.2*b)] for f in FR])
    if bridle: th = principled('k-white', '#FFFFFF', rough=.8); [tube('bridle', [(0, y, 0), (0, y*.45, -11), (0, 0, -20)], .07, th, 6, 1, root) for y in (13.5, -KB*.55)]
    return root, P
def ours(name, F=None, P=None, **k): P = P or papers(); return kite(name, P['blue'][0], P['blue'][1], F, bind=P['blue'][2], **k)
def papers():
    return dict(blue=(kite_paper('k-blue', '#2A70FF', '#0A30BE', .70), kite_paper('k-bluew', '#FFFFFF', '#C9D8F6', .6), kite_paper('k-bluew', '#FFFFFF', '#C9D8F6', .6)), white=(kite_paper('k-paper', '#F3F8FF', '#BCC4D2', .62), kite_paper('k-whiteb', '#2A66F5', '#1238B8', .6)))
# ------------------------------------------------------------------ thread
def cotton(name='t-blue', hex_='#2B6BFF', deep='#1540D0', pitch=.12, along_=True):
    """Bright cotton: twisted yarn drawn in the normal, a bloom of fine hairs at its rim. UV: u round (0..1), v along in cm."""
    m, k = fresh(name, hex_, rough=.72, spec=.22, sheen=.55, sheen_tint='#A9C6FF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeUVMap').outputs[0], sp.inputs[0]); u, v = sp.outputs[0], sp.outputs[1]; tw = M('ABSOLUTE', M('SINE', M('MULTIPLY', M('ADD', M('MULTIPLY', u, 3.), M('DIVIDE', v, pitch*3)), math.pi))); fi = M('ABSOLUTE', M('SINE', M('MULTIPLY', M('ADD', M('MULTIPLY', u, 14.), M('DIVIDE', v, pitch)), math.pi))); h = M('ADD', M('MULTIPLY', M('POWER', tw, .6), .8), M('MULTIPLY', fi, .22)); K_(mix_(rng(h, .1, .9, 0, 1, True), deep, hex_), b.inputs['Base Color']); K_(bump(h, .8, pitch*.5), b.inputs['Normal']); o = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (*(np.array(lin(hex_))*1.5), 1); mx.inputs[0].default_value = .45; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); m['thrift'] = 1; return m
def pose(loc, y, z):
    """Kite axes: y towards its nose, z away from the thread."""
    z = Vector(z).normalized(); y = Vector(y); y = (y-z*y.dot(z)).normalized(); x = y.cross(z); return Matrix.Translation(Vector(loc)) @ Matrix((x, y, z)).transposed().to_4x4()

# ------------------------------------------------------------------ Hyderabad, seen from above
def plaster_(name, cols, az=None, dirt=.5, scale=1.):
    """Lime wash on plaster: a colour for every house, rain streaks, stains, patches where older paint looks through."""
    m, k = fresh(name, '#FFFFFF', rough=.88, spec=.15)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; o = N('ShaderNodeObjectInfo'); r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    while len(e) < len(cols): e.new(.5)
    for i, h in enumerate(cols): e[i].position = i/len(cols); e[i].color = (*lin(h), 1)
    K_(o.outputs['Random'], r.inputs[0]); c = r.outputs[0]; big = noise(P, .006*scale, 7, .68); st = noise(mapping(P, (1., 1., .06)), .02*scale, 6, .7); fine = noise(P, .06*scale, 6, .7); mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = dirt; g = N('ShaderNodeCombineColor'); v = M('SUBTRACT', 1.12, M('ADD', M('MULTIPLY', rng(st, .42, .75, 0, 1, True), .55), M('MULTIPLY', rng(big, .42, .7, 0, 1, True), .45))); K_(v, g.inputs[0]); K_(M('MULTIPLY', v, .985), g.inputs[1]); K_(M('MULTIPLY', v, .95), g.inputs[2]); K_(c, mul.inputs[6]); K_(g.outputs[0], mul.inputs[7]); K_(mul.outputs[2], b.inputs['Base Color']); K_(bump(fine, .5, 1.), b.inputs['Normal']); return m
def thin(name, hex_, through=.55):
    """Washing: thin cotton with the sun behind it."""
    m, k = fresh(name, hex_, rough=.85, spec=.1)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; o = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'); w = noise(P, 6., 3, .6); K_(bump(w, .3, .05), b.inputs['Normal']); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin(hex_), 1); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
WALLS = ('#F4F2EC', '#2F6BE8', '#E9E2D2', '#F7F7F4', '#8FB4EE', '#EFE3C8', '#F4F2EC', '#4E86EE', '#F2EFE6', '#DCE6F4')
class Box:
    """Collects boxes, cylinders and sheets as one mesh with several materials."""
    def __init__(s): s.V, s.F, s.M = [], [], []
    def box(s, x0, x1, y0, y1, z0, z1, m, bottom=False):
        b = len(s.V); s.V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; q = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]+([(3, 2, 1, 0)] if bottom else []); s.F += [tuple(b+i for i in f) for f in q]; s.M += [m]*len(q)
    def cyl(s, x, y, prof, m, seg=20):
        b = len(s.V); n = len(prof); s.V += [(x+r*math.cos(2*math.pi*k/seg), y+r*math.sin(2*math.pi*k/seg), z) for r, z in prof for k in range(seg)]; s.F += [(b+i*seg+k, b+i*seg+(k+1) % seg, b+(i+1)*seg+(k+1) % seg, b+(i+1)*seg+k) for i in range(n-1) for k in range(seg)]+[tuple(b+(n-1)*seg+k for k in range(seg))]; s.M += [m]*((n-1)*seg+1)
    def cloth(s, x0, x1, y, z1, h, m, g):
        """Washing on a line along x, moved by the wind."""
        b = len(s.V); n, k = 30, 12; p = g.uniform(0, 6); s.V += [(x0+(x1-x0)*i/(n-1), y+(1-j/(k-1))*(26+9*math.sin(i*.342+p))+3*math.sin(i*.722+p+j*.38), z1-h*(1-j/(k-1))*(.97-.05*math.sin(i*.266+p))) for i in range(n) for j in range(k)]; q = grid(n, k)+b; s.F += [tuple(f) for f in q.tolist()]; s.M += [m]*len(q)
    def mesh(s, name, mats): o = mesh_obj(name, s.V, s.F, mats, False); o.data.polygons.foreach_set('material_index', s.M); o.data.polygons.foreach_set('use_smooth', [i in (5, 7) for i in s.M]); return o
def house(g, B=None, wash=True):
    """One flat-roofed house: storeys with ledges, windows under sunshades, balconies, a parapet, the stair room, a water tank, washing. Returns (Box, width, depth, height of the roof). Materials: wall, white, dark, roof, tank, white cloth, metal, blue cloth, door."""
    B = B or Box(); w, d, n = g.uniform(760, 1250), g.uniform(800, 1350), int(g.integers(2, 5)); H = n*315.; x, y = w/2, d/2; B.box(-x, x, -y, y, 0, H, 0); t = 14; ph = g.uniform(82, 108)
    for a in ((-x, x, -y, -y+t), (-x, x, y-t, y), (-x, -x+t, -y+t, y-t), (x-t, x, -y+t, y-t)): B.box(*a, H, H+ph, 0)
    for a in ((-x-4, x+4, -y-4, -y+t+4), (-x-4, x+4, y-t-4, y+4), (-x-4, -x+t+4, -y, y), (x-t-4, x+4, -y, y)): B.box(*a, H+ph, H+ph+7, 1, True)
    B.box(-x+t, x-t, -y+t, y-t, H, H+2, 3)
    for k in range(1, n+1): B.box(-x-5, x+5, -y-5, y+5, k*315-14, k*315-2, 1, True)
    for k in range(n):
        for side in range(4):
            L_ = w if side < 2 else d; c = int(L_//330); bal = side < 2 and k and g.random() < .55; j0 = int(g.integers(0, max(1, c-1)))
            for j in range(c):
                u = (j+.5)/c*L_-L_/2; ww, wh, z = g.choice([95, 120, 150]), 125, k*315+92; q = lambda a, b, e0, e1, z0, z1, m: B.box(*(((a, b, -y-e1, -y-e0) if side == 0 else (a, b, y+e0, y+e1)) if side < 2 else ((-x-e1, -x-e0, a, b) if side == 2 else (x+e0, x+e1, a, b))), z0, z1, m, True)
                if g.random() < .12: continue
                q(u-ww/2-7, u+ww/2+7, 0, 5, z-7, z+wh+7, 1); q(u-ww/2, u+ww/2, 5, 5.6, z, z+wh, 2); q(u-2, u+2, 5.6, 8, z, z+wh, 1); q(u-ww/2-16, u+ww/2+16, 0, 46, z+wh+14, z+wh+21, 1)
                if bal and j in (j0, j0+1): q(u-165, u+165, 0, 105, k*315-12, k*315, 1); q(u-165, u+165, 101, 105, k*315+88, k*315+93, 6); [q(u-165+v*330/22, u-163.4+v*330/22, 102, 104, k*315, k*315+88, 6) for v in range(23)]
    sx, sy = g.choice([-1, 1]), g.choice([-1, 1]); hx, hy = 125, 160; cx, cy = sx*(x-hx-1), sy*(y-hy-1); B.box(cx-hx, cx+hx, cy-hy, cy+hy, H, H+235, 0); B.box(cx-hx-14, cx+hx+14, cy-hy-14, cy+hy+14, H+235, H+247, 1, True); B.box(cx-sx*hx-2, cx-sx*hx+2, cy-45, cy+45, H, H+200, 8)
    def tank(px, py, z, r, m): B.cyl(px, py, [(r, z), (r, z+8), (r*1.03, z+12), (r, z+16), (r, z+38), (r*1.03, z+42), (r, z+46), (r, z+68), (r*1.03, z+72), (r, z+76), (r*.98, z+100), (r*.72, z+118), (r*.30, z+126), (r*.30, z+134)], m)
    tank(cx+g.uniform(-30, 30), cy+g.uniform(-60, 60), H+247, g.uniform(52, 66), 4)
    if g.random() < .6: px, py = -sx*(x-100), sy*(y-110); [B.box(px+a-6, px+a+6, py+b-6, py+b+6, H, H+120, 0) for a in (-50, 50) for b in (-50, 50)]; B.box(px-66, px+66, py-66, py+66, H+120, H+130, 1, True); tank(px, py, H+130, 58, 4 if g.random() < .5 else 1)
    if g.random() < .7 and wash:                                                                      # washing between two poles
        y0 = -sy*y*.35; a, b = -x*.75, x*.75
        for px in (a, b): B.box(px-2.5, px+2.5, y0-2.5, y0+2.5, H, H+215, 6)
        B.box(a, b, y0-.4, y0+.4, H+208, H+208.8, 6, True); p = a+30
        while p < b-120: ww = g.uniform(70, 170); B.cloth(p, min(p+ww, b-20), y0, H+208, g.uniform(70, 150), 5 if g.random() < .75 else 7, g); p += ww+g.uniform(4, 40)
    for a, b in ((-x+7, -y+7), (x-7, -y+7), (x-7, y-7), (-x+7, y-7)):                          # iron left standing for the next storey
        if g.random() < .5: [B.box(a+i*5-.8, a+i*5+.8, b+j*5-.8, b+j*5+.8, H+ph, H+ph+g.uniform(40, 80), 6) for i in (-1, 1) for j in (-1, 1)]
    if g.random() < .5 and wash: B.box(-sx*60-1.5, -sx*60+1.5, -1.5, 1.5, H, H+300, 6); [B.box(-sx*60-45, -sx*60+45, -1, 1, H+z, H+z+1.6, 6) for z in (250, 270, 290)]
    return B, w, d, H
def house_mats(AZ, EL, far=42000.):
    A = lambda m: air(m, AZ, EL, far); return [A(plaster_('c-wall', WALLS)), A(plaster_('c-white', ('#F8F7F2',), dirt=.35)), A(principled('c-dark', '#0C1630', rough=.12, spec=.6)), A(plaster_('c-roof', ('#D9D3C6', '#C9C6BF', '#E4DFD3', '#B9C6DA'), dirt=.7)), A(principled('c-tank', '#1F55D8', rough=.45)), A(thin('c-wash', '#F1F6FF')), A(principled('c-iron', '#26304A', rough=.6)), A(thin('c-washb', '#2E6BF2')), A(principled('c-door', '#2456C8', rough=.6))]
def crown(g, n=9000, r=430., leaf=44., clumps=60):
    """The crown of a mango tree: dense heaps of long drooping leaves, each folded along its middle."""
    C = g.normal(0, 1, (clumps, 3)); C /= np.linalg.norm(C, axis=1)[:, None]; C = C*(r*g.uniform(.45, 1., (clumps, 1)))*[1, 1, .72]; c = C[g.integers(0, clumps, n)]; q = g.normal(0, 1, (n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; P = c+q*(r*.36*g.uniform(.55, 1., (n, 1))); a = np.arctan2(q[:, 1], q[:, 0])+g.normal(0, .7, n); dr = g.uniform(-1.2, .1, n); T = np.stack([np.cos(a)*np.cos(dr), np.sin(a)*np.cos(dr), np.sin(dr)], 1); S_ = np.stack([-np.sin(a), np.cos(a), np.zeros(n)], 1); up = np.cross(S_, T); l = leaf*g.uniform(.7, 1.3, (n, 1)); V = np.stack([P, P+T*l*.4+S_*l*.15+up*l*.05, P+T*l, P+T*l*.4-S_*l*.15+up*l*.05], 1).reshape(-1, 3); b = np.arange(n)[:, None]*4; return V, np.vstack([b+[0, 1, 2], b+[0, 2, 3]]).tolist()
def leaf_mat(): 
    m = thin('c-leaf', '#78B24A', .6); return m
def city(AZ, EL, seed=7, half=26, cell=(1500., 1700.), keep=None, far=42000., kinds=12, z0=0., trees=.2):
    """Streets of houses round (0, 0). keep(x, y) -> False leaves a place free. Returns [(x, y, width, depth, height of the roof, turn)]."""
    g = np.random.default_rng(seed); mats = house_mats(AZ, EL, far); K = []
    for i in range(kinds): B, w, d, H = house(g); o = B.mesh('house%d' % i, mats); me = o.data; bpy.data.objects.remove(o); K.append((me, w, d, H))
    lf = air(leaf_mat(), AZ, EL, far); T_ = [mesh_obj('crown', *crown(g), lf, False) for _ in range(3)]; TM = [o.data for o in T_]; [bpy.data.objects.remove(o) for o in T_]; out = []; gr = air(principled('c-street', '#B7AFA2', rough=.9), AZ, EL, far); mesh_obj('ground', [(-4e5, -4e5, z0), (4e5, -4e5, z0), (4e5, 4e5, z0), (-4e5, 4e5, z0)], [(0, 1, 2, 3)], gr, False)
    for i in range(-half, half+1):
        for j in range(-half, half+1):
            x, y = i*cell[0]+g.uniform(-90, 90)+(300 if (j//4) % 2 else 0), j*cell[1]+g.uniform(-90, 90)+300*(i//5); k = int(g.integers(0, kinds)); tr = g.random() < trees; q = g.integers(0, 2)*180+g.normal(0, 1.5); far_ = math.hypot(x, y)
            if far_ > half*1500 or (keep and not keep(x, y)): continue
            if tr: o = bpy.data.objects.new('tree', TM[int(g.integers(0, 3))]); s_ = g.uniform(.9, 1.5); o.matrix_world = Matrix.Translation((x, y, z0+520*s_)) @ Matrix.Rotation(g.uniform(0, 6), 4, 'Z') @ Matrix.Scale(s_, 4); link(o); continue
            me, w, d, H = K[k]; dz = g.uniform(-40, 40); o = bpy.data.objects.new('h', me); o.matrix_world = Matrix.Translation((x, y, z0+dz)) @ Matrix.Rotation(math.radians(q), 4, 'Z'); link(o); out.append((x, y, w, d, z0+dz+H, math.radians(q)))
    return out
# ------------------------------------------------------------------ string, flock, hands
class String:
    """A thread along points P (n, 3). r: its radius along the way; thin_: it never gets thinner in the picture than this share of the distance to the lens."""
    def __init__(s, name, P, r, mat, F=None, eye=None, thin_=.0011, seg=10, moving=None, parent=None):
        P = np.asarray(P, float); s.P = P; n = len(P); a = np.linspace(0, 2*math.pi, seg+1); s.seg = seg; r = np.full(n, float(r)) if np.isscalar(r) else np.asarray(r, float); s.r = r
        def shape(P, e): T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; X = np.cross(T, [.13, .31, .94]); X /= np.linalg.norm(X, axis=1)[:, None]; Z = np.cross(X, T); q = r if e is None else np.maximum(r, np.linalg.norm(P-np.asarray(e), axis=1)*thin_); return (P[:, None]+q[:, None, None]*(np.cos(a)[None, :, None]*X[:, None]+np.sin(a)[None, :, None]*Z[:, None])).reshape(-1, 3)
        FR = list(F) if F is not None else [0]; S = [shape(P if moving is None else np.asarray(moving(f), float), eye(f) if eye else None) for f in FR]; s.o = mesh_obj(name, S[0], grid(n, seg+1).tolist(), mat, True, parent); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uvs(s.o, np.stack([np.tile(np.linspace(0, 1, seg+1), n), np.repeat(L, seg+1)], 1))
        if len(FR) > 1: shape_anim(s.o, FR, S)
def clone(root, name='c'):
    """The same kite again, sharing its meshes."""
    r = empty(name)
    for c in root.children: o = c.copy(); link(o); o.parent = r; o.matrix_parent_inverse = c.matrix_parent_inverse.copy()
    return r
def bob(f, k, a=1.): return Vector((a*(1.*math.sin(f*.11+k*2.1)+.5*math.sin(f*.23+k)), a*.4*math.sin(f*.13+k), a*(.8*math.sin(f*.17+k*1.3)+.3*math.sin(f*.31+k))))
def flock(F, items, P, seed=3):
    """Many kites in the distance. items: [(x, y, z, scale, blue?)]. They face the lens' side of the sky and breathe with the wind."""
    src = [kite('fw', *P['white'], n=26, seed=9, bridle=False)[0], ours('fb', None, P, n=26, seed=8, bridle=False)[0]]; g = np.random.default_rng(seed); FR = list(F); out = []
    for i, (x, y, z, s_, bl) in enumerate(items): r = clone(src[1 if bl else 0]); hd = g.normal(0, .45); ti = g.uniform(.2, .55); M = [pose(Vector((x, y, z))+bob(f, i*1.7, 9*s_), (math.sin(hd+.10*math.sin(f*.19+i)), .25, 1), (.12*math.sin(f*.13+i), 1, ti)) @ Matrix.Scale(s_, 4) for f in FR]; bake(r, FR, M); out.append(r)
    for r in src:
        for c in r.children: c.hide_render = True
    return out
SKINS, SLEEVES = ('#8A5636', '#6B3F26', '#A06A45', '#59331F'), ('#F7F6F2', '#2A64EE', '#F7F6F2', '#EADFC8', '#1B44B8', '#F7F6F2', '#7FA8F0', '#E9B04C')
def by_object(name, cols, rough, through=0., **k):
    m, q = fresh(name, cols[0], rough=rough, **k)
    if not q: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = q; o = N('ShaderNodeObjectInfo'); r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    while len(e) < len(cols): e.new(.5)
    for i, h in enumerate(cols): e[i].position = i/len(cols); e[i].color = (*lin(h), 1)
    K_(o.outputs['Random'], r.inputs[0]); K_(r.outputs[0], b.inputs['Base Color']); P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 5. if through else 1.6, 4, .65), .35, .08), b.inputs['Normal'])
    if through: out = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(r.outputs[0], tr.inputs[0]); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], out.inputs['Surface'])
    return m
def arms(AZ=None, EL=None, far=42000., n=6):
    """Raised arms as meshes: a hand (fingers towards +z), wrist at (0, 0, 0), forearm, a loose sleeve with folds down to z = -95."""
    q = np.load(os.path.join(os.path.dirname(__file__), '..', '..', 'room', 'hand.npz')); QF = q['faces']; g = np.random.default_rng(5); out = []; sk = by_object('h-skins', SKINS, .48, spec=.4, sss=.7, sss_radius=(1, .3, .15)); sl = by_object('h-sleeve', SLEEVES, .85, .30, spec=.1)
    nodes(sk).inputs['Subsurface Scale'].default_value = .8; bg = by_object('h-bangle', ('#D9A23A', '#2A64EE', '#F4F6FB', '#E0B04C'), .22, spec=.7)
    if AZ is not None: sk, sl, bg = air(sk, AZ, EL, far), air(sl, AZ, EL, far), air(bg, AZ, EL, far)
    for i in range(n):
        c = (.12, .45, .0, .70, .28, .9)[i % 6]; H = (q['open']*(1-c)+q['curl']*c).astype(float); lo = H[H[:, 1] < H[:, 1].min()+1.2]; w = lo.mean(0); H = H-w; H = np.stack([H[:, 0]*(-1 if i % 2 else 1), -H[:, 2], H[:, 1]], 1); fs = QF if not i % 2 else QF[:, ::-1]; m = 28; a = np.linspace(0, 2*math.pi, m, endpoint=False); rx, ry = np.ptp(lo[:, 0])/2*.98, np.ptp(lo[:, 2])/2*.98
        def tub(z0, z1, k, fr, fold=0.): V = np.array([[(fr(u)[0]+fold*(.5*math.sin(3*t+23*u+i)*math.sin(19*u+2*i)+.35*math.sin(5*t-31*u)))*math.cos(t), (fr(u)[1]+fold*(.5*math.sin(3*t+23*u+i)*math.sin(19*u+2*i)+.35*math.sin(5*t-31*u)))*math.sin(t), z0+(z1-z0)*u+fold*.4*math.sin(2*t+20*u)] for u in np.linspace(0, 1, k) for t in a]); return V, [(j*m+t, (j+1)*m+t, (j+1)*m+(t+1) % m, j*m+(t+1) % m) for j in range(k-1) for t in range(m)]
        f0 = g.uniform(-21, -8); A_ = tub(.8, -26, 10, lambda u: (rx+1.3*u, ry+1.6*u)); B_ = tub(f0, -95, 46, lambda u: (rx+1.6+4.2*u**.6, ry+1.8+4.0*u**.6), .9); slim = i % 2; B_ = tub(f0-(7 if slim else 0), -95, 46, lambda u: (rx+(1.0 if slim else 1.6)+4.2*u**.6, ry+(1.2 if slim else 1.8)+4.0*u**.6), .6 if slim else .9); ring_ = [tube_mesh([((rx+.75+.05*z_)*math.cos(t), (ry+.75+.05*z_)*math.sin(t), -2.6-1.05*z_+.35*math.sin(t+z_)) for t in np.linspace(0, 2*math.pi, 30)], .30, 8, 1) for z_ in range(5 if i % 4 == 1 else 3)] if slim else []; o = merged('arm', [(H, [tuple(f) for f in fs], 0), (*A_, 0), (*B_, 1)]+[(*q_, 2) for q_ in ring_], [sk, sl, bg]); out.append(o.data); bpy.data.objects.remove(o)
    return out
def raise_(F, spots, M_, seed=2, reach=None):
    """Put arms at spots [(x, y, z of the wrist, turn, scale)], each waving a little; reach(f, i) -> cm higher."""
    g = np.random.default_rng(seed); FR = list(F); out = []
    for i, (x, y, z, a, s_) in enumerate(spots):
        o = bpy.data.objects.new('arm%d' % i, M_[int(g.integers(0, len(M_)))]); link(o); lx, ly, p, v = g.normal(0, 9), g.normal(4, 9), g.uniform(0, 6.3), g.uniform(.16, .30); M = []
        for f in FR: w = math.sin(f*v+p); M.append(Matrix.Translation((x+3.*w, y, z+(reach(f, i) if reach else 0)+3.*math.sin(f*v*1.3+p))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(lx+7*w), 4, 'Y') @ Matrix.Rotation(math.radians(-ly), 4, 'X') @ Matrix.Scale(s_, 4))
        bake(o, FR, M); out.append(o)
    return out
