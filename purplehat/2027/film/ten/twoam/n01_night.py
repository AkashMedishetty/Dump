"""0-176: night. A phone rings, buzzes itself off the bedside table and lands on a blue duvet; the lamp comes on. Then the duvet is pulled away, and under it nobody sleeps: everything lies ready.
682-704: out of the white end of a roll, which is the moon, back to the first picture."""
from ten.kit import *
from ten.twoam import art
from ten.twoam.cloth import BED, OUT
from remember.things import cast, chai_mat
A, Z0 = START['n01_night'], START['n09_moon']; BOUNCES = (5, 2); TIP, LAND, LAMP, PULL = 44, 55, 66, 143                            # frames: over the edge, on the duvet, the lamp, the duvet goes
WALL = 58.; EYE0 = Vector((-4., -19., 18.5)); AT0 = Vector((-.4, 30., 5.0)); RM = 74.; P0 = Vector((1., 14., 0)); DROP = Vector((1.5, -41., 0))
BUZZ = tuple((a+o, a+o+5.5) for a in (0, 22) for o in (0, 8.25))+((44, 47),)                      # when it buzzes: two and a rest
SYL = (59, 63, 67.5, 72, 77, 82, 85, 91, 112, 116.5, 121, 126)                                # the client's syllables
def moon_at(px=665., py=250., dist=1560.):
    """The place in the sky that lies at this pixel of the first picture."""
    M = cam_matrix(dict(loc=EYE0, at=AT0)).to_3x3(); k = 960./(18/24.); d = M @ Vector(((px-540)/k, (960-py)/k, -1.)); return EYE0+d.normalized()*dist
MOON = moon_at()
def buzz(f):
    f = f if f < 300 else f-704; return max([smooth(ramp(f, a-.6, a+.6))*(1-smooth(ramp(f, b-.6, b+.6))) for a, b in BUZZ]+[smooth(ramp(f, -6, -5))*(1-smooth(ramp(f, -2, -1)))*0])
