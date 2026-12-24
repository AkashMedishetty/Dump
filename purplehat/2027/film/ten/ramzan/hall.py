"""The hall with the one long table: 300 places, a wall of star lattice on the right with the low sun behind it, a blue wall on the left that takes the light. Table top z = 0, the table runs along +y. Scenes 64-320."""
from ten.ramzan.things import *
PITCH, NS, Y0 = 44., 150, 20.; GX, PX_, HW = 15., 39., 58.; XW, ZF, ZC = 520., -75., 470.; YE = 6900.
seat = lambda i: Y0+PITCH*i
LAMP_Y = [64+132.*i for i in range(50)]; LZ = 47.                                             # the lamps over the table; how high their rim hangs
HALL_Y = [330.*i+240 for i in range(20)]
YW = 1090.                                                                                     # where the lens stands when the drum strikes
def on_at(y): return 258.+44.*(1-math.exp(-max(y-YW, 0.)/1500.))                                  # when the light (and the ring in the water) comes past y
def drum_at(y): return 256.+34.*(1-math.exp(-max(y-YW, 0.)/1700.))
def since(m, N, M, F, c0, a, L_):
    """Shader: frames since the wave came past this place."""
    t = N('ShaderNodeValue'); bake_value(m.node_tree, t.outputs[0].path_from_id('default_value'), list(F), [float(f)-c0-a for f in F]); return t.outputs[0]
def wave_time(m, k, F, c0, a, L_):
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; t = since(m, N, M, F, c0, a, L_); g = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeObjectInfo').outputs['Location'], g.inputs[0]); return M('ADD', t, M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', g.outputs[1], YW), 0.), -1./L_)), a))
def water_mat(F, rings):
    """Water in the glasses. rings: the drum has struck, rings run from the wall of the glass to its middle and back."""
    m = clear('r-water', 1.333, '#FBFDFF', .5)
    if not rings: return m
    k = (None,)+tuple(node_kit(m)); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; t = wave_time(m, k, F, 256., 34., 1700.); s = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], s.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', s.outputs[0], s.outputs[0]), M('MULTIPLY', s.outputs[1], s.outputs[1])))
    env = M('MULTIPLY', M('GREATER_THAN', t, 0.), M('EXPONENT', M('MULTIPLY', M('MAXIMUM', t, 0.), -1/26.))); go = rng(M('SUBTRACT', M('MULTIPLY', t, .62), M('SUBTRACT', 3.7, r)), 0., .8, 0, 1, True); h = M('MULTIPLY', M('MULTIPLY', M('SINE', M('ADD', M('MULTIPLY', r, 4.6), M('MULTIPLY', t, 1.05))), .034), M('MULTIPLY', env, go)); q = N('ShaderNodeBump'); q.inputs['Strength'].default_value = 1.; q.inputs['Distance'].default_value = 1.; K_(h, q.inputs['Height']); K_(q.outputs[0], m.node_tree.nodes[m['bsdf']].inputs['Normal']); return m
