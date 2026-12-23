"""The run. The lens reads the bars from above, slides round their ends and under them, looks up past the brass tubes, and comes out on top, close to the balls."""
from ten.dot6.things import *
from scipy.interpolate import CubicSpline
BOUNCES = (5, 2); SUN_AZ, SUN_EL = -128., 40.; SIDE = 175.; DEEPZ = 118.
# frame; the lens seen from the ball in the middle: compass direction, height angle, distance; what it looks at (x, y, z from the heart of the ladder); roll, lens, f-stop
KEYS = ((0, -96, 54, 115, 1, 4, 0, -5, 32, 11), (34, -89, 51, 117, 1, 3, 0, 2, 32, 11), (62, -110, 45, 110, 1, 0, 0, 6, 31, 11), (90, -158, 14, 100, 2, 0, -2, 4, 28, 11), (116, -150, -40, 90, 4, 0, -12, -4, 25, 11), (142, -112, -64, 88, 5, 0, -8, -7, 24, 11), (166, -60, -46, 92, 8, 0, -8, -3, 25, 11), (190, -14, -2, 92, 10, 0, 0, 3, 28, 11), (214, -44, 30, 88, 7, 0, 2, 5, 30, 11), (250, -84, 49, 114, 0, 2, 0, 1, 32, 11), (288, -96, 54, 115, 1, 4, 0, -5, 32, 11))
_K = np.array(KEYS, float); _S = CubicSpline(_K[:, 0], _K[:, 1:], bc_type='periodic')
def eye_(f):
    az, el, d, x, y, z, ro, le, fs = _S(f % 288); a, e = math.radians(az), math.radians(el); g = heart(f); return dict(loc=tuple(g+d*np.array([math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)])), at=tuple(g+[x, y, z]), roll=float(ro), lens=float(le), fstop=float(fs))
def again(me, n0, n1, **vis):
    """One object a period."""
    for n in range(n0, n1):
        o = link(bpy.data.objects.new(me.name, me)); o.location = (0, -PY*n, -PZ*n)
        for k, v in vis.items(): setattr(o, k, v)
def once(o): o.hide_render = True; return o.data
def frame_(M, n0, n1):
    """What carries the bars: two white rails, chrome posts between the bars, the cords, the brass tubes on their own rail."""
    P = lambda x, m, z: (x, -PIT*m, -DROP*m+z); parts = []; ch = []; br = []; co = []
    for x in (-CORD, CORD):
        a, b = np.array(P(x, -.5, -6.8)), np.array(P(x, 7.5, -6.8)); d = np.array([1.5, 0, 0]); h = np.array([0, 0, 2.2]); V = [a-d-h, a+d-h, a+d+h, a-d+h, b-d-h, b+d-h, b+d+h, b-d+h]; parts.append((np.array(V), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0))
        for m in range(8): p, q = P(x, m-.5, -5.), P(x, m-.5, -1.35); ch += [(*tube_part(p, q, .34, 14), 0), (*ball_part(q, .55, (1, 1, 1), 8, 14), 0), (*tube_part(p, (p[0], p[1], p[2]+.6), .8, 6), 0)]; c = P(x, m, -1.45); K = [P(x, m-.5, -1.45), (c[0], c[1]+BW/2-.3, c[2]), (c[0], c[1]-BW/2+.3, c[2]), P(x, m+.5, -1.45)]; co += [(*tube_part(u, v, .30, 12), 0) for u, v in zip(K[:-1], K[1:])]+[(*ball_part(K[1], .30, (1, 1, 1), 6, 12), 0), (*ball_part(K[2], .30, (1, 1, 1), 6, 12), 0)]
    for m in range(8):
        R, L = 4.3, TUBE[m]; c = P(0, m, -4.4); V, F = lathe_part([(R, 0), (R+.12, .06), (R+.24, 0), (R+.24, -L), (R+.12, -L-.06), (R, -L), (R, 0)], 64); br.append((V+np.array(c), F, 0)); V, F = lathe_part([(R+.24, -4.4), (R+.85, -4.3), (R+.85, -2.9), (R+.24, -2.8)], 64); ch.append((V+np.array(c), F, 0))
        for s in (-1, 1): ch.append((*tube_part((s*(R+.4), c[1], c[2]-3.6), (s*(CORD-1.4), c[1], c[2]-3.6), .55, 12), 0))
    for nm, q, mt in (('rail', parts, 'rail'), ('posts', ch, 'chrome'), ('tubes', br, 'brass'), ('cords', co, 'cord')): again(once(merged(nm, q, [M[mt]], nm != 'rail')), n0, n1)
