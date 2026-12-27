"""Things that turn to dust and come back. Every grain knows its place on the thing, its colour and the moment it lets go."""
from real import *
from PIL import Image as PI
def vnoise(P, f, seed=0):
    """Smooth noise in space, quick enough for a million points."""
    g = np.random.default_rng(seed); T = g.random((64, 64, 64)).astype(np.float32); q = P*f; i = np.floor(q).astype(int); a = q-i; a = a*a*(3-2*a); o = 0.
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): o = o+T[(i[:, 0]+x) % 64, (i[:, 1]+y) % 64, (i[:, 2]+z) % 64]*(a[:, 0] if x else 1-a[:, 0])*(a[:, 1] if y else 1-a[:, 1])*(a[:, 2] if z else 1-a[:, 2])
    return o
def curl(P, f, seed=0):
    """A wind without sources: whirls that never pile up."""
    e = .35/f; n = [lambda Q, s=s: vnoise(Q, f, seed+s)+.5*vnoise(Q, f*2.1, seed+s+7) for s in (1, 2, 3)]; X, Y, Z = np.eye(3)*e; d = lambda k, v: (n[k](P+v)-n[k](P-v))/(2*e); return np.stack([d(2, Y)-d(1, Z), d(0, Z)-d(2, X), d(1, X)-d(0, Y)], 1)/f
def grains(ob, M, n, seed=0):
    """n points on the thing: place in the world, normal, colour from its own photograph."""
    g = np.random.default_rng(seed); me = ob.data; me.calc_loop_triangles(); k = len(me.loop_triangles); T, L = np.zeros(k*3, np.int32), np.zeros(k*3, np.int32); me.loop_triangles.foreach_get('vertices', T); me.loop_triangles.foreach_get('loops', L); V = np.zeros(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)@np.array(M.to_3x3()).T+np.array(M.translation); T, L = T.reshape(-1, 3), L.reshape(-1, 3); P = V[T]; c = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); A = np.linalg.norm(c, axis=1); i = g.choice(k, n, p=A/A.sum()); u, v = g.random(n), g.random(n); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]; w = np.stack([1-u-v, u, v], 1); X = (P[i]*w[..., None]).sum(1); N = c[i]/np.maximum(A[i], 1e-9)[:, None]; col = np.full((n, 3), .4, np.float32)
    if me.uv_layers.active:
        U = np.zeros(len(me.loops)*2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); q = (U.reshape(-1, 2)[L[i]]*w[..., None]).sum(1); im = next((n_.image for m in me.materials if m for n_ in m.node_tree.nodes if n_.type == 'TEX_IMAGE' and n_.image and 'diff' in n_.image.name.lower()), None)
        if im is not None: t = np.asarray(PI.open(bpy.path.abspath(im.filepath)).convert('RGB'), np.float32)/255; h, w_ = t.shape[:2]; col = t[((1-q[:, 1] % 1)*(h-1)).astype(int), ((q[:, 0] % 1)*(w_-1)).astype(int)]; col = np.where(col <= .04045, col/12.92, ((col+.055)/1.055)**2.4)
    return X, N, col, A.sum()
def cloud(name, P, R, C, E=None, rough=.9):
    """A cloud of real little balls: place, radius, colour, own light."""
    pc = bpy.data.pointclouds.new(name); pc.resize(len(P)) if hasattr(pc, 'resize') else None; a = pc.attributes; (a.get('position') or a.new('position', 'FLOAT_VECTOR', 'POINT')).data.foreach_set('vector', np.float32(P).ravel()); (a.get('radius') or a.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', np.float32(R)); q = a.new('tone', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', np.float32(np.c_[C, np.ones(len(C))]).ravel()); e = a.new('own', 'FLOAT', 'POINT'); e.data.foreach_set('value', np.float32(np.zeros(len(P)) if E is None else E))
    m = principled('dustm', '#808080', rough=rough, spec=.2); nt, b, N, K = nodes_of(m)
    if not m.get('done'): m['done'] = 1; t = N('ShaderNodeAttribute', attribute_name='tone'); K(t.outputs['Color'], b.inputs['Base Color']); o = N('ShaderNodeAttribute', attribute_name='own'); K(o.outputs['Fac'], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*lin('#FF8A2B'), 1)
    pc.materials.append(m); return link(bpy.data.objects.new(name, pc))
def dissolve(ob, front, T, soft=.0, hot='#FF7A1E', cell=.16):
    """The part of the thing the front has passed is gone; its edge glows. front(P) -> when each point goes."""
    me = ob.data; V = np.zeros(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); M = ob.matrix_world; W = V.reshape(-1, 3)@np.array(M.to_3x3()).T+np.array(M.translation); at = me.attributes.new('go', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.float32(front(W)-T))
    for m in me.materials:
        if m is None or m.get('gone'): continue
        m['gone'] = 1; nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links); src = out.inputs[0].links[0].from_socket; N = lambda t, **a: (lambda n: ([setattr(n, x, v) for x, v in a.items()], n)[1])(nt.nodes.new(t)); K = nt.links.new; a = N('ShaderNodeAttribute', attribute_name='go'); g = N('ShaderNodeNewGeometry'); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1/cell; z.inputs['Detail'].default_value = 6; z.inputs['Roughness'].default_value = .75; K(g.outputs['Position'], z.inputs['Vector']); s = N('ShaderNodeMath', operation='MULTIPLY_ADD'); K(z.outputs[0], s.inputs[0]); s.inputs[1].default_value = 2.4; s.inputs[2].default_value = -1.2; d = N('ShaderNodeMath', operation='ADD'); K(a.outputs['Fac'], d.inputs[0]); K(s.outputs[0], d.inputs[1]); gt = N('ShaderNodeMath', operation='GREATER_THAN'); K(d.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0.
        r = N('ShaderNodeMapRange', clamp=True); K(d.outputs[0], r.inputs[0]); [setattr(r.inputs[i+1], 'default_value', x) for i, x in enumerate((0., .55, 1., 0.))]; pw = N('ShaderNodeMath', operation='POWER'); K(r.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 2.; em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*lin(hot), 1); em.inputs[1].default_value = 7.; mx = N('ShaderNodeMixShader'); K(pw.outputs[0], mx.inputs[0]); K(src, mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); tr = N('ShaderNodeBsdfTransparent'); y = N('ShaderNodeMixShader'); K(gt.outputs[0], y.inputs[0]); K(tr.outputs[0], y.inputs[1]); K(mx.outputs[0], y.inputs[2]); K(y.outputs[0], out.inputs[0])