def lit_mat(name, hex_, k, F, base=0., stars=False, own=False):
    """Gives light from the moment the wave has come past the lamp."""
    if not stars: m = emission(name, hex_, k); K = (None,)+tuple(node_kit(m)); e = next(q for q in m.node_tree.nodes if q.type == 'EMISSION').inputs[1]
    else: m = brass(name, '#E3AC4C', .20); K = (None,)+tuple(node_kit(m)); e = nodes(m).inputs['Emission Strength']; nodes(m).inputs['Emission Color'].default_value = (*lin(hex_), 1)
    b, N, K_, M, rng, *_ = K; t = wave_time(m, K, F, 258., 44., 1500.); u = M('MULTIPLY', M('MULTIPLY', rng(t, 0., 4., 0, 1, True), M('ADD', 1., M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MAXIMUM', t, 0.), -.22)), .7))), k); 
    if own: oc = N('ShaderNodeSeparateColor'); K_(N('ShaderNodeObjectInfo').outputs['Color'], oc.inputs[0]); u = M('MULTIPLY', oc.outputs[0], k)          # every lamp has its own clock: the red of its object colour
    u = M('ADD', u, base)
    if stars:
        s = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], s.inputs[0]); x, y, z = s.outputs; n = 14.; w = M('MULTIPLY', M('ADD', M('DIVIDE', M('ARCTAN2', y, x), 2*math.pi), .5), n); rr = M('SQRT', M('ADD', M('MULTIPLY', x, x), M('MULTIPLY', y, y))); v = M('DIVIDE', M('SUBTRACT', z, 1.2), 4.2); fu, fv = M('SUBTRACT', M('FRACT', w), .5), M('SUBTRACT', M('FRACT', v), .5); a1, a2 = M('ABSOLUTE', fu), M('ABSOLUTE', fv); sq = M('MAXIMUM', a1, a2); di = M('MULTIPLY', M('ADD', a1, a2), .7071); star = M('LESS_THAN', M('MINIMUM', sq, di), .24); ok = M('MULTIPLY', M('GREATER_THAN', z, 1.2), M('LESS_THAN', z, 11.4)); u = M('MULTIPLY', u, M('ADD', M('MULTIPLY', star, ok), .028))
        bc = nodes(m).inputs['Base Color']; hole = M('MULTIPLY', star, ok); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K_(hole, mx.inputs['Factor']); src = bc.links[0].from_socket if bc.links else None; K_(src, mx.inputs[6]) if src else setattr(mx.inputs[6], 'default_value', bc.default_value[:]); mx.inputs[7].default_value = (*lin('#3A2208'), 1); K_(mx.outputs[2], bc)
    K_(u, e); m.cycles.emission_sampling = 'NONE'; return m
def lamp_meshes(F, k=1., own=False):
    """A pierced brass shade with a milk-glass globe under it, on a thin rod."""
    sh = [(13.8, 0), (14., .25), (13.9, .5), (13.4, 3.), (12.2, 6.2), (10., 9.2), (6.8, 11.4), (3.0, 12.6), (1.9, 13.2), (1.6, 15.), (.9, 15.6), (0, 15.7)]; ins = [(13.8, 0), (13.6, .4), (13.1, 3.), (11.9, 6.), (9.7, 8.9), (6.6, 11.), (0, 12.2)]
    a = turned_('shade', sh, lit_mat('r-pierced', '#FFC772', 9.*k, F, 0., True, own), 96); b = turned_('inside', ins, lit_mat('r-inside', '#FFB75A', 1.6*k, F, .02, False, own), 64); c = turned_('globe', [(4.6*math.sin(t), 4.6-4.6*math.cos(t)-1.2) for t in np.linspace(0, math.pi, 20)], lit_mat('r-globe', '#FFDDA0', 16.*k, F, .10, False, own), 32); d = turned_('cord', [(.28, 15.5), (.28, 480.)], rubber('r-cord', '#14204E'), 10); L_ = [a, b, c, d]; me = [o.data for o in L_]; [bpy.data.objects.remove(o) for o in L_]; return me
def chair_mesh():
    """A light wooden chair with a round back, seat towards -x."""
    P = []
    for x, y in ((-19, -19), (-19, 19), (19, -19), (19, 19)): P.append((*tube_part((x*1.08, y*1.08, ZF), (x*.95, y*.95, -31), 1.3, 12, 1.7), 0))
    a = np.linspace(-1.15, 1.15, 26); 
    for r, z, w in ((23., -2., 1.4), (22., -13., 1.1)): q = np.stack([r*np.cos(a)-1, r*np.sin(a), np.full(26, z)-2.*np.abs(a)**2], 1); v, f = tube_mesh(q, w, 12, 4); P.append((np.array(v), f, 0))
    for b in (-1.0, -.35, .35, 1.): P.append((*tube_part((19*math.cos(b)-1, 20*math.sin(b), -31), (23*math.cos(b)-1, 23*math.sin(b), -3), 1.0, 10), 0))
    t = np.linspace(0, 2*math.pi, 40, endpoint=False); sq = lambda s, z: np.stack([22*s*np.sign(np.cos(t))*np.abs(np.cos(t))**.6, 22*s*np.sign(np.sin(t))*np.abs(np.sin(t))**.6, np.full(40, z)], 1); V = np.vstack([sq(.9, -33), sq(1., -31.5), sq(1., -29.5), sq(.9, -28.), sq(.5, -27.6)]); Fq = [(i*40+j, i*40+(j+1) % 40, (i+1)*40+(j+1) % 40, (i+1)*40+j) for i in range(4) for j in range(40)]+[tuple(range(160, 200))]; P.append((V, Fq, 1)); o = merged('chair', P, [walnut('r-walnut', axis=2), velvet('r-seat', '#163FC8', '#7FA6FF')], True); me = o.data; bpy.data.objects.remove(o); return me
def skirt(x, y0, y1, mat, seed=1, step=3.):
    """The cloth that hangs down at the side of the table, in soft folds."""
    y = np.arange(y0, y1, step); g = np.random.default_rng(seed); w = np.interp(y, np.arange(y0-60, y1+120, 22.), g.normal(0, 1, len(np.arange(y0-60, y1+120, 22.)))); z = np.array([0, -.15, -.6, -1.6, -6, -18, -36, -56, ZF+2.]); amp = np.array([0, 0, .05, .2, .9, 2.0, 2.9, 3.6, 4.0]); s = np.sign(x); f = np.sin(y*.30+w*1.6)*.7+np.sin(y*.17+w)*.6; dx = np.array([-1.4, -.5, -.1, .15, .5, .9, 1.2, 1.4, 1.5]); P = np.stack([x+s*(dx[None]+amp[None]*f[:, None]), np.broadcast_to(y[:, None], (len(y), 9)), np.broadcast_to(z[None], (len(y), 9))], -1); return grid_obj('skirt', P if s < 0 else P, mat, False)
def inst(me, loc, name='i', rz=0., parent=None):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = parent
    if rz: o.rotation_euler = (0, 0, rz)
    return o
def only_sun(m, d):
    """A shadow that only the sun sees: for every other ray the sheet is not there."""
    nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; g = N('ShaderNodeNewGeometry'); q = N('ShaderNodeVectorMath'); q.operation = 'DOT_PRODUCT'; K_(g.outputs['Incoming'], q.inputs[0]); q.inputs[1].default_value = tuple(d); a = N('ShaderNodeMath'); a.operation = 'ABSOLUTE'; K_(q.outputs['Value'], a.inputs[0]); c = N('ShaderNodeMath'); c.operation = 'LESS_THAN'; c.inputs[1].default_value = math.cos(math.radians(2.5)); K_(a.outputs[0], c.inputs[0]); t, h, mx, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfDiffuse'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); h.inputs[0].default_value = (0, 0, 0, 1); K_(c.outputs[0], mx.inputs[0]); K_(h.outputs[0], mx.inputs[1]); K_(t.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); return m
TAZ, TEL = 64., 31.                                                                            # the light on the table keeps this angle, so that its stars stay stars
def table_sun(FR, k, creep):
    """The light on the table: stars from a lattice that hangs between it and the sun. It touches only what stands on the table."""
    a, e = math.radians(TAZ), math.radians(TEL); d = Vector((-math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), -math.sin(e))); s = sun('table', d, 13., '#FFD6A2', .32); bake_value(s.data, 'energy', FR, [13.*k(f) for f in FR]); H = [q*[1., 1.45] for q in star_holes(9, 84, 19., 2.9)]; w = 9*9.5; h = 84*9.5*1.45; o = cut_sheet('stars', [(-w-90, -h-20), (w+90, -h-20), (w+90, h+20), (-w-90, h+20)], H, .05, [only_sun(principled('r-stars', '#000000'), d)]*2); o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False; z = 70.; off = -d*(z/math.sin(e)); R = Matrix.Rotation(-math.pi/2, 4, 'X'); bake(o, FR, [Matrix.Translation((off.x+creep(f)[0], off.y+h-140+creep(f)[1], z)) @ R for f in FR]); return s, o, d
