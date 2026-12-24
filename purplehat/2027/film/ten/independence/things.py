"""What "Free to gather." is made of: a morning meadow with dew, a folding chair, haze and sky. 1 unit = 1 cm."""
from ten.kit import *
from remember import hero as H_
from phe3d.stage import nolight
from phe3d.core import LOGO
def out_(m): return next(q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL')
def dawn(s, top='#1C5BEA', mid='#74A8FF', low='#FFE9CC', k=.75, glow_=1.):
    """The sky of an early morning: electric blue above, pale at the land, gold round the sun."""
    w = bpy.data.worlds.new('dawn'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; N, K = nt.nodes.new, nt.links.new; tc, sp, cr = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); K(tc.outputs['Generated'], sp.inputs[0]); K(sp.outputs[2], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position, e[1].position = 0., .55; e[0].color, e[1].color = (*lin(low), 1), (*lin(top), 1); q = e.new(.12); q.color = (*lin(mid), 1); q = e.new(.03); q.color = (*lin('#D6E6FF'), 1)
    d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; K(tc.outputs['Generated'], d.inputs[0]); d.inputs[1].default_value = tuple(-Vector(s['dir'])); c = N('ShaderNodeMath'); c.operation = 'MAXIMUM'; c.inputs[1].default_value = 0; K(d.outputs['Value'], c.inputs[0]); T = []
    for p, a in ((7., .16), (40., .45), (3000., 7.)): x = N('ShaderNodeMath'); x.operation = 'POWER'; x.inputs[1].default_value = p; K(c.outputs[0], x.inputs[0]); y = N('ShaderNodeMath'); y.operation = 'MULTIPLY'; y.inputs[1].default_value = a*glow_; K(x.outputs[0], y.inputs[0]); T.append(y.outputs[0])
    a = N('ShaderNodeMath'); a.operation = 'ADD'; K(T[0], a.inputs[0]); K(T[1], a.inputs[1]); b = N('ShaderNodeMath'); b.operation = 'ADD'; K(a.outputs[0], b.inputs[0]); K(T[2], b.inputs[1]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False; K(b.outputs[0], mx.inputs['Factor']); K(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin('#FFE0A0'), 1); mp, nz, mr, cl = N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); cl.data_type = 'RGBA'; mp.inputs['Scale'].default_value = (1., 1., 6.5); mp.inputs['Rotation'].default_value = (.12, .10, .8); nz.inputs['Scale'].default_value = 1.9; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .60; nz.inputs['Distortion'].default_value = .5; K(tc.outputs['Generated'], mp.inputs[0]); K(mp.outputs[0], nz.inputs['Vector']); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .76; mr.inputs[4].default_value = .62; K(nz.outputs[0], mr.inputs[0]); K(mr.outputs[0], cl.inputs['Factor']); K(mx.outputs[2], cl.inputs[6]); cl.inputs[7].default_value = (*lin('#FFF6E6'), 1); K(cl.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = k; return bg
def hazed(m, s, L=5200., F=None, amount=None, blue='#A9C8FF', gold='#FFE9B8', top=.92):
    """Morning haze: what is far away fades into light, gold towards the sun. amount(f): how thick it is (0..1)."""
    if m.get('hazed'): return m
    m['hazed'] = 1; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; o = out_(m); src = o.inputs['Surface'].links[0].from_socket
    def M(op, a, b=None, cl=False):
        q = N('ShaderNodeMath'); q.operation = op; q.use_clamp = cl
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: K(v, q.inputs[i])
        return q.outputs[0]
    d = N('ShaderNodeCameraData').outputs['View Distance']; f = M('MULTIPLY', M('SUBTRACT', 1., M('EXPONENT', M('DIVIDE', d, -float(L)))), top); lp = N('ShaderNodeLightPath').outputs['Is Camera Ray']; f = M('MULTIPLY', f, lp)
    if amount: v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [float(amount(q)) for q in F]); f = M('MULTIPLY', f, v.outputs[0])
    g, dt = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; K(g.outputs['Incoming'], dt.inputs[0]); dt.inputs[1].default_value = tuple(Vector(s['dir'])); t = M('POWER', M('MAXIMUM', dt.outputs['Value'], 0.), 5.); c = N('ShaderNodeMix'); c.data_type = 'RGBA'; K(t, c.inputs['Factor']); c.inputs[6].default_value = (*lin(blue), 1); c.inputs[7].default_value = (*lin(gold), 1); e, mx = N('ShaderNodeEmission'), N('ShaderNodeMixShader'); K(c.outputs[2], e.inputs[0]); K(M('ADD', .72, M('MULTIPLY', t, .75)), e.inputs[1]); K(f, mx.inputs[0]); K(src, mx.inputs[1]); K(e.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs['Surface']); nolight(m); return m
# ------------------------------------------------------------------ grass
def grass_mat(name='i-grass', low='#17402B', high='#5F9A4E', tip='#CFE0A0', through=.45):
    m, k = fresh(name, high, rough=.42, spec=.35)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; u, r = attr('u'), attr('r'); P = N('ShaderNodeNewGeometry').outputs['Position']; big = noise(P, .006, 3, .6); c = mix_(rng(u, .0, .75, 0, 1, True), low, high); c = mix_(M('MULTIPLY', rng(u, .55, 1., 0, 1, True), .7), c, tip); c = mix_(M('MULTIPLY', rng(r, .72, 1., 0, 1, True), .55), c, '#B9B25E'); c = mix_(M('MULTIPLY', rng(big, .42, .62, 0, 1, True), .30), c, '#2E7A6A'); K_(c, b.inputs['Base Color']); nt = m.node_tree; o = out_(m); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(mix_(.5, c, '#B7D65A'), tr.inputs[0]); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def dew_mat(): return principled('i-dew', '#F4FAFF', rough=.0, trans=.75, ior=1.33, spec=.7, emit=.35, emit_hex='#DCEBFF')
def patch(seed, size, n, h=(7., 17.), w=.34, stems=.03, dew=.0, clump=3):
    """A square of meadow, blades as bent ribbons that end in a point; dew sits on the tips."""
    g = np.random.default_rng(seed); c = g.uniform(-size/2, size/2, (max(1, n//26), 2)); i = g.integers(0, len(c), n); q = np.where(g.random((n, 1)) < .62, c[i]+g.normal(0, clump, (n, 2)), g.uniform(-size/2, size/2, (n, 2))); q = (q+size/2) % size-size/2; ht = g.uniform(*h, n)*(1+.35*np.sin(q[:, 0]*6.28/size+seed)*np.cos(q[:, 1]*6.28/size)); st = g.random(n) < stems; ht = np.where(st, ht*1.75, ht); a = g.uniform(0, 6.28, n); lean = g.uniform(.10, .75, n)*np.where(st, .35, 1); ww = w*g.uniform(.6, 1.25, n)*np.where(st, .45, 1); U = np.array([0, .3, .58, .82]); D = np.stack([np.cos(a), np.sin(a)], 1); S = np.stack([-np.sin(a), np.cos(a)], 1); V = np.empty((n, 9, 3)); uu = np.empty((n, 9))
    for j, u in enumerate(list(U)+[1.]):
        off = lean*ht*u**2; z = ht*(u-.28*lean*u**2.4); p = np.c_[q+D*off[:, None], z]; wd = ww*(1-.75*u)*.5 if u < 1 else 0*ww
        if j < 4:
            for s, sd in enumerate((-1, 1)): V[:, 2*j+s] = p+np.c_[S*(sd*wd)[:, None], np.zeros(n)]; uu[:, 2*j+s] = u
        else: V[:, 8] = p; uu[:, 8] = 1.
    B = np.arange(n)[:, None]*9; quad = np.concatenate([B+np.array([2*j, 2*j+1, 2*j+3, 2*j+2]) for j in range(3)]); tr_ = B+np.array([6, 7, 8]); vs = V.reshape(-1, 3); rr = np.repeat(g.random(n), 9); uu = uu.ravel(); nd = 0; loops = np.concatenate([quad.ravel(), tr_.ravel()]); start = np.concatenate([np.arange(len(quad))*4, len(quad)*4+np.arange(n)*3]); mi = np.zeros(len(start), np.int32)
    if dew:
        k = np.nonzero(g.random(n) < dew)[0]; bv, bf = ball_part((0, 0, 0), 1., (1, 1, 1.05), 5, 8); bv = np.array(bv); tri_ = np.array([t for f in bf for t in ((f[0], f[1], f[2]),)+(((f[0], f[2], f[3]),) if len(f) == 4 else ())]); m = len(bv); lev = g.choice([8, 8, 6, 4], len(k)); c = V[k, lev]; r = g.uniform(.05, .15, len(k)); dv = (c[:, None]+bv[None]*r[:, None, None]).reshape(-1, 3); df = (tri_[None]+(np.arange(len(k))*m)[:, None, None]+len(vs)).reshape(-1, 3); start = np.concatenate([start, len(loops)+np.arange(len(df))*3]); loops = np.concatenate([loops, df.ravel()]); mi = np.concatenate([mi, np.ones(len(df), np.int32)]); vs = np.vstack([vs, dv]); uu = np.r_[uu, np.ones(len(dv))]; rr = np.r_[rr, np.zeros(len(dv))]
    me = bpy.data.meshes.new('patch'); me.vertices.add(len(vs)); me.vertices.foreach_set('co', vs.astype(np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops.astype(np.int32)); me.polygons.add(len(start)); me.polygons.foreach_set('loop_start', start.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(start), bool)); me.materials.append(grass_mat()); me.materials.append(dew_mat()); me.polygons.foreach_set('material_index', mi); me.update()
    for nme, v in (('u', uu), ('r', rr)): t = me.attributes.new(nme, 'FLOAT', 'POINT'); t.data.foreach_set('value', v.astype(np.float32))
    return me
def lay(cells, size, metas, seed=1, name='sward', lift=0.):
    """Patches on a grid of cells [(x, y), ...], turned at random."""
    g = np.random.default_rng(seed); O = []
    for x, y in cells: o = link(bpy.data.objects.new(name, metas[int(g.integers(len(metas)))])); o.location = (x, y, lift); o.rotation_euler = (0, 0, int(g.integers(4))*math.pi/2); o.scale = (1, 1, g.uniform(.85, 1.15)); O.append(o)
    return O
def turf(name='i-turf', trail=None, F=None):
    """The ground under the blades, and the whole meadow when it is seen from far above: tufts, dew that lies on it like silver, small white flowers, and the trails that the chairs leave in the dew. trail: picture with the moment (frame/512) at which each spot was crossed, and its box."""
    m, k = fresh(name, '#2C6A4C', rough=.9, spec=.1)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; n0, n1, n2, n3 = noise(P, .00035, 4, .6), noise(mapping(P, (1., .35, 1.)), .0022, 6, .70), noise(P, .022, 5, .72), noise(P, .14, 3, .7); c = mix_(rng(M('ADD', M('MULTIPLY', n1, .55), M('MULTIPLY', n2, .45)), .34, .66, 0, 1, True), '#0E3436', '#2C7048'); c = mix_(M('MULTIPLY', rng(n3, .42, .7, 0, 1, True), .45), c, '#6E9A56'); c = mix_(M('MULTIPLY', rng(n0, .42, .62, 0, 1, True), .45), c, '#1D5F66'); dew = M('ADD', M('MULTIPLY', rng(n1, .35, .7, 0, 1, True), .05), M('MULTIPLY', rng(n3, .5, .8, 0, 1, True), .10))
    if trail is not None:
        im, (x0, y0, x1, y1) = trail; I = bpy.data.images.new('trail', im.shape[1], im.shape[0], alpha=False, float_buffer=True, is_data=True); q = np.ones((*im.shape, 4), np.float32); q[..., :3] = im[..., None]; I.pixels.foreach_set(q.ravel()); I.update(); t = N('ShaderNodeTexImage'); t.image = I; t.extension = 'EXTEND'; mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-x0/(x1-x0), -y0/(y1-y0), 0); mp.inputs['Scale'].default_value = (1/(x1-x0), 1/(y1-y0), 1); K_(P, mp.inputs[0]); K_(mp.outputs[0], t.inputs[0]); now = N('ShaderNodeValue'); bake_value(m.node_tree, now.outputs[0].path_from_id('default_value'), F, [f/512. for f in F]); gone = M('LESS_THAN', t.outputs[0], now.outputs[0]); dew = M('ADD', dew, .05); dew = M('MULTIPLY', dew, M('SUBTRACT', 1., M('MULTIPLY', gone, .85))); c = mix_(M('MULTIPLY', gone, .34), c, '#123A2E')
    c = mix_(dew, c, '#C9E2EE'); fl = rng(noise(P, .20, 2, .5), .735, .76, 0, 1, True); c = mix_(M('MULTIPLY', fl, rng(n1, .48, .60, 0, 1, True)), c, '#FFFFFF'); K_(c, b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', n2, 1.2), M('MULTIPLY', n3, .45)), 1., 11.), b.inputs['Normal']); return m
def trees(s, R=((11800, 1150, '#1F5560'), (18000, 1900, '#3E7BA8'), (27000, 2900, '#7FAEE8')), z0=-60.):
    """A belt of trees round the meadow, and woods behind it in the haze: crown beside crown, leaves at the rim."""
    g = np.random.default_rng(8)
    for i, (r, h, c) in enumerate(R):
        n = 5200; u = np.linspace(0, 2*math.pi, n+1)*r; H = np.full(n+1, .18*h); m_ = int(2*math.pi*r/(h*.07)); cu = g.uniform(0, 2*math.pi*r, m_); big = .72+.28*np.sin(cu/r*5+i)*np.sin(cu/r*11+2*i); cr = h*g.uniform(.07, .24, m_)*big; cz = h*(.30+.42*g.random(m_)**.8)*big*(1-.5*(cr/h))
        for a, q, z in zip(cu, cr, cz):
            for w_ in (-2*math.pi*r, 0, 2*math.pi*r): k0, k1 = np.searchsorted(u, a+w_-q), np.searchsorted(u, a+w_+q); H[k0:k1] = np.maximum(H[k0:k1], z+np.sqrt(np.maximum(q*q-(u[k0:k1]-a-w_)**2, 0))*1.1)
        H += h*.018*(g.normal(0, 1, n+1)+np.convolve(g.normal(0, 1.6, n+1), np.ones(5)/5, 'same')); H[-1] = H[0]; V = []
        for a, z in zip(u/r, H): V += [(r*math.sin(a), r*math.cos(a), z0-300), (r*math.sin(a), r*math.cos(a), z0+z)]
        m = principled('i-tree%d' % i, c, rough=1., spec=0.); hazed(m, s, L=11000.); o = mesh_obj('trees', V, [(2*a, 2*a+2, 2*a+3, 2*a+1) for a in range(n)], m, False); o.visible_shadow = False
# ------------------------------------------------------------------ the chair
_P = None
def chair_parts():
    """The folding chair of the house, all in white: back, legs, seat as three meshes to be instanced."""
    w = principled('i-chair', '#FFFFFF', rough=.30, coat=.5, coat_rough=.08, spec=.5); st = principled('i-seat', '#FBFCFF', rough=.36, coat=.4, coat_rough=.10); ft = principled('i-foot', '#1F5BEA', rough=.5); out = []
    for n, (V, F, mi) in zip('ABS', H_.parts()): o = mesh_obj('chair-'+n, V, F, (w, st, ft, w)); o.data.polygons.foreach_set('material_index', mi); out.append(o.data); bpy.data.objects.remove(o)
    return out
class Chair:
    """root: where it stands (animated from outside). opens: frame at which it is open with a clack; before that it lies folded in the grass."""
    def __init__(s, metas, F, base, opens=None, rise=8., vis=None):
        s.root = empty('c'); s.root.rotation_mode = 'QUATERNION'; FR = list(F); M = [base(f) for f in FR] if callable(base) else [base]*len(FR); bake(s.root, FR, M); s.ob = [link(bpy.data.objects.new('c'+n, me), s.root) for n, me in zip('ABS', metas)]
        def pz(f):
            if opens is None: return H_.pose(0.)
            d = f-opens
            if d <= -rise: return H_.pose(1., tip=1.)
            if d < 0: u = 1+d/rise; tp = 1-back(ramp(u, 0, .62), 1.1); q = 1-in2(ramp(u, .38, 1.)); return H_.pose(max(0, q), tip=max(-.05, tp), hop=9*math.sin(math.pi*min(1, u*1.1))*(u < .91))
            return H_.pose(.055*math.exp(-d/2.)*abs(math.sin(d*1.5)), hop=1.6*math.exp(-d/2.2)*abs(math.sin(d*1.25)))
        P = [pz(f) for f in FR]; show = [f > opens-rise for f in FR] if opens is not None else None
        for j, o in enumerate(s.ob): bake(o, FR, [p[j] for p in P], show if show and not all(show) else None)
def on(x, y, face): return H_.base(x, y, math.radians(face))

# ------------------------------------------------------------------ a thousand chairs: where they stand first, and where they gather
KM = 12.4; PM = lambda x, y: np.array([(x-LOGO['width']/2)*KM, -(y-LOGO['height']/2)*KM])
def rings(n=997, r0=430., dr=96., gap=66.):
    """Ring round ring, all facing the middle: (x, y, face in degrees, ring, how far round the ring 0..1)."""
    g = np.random.default_rng(12); out, k = [], 0
    while len(out) < n:
        r = r0+k*dr; m = min(int(2*math.pi*r/gap), n-len(out)); a0 = g.uniform(0, 6.28)
        for i in range(m): u = i/m; a = a0+2*math.pi*u*(1 if k % 2 else -1); q = r+g.uniform(-4, 4); out.append((q*math.cos(a), q*math.sin(a), math.degrees(a)+180+g.uniform(-3, 3), k, u))
        k += 1
    return out
def slots(n=1000):
    """The mark, laid with chairs, five abreast."""
    def make(gap):
        S = []
        def add(p, f, own):
            if all((p[0]-q[0])**2+(p[1]-q[1])**2 > 46**2 for q in S if q[3] != own): S.append((*p, f, own))
        for i, st in enumerate(LOGO['strokes']):
            P, u = along(np.array([PM(*p) for p in st['pts']]), 2.); m = max(2, int(round(u[-1]/gap))); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
            for j in range(-1, m+2):                                                      # with the round ends of the strokes
                q = j/m*u[-1]; e = max(-q, q-u[-1], 0.); k = int(np.clip(q, 0, u[-1])/u[-1]*(len(P)-1)); t = T[k]; nn = np.array([-t[1], t[0]]); c = P[k]+t*(q-np.clip(q, 0, u[-1]))
                for o in (-2, -1, 0, 1, 2):
                    w = o*56.
                    if math.hypot(w, e) > 122: continue
                    p = c+nn*w; fd = -nn*np.sign(o) if o else t*(1 if j % 2 else -1); add(p, math.degrees(math.atan2(fd[1], fd[0])), i)
        for i, d in enumerate(LOGO['dots']):
            c = PM(d['x'], d['y'])
            for r, m in ((0, 1), (62, 6), (122, 13)):
                for j in range(m): a = 2*math.pi*j/m; add(c+r*np.array([math.cos(a), math.sin(a)]), math.degrees(a)+180, 10+i)
        return S
    g = 60.; S = make(g)
    for _ in range(60):
        if len(S) == n: break
        g *= (len(S)/n)**.5 if abs(len(S)-n) > 6 else 1+.0015*np.sign(len(S)-n); S = make(g)
    while len(S) > n: S.pop(len(S)//3)
    return S
def plan_():
    """Who goes where: the shortest ways for all of them together. Kept on disk."""
    p = '/opt/phe/work/ten/independence/plan-%g.npz' % KM
    if os.path.exists(p): q = np.load(p); return q['a'], q['b']
    from scipy.optimize import linear_sum_assignment as lsa
    A = [(x, y, a, -1, 0.) for x, y, a in FIRST]+rings(); S = slots(); assert len(S) <= 1000, len(S); print('chairs', len(A), 'places', len(S)); a = np.array(A)[:len(S)] if len(S) < len(A) else np.array(A); b = np.array(S); i, j = lsa(np.hypot(a[:, None, 0]-b[None, :, 0], a[:, None, 1]-b[None, :, 1])**1.5); b = b[j]; t = p+'.%d.npz' % os.getpid(); np.savez(t, a=a, b=b); os.rename(t, p); return a, b
FIRST = ((-46., 12., 8.), (44., 22., 170.), (4., 96., -96.))

def trails(glide, a_, b_, box=(-3300., -2000., 3300., 2000.), px=2.):
    """The moment each spot of the meadow is crossed by a chair, as a picture. Kept on disk."""
    p = '/opt/phe/work/ten/independence/trail.npz'
    if os.path.exists(p): return np.load(p)['a'], box
    import cv2
    w, h = int((box[2]-box[0])/px), int((box[3]-box[1])/px); im = np.full((h, w), 9., np.float32); S = []
    for a, b in zip(a_, b_):
        for f in np.arange(309, 364, .5):
            x0, y0, _, u0 = glide(a, b, f); x1, y1, _, u1 = glide(a, b, f+.5)
            if u1 > 0 and u0 < 1: S.append((f, x0, y0, x1, y1))
    for f, x0, y0, x1, y1 in sorted(S, reverse=True): cv2.line(im, (int((x0-box[0])/px), int((y0-box[1])/px)), (int((x1-box[0])/px), int((y1-box[1])/px)), float(f/512.), 7)
    t = p+'.%d.npz' % os.getpid(); np.savez(t, a=im); os.rename(t, p); return im, box

def sward(FR, P, H):
    """The blades, where the lens goes low: fine ones with dew close by, broader ones further out. P: poses by frame, H: heights."""
    low_ = [f for f in FR if H[f] < 1700]
    if low_:
        near, mid_ = [patch(i, 90., 2300, dew=.10) for i in range(4)], [patch(20+i, 240., 5200, (8, 19), .8, .04) for i in range(3)]; cn, cm = set(), set()
        for f in low_[::3]+low_[-1:]:
            l, at_ = Vector(P[f]['loc']), Vector(P[f]['at']); d = at_-l; d.z = 0; steep = d.length < .35*(at_-l).length; d.normalize(); c = at_ if steep or H[f] > 160 else l
            for r, sz, S, behind in ((560. if H[f] < 160 else 420., 90., cn, 90), (6200. if not steep else 2600., 240., cm, 240)):
                if sz == 90. and H[f] > 420: continue
                for i in range(int((c.x-r)/sz)-1, int((c.x+r)/sz)+2):
                    for j in range(int((c.y-r)/sz)-1, int((c.y+r)/sz)+2):
                        x, y = i*sz, j*sz
                        if math.hypot(x-c.x, y-c.y) < r and (steep or (x-l.x)*d.x+(y-l.y)*d.y > -behind): S.add((x, y))
        in_near = lambda x, y: any(abs(x-p) < 150 and abs(y-q) < 150 for p, q in cn) and all(((x+dx*90 - ((x+dx*90+45) % 90-45)), (y+dy*90-((y+dy*90+45) % 90-45))) in cn for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        O = lay(sorted(cn), 90., near)+lay([p for p in sorted(cm) if not in_near(*p)], 240., mid_, 3, lift=-1.)
        if len(low_) < len(FR): [bake_vis(o, FR, [H[f] < 1700 for f in FR]) for o in O]

def cloud(s, FR, t, on, H=14000., size=.00022, drift=(70., -26.), dark=(.40, .50, .70)):
    """A cloud that only its soft shadow shows, travelling over the meadow. t: middle of its way; on(f): 0..1."""
    m = bpy.data.materials.new('i-cloud'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc, nz, mr, mx, tr, o = (N('ShaderNode'+q) for q in ('TexCoord', 'TexNoise', 'MapRange', 'Mix', 'BsdfTransparent', 'OutputMaterial')); mx.data_type = 'RGBA'; nz.inputs['Scale'].default_value = size; nz.inputs['Detail'].default_value = 3.; mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .48; mr.inputs[2].default_value = .62; K(tc.outputs['Object'], nz.inputs['Vector']); K(nz.outputs[0], mr.inputs[0]); bake_value(nt, mr.inputs[4].path_from_id('default_value'), FR, [float(on(f)) for f in FR]); K(mr.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (1, 1, 1, 1); mx.inputs[7].default_value = (*dark, 1); K(mx.outputs[2], tr.inputs[0]); K(tr.outputs[0], o.inputs[0]); c = shade_only(mesh_obj('cloud', [(-60000, -60000, 0), (60000, -60000, 0), (60000, 60000, 0), (-60000, 60000, 0)], [(0, 1, 2, 3)], m, False)); d = Vector(s['dir']); bake(c, FR, [Matrix.Translation((-d.x/-d.z*H+drift[0]*(f-t), -d.y/-d.z*H+drift[1]*(f-t), H)) for f in FR])
