"""A dead desert at sunrise. The dot has rolled through it, and behind it everything flowers, like the tail of a comet."""
from real import *
def through(m, k=.38):
    """Petals and leaves let the light through."""
    if m.get('thin'): return m
    m['thin'] = 1; nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links); src = out.inputs[0].links[0].from_socket; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None: return m
    t = nt.nodes.new('ShaderNodeBsdfTranslucent'); c = b.inputs['Base Color']; (nt.links.new(c.links[0].from_socket, t.inputs[0]) if c.links else setattr(t.inputs[0], 'default_value', c.default_value)); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = k; nt.links.new(src, x.inputs[1]); a = b.inputs['Alpha']
    if a.links: tr = nt.nodes.new('ShaderNodeBsdfTransparent'); y = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(a.links[0].from_socket, y.inputs[0]); nt.links.new(tr.outputs[0], y.inputs[1]); nt.links.new(t.outputs[0], y.inputs[2]); nt.links.new(y.outputs[0], x.inputs[2])
    else: nt.links.new(t.outputs[0], x.inputs[2])
    nt.links.new(x.outputs[0], out.inputs[0]); return m
def build(t=0.):
    import cv2, glob; g = np.random.default_rng(8); cam = begin(35); cam.data.clip_start = .02; cam.data.clip_end = 5000; HD = 'goegap_road'
    _, _, w0 = sun_in(HD, '4k', 0.); ROT = w0[1]-116.; hdri(HD, '4k', ROT, 1.25); d, pk, w = sun_in(HD, '4k', ROT); print('sun', d, pk, w)
    S = 2.6; H = cv2.imread(glob.glob(PH+'tex/mud_cracked_dry_03/Displacement_4k.*')[0], cv2.IMREAD_UNCHANGED).astype(np.float32); H = (H if H.ndim == 2 else H[..., 0]); H = cv2.GaussianBlur((H-H.min())/(H.max()-H.min()), (0, 0), 2.)
    B = np.array([.45, 0., 0.]); D_ = np.array([.62, -.78]); D_ /= np.linalg.norm(D_); L_ = np.array([-D_[1], D_[0]])
    def track(x, y): px, py = x-B[0], y-B[1]; return px*D_[0]+py*D_[1], px*L_[0]+py*L_[1]
    def hill(x, y):
        s, l = track(x, y); rut = -.10*np.exp(-(l/.9)**4)*np.clip(.3-s, 0, 1)*np.clip((60+s)/50, 0, 1); return rut+.09*np.sin(x*.21+1.)*np.cos(y*.17)+.05*np.sin(x*.53+y*.31)+2.6*np.clip((np.hypot(x, y)-50)/220, 0, 1)**2*(1+np.sin(x*.017+2)*np.cos(y*.011))
    def ground(x, y):
        u, v = (np.asarray(x, float)/S % 1)*H.shape[1], (1-np.asarray(y, float)/S % 1)*H.shape[0]; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u-i, v-j; h, w = H.shape; q = lambda r, c: H[r % h, c % w]; return hill(x, y)+.085*((q(j, i)*(1-a)+q(j, i+1)*a)*(1-b)+(q(j+1, i)*(1-a)+q(j+1, i+1)*a)*b-.75)
    mud = pbr('mud', 'mud_cracked_dry_03', '4k', S, 1.4, tint=(.492, .82, .46))
    def patch(name, xs, ys): X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = ground(X, Y); n, m = X.shape; q = np.arange(n*m).reshape(n, m); Q = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); V = np.stack([X, Y, Z], -1).reshape(-1, 3); np_mesh(name, V, Q, mud, V[Q.ravel(), :2], smooth=True)
    patch('near', np.linspace(-5.5, 6.5, 1500), np.linspace(-14., 0., 1750)); patch('mid', np.linspace(-46, 46, 900), np.linspace(0., 60, 640)); patch('far', np.linspace(-900, 900, 420), np.linspace(60, 1500, 320)); patch('sideL', np.linspace(-80, -5.5, 420), np.linspace(-14., 0., 150)); patch('sideR', np.linspace(6.5, 80, 420), np.linspace(-14., 0., 150))
    R = 2.35; B[2] = R+float(hill(np.array([B[0]]), np.array([B[1]]))[0])-.02; o = ball('dot', R, lacquer(hex_='#0A33E6', dust=.06), tuple(B), 256); o.rotation_euler = (.6, .3, .9)
    by = {}
    for i, size in (('flower_ursinia', .40), ('flower_gazania', .34), ('flower_empodium', .26)): by[i] = [(ob.data, size/max(ob.dimensions)) for n, ob in model(i, lambda n: 'LOD1' in n).items()]; [through(m) for me, _ in by[i] for m in me.materials]
    col = bpy.context.scene.collection.objects; N_ = 120000; s = .9-np.r_[g.random(52000)*13., 12+g.random(38000)**1.2*32, 42+g.random(30000)**1.5*180]; W = 1.75+.86*np.maximum(.9-s, 0)**.88; l = g.uniform(-1, 1, N_)*W; l = np.sign(l)*np.abs(l); x, y = B[0]+s*D_[0]+l*L_[0], B[1]+s*D_[1]+l*L_[1]; e = 1-np.abs(l)/W+.10*np.sin(s*1.7+l*2)+.07*np.sin(s*6.1); clump = np.sin(x*1.9+np.sin(y*1.3)*1.4)+np.sin(y*2.1+np.sin(x*.9)*1.7); keep = (e > .03) & (np.hypot(x-B[0], y-B[1]) > 1.05) & (g.random(N_) < np.clip(.72+.2*clump, .2, 1)*np.clip(e*5, .15, 1)); x, y, s, l, e = x[keep], y[keep], s[keep], l[keep], e[keep]; z = ground(x, y); grow = np.clip(.12+(.9-s)/2.6, .06, 1)*np.clip(.35+e*2.2, 0, 1); K = list(by); ks = g.random(len(x)); kinds = np.where(ks < .50, 1, np.where(ks < .90, 0, 2)); ru = g.uniform(size=(len(x), 6))
    for i in range(len(x)):
        L = by[K[kinds[i]]]; me, q = L[int(ru[i, 0]*len(L))]; q *= grow[i]*(.72+.65*ru[i, 1])*(1. if s[i] > -30 else 1.7); ob = bpy.data.objects.new('fl%05d' % i, me); col.link(ob); ob.location = (x[i], y[i], z[i]-.006); ob.rotation_euler = ((ru[i, 2]-.5)*.3, (ru[i, 3]-.5)*.3, ru[i, 4]*6.283); ob.scale = (q, q, q*(.95+.4*ru[i, 5]))
    for i in range(150):                                                                     # the first ones have already reached the lens
        px, py = -3.55+g.normal(0, .55), -9.75+g.normal(0, .55); L = by[K[1 if g.random() < .6 else 0]]; me, q = L[g.integers(len(L))]; q *= g.uniform(.75, 1.25)*(1 if px < -2.9 else .55); ob = bpy.data.objects.new('fn%03d' % i, me); col.link(ob); ob.location = (px, py, float(ground(np.array([px]), np.array([py]))[0])-.006); ob.rotation_euler = (g.normal(0, .12), g.normal(0, .12), g.uniform(0, 6.28)); ob.scale = (q, q, q*1.25)
    print(len(x), 'flowers')
    # petals and crumbs in the air behind the ball
    n = 1500; a = g.uniform(0, 6.28, n); u = g.random(n); P = np.stack([B[0]-D_[0]*(.2+7.5*u)+np.cos(a)*(2.1+2.4*u*g.random(n)), B[1]-D_[1]*(.2+7.5*u)+np.sin(a)*(2.1+2.4*u*g.random(n)), .1+5.2*g.random(n)**1.6*(1-.3*u)], 1); sz = g.uniform(.012, .034, n); th = np.linspace(0, 2*math.pi, 9)[:-1]; pet = np.stack([np.cos(th), .42*np.sin(th), .18*np.cos(th)**2], 1); V, Q, b = [], [], 0
    for i in range(n): M = np.array(Quaternion(g.normal(size=4)).normalized().to_matrix()); V.append(pet*sz[i]@M.T+P[i]); Q += [[b, b+1, b+2, b+3], [b, b+3, b+4, b+7], [b+4, b+5, b+6, b+7]]; b += 8
    np_mesh('petals', np.concatenate(V), Q, through(principled('petal', '#FF7A0C', rough=.6), .5), smooth=True); M = [q for n_, q in model('quiver_tree_01').items()]; M.sort(key=lambda q: -len(q.data.vertices)); q = M[0]
    for px, py, k in ((-13., 34., 1.0), (15., 60., 1.1)): ob = bpy.data.objects.new('tree%.0f' % px, q.data); col.link(ob); ob.location = (px, py, float(ground(np.array([px]), np.array([py]))[0])-.05); ob.scale = (k,)*3
    M = [q for n_, q in model('namaqualand_stones_01').items()]
    for i, (px, py, k) in enumerate(((4.6, -4.2, 1.2), (-3.0, -6.6, 1.0), (6.1, 1.6, 1.6), (3.0, -8.2, .8))): ob = bpy.data.objects.new('st%d' % i, M[i % len(M)].data); col.link(ob); ob.location = (px, py, float(ground(np.array([px]), np.array([py]))[0])-.02); ob.rotation_euler = (0, 0, i*1.7); ob.scale = (k,)*3
    sun('key', Vector(d), 7.5, '#FFC98A', .6); f = area('bounce', (3.5, -9., 5.), (0, 0, .5), 7, 260, '#BFD2FF'); f.visible_camera = f.visible_glossy = False
    motes(700, ((-7, 8), (-10.5, 4), (.1, 3.4)), (.0015, .007), '#FFD9A6', 3.)
    look(cam, (-2.35, -11.5, 1.75), (-.62, 1.5, 3.05), -1.5, 25, 4., (B[0], B[1]-R*.8, 2.)); uv = sun_at(cam, d); print('sun in the picture', uv); air = lambda A: flare(rays(A, uv, .55, .95, .75), uv, .55); return cam, dict(ev=.30, pre=air, bloom=.09, thr=1., vig=.20, contrast=1.15, sat=1.10, lilac=.8, deep=7., clean=.55, halo=.03, grain_amt=.018)
