"""130-200: lunch handled. The handle of a copper pan over blue flames. One jerk, the whole lunch goes up into the sun, hangs there while the lens dives under it, and lands, every piece."""
from ten.handled.things import *
from room.kit import ball_part
A = START['h03_lunch']; BOUNCES = (4, 2); L0 = 13.2; R = 25.; PC = Vector((L0/2, R+6.5, -1.2)); DEPTH = 7.; HOB = -19.; TOSS, LAND = 13, 40          # the bar, the pan behind it, the stove under it
def pan(root):
    cu, k = fresh('p-copper', '#F0905C', metal=1., rough=.22)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; v = N('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Scale'].default_value = .55; K_(P, v.inputs['Vector']); K_(bump(v.outputs['Distance'], .32, .22), b.inputs['Normal']); K_(rng(noise(P, .3, 5, .6), .35, .65, .14, .30), b.inputs['Roughness']); K_(mix_(rng(noise(P, .12, 4, .6), .35, .7, 0, 1, True), '#F39A66', '#D9713F'), b.inputs['Base Color'])
    tin = principled('p-tin', '#D9A27C', metal=1., rough=.30); r = R; o = lathe('pan', [(0, -DEPTH), (r-7, -DEPTH), (r-4.2, -DEPTH+.6), (r-2.0, -DEPTH+2.6), (r-.6, -1.), (r, 0), (r+.65, .28), (r+.8, .10), (r+.7, -.12), (r+.1, -.4), (r-.2, -1.2), (r-1.6, -DEPTH+2.4), (r-4., -DEPTH+.1), (r-7, -DEPTH-.5), (0, -DEPTH-.5)], cu, 128, root, (0, 0, 0)); return cu
def tiles(y, x0, x1, z0, z1, s=10.):
    g = np.random.default_rng(4); V, F = [], []; e = .32
    for i in range(int((x1-x0)/s)):
        for j in range(int((z1-z0)/s)):
            x, z = x0+i*s+(j % 2)*0, z0+j*s; a, b_, d = g.normal(0, .10, 3); b = len(V)
            for q, yy in ((e*.5, .35), (e, 0.)): V += [(x+q, y+yy+(a+b_)*.5*(yy == 0), z+q), (x+s-q, y+yy+(a-b_)*.5*(yy == 0), z+q), (x+s-q, y+yy-(a+b_)*.5*(yy == 0), z+s-q), (x+q, y+yy+(b_-a)*.5*(yy == 0), z+s-q)]
            F += [(b+4, b+5, b+6, b+7)]+[(b+k, b+(k+1) % 4, b+4+(k+1) % 4, b+4+k) for k in range(4)]
    m = principled('p-tile', '#1F5BEA', rough=.16, coat=.8, coat_rough=.04, spec=.5); mesh_obj('tiles', V, F, m, False); wall_y(y+.36, principled('p-grout', '#DDE6FA', rough=.9), 260.)
def flame_mat():
    m = bpy.data.materials.new('p-flame'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc, sp, r, e, t, ad, o = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); K(tc.outputs['Object'], sp.inputs[0]); K(sp.outputs[2], r.inputs[0]); E = r.color_ramp.elements; E[0].position = 0.; E[0].color = (.01, .05, .5, 1); E[1].position = 1.; E[1].color = (0, 0, 0, 1)
    for p, c in ((.25, (.05, .30, 1.6, 1)), (.55, (.12, .55, 2.2, 1)), (.85, (.05, .12, .9, 1))): q = E.new(p); q.color = c
    e.inputs[1].default_value = 1.15; K(r.outputs[0], e.inputs[0]); K(e.outputs[0], ad.inputs[0]); K(t.outputs[0], ad.inputs[1]); K(ad.outputs[0], o.inputs[0]); return m
