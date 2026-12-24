"""390-468: company gold. Night. A row of awards in brass and glass; a light runs along them and every one throws a fan of gold on the blue wall. The last place is empty: the blue glass takes it."""
from ten.company.things import *
from phe3d.stage import nolight
A = START['c06_gold']; BOUNCES = (5, 2); DX = 21.5; WALL = 46.; N_ = 6; LAST = N_*DX; HIT = 52; PASS = lambda i: 5+7.*i
def fan(seed, col=((1., .62, .20), (1., .86, .50)), w=512, wide=1.):
    """Light thrown by cut brass: fine rays out of one point, a few bent bright lines across them."""
    g = np.random.default_rng(seed); y, x = np.mgrid[0:w, 0:w]; x, y = (x+.5)/w*2-1, 1-(y+.5)/w; r = np.hypot(x, y*1.02)+1e-4; a = np.arctan2(x, y+.02); f = np.zeros((w, w))
    for _ in range(46): c, s, k = g.uniform(-1.25, 1.25)*wide, g.uniform(.006, .06), g.uniform(.25, 1.); L = g.uniform(.45, 1.0); f += k*np.exp(-((a-c)/s)**2)*np.clip(1-r/L, 0, 1)**.7
    for _ in range(5): c, R, k = g.uniform(-.9, .9), g.uniform(.3, .85), g.uniform(.4, .9); f += k*np.exp(-((r-R-.10*np.sin(a*3+c*4))/.012)**2)*np.exp(-((a-c)/.42)**2)
    f *= np.clip((1.45*wide-np.abs(a))/.3, 0, 1)*np.clip((1-r)/.35, 0, 1)*(1-np.exp(-r/.05)); f += .55*np.exp(-r/.28)*np.clip((1-r)/.4, 0, 1); u = np.clip(f/2., 0, 1)[..., None]; return np.clip(f, 0, 3)[..., None]*(np.array(col[0])*(1-u)+np.array(col[1])*u)