def ambient(m, hex_, F, fn):
    """A breath of light in a surface of the room, in place of all the bounces that are not worked out."""
    b = nodes(m); b.inputs['Emission Color'].default_value = (*lin(hex_), 1); bake_value(m.node_tree, b.inputs['Emission Strength'].path_from_id('default_value'), F, [fn(f) for f in F]); m.cycles.emission_sampling = 'NONE'; return m
def last_line(name, F, h):
    """The evening in the end window: gold up to the height h(f), above it the blue hour."""
    m = bpy.data.materials[name]; nt = m.node_tree; N, K_ = nt.nodes.new, nt.links.new; e = next(q for q in nt.nodes if q.type == 'EMISSION'); s = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], s.inputs[0]); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; K_(s.outputs[2], r.inputs[0])
    lo = bake_value(nt, r.inputs[1].path_from_id('default_value'), F, [h(f)-60. for f in F]); bake_value(nt, r.inputs[2].path_from_id('default_value'), F, [h(f)+30. for f in F]); c0, k0 = e.inputs[0].links[0].from_socket, e.inputs[1].links[0].from_socket; mc = N('ShaderNodeMix'); mc.data_type = 'RGBA'; K_(r.outputs[0], mc.inputs['Factor']); K_(c0, mc.inputs[6]); mc.inputs[7].default_value = (*lin('#2F63F2'), 1); K_(mc.outputs[2], e.inputs[0]); mk = N('ShaderNodeMix'); K_(r.outputs[0], mk.inputs[0]); K_(k0, mk.inputs[2]); mk.inputs[3].default_value = .75; K_(mk.outputs[0], e.inputs[1])
