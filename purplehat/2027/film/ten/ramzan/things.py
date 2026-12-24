"""Things for "The first sip.": the date, the glass with water and the light it throws, the star lattice (jaali), plate, brass lamp, chair, cloth. 1 unit = 1 cm; z = 0 is the top of the table."""
from ten.kit import *
from ten.firstpaper.hands import cotton
_H = os.path.dirname(os.path.abspath(__file__)); SUNSET = '#FFC27A'
def noise3(P, s, seed=0, oct_=3, gain=.5):
    from mathutils import noise as N
    return np.array([N.fractal(Vector(p)*s+Vector((seed*7.3, seed*3.1, seed*5.7)), gain, 2., oct_) for p in P])
def grid_obj(name, P, mat, closed_v=True, parent=None):
    """A surface from points (nu, nv, 3), fast."""
    nu, nv = P.shape[:2]; i = np.arange(nu*nv).reshape(nu, nv); j = np.roll(i, -1, 1) if closed_v else i[:, 1:]; a = i if closed_v else i[:, :-1]; Q = np.stack([a[:-1], j[:-1], j[1:], a[1:]], -1).reshape(-1, 4).astype(np.int32); me = bpy.data.meshes.new(name); me.vertices.add(nu*nv); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); me.materials.append(mat); return link(bpy.data.objects.new(name, me), parent)

# ------------------------------------------------------------------ the date
def date_mat():
    m, k = fresh('r-date', '#4A1C0B', rough=.30, spec=.5, coat=.45, coat_rough=.16, sss=.55, sss_radius=(1., .30, .08))
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; b.inputs['Subsurface Scale'].default_value = .30; P = N('ShaderNodeTexCoord').outputs['Object']; g = N('ShaderNodeNewGeometry').outputs['Pointiness']; r = rng(g, .47, .535, 0, 1, True); n1 = noise(P, 1.3, 5, .6); c = mix_(r, '#3A1107', '#A04A1C'); c = mix_(M('MULTIPLY', rng(n1, .45, .7, 0, 1, True), .5), c, '#C06A28'); K_(c, b.inputs['Base Color']); K_(M('ADD', rng(noise(P, 5., 5, .65), .3, .7, .20, .42), M('MULTIPLY', r, .05)), b.inputs['Roughness']); K_(bump(noise(P, 34., 4, .6), .16, .012), b.inputs['Normal']); return m
def date(seed=1, L_=4.3, R=1.08, fine=True):
    """A soft date lying along x: a plump body, long folds that split and join, a little star of a cap at one end. Returns a mesh object, resting on z = 0."""
    nu, nv = (420, 480) if fine else (90, 100); u = np.linspace(0, 1, nu)[:, None]; th = np.linspace(0, 2*math.pi, nv, endpoint=False)[None]; g = np.random.default_rng(seed); x = (u-.5)*2; r = R*np.clip(1-np.abs(x)**2.7, 0, 1)**.52*(1+.10*x); C, S_ = np.cos(th), np.sin(th)
    ph = g.uniform(0, 6.28, 8); w1 = .55*np.sin(x*3.1+ph[0]+2*th)+.35*np.sin(x*6.3+ph[1]-th)+.2*np.sin(x*11+ph[2]+3*th); w2 = .8*np.sin(x*4.7+ph[3]-2*th)+.5*np.sin(x*9.1+ph[4]+th)+.25*np.sin(x*17+3*th+ph[5]); rid = lambda a, p: 1-np.abs(np.sin(a))**p
    amp = .55+.45*np.sin(x*2.3+ph[6]+th)*np.sin(th*2+ph[7]); h = -.135*rid(5*th/1.+w1*1.5, .55)*np.clip(amp, .15, 1)-.062*rid(9*th/1.+w2*1.7, .6)*np.clip(1.1-amp, .1, 1)-.022*rid(17*th+w1*5+w2*3, .7); big = .07*np.sin(2*th+ph[2])*np.sin(x*2.+ph[1])+.05*np.sin(x*4+ph[5]+th)
    q = np.clip(r/R*1.6, 0, 1); rr = np.maximum(r+(h+big*.8)*q, .002); bend = .16*(1-x**2); P = np.stack([np.broadcast_to(x*L_/2, rr.shape), rr*C+bend, rr*S_*.92], -1); z = P[..., 2]; fl = -R*.80; P[..., 2] = np.where(z < fl, fl+(z-fl)*.15, z); P[..., 2] -= P[..., 2].min(); o = grid_obj('date', P, date_mat())
    cap = principled('r-cap', '#8A5A2C', rough=.8, bump=(9., .5, .03)); Q = []
    for k in range(5): a = 2*math.pi*k/5+.3; Q.append(ball_part((-L_/2+.05, .30*math.cos(a), R*.84+.30*math.sin(a)), .22, (.35, .9, .9)))
    Q.append(tube_part((-L_/2-.10, 0, R*.84), (-L_/2+.1, 0, R*.84), .10, 14)); merged('cap', [(v, f, 0) for v, f in Q], [cap], True, o); return o
