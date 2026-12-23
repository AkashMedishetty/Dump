"""What is put into the pattern: a brass lamp that is lit, marigolds, durva grass, a leaf with steamed modaks. And what waits by the door: a case, a carpet, a lamp for the stage under its cloth."""
from ten.ganesh.things import *
from ten.ugadi.things import marigold, leaf_mat, inst_of, link_mesh

from remember.things import turned
def old_brass(name='g-brass'):
    """Brass that has been rubbed with tamarind for years: bright on the edges, warm and brown in the grooves."""
    m, k = fresh(name, '#EDB650', rough=.20, metal=1.)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = noise(P, .8, 6, .68); r = noise(mapping(P, (1., 1., 34.)), .9, 4, .7); g = N('ShaderNodeNewGeometry').outputs['Pointiness']; K_(mix_(rng(a, .42, .74, 0, .7, True), '#F2BC58', '#A8702A'), b.inputs['Base Color']); K_(rng(M('ADD', M('MULTIPLY', a, .6), M('MULTIPLY', r, .4)), .32, .68, .13, .40), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', r, .5), M('MULTIPLY', noise(P, 5., 4, .7), .5)), .22, .02), b.inputs['Normal']); return m
def tagetes(R=2.2, seed=5):
    """A marigold head as it lies on the floor: a full dome of short ruffled petals that overlap like tiles, the lowest hanging over the rim, tight in the middle."""
    g = np.random.default_rng(seed); parts, T_, k = [], [], 0; nu, nv = 5, 7; Q0 = grid_faces(nu, nv); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
    for ring, (th, n, l) in enumerate(((112, 22, .55), (99, 24, .55), (86, 23, .52), (73, 22, .50), (60, 19, .46), (47, 16, .42), (34, 12, .36), (22, 10, .34), (12, 8, .34), (3, 6, .30))):
        for i in range(n):
            a = 2*math.pi*(i+g.uniform(-.3, .3))/n+ring*.41; t = math.radians(th+g.normal(0, 6)); L_ = R*l*g.uniform(.9, 1.15); w = R*.17*g.uniform(.9, 1.25); lift = .50+.25*g.random()            # from the dome outwards and down over the ring below
            ang = t+.10*u; rr = R*(.66+lift*.42*u*l/.5); x = rr*np.sin(ang+.42*u*l); z = .86*rr*np.cos(ang+.42*u*l); y = v*w*(.55+.75*u)*(1-.10*np.abs(np.sin(v*4+i))*(u > .9)); ruf = .10*R*np.sin(v*6.5+i*1.9)*u**2; x = x+ruf*np.sin(t); z = z+ruf*np.cos(t); X = np.stack([x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a), z+R*.52], -1); parts.append((X.reshape(-1, 3), Q0+k)); T_.append((u*.75+.25*g.random()).ravel()); k += nu*nv
    m, kt = fresh('g-tagetes', '#FF9A12', rough=.6, spec=.2)
    if kt:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = kt; c = mix_(attr('tip'), '#F26E06', '#FFC02A'); K_(c, b.inputs['Base Color']); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = .38; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], out_of(m).inputs['Surface'])
    me = link_mesh(np.vstack([p for p, _ in parts]), np.vstack([q for _, q in parts]), m); a = me.attributes.new('tip', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.concatenate(T_).astype(np.float32)); return me