def link_light(l, rec, block=None):
    l.light_linking.receiver_collection = rec
    if block: l.light_linking.blocker_collection = block
def screens(sun_y=(-900, YE)):
    """The right wall: panels of lattice between white piers. Light that leaves it falls on table, floor and the blue wall."""
    p, st, n, m_ = 96., 13., (3, 4), principled('r-lattice', '#1C55EE', rough=.5); w, h = n[0]*p, n[1]*p; H = star_holes(*n, p, st); o = cut_sheet('panel', [(-w/2-14, -h/2-14), (w/2+14, -h/2-14), (w/2+14, h/2+14), (-w/2-14, h/2+14)], H, 5., [m_, principled('r-latedge', '#F3EDE2', rough=.6)]); me = o.data; bpy.data.objects.remove(o); y = sun_y[0]; k = 0; wh = principled('r-pier', '#F4F1EA', rough=.7)
    while y < sun_y[1]: q = inst(me, (XW, y+w/2+14, h/2-20), 'panel', math.pi/2); y += w+28; b = rbox('pier', 26, 34, ZC-ZF, 2, wh, 3, (XW, y+17, (ZC+ZF)/2)); y += 34; k += 1
    for z0, z1 in ((ZF, -34), (h-6, 1400)): b = rbox('sill', 24, sun_y[1]-sun_y[0]+600, z1-z0, 1.5, wh, 2, (XW, (sun_y[0]+sun_y[1])/2, (z0+z1)/2))