def food():
    """One mesh per kind: potato rounds, green chillies, strips of red pepper, cashews, coriander, curry leaves."""
    out = {}; g = np.random.default_rng(2); gd, k = fresh('p-potato', '#F2B544', rough=.32, sss=.25, sss_radius=(1., .5, .12), spec=.5)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .9, 6, .7); K_(mix_(rng(n, .46, .72, 0, 1, True), '#FFC63E', '#B5641A'), b.inputs['Base Color']); K_(bump(n, .5, .12), b.inputs['Normal'])
    def keep(name, o): out.setdefault(name, []).append(link_out_(o))
    for q in range(3): r = (2.5, 2.2, 2.75)[q]; o = lathe('po', [(0, -.42), (r*.9, -.42), (r, -.2), (r, .2), (r*.9, .42), (0, .42)], gd, 40); V = np.array([v.co[:] for v in o.data.vertices]); V[:, 2] += .22*np.sin(V[:, 0]*.9+q)*np.cos(V[:, 1]*.8); V[:, 0] *= 1+.05*q; o.data.vertices.foreach_set('co', V.ravel().astype(np.float32)); keep('potato', o)
    gr = principled('p-chilli', '#2E9A2A', rough=.16, coat=.8, coat_rough=.05, spec=.5); st = principled('p-stem', '#6FAE3A', rough=.5)
    for q in range(2):
        a = np.linspace(0, 1, 22); P = np.c_[(a-.5)*7.2, .9*np.sin(a*math.pi*.9)*(1 if q else 1.5), .3*np.sin(a*5)]; keep('chilli', vtube('ch', P, .02+.62*np.sin(np.pi*np.minimum(1, a*.86+.14))**.7*(1-a*.35), gr, 18, 3))
    rd = principled('p-pepper', '#E81A0C', rough=.16, coat=.8, coat_rough=.05, spec=.5)
    for q in range(2):
        a = np.linspace(-1, 1, 14); V, F = [], []; w = .85
        for i, u in enumerate(a):
            for v in (-w, w):
                for d in (0, .42): V.append((u*3.1, v+.4*u*u*(1 if q else -1), 1.1*u*u-.25*(v/w)**2+d))
        for i in range(13): b = i*4; F += [(b, b+4, b+6, b+2), (b+1, b+3, b+7, b+5), (b, b+1, b+5, b+4), (b+2, b+6, b+7, b+3)]
        F += [(0, 2, 3, 1), (52, 53, 55, 54)]; o = mesh_obj('pe', V, F, rd); m = o.modifiers.new('b', 'BEVEL'); m.width = .14; m.segments = 2; keep('pepper', o)
    cw = principled('p-cashew', '#F3D9A8', rough=.4, sss=.2, sss_radius=(1, .6, .3)); a = np.linspace(-1.25, 1.25, 18); keep('cashew', vtube('ca', np.c_[1.35*np.cos(a), 1.5*np.sin(a), 0*a], .25+.42*np.cos(a*.95)**.6, cw, 16, 5))
    lf = principled('p-leaf', '#1F7A2C', rough=.38, spec=.5); a = np.linspace(0, 1, 9); wl = np.sin(a*math.pi)**.75*.85; keep('leaf', mesh_obj('le', [((x-.5)*4., s*w_, .7*(x-.5)**2-.25*abs(s)*w_) for x, w_ in zip(a, wl) for s in (-1, 0, 1)], [(i*3+j, (i+1)*3+j, (i+1)*3+j+1, i*3+j+1) for i in range(8) for j in range(2)], lf)); return out
def link_out_(o):
    o.data.name = o.name; bpy.context.view_layer.update(); me = o.data
    if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); return me
