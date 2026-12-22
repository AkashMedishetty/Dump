"""Kill the lights: one plate of metal, painted with electric-blue marking fluid. 1 unit = 1 cm.
The drawing is the PhE mark's own line, so everything here is measured from logo.json."""
import math, numpy as np, bpy
from mathutils import Vector, Matrix, Quaternion
from phe3d.core import *
K = 21.1/LW                                                                                   # the mark is 21.1 cm wide on a 30 cm plate
def C(x, y): return np.array([(x-LW/2)*K, -(y-LH/2)*K])

def path(id_='P', step=.02):
    p = np.array([C(*q) for q in stroke(id_)['pts']]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, d[-1], int(d[-1]/step)+1); q = np.stack([np.interp(u, d, p[:, i]) for i in (0, 1)], 1)
    k = 9; w = np.hanning(2*k+3)[1:-1]; w /= w.sum(); r = np.pad(q, ((k, k), (0, 0)), 'edge'); r = np.stack([np.convolve(r[:, i], w, 'valid') for i in (0, 1)], 1); r[0], r[-1] = q[0], q[-1]; return u, r

def node_kit(m):
    nt = m.node_tree; N, Kk = nt.nodes.new, nt.links.new
    def M(op, a, b=None, c=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: Kk(v, n.inputs[i])
        return n.outputs[0]
    def rng(v, a, b, c, d, smooth=False):
        n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
        for i, x in ((1, a), (2, b), (3, c), (4, d)): n.inputs[i].default_value = x
        Kk(v, n.inputs[0]); return n.outputs[0]
    def noise(vec, scale, detail=4, rough=.55, dist=0.):
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; Kk(vec, n.inputs['Vector']); return n.outputs[0]
    def mix(f, a, b):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'
        for i, v in ((6, a), (7, b)):
            if isinstance(v, str): n.inputs[i].default_value = (*lin(v), 1)
            else: Kk(v, n.inputs[i])
        if isinstance(f, (int, float)): n.inputs['Factor'].default_value = f
        else: Kk(f, n.inputs['Factor'])
        return n.outputs[2]
    def mapping(vec, scale):
        n = N('ShaderNodeMapping'); n.inputs['Scale'].default_value = scale; Kk(vec, n.inputs[0]); return n.outputs[0]
    def attr(name): n = N('ShaderNodeAttribute'); n.attribute_name = name; return n.outputs['Fac']
    def bump(h, strength, dist, normal=None):
        n = N('ShaderNodeBump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist; Kk(h, n.inputs['Height'])
        if normal is not None: Kk(normal, n.inputs['Normal'])
        return n.outputs[0]
    def flakes(vec, scale, tilt, normal=None):
        """Every grain of the ground metal is a tiny mirror at its own angle: that is what glitters in the sun."""
        v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; Kk(vec, v.inputs['Vector']); s = N('ShaderNodeVectorMath'); s.operation = 'SUBTRACT'; Kk(v.outputs['Color'], s.inputs[0]); s.inputs[1].default_value = (.5, .5, .5)
        k = N('ShaderNodeVectorMath'); k.operation = 'SCALE'; Kk(s.outputs[0], k.inputs[0]); k.inputs['Scale'].default_value = tilt; a = N('ShaderNodeVectorMath'); Kk(k.outputs[0], a.inputs[0])
        if normal is None: g = N('ShaderNodeNewGeometry'); normal = g.outputs['Normal']
        Kk(normal, a.inputs[1]); n = N('ShaderNodeVectorMath'); n.operation = 'NORMALIZE'; Kk(a.outputs[0], n.inputs[0]); return n.outputs[0]
    return N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes

def film_nodes(m, b, vec, wet=1.):
    """Marking fluid on ground metal: a thin saturated film you see the metal through, brushed on, glossy where it is thick."""
    N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m)
    grind = noise(mapping(vec, (1.2, 70, 1)), 3.2, 6, .7); thick = noise(mapping(vec, (.5, 2.4, 1)), 1.1, 5, .55, .6); fine = noise(vec, 9, 5, .6)
    t = M('ADD', M('MULTIPLY', thick, .75), M('MULTIPLY', fine, .25)); col = mix(rng(t, .36, .64, 0, 1), '#2F74FF', '#0F43D6'); col = mix(rng(grind, .35, .7, 0, .35), col, '#082A9C')
    n1 = bump(grind, .20, .004); n2 = flakes(vec, 80, .62, n1); cn = bump(M('ADD', M('MULTIPLY', thick, 1.), M('MULTIPLY', fine, .22)), .30*wet, .05)
    Kk(col, b.inputs['Base Color']); b.inputs['Metallic'].default_value = .34; Kk(rng(grind, .3, .7, .13, .30), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .3; Kk(n2, b.inputs['Normal']); b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .07; b.inputs['Coat IOR'].default_value = 1.5; Kk(cn, b.inputs['Coat Normal'])
    return N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes, col

def mat_film(name='film', cut=None):
    """cut = half width of the line: the film is gone where the tool has been (attributes d = distance to the line, s = how far along)."""
    m = principled(name, BLUE); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); tc = m.node_tree.nodes.new('ShaderNodeTexCoord'); k = film_nodes(m, b, tc.outputs['Object']); N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes, col = k
    if cut:
        v = N('ShaderNodeValue'); v.name = 'TOOL'; rag = M('MULTIPLY', M('SUBTRACT', noise(tc.outputs['Object'], 60, 3), .5), cut*.7); inside = M('LESS_THAN', M('ADD', attr('d'), rag), cut); done = M('LESS_THAN', attr('s'), v.outputs[0]); hole = M('MULTIPLY', inside, done); Kk(M('SUBTRACT', 1, hole), b.inputs['Alpha'])
    return m

def mat_bare(name='bare', hex_='#F6F8FC', rough=.34, along=(260, 6, 1)):
    """Freshly cut metal: bright, with the hairlines the edge of the tool leaves behind it."""
    m = principled(name, hex_, rough=rough, metal=1.); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); uv = N('ShaderNodeUVMap'); h = noise(mapping(uv.outputs[0], along), 1., 5, .7); Kk(bump(h, .35, .004), b.inputs['Normal']); Kk(rng(h, .3, .7, rough*.6, rough*1.6), b.inputs['Roughness']); return m

