"""310-350. bassline. A tube of light turns on its side and is a string. It is struck on the beat: drops of water leap off it in slow motion, and behind it a wall of loudspeakers breathes."""
from line.kit import *
A = START['l08_bass']; BOUNCES = (6, 1); HITS = (2, 10, 20, 25, 30); SLOW = 7.5
def amp(t): return sum((1.0 if h in (2, 20) else .72)*math.exp(-(t-h)/7.)*(t >= h) for h in HITS[:0]) or max([0.]+[(1.05 if h in (10, 30) else .8)*math.exp(-(t-h)/8.5) for h in HITS if t >= h])
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); world('#0A1440', '#02030C', .10); L_ = 46.; n = 1500; x = np.linspace(-L_/2, L_/2, n); sg = 18; a = 2*math.pi*np.arange(sg)/sg; r = .185*(1+.10*np.abs(np.sin(x*math.pi*9.))); st = principled('l-string', '#1647E8', rough=.24, metal=.35, coat=.5, coat_rough=.1, spec=.6)
    def off(t): A_ = amp(t); return A_*(.95*np.cos(math.pi*x/L_)+.35*np.sin(2*math.pi*x/L_)*math.sin(t*.9))
    def V(z): return np.stack([np.repeat(x, sg), (r[:, None]*np.cos(a)).ravel(), (z[:, None]+r[:, None]*np.sin(a)).ravel()], 1)
    FQ, SH = [], []
    for f in FR: z = off(T_(f)); FQ += [f-.25, f+.25]; SH += [V(z), V(-z)]
    o = mesh_obj('string', SH[0], [(i*sg+j, i*sg+(j+1) % sg, (i+1)*sg+(j+1) % sg, (i+1)*sg+j) for i in range(n-1) for j in range(sg)], st); shape_anim(o, FQ, SH)
    g = np.random.default_rng(12); w = principled('l-water2', '#FFFFFF', rough=0., trans=1., ior=1.33, spec=.5); M = []
    for k in range(3): v, q = ball_part((0, 0, 0), 1., (1, 1, 1+.16*k), 12, 18); M.append(link_out(mesh_obj('drop', v, q, w)))
    for h in HITS:
        for i in range(70 if h in (2, 10, 30) else 38):
            x0 = g.normal(0, 6.5); s = float(np.clip(g.lognormal(-2.55, .55), .02, .22)); up_ = 1 if g.random() < .74 else -1; v = np.array([g.normal(0, 16), g.normal(0, 20), up_*g.uniform(22, 96)*(1.25 if h in (10, 30) else 1.)]); d = link(bpy.data.objects.new('d', M[int(g.integers(3))])); ax = Vector(g.normal(0, 1, 3)).normalized(); tw = g.uniform(-9, 9)
            def m(f): t = max(0., (T_(f)-h)/24./SLOW); p = np.array([x0, 0, .2*up_])+v*t+np.array([0, 0, -.5*981*t*t]); return Matrix.Translation(p) @ Matrix.Rotation(tw*t*6, 4, ax) @ Matrix.Scale(s*min(1., .3+t*30), 4)
            bake(d, FR, [m(f) for f in FR], [T_(f) >= h for f in FR])
    # the wall of loudspeakers, far out of focus
    cab = coat('l-cab', '#0B0D16', .55, .3); cone = principled('l-cone', '#15171F', rough=.62); sur = principled('l-sur', '#05060A', rough=.4); cap_ = principled('l-dcap', '#1A1D28', rough=.35); ch = chrome(); D = 74.
    for i in range(-2, 3):
        for j in range(-3, 4):
            c = (i*50., 90., j*50.+4); rbox('cab', 48.6, 40, 48.6, 1.4, cab, loc=(c[0], c[1]+22, c[2])); rt = empty('drv', c); rt.rotation_euler = (math.pi/2, 0, 0); lathe('rim', [(19.4, 0), (21.6, 0), (21.8, .9), (19.4, 1.1), (19.2, 0)], ch, 72, rt); mv = empty('cone', (0, 0, 0), rt); lathe('sur', [(15.8, 0), (16.6, 1.5), (17.7, 1.9), (18.8, 1.4), (19.4, .3)], sur, 72, rt); lathe('cone', [(5.2, -6.5), (15.9, 0)], cone, 72, mv); lathe('cap', [(0, -4.0), (2.4, -4.5), (4.4, -5.6), (5.3, -6.6)], cap_, 48, mv); bake(mv, FR, [Matrix.Translation((0, 0, 2.6*amp(T_(f)-.4)*math.cos((T_(f)-.4)*2.2))) for f in FR])
    area('gold', (70, -10, 60), (0, 0, 0), 26, 16000., '#FFB964'); area('blue', (-80, 10, 34), (0, 0, 0), 30, 15000., '#3B74FF'); area('wall', (-40, 20, 130), (0, 90, 0), 70, 120000., '#4A7DFF'); area('wall2', (120, 10, -20), (40, 90, 0), 50, 90000., '#FFB25A'); area('top', (0, -30, 60), (0, 0, 0), 14, 5200., '#FFFFFF')
    def shake(t, k): return sum(.16*math.exp(-(t-h)/2.6)*math.sin((t-h)*2.4+k*2+h) for h in HITS if t >= h)
    K = [(-3, (0, -26., 1.), (0, 0, 0), -90., 50, 2.4), (4, (-1., -27., 1.6), (0, 0, .4), -12., 50, 2.4), (12, (-7., -25., 3.), (-.6, 0, .9), 5., 48, 2.2), (24, (-16., -18.5, 4.4), (.6, 0, .9), 12., 44, 2.0), (34, (-21.5, -9., 3.4), (-1., 0, .3), 7., 42, 2.0), (43, (-23., -2.6, .6), (-6., 0, 0.), -14., 40, 2.4)]; pc = path_cam(K)
    def fn(f): t = T_(f); k = pc(t); k['loc'] = tuple(np.array(k['loc'])+[shake(t, 0), 0, shake(t, 1)]); k['roll'] += 3*shake(t, 2); k['focus'] = (k['at'][0]*.4, 0, 0); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.20, thr=1.0, halo=.03, vig=.24, contrast=1.12, ink=.03)
