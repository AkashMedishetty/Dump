"""520-620. finish line. The gap between two doors is a line of light. It bursts open: the hall, the people, the stage. We run down the aisle on the line, over their heads, up to the wall that says what the poster promised."""
from line.kit import *
from phe3d.stage import person
from room.night import shaft, chords
A = START['l12_finish']; BOUNCES = (3, 1); YSTG, YLED, WL, HL, ZL = 1380., 1700., 760., 1180., 80.
BLUE_, WHITE_ = np.array([.0546, .097, .9623], np.float32), np.array([1.5, 1.5, 1.5], np.float32)
def wall_pic(t, w=720, h=1118):
    """What the LED wall shows at time t: 0 blue, 1 white. The poster again, but now it says Today."""
    from line.ui.art import halftone, put; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); m = 54; rise = out5(ramp(t, 14, 44)); halftone(im, w*.585, h*(.86-.50*rise), w*.36, 24); s = 'Today.'; n = int(ramp(t, 40, 52)*6.99); put(d, (m, h*.735), s[:n], 'ExpandedExtraBold', 168); e = smooth(ramp(t, 34, 52)); d.rectangle([m, h*.785, m+(w-2*m)*e, h*.792], fill=255)
    if t > 52: put(d, (m, h*.853), '12.03.27', 'ExpandedSemiBold', 40); put(d, (w-m, h*.853), 'Hyderabad', 'ExpandedSemiBold', 40, a='rs')
    return np.asarray(im, np.float32)/255
