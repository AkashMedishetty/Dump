"""0-480: one shot through the venue, from the entrance to row C, seat 14. Only the part of the building that the lens can see is put up."""
from ten.follow.world import *
from ten.follow import case as C, play as p
from ten.follow.theatre import theatre
from remember.things import uvs
BOUNCES = (4, 2); TREE = True; WHERE = {}
def light_mat(name, hex_, F, k, edge=.10):
    """Light on a floor: the colour of the lamp, the gloss of what it falls on, and an edge that is a little soft. uv.x: 0 in the middle, 1 at the rim."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['UV'], sp.inputs[0]); r = sp.outputs[0]; b.inputs['Base Color'].default_value = (0, .001, .004, 1); b.inputs['Roughness'].default_value = .22; b.inputs['Specular IOR Level'].default_value = .16; g = mix_(rng(r, .2, .95, 0, 1, True), hex_, hex_); K_(g, b.inputs['Emission Color']); v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [float(k(f)) for f in F]); K_(M('MULTIPLY', v.outputs[0], rng(r, .0, .92, 1.12, .92, True)), b.inputs['Emission Strength']); t, x = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); K_(rng(r, 1-edge, 1., 0, 1, True), x.inputs[0]); K_(b.outputs[0], x.inputs[1]); K_(t.outputs[0], x.inputs[2]); K_(x.outputs[0], o.inputs['Surface']); return m
def halo_mat(F, k):
    m = bpy.data.materials.new('f-halo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['UV'], sp.inputs[0]); e, t, x, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin('#2F6BFF'), 1); e.inputs[1].default_value = .9; K_(M('MULTIPLY', M('POWER', rng(sp.outputs[0], .2, 1., 1, 0, True), 1.6), .55), x.inputs[0]); K_(t.outputs[0], x.inputs[1]); K_(e.outputs[0], x.inputs[2]); K_(x.outputs[0], o.inputs[0]); return m
BEAM = (317, 358)          # on the moving stairs the dot is thrown by a lamp square to the slope, so it breaks over every edge
def thrown(F, mats):
    e = empty('thrown'); M = []; sl = math.atan2(ZC-ZB, EY1-EY0)
    for f in F: x, y = p.at(p.D, f); k = float(smooth(ramp(y, EY0-60, EY0+20))*(1-smooth(ramp(y, EY1-30, EY1+60)))); M.append(Matrix.Translation((x, y, escz(y)+8*k)) @ Matrix.Rotation(sl*k, 4, 'X') @ Matrix.Scale(p.radius(f), 4))
    bake(e, F, M); on = [1. if BEAM[0] <= f < BEAM[1] else 0. for f in F]
    for m in mats:
        nt = m.node_tree; N, K_, M_, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output); a = o.inputs['Surface'].links[0].from_socket; tc = N('ShaderNodeTexCoord'); tc.object = e; sp = N('ShaderNodeSeparateXYZ'); K_(tc.outputs['Object'], sp.inputs[0]); r = M_('SQRT', M_('ADD', M_('MULTIPLY', sp.outputs[0], sp.outputs[0]), M_('MULTIPLY', sp.outputs[1], sp.outputs[1]))); v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, on, 0); near_ = M_('LESS_THAN', M_('ABSOLUTE', sp.outputs[2]), 2.2)
        k = M_('MULTIPLY', M_('MULTIPLY', M_('MAXIMUM', rng(r, .93, 1.02, .97, 0, True), M_('MULTIPLY', rng(r, .9, 2.3, 1, 0, True), .34)), near_), v.outputs[0]); em, x = N('ShaderNodeEmission'), N('ShaderNodeMixShader'); em.inputs[0].default_value = (*lin('#1C55EE'), 1); em.inputs[1].default_value = 1.15; K_(k, x.inputs[0]); K_(a, x.inputs[1]); K_(em.outputs[0], x.inputs[2]); K_(x.outputs[0], o.inputs['Surface'])
RINGS = np.linspace(0, 1, 17); SEG = 72
def disc_faces(nr, seg): return [(i*seg+j, (i+1)*seg+j, (i+1)*seg+(j+1) % seg, i*seg+(j+1) % seg) for i in range(nr-1) for j in range(seg)]
def dot(F, k=lambda f: 1., on=p.DOT_ON):
    """Our dot, a sheet of light that bends; the ring it throws when it lands; the glow on whatever it passes."""
    fr = [min(max(f, 35), 479) for f in F]; ds = [on(f) for f in F]
    if not any(ds): return None
    o = mesh_obj('dot', p.shape(fr[0], RINGS), disc_faces(17, SEG), light_mat('f-dot', '#1C55EE', F, k), True); uvs(o, np.stack([np.repeat(RINGS, SEG), np.zeros(17*SEG)], 1)); shape_anim(o, F, [p.shape(f, RINGS) for f in fr]); off_ = [not BEAM[0] <= f < BEAM[1] for f in F]; bake_vis(o, F, [a and b for a, b in zip(ds, off_)]); o.visible_shadow = False
    hits = sorted(({b for a, b in p.HOPS}|set(p.TAPS)|{408})-{155}); last = lambda f: max([h for h in hits if h <= f] or [-99]); q = np.linspace(0, 1, 5); S = []
    for f in fr: d = f-last(f); r = p.R0*(1.05+1.5*p.out3(min(d/9., 1.))) if d < 9 else 1.; w = 3.2*(1-min(d/9., 1.)); S.append(p.shape(last(f)+.01 if d < 9 else f, (r-w*(1-q))/max(r, .01), SEG, r) if d < 9 else np.tile(np.array([0, -5000, -900.]), (5*SEG, 1)))
    if any(np.abs(s).max() < 4900 for s in S): ri = mesh_obj('ring', S[0], disc_faces(5, SEG), light_mat('f-ring', '#2F68F5', F, k, .4), True); uvs(ri, np.stack([np.repeat(np.abs(q-.5)*2, SEG), np.zeros(5*SEG)], 1)); shape_anim(ri, F, S); ri.visible_shadow = False; bake_vis(ri, F, off_)
    hr = np.linspace(0, 1, 9); ho = mesh_obj('halo', p.shape(fr[0], hr, SEG), disc_faces(9, SEG), halo_mat(F, k), True); uvs(ho, np.stack([np.repeat(hr, SEG), np.zeros(9*SEG)], 1)); shape_anim(ho, F, [p.shape(f, hr, SEG, p.radius(f)*2.5)-np.array([0, 0, .2]) if p.where_dot(f)[0] == 'floor' else np.tile(np.array([0, -5000, -900.]), (9*SEG, 1)) for f in fr]); bake_vis(ho, F, off_); ho.visible_shadow = ho.visible_glossy = ho.visible_diffuse = False
    l = bpy.data.lights.new('spill', 'POINT'); l.color = lin('#2F6BFF'); l.shadow_soft_size = 7.; lo = link(bpy.data.objects.new('spill', l)); M = []
    for f in fr: c, n = p.middle(f); M.append(Matrix.Translation(tuple(c+n*9.)))
    bake(lo, F, M); bake_value(l, 'energy', F, [(SPILL(f)*k(f)*(p.radius(f)/p.R0) if d else 0.) for f, d in zip(fr, ds)]); lo.visible_glossy = False; return o
SPILL = lambda f: (1-.8*float(np.interp(f, [254, 259, 290, 295], [0, 1, 1, 0])))*float(np.interp(f, [0, 366, 376, 440, 462, 480], [9e4, 9e4, 4e4, 1.4e4, 1.0e4, .8e4]))
def hero(F, S, at_=None, FK=None):
    c = C.Case(S['white'], hero=True); FR = list(F); KEY = FK or FR; back_ = dict(zip(FR, KEY)); g = at_ or (lambda f: (*p.at(p.P, f), p.at(p.Z, f))); pose = []
    for f in KEY: x, y, z = g(f); pose.append(Matrix.Translation((x, y, z+p.at(p.HOP, f))) @ Matrix.Rotation(math.radians(p.at(p.YAW, f)), 4, 'Z') @ tilt(p.at(p.PITCH, f), p.at(p.ROLL, f)))
    bake(c.root, FR, pose); bake(c.grip, FR, [Matrix.Translation((0, 0, p.at(p.GRIP, f))) for f in KEY]); at_tag = c.tag.location.copy(); bake(c.tag, FR, [Matrix.Translation(at_tag) @ Matrix.Rotation(math.radians(10+p.at(p.TAGR, f)), 4, 'Y') @ Matrix.Rotation(math.radians(p.at(p.TAG, f)), 4, 'X') for f in KEY]); i = 0
    for sx in (-1, 1):
        for sy in (-1, 1): a, w = p.casters(sx, sy); bake(c.cast[i], FR, [Matrix.Translation((sx*(C.W/2-5.2), sy*(C.D/2-4.3), 0)) @ Matrix.Rotation(math.radians(p.at(a, f)), 4, 'Z') for f in KEY]); bake(c.wheel[i], FR, [Matrix.Translation((0, -1.3, 2.75)) @ Matrix.Rotation(-p.at(w, f), 4, 'X') for f in KEY]); i += 1
    return c, pose
def tilt(pitch, roll, d=C.D/2-4.3, w=C.W/2-5.2):
    """Leans over the wheels that stay on the floor."""
    a = math.radians(pitch); y = -d if a > 0 else d; r = math.radians(roll); x = w if r > 0 else -w; return Matrix.Translation((0, y, 0)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, -y, 0)) @ Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(r, 4, 'Y') @ Matrix.Translation((-x, 0, 0))
def build(F, night=None):
    FR = list(F); a, b = (FR[0], FR[-1]) if night is None else (0, 0); FK = [f-p.END for f in FR]; cam = begin(26); y0, y1 = (p.lens(a)['loc'][1], p.lens(b)['loc'][1]) if night is None else (-1500., 0.); y0, y1 = min(y0, y1), max(y0, y1); near = lambda lo, hi: hi > y0-900 and lo < y1+4200; inside = b > 362; hall_ = a < 474
    if a > 402: near = lambda lo, hi: lo < 5200 and hi > 3300
    s_ = daylight(az=201, el=34, power=5.4, hex_='#FFE9CC', angle=.55); sky(((-.5, '#CFE0FA'), (0, '#D6E6FF'), (.22, '#86B4FF'), (.8, '#2A6BEE')), Vector(s_['dir']), 1.05, .60, '#FFF1D8', (4., 40.), (.2, 2.), tint='#BBD2FF')
    fl = stone(); wh = coat('f-white', '#F5F7FB', .36, .05, spec=.45); bl = plaster_blue(); st = alu_(); S = C.shells(); soil = principled('f-soil', '#2A2230', rough=.95, bump=(.6, .8, 2.)); wt = coat('f-trough', '#F4F6FB', .30, .05, spec=.5)
    # floors
    if near(-2700, RY0): quad(XL-30, XR, -2700, RY0, 0, fl, 'floorA')
    if near(RY0, RY1): mesh_obj('ramp', [(RX, RY0, 0), (XR, RY0, 0), (XR, RY1, ZB), (RX, RY1, ZB)], [(0, 1, 2, 3)], fl, False); boxes([(XL-30, RX, RY0+i*TR, RY0+(i+1)*TR, ZB-20, (i+1)*ZB/NST) for i in range(NST)], fl, 'steps'); quad(XL-30, RX, RY0+NST*TR, RY1, ZB, fl, 'landing'); mesh_obj('cheek', [(RX, RY0, 0), (RX, RY1, ZB), (RX, RY0, ZB)], [(0, 1, 2)], fl, False); railing(RX+3, RY0, RY1, st); boxes([(XL-30, RX, RY0+i*TR-.3, RY0+i*TR+2.2, i*ZB/NST-.1, i*ZB/NST+.12) for i in range(NST)], coat('f-nose', '#1C55EE', .5, .1), 'nosing')
    if near(RY1, EY0): quad(XL-30, XR, RY1, EY0+30, ZB, fl, 'floorB')
    if near(EY0-300, PORT):
        n = 13; q = (EY1-EY0)/n; boxes([(x0, x1, EY0+i*q, EY0+(i+1)*q+(PORT-EY1 if i == n-1 else 0), ZB-20, ZB+(i+1)*(ZC-ZB)/n) for x0, x1 in ((XL-30, EX-64), (EX+64, XR)) for i in range(n)], fl, 'stairs'); quad(EX-64, EX+64, EY1+10, PORT+10, ZC, fl, 'upper'); escalator(EX, FR, p.phase)
        mesh_obj('under', [(EX-64, EY0-20, ZB-3), (EX+64, EY0-20, ZB-3), (EX+64, EY1+20, ZC-30), (EX-64, EY1+20, ZC-30)], [(0, 1, 2, 3)], principled('f-dark', '#17142E'), False)
    # the glass front, the blue wall with its doors, the ceiling
    if hall_:
        for lo, hi, z in ((-2700, RY0+300, 0), (RY0+300, EY0+100, ZB), (EY0+100, PORT, ZC-60)):
            if near(lo, hi): panes(lo, hi, z, wh)
        outside(); boxes([(XR, XR+20, -2700, PORT, ZB-20, TOP+40)], bl, 'blue wall'); boxes([(XR-3, XR+1, y+1, y+262.4, z+1, z+253) for y in np.arange(-2640, PORT-200, 264.) for z in (ZB+(105 if y < RY0+400 else 0)+255.*np.arange(4))], bl, 'panels'); boxes([(XR-4.6, XR, -2700, RY0, 0, 11), (XR-4.6, XR, RY1, PORT, ZB, ZB+11)], st, 'base'); 
        ceil = ceiling(-1500, PORT)
        quad(XR, XL-20, -2700, PORT, TOP+60, principled('f-roof', '#808080'), 'roof', None).visible_camera = False; bpy.data.objects['roof'].visible_diffuse = bpy.data.objects['roof'].visible_glossy = False
        if near(-2700, RY0): doors([-934+i*132. for i in range(12)], 0, wh, bl, st); [drum(170, y, 0, wh, st) for y in (330,)]+[drum(-400, y, 0, wh, st, 27) for y in (-60, 480)]; trough(430, 560, 640, 880, -58, 96, wt, soil, 3, 90, 130)
        if near(RY1, 2700):
            [setattr(drum(x, y, ZB, wh, st), 'visible_shadow', (x, y) != (-360, 2700)) for x, y in ((-360, 1500), (-360, 2100), (-360, 2700), (450, 1500), (450, 2100))]; trough(500, 600, 1640, 1960, ZB, 52, wt, soil, 5, 95, 150); trough(500, 600, 2240, 2560, ZB, 52, wt, soil, 9, 95, 150)
            for y in (1700, 2420, 3060): rbox('bench', 74, 250, 13, 5, bench_mat(), 6, loc=(-440, y, ZB+39)); boxes([(-462, -418, y-100, y-92, ZB, ZB+33), (-462, -418, y+92, y+100, ZB, ZB+33)], st, 'legs')
            doors([1500+i*230. for i in range(4)], ZB, wh, bl, st, 13)
        if near(CY0, CY1+300): bar(wh, coat('f-bar', '#1C55EE', .36, .05, spec=.45), st)
        if near(EY0, PORT): trough(-540, -430, 3270, 3420, ZB, 60, wt, soil, 13, 80, 170); trough(500, 610, 3290, 3440, ZB, 60, wt, soil, 14, 80, 150)
    if near(PORT-900, PORT+200):                                                          # the wall with the portal
        w = 104.; boxes([(XL-30, EX-w, PORT, PORT+18, ZC, TOP+40), (EX+w, XR, PORT, PORT+18, ZC, TOP+40), (EX-w, EX+w, PORT, PORT+18, ZC+268, TOP+40)], bl, 'portal wall'); boxes([(EX-w-10, EX-w, PORT-22, PORT+24, ZC, ZC+278), (EX+w, EX+w+10, PORT-22, PORT+24, ZC, ZC+278), (EX-w-10, EX+w+10, PORT-22, PORT+24, ZC+268, ZC+278)], wh, 'portal'); e = boxes([(EX-w, EX-w+1.2, PORT-6, PORT+4, ZC, ZC+268), (EX+w-1.2, EX+w, PORT-6, PORT+4, ZC, ZC+268), (EX-w, EX+w, PORT-6, PORT+4, ZC+266.8, ZC+268)], emission('f-pglow', '#DCE8FF', 5.), 'portal glow'); text('Hall 1', 74/TYPE_K, principled('f-num', '#FFFFFF', rough=.45), (EX, PORT-1, ZC+352), (math.pi/2, 0, 0), 'AnekLatin-ExpandedExtraBold', 2.)
    lev = lambda f: 1-smooth(ramp(f, 440, 462))
    if b > 330: theatre(FR, True, lev)
    if night is not None:
        c, pose = hero(FR, S, FK=FK); return night(FR, dict(cam=cam, sun=s_, shells=S, ceil=ceil, case=c, stone=fl))
    if b >= BEAM[0]-1 and a <= BEAM[1]+1: thrown(FR, [bpy.data.materials[n] for n in ('f-tread', 'f-stone', 'f-edge') if n in bpy.data.materials])
    # the cast
    c, pose = hero(FR, S); k = lambda f: 1.; dot(FR, lambda f: float(np.interp(f, [0, 364, 378, 440, 462, 480], [1.1, 1.1, 1.0, .95, 1.0, 1.1]))); WHERE['case'] = (c.root, (0, 0, 30)); WHERE['top'] = (c.root, (0, 0, 56))
    if b >= 250:
        u = cup(); M = []; vis = []
        for f, Pz in zip(FR, pose):
            q = p.cup(f); vis.append(q is not None)
            if q is None: M.append(Matrix.Translation((0, -4000, 0)))
            elif isinstance(q[0], str): M.append(Pz @ Matrix.Translation((*p.SPOT_ON_CASE, p.CASE_H-.05)) @ Matrix.Rotation(math.radians(q[1]), 4, 'X') @ Matrix.Rotation(math.radians(q[2]), 4, 'Y') @ Matrix.Rotation(.6, 4, 'Z'))
            else: M.append(Matrix.Translation(tuple(q[0])) @ Matrix.Rotation(math.radians(q[1]), 4, 'X') @ Matrix.Rotation(math.radians(q[2]), 4, 'Y') @ Matrix.Rotation(.6, 4, 'Z'))
        bake(u, FR, M); [bake_vis(o, FR, vis) for o in u.children]
    if b >= 118 and a <= 236:
        fr, crew = p.crowd(); names = ('blue', 'indigo', 'sky', 'alu', 'white', 'gold'); hexs = dict(blue='#3F7BFF', indigo='#2A1577', sky='#5E9BFF', alu='#2563EB', white='#E3A02C', gold='#E3A02C')
        for i, (Q, dd, h) in enumerate(crew):
            n_ = names[i % 6]; sz = ((37., 22., 49.), (42., 25., 60.), (34., 20., 46.))[i % 3]; o = C.Case(S[n_], size=sz, name='other'); g_ = lambda A, f: np.array([np.interp(f, fr, A[:, 0]), np.interp(f, fr, A[:, 1])]); bake(o.root, FR, [Matrix.Translation((*g_(Q, f), ZB)) @ Matrix.Rotation(math.radians(np.interp(f, fr, h)), 4, 'Z') for f in FR]); o.grip.location.z = (0, 0, 22, 0, 30)[i % 5]; r = 14.5
            d = lathe('odot', [(0, .3)]+[(r*u, .3) for u in (.3, .6, .85, .92, 1.)], light_mat('f-od%d' % i, hexs[n_], FR, lambda f: 1.1, .08), 56); uvs(d, np.tile(np.array([(u, 0) for u in (0, .3, .6, .85, .92, 1.)]), (56, 1))); d.visible_shadow = False; pu = lambda f, i=i: 1+.16*math.sin(f*.52+i*2.); bake(d, FR, [Matrix.Translation((*g_(dd, f), ZB)) @ Matrix.Scale(pu(f), 4) for f in FR])
    number(FR, c)
    Cam(cam, p.lens, FR); return None, lambda f: dict(bloom=float(np.interp(f, [0, 360, 384, 480], [.07, .07, .14, .2])), vig=.12, contrast=1.08, sat=1.03, ev=float(np.interp(f, [0, 358, 374, 398, 440, 464], [0., 0., .25, .25, .25, .6])))
def number(FR, c):
    """On the seat the dot turns into its number."""
    if FR[-1] < 404: return
    m, n = p.middle(440); w = glow('f-n14', '#FFFFFF', FR, lambda f: 1.7*float(smooth(ramp(f, 405.5, 408)))*(1-float(smooth(ramp(f, 462, 470))))); t = text('14', 15.5/TYPE_K, w, (0, 0, 0), (0, 0, 0), 'AnekLatin-ExpandedExtraBold', .02); up_ = Vector((0, -.09, 1)).normalized(); z = Vector(n).normalized(); x = up_.cross(z).normalized(); y = z.cross(x); R = Matrix((x, y, z)).transposed().to_4x4(); bake(t, FR, [Matrix.Translation(tuple(m+n*1.4)) @ R @ Matrix.Scale(max(.01, float(back(ramp(f, 407, 413), 2.2))*(1-float(ramp(f, 464, 471)))), 4) for f in FR], [407 < f < 471 for f in FR]); t.visible_diffuse = t.visible_shadow = False; t.location.z += 0
def bench_mat():
    from ten.follow.theatre import fabric
    return fabric('f-benchwool')
def plaster_blue():
    from remember.hall import plaster
    return plaster('f-bluewall', '#1F5BEA', '#1A50D8')