# ------------------------------------------------------------------ the glass, and the light in it
GH, GR0, GR1, WL = 10.6, 3.25, 3.85, 9.0                                                    # height, radius at foot and rim, how high the water stands
g_out = lambda z: GR0+(GR1-GR0)*z/GH
def glass_prof(): w = .17; return [(0, .02), (GR0-.45, .02), (GR0-.14, .10), (GR0, .34)]+[(g_out(z), z) for z in np.linspace(.8, GH-.14, 9)]+[(GR1-.02, GH-.04), (GR1-.085, GH), (GR1-.15, GH-.04)]+[(g_out(z)-w, z) for z in np.linspace(GH-.16, 1.9, 9)]+[(GR0-.42, 1.35), (GR0-.95, 1.12), (0, 1.05)]
def water_prof(lv=WL, over=.02): w = .17-over; return [(0, 1.05-over), (GR0-.95, 1.12-over), (GR0-.42+over, 1.35-over)]+[(g_out(z)-w, z) for z in np.linspace(1.9, lv+.10, 8)]+[(g_out(lv)-w-.05, lv+.045), (g_out(lv)-w-.13, lv+.012), (g_out(lv)-w-.26, lv), (g_out(lv)*.5, lv), (0, lv)]
def clear(name, ior, tint='#FFFFFF', shade=.0, rough=0., rings=None):
    """Clear stuff. shade: how much sun a shadow ray gets through (the rest comes back as the traced light)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; g = N('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = ior; g.inputs['Color'].default_value = (*lin(tint), 1); g.inputs['Roughness'].default_value = rough; o = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (shade, shade, shade*1.02, 1); lp = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader'); mxx = N('ShaderNodeMath'); mxx.operation = 'MAXIMUM'; K_(lp.outputs['Is Shadow Ray'], mxx.inputs[0]); K_(lp.outputs['Is Diffuse Ray'], mxx.inputs[1]); K_(mxx.outputs[0], mx.inputs[0]); K_(g.outputs[0], mx.inputs[1]); K_(t.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); m['bsdf'] = g.name; return m
def thin(name='r-thin', shade=.9):
    """A glass wall seen from far: see-through, with the mirror of its two faces on it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; f = N('ShaderNodeFresnel'); f.inputs[0].default_value = 1.5; k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 1.6; k.use_clamp = True; K_(f.outputs[0], k.inputs[0]); lp = N('ShaderNodeLightPath'); z = N('ShaderNodeMath'); z.operation = 'SUBTRACT'; z.inputs[0].default_value = 1.; K_(lp.outputs['Is Shadow Ray'], z.inputs[1]); q = N('ShaderNodeMath'); q.operation = 'MULTIPLY'; K_(k.outputs[0], q.inputs[0]); K_(z.outputs[0], q.inputs[1]); t, gl, mx, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfAnisotropic'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (.965*shade/.9, .975*shade/.9, .985*shade/.9, 1); gl.inputs['Roughness'].default_value = .02; K_(q.outputs[0], mx.inputs[0]); K_(t.outputs[0], mx.inputs[1]); K_(gl.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); return m