def lathe_part(prof, seg=96):
    m = len(prof); a = 2*math.pi*np.arange(seg)/seg; P = np.array(prof, float); V = np.stack([np.outer(np.cos(a), P[:, 0]), np.outer(np.sin(a), P[:, 0]), np.tile(P[:, 1], (seg, 1))], -1).reshape(-1, 3); return V, [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)]
def room_(M, n0, n1):
    """A blue slope below, a blue wall on the right, tall bright windows on the left; the pattern steps down with the ladder."""
    S = SIDE+4; g = .3; Q = lambda x, u, z: (x, -PY*u, -PZ*u-DEEPZ-z)
    V, F = [], []
    for i in range(2):
        u0, u1 = i/2+.002, (i+1)/2-.002
        for x0, x1 in ((-S, -60), (-60, 60), (60, S)): b = len(V); V += [Q(x0+g, u0, 0), Q(x1-g, u0, 0), Q(x1-g, u1, 0), Q(x0+g, u1, 0)]; F.append((b, b+3, b+2, b+1))
    b = len(V); V += [Q(-S, 0, 1.5), Q(S, 0, 1.5), Q(S, 1, 1.5), Q(-S, 1, 1.5)]; F.append((b, b+3, b+2, b+1)); again(once(mesh_obj('slope', V, F, M['wall'], False)), n0, n1)
    H = 700.; W = [(S-4, -PY*u, -PZ*u+z) for u, z in ((.002, -H), (.498, -H), (.498, H), (.002, H), (.502, -H), (.998, -H), (.998, H), (.502, H))]; again(once(mesh_obj('wall', W, [(0, 1, 2, 3), (4, 5, 6, 7)], M['wall'], False)), n0, n1); again(once(mesh_obj('gap', [(S-2.5, 0, -H), (S-2.5, -PY, -H-PZ), (S-2.5, -PY, H-PZ), (S-2.5, 0, H)], [(0, 1, 2, 3)], M['wall'], False)), n0, n1)
    V, F, MI = [], [], []
    def quad(u0, u1, z0, z1, x, k): b = len(V); V.extend([(x, -PY*u0, z0), (x, -PY*u1, z0), (x, -PY*u1, z1), (x, -PY*u0, z1)]); F.append((b, b+1, b+2, b+3)); MI.append(k)
    for i in range(2):
        a = i/2
        for zz in range(-2, 3): z = zz*150-i*PZ/2; quad(a+.05, a+.235, z-66, z+66, -S, 0); quad(a+.265, a+.45, z-66, z+66, -S, 0)
    quad(0, 1, -430-PZ, 430, -S-3, 1); o = mesh_obj('windows', V, F, [M['pane'], M['shade']], False); o.data.polygons.foreach_set('material_index', MI); again(once(o), n0, n1, visible_shadow=False, visible_diffuse=False)
