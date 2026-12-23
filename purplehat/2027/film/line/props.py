"""Things on the desk of "Drop us a line.": the phone, tape, chai, notebook, pencil, clips, a name badge on its ribbon. 1 unit = 1 cm."""
from line.kit import *
UI = '/opt/phe/work/line/ui/'; PXC = 1080/6.98                                                # pixels of the picture on one cm of the phone's screen
def glow_image(path):
    """A picture for a display: .npy holds linear light made by ui/lit.py, anything else is an ordinary picture."""
    if not path.endswith('.npy'): return bpy.data.images.load(path)
    a = np.load(path).astype(np.float32); h, w, _ = a.shape; im = bpy.data.images.new(os.path.basename(path), w, h, alpha=False, float_buffer=True, is_data=True); q = np.ones((h, w, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); return im
def screen(path, k=1., name='l-screen', rough=.12):
    """A lit display behind glass: shows a picture with its own light, and mirrors the room a little."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nodes(m); N_, K_ = nt.nodes.new, nt.links.new; t = N_('ShaderNodeTexImage'); t.image = glow_image(path) if isinstance(path, str) else path; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .35; K_(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k; m['tex'] = t.name; return m
def slab(outline, z0, z1, r, mat, name='slab', parent=None, n=5):
    """A plate with rounded edges from an outline (n, 2), lying flat."""
    V, F = plate(np.asarray(outline, float), z1-z0, r); V = np.asarray(V, float); V[:, 2] += z0-V[:, 2].min(); o = mesh_obj(name, V, F, mat, True, parent); return o
def phone(pic, W_=7.32, H_=15.46, T_=.82, k=1.):
    """The phone, lying on its back, middle at the origin, screen up at z = T_. Returns root and the screen's material."""
    root = empty('phone'); fr = anodised('l-phone', '#26304F', rough=.30, wear=.08, scale=.6, metal=1., streak=(1, 1, 1), bump=.01); gl = principled('l-glass', '#020308', rough=.05, spec=.5); R = 1.18
    def ring(w, h, r, z, n=14): return np.array([(x, y-h/2, z) for x, y in rounded(w, h, r, n)])
    prof = [(0, .10), (.03, .03), (.10, 0)]; L_ = []                                          # frame: soft edges below and above
    for d, z in [(.12, 0), (.04, .035), (0, .12), (0, T_-.12), (.035, T_-.035), (.10, T_)]: L_.append(ring(W_-2*d, H_-2*d, R-d, z))
    m = len(L_[0]); V = np.vstack(L_); F = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(len(L_)-1) for j in range(m)]+[tuple(range(m))[::-1]]; mesh_obj('frame', V, F, fr, True, root)
    g = ring(W_-.20, H_-.20, R-.10, T_+.001); mesh_obj('glass', g, [tuple(range(m))], gl, False, root); w, h = 1080/PXC, 2340/PXC; s = ring(w, h, R-.26, T_+.004); mt = screen(pic, k); q = mesh_obj('screen', s, [tuple(range(m))], mt, False, root); u = q.data.uv_layers.new(name='uv'); co = np.array([[v.co.x/w+.5, v.co.y/h+.5] for v in q.data.vertices]); u.data.foreach_set('uv', co[[l.vertex_index for l in q.data.loops]].ravel().astype(np.float32))
    for y, l_ in ((2.6, 1.5), (4.6, .9)): rbox('key', .10, l_, .26, .045, fr, loc=(W_/2+.02, y, T_/2), parent=root)
    return root, mt
def tape_roll(loc, R=5.0, r=3.8, h=4.8, hex_='#1C4FD8', name='l-tape'):
    """A roll of cloth tape: the weave shows on the flank as fine rings, the loose end stands off a little."""
    root = empty('roll', loc); m, k = fresh(name, hex_, rough=.5, spec=.35)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); rad = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); w = M('SINE', M('MULTIPLY', rad, 210.)); z = M('SINE', M('MULTIPLY', sp.outputs[2], 90.)); K_(bump(M('ADD', M('MULTIPLY', w, .5), M('ADD', M('MULTIPLY', z, .25), M('MULTIPLY', noise(P, 6., 5, .7), .9))), .28, .012), b.inputs['Normal']); K_(mix_(rng(noise(P, 1.2, 5, .6), .35, .7, 0, 1, True), hex_, '#2F68F2'), b.inputs['Base Color']); K_(rng(noise(P, .8, 6, .65), .35, .65, .36, .62), b.inputs['Roughness'])
    e = .10; lathe('tape', [(r+.35, 0), (R-e, 0), (R, e), (R, h-e), (R-e, h), (r+.35, h)], m, 128, root); lathe('core', [(r, .02), (r, h-.02), (r+.36, h-.02), (r+.36, .02), (r, .02)], paper('l-core', '#B08A5E', '#8F6C46', rough=.85), 96, root); return root