def streamers(FR, T_, mats, n=130, N=44):
    """Paper streamers from both sides of the stage, the moment the wall says Today. The head flies, the ribbon follows its way, slows down in the air and falls in curls."""
    g = np.random.default_rng(21); U = np.linspace(0, 1, n); k = .15; S = []
    for i in range(N): sx = 1 if i % 2 else -1; late = i >= N*.62; d = np.array([-sx*g.uniform(-.04, .52), g.uniform(-.40, .02), 1.]); d /= np.linalg.norm(d); S.append(dict(p=np.array([sx*g.uniform(385, 455), YSTG+g.uniform(-40, 40), 66.]), v=d*g.uniform(112, 196), t0=(41 if not late else 55)+g.uniform(0, 3.5), vt=g.uniform(7., 12.), T=g.uniform(6., 10.), H=g.uniform(170, 420), turns=g.uniform(7., 13.), rad=g.uniform(7, 17), ph=g.uniform(0, 6.28), w=g.uniform(5.5, 9.), sg=1 if g.random() > .5 else -1, sw=g.uniform(10, 34)))
    def strip(s, t):
        q = np.maximum(t-s['t0']-U*s['T'], 0.); e = 1-np.exp(-k*q); P = s['p']+s['v']/k*e[:, None]; P[:, 2] += s['vt']/k*e-s['vt']*q; c = np.clip((q-3)/12, 0, 1); a = s['rad']*c*c*(3-2*c)*(.35+.65*U); h = s['sg']*(2*math.pi*s['turns']*U+.30*t)+s['ph']; w = np.clip((q-3)/20, 0, 1); P[:, 2] += s['H']*(U-.3)*w*w*(3-2*w); P[:, 0] += a*np.cos(h)+s['sw']*np.sin(q*.17+s['ph']*2+U*2.2)*w; P[:, 1] += a*np.sin(h); T = np.gradient(P, axis=0)+[0, 0, 1e-6]; T /= np.linalg.norm(T, axis=1)[:, None]; R = np.stack([np.cos(h), np.sin(h), 0*h], 1); W = np.cross(T, R); W /= np.maximum(np.linalg.norm(W, axis=1), 1e-6)[:, None]; W *= s['w']/2*np.minimum(1, q*2)[:, None]; return np.vstack([P-W, P+W])
    for m, mat in enumerate(mats):
        L = S[m::len(mats)]; V = [np.vstack([strip(s, T_(f)) for s in L]) for f in FR]; Q = [(b*2*n+j, b*2*n+j+1, b*2*n+n+j+1, b*2*n+n+j) for b in range(len(L)) for j in range(n-1)]; o = mesh_obj('streamer%d' % m, V[0], Q, mat, True); shape_anim(o, FR, V); o.visible_shadow = False
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); world('#0C2A9E', '#030720', .10); g = np.random.default_rng(7)
    # foyer: dark lacquer doors in a dark wall
    dl = principled('l-door', '#0B0A46', rough=.22, coat=.8, coat_rough=.06, spec=.5); wl = principled('l-foyer', '#0A0B3C', rough=.6); st = principled('l-steel', '#D8DDE8', rough=.22, metal=1.); W2, HD = 112., 286.
    for sx in (-1, 1):
        h = empty('hinge', (sx*W2, 0, 0)); rbox('door', W2-.35, 6, HD, .6, dl, loc=(-sx*W2/2, 0, HD/2), parent=h); tube('bar', [(-sx*(W2-11), -7.5, 84), (-sx*(W2-11), -7.5, 168)], 1.7, st, 24, 4, h); [tube('foot', [(-sx*(W2-11), -7.5, z), (-sx*(W2-11), -2, z)], 1.1, st, 16, 3, h) for z in (90, 162)]; bake(h, FR, [Matrix.Translation((sx*W2, 0, 0)) @ Matrix.Rotation(-sx*math.radians(1.3+103*back(ramp(T_(f), 0, 9), .8)), 4, 'Z') for f in FR]); rbox('wall', 900, 12, 900, .5, wl, loc=(sx*(W2+452), 2, 450))
    rbox('lintel', 2*W2+8, 12, 620, .5, wl, loc=(0, 2, HD+312)); fl = principled('l-hallfloor', '#0A1140', rough=.16, spec=.5, coat=.4, coat_rough=.1); mesh_obj('floor', [(-3000, -900, 0), (3000, -900, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], fl, False); area('foyer', (-60, -330, 300), (0, 0, 120), 90, 1.2e5, '#6F9BFF')
    # the line down the aisle, up the stage
    em = emission('l-way', '#2F6BFF', 9.); mesh_obj('way', [(-3.2, -400, .3), (3.2, -400, .3), (3.2, YSTG-2, .3), (-3.2, YSTG-2, .3)], [(0, 1, 2, 3)], em, False); mesh_obj('way2', [(-3.2, YSTG-2.2, 0), (3.2, YSTG-2.2, 0), (3.2, YSTG-2.2, 62), (-3.2, YSTG-2.2, 62)], [(0, 1, 2, 3)], em, False); mesh_obj('way3', [(-3.2, YSTG, 62.4), (3.2, YSTG, 62.4), (3.2, YLED, 62.4), (-3.2, YLED, 62.4)], [(0, 1, 2, 3)], em, False)
    # people
    cl = [principled('l-cloth%d' % i, c, rough=.8, sheen=.6, sheen_tint='#8FB2FF') for i, c in enumerate(('#0D1240', '#16226E', '#0A0C28', '#24357E'))]; kinds = [person(s, p, cl[i % 4], .016) for i, (s, p) in enumerate(((1, 'rest'), (2, 'clap'), (3, 'rest'), (4, 'clap'), (5, 'rest'), (6, 'clap'), (7, 'rest'), (8, 'rest')))]; me = [link_out(k) for k in kinds]; n = 0
    for r in range(17):
        y = 300+r*62.
        for c in range(-6, 6):
            x = (c+.5)*58+(18 if r % 2 else -10); x += 26 if x > 0 else -26
            if abs(x) < 62: continue
            o = link(bpy.data.objects.new('p', me[int(g.integers(8))])); o.location = (x+g.normal(0, 6), y+g.normal(0, 9), 0); o.scale = (100*g.uniform(.95, 1.04),)*3; o.rotation_euler = (0, 0, -math.atan2(x, 1900-y)*.6+g.normal(0, .12)); n += 1
    # stage, wall of light, truss, beams
    dk = principled('l-deck', '#0A1670', rough=.10, coat=.8, coat_rough=.03); rbox('deck', 1500, YLED-YSTG+80, 60, 1., dk, loc=(0, (YSTG+YLED+80)/2, 31)); m = bpy.data.materials.new('l-led'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; im = bpy.data.images.new('led', 720, 1118, alpha=False, float_buffer=True, is_data=True); tx = N('ShaderNodeTexImage'); tx.image = im; tx.interpolation = 'Linear'; e = N('ShaderNodeEmission'); K_(tx.outputs[0], e.inputs[0]); o_ = N('ShaderNodeOutputMaterial'); K_(e.outputs[0], o_.inputs[0])
    led = mesh_obj('led', [(-WL/2, YLED, ZL), (WL/2, YLED, ZL), (WL/2, YLED, ZL+HL), (-WL/2, YLED, ZL+HL)], [(0, 1, 2, 3)], m, False); uvs(led, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); led.visible_diffuse = False; rbox('frame', WL+16, 10, HL+16, 1., principled('l-ledf', '#05060F', rough=.5), loc=(0, YLED+6, ZL+HL/2)); al = alu('l-truss', '#C9CFDC', .28, 2, .5); tr = []
    for sx in (-1, 1): tr += chords((sx*440, YLED-60, 62), (sx*440, YLED-60, 1330), 34, 2.6, 1.2, 36)
    tr += chords((-900, YLED-60, 1320), (900, YLED-60, 1320), 34, 2.6, 1.2, 36); tr += chords((-900, 900, 1120), (900, 900, 1120), 34, 2.6, 1.2, 36); merged('truss', tr, [al]); ks = []
    for i, (x, y, z, tx_, ty) in enumerate(((-560, YLED-70, 1240, -300, 500), (560, YLED-70, 1240, 300, 500), (-700, YLED-70, 1240, -760, 700), (700, YLED-70, 1240, 760, 700), (-430, 900, 1090, -90, 420), (430, 900, 1090, 90, 420), (-250, 900, 1090, -420, 260), (250, 900, 1090, 420, 260))): ks.append(shaft((x, y, z), (tx_, ty, 0), 9, 74, 'l-shaft%d' % (i // 2), ('#CFE0FF', '#7FA6FF', '#FFD9A0', '#CFE0FF')[i // 2])); q = lathe('lens', [(0, 0), (11, 0)], emission('l-lens%d' % i, '#FFFFFF', 14.), 32); q.location = (x, y-3, z-3); d_ = Vector((tx_-x, ty-y, -z)); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = d_.to_track_quat('-Z', 'Y')
    on = lambda t: ramp(t, 14, 30); wall_l = area('wall', (0, YLED-20, ZL+HL/2), (0, 0, 60), WL, 1., '#4F86FF', HL); wall_l.visible_glossy = False; bake_value(wall_l.data, 'energy', FR, [2.6e6+2.2e6*on(T_(f)) for f in FR]); warm = area('warm', (0, 860, 1080), (0, 500, 0), 700, 1., '#FFBE7A', 160); warm.visible_glossy = False; bake_value(warm.data, 'energy', FR, [4.2e6*on(T_(f)) for f in FR]); side = [area('sd', (sx*820, 700, 420), (0, 700, 100), 200, 4.2e6, '#7FA6FF', 260) for sx in (-1, 1)]
    if max(T_(f) for f in FR) > 40: streamers(FR, T_, [principled('l-str%d' % i, c, rough=.42, spec=.4, coat=.3, emit=e_, emit_hex=c) for i, (c, e_) in enumerate((('#FFFFFF', .30), ('#1C55EE', .55), ('#FFFFFF', .30), ('#E9B65E', .22)))])
    def each(f):
        t = T_(f); a = wall_pic(t)[::-1, :, None]; grid_ = .90+.10*np.minimum(1, np.abs(np.sin(np.arange(1118)*math.pi/2.)))[:, None, None]; q = np.ones((1118, 720, 4), np.float32); q[..., :3] = (BLUE_*(1-a)+WHITE_*a)*grid_; im.pixels.foreach_set(q.ravel()); im.update()
        for i, k in enumerate(ks): k.default_value = (1.5, 1.2, 1.1, 1.0)[i // 2]*on(t-(i % 4)*1.5)
    def fn(t):
        k = path_cam([(-3, (0, -330, 138), (0, 0, 140), 0., 32, 5.6), (3, (0, -262, 138), (0, 300, 142), 0., 31, 5.6), (11, (0, -60, 146), (0, 700, 170), 3., 27, 5.6), (22, (-8, 190, 176), (0, 1100, 260), -5., 24, 5.6), (36, (22, 470, 268), (0, 1500, 430), 4., 23, 5.6), (52, (-10, 660, 330), (0, 1650, 560), -2., 23, 5.6), (68, (0, 740, 470), (0, 1700, 610), 0., 22, 5.6), (84, (0, 800, 590), (0, 1700, 640), 0., 22, 5.6), (103, (0, 850, 650), (0, 1700, 650), 0., 22, 5.6)])(t); k['focus'] = float(spline(t, [(-3, 330.), (6, 420.), (22, 600.), (40, 700.), (60, 760.), (103, 740.)])); return k
    Cam(cam, lambda f: fn(T_(f)), FR); return each, lambda f: dict(bloom=.14, thr=1.1, halo=.03, vig=.18, contrast=1.08, ink=.03)
