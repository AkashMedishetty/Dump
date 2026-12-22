"""474-522. Silver service. A mirror-polished cloche holds the whole hall in its curve. It lifts on the beat. Under it, on fine porcelain: a biscuit, with the words baked in."""
from room.kit import *
from remember.things import Tray
from remember.world import cast
from scipy.ndimage import gaussian_filter
A = START['r10_feed']; BW_, BH_ = 11.4, 9.0
def biscuit():
    """A butter biscuit as a relief: scalloped edge, raised rim, soft raised letters, docker holes, a browned skin."""
    nx, ny = 520, 412; px = nx/BW_; W_, H_ = nx, ny; im = np.zeros((ny, nx), np.float32); pil = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(pil); f = ImageFont.truetype(TTF % 'ExpandedExtraBold', 82); d.text((W_/2, H_*.475), 'We', 255, font=f, anchor='ms'); d.text((W_/2, H_*.695), 'feed it.', 255, font=f, anchor='ms'); L_ = gaussian_filter(np.asarray(pil, np.float32)/255, 1.6); Y, X = np.mgrid[0:ny, 0:nx]; x, y = (X-nx/2+.5)/px, (ny/2-Y-.5)/px
    a, b = BW_/2-.35, BH_/2-.35; per = lambda u, v: .13*np.abs(np.sin(u*math.pi/.62))*(v > 0)+0; ex, ey = np.abs(x)/a, np.abs(y)/b; q = (ex**9+ey**9)**(1/9); an = np.arctan2(y/b, x/a); arc = np.where(ex > ey, y, x); sc = .20*np.abs(np.sin(arc*math.pi/.70)); dist = (1-q)*b+sc-.10; g = np.random.default_rng(3); n1 = gaussian_filter(g.normal(0, 1, (ny, nx)), 2.2)*4; n2 = gaussian_filter(g.normal(0, 1, (ny, nx)), 14)*26; n3 = gaussian_filter(g.normal(0, 1, (ny, nx)), .8)*1.6
    edge = np.clip(dist/.34, 0, 1); dome = np.sqrt(np.clip(1-(1-edge)**2, 0, 1)); rim = np.exp(-((dist-.62)/.15)**2); h = .66*dome+.12*rim+.21*L_+.010*n1+.018*n2+.006*n3
    for u in np.linspace(-a+1.15, a-1.15, 8):
        for v in (-b+1.05, b-1.05): h -= .30*np.exp(-(((x-u)**2+(y-v)**2)/.0085))
    toast = np.clip(.26+.46*L_+.34*rim+.62*np.clip(1-dist/.42, 0, 1)+.10*n2+.05*n1, 0, 1); return x, y, np.where(dist > 0, h, -.02), toast, dist
def hall_picture(w_=2048, h_=1024, turn=152., eye_=90.):
    """What polished silver sees: the blue hall all around, tall windows on two sides, their glow on the walls and their long image in the floor. An equirectangular picture, linear."""
    U, V = np.meshgrid((np.arange(w_)+.5)/w_, (np.arange(h_)+.5)/h_); az = (.5-U)*2*math.pi+math.radians(turn); el = (.5-V)*math.pi; d = np.stack([np.cos(az)*np.cos(el), np.sin(az)*np.cos(el), np.sin(el)], -1); R_, T_ = 700., 760.
    def look(d, z0):
        """Colour along each ray that starts at height z0 and goes to a wall or the ceiling."""
        q = R_/np.maximum(np.abs(d[..., :2]).max(-1), 1e-6); z = z0+q*d[..., 2]; ax = np.abs(d[..., 0]) > np.abs(d[..., 1]); s_ = np.where(ax, d[..., 1], d[..., 0])*q; up = z > T_; k = (s_+R_) % 466.67-233.33; u, v = k/165., (z-60)/600.; win = (np.abs(u) < 1) & (v > 0) & (v < 1) & ax; bar = (np.abs((np.abs(u)*1.5) % 1-.5) > .465) | (np.abs((v*6) % 1-.5) > .465); W = (win & ~bar & ~up).astype(np.float32); return W, z, up
    W, z, up = look(d, eye_); fl = z < 0; dm = d*[1, 1, -1]; Wm, zm, um = look(dm, -eye_*.0+eye_); glow = gaussian_filter(W, 60, mode=('nearest', 'wrap'))+.6*gaussian_filter(W, 18, mode=('nearest', 'wrap')); wall = np.array([.004, .035, .42])*(.35+3.2*glow[..., None]); ceil_ = np.array([.003, .012, .16])*(.8+3.*glow[..., None]); C = np.where(up[..., None], ceil_, wall)+W[..., None]*np.array([2.5, 2.55, 2.6]); Wf = gaussian_filter(Wm*(~um), (9, 1.5), mode=('nearest', 'wrap')); floor = np.array([.004, .045, .50])*(.55+1.6*glow[..., None])+Wf[..., None]*np.array([.55, .72, 1.1]); return np.where(fl[..., None], floor, C).astype(np.float32)