def chai(loc, s=1., name='chai'):
    """Tea in a small ribbed glass, froth at the rim."""
    root = empty(name, loc); root.scale = (s, s, s); g = principled('l-tumbler', '#FFFFFF', rough=.02, trans=1., ior=1.46, spec=.5); rb = 14; seg = 168; prof = [(0, .0), (2.05, 0), (2.2, .12), (2.32, .8), (2.75, 4.8), (3.05, 7.9), (3.02, 8.02), (2.92, 7.98), (2.62, 4.8), (2.16, .95), (1.9, .72), (0, .70)]; V, F = [], []
    for k in range(seg):
        a = 2*math.pi*k/seg
        for i, (r, z) in enumerate(prof): d = .07*math.cos(rb*a)*smooth(ramp(z, .5, 1.4))*(1-smooth(ramp(z, 5.6, 6.6))) if i < 6 else 0; V.append(((r+d*(r > 0))*math.cos(a), (r+d*(r > 0))*math.sin(a), z))
    m = len(prof)
    for k in range(seg):
        k2 = (k+1) % seg
        for i in range(m-1): F.append((k*m+i, k2*m+i, k2*m+i+1, k*m+i+1))
    mesh_obj('glass', V, F, g, True, root); t = principled('l-tea', '#A8662F', rough=.25, sss=.4, sss_radius=(1., .45, .2), spec=.5); lathe('tea', [(0, .72), (1.88, .74), (2.14, .97), (2.60, 4.8), (2.80, 6.75), (0, 6.75)], t, 96, root); fz = principled('l-froth', '#E3B987', rough=.6, sss=.3); g_ = np.random.default_rng(4); parts = []
    for i in range(150): a, q = g_.uniform(0, 6.28), 2.72-abs(g_.normal(0, .30)); r = g_.uniform(.05, .15); parts.append((*ball_part((q*math.cos(a), q*math.sin(a), 6.75), r, (1, 1, .6), 5, 8), 0))
    merged('froth', parts, [fz], True, root); return root
def clip(loc, rot, mat, s=1., r=.055):
    """A paper clip."""
    W1, W2, W3 = .42, .33, .25; P = [(W1, .4), (W1, 2.6)]; arc = lambda cx, cy, r_, a, b: [(cx+r_*math.cos(t), cy+r_*math.sin(t)) for t in np.linspace(a, b, 14)]; P += arc(0, 2.6, W1, 0, math.pi)+[(-W1, .30)]+arc(-W1+W2, .30, W2, math.pi, 2*math.pi)+[(-W1+2*W2, 2.2)]+arc(-W1+2*W2-W3, 2.2, W3, 0, math.pi)+[(-W1+2*W2-2*W3, .7)]; o = tube('clip', [(x*s, y*s, r*s) for x, y in P], r*s, mat, 12, 4); o.location = loc; o.rotation_euler = (0, 0, rot); return o
def notebook(loc, rot, w=13., h=19., t=1.7, mark=True):
    root = empty('book', loc); root.rotation_euler = (0, 0, rot); cl = pile_cloth('l-cloth', '#0C1550'); pg = paper('l-pages', '#F3EFE4', '#DCD5C3'); rbox('back', w, h, .24, .08, cl, loc=(0, 0, .12), parent=root); rbox('cover', w, h, .24, .08, cl, loc=(0, 0, t-.12), parent=root); rbox('pages', w-.7, h-.5, t-.48, .06, pg, loc=(.2, 0, t/2), parent=root); rbox('spine', .3, h, t, .14, cl, loc=(-w/2+.1, 0, t/2), parent=root)
    if mark:
        fo = principled('l-foil', '#FFFFFF', rough=.35, spec=.5); P = [(np.c_[p, np.full(len(p), t+.012)], f, 0) for p, f, _ in flat_mark(5.4)]; merged('foil', P, [fo], False, root)
    return root
def pile_cloth(name, hex_, s=1.):
    """Book cloth: a fine even weave."""
    m, k = fresh(name, hex_, rough=.8, spec=.2, sheen=.25, sheen_tint='#5F86E8')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); w = M('MULTIPLY', M('SINE', M('MULTIPLY', sp.outputs[0], 95.*s)), M('SINE', M('MULTIPLY', sp.outputs[1], 95.*s))); n = noise(P, 9.*s, 4, .7); K_(bump(M('ADD', M('MULTIPLY', w, .5), M('MULTIPLY', n, .5)), .45, .02), b.inputs['Normal']); K_(mix_(rng(n, .4, .7, 0, 1, True), hex_, '#16247A'), b.inputs['Base Color']); return m