def trace_light(d, n=9_000_000, size=64., res=1024, seed=5, lv=WL):
    """Where the sun goes that falls through a full glass: rays through the body, bent on entering and leaving, counted on the cloth. d: direction of the sun. Returns a picture (res, res, 3), 1 = as much light as the open sun gives; the glass stands in the middle."""
    g = np.random.default_rng(seed); d = np.array(d, float); d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u); v = np.cross(u, d); W_ = 14.; out = np.zeros((res, res, 3), np.float64); k = (GR1-GR0)/GH; area_ = W_*W_/n; px = (size/res)**2; cosz = -d[2]
    def frustum(O, D):
        A = D[:, 0]**2+D[:, 1]**2-(k*D[:, 2])**2; r = GR0+k*O[:, 2]; B = O[:, 0]*D[:, 0]+O[:, 1]*D[:, 1]-k*r*D[:, 2]; C = O[:, 0]**2+O[:, 1]**2-r*r; q = np.maximum(B*B-A*C, 0); q = np.sqrt(q); return (-B-q)/A, (-B+q)/A, B*B-A*C > 0
    def nrm(P):
        r = GR0+k*P[:, 2]; a = np.arctan2(P[:, 1], P[:, 0]); w = .022*np.sin(5*a+P[:, 2]*.6)+.020*np.sin(9*a-P[:, 2]*1.1+1)+.016*np.sin(17*a+2*P[:, 2])+.012*np.sin(26*a-1.3*P[:, 2]+2); wz = .026*np.sin(P[:, 2]*1.4+3*a)+.020*np.sin(P[:, 2]*3.1-4*a); N_ = np.stack([np.cos(a+w), np.sin(a+w), -k+wz], 1); return N_/np.linalg.norm(N_, axis=1)[:, None]
    def refr(D, N_, e):
        c = -(D*N_).sum(1); s = 1-e*e*(1-c*c); ok = s > 0; T = e*D+(e*c-np.sqrt(np.maximum(s, 0)))[:, None]*N_; r0 = ((1-e)/(1+e))**2; F_ = r0+(1-r0)*(1-np.minimum(np.abs(c), np.sqrt(np.maximum(s, 0)) if e > 1 else np.abs(c)))**5; return T, ok, F_, D+2*c[:, None]*N_
    for ch, ior in enumerate((1.345, 1.357, 1.372)):
        s = g.uniform(-W_/2, W_/2, (n//3, 2)); O = np.array([0, 0, lv/2])+s[:, :1]*u+s[:, 1:]*v-d*60; D = np.tile(d, (len(O), 1)); w = np.full(len(O), area_*3); t0, _, hit = frustum(O, D); P = O+D*t0[:, None]; side = hit & (P[:, 2] > 0) & (P[:, 2] < lv); tt = (lv-O[:, 2])/D[:, 2]; Pt = O+D*tt[:, None]; top = ~side & (np.hypot(Pt[:, 0], Pt[:, 1]) < GR0+k*lv)
        P = np.where(top[:, None], Pt, P); ok = side | top; P, D, w, top = P[ok], D[ok], w[ok], top[ok]; N_ = np.where(top[:, None], [0, 0, 1.], nrm(P)); D, _, F_, _ = refr(D, N_, 1/ior); w = w*(1-F_)
        for b in range(4):
            O = P+D*1e-5; _, t1, _ = frustum(O, D); tz = np.where(D[:, 2] < 0, -O[:, 2]/D[:, 2], (lv-O[:, 2])/np.maximum(D[:, 2], 1e-9)); t = np.minimum(np.where(t1 > 0, t1, 1e9), tz); P = O+D*t[:, None]; flat = tz <= t+1e-9; dn = flat & (D[:, 2] < 0); N_ = np.where(flat[:, None], np.where(dn[:, None], [0, 0, 1.], [0, 0, -1.]), -nrm(P)); T, ok, F_, Rf = refr(D, N_, ior); F_ = np.where(ok, F_, 1.)
            E = P+T*np.where(T[:, 2] < 0, -P[:, 2]/np.minimum(T[:, 2], -1e-9), 0)[:, None]; go = ok & (T[:, 2] < -1e-3); X, Y = (E[go, 0]/size+.5)*res, (E[go, 1]/size+.5)*res; h, _, _ = np.histogram2d(Y, X, bins=res, range=((0, res), (0, res)), weights=(w*(1-F_))[go]); out[..., ch] += h; D, w = Rf, w*F_
    import cv2
    return (cv2.GaussianBlur(out/px/cosz, (0, 0), .9)).astype(np.float32)
def light_map(name, d, **k):
    """The traced light as an image; worked out once per machine."""
    import hashlib; key = hashlib.md5(repr((np.round(d, 4).tolist(), GH, GR0, GR1, WL, sorted(k.items()), 'v2')).encode()).hexdigest()[:10]; p = '/opt/phe/work/caustic_%s.npy' % key
    if not os.path.exists(p): a = trace_light(d, **k); t = '%s.%d.npy' % (p, os.getpid()); np.save(t, a); os.replace(t, p)
    a = np.load(p); h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True, is_data=True); q = np.ones((h, w, 4), np.float32); q[..., :3] = a; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); return im