def build(F):
    FR = list(F); w = hold(LAND+3); T_ = lambda f: f-A; S = [w(T_(f)) for f in FR]; cam = begin(35); s_ = daylight(az=212, el=34, power=6.6, hex_='#FFDDAE', sky_hex='#7FA8FF', sky=.55, angle=.5); gobo(s_, (L0/2, 60., 26.), 210, (2, 3), (52., 60.), 3., 34, 6, 30, (6, 4), 700)
    lift = lambda t: -3.2*smooth(ramp(t, 5, 9.5))+10.5*back(ramp(t, 9.5, 13.5), 1.2)-7.3*smooth(ramp(t, 15, 25))-1.5*math.sin(math.pi*ramp(t, LAND-1, LAND+6)); tilt = lambda t: -4*smooth(ramp(t, 5, 9.5))+13*smooth(ramp(t, 9.5, 13.5))-9*smooth(ramp(t, 15, 26))
    root = empty('panroot'); bx = empty('panmid', (PC.x, PC.y, PC.z), root); cu = pan(bx); br = gold(); g_ = bar(L0, 1.12, br, root, .14, 'grip', 72, .8)
    for x in (1.7, L0-1.7): tube('post', bez((x, 0, 0), (x, 2.6, -.25), (x, 5.2, -1.6), (x, 8.2, -2.4), n=8), .62, br, 28, 5, root); rbox('pad', 2.6, .5, 3.2, .2, br, loc=(x, PC.y-math.sqrt(max((R-.6)**2-(x-PC.x)**2, 0))-.15, -3.0), parent=root)
    bake(root, FR, [Matrix.Translation((0, 0, lift(t))) @ Matrix.Translation((0, 6, 0)) @ Matrix.Rotation(math.radians(tilt(t)), 4, 'X') @ Matrix.Translation((0, -6, 0)) for t in S])
    # the lunch: every piece has its place in the pan, leaves it and comes back to it
    g = np.random.default_rng(21); K = food(); n = 0
    for kind, m, top in (('potato', 34, 60), ('chilli', 15, 70), ('pepper', 20, 66), ('cashew', 26, 74), ('leaf', 22, 84)):
        for i in range(m):
            me = K[kind][i % len(K[kind])]; o = link(bpy.data.objects.new(kind, me)); a = n*2.39996; n += 1; q = (R-5.5)*math.sqrt((((n*37) % 117)+.5)/117); lay = -DEPTH+.6+dict(potato=.6, chilli=1.5, pepper=1.4, cashew=1.7, leaf=2.1)[kind]+g.uniform(0, 1.1); hx, hy = PC.x+q*math.cos(a), PC.y+q*math.sin(a); r0 = Matrix.Rotation(g.uniform(0, 6.3), 4, 'Z') @ Matrix.Rotation(g.uniform(-.35, .35), 4, 'X') @ Matrix.Rotation(g.uniform(-.3, .3), 4, 'Y'); ax = Vector(g.normal(0, 1, 3)).normalized(); tr = g.choice([1, 1, 2, -1, -2]); up_ = top*g.uniform(.28, 1.)*.86; dx, dy = 9*g.normal(), 8*g.normal(); t0, t1 = TOSS+g.uniform(-.6, 1.6), LAND+g.uniform(-2.5, 3.); M = []; sc_ = g.uniform(.88, 1.12)
            for t in S:
                pz = lift(t)+PC.z+lay; u = ramp(t, t0, t1); air = 1-abs(2*u-1)**2.6 if 0 < u < 1 else 0.; wob = .5*settle(t, t1, 1.5, 2.4, 1.)*(t >= t1); sl = -2.2*smooth(ramp(t, 6, 10))*(1-ramp(t, 10, 13)); M.append(Matrix.Translation((hx+dx*air, hy+dy*air+sl-tilt(t)*0, mix(pz, max(pz, PC.z+lay), 1.)+up_*air+wob+(hy-6)*math.tan(math.radians(tilt(t)))*(air < .05))) @ Matrix.Rotation(2*math.pi*tr*smooth(u)*1., 4, ax) @ r0 @ Matrix.Scale(sc_, 4))
            bake(o, FR, M)
    # the stove
    tiles(92., -130, 150, -40, 170); en = gloss_blue('p-enamel', '#1546D8', .22, .9); rbox('hob', 280, 130, 6, 1.6, en, loc=(L0/2, 26, HOB-3)); st = principled('p-iron', '#15183A', rough=.45, spec=.5); [rbox('grate', 1.3, 26, 1.6, .4, st, loc=(PC.x+17*math.sin(a), PC.y+17*math.cos(a), HOB+7.0)).__setattr__('rotation_euler', (0, 0, -a)) for a in np.arange(6)*math.pi/3+.52]; turned_('burner', [(0, 0), (12, 0), (12.6, .4), (12.6, 2.6), (12, 3.1), (0, 3.4)], gold(), 96, None, (PC.x, PC.y, HOB)); turned_('ringb', [(27, 0), (28.2, 0), (28.2, 7.6), (27, 7.6)], st, 96, None, (PC.x, PC.y, HOB))
    fm = flame_mat(); v = []; ff = []; m1 = 10; pr = [(.0, 1.), (.16, .86), (.34, .66), (.46, .42), (.5, .2), (.36, .02), (.2, 0)]
    for k in range(12): v += [(r*math.cos(2*math.pi*k/12), r*math.sin(2*math.pi*k/12), z) for r, z in pr]
    ff = [(k*7+i, k*7+i+1, ((k+1) % 12)*7+i+1, ((k+1) % 12)*7+i) for k in range(12) for i in range(6)]; me = link_out_(mesh_obj('flame', v, ff, fm))
    for i in range(34):
        a = 2*math.pi*i/34; o = link(bpy.data.objects.new('flame', me)); o.visible_shadow = o.visible_diffuse = False; M = []
        for f in FR: t = T_(f); h = 7.4+1.5*math.sin(t*1.3+i*2.1)+1.0*math.sin(t*2.2+i*1.3)+4.5*(ramp(t, 9, 13)*(1-ramp(t, 20, 30))); M.append(Matrix.Translation((PC.x+13.4*math.cos(a), PC.y+13.4*math.sin(a), HOB+1.6)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(30), 4, 'Y') @ Matrix.Diagonal((3., 3., h, 1)))
        bake(o, FR, M)
    area('fire', (PC.x, PC.y, HOB+4), (PC.x, PC.y, 0), 26, 24000., '#3F7BFF'); area('front', (-50, -80, 40), (L0/2, 20, 0), 50, 52000., '#E6EEFF'); shine((-30, -70, 60), (L0/2, 10, 0), 80, 40, 3., '#FFF6E8'); area('rim', (70, 80, 90), (L0/2, 30, 30), 26, 90000., '#FFC987').visible_glossy = False; shine((-80, -40, 70), (L0/2, 30, 0), 60, 60, 4.5, '#FFE8C6'); shine((90, -40, 80), (L0/2, 30, 0), 60, 60, 4.5, '#FFDDB0'); shine((L0/2, -90, 34), (L0/2, 0, 0), 120, 26, 4.5, '#FFF0D2')
    global WHERE; WHERE = dict(e1=(root, (0, 0, 0)), e2=(root, (L0, 0, 0)))
    E_ = (Vector((0, 0, 0)), Vector((L0, 0, 0))); pinned(cam, FR, T_, [(-4, dict(el=34, lens=33, fstop=9., focus=16.)), (5, dict(el=31, lens=33)), (13, dict(el=17, lens=30, n=370, cy=860, roll=2, focus=22.)), (26, dict(el=-9, lens=23, n=300, cy=1010, roll=-6, focus=26.)), (35, dict(el=-4, lens=23, n=310, cy=1000, roll=-3)), (45, dict(el=27, lens=30, n=385, cy=850, roll=2)), (62, dict(el=40, lens=35, focus=14.)), (73, dict(el=44, lens=36))], lambda t: E_)
    return None, lambda f: dict(bloom=.09, vig=.14, contrast=1.09, sat=1.03)