def pencil(p, q, r=.36, hex_='#1F5BEA', gold=True):
    """A six-sided pencil from its tip p to its end q."""
    p, q = np.asarray(p, float), np.asarray(q, float); L_ = np.linalg.norm(q-p); lac = principled('l-lacquer', hex_, rough=.18, coat=.8, coat_rough=.05); wood = principled('l-cedar', '#D9A877', rough=.6); lead = principled('l-lead', '#17213F', rough=.35, spec=.6); br = brass('l-ferrule', '#E3B25C', .2); a = np.arange(48)/48*2*math.pi; hexr = r*math.cos(math.pi/6)/np.cos((a+math.pi/6) % (math.pi/3)-math.pi/6); root = empty('pencil'); rings = [(.02, 0.), (.09, .42), (.13, .62)]
    V = []; F = []; MI = []
    def ring(rr, z): V.extend([(x*math.cos(t), x*math.sin(t), z) for x, t in zip(np.broadcast_to(rr, 48), a)])
    cone = lambda z: .02+(r-.02)*z/2.5
    seq = [(cone(0)*np.ones(48), 0, 0), (cone(.55)*np.ones(48), .55, 0), (cone(.55)*np.ones(48), .55, 1), (np.minimum(cone(2.05), hexr), 2.05, 1), (np.minimum(cone(2.05)+.0, hexr), 2.05, 2), (hexr, 2.5, 2), (hexr, L_-1.1, 2), (np.full(48, r*.98), L_-1.1, 3), (np.full(48, r*.98), L_, 3)]
    for rr, z, mi in seq: ring(rr, z)
    for i in range(len(seq)-1):
        for j in range(48): F.append((i*48+j, i*48+(j+1) % 48, (i+1)*48+(j+1) % 48, (i+1)*48+j)); MI.append(seq[i+1][2])
    F.append(tuple(range((len(seq)-1)*48, len(seq)*48))); MI.append(3); o = mesh_obj('pencil', V, F, [lead, wood, lac, br], False, root); o.data.polygons.foreach_set('material_index', MI); root.matrix_basis = Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(Vector((q-p)/L_)).to_matrix().to_4x4(); return root
def branch(P, n=26, seed=2, r=1.9, name='branch', leaves=14):
    """A branch with small white flowers and dark leaves along the path P. Returns its root."""
    g = np.random.default_rng(seed); root = empty(name); bk = principled('l-bark', '#4A3524', rough=.8); pt, k = fresh('l-petal', '#FFFFFF', rough=.55, spec=.25)
    if k: nt = pt.node_tree; N_, K_ = nt.nodes.new, nt.links.new; o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N_('ShaderNodeBsdfTranslucent'), N_('ShaderNodeMixShader'); tr.inputs[0].default_value = (1, .97, .92, 1); mx.inputs[0].default_value = .35; K_(k[0].outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    lf = principled('l-leaf', '#1C4A3A', rough=.35, spec=.5); yl = principled('l-stamen', '#F0B63E', rough=.6); P = np.asarray(P, float); tube('twig', P, .16, bk, 10, 3, root); nu, nv = 7, 5; V, F, MI = [], [], []
    for q in range(5):
        a = 2*math.pi*q/5; b = len(V)
        for i in range(nu):
            for j in range(nv): u, v = i/(nu-1), (j/(nv-1)-.5)*2; w = .62*math.sin(math.pi*min(1, u*.78+.14))**.8; x, y, z = .12+u*1.15, v*w*.62, .22*u*u-.10*u+.16*(v*w)**2*2+.05*math.sin(3*u+q); V.append((r*.8*(x*math.cos(a)-y*math.sin(a)), r*.8*(x*math.sin(a)+y*math.cos(a)), r*.8*z))
        F += [(b+i*nv+j, b+(i+1)*nv+j, b+(i+1)*nv+j+1, b+i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; MI += [0]*((nu-1)*(nv-1))
    for q in range(9): a = 2.4*q; c = np.array([.10*r*math.cos(a)*math.sqrt(q/9), .10*r*math.sin(a)*math.sqrt(q/9), .16*r]); v, f = ball_part(c, .045*r, (1, 1, 1), 4, 6); b = len(V); V += [tuple(p) for p in v]; F += [tuple(i+b for i in t) for t in f]; MI += [1]*len(f)
    me = link_out(mesh_obj('flower', V, F, [pt, yl])); me.polygons.foreach_set('material_index', MI); L_ = len(P)-1
    a = np.linspace(0, 1, 9); wl = np.sin(a*math.pi)**.8*.85; lv = [(x*4.2, s*w, .5*x*x-.25*abs(s)*w) for x, w in zip(a, wl) for s in (-1, 0, 1)]; lm = link_out(mesh_obj('leaf', lv, [(i*3+j, (i+1)*3+j, (i+1)*3+j+1, i*3+j+1) for i in range(8) for j in range(2)], lf))
    for i in range(n+leaves):
        u = g.uniform(.12, 1)*L_; p = P[int(u)]; o = link(bpy.data.objects.new('f', me if i < n else lm), root); q = Vector(g.normal(0, 1, 3)); q.z = abs(q.z)*.9+.25; o.matrix_basis = Matrix.Translation(Vector(p)+q.normalized()*(1.5 if i < n else .3)) @ q.to_track_quat('Z' if i < n else 'X', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(g.uniform(0, 6), 4, 'Z' if i < n else 'X') @ Matrix.Scale(g.uniform(.75, 1.15), 4)
    return root