def thrown(im, hex_, k, size=64., F=None, fn=None, name='r-thrown', mul=(1, 1, 1)):
    """A sheet of added light on the cloth under a glass. hex_: colour of the cloth there; k: strength (sun power / pi)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; t = N('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.; mx.inputs[7].default_value = (*[a*b*c for a, b, c in zip(lin(hex_), lin(SUNSET), mul)], 1); K_(t.outputs[0], mx.inputs[6]); e = N('ShaderNodeEmission'); K_(mx.outputs[2], e.inputs[0]); e.inputs[1].default_value = k; tr, ad, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); K_(tr.outputs[0], ad.inputs[0]); K_(e.outputs[0], ad.inputs[1]); K_(ad.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    if F is not None: bake_value(nt, e.inputs[1].path_from_id('default_value'), F, [k*fn(f) for f in F])
    s = size/2; me = bpy.data.meshes.new('thrown'); me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m); return me
def quiet(o):
    o.visible_shadow = o.visible_diffuse = False; return o
# ------------------------------------------------------------------ the star lattice
def inset(P, d):
    """A closed polygon (counter-clockwise) drawn in by d, corners mitred."""
    P = np.asarray(P, float); e = np.roll(P, -1, 0)-P; e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); n0 = np.roll(n, 1, 0); m = n+n0; m /= np.linalg.norm(m, axis=1)[:, None]; return P+m*(d/np.maximum((m*n).sum(1), .35))[:, None]
def star_holes(nx, ny, p, strap):
    """Eight-pointed stars and the crosses between them, centred on 0."""
    R = p/2; r = R*math.cos(math.pi/4)/math.cos(math.pi/8); S8 = np.array([((R if i % 2 == 0 else r)*math.cos(math.pi*i/8), (R if i % 2 == 0 else r)*math.sin(math.pi*i/8)) for i in range(16)]); st = inset(S8, strap/2); X = []
    for q in range(4): c = np.array([(0, 0), (p, 0), (p, p), (0, p)][q], float); a0 = [0, 4, 8, 12][q]; X += [c+S8[(a0+4-i) % 16] for i in range(4)] if False else [c+S8[(a0+i) % 16] for i in (4, 3, 2, 1)]
    X = np.array(X)-p/2; A = (X[:, 0]*np.roll(X[:, 1], -1)-np.roll(X[:, 0], -1)*X[:, 1]).sum(); X = X if A > 0 else X[::-1]; cr = inset(X, strap/2); H = []
    for i in range(nx):
        for j in range(ny):
            c = np.array(((i-(nx-1)/2)*p, (j-(ny-1)/2)*p)); H.append((st+c)[::-1])
            if i < nx-1 and j < ny-1: H.append((cr+c+p/2)[::-1])
    return H
def jaali(s, at_, dist, p, strap, n=(14, 14), rim=300., turn=0., shift=(0, 0)):
    """The lattice between the sun and the set, only as a shadow. Its light falls round at_. Returns the object; move it with creep()."""
    d = Vector(s['dir']); c = Vector(at_)-d*dist; q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); H = star_holes(*n, p, strap); w, h = n[0]*p/2, n[1]*p/2; o = cut_sheet('jaali', [(-w-rim, -h-rim), (w+rim, -h-rim), (w+rim, h+rim), (-w-rim, h+rim)], H, .05, [principled('gobo', '#000000')]*2); M = Matrix.Translation(c) @ q @ Matrix.Translation((*shift, 0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(-math.pi/2, 4, 'X'); o.matrix_world = M; shade_only(o); o['M'] = [x for r in M for x in r]; return o, M, q
# ------------------------------------------------------------------ plate, cloth
def china(): return principled('r-china', '#F5F3EE', rough=.16, coat=.6, coat_rough=.05, spec=.5)
def plate_obj(R=6.2, name='plate', seg=160, mat=None):
    h = R*.16; return turned_(name, [(0, .32), (R*.55, .32), (R*.66, .40), (R*.80, h*.62), (R*.97, h), (R, h+.03), (R*1.006, h-.05), (R*.985, h-.16), (R*.82, h*.42), (R*.64, .08), (R*.60, 0), (R*.52, 0), (R*.50, .10), (0, .10)], mat or china(), seg)
def runner_mat(): return cotton('r-runner', '#1B52FF', '#1240E4', 1.7, .74, 0., '#7FA6FF')
def cast(m, im, at_, d, k, size=64.):
    """Let the traced light of a glass at at_ fall on this material, whatever its shape: every point is followed back along the sun d to the cloth."""
    nt = m.node_tree; N, K_ = nt.nodes.new, nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); g = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); K_(g.outputs['Position'], sp.inputs[0])
    def M(o, a, c=0., e=0.):
        q = N('ShaderNodeMath'); q.operation = o
        for i, v in enumerate((a, c, e)): (setattr(q.inputs[i], 'default_value', v) if isinstance(v, (int, float)) else K_(v, q.inputs[i]))
        return q.outputs[0]
    x, y, z = sp.outputs; cb = N('ShaderNodeCombineXYZ')
    for i, (c, a) in enumerate(((x, at_[0]), (y, at_[1]))): K_(M('MULTIPLY_ADD', M('SUBTRACT', M('SUBTRACT', c, M('MULTIPLY', z, d[i]/d[2])), float(a)), 1/size, .5), cb.inputs[i])
    t = N('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'; K_(cb.outputs[0], t.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.; K_(t.outputs[0], mx.inputs[6]); I = b.inputs['Base Color']
    if I.links: K_(I.links[0].from_socket, mx.inputs[7])
    else: mx.inputs[7].default_value = I.default_value[:]
    m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1.; m2.inputs[7].default_value = (*lin(SUNSET), 1); K_(mx.outputs[2], m2.inputs[6]); K_(m2.outputs[2], b.inputs['Emission Color']); K_(M('MULTIPLY', M('GREATER_THAN', M('MULTIPLY_ADD', 1., 0., 1.), .5), k), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'; return m
def glow_screen(name, F, fn, w=260., h=150., p=17., strap=2.6, hot=3.6, cx=.5):
    """The lattice window with the evening sky behind it, seen from inside: a dark screen, gold in the holes, hottest where the sun stands."""
    m = emission(name, '#FFC27A', 1.); nt = m.node_tree; e = next(q for q in nt.nodes if q.type == 'EMISSION'); N, K_ = nt.nodes.new, nt.links.new; g = N('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; mp = N('ShaderNodeMapping'); K_(N('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector']); mp.inputs['Scale'].default_value = (1/(w*.6), 0, 1/(h*1.0)); mp.inputs['Location'].default_value = (-(cx-.5)*w/(w*.6), 0, .25); K_(mp.outputs[0], g.inputs[0]); r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*lin('#4F86FF'), 1); r.color_ramp.elements[1].color = (*lin('#FFD894'), 1); q = r.color_ramp.elements.new(.45); q.color = (*lin('#FF9E3D'), 1); K_(g.outputs[0], r.inputs[0]); K_(r.outputs[0], e.inputs[0]); p2 = N('ShaderNodeMath'); p2.operation = 'MULTIPLY_ADD'; p2.inputs[1].default_value = hot; p2.inputs[2].default_value = 1.2; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; K_(g.outputs[0], pw.inputs[0]); K_(pw.outputs[0], p2.inputs[0]); K_(p2.outputs[0], e.inputs[1]); m.cycles.emission_sampling = 'NONE'
    s = mesh_obj('sky', [(-w/2, 3, -h/2), (w/2, 3, -h/2), (w/2, 3, h/2), (-w/2, 3, h/2)], [(0, 1, 2, 3)], m, False); s.visible_shadow = s.visible_diffuse = False
    H = star_holes(int(w/p), int(h/p), p, strap); o = cut_sheet('screen', [(-w/2-40, -h/2-30), (w/2+40, -h/2-30), (w/2+40, h/2+60), (-w/2-40, h/2+60)], H, 2.2, [principled('r-screen', '#1C55EE', rough=.5)]*2); o.visible_shadow = False; s.parent = o; return o