def lamp(F, lit, parent=None):
    """An oil lamp on a foot, 14 cm high, five wicks. lit(f): 0..1. Returns its root."""
    root = empty('lamp', (0, 0, 0), parent); br = old_brass(); pr = [(0, 0), (4.4, 0), (4.5, .35), (4.1, .7), (3.2, .95), (2.9, 1.5), (1.5, 2.1), (.95, 2.9), (.85, 3.6), (1.35, 4.1), (1.45, 4.6), (.9, 5.1), (.72, 6.4), (.8, 7.3), (1.5, 7.8), (1.55, 8.2), (1.0, 8.7), (1.3, 9.2), (3.2, 9.8), (4.7, 10.9), (5.0, 11.7), (4.85, 11.85), (4.5, 11.5), (3.2, 10.7), (0, 10.4)]; turned('lampbody', pr, br, 128, 2, parent=root)
    for i in range(5): a = 2*math.pi*(i+.5)/5-math.pi/2+math.pi/5; q = ball('lip', .62, br, (4.95*math.cos(a), 4.95*math.sin(a), 11.55), 24, root); q.scale = (1.3, 1.3, .55)
    turned('oil', [(0, 11.0), (4.0, 11.02), (4.12, 11.06)], principled('g-oil', '#C98A1E', rough=.04, spec=.6, coat=1., coat_rough=.02), 64, 1, parent=root)
    wk = principled('g-wick', '#F3E9D2', rough=.9); ch = principled('g-char', '#2A1A12', rough=.9); m = bpy.data.materials.new('g-flame'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; tc, sp, mr = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); K_(tc.outputs['Object'], sp.inputs[0]); q = N('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = 2.6; K_(sp.outputs[2], q.inputs[0]); K_(q.outputs[0], mr.inputs[0]); r = mr.color_ramp; r.elements[0].color = (.10, .20, 1., 1); r.elements[1].position = 1.; r.elements[1].color = (1., .30, .04, 1); e1 = r.elements.new(.16); e1.color = (1., .55, .14, 1); e2 = r.elements.new(.5); e2.color = (1., .80, .38, 1); em = N('ShaderNodeEmission'); em.inputs[1].default_value = 7.; K_(mr.outputs[0], em.inputs[0]); K_(em.outputs[0], N('ShaderNodeOutputMaterial').inputs[0])
    for i in range(5):
        a = 2*math.pi*(i+.5)/5-math.pi/2+math.pi/5; x, y = 5.0*math.cos(a), 5.0*math.sin(a); tube('wick', [(x*.55, y*.55, 11.15), (x*.85, y*.85, 11.55), (x*1.04, y*1.04, 12.0)], .16, wk, 10, 3, root); tube('char', [(x*1.03, y*1.03, 11.95), (x*1.06, y*1.06, 12.15)], .13, ch, 10, 3, root)
        fl = lathe('flame', [(0, 0), (.24, .12), (.42, .5), (.46, .85), (.36, 1.35), (.18, 1.95), (.05, 2.4), (0, 2.6)], m, 28, root); fl.visible_shadow = False; j = lambda f, k: .5*math.sin(f*.83+i*2.1+k)+.3*math.sin(f*1.71+i+k*2)
        bake(fl, F, [Matrix.Translation((x*1.05, y*1.05, 12.05)) @ Matrix.Rotation(.10*j(f, 1), 4, 'X') @ Matrix.Rotation(.10*j(f, 4), 4, 'Y') @ Matrix.Diagonal((max(1e-3, back(clamp(lit(f)*1.4-i*.08), 1.5)),)*2+(max(1e-3, back(clamp(lit(f)*1.4-i*.08), 1.5)*(1+.12*j(f, 7))), 1)) for f in F], [lit(f)*1.4-i*.08 > .01 for f in F])
    l = bpy.data.lights.new('glow', 'POINT'); l.color = lin('#FFA63C'); l.shadow_soft_size = 2.; o = link(bpy.data.objects.new('glow', l), root); o.location = (0, 0, 14.6); bake_value(l, 'energy', F, [380.*clamp(lit(f))*(1+.08*math.sin(f*.9)+.05*math.sin(f*1.7)) for f in F]); return root
def modak(seed=0, R=2.1, H=3.1):
    """Steamed rice dumpling: a drop with pinched pleats that meet in a point."""
    g = np.random.default_rng(seed); n, m = 40, 210; u = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, 2*math.pi, m, endpoint=False)[None]; pl = 14; r = R*np.where(u < .42, np.sqrt(np.clip(1-((.42-u)/.42)**2*.62, 0, 1)), np.cos((u-.42)/.58*math.pi/2)**1.12); r = r*np.clip(u/.03, 0, 1)**.4; k = np.clip((u-.12)/.3, 0, 1)*np.clip((1-u)/.05, 0, 1); tw = a+.55*u**2; ridge = np.abs(np.cos(tw*pl/2+.15*np.sin(3*a+seed)))**3; r = r*(1+.10*k*(ridge-.35)); z = H*(u**1.02)+.45*np.clip((u-.86)/.14, 0, 1)**1.5+.02*g.normal(0, 1, (n, m))*0; X = np.stack([r*np.cos(a)*(1+.02*np.sin(a*2+seed)), r*np.sin(a), np.broadcast_to(z, r.shape)], -1); return X.reshape(-1, 3), grid_faces(n, m, True)[:, ::-1]
