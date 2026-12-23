"""Shared by the sets of "Right this way.": the paint of the path, skies with a sun in them, roads, clouds to fly through. 1 unit = 1 cm."""
from ten.kit import *
from kill_the_lights.plate import node_kit
PATH = '#1C55EE'
def boxes(B, mat, name='boxes', parent=None):
    """Many plain boxes (x0, x1, y0, y1, z0, z1) as one object."""
    V, F = [], []
    for x0, x1, y0, y1, z0, z1 in B: b = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F += [tuple(b+i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh_obj(name, V, F, mat, False, parent)
def quad(x0, x1, y0, y1, z, mat, name='quad', parent=None): return mesh_obj(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat, False, parent)
def fillet(P, R, n=6):
    """A polygon with round corners: R one radius or one per corner."""
    P = np.asarray(P, float); m = len(P); R = [R]*m if isinstance(R, (int, float)) else R; out = []
    for i in range(m):
        a, b, c = P[i-1], P[i], P[(i+1) % m]; u, v = (a-b)/np.linalg.norm(a-b), (c-b)/np.linalg.norm(c-b); h = math.acos(np.clip(u @ v, -1, 1))/2; d = R[i]/math.tan(h); q = b+(u+v)/np.linalg.norm(u+v)*R[i]/math.sin(h); s, e = b+u*d-q, b+v*d-q; a0 = math.atan2(s[1], s[0]); da = (math.atan2(e[1], e[0])-a0+math.pi) % (2*math.pi)-math.pi; out += [q+R[i]*np.array([math.cos(a0+da*k/n), math.sin(a0+da*k/n)]) for k in range(n+1)]
    return np.array(out)
def sky(stops, d, k=1., fill=.4, glow_='#FFE2B0', g=(3., 40.), amt=(.8, 6.), F=None, tint='#7FAEFF'):
    """What the lens sees behind everything: colours by height (sine of the angle above the horizon), and the sun's glow round the direction it comes from. As light in the shade it is plain: tint, fill."""
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; tc, sp, mr, r, o = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeValToRGB'), N('ShaderNodeOutputWorld'); mr.inputs[1].default_value, mr.inputs[2].default_value = -.5, 1.; K_(tc.outputs['Generated'], sp.inputs[0]); K_(sp.outputs[2], mr.inputs[0]); K_(mr.outputs[0], r.inputs[0]); e = r.color_ramp; e.interpolation = 'EASE'
    while len(e.elements) < len(stops): e.elements.new(.5)
    for q, (z, c) in zip(e.elements, stops): q.position = (z+.5)/1.5; q.color = (*lin(c), 1)
    dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = tuple(-Vector(d).normalized()); K_(tc.outputs['Generated'], dt.inputs[0]); c = r.outputs[0]
    for p, a in ((g[0], amt[0]), (g[1], amt[1])):
        cl = N('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0; K_(dt.outputs['Value'], cl.inputs[0]); pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = p*p; K_(cl.outputs[0], pw.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = a; K_(pw.outputs[0], mu.inputs[0]); mx = N('ShaderNodeMixRGB'); mx.blend_type = 'ADD'; mx.inputs[0].default_value = 1; sc = N('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[0].default_value = lin(glow_); K_(mu.outputs[0], sc.inputs['Scale']); K_(c, mx.inputs[1]); K_(sc.outputs[0], mx.inputs[2]); c = mx.outputs[0]
    b1, b2, mz, lp = N('ShaderNodeBackground'), N('ShaderNodeBackground'), N('ShaderNodeMixShader'), N('ShaderNodeLightPath'); K_(c, b1.inputs[0]); b1.inputs[1].default_value = k; b2.inputs[0].default_value = (*lin(tint), 1); b2.inputs[1].default_value = fill; K_(lp.outputs['Is Diffuse Ray'], mz.inputs[0]); K_(b1.outputs[0], mz.inputs[1]); K_(b2.outputs[0], mz.inputs[2]); K_(mz.outputs[0], o.inputs[0]); return w
def asphalt(name='y-asphalt', dark='#23262F', light='#4A4F5C', wet=0., rubber_=0., s=1.):
    """Rolled asphalt: stones, tar joints, stains; wet: how much of it is puddles; rubber_: black marks of tyres along y."""
    m, k = fresh(name, dark, rough=.8, spec=.4)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; st = noise(P, .55*s, 3, .7); big = noise(P, .0045*s, 4, .55); c = mix_(rng(M('ADD', M('MULTIPLY', st, .6), M('MULTIPLY', big, .4)), .38, .64, 0, 1, True), dark, light); r = rng(st, .3, .7, .62, .92)
    if rubber_: rb = M('MULTIPLY', rng(noise(mapping(P, (.030, .00022, .01)), 1., 4, .62), .50, .66, 0, 1, True), rubber_); c = mix_(rb, c, '#0C0D12'); r = M('SUBTRACT', r, M('MULTIPLY', rb, .22))
    if wet: w = rng(noise(mapping(P, (1, .30, 1)), .0042*s, 4, .5), .64-.22*wet, .70-.22*wet, 0, 1, True); c = mix_(M('MULTIPLY', w, .6), c, '#0A0D16'); r = M('ADD', M('MULTIPLY', r, M('SUBTRACT', 1., w)), M('MULTIPLY', w, .06)); h = M('MULTIPLY', st, M('SUBTRACT', 1., M('MULTIPLY', w, .96)))
    else: h = st
    K_(c, b.inputs['Base Color']); K_(r, b.inputs['Roughness']); K_(bump(h, .55, .5/s), b.inputs['Normal']); return m
def road_paint(name, hex_, under='#2A2D37', worn=.5, s=1., rough=.5, spec=.4, lit=0.):
    """Thick paint on asphalt: the stones come through where wheels have been."""
    m, k = fresh(name, hex_, rough=rough, spec=.4)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; st = noise(P, .55*s, 3, .7); big = noise(P, .02*s, 5, .6); w = rng(M('ADD', M('MULTIPLY', st, .65), M('MULTIPLY', big, .35)), .60-.10*worn, .66-.10*worn, 0, 1, True); K_(mix_(w, hex_, under), b.inputs['Base Color']); K_(bump(M('ADD', st, M('MULTIPLY', w, -.25)), .35, .4/s), b.inputs['Normal']); K_(rng(big, .3, .7, rough-.12, rough+.14), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = spec
    if lit: b.inputs['Emission Color'].default_value = (*lin(hex_), 1); b.inputs['Emission Strength'].default_value = lit
    return m
def fog_mat(name, seed, hex_='#F4F8FF', k=1., cover=.5, far=9000.):
    """A torn sheet of cloud: light, soft at its edge. uv 0..1."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); b = node_kit(m); M, rng, noise = b[2], b[3], b[4]; N, K_ = nt.nodes.new, nt.links.new; u = N('ShaderNodeTexCoord').outputs['UV']; mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed*3.7, seed*1.9, 0); K_(u, mp.inputs[0]); sp = N('ShaderNodeSeparateXYZ'); K_(u, sp.inputs[0]); dx, dy = M('SUBTRACT', sp.outputs[0], .5), M('SUBTRACT', sp.outputs[1], .5); r = M('SQRT', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, dy))); q = M('SUBTRACT', M('ADD', noise(mp.outputs[0], 2.6, 6, .58), cover-.5), M('MULTIPLY', M('POWER', r, 1.5), 2.1)); a = rng(q, .0, .42, 0, 1, True); cd = N('ShaderNodeCameraData').outputs['View Distance']; a = M('MULTIPLY', a, M('MULTIPLY', rng(cd, far*.45, far, 1, 0, True), rng(cd, 60, 420, 0, 1, True))); e, t, x, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin(hex_), 1); e.inputs[1].default_value = k; K_(a, x.inputs[0]); K_(t.outputs[0], x.inputs[1]); K_(e.outputs[0], x.inputs[2]); K_(x.outputs[0], o.inputs[0]); return m
def fog_card(loc, w, h, mat, rot=(math.pi/2, 0, 0)):
    bpy.context.scene.cycles.transparent_max_bounces = 32; o = mesh_obj('fog', [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], mat, False); uvs(o, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); o.location = loc; o.rotation_euler = rot; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def haze(d0, d1, hex_, k=1., top=.9, skip=()):
    """Air between the lens and far things: every surface goes over into the colour of the horizon, from d0 to d1 cm away."""
    for m in bpy.data.materials:
        nt = m.node_tree
        if nt is None or m.name.startswith(skip or ('fog', 'gobo')): continue
        o = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output), None)
        if o is None or not o.inputs['Surface'].links: continue
        a = o.inputs['Surface'].links[0].from_socket; N, K_ = nt.nodes.new, nt.links.new; cd, mr, e, x = N('ShaderNodeCameraData'), N('ShaderNodeMapRange'), N('ShaderNodeEmission'), N('ShaderNodeMixShader'); mr.interpolation_type = 'LINEAR'; mr.inputs[1].default_value = d0; mr.inputs[2].default_value = d1; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = top; e.inputs[0].default_value = (*lin(hex_), 1); e.inputs[1].default_value = k; K_(cd.outputs['View Distance'], mr.inputs[0]); K_(mr.outputs[0], x.inputs[0]); K_(a, x.inputs[1]); K_(e.outputs[0], x.inputs[2]); K_(x.outputs[0], o.inputs['Surface'])
def towers(spots, mats, seed=1, name='tower'):
    """White buildings with blue glass: (x, y, w, d, h). mats: wall, glass."""
    W_, G_ = [], []
    for i, (x, y, w, d, h) in enumerate(spots):
        W_.append((x-w/2, x+w/2, y-d/2, y+d/2, 0, h)); n = max(2, int(h/360.)); v = hash1(i, seed) > .5
        for j in range(n): z = 120+j*(h-160)/n; G_.append((x-w/2-6, x+w/2+6, y-d/2-6, y+d/2+6, z, z+(h-160)/n*(.62 if v else .45)))
    return boxes(W_, mats[0], name), boxes(G_, mats[1], name+'-glass')