def silver():
    """Polished silver: three quarters of what it shows is the hall, the rest the things around it on the table."""
    m, k = fresh('r-silver', '#E9EBEF', metal=1., rough=.03)
    if not k: return m
    b, N, K_, M, *_ = k; a = hall_picture(); h_, w_ = a.shape[:2]; im = bpy.data.images.new('hall', w_, h_, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; q = np.ones((h_, w_, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.update()
    tx = N('ShaderNodeTexEnvironment'); tx.image = im; K_(N('ShaderNodeTexCoord').outputs['Reflection'], tx.inputs[0]); e = N('ShaderNodeEmission'); K_(tx.outputs[0], e.inputs[0]); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = .95; out = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'); K_(b.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], out.inputs[0]); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; w = World('white', (), ring=False, lit=(2, 4), at_u=.5, win=(270, 46, 540), pitch=420., bars=(1, 3), fill=.95, power=7.4); k0 = frame((0, 0, 2.2), 90., 60., 33., .485, lens=52)
    tb = turned('table', [(0, 0), (44., 0), (45., -.4), (45.4, -1.6), (44., -3.), (0, -3.)], principled('r-table', '#1247CC', rough=.16, coat=.8, coat_rough=.05, spec=.4), 180, 1); tb.location = (0, 0, 3.1)
    ch = principled('r-china', '#FBFBFA', rough=.12, spec=.5, coat=.6, coat_rough=.03); pl = turned('dish', [(0, .55), (9.4, .55), (10.6, .75), (12., 1.55), (16.6, 2.3), (17., 2.42), (17.05, 2.3), (12.1, 1.2), (10., .1), (9.6, 0), (8.8, .2), (0, .25)], ch, 180, 2); pl.location = (0, 0, 3.1); pl.scale = (.70, .70, .85); ln = lathe('line', [(16.05, 2.235), (16.42, 2.30)], principled('r-line', '#1A50E0', rough=.2, coat=.5), 180); ln.location = (0, 0, 3.12); ln.scale = (.70, .70, .85)
    x, y, h, to, ds = biscuit(); ny, nx = x.shape; keep = ds > -.02; idx = -np.ones(x.shape, int); idx[keep] = np.arange(keep.sum()); V = np.stack([x[keep], y[keep], h[keep]], 1); q = np.stack([idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:], idx[:-1, :-1]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)]; me = bpy.data.meshes.new('biscuit'); me.from_pydata(V.tolist(), [], q.tolist()); me.update(); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); at = me.attributes.new('toast', 'FLOAT', 'POINT'); at.data.foreach_set('value', to[keep].astype(np.float32)); m, k = fresh('r-biscuit', '#E2B36F', rough=.62, spec=.35, sss=.25, sss_radius=(1., .55, .25)); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; an = N('ShaderNodeAttribute'); an.attribute_name = 'toast'; rp = N('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .10, (*lin('#EBC384'), 1), 1., (*lin('#8A4A18'), 1); z = rp.color_ramp.elements.new(.52); z.color = (*lin('#D2964B'), 1); P = N('ShaderNodeTexCoord').outputs['Object']; K_(M('ADD', an.outputs['Fac'], M('MULTIPLY', M('SUBTRACT', noise(P, 9., 6, .7), .5), .45)), rp.inputs[0]); K_(rp.outputs[0], b.inputs['Base Color']); K_(bump(noise(P, 22., 5, .7), .35, .03), b.inputs['Normal']); me.materials.append(m); bi = link(bpy.data.objects.new('biscuit', me)); bi.location = (0, 0, 3.60)
    TR = Tray(cast('blue'), cups=True); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('tray') and o.type == 'MESH']
    for i, (e_, tea, V_) in enumerate(TR.cups):
        if i: [setattr(o, 'hide_render', True) for o in e_.children]
        else: e_.parent = None; e_.location = (8.9, 13.6, 3.1); e_.scale = (1.12,)*3; e_.rotation_euler = (0, 0, math.radians(200))
    dm = silver(); do = empty('dome'); do.scale = (.72,)*3; pr = [(13.6, .0), (13.9, .2), (13.9, .55), (13.4, .8)]+[(13.2*math.cos(a), .9+11.2*math.sin(a)) for a in np.linspace(0, math.radians(86), 60)]+[(0, 12.12)]; lathe('dome', pr, dm, 200, parent=do); turned('knob', [(0, 16.4), (1.1, 16.3), (1.75, 15.6), (1.75, 14.9), (1.0, 14.), (.62, 13.3), (.75, 12.7), (1.9, 12.25), (2.4, 11.95)], dm, 80, 2, parent=do); lift = lambda t: 62*in2(ramp(t, 11, 24)) if t >= 11 else 0
    bake(do, FR, [Matrix.Translation((-6*in2(ramp(T_(f), 11, 24)), 5*in2(ramp(T_(f), 11, 24)), 3.75+lift(T_(f)))) @ Matrix.Rotation(math.radians(24*in2(ramp(T_(f), 11, 24))), 4, 'Y') @ Matrix.Scale(.72, 4) for f in FR], [T_(f) < 24 for f in FR])
    Pl = Place((0, 0, 0), 90.); mirror(Pl, (0, 30, 95), (0, 0, 10), 190, 120, .55, '#0B33C0', .22)
    def cam(f):
        t = T_(f); e = smooth(ramp(t, 2, 19)); s = ramp(t, 18, 48); k = frame((0, 0, 2.2+5*(1-e)), 90.-24*(1-e), 60.-32*(1-e), 41.+22*(1-e)-1.6*s, .485, lens=52); return dict(k, roll=6*(1-e), fstop=mix(.8, .30, e), focus=(0, -1., 4.4+4*(1-e)))
    w.camera(cam, F); return None, grade(w, sky=1.)
