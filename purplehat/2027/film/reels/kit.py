"""What the reels share: words on the floor that are always square to the lens, the mark as a flat print, name badges, and small helpers."""
from remember.world import *
SAFE = dict(x=90/1080)                                                                      # left edge of every line; nothing readable in the top 220 or the bottom 420 pixels
def eye(k):
    """Axes and focal length (in pixels of 1080 x 1920) of a camera pose dict(loc, at, lens)."""
    l, a = Vector(k['loc']), Vector(k['at']); q = facing(a-l, k['up']) if 'up' in k else (a-l).to_track_quat('-Z', 'Y'); m = q.to_matrix(); return np.array(l), np.array(m), k['lens']/36*1920
def on_floor(k, sx, sy, z=0.):
    """The floor point behind a spot of the picture (0..1, 0..1), and its depth."""
    l, m, f = eye(k); d = m @ np.array([(sx-.5)*1080/f, -(sy-.5)*1920/f, -1.]); t = (z-l[2])/d[2]; return l+d*t, t
def say(w, k, lines, y, px, x=SAFE['x'], lead=1.16, mat=None, dot=True, z=.06):
    """Paint lines on the floor so that from pose k they read as type of px pixels, first baseline at y (0..1). Returns all objects, hidden or shown together."""
    out = []; l, m, f = eye(k); r = m[:, 0]; rot = math.atan2(r[1], r[0]); mat = mat or w.paint
    for i, t in enumerate(lines):
        sy = y+i*lead*px/1920; p, dep = on_floor(k, x, sy, z); q, dq = on_floor(k, x, sy-.36*px/1920, z); c = dep/f; al = np.array([-math.sin(rot), math.cos(rot), 0.]); st = float((q-p) @ al)/(.36*px*c); root, o = road([t], px*c, mat, p[0], p[1], st, 1., rot=rot, z=z, dot=(mat if dot and i == len(lines)-1 and z < .5 else None)); out += o
        if dot and i == len(lines)-1 and z >= .5: r_ = px*c*.105; a = np.linspace(0, 2*math.pi, 41)[:-1]; e = mesh_obj('dot', [(r_*math.cos(b), r_*math.sin(b), z) for b in a], [tuple(range(40))], mat, smooth=False, parent=root); e.location = (o[0].dimensions.x+r_*1.75, -px*c*st*.262+r_*st*.35, 0); e.scale = (1, st, 1); out.append(e)
    return out
def shown(groups):
    """groups: [(objects, first frame, frame after the last), ...]. Hard changes, on the beat."""
    def each(f):
        for o, a, b in groups:
            for q in o: q.hide_render = not a <= f < b
    return each
def flat_mark(width, x=0., y=0.):
    """The PhE mark as flat polygons, centred on x, y. Returns [(points, faces, 'stroke' or 'dot'), ...]."""
    k = width/840.; out = []
    for id_ in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl'):
        u, q, t, n = path(id_, 4.); h = W/2; a = np.linspace(-math.pi/2, math.pi/2, 13); L_ = q-n*h; R_ = q+n*h; P = np.vstack([L_, R_]); m = len(q); F = [(i, i+1, m+i+1, m+i) for i in range(m-1)]; out.append((P*k+[x, y], F, 'stroke'))
        for c, d, e in ((q[0], -t[0], n[0]), (q[-1], t[-1], n[-1])): C_ = np.array([c+h*(math.cos(b)*d+math.sin(b)*e) for b in a]); F = [tuple(range(len(C_)))]; V = C_; A_, B_ = V[1]-V[0], V[2]-V[1]; nz = A_[0]*B_[1]-A_[1]*B_[0]; out.append((V*k+[x, y], F if nz > 0 else [F[0][::-1]], 'stroke'))
    from mathutils.geometry import delaunay_2d_cdt as merge                                     # one sheet without overlaps: where the arch meets the stem two faces would lie in each other, and that can render as a dark spot
    V, F, n = [], [], 0
    for P, f_, _ in out: V += [Vector(p) for p in P]; F += [tuple(i+n for i in f) for f in f_]; n += len(P)
    v, _, f, *_ = merge(V, [], F, 1, 1e-6*width); out = [(np.array([p[:] for p in v]), [tuple(t) for t in f], 'stroke')]
    a = np.linspace(0, 2*math.pi, 49)[:-1]
    for c in DOT.values(): out.append((np.stack([c[0]+RD*np.cos(a), c[1]+RD*np.sin(a)], 1)*k+[x, y], [tuple(range(48))], 'dot'))
    return out