def grid(name, x0, x1, y0, y1, step, mat, z=None, curve=None):
    """A patch of plate. With a curve it carries d and s, the distance to the line and the place along it."""
    from scipy.spatial import cKDTree
    nx, ny = int((x1-x0)/step)+1, int((y1-y0)/step)+1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = np.zeros_like(X) if z is None else z(X, Y); V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(np.float32)
    i = np.arange((ny-1)*nx).reshape(ny-1, nx)[:, :-1].ravel(); F = np.stack([i, i+1, i+nx+1, i+nx], 1).astype(np.int32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    if curve is not None:
        u, q = curve; t = cKDTree(q); d, k = t.query(V[:, :2], workers=2)
        for n, a in (('d', d), ('s', u[k])): at = me.attributes.new(n, 'FLOAT', 'POINT'); at.data.foreach_set('value', a.astype(np.float32))
    me.materials.append(mat); return link(bpy.data.objects.new(name, me))

def groove(name, u, q, s1, w, depth, mat, burr=.5, seed=2):
    """The cut itself: a V with a rounded floor, a raised burr on each lip, chatter marks along its length, run out to nothing at the tool."""
    from phe3d.core import mesh_obj
    r = np.random.default_rng(seed); keep = u <= s1; U = u[keep]; Q = q[keep]; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    prof = np.array([(-1.55, 0), (-1.38, .10), (-1.22, .34), (-1.08, .30), (-1.0, .02), (-.80, -.30), (-.5, -.66), (-.22, -.92), (0, -1.), (.22, -.92), (.5, -.66), (.80, -.30), (1.0, .02), (1.08, .30), (1.22, .34), (1.38, .10), (1.55, 0)]); n = len(prof); V = []; UV = []
    nb = [np.convolve(r.standard_normal(len(U)+40), np.hanning(k)/np.hanning(k).sum(), 'same')[20:20+len(U)]*k**.5 for k in (9, 23, 7)]
    for i in range(len(U)):
        a = min(1, (U[i]-U[0])/.12)**.5; g = a*(1+.10*nb[0][i]); bl = burr*a*(1+.55*nb[1][i]); ch = 1+.05*nb[2][i]
        for j, (x, z) in enumerate(prof):
            zz = depth*z*g*ch if z < .03 else depth*z*max(0, bl)*(1 if x < 0 else 1.5); p = Q[i]+Nn[i]*x*w*(.6+.4*a); V.append((p[0], p[1], zz+.0006)); UV.append((x*w, U[i]))
    F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(U)-1) for j in range(n-1)]; o = mesh_obj(name, V, F, mat); uv = o.data.uv_layers.new(name='UVMap'); li = np.empty(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.array(UV, np.float32)[li].ravel()); return o

def chip(name, w, mat_in, turns=3.4, r0=.13, r1=.30, rise=.16, thick=.006, seg=70, seed=4):
    """The curl: the strip of metal the tool has lifted, still blue on its outside. Starts at the origin, tangent to +Y, rolls up and off along +X."""
    r = np.random.default_rng(seed); n = int(turns*seg); V = []; t = np.linspace(0, 1, n); a = 2*math.pi*turns*t; R = r0+(r1-r0)*t**.8; cx = rise*a/(2*math.pi)*1.; ww = w*(1-.35*t**3)*np.interp(t, np.linspace(0, 1, 40), 1+.12*r.standard_normal(40))
    ct = np.stack([cx, R*np.sin(a), R0(R, r0)-R*np.cos(a)], 1); T = np.gradient(ct, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.array([1., 0, .10]); B = B-T*(T@B)[:, None]; B /= np.linalg.norm(B, axis=1)[:, None]; Nn = np.cross(T, B)
    for i in range(n):
        for x, z in ((-1, 0), (-.5, .10), (0, .14), (.5, .10), (1, 0), (1, -1), (0, -.86), (-1, -1)): V.append(ct[i]+B[i]*x*ww[i]/2+Nn[i]*z*thick)
    F = [(i*8+j, i*8+(j+1) % 8, (i+1)*8+(j+1) % 8, (i+1)*8+j) for i in range(n-1) for j in range(8)]+[tuple(range(8)), tuple((n-1)*8+j for j in reversed(range(8)))]
    o = mesh_obj(name, V, F, mat_in); blue = [0 if (k % 8) in (0, 1, 2, 3) else 1 for k in range(len(F)-2)]+[1, 1]; o.data.polygons.foreach_set('material_index', blue); return o
def R0(R, r0): return r0+0*R
