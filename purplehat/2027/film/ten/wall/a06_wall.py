"""390-465. Wall to wall: floor, ceiling and all sides are one moving picture of white lines on blue. It breathes, folds into stairs, tips over. One person stands in it."""
from ten.wall.things import *
A = START['a06_wall']; HW, HH, Y0_, Y1_ = 330., 400., -900., 700.
def picture(FR, T_):
    from kill_the_lights.plate import node_kit
    m = bpy.data.materials.new('w-room'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K_(tc.outputs['UV'], sp.inputs[0]); u, v = sp.outputs[0], sp.outputs[1]                      # u: round the room (0..1), v: depth in cm
    def val(nme, fn): n = N('ShaderNodeValue'); n.name = nme; vary(nt, n.outputs[0].path_from_id('default_value'), FR, lambda f: fn(T_(f))); return n.outputs[0]
    ph = val('ph', lambda t: -t*7.-90*smooth(ramp(t, 0, 20))); br = val('br', lambda t: 30+70*math.sin(math.pi*ramp(t, 4, 30))); st = val('st', lambda t: smooth(ramp(t, 24, 33))*(1-smooth(ramp(t, 60, 68)))); tw = val('tw', lambda t: 320*smooth(ramp(t, 44, 62))); pi2 = 2*math.pi
    w = M('ADD', M('MULTIPLY', br, M('SINE', M('ADD', M('MULTIPLY', u, 3*pi2), M('MULTIPLY', v, .0065)))), M('MULTIPLY', br, M('MULTIPLY', .5, M('SINE', M('ADD', M('MULTIPLY', u, 5*pi2), M('MULTIPLY', ph, .02)))))); saw = M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('MULTIPLY', u, 4.)), .5)); stair = M('MULTIPLY', M('SNAP', M('MULTIPLY', saw, 480.), 80.), 1.); warp = M('ADD', M('MULTIPLY', w, M('SUBTRACT', 1., st)), M('MULTIPLY', stair, st)); q = M('ADD', M('ADD', v, ph), M('ADD', warp, M('MULTIPLY', M('SINE', M('MULTIPLY', u, pi2)), tw)))
    d = M('PINGPONG', q, 40.); line_ = rng(d, 4.8, 6.4, 1, 0, True); big = M('PINGPONG', q, 160.); bold = rng(big, 13., 15., 1, 0, True)
    su = M('PINGPONG', M('MULTIPLY', u, 720.), 20.); riser = M('MULTIPLY', rng(su, 1.4, 2.2, 1, 0, True), M('MULTIPLY', st, M('LESS_THAN', M('PINGPONG', M('ADD', q, 40.), 80.), 40.))); ln = M('MAXIMUM', M('MAXIMUM', line_, bold), riser); fl = val('fl', lambda t: 1.+.5*sum(math.exp(-(t-b)/3.) for b in (0, 15, 30, 45, 60) if t >= b)); far = rng(v, 200., 900., 0, 1, True)
    e = N('ShaderNodeEmission'); K_(mix_(ln, mix_(far, '#0B3BF0', '#1238D8'), '#FFFFFF'), e.inputs[0]); K_(M('MULTIPLY', rng(ln, 0, 1, .85, 1.7), fl), e.inputs[1]); g = N('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (.10, .13, .2, 1); g.inputs['Roughness'].default_value = .12; ad = N('ShaderNodeAddShader'); K_(e.outputs[0], ad.inputs[0]); K_(g.outputs[0], ad.inputs[1]); o = N('ShaderNodeOutputMaterial'); K_(ad.outputs[0], o.inputs[0]); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(24); world('#0B3BF0', None, .15); m = picture(FR, T_); C = [(-HW, 0), (HW, 0), (HW, 2*HH), (-HW, 2*HH)]; per = np.r_[0, np.cumsum([math.dist(C[i], C[(i+1) % 4]) for i in range(4)])]; per /= per[-1]
    for i in range(4): a, b = C[i], C[(i+1) % 4]; o = mesh_obj('side%d' % i, [(a[0], Y0_, a[1]), (b[0], Y0_, b[1]), (b[0], Y1_, b[1]), (a[0], Y1_, a[1])], [(0, 1, 2, 3)], m, False); uvs(o, np.array([(per[i], Y0_), (per[i+1], Y0_), (per[i+1], Y1_), (per[i], Y1_)]))
    n = 48; V, U, Fc = [], [], []                                                           # the end of the room carries the lines on towards its middle
    for i in range(4):
        for k in range(n):
            s0, s1 = k/n, (k+1)/n; a, b = np.array(C[i]), np.array(C[(i+1) % 4]); mid = np.array([0, HH]); p, q = a+(b-a)*s0, a+(b-a)*s1; j = len(V); V += [(p[0], Y1_, p[1]), (q[0], Y1_, q[1]), (0, Y1_, HH)]; r = HH; U += [(per[i]+(per[i+1]-per[i])*s0, Y1_), (per[i]+(per[i+1]-per[i])*s1, Y1_), (per[i]+(per[i+1]-per[i])*(s0+s1)/2, Y1_+r)]; Fc.append((j, j+1, j+2))
    o = mesh_obj('end', V, Fc, m, False); uvs(o, np.array(U))
    from line.crowd import bodies
    me = bodies(((3, 'rest'),), ('#0A1450',))[0]; p = link(bpy.data.objects.new('someone', me)); p.location = (0, 60, 0); p.scale = (100,)*3
    a = area('rim', (0, 560, 560), (0, 60, 120), 300, 2.2e6, '#CFE0FF', 200); a.visible_glossy = a.visible_camera = False; dk = bpy.data.materials.new('w-foot'); dk.use_nodes = True; sh = mesh_obj('contact', [(62*math.cos(t)*1., 60+30*math.sin(t), .4) for t in np.linspace(0, 2*math.pi, 40, endpoint=False)], [tuple(range(40))], principled('w-under', '#061454', rough=.15, spec=.6), False); sh.hide_render = True
    pc = path_cam([(-3, (0, -900, 470.), (0, 900, 430.), 0., 20, 9.), (0, (0, -860, 460.), (0, 900, 420.), 0., 20, 9.), (18, (20., -640., 330.), (0, 500, 330.), 4., 22, 9.), (36, (60., -500., 210.), (-8., 300, 290.), -5., 22, 9.), (52, (0., -455., 170.), (0, 300, 300.), 22., 22, 9.), (64, (-46., -400., 190.), (4., 300, 300.), 8., 23, 9.), (75, (-10., -240., 260.), (0, 300, 330.), -2., 26, 9.), (79, (0., -180., 280.), (0, 300, 340.), -4., 26, 9.)])
    def fn(f): k = pc(T_(f)); k['focus'] = (0, 60, 120); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12, thr=1.15, vig=.12, contrast=1.06, clean=.5)