def ripple_wall():
    """The wall by night, with the light the trembling water throws on it."""
    m, k = fresh('n-wall', '#3C62C8', rough=.9, spec=.12); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; K_(bump(noise(P, .7, 6, .6), .12, .1), b.inputs['Normal']); w = N('ShaderNodeValue'); w.name = 'T'; a = N('ShaderNodeValue'); a.name = 'AMP'
    sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); dx, dz = M('SUBTRACT', sp.outputs[0], -17.), M('SUBTRACT', sp.outputs[2], 23.); r = M('SQRT', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', M('MULTIPLY', dz, dz), .55))); fall = rng(r, 16., 3., 0, 1, True)
    tw = N('ShaderNodeCombineXYZ'); K_(M('ADD', sp.outputs[0], M('MULTIPLY', noise(P, .10, 2, .5), 14.)), tw.inputs[0]); K_(M('MULTIPLY', sp.outputs[2], .7), tw.inputs[1]); K_(M('MULTIPLY', w.outputs[0], 1.), tw.inputs[2]); v = N('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Scale'].default_value = .20; K_(tw.outputs[0], v.inputs['Vector']); v2 = N('ShaderNodeTexVoronoi'); v2.feature = 'DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value = .20; K_(tw.outputs[0], v2.inputs['Vector']); line = M('POWER', rng(v2.outputs[0], .36, .0, 0, 1, True), 2.6)
    e = M('MULTIPLY', M('MULTIPLY', M('ADD', line, .16), M('MULTIPLY', fall, fall)), a.outputs[0]); b.inputs['Emission Color'].default_value = (*lin('#9CC4FF'), 1); K_(e, b.inputs['Emission Strength']); return m
def cotton(name='n-duvet', hex_='#1C55EE'):
    """Washed cotton over down: a fine weave, small creases."""
    m, k = fresh(name, hex_, rough=.72, spec=.18, sheen=.35, sheen_tint='#8FB4FF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeUVMap').outputs[0]; c = noise(P, .20, 4, .5, .25); f = noise(P, 1.3, 4, .6); w = noise(P, 22., 2, .6); K_(bump(M('ADD', M('ADD', M('MULTIPLY', c, 1.5), M('MULTIPLY', f, .22)), M('MULTIPLY', w, .05)), .75, .9), b.inputs['Normal']); K_(mix_(rng(c, .35, .7, 0, 1, True), '#1746D6', hex_), b.inputs['Base Color']); return m
def window():
    fr = coat('n-frame', '#DCE6FB', .4, .04); x0, x1, z0, z1 = -34., 40., 24., 138.; hole = [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]; cut_sheet('wall', [(-300, -90), (300, -90), (300, 260), (-300, 260)], [np.array(hole)], 14., [ripple_wall(), fr], 1).location = (0, WALL, 0)
    for w, h, x, z in ((3.4, z1-z0, x0+1.7, (z0+z1)/2), (3.4, z1-z0, x1-1.7, (z0+z1)/2), (x1-x0, 3.4, (x0+x1)/2, z0+1.7), (x1-x0, 3.4, (x0+x1)/2, z1-1.7), (2.0, z1-z0, 3., (z0+z1)/2), (x1-x0, 2.0, (x0+x1)/2, 62.), (x1-x0, 2.0, (x0+x1)/2, 100.)): rbox('bar', w, 4. if h > w else 3.4, h, .3, fr, loc=(x, WALL+7, z))
    rbox('sill', x1-x0+10, 14, 2.4, .6, fr, loc=((x0+x1)/2, WALL-3, z0-1.2))
def moon():
    m = bpy.data.materials.new('n-moon'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .030; n.inputs['Detail'].default_value = 5; K(tc.outputs['Object'], n.inputs['Vector']); r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .40; r.color_ramp.elements[0].color = (*lin('#C4D3F2'), 1); r.color_ramp.elements[1].position = .60; r.color_ramp.elements[1].color = (*lin('#FFFFFF'), 1); K(n.outputs[0], r.inputs[0]); e = N('ShaderNodeEmission'); e.inputs[1].default_value = 1.9; o = N('ShaderNodeOutputMaterial'); K(r.outputs[0], e.inputs[0]); K(e.outputs[0], o.inputs[0]); q = lathe('moon', [(0, 0), (RM, 0)], m, 128); q.location = MOON; q.rotation_euler = (Vector((0, -30, 14))-MOON).to_track_quat('Z', 'Y').to_euler(); q.visible_diffuse = q.visible_glossy = q.visible_shadow = False
    g = bpy.data.materials.new('n-sky'); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc, sp, mr, rr, e, o = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeValToRGB'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); K(tc.outputs['Position'], sp.inputs[0]); K(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = -200; mr.inputs[2].default_value = 2200; K(mr.outputs[0], rr.inputs[0]); rr.color_ramp.elements[0].color = (*lin('#4C86FF'), 1); rr.color_ramp.elements[1].color = (*lin('#0C2A9C'), 1); K(rr.outputs[0], e.inputs[0]); e.inputs[1].default_value = .55; K(e.outputs[0], o.inputs[0]); s = mesh_obj('sky', [(-4000, 1700, -800), (4000, 1700, -800), (4000, 1700, 4000), (-4000, 1700, 4000)], [(0, 1, 2, 3)], g, False); s.visible_diffuse = s.visible_shadow = False
def table():
    wn = walnut('l-walnut', axis=0); rbox('top', 56, 44, 2.6, .5, wn, loc=(0, 22, -1.3)); rbox('body', 53, 41, 15, .4, wn, loc=(0, 23, -10.4)); rbox('drawer', 47, 1.6, 11, .4, wn, loc=(0, 2., -10.2)); kn = brass('n-brass', '#E0AE55', .16); turned_('knob', [(0, 0), (1.3, .1), (1.5, .8), (.6, 1.5), (.6, 2.6), (0, 2.6)], kn, 40, None, (0, -1.2, -10.2), 'y'); rbox('foot', 48, 38, 40, .4, wn, loc=(0, 24, -38))
def thin(name, col, ior, lit=0.):
    """Clear glass or water without the dear light paths: see-through, with a sharp mirror at its edges."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, g, x, f, o, e, a = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeLayerWeight'), N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeAddShader'); t.inputs[0].default_value = (*col, 1); g.inputs['Roughness'].default_value = .02; f.inputs[0].default_value = .22; K(f.outputs['Facing'], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], a.inputs[0]); e.inputs[0].default_value = (.35, .6, 1., 1); e.inputs[1].default_value = .22+lit; K(e.outputs[0], a.inputs[1]); K(a.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def glass_water(FR):
    root = empty('water', (-15.5, 27., 0)); g = thin('n-glass', (.86, .93, 1.), 1.5); lathe('g', [(0, 0), (3.0, 0), (3.2, .25), (3.6, 10.4), (3.5, 10.5), (3.38, 10.4), (3.0, .9), (0, .8)], g, 72, root); w = thin('n-water', (.62, .80, 1.), 1.33, .10); n = 22; prof = [(0, .82), (2.98, .92), (3.29, 7.4)]; nr = 16; V = [(r*math.cos(a), r*math.sin(a), z) for a in np.arange(72)/72*2*math.pi for r, z in prof]; F = [(k*3+i, ((k+1) % 72)*3+i, ((k+1) % 72)*3+i+1, k*3+i+1) for k in range(72) for i in range(2)]; o = mesh_obj('w', V, F, w, True, root)
    a = np.arange(72)/72*2*math.pi; R = np.linspace(0, 3.29, nr); base = np.array([(r*math.cos(t), r*math.sin(t), 7.4) for r in R for t in a]); Q = [(i*72+j, (i+1)*72+j, (i+1)*72+(j+1) % 72, i*72+(j+1) % 72) for i in range(nr-1) for j in range(72)]; rr = np.repeat(R, 72)
    S = []
    for f in FR: v = base.copy(); v[:, 2] += (.012+.17*buzz(f))*np.sin(rr*5.2-f*2.3)*(1-.4*rr/3.3); S.append(v)
    s = mesh_obj('s', S[0], Q, w, True, root); shape_anim(s, FR, S); return root
def q0_(f): return f if f < 300 else f-704
def lamp(FR):
    """Brass stem, linen shade. It clicks on at LAMP."""
    on = lambda f: 0. if f < LAMP or f > 300 else 1.+.5*math.exp(-(f-LAMP)/2.); root = empty('lamp', (17.5, 29., 0)); br = brass('n-brass', '#E0AE55', .16); turned_('base', [(0, 0), (6.2, 0), (6.4, .3), (6.3, 1.), (1.2, 1.7), (.7, 2.6), (.7, 21), (0, 21)], br, 72, root); m = bpy.data.materials.new('n-shade'); m.use_nodes = True; b = nodes(m); b.inputs['Base Color'].default_value = (*lin('#F3EEE2'), 1); b.inputs['Roughness'].default_value = .9; b.inputs['Emission Color'].default_value = (*lin('#FFC27A'), 1); bake_value(m.node_tree, b.inputs['Emission Strength'].path_from_id('default_value'), FR, [1.7*on(f) for f in FR])
    s = lathe('shade', [(8.6, 16.), (6.2, 30.), (6.05, 30.), (8.45, 16.), (8.6, 16.)], m, 96, root); s.visible_shadow = False; l = bpy.data.lights.new('bulb', 'POINT'); l.shadow_soft_size = 3.; l.color = lin('#FFB45E'); o = link(bpy.data.objects.new('bulb', l), root); o.location = (0, 0, 20.); bake_value(l, 'energy', FR, [4.4e4*on(f) for f in FR]); a = area('warm', (46, -26, 24), (0, -56, BED), 16, 1., '#FFC98A'); bake_value(a.data, 'energy', FR, [1.5e5*on(f)*(1-.30*smooth(ramp(q0_(f), PULL-1, PULL+3))) for f in FR]); a.visible_glossy = True
def ready():
    """What lies under the duvet. Nobody."""
    wh = principled('n-card', '#FAFAF7', rough=.7, spec=.2); bl = principled('n-cardb', '#1C55EE', rough=.6, spec=.2); ik = principled('n-ink', '#1B0850', rough=.6, spec=.2); w_ = principled('n-w', '#FFFFFF', rough=.6); z = BED+.6; up = lambda o, x, y, a, h=0.: setattr(o, 'matrix_world', Matrix.Translation((x, y, z+h)) @ Matrix.Rotation(math.radians(a), 4, 'Z'))
    bed = principled('n-sheet', '#EDF2FC', rough=.85, spec=.1, bump=(.5, .10, .3)); g = np.random.default_rng(3); n = 90; x, y = np.linspace(-105, 105, n), np.linspace(-215, -3, n); X, Y = np.meshgrid(x, y); from scipy.ndimage import gaussian_filter as gf; q = gf(g.normal(0, 1, X.shape), (2.6, 1.1))*2.2+gf(g.normal(0, 1, X.shape), 5)*4.; Zb = BED+np.minimum(q, .55); mesh_obj('sheet', np.stack([X, Y, Zb], -1).reshape(-1, 3), [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(n-1) for j in range(n-1)], bed)
    for i, (k, hx) in enumerate((('play', 0), ('slab', 1), ('mono', 0), ('nice', 0))):        # type samples
        c = empty('c'); rbox('card', 7.4, 10.6, .12, .05, bl if hx else wh, loc=(0, 0, .06), parent=c); t = text('Aa', 5.2, w_ if hx else ik, (0, .2, .135), (0, 0, 0), 'twoam-'+k, 0., 'CENTER', c); text(str(i+1), 1.0, w_ if hx else ik, (-2.8, -4.4, .135), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., 'CENTER', c); up(c, -9.6+i*1.5, -34.+i*.25, 9-7*i, .13*i)
    r = tape_roll((8., -72, z)); r.scale = (.92,)*3
    # tape measure: chrome box, blue band run out a little
    t = empty('m'); ch = chrome(); rbox('box', 6.4, 6.0, 3.0, .9, coat('n-blue', '#1C55EE', .3, .03), loc=(0, 0, 1.5), parent=t); turned_('lid', [(0, 3.0), (2.3, 3.0), (2.4, 3.1), (2.2, 3.2), (0, 3.2)], ch, 60, t); b_ = rbox('band', 9., 2., .05, .02, principled('n-band', '#FFFFFF', rough=.35, spec=.5), loc=(7.4, -1.6, .4), parent=t); rbox('hook', .25, 2.2, 1., .08, ch, loc=(11.9, -1.6, .3), parent=t)
    for i in range(17): rbox('t', .06, 1.1 if i % 5 == 0 else .6, .01, .004, ik, loc=(3.6+i*.5, -1.1 if i % 5 else -1.35, .435), parent=t)
    up(t, -9.6, -53.5, 0)
    c = empty('cut'); rbox('grip', 11.5, 2.2, 1.3, .55, coat('n-blue', '#1C55EE', .3, .03), loc=(0, 0, .65), parent=c); rbox('rail', 9., .9, .3, .1, ch, loc=(1.2, 0, 1.25), parent=c); rbox('slide', 1.8, 1.1, .6, .2, principled('n-w2', '#F4F6FB', rough=.4), loc=(-1., 0, 1.55), parent=c); mesh_obj('blade', [(5.4, -.75, .7), (9., -.75, .7), (8.2, .75, .7), (5.4, .75, .7), (5.4, -.75, .78), (9., -.75, .78), (8.2, .75, .78), (5.4, .75, .78)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], ch, False, c); up(c, 7.4, -52.5, 8)
    C = cast('blue'); from reels.kit import card; o = card('Zoya', 'Crew', C); o.matrix_world = Matrix.Translation((-7.4, -72., z+.1)) @ Matrix.Rotation(math.radians(-4), 4, 'Z') @ Matrix.Scale(.86, 4) @ Matrix.Translation((0, -7.3, 0)); st = weave('i-rib', '#1C55EE', .16); Q = bez((-7.6, -66.6, 0), (-7.4, -62.5, 0), (-3.5, -60.2, 0), (-.6, -63., 0), (-.4, -72., 0), (-1.5, -82., 0), (-.8, -98., 0), (-2.5, -118., 0), (-1., -150., 0), n=24)[:, :2]; o = ribbon('strap', Q, 1.4, st, z+.16); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .1; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; uvs(o, np.vstack([np.c_[np.zeros(len(Q)), d], np.c_[np.full(len(Q), 1.4), d]])); o.data.materials.clear(); o.data.materials.append(st)
    tm = principled('n-tea', '#B5682C', rough=.35, spec=.3, emit=.10, emit_hex='#C9762F'); q = chai((8., -34., z)); [c.data.materials.__setitem__(0, tm) for c in q.children_recursive if c.type == 'MESH' and c.data.materials[0].name.startswith('l-tea')]; [(setattr(c, 'scale', (.96, .96, 1))) for c in q.children_recursive if c.name.startswith('tea')]; [(c.data.materials.__setitem__(0, thin('n-tumbler', (.97, .99, 1.), 1.45)), setattr(c, 'visible_shadow', False)) for c in q.children_recursive if c.type == 'MESH' and c.data.materials[0].name.startswith('l-tumbler')]; return z
def steam(FR):
    """Breath of the chai: two thin veils that rise and bend."""
    m = bpy.data.materials.new('n-steam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.55, .55, .16); K(tc.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 3; n.inputs['Distortion'].default_value = 1.2; K(mp.outputs[0], n.inputs['Vector']); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = .48; r.inputs[2].default_value = .75; r.inputs[4].default_value = 1.; K(n.outputs[0], r.inputs[0]); uv = N('ShaderNodeUVMap'); sp = N('ShaderNodeSeparateXYZ'); K(uv.outputs[0], sp.inputs[0]); f1 = N('ShaderNodeMath'); f1.operation = 'MULTIPLY'; K(sp.outputs[0], f1.inputs[0]); K(r.outputs[0], f1.inputs[1]); t, e, x, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin('#FFE9CF'), 1); e.inputs[1].default_value = 1.1; K(f1.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); bake_value(nt, mp.inputs['Location'].path_from_id('default_value'), FR, [-.045*f for f in FR], 2)
    V, F, U = [], [], []; n_ = 14
    for i in range(n_):
        for j in range(7): u, v = i/(n_-1), j/6-.5; V.append((8+v*5.2*(1+.7*u)+1.2*math.sin(u*4), -33.5+.8*math.sin(u*5+1)+3*u, BED+8.0+u*24)); U.append((math.sin(math.pi*(v+.5))*math.sin(math.pi*min(1, u*1.02))**.7, 0))
    F = [(i*7+j, i*7+j+1, (i+1)*7+j+1, (i+1)*7+j) for i in range(n_-1) for j in range(6)]; o = mesh_obj('steam', V, F, m); uvs(o, U); o.visible_shadow = False; bake_vis(o, FR, [PULL+6 <= f < 300 for f in FR]); return o
def level(f): return clamp(max([math.exp(-max(f-s, 0)/2.4)*(f >= s-.4) for s in SYL if f >= s-.4] or [0]))
def phone_way(FR):
    """Buzzes over the wood, hangs over the edge, falls, sinks into down, jumps at every word."""
    M = []; g = 981./24**2
    ground = -10.7
    for f in FR:
        q = f if f < 300 else f-704; bz = buzz(f); jit = math.sin(f*2.9)*bz; tr = sum(ramp(q, a, b) for a, b in BUZZ[:4])/4.; y = P0.y-13.2*tr; yaw = 7+5*math.sin(tr*5.)+1.1*jit; x = P0.x+1.2*math.sin(tr*4)
        if q <= TIP: M.append(Matrix.Translation((x, y, .05*abs(jit))) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')); continue
        u = ramp(q, TIP, LAND); x0, y0 = P0.x+1.2*math.sin(4), P0.y-13.2; t = q-TIP
        if q < LAND: xx, yy = mix(x0, DROP.x, u), mix(y0, DROP.y, u**1.15); zz = mix(0, ground, u**1.9)+7.5*math.sin(math.pi*u)*(1-u*.3); pitch = 360*smooth(u)*-1; M.append(Matrix.Translation((xx, yy, zz)) @ Matrix.Rotation(math.radians(mix(7+5*math.sin(5.), -9, u)), 4, 'Z') @ Matrix.Rotation(math.radians(-pitch), 4, 'X') @ Matrix.Rotation(math.radians(10*math.sin(math.pi*u)), 4, 'Y')); continue
        d = min(q, PULL+1.)-LAND; go = max(0., q-PULL-1.); b = 3.4*math.exp(-d/3.2)*abs(math.sin(d*.62)); lv = level(q); M.append(Matrix.Translation((DROP.x-1.2*go**1.5, DROP.y-3.2*go**1.6, 5.5*go)) @ Matrix.Rotation(math.radians(24*go), 4, 'X') @ Matrix.Identity(4) if False else Matrix.Translation((DROP.x-1.2*go**1.5, DROP.y-3.2*go**1.6, ground+7.*go+b+.55*lv-.4*(1-math.exp(-d/2.)))) @ Matrix.Rotation(math.radians(-9+3*math.exp(-d/4.)*math.sin(d*.9)+1.6*lv*math.sin(q*2.4)), 4, 'Z') @ Matrix.Rotation(math.radians(17+7*math.exp(-d/3.)*math.cos(d*.8)+1.5*lv), 4, 'X') @ Matrix.Rotation(math.radians(-3+4*math.exp(-d/3.)*math.sin(d*.7)), 4, 'Y'))
    return M
def build(F):
    FR = list(F); late = FR[len(FR)//2] > 300; q0 = lambda f: f if f < 300 else f-704; cam = begin(28); d = Vector((-.30, -1., -.62)).normalized() if False else (Vector((0, -30, 0))-Vector((20, 60, 66))).normalized(); s = sun('moonlight', d, 3.9, '#9DBEFF', .6); world('#3A6CF5', '#2450D8', .50); window(); moon(); table(); glass_water(FR); lamp(FR)
    wm = bpy.data.materials['n-wall'].node_tree; bake_value(wm, 'nodes["T"].outputs[0].default_value', FR, [f*.055+.0*buzz(f) for f in FR]); bake_value(wm, 'nodes["AMP"].outputs[0].default_value', FR, [(.22+1.5*max(buzz(f), .6*buzz(f-1), .35*buzz(f-2)))*(1. if q0(f) < 60 else .3) for f in FR])
    # duvet
    D = np.load(OUT+'duvet.npz'); ny, nx = D['n']; from remember.things import grid; k = lambda f: int(clamp(q0(f)-PULL, 0, len(D['P'])-1)); X, Y = D['P'][0][..., 0], D['P'][0][..., 1]; r2 = np.exp(-(((X-DROP.x)/8.5)**2+((Y-DROP.y)/11.5)**2)); S = []
    for f in FR:
        v = D['P'][k(f)].astype(np.float32).copy(); t = q0(f)
        if t >= LAND: dd = t-LAND; r = np.hypot(X-DROP.x, Y-DROP.y); hold = (1-ramp(t, PULL-1, PULL+2)); v[..., 2] += hold*(-3.*r2*(1-math.exp(-dd/1.6)*math.cos(dd*.7))+1.5*math.exp(-dd/7.)*np.sin(r*.22-dd*1.05)*np.exp(-r/32.)*min(1, dd/1.5)+.35*level(t)*np.exp(-r/16.)*np.sin(r*.45-t*1.6))
        S.append(v.reshape(-1, 3))
    du = mesh_obj('duvet', S[0], [tuple(q) for q in grid(ny, nx)[:, ::-1]], cotton()); uvs(du, D['uv'].reshape(-1, 2)); shape_anim(du, FR, S); so = du.modifiers.new('s', 'SOLIDIFY'); so.thickness = 1.6; so.offset = -1; bake_vis(du, FR, [q0(f) < PULL+28 for f in FR])
    # phone
    pm = [f'{OUT}call00.png']; root, mt = phone(pm[0], k=1.35); bake(root, FR, phone_way(FR), [q0(f) < PULL+9 for f in FR]); im = {}
    for c in root.children_recursive: bake_vis(c, FR, [q0(f) < PULL+9 for f in FR])
    pl = area('screenlight', (0, 0, 0), (0, 0, 10), 7., 1., '#6FA0FF', 14.); pl.parent = root; pl.location = (0, 0, 1.4); pl.rotation_mode = 'XYZ'; pl.rotation_euler = (math.pi, 0, 0); bake_value(pl.data, 'energy', FR, [900.*(1 if q0(f) < PULL+3 else 0) for f in FR]); pl.visible_glossy = False
    tex = mt.node_tree.nodes[mt['tex']]
    def each(f):
        q = q0(f); n = 'talk%d' % int(round(8*level(q)*(.7+.3*abs(math.sin(q*2.))))) if q >= LAND+2 else 'call%02d' % (int(q) % 18)
        if n not in im: im[n] = bpy.data.images.load(OUT+n+'.png')
        tex.image = im[n]
    if any(q0(f) > PULL-3 for f in FR): ready(); steam(FR)
    else: rbox('bed', 210, 200, 6, 2, principled('n-sheet', '#EDF2FC', rough=.85), loc=(0, -110, BED-4))
    global WHERE; WHERE = dict(phone=(root, (0, 0, .8)))
    a = area('fill', (-60, -120, 90), (0, -20, -10), 90, 1., '#4C82FF'); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.5e5*(1-.86*smooth(ramp(q0(f), PULL-2, PULL+5))) for f in FR])
    pc = path_cam([(-24, (-6., 200., 90.), (-60., 400., 170.), 0., 60, 16.), (-4, (-5., -25., 14.6), (-.6, 30., 7.2), 0., 24, 7., (1.5, 13., 1.)), (0, (-5., -25., 14.), (-.6, 30., 7.), 0., 24, 7., (1.5, 13., 1.))]) if False else None
    K1 = [(0, tuple(EYE0), tuple(AT0), 0., 24, 8., (1.5, 14., 1.)), (22, (-3., -23., 14.), (0., 30., 5.2), -2., 24, 8., (1.8, 9., 1.)), (42, (0., -30., 9.0), (1.4, 20., 2.6), -4., 24, 8., (1.8, 2., .8)), (50, (1.5, -47., 13.), (1.8, -8., -5.), -5., 25, 8., (1.5, -18., -4.)), (58, (5., -72., 6.), (2., -30., -13.), -4., 21.5, 8., (1.5, -41., -13.)), (90, (-5., -74., 8.), (3., -30., -13.), 2., 21.5, 8., (1.5, -41., -13.)), (122, (-12., -71., 7.), (4., -30., -13.), 5., 22, 8., (1.5, -41., -13.)), (PULL, (-9., -72., 13.), (1., -36., -17.), 3., 23, 8., (1.5, -41., -13.)), (PULL+7, (-2., -100., 22.), (-.6, -65., BED), 0., 25, 9., (0, -56., BED+1)), (PULL+28, (3., -98., 17.), (-.4, -68.5, BED+1), 1.5, 27, 9., (0, -56., BED+1)), (PULL+36, (4., -96., 13.), (-.4, -68.5, BED+1), 1.5, 28, 9., (0, -56., BED+1))]; pc = path_cam(K1)
    def fn(f):
        q = q0(f)
        if q < 0:                                                                            # out of the moon, back to the table
            u = ramp(q, -22, -1); e = 1-(1-u)**3.; k0 = dict(loc=EYE0, at=AT0, lens=24.); mdir = (MOON-Vector(k0['loc'])).normalized(); d1 = (Vector(k0['at'])-Vector(k0['loc'])).normalized(); dr = mdir.lerp(d1, smooth(u)**.8).normalized(); L = 24.*(260./24.)**(1-e); l = Vector(k0['loc']); return dict(loc=tuple(l), at=tuple(l+dr*56.), lens=L, fstop=mix(60., 8., smooth(u)), roll=0., focus=mix(900., 39., smooth(ramp(u, .3, 1))))
        k = pc(q)
        if q > 50: dd = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 0, 1)).lerp(Vector((0, 1, 0)), smooth(ramp(q, PULL-2, PULL+7))); k['up'] = tuple((u-dd*u.dot(dd)).normalized())
        return k
    Cam(cam, fn, FR); return each, lambda f: dict(bloom=.13, vig=.16, contrast=1.08, sat=1.04, ev=.25)