def letters(s, size, y, face, wide=1e9):
    """A line of type as a mesh, centred, no wider than `wide`."""
    o = text(s, size, None, (0, y, 0), align='CENTER', face=face); bpy.context.view_layer.update(); o.data.size *= min(1., wide/max(o.dimensions.x, 1e-3)); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:2] for v in e.vertices])+[0, y]; F = [tuple(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return V, F
CW, CH, CT = 10.6, 14.6, .40
def card(name, role, C):
    """A name badge: white card, blue head with a slot (indigo for speakers and faculty), the name big, the role, the mark. On the back only the mark."""
    V, F = plate(rounded(CW, CH, 1.05, 14), CT, .07); parts = [(V, F, 0)]; y0 = CH-3.4; hd = [(-CW/2+.008, y0), (CW/2-.008, y0)]+[p for p in rounded(CW-.016, CH-.008, 1.05, 14) if p[1] >= y0]; slot = [(a, b+CH-1.62) for a, b in rounded(2.7, .74, .36, 10)]
    def flat(P, F, mi, front, z): P = np.asarray(P); q = np.c_[P if front else P*[-1, 1], np.full(len(P), CT+z if front else -z)]; parts.append((q, [f if front else f[::-1] for f in F], mi))
    for front in (True, False): flat(hd, [tuple(range(len(hd)))], 1, front, .010); flat(slot, [tuple(range(len(slot)))], 3, front, .018)
    v, f = letters(name, 3.5, 6.75, 'AnekLatin-ExpandedSemiBold', 9.0); flat(v, f, 2, True, .016); v, f = letters(role, 1.12, 4.75, 'AnekLatin-ExpandedMedium', 9.0); flat(v, f, 2, True, .016)
    for P, f, kind in flat_mark(2.9, 0, 1.75): flat(P, f, 2 if kind == 'stroke' else 4, True, .016)
    for P, f, kind in flat_mark(7.4, 0, 5.4): flat(P, f, 2 if kind == 'stroke' else 4, False, .016)
    VV, FF, MI, b = [], [], [], 0
    for v, f, mi in parts: VV.append(v); FF += [tuple(i+b for i in q) for q in f]; MI += [mi]*len(f); b += len(v)
    me = bpy.data.meshes.new('card-'+name); me.from_pydata(np.vstack(VV).tolist(), [], FF); me.update(); dark = role in ('Speaker', 'Faculty'); [me.materials.append(q) for q in (C['gloss'], coat('t-inkband', '#0E0A5E', .40, .05, spec=.3) if dark else C['band'], C['on'], C['wpaint'] if dark else C['foot'], C['band'])]; me.polygons.foreach_set('material_index', MI); return link(bpy.data.objects.new('card', me))
def link_out(o):
    """Keep the mesh, drop the object."""
    me = o.data; bpy.data.objects.remove(o); return me
def stand(p, yaw, phi=90., spin=0., z=0., lean=0.):
    """Pose of a card. yaw: the way it falls. phi 90 stands, 3 lies face up. spin turns it about its own upright axis (degrees), z lifts it."""
    return Matrix.Translation((p[0], p[1], z+.02)) @ Matrix.Rotation(yaw-math.pi/2+math.radians(spin), 4, 'Z') @ Matrix.Rotation(math.radians(phi), 4, 'X') @ Matrix.Rotation(math.radians(lean), 4, 'Z') @ Matrix.Translation((0, 0, -CT/2))
def reveal(name, hex_, F, fn, axis=1, rough=.6, spec=.1, keep=1):
    """A paint that is only there on one side of a moving line: keep=1 shows what lies above fn(f) on the world axis (0 x, 1 y), -1 what lies below."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*lin(hex_), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; o = next(q for q in n if q.type == 'OUTPUT_MATERIAL'); g, sp, v, c, tr, mx = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValue'), n.new('ShaderNodeMath'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader')
    l.new(g.outputs['Position'], sp.inputs[0]); c.operation = 'GREATER_THAN' if keep > 0 else 'LESS_THAN'; l.new(sp.outputs[axis], c.inputs[0]); l.new(v.outputs[0], c.inputs[1]); l.new(c.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs['Surface']); bake_value(t, v.outputs[0].path_from_id('default_value'), F, [fn(f) for f in F]); return m
def words_ink(): return principled('t-inkw', '#0A0538', rough=.7, spec=.05)                   # for words on white: full sun lifts it to the brand's indigo
NAVY = '#07064A'                                                                            # ink for things in the blue hall

def way_(psi, dip): return np.array([math.cos(psi)*math.cos(dip), math.sin(psi)*math.cos(dip), -math.sin(dip)])
def frame(T, psi, dip, D, sy, lens=40, **k):
    """A camera pose: the lens looks along heading psi, down by dip (degrees), with T at height sy (0..1) in the middle of the picture and D cm away."""
    f = lens/36*1920; e = math.atan((.5-sy)*1920/f); p, d = math.radians(psi), math.radians(dip); l = np.asarray(T, float)-D*way_(p, d-e); return dict(loc=tuple(l), at=tuple(l+D*way_(p, d)), lens=lens, **k)
