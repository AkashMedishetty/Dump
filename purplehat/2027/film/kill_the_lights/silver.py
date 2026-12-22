"""Night side of the plate: blackened metal, silver that burns, blue enamel. 1 unit = 1 cm, the mark centred on the origin."""
import math, numpy as np, bpy
from mathutils import Vector
from phe3d.core import *
from .plate import K, C, node_kit

def fast_mesh(name, V, F, mat, smooth=True, attrs=None, mats=None):
    """Big meshes from arrays, all faces with the same number of corners."""
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); n = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, n, dtype=np.int32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    me.update(calc_edges=True)
    for k, a in (attrs or {}).items(): at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.asarray(a, np.float32))
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
    return link(bpy.data.objects.new(name, me))

def dashes(name, O, mat, length=3.9, width=1.55, h=.012, z=0., taper=0., seed=1):
    """Every person as a short bar of silver with round ends, softly domed. O comes from rows.rows()."""
    n = len(O['x']); r = np.random.default_rng(seed); A = 6; ring = []
    for s_ in (1, -1):
        for i in range(A+1): a = -math.pi/2+math.pi*i/A; ring.append((s_*(length/2-width/2)+s_*math.cos(a)*width/2, s_*math.sin(a)*width/2))
    ring = np.array(ring); m = len(ring); lay = [(1.0, 0.), (.90, .75), (.62, 1.)]; B = np.concatenate([np.c_[ring[:, 0]*(1-(1-s_)*.35), ring[:, 1]*s_, np.full(m, zz)] for s_, zz in lay]); L_ = len(B)
    F0 = [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(len(lay)-1) for i in range(m)]; top = (len(lay)-1)*m
    F0 += [(top+i, top+i+1, top+m-2-i, top+m-1-i) for i in range(m//2-1)]; F0 = np.array(F0)
    ln = r.uniform(.90, 1.10, n)*np.where(O['k'] <= 1, 1.05, 1); c, s = np.cos(-O['a']), np.sin(-O['a']); X = B[None, :, 0]*ln[:, None]*K; Y = np.repeat(B[None, :, 1]*K, n, 0); V = np.stack([X*c[:, None]-Y*s[:, None]+O['x'][:, None]*K, X*s[:, None]+Y*c[:, None]-O['y'][:, None]*K, np.repeat(B[None, :, 2]*h+z, n, 0)], -1).reshape(-1, 3)
    F = (F0[None]+np.arange(n)[:, None, None]*L_).reshape(-1, 4); rep = lambda a: np.repeat(a, L_); return fast_mesh(name, V, F, mat, attrs=dict(k=rep(O['k']), t=rep(O['t']), rnd=rep(r.random(n))))

def mat_black(name='black', rough=.36, hex_='#07060C'):
    """Bidri black: the metal itself turned black by earth, satin, with the filing still faintly in it."""
    m = principled(name, hex_, rough=rough, spec=.42); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if m.get('done'): return m
    N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); P = tc.outputs['Object']; fil = noise(mapping(P, (5, 90, 1)), 1.4, 7, .72); cloud = noise(P, .16, 8, .6); pits = noise(P, 38, 3, .5)
    Kk(M('ADD', rng(fil, .3, .7, rough-.09, rough+.10), rng(cloud, .35, .7, -.06, .10)), b.inputs['Roughness']); Kk(bump(M('ADD', M('MULTIPLY', fil, .6), M('MULTIPLY', pits, .4)), .16, .004), b.inputs['Normal']); m['done'] = 1; return m

def mat_silver(name='silver', rough=.20, hex_='#F3F5FA', scr=(14, 160, 1)):
    m = principled(name, hex_, rough=rough, metal=1.); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if m.get('done'): return m
    N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); P = tc.outputs['Object']; fil = noise(mapping(P, scr), 1.3, 7, .7); big = noise(P, .8, 6, .6)
    Kk(M('ADD', rng(fil, .3, .7, rough*.65, rough*1.5), rng(big, .35, .7, -.04, .08)), b.inputs['Roughness']); Kk(bump(fil, .10, .003), b.inputs['Normal']); m['done'] = 1; return m