def dough():
    m, k = fresh('g-dough', '#FBF7EE', rough=.42, spec=.45, coat=.35, coat_rough=.22, sss=.55, sss_radius=(1., .75, .5))
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; b.inputs['Subsurface Scale'].default_value = .30; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(M('ADD', M('MULTIPLY', noise(P, 9., 4, .7), .5), M('MULTIPLY', noise(P, 2., 4, .6), .8)), .16, .05), b.inputs['Normal']); return m
def plate(R=7.6):
    """A round plate of dried-green leaves, its rim turned up a little and waved."""
    nr, na = 16, 120; r = np.linspace(.02, 1, nr)[:, None]; a = np.linspace(0, 2*math.pi, na, endpoint=False)[None]; w = 1+.035*np.sin(5*a+1)+.02*np.sin(11*a); X = R*r*w*np.cos(a); Y = R*r*w*np.sin(a); Z = .16+1.0*np.clip((r-.70)/.30, 0, 1)**1.8*(1+.25*np.sin(7*a+.5)); V = np.stack([X, Y, Z*np.ones_like(X)], -1).reshape(-1, 3)
    m, k = fresh('g-leafplate', '#3F8A34', rough=.36, spec=.5, coat=.3, coat_rough=.2)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; s = N('ShaderNodeSeparateXYZ'); K_(P, s.inputs[0]); x, y = s.outputs[0], s.outputs[1]; an = M('ARCTAN2', y, x); se = M('ABSOLUTE', M('SINE', M('MULTIPLY', an, 3.5))); rr = M('SQRT', M('ADD', M('MULTIPLY', x, x), M('MULTIPLY', y, y))); rib = rng(se, 0., .10, 1, 0, True); vn = M('POWER', M('ABSOLUTE', M('SINE', M('ADD', M('MULTIPLY', rr, 3.4), M('MULTIPLY', se, 2.6)))), 12.); q = M('MAXIMUM', rib, M('MULTIPLY', vn, .5)); K_(mix_(q, mix_(rng(noise(P, .6, 5, .6), .35, .7, 0, 1), '#256B2A', '#4F9A3A'), '#9CC861'), b.inputs['Base Color']); K_(bump(q, .4, .04), b.inputs['Normal'])
    o = fast('plate', V, grid_faces(nr, na, True), m); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .07; return o