def thrown(im, x, F, fn, size=62., z=-3., _n=[0], tone_=('#E8941E', '#FFE3A0')):
    _n[0] += 1; WALL = globals()['WALL']-.06*(_n[0] % 40); h, w = im.shape[:2]; I = bpy.data.images.new('fan', w, h, alpha=False, float_buffer=True, is_data=True); p = np.ones((h, w, 4), np.float32); p[..., :3] = im[::-1]; p[..., 3] = 1; I.pixels.foreach_set(p.ravel()); I.update(); m = bpy.data.materials.new('c-fan'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, e, tr, ad, o, mu, cr, bw = (N('ShaderNode'+k) for k in ('TexImage', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'Math', 'ValToRGB', 'SeparateXYZ')); t.image = I; mu.operation = 'MULTIPLY'; mu.use_clamp = True; K(t.outputs[0], bw.inputs[0]); K(bw.outputs[0], mu.inputs[0]); K(mu.outputs[0], ad.inputs[0]); K(mu.outputs[0], cr.inputs[0]); q = cr.color_ramp.elements; q[0].position, q[1].position = .1, 1.; q[0].color, q[1].color = ((*lin(c_), 1) for c_ in tone_); K(cr.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.15; K(tr.outputs[0], ad.inputs[1]); K(e.outputs[0], ad.inputs[2]); K(ad.outputs[0], o.inputs[0]); bake_value(nt, mu.inputs[1].path_from_id('default_value'), F, [float(fn(f)) for f in F]); q = mesh_obj('fan', [(x-size, WALL-.4, z), (x+size, WALL-.4, z), (x+size, WALL-.4, z+size), (x-size, WALL-.4, z+size)], [(0, 1, 2, 3)], nolight(m), False); u = q.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); q.visible_shadow = q.visible_diffuse = False; return q
def award(i, x):
    r = empty('award', (x, 0, 0)); br = brass('c-gold', '#F0B653', .10); wd = walnut('c-base', '#4A2A18', '#1F0F08', axis=0, rough=.22); cg = principled('c-clear', '#EAF2FF', rough=0., trans=1., ior=1.5, spec=.5); lathe('foot', [(0, 0), (5.6, 0), (5.8, .15), (5.8, 3.0), (5.6, 3.2), (0, 3.2)], wd, 80, r); lathe('band', [(5.82, 1.0), (5.92, 1.05), (5.92, 1.9), (5.82, 1.95)], br, 80, r); k = i % 6
    if k == 0: P = [(7.6*math.sin(t), 0, 13.2-7.6*math.cos(t)) for t in np.linspace(.16, 2*math.pi-.16, 90)]; tube('ring', P, 1.25, br, 32, 8, r); ball('pearl', 2.5, br, (0, 0, 13.2), 64, r)
    if k == 1:                                                                                # a tall cut crystal
        V, F = [], []; S = ((3.2, 3.7), (18.5, 4.6), (24.5, 0.))
        for z, w in S[:2]: V += [(w*math.cos(a), w*.72*math.sin(a), z) for a in np.arange(6)*math.pi/3+.26]
        V.append((1.2, 0, 25.)); F = [(j, (j+1) % 6, 6+(j+1) % 6, 6+j) for j in range(6)]+[(6+j, 6+(j+1) % 6, 12) for j in range(6)]+[tuple(range(6))[::-1]]; mesh_obj('crystal', V, F, cg, False, r)
    if k == 2:                                                                                # a ribbon of brass, twisted once
        n = 90; V, F = [], []
        for j in range(n): u = j/(n-1); a = 2.6*math.pi*u; w = 3.9*(1-.35*u)*math.sin(math.pi*min(1, .22+u*.9))**.5; z = 3.2+21*u; V += [(w*math.cos(a), w*math.sin(a), z), (-w*math.cos(a), -w*math.sin(a), z)]
        F = [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(n-1)]; o = mesh_obj('ribbon', V, F, br, True, r); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .5; m.offset = 0
    if k == 3: tube('stem', [(0, 0, 3), (0, 0, 9.)], .7, br, 24, 4, r); o = turned_('disc', [(0, -.8), (7.6, -.8), (8.1, -.4), (8.1, .4), (7.6, .8), (6.6, .8), (6.4, .5), (0, .5)], br, 128, r, (0, 0, 16.4), 'y')
    if k == 4:
        for j, (h, a) in enumerate(((23, 0), (18.5, 2.1), (14, 4.2))): tube('bar', [(2.4*math.cos(a), 2.4*math.sin(a), 3), (2.4*math.cos(a), 2.4*math.sin(a), h)], 1.7, br, 40, 10, r)
    if k == 5: tube('stem', [(0, 0, 3), (0, 0, 8.2)], .7, br, 24, 4, r); ball('globe', 6.6, cg, (0, 0, 15.6), 96, r); [tube('orbit', [(7.4*math.cos(t), 7.4*math.sin(t)*math.cos(b), 15.6+7.4*math.sin(t)*math.sin(b)) for t in np.linspace(0, 2*math.pi, 80)], .34, br, 16, 2, r) for b in (.35, 1.9)]
    return r
def build(F):
    FR = list(F); T_ = lambda f: f-A; bpy.context.scene.render.motion_blur_shutter = 0.26; cam = begin(38); deep_rays(9, 9); world('#0E2690', '#050A30', .16); long_c = linen('c-linen6', '#F4F5FB', '#E2E4EE', crease=52., wrinkle=.8)
    o = mesh_obj('top', [(-200, -46, 0), (420, -46, 0), (420, 30, 0), (-200, 30, 0)], [(0, 1, 2, 3)], long_c, False); mesh_obj('wall', [(-500, WALL, -120), (800, WALL, -120), (800, WALL, 400), (-500, WALL, 400)], [(0, 1, 2, 3)], coat('c-wall6', '#1240D2', .55, .06, spec=.25), False)
    lx = lambda f: -DX*1.1+DX*(T_(f)-PASS(-1.1))/7. if T_(f) < HIT-3 else LAST+0*f; on = lambda i, f: (lambda d: smooth(ramp(d, -6, 3))*(.80+.22*math.exp(-max(0, d-3)/12.)))(T_(f)-PASS(i))
    for i in range(N_): award(i, i*DX); thrown(fan(20+i), i*DX, FR, lambda f, i=i: .62*on(i, f))
    d = lambda f: T_(f)-HIT; win = lambda f: 0. if d(f) < 0 else 1.+1.4*math.exp(-d(f)/6.); thrown(fan(77, wide=1.1), LAST, FR, lambda f: .5*win(f), 84., tone_=('#3D7BFF', '#EAF3FF')); thrown(fan(5, wide=1.05), LAST, FR, lambda f: .62*win(f), 92.)
    foot = empty('place', (LAST, 0, 0)); wd = walnut('c-base', '#4A2A18', '#1F0F08', axis=0, rough=.22); br = brass('c-gold', '#F0B653', .10); lathe('foot', [(0, 0), (6.6, 0), (6.8, .15), (6.8, 3.0), (6.6, 3.2), (0, 3.2)], wd, 80, foot); lathe('band', [(6.82, 1.0), (6.92, 1.05), (6.92, 1.9), (6.82, 1.95)], br, 80, foot)
    g = tumbler(); M = []
    for f in FR: u = ramp(T_(f), HIT-15, HIT); e = in2(u); q = out3(ramp(T_(f), HIT, HIT+8)); hop = 3.2+7.5*math.sin(math.pi*u)*(u < 1)*(1-.3*u); w = 6*math.exp(-max(0, d(f))/2.6)*math.cos(max(0, d(f))*1.7) if d(f) >= 0 else -10*math.sin(math.pi*u); M.append(Matrix.Translation((LAST+62*(1-e)**1., -10*(1-e), hop)) @ Matrix.Rotation(math.radians(w*.5), 4, 'Y') @ Matrix.Rotation(2.2*(1-e), 4, 'Z'))
    bake(g, FR, M); ring_of_light(FR, lambda f: 10.-d(f)*.7, lambda f: 3.5*math.exp(-max(0, d(f))/8.) if d(f) >= 0 else 0.)
    s = area('runner', (0, -20, 58), (0, 0, 12), 9, 3.0e4, '#FFE3B4', 26); bake(s, FR, [Matrix.Translation((lx(f), -16, 60)) @ Matrix.Rotation(math.radians(16), 4, 'X') for f in FR]); s.data.spread = math.radians(80)
    area('cold', (60, -130, 80), (60, 0, 5), 90, 1.1e4, '#7FA6FF', 60); area('back', (70, 36, 74), (70, 0, 8), 260, 1.0e4, '#FFD08A', 6); strip = window_card((60, -90, 52), (60, 0, 10), 330, 12, 1.8, '#FFF1DA', (14, 1), .4); warm = window_card((60, -100, 6), (60, 0, 14), 360, 60, .75, '#FFC06A', (9, 1), .10); wash = area('wash', (70, 20, 90), (70, WALL, 30), 330, 3.4e4, '#3F74FF', 8)
    global WHERE; WHERE = dict(glass=(g, (0, 0, 9.6)))
    q = DX/27.; c = path_cam([(-3, (-34.*q, -34., 15.), (6.*q, 0, 2.2), -8., 32, 9.), (10, (-12.*q, -46., 15.), (18.*q, 0, 2.6), -4., 32, 9.), (26, (52.*q, -52., 16.), (68.*q, 0, 3.4), 2., 32, 9.), (40, (108.*q, -54., 16.), (118.*q, 0, 3.4), 3., 33, 9.), (52, (LAST-9, -52., 15.), (LAST-2, 0, 3.), 0., 36, 9.), (66, (LAST-2, -47., 14.), (LAST, 0, 2.5), 0., 38, 9.), (81, (LAST+3, -30., 12.), (LAST, 0, 3.), -2., 40, 9.)])
    Cam(cam, lambda f: c(T_(f)), FR); return None, lambda f: dict(bloom=.16, thr=1.0, vig=.18, contrast=1.10, sat=1.05)