def mat_enamel(name='enamel', hex_=BLUE):
    """Vitreous enamel: a pool of blue glass over silver foil, light goes in and comes back."""
    m = principled(name, hex_, rough=.10, coat=1., coat_rough=.015, spec=.5, sss=.35, sss_radius=(.2, .5, 1.)); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Subsurface Scale'].default_value = .12
    if m.get('done'): return m
    N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); P = tc.outputs['Object']; n = noise(P, 3.2, 5, .6); Kk(mix(rng(n, .3, .7, 0, 1), '#2E74FF', '#1A4FE0'), b.inputs['Base Color']); Kk(flakes(P, 60, .20), b.inputs['Normal']); b.inputs['Metallic'].default_value = .25; m['done'] = 1; return m

def ribbon(name, pts, half, mat, h=.02, z=0., cap=20, bevel=.10):
    """A flat strip of silver with the mark's own round ends, edges broken by a small bevel."""
    P = np.asarray(pts, float)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([-T[:, 1], T[:, 0]], 1); L_ = np.c_[P+Nn*half, np.zeros(len(P))][:, :2]; R = P-Nn*half
    a1 = [P[-1]+half*(math.cos(a)*Nn[-1]+math.sin(a)*T[-1]) for a in np.linspace(0, math.pi, cap)[1:-1]]; a0 = [P[0]+half*(-math.cos(a)*Nn[0]-math.sin(a)*T[0]) for a in np.linspace(0, math.pi, cap)[1:-1]]
    V = []; F = []; n = len(P); lay = [(1., 0.), (1., .55), (1-bevel*.35, .86), (1-bevel, 1.)]
    def ring(k): c = P; return np.concatenate([P+Nn*half*k, P[-1]+(np.array(a1)-P[-1])*k, (P-Nn*half*k)[::-1], P[0]+(np.array(a0)-P[0])*k])
    m = 2*n+2*(cap-2)
    for k, zz in lay: q = ring(k); V += [(x, y, z+h*zz) for x, y in q]
    for j in range(len(lay)-1): F += [(j*m+i, (j+1)*m+i, (j+1)*m+(i+1) % m, j*m+(i+1) % m) for i in range(m)]
    t = (len(lay)-1)*m; F += [(t+i, t+2*n+cap-3-i, t+2*n+cap-4-i, t+i+1) for i in range(n-1)]
    F.append(tuple(t+n-1+i for i in range(cap))[::-1]) if cap > 2 else None; F.append(tuple([t]+[t+m-1-i for i in range(cap-2)]+[t+2*n+cap-3])) if cap > 2 else None
    o = mesh_obj(name, V, F, mat, smooth=False); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

def inlay(mat, z=0., h=.018, half=None):
    """The mark in silver, exact widths from the file."""
    out = []
    for s in LOGO['strokes']:
        p = np.array(s['pts'], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, d[-1], max(2, int(d[-1]/.8))); q = np.array([C(np.interp(a, d, p[:, 0]), np.interp(a, d, p[:, 1])) for a in u]); out.append(ribbon('S-'+s['id'], q, half or LOGO['w']/2*K, mat, h, z))
    return out

def studs(mat, mat_rim, z=0., proud=.10):
    """Three domes of blue enamel in thin silver collars."""
    out = {}; R = LOGO['rd']*K
    for d in LOGO['dots']:
        x, y = C(d['x'], d['y']); prof = [(0, proud)]+[(R*math.sin(a)*.93, proud*math.cos(a)) for a in np.linspace(.08, math.pi/2, 26)]+[(R*.93, -.03)]; g = lathe('dot-'+d['id'], prof, mat, 128, loc=(x, y, z)); r = lathe('rim-'+d['id'], [(R*.925, -.02), (R*.925, .010), (R*.94, .016), (R*.985, .016), (R, .010), (R, -.02)], mat_rim, 128, loc=(x, y, z)); out[d['id']] = (g, r)
    return out
