"""156-204 March. A cloud of blue and white powder bursts open in the sun; in the middle of it, clean and clear, the digits."""
from ten.year27.things import *
from ten.year27 import powder as PW
A = START['y03_powder']; K_ = .12
def card_(name, F):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, e, tr, mx, o = [N('ShaderNode'+q) for q in ('TexImage', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial')]; ho = N('ShaderNodeTexImage'); t.interpolation = ho.interpolation = 'Cubic'; t.extension = ho.extension = 'EXTEND'; K(t.outputs[0], e.inputs[0]); K(ho.outputs[0], tr.inputs[0]); K(e.outputs[0], mx.inputs[0]); K(tr.outputs[0], mx.inputs[1]); K(mx.outputs[0], o.inputs[0]); q = mesh_obj(name, [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, False); u = q.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); q.visible_diffuse = q.visible_shadow = q.visible_glossy = False; return q, t, ho
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=238, el=44, power=5.4, hex_='#FFF0D8', sky_hex='#5E93FF', sky=.65, angle=.5); d = Vector(s_['dir']); backdrop(900, '#EAF1FF', '#FFFFFF', 3000, -300, 200, .0, 1.02)
    w_ = principled('y-clean', '#FDFDFB', rough=.24, spec=.5, coat=.4, coat_rough=.05); [smooth_by_angle(solid_digit('d%d' % i, L_, K_, 6., .55, w_)) for i, (c, L_) in enumerate(outlines())]
    L = Lens(K_, 50, fstop=16., size=1.15); L.go(cam, FR); sc = bpy.context.scene; W, H = (sc.render.resolution_x*sc.render.resolution_percentage//100, sc.render.resolution_y*sc.render.resolution_percentage//100); q = min(1., 700/W); w, h = int(W*q), int(H*q); lay = [card_('back', FR), card_('front', FR)]; u = 100*K_; cl = PW.Cloud(np.clip(_soft(), 0, 1), (-600, 750), .5, d[:])
    dep = {0: L.D+36., 1: L.D-26.}
    for i, (o, t, ho) in enumerate(lay):
        M = []
        for f in FR: sc.frame_set(f); M.append(cam.matrix_world @ Matrix.Translation((0, (cam.data.shift_y)*36./50*dep[i], -dep[i])) @ Matrix.Diagonal((dep[i]*18/50*9/16, dep[i]*18/50, 1, 1)))
        bake(o, FR, M)
    cb, cw = LIN('#1546F0')*1.15, LIN('#8DB6FF')*1.0; sun_, sky_ = np.array([1.12, 1.03, .92]), np.array([.13, .20, .40])
    def each(f):
        Mc = np.array(cam.matrix_world); E = Mc[:3, 3]/u; O = cl.draw(T_(f), E, Mc[:3, :3], h*50/36., w, h, cam.data.shift_y*36./50, ((.34, 4.4), (-2.6, -.34)), (cb, cw, sun_, sky_))
        from scipy.ndimage import gaussian_filter; O = [gaussian_filter(a, (.9, .9, 0)) for a in O]
        for (o, t, ho), a in zip(lay, O):
            for n, v in ((t, a[..., :3]), (ho, 1-a[..., 3:4].repeat(3, 2))):
                if n.image is None: n.image = bpy.data.images.new('pw', w, h, alpha=False, float_buffer=True, is_data=True)
                q_ = np.ones((h, w, 4), np.float32); q_[..., :3] = v[::-1]; n.image.pixels.foreach_set(q_.ravel()); n.image.update()
    # single grains that fly ahead of the cloud and glitter
    g = np.random.default_rng(6); gm = [principled('y-gr0', '#1C55EE', rough=.8), principled('y-gr1', '#FFFFFF', rough=.8)]; bm = [link_out(ball('g', 1., m, seg=8)) for m in gm]
    for i in range(520):
        a = g.uniform(-.2, 1.2)*math.pi; far = g.uniform(300, 1150); y = g.uniform(-26, 30); r = g.uniform(.10, .34); o = link(bpy.data.objects.new('g', bm[int(g.uniform() < .45)])); M = []; ex = lambda t: 1-math.exp(-max(t+7.5, .05)/5.)
        for f in FR: t = T_(f); s = far*ex(t)*(1+.004*t); M.append(Matrix.Translation((math.cos(a)*s*.8*K_, y*ex(t), (-200+math.sin(a)*s-.10*max(t, 0)**2)*K_)) @ Matrix.Scale(r, 4))
        P0 = (math.cos(a)*far*.8, -200+math.sin(a)*far)
        if y < 0 and dist(P0)[0] > -20: bpy.data.objects.remove(o); continue
        bake(o, FR, M)
    return each, lambda f: dict(bloom=.06, vig=.10, contrast=1.08, sat=1.04)
def _soft():
    """The digits as seen from the side of the lens, a little wider, soft."""
    from scipy.ndimage import gaussian_filter
    x, y = np.meshgrid(np.arange(600)*2-600., 750-np.arange(700)*2.); return gaussian_filter(np.clip((dist(np.stack([x.ravel(), y.ravel()], 1)).reshape(x.shape)+26)/18, 0, 1), 3)