def gobo_(n0, n1):
    """Window bars and leaves, seen only as shadows, in the plane of the ladder's own steps."""
    m = principled('gobo', '#000000'); a, e = math.radians(SUN_AZ), math.radians(SUN_EL); t = 360.; ox, oy, oz = math.cos(a)*math.cos(e)*t, math.sin(a)*math.cos(e)*t, math.sin(e)*t; V, F = [], []
    def box(x0, x1, u0, u1): b = len(V); V.extend([(ox+x0, oy-PY*u0, oz-PZ*u0), (ox+x1, oy-PY*u0, oz-PZ*u0), (ox+x1, oy-PY*u1, oz-PZ*u1), (ox+x0, oy-PY*u1, oz-PZ*u1)]); F.append((b, b+1, b+2, b+3))
    for x in (-118, -46, 62, 134): box(x-2.2, x+2.2, 0, 1)
    box(-420, 420, .30, .335); g = np.random.default_rng(8); a_ = np.linspace(0, 2*math.pi, 15)[:-1]
    for k in range(22): r = g.uniform(5, 9); x = -30-52*k/22+g.normal(0, 6); u = .62+.25*k/22+g.normal(0, .05); th = g.uniform(-1, 1); q = np.stack([np.cos(a_)*r, np.sin(a_)*r*.3*(1-.45*np.cos(a_))], 1); R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]); b = len(V); V.extend([(ox+x+p, oy-PY*u+w, oz-PZ*u+9+w*PZ/PY) for p, w in q @ R.T]); F.append(tuple(range(b, b+14)))
    again(once(mesh_obj('gobo', V, F, m, False)), n0, n1, visible_camera=False, visible_diffuse=False, visible_glossy=False, visible_transmission=False)
def build(F):
    FR = list(F); cam = begin(30); M = dict(chrome=chrome('v-chrome', '#E2E5EA', .06), brass=brass('v-brass', '#EDB95C', .14), rail=principled('v-rail', '#F6F7FA', rough=.24, coat=.8), cord=principled('v-cord', '#FFFFFF', rough=.8, sheen=.3), wall=paper('v-wall', '#1F5BEA', '#1A50D6', scale=.22, rough=.8), pane=emission('v-pane', '#E4EEFF', 1.2), shade=principled('v-shade', '#1B50D8', rough=.8), ball=principled('v-ball', '#1C55EE', rough=.10, coat=1., coat_rough=.03, spec=.55), steel=chrome('v-steel', '#EEF0F4', .035))
    daylight(az=SUN_AZ, el=SUN_EL, power=6.0, hex_='#FFE6C2', sky_hex='#B4CCFF', sky=.62, angle=.42); b_ = sun('bounce', (.25, .35, 1.), .55, '#FFF1DC', 20.); b_.data.use_shadow = False; bpy.context.scene.render.motion_blur_shutter = .3; n = int(math.floor((FR[len(FR)//2]+F0)/96)); n0, n1 = n-5, n+6; frame_(M, n0, n1); room_(M, n0-2, n1+2); gobo_(n0, n1)
    nt = bpy.context.scene.world.node_tree; bg = nt.nodes['Background']; o = next(q for q in nt.nodes if q.type == 'OUTPUT_WORLD'); b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (*lin('#C9DCFF'), 1); b2.inputs[1].default_value = 1.15; lp, mx = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    for k in range(8):
        me = once(mesh_obj('bar%d' % k, *bar_mesh(LEN[k]), bar_mat(k), True))
        for t in range(n0, n1):
            m = 8*t+k; b = link(bpy.data.objects.new('bar', me)); X = []
            for f in FR: z, a = give(m, f); X.append(Matrix.Translation(tuple(bar_at(m)+[0, 0, z])) @ Matrix.Rotation(math.radians(a), 4, 'Y'))
            bake(b, FR, X)
    for j, mt in enumerate(('ball', 'steel', 'ball')):
        o = ball('ball', RB, M[mt], seg=112); X = []
        for f in FR: u = (f+F0-18*j)/96.; X.append(Matrix.Translation(tuple(ball_at(f, j))) @ Matrix.Rotation(2*math.pi*3*u, 4, 'X') @ Matrix.Rotation(.5+j, 4, 'Y'))
        bake(o, FR, X)
    Cam(cam, eye_, FR); return None, lambda f: dict(bloom=.09, vig=.12, contrast=1.08, sat=1.03)
