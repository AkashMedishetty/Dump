"""The one guest in the film: a raised forearm in the dark, gold light behind it, a woven event band on the wrist. 1 unit = 1 cm.
y runs up the arm (0 is the lower edge of the band), +z faces the lens. Only edges are lit; the shiver runs up the arm as a wave."""
import math, numpy as np, bpy
from mathutils import Vector, Matrix
from scipy.spatial import cKDTree
from phe3d.core import *
from kill_the_lights.plate import node_kit
from remember.hall import nodes
GOLD = '#FFC27A'
def section(y):
    """Half width and half depth of the forearm at height y."""
    t = np.clip((3.-np.asarray(y, float))/17., 0, 1.15); s = t*t*(3-2*np.minimum(t, 1)); return 2.86+1.30*s+.10*np.sin(t*3.1), 2.08+1.66*s
def surf(a, y, h=0.):
    """Point and normal at angle a round the arm (0 faces the lens)."""
    w, d = section(y); a = np.asarray(a, float); y = np.asarray(y, float); k = 1+.018*np.cos(2*a+.6)-.022*np.sin(a*1.0+.4)**2; bend = .010*(y-2)**2*.35; n = np.stack([np.sin(a)/w, np.zeros_like(a)+.0, np.cos(a)/d], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; p = np.stack([w*k*np.sin(a)-bend*.0, y+0*a, d*k*np.cos(a)], -1); return p+n*np.asarray(h)[..., None], n

class Arm:
    def __init__(s, y0=-13., y1=8., step=.030, per=9., seed=6, skin=None, hair=None, amax=math.radians(125), band=(0., 1.62)):
        r = np.random.default_rng(seed); s.r = r; na = int(2*amax*3.6/step); ny = int((y1-y0)/(step*1.2)); s.a = np.linspace(-amax, amax, na); s.y = np.linspace(y0, y1, ny); s.A, s.Y = np.meshgrid(s.a, s.y); n = int(2*amax*3.6*(y1-y0)*per); c = np.stack([r.uniform(-amax, amax, n*4), r.uniform(y0, y1, n*4)], 1); q = c*np.array([3.6, 1.]); t = cKDTree(q); dead = np.zeros(len(c), bool); keep = []
        for i in range(len(c)):
            if not dead[i]: keep.append(i); dead[t.query_ball_point(q[i], .70/math.sqrt(per))] = True
        s.f = c[keep]; e_ = np.degrees(np.abs(s.f[:, 0])); s.f = s.f[r.random(len(s.f)) < np.clip((e_-38)/34, .05, 1)]; m = len(s.f);                       # hair where the light finds it, almost none facing us
        q = s.f*np.array([3.6, 1.]); s.big = r.lognormal(0, .30, m); inb = (s.f[:, 1] > band[0]-.12) & (s.f[:, 1] < band[1]+.12); grow = np.clip(1.06-.42*np.clip((s.f[:, 1]-2)/6, 0, 1), .4, 1.1); s.len = np.clip(r.lognormal(math.log(.46), .32, m), .18, .95)*grow*np.where(inb, 0, 1); s.az = r.normal(0, .26, m)+.30*np.sin(s.f[:, 1]*.42)+.28*np.sin(s.f[:, 0]*2.1+1); s.lie = np.radians(r.normal(15, 5, m).clip(5, 28)); s.up = np.radians(r.normal(70, 11, m).clip(40, 96)); s.curl = r.normal(.42, .16, m); s.late = r.normal(0, 1, m)
        d, i = cKDTree(q).query(np.stack([s.A.ravel()*3.6, s.Y.ravel()], 1), k=5); sg = .050*s.big[i]; s.bump = np.exp(-(d/sg)**2/2)*s.big[i]; s.idx = i; V, _ = surf(s.A, s.Y, np.zeros_like(s.A)); H, Wd = s.A.shape; g = np.arange(H*Wd).reshape(H, Wd); F = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('skin'); me.vertices.add(H*Wd); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', V.reshape(-1).astype(np.float32)); me.loops.foreach_set('vertex_index', F.reshape(-1)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.materials.append(skin); s.me = me; s.ob = link(bpy.data.objects.new('skin', me))
        s.N = 9; cu = bpy.data.hair_curves.new('hair'); cu.add_curves([s.N]*m); cu.materials.append(hair); s.cu = cu; s.ho = link(bpy.data.objects.new('hair', cu)); t = np.linspace(0, 1, s.N); rad = (.0030*s.big[:, None]**.5*(1-t)**.6+.0007)*(s.len > 0)[:, None]; a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', rad.reshape(-1).astype(np.float32)); s.set(lambda y, a, l: np.zeros_like(y))
    def set(s, g, tremble=0.):
        """g(y, a, late) -> how far the shiver has raised that place: 0 asleep, 1 up, a little over 1 for the flinch."""
        gf = g(s.f[:, 1], s.f[:, 0], s.late); h = (s.bump*gf[s.idx]).max(1).reshape(s.A.shape)*.026+.010*np.sin(s.A*5.1+.6)*np.sin(s.Y*1.1)+.004*np.sin(s.Y*4.3+s.A*3); V, _ = surf(s.A, s.Y, h); s.me.vertices.foreach_set('co', V.reshape(-1).astype(np.float32)); s.me.update()
        p, n = surf(s.f[:, 0], s.f[:, 1], gf*s.big*.028); e = s.lie+(s.up-s.lie)*gf+tremble*np.sin(s.late*9); a = s.az*(1-.35*gf); ty = np.array([0, -1., 0]); tx = np.stack([n[:, 2], np.zeros(len(n)), -n[:, 0]], 1); d0 = np.cos(a)[:, None]*ty+np.sin(a)[:, None]*tx; P = np.zeros((len(p), s.N, 3)); P[:, 0] = p-n*.02; seg = np.maximum(s.len, 1e-4)/(s.N-1); ang = e+s.curl*.5*(1-gf*.4)
        for j in range(1, s.N): P[:, j] = P[:, j-1]+seg[:, None]*(np.cos(ang)[:, None]*d0+np.sin(ang)[:, None]*n); ang = ang-s.curl*(1-gf*.45)/(s.N-1)*1.9
        s.cu.attributes['position'].data.foreach_set('vector', P.reshape(-1).astype(np.float32)); s.cu.update_tag()

def mat_skin(name='arm-skin', a='#6B4129', b_='#4E2C1B'):
    m = principled(name, a, rough=.46, spec=.40, sss=1., sss_radius=(1, .34, .17)); b = nodes(m); b.inputs['Subsurface Scale'].default_value = .13; N, K_, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']
    def cells(sc, st, w): v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = sc; K_(mapping(P, st), v.inputs['Vector']); return rng(v.outputs['Distance'], 0, w, 0, 1, True)
    h = M('ADD', M('ADD', M('MULTIPLY', cells(8, (1, .62, 1), .16), .5), M('MULTIPLY', cells(21, (.8, 1, 1), .2), .3)), M('MULTIPLY', noise(P, 55, 3, .6), .25)); K_(bump(h, .22, .010), b.inputs['Normal']); K_(mix(rng(noise(P, .9, 5, .6), .35, .7, 0, 1), b_, a), b.inputs['Base Color']); K_(rng(noise(P, 3.2, 6, .65), .3, .75, .38, .58), b.inputs['Roughness']); return m
def mat_hair(name='arm-hair', hex_='#6A4426'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = (*lin(hex_), 1); h.inputs['Roughness'].default_value = .30; h.inputs['Radial Roughness'].default_value = .4; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(h.outputs[0], o.inputs[0]); return m

def woven(name, hex_, pitch=.046):
    """Woven satin ribbon: warp threads round the wrist, fine weft across, a little sheen."""
    m = principled(name, hex_, rough=.50, spec=.35, sheen=.25, sheen_tint='#FFFFFF'); b = nodes(m); N, K_, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); u = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeUVMap').outputs[0], u.inputs[0]); k = 2*math.pi/pitch; w = M('ABSOLUTE', M('SINE', M('MULTIPLY', u.outputs[1], k*.5))); f = M('ABSOLUTE', M('SINE', M('ADD', M('MULTIPLY', u.outputs[0], k*.36), M('MULTIPLY', M('FLOOR', M('DIVIDE', u.outputs[1], pitch)), 1.57)))); h = M('ADD', M('MULTIPLY', w, .7), M('MULTIPLY', f, .5)); K_(bump(h, .75, .012), b.inputs['Normal']); P = N('ShaderNodeTexCoord').outputs['Object']; K_(rng(M('ADD', h, M('MULTIPLY', noise(P, 9, 3, .6), .3)), .3, 1.3, .62, .36), b.inputs['Roughness']); return m
def band(words='Remember this', y0=0., h=1.62, off=.10, tilt=.05, size=.585, loose=1.012):
    """The wristband with its line woven in, centred on the lens side. Returns the objects."""
    from remember.things import grid, uvs
    cloth, thread = woven('band-blue', BLUE), woven('band-white', '#FFFFFF', .05); hw = h/2
    def P(u_, v, lift):                                                                        # u_: cm round the wrist, v: cm up from the middle of the band
        a = np.asarray(u_)/2.52; y = y0+hw+np.asarray(v)+tilt*np.sin(a)*2.6; p, n = surf(a, np.full_like(a, y0+hw), np.zeros_like(a)+off+lift+.035*np.sin(a*3.1+1)); p = p*np.array([loose, 1, loose]); p[..., 1] = y; return p
    U, V = np.meshgrid(np.linspace(-6.6, 6.6, 420), np.linspace(-hw, hw, 26), indexing='ij'); edge = -.020*(np.abs(V)/hw)**10; o = mesh_obj('band', P(U, V, edge).reshape(-1, 3), [tuple(f) for f in grid(420, 26)], cloth); uvs(o, np.stack([U, V], -1).reshape(-1, 2)); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .085; so.offset = -1; out = [o]
    t = text(words, size, None, align='CENTER', face='AnekLatin-ExpandedSemiBold'); t.data.resolution_u = 12; bpy.context.view_layer.update(); ev = t.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); import bmesh; bm = bmesh.new(); bm.from_mesh(ev); r = size*.105; x1 = t.dimensions.x/2
    for _ in range(4):
        E = [e for e in bm.edges if e.calc_length() > .11]
        if not E: break
        bmesh.ops.subdivide_edges(bm, edges=E, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    q = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); bpy.data.objects.remove(t); a = np.linspace(0, 2*math.pi, 41)[:-1]; k = len(q); d = np.array([(x1+r*1.9, -size*.262+r*.35, 0)]+[(x1+r*1.9+r*math.cos(b), -size*.262+r*.35+r*math.sin(b), 0) for b in a]); F += [[k, k+1+i, k+1+(i+1) % 40] for i in range(40)]; q = np.vstack([q, d]); q[:, 0] -= r*1.45; w = mesh_obj('line', P(q[:, 0], q[:, 1], .016), F, thread); uvs(w, q[:, :2]); out.append(w)
    for sg in (-1, 1):
        U2, V2 = np.meshgrid(np.linspace(-6.6, 6.6, 420), np.linspace(-.035, .035, 5), indexing='ij'); e = mesh_obj('selvedge', P(U2, sg*(hw-.10)+V2, .013).reshape(-1, 3), [tuple(f) for f in grid(420, 5)], thread); uvs(e, np.stack([U2, V2], -1).reshape(-1, 2)); out.append(e)
    return out

def light(band_obs, gold=1., cool=.35, front=1., amb=.010, fill=1.):
    """Gold from far behind on one side, a thinner edge on the other, a breath of fill, and a small lamp that only the band receives."""
    world('#0C0626', '#060216', amb); a = area('gold', (-17, 8, -26), (-1, 0, 0), 9, gold*66000, GOLD, 30); b = area('edge', (16, 2, -27), (1, -2, 0), 5, cool*60000, '#FFD9A8', 28); f = area('fill', (-26, 6, 14), (0, 0, 0), 14, fill*900, '#FFB987'); c = area('front', (-7, 9, 26), (0, .8, 2), 12, front*4300, '#FFF6EA'); col = bpy.data.collections.new('band-only'); bpy.context.scene.collection.children.link(col)
    for o in band_obs: col.objects.link(o)
    c.light_linking.receiver_collection = col; return a, b, c