def durva(n=21, L=10.5, seed=3):
    """A bunch of durva: thin blades in threes, bound with a red-gold thread."""
    g = np.random.default_rng(seed); V, Q, b = [], [], 0
    for i in range(n):
        c = (i//3-(n//3-1)/2)*.115; s = np.linspace(0, 1, 16); a = c+(i % 3-1)*.10*s*2.2+g.normal(0, .02); l = L*g.uniform(.82, 1.08); x = np.cumsum(np.sin(a+.25*np.sin(2*s+i)*s))*l/15; y = s*l; z = .20+.05*(i % 5)+1.1*np.sin(s*2.6)*g.uniform(.3, 1.)*s; w = .15*np.sin(math.pi*np.clip(s*.86+.14, 0, 1))**.7+.02
        for sd, dz in ((-1, .05), (0, 0), (1, .05)): V.append(np.stack([x+sd*w, y, z+dz], -1))
        q = np.arange(16)[:-1]; Q += [np.stack([b+k_*16+q, b+k_*16+q+1, b+(k_+1)*16+q+1, b+(k_+1)*16+q], -1) for k_ in (0, 1)]; b += 48
    root = empty('durva'); fast('blades', np.vstack(V), np.vstack(Q), leaf_mat('g-durva', '#3E9A2F', '#9ED24A', '#2C7A26'), True, root); tube('thread', [(.55*math.cos(t), 2.2+.12*t/6.28, .32+.34*math.sin(t)) for t in np.linspace(0, 18.8, 70)], .055, principled('g-thread', '#D9902A', rough=.7), 8, 2, root); return root
def steam(F, T, at_, w=9., h=15., k=.36, face=0.):
    """Steam over warm food: three veils of slow noise that climb, thin out and curl. face: turn round the upright, in radians."""
    out = []
    for i in range(3):
        m = bpy.data.materials.new('steam%d' % i); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); uv = N('ShaderNodeUVMap').outputs[0]; s = N('ShaderNodeSeparateXYZ'); K_(uv, s.inputs[0]); u, v = s.outputs[0], s.outputs[1]; t = N('ShaderNodeValue'); bake_value(nt, t.outputs[0].path_from_id('default_value'), F, [T(f)/24. for f in F]); sway = M('MULTIPLY', M('SINE', M('ADD', M('MULTIPLY', v, 5.5), M('ADD', M('MULTIPLY', t.outputs[0], -2.2), i*2.1))), M('MULTIPLY', v, .16)); x = M('ADD', M('SUBTRACT', u, .5), sway); cv = N('ShaderNodeCombineXYZ'); K_(M('MULTIPLY', x, 2.6), cv.inputs[0]); K_(M('SUBTRACT', M('MULTIPLY', v, 1.7), M('MULTIPLY', t.outputs[0], .55)), cv.inputs[1]); cv.inputs[2].default_value = i*7.; n = noise(cv.outputs[0], 2.1, 5, .58, 1.6); body = M('MULTIPLY', rng(M('ABSOLUTE', x), .06, .34, 1, 0, True), M('MULTIPLY', rng(v, 0., .14, 0, 1, True), rng(v, .35, 1., 1, 0, True))); a = M('MULTIPLY', M('MULTIPLY', rng(n, .44, .74, 0, 1, True), body), k); e, tr, mx = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); e.inputs[0].default_value = (*lin('#FFF6E6'), 1); e.inputs[1].default_value = 1.; K_(a, mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], N('ShaderNodeOutputMaterial').inputs[0])
        o = mesh_obj('veil', [(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], [(0, 1, 2, 3)], m, False); uvs(o, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); o.location = (at_[0]+(i-1)*2.4, at_[1]+(i-1)*1.2, at_[2]); o.rotation_euler = (0, 0, face); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; out.append(o)
    return out
def waiting():
    """By the door, not yet needed: a flight case, a rolled carpet, a stage lamp."""
    from ten.allset.things import Case, Heads, pose_lamp
    c = Case(74., 52., 58., False); c.root.matrix_world = Matrix.Translation((-112., 112., 0)) @ Matrix.Rotation(math.radians(96), 4, 'Z'); c.lid.location = (0, c.d/2, c.h)
    r = empty('roll', (-80., 26., 10.6)); a = np.linspace(0, 2*math.pi*7.5, 520); q = 3.2+7.2*a/a[-1]; cp = coat('g-carpet', '#1C50E4', .95, .3, spec=.05, scale=2.); n = len(a); V = [(x, q[i]*math.cos(a[i]), q[i]*math.sin(a[i])) for x in (-44, 44) for i in range(n)]; o = mesh_obj('carpet', V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], cp, True, r); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .62; r.rotation_euler = (0, 0, math.radians(84)); [tube('strap', [(x, 10.75*math.cos(t), 10.75*math.sin(t)) for t in np.linspace(0, 6.4, 60)], .5, principled('g-strap', '#F4F5F9', rough=.6), 10, 2, r) for x in (-22, 22)]
    H = Heads(13.); l = H.add(); k = l.root.scale[0]; l.root.matrix_world = Matrix.Translation((-86., 88., 0)) @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Rotation(.6, 4, 'Z') @ Matrix.Scale(k, 4); pose_lamp(l, [0], lambda f: .7, lambda f: .9); return c, r, l