def hall_(F, sun_el, sun_k, fill, dusk, tab_k=lambda f: 1., creep=lambda f: (0, 0), air=lambda f: .16, line=None):
    """Builds everything. sun_el, sun_k, fill, dusk: functions of the frame: height of the sun, its strength 0..1, the light of the sky, how much of the evening still stands in the end window."""
    c_ = bpy.context.scene.cycles; c_.transparent_max_bounces = 32; c_.transmission_bounces = 14; FR = list(F); f0, f1 = FR[0], FR[-1]; w = world('#8FB0FF', '#8FB0FF', 1.); bg = w.node_tree.nodes['Background']; bake_value(w.node_tree, bg.inputs[1].path_from_id('default_value'), FR, [fill(f) for f in FR])
    s = sun('key', (0, 0, -1), 1., '#FFC583', .28); az = math.radians(52)
    def turn(f): e = math.radians(sun_el(f)); d = Vector((-math.cos(az)*math.cos(e), -math.sin(az)*math.cos(e), -math.sin(e))); return d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    if any(sun_k(f) > .002 for f in FR): bake(s, FR, [turn(f) for f in FR]); bake_value(s.data, 'energy', FR, [15.*sun_k(f) for f in FR])
    else: bpy.data.objects.remove(s)
    white = cotton('r-cloth', '#F4F1EA', '#E2DED6', 1.7, .85, 0.); ru = runner_mat(); ya, yb = -420., seat(NS)+10
    mesh_obj('top', [(-HW, ya, 0), (HW, ya, 0), (HW, yb, 0), (-HW, yb, 0)], [(0, 1, 2, 3)], white, False); ys = np.arange(ya, yb, 40.); xs = np.array([-21.5, -21.3, -20.6, 20.6, 21.3, 21.5]); zs = np.array([.02, .14, .17, .17, .14, .02]); grid_obj('runner', np.stack([np.broadcast_to(xs, (len(ys), 6)), np.broadcast_to(ys[:, None], (len(ys), 6)), np.broadcast_to(zs, (len(ys), 6))], -1), ru, False)
    for x in (-19.2, 19.2): ribbon('hem', [(x, ya), (x, yb)], .55, principled('r-thread', '#F4F1EA', rough=.7), .19)
    skirt(-HW, ya, 2600, white, 1); skirt(HW, ya, 2600, white, 2)
    # the room
    fl = principled('r-floor', '#0F3FC4', rough=.16, coat=.4, coat_rough=.06, spec=.5); mesh_obj('floor', [(-XW, -900, ZF), (XW, -900, ZF), (XW, YE, ZF), (-XW, YE, ZF)], [(0, 1, 2, 3)], fl, False); wl = paper('r-wall', '#1F5BEA', '#1A4FD8', rough=.85, scale=.06); mesh_obj('wall', [(-XW, -900, ZF), (-XW, YE, ZF), (-XW, YE, ZC), (-XW, -900, ZC)], [(3, 2, 1, 0)], wl, False); wh = principled('r-pier', '#F4F1EA', rough=.7); screens()
    rbox('base', 6, YE+900, 16, 1, wh, 2, (-XW+3, YE/2-450, ZF+8))
    ce = mesh_obj('ceiling', [(-XW, -900, ZC), (XW, -900, ZC), (XW, YE, ZC), (-XW, YE, ZC)], [(0, 1, 2, 3)], principled('r-ceil', '#2A60EE', rough=.8), False); ce.visible_shadow = False; wn = walnut('r-beam', axis=0, s=.25); bm = rbox('beam', 2*XW, 20, 34, 1.5, wn, 2); bm.location = (0, -300, ZC-17); bm.visible_shadow = False
    for i in range(24): o = inst(bm.data, (0, -20+296.*i, ZC-17), 'beam'); o.visible_shadow = False
    g = glow_screen('r-dusk', FR, None, 2*XW, 520, 172, 22, 3.6); g.location = (0, YE, 185); m = bpy.data.materials['r-dusk']; e = next(q for q in m.node_tree.nodes if q.type == 'EMISSION'); L_ = e.inputs[1].links[0]; a = L_.from_socket; m.node_tree.links.remove(L_); mu = m.node_tree.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; m.node_tree.links.new(a, mu.inputs[0]); m.node_tree.links.new(mu.outputs[0], e.inputs[1]); bake_value(m.node_tree, mu.inputs[1].path_from_id('default_value'), FR, [dusk(f) for f in FR])
    line and last_line('r-dusk', FR, line); [ambient(bpy.data.materials[n], '#1F5BEA', FR, air) for n in ('r-ceil', 'r-wall')]
    # what stands on the table
    G = {}
    o = turned_('glass', glass_prof(), clear('r-glass', 1.5, '#FBFDFF', .5), 40); G['glass'] = o.data; bpy.data.objects.remove(o); wp = [(r, z-1.05) for r, z in water_prof(9.85)]; o = turned_('water', wp, water_mat(FR, f1 > 255), 48); G['water'] = o.data; bpy.data.objects.remove(o)
    o = plate_obj(12.6, seg=72); G['plate'] = o.data; bpy.data.objects.remove(o); o = plate_obj(7.2, seg=64); G['small'] = o.data; bpy.data.objects.remove(o); G['date'] = []
    for i in range(3): o = date(3+i, 4.8, 1.2, False); G['date'].append(o.data); [bpy.data.objects.remove(c) for c in list(o.children)+[o]]
    if any(tab_k(f) > .002 for f in FR):
        S_, sh, d = table_sun(FR, tab_k, creep); G['thrown'] = thrown(light_map('ring', tuple(d)), '#2C66F2', 13./math.pi*math.sin(math.radians(TEL))*1.9, 64., FR, tab_k); G['suns'] = (S_, sh, s if any(sun_k(f) > .002 for f in FR) else None)
    G['lamp'] = lamp_meshes(FR); G['chair'] = chair_mesh(); return FR, G

def share_light(G):
    """At the end of build: the stars fall on the table, the low sun on the room."""
    if 'suns' not in G: return
    S_, sh, s = G['suns']; tab, room = bpy.data.collections.new('laid'), bpy.data.collections.new('room'); ON = ('top', 'runner', 'hem', 'skirt', 'glass', 'water', 'plate', 'small', 'date', 'lamp', 'chair')
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        n = o.name.split('.')[0]; (tab if n in ON or n == 'stars' else room).objects.link(o)
    link_light(S_, tab, tab)
    if s: link_light(s, room)
def shine(p, F, e, size=4., hex_='#FFC064', parent=None):
    l = bpy.data.lights.new('shine', 'POINT'); l.energy = 1.; l.color = lin(hex_); l.shadow_soft_size = size; o = bpy.data.objects.new('shine', l); link(o, parent); o.location = p; o.visible_glossy = o.visible_camera = o.visible_transmission = False; bake_value(l, 'energy', list(F), [e(f) for f in F]); return o
