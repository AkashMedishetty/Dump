"""Goosebumps. 1 unit = 1 cm. A patch of forearm in the dark, lit from behind: fine hairs lie flat, then stand, and the skin rises under each one."""
import math, numpy as np, bpy
from mathutils import Vector
from scipy.spatial import cKDTree
from phe3d.core import *
from kill_the_lights.plate import node_kit

R_ARM = 4.3
def wrap(x, y, h=0.):
    """Flat patch (x across the arm, y along it) laid over the arm's round, h above the skin. Returns points and normals."""
    a = x/R_ARM; n = np.stack([np.sin(a), np.zeros_like(a), np.cos(a)], -1); taper = 1+.012*y; p = n*(R_ARM*taper)[..., None]*1.0; p[..., 1] = y; p[..., 2] -= R_ARM; return p+n*np.asarray(h)[..., None], n

class Skin:
    def __init__(s, w=9., l0=-6., l1=15., step=.022, per=13., seed=5, mat=None, hair=None):
        r = np.random.default_rng(seed); s.x = np.arange(-w/2, w/2+step, step); s.y = np.arange(l0, l1+step, step*1.25); s.X, s.Y = np.meshgrid(s.x, s.y); n = int(w*(l1-l0)*per); c = np.stack([r.uniform(-w/2, w/2, n*4), r.uniform(l0, l1, n*4)], 1)
        keep = []; t = cKDTree(c); dead = np.zeros(len(c), bool)                                      # follicles keep their distance, like real ones
        for i in range(len(c)):
            if not dead[i]: keep.append(i); dead[t.query_ball_point(c[i], .72/math.sqrt(per))] = True
        s.f = c[keep]; m = len(s.f); s.r = r; s.big = r.lognormal(0, .28, m); s.len = np.clip(r.lognormal(math.log(.80), .30, m), .3, 1.35); s.az = r.normal(0, .22, m)+.35*np.sin(s.f[:, 1]*.45)+.25*np.sin(s.f[:, 0]*.9+1); s.lie = np.radians(r.normal(13, 4, m).clip(5, 24)); s.up = np.radians(r.normal(74, 9, m).clip(48, 96)); s.curl = r.normal(.34, .12, m); s.lag = r.normal(0, .05, m)
        k = 5; d, i = cKDTree(s.f).query(np.stack([s.X.ravel(), s.Y.ravel()], 1), k=k); sg = .047*s.big[i]; s.bump = (np.exp(-(d/sg)**2/2)*s.big[i]); s.idx = i
        V, _ = wrap(s.X, s.Y, np.zeros_like(s.X)); H, Wd = s.X.shape; q = np.arange(H*Wd).reshape(H, Wd); F = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('skin'); me.vertices.add(H*Wd); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', V.reshape(-1)); me.loops.foreach_set('vertex_index', F.reshape(-1)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.materials.append(mat); s.me = me; s.ob = link(bpy.data.objects.new('skin', me))
        s.N = 9; cu = bpy.data.hair_curves.new('hair'); cu.add_curves([s.N]*m); cu.materials.append(hair); s.cu = cu; s.ho = link(bpy.data.objects.new('hair', cu)); t = np.linspace(0, 1, s.N); rad = (.0052*s.big[:, None]**.5*(1-t)**.55+.0007); a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', rad.reshape(-1).astype(np.float32)); s.set(lambda y, x: np.zeros_like(y))
    def set(s, g):
        """g(y, x) = how far the shiver has raised the skin at that place, 0 to 1 (a little over 1 is the flinch)."""
        gf = g(s.f[:, 1], s.f[:, 0]); h = (s.bump*gf[s.idx]).max(1).reshape(s.X.shape)*.026+.006*np.sin(s.X*2.1+.6)*np.sin(s.Y*1.3); V, _ = wrap(s.X, s.Y, h); s.me.vertices.foreach_set('co', V.reshape(-1).astype(np.float32)); s.me.update()
        p, n = wrap(s.f[:, 0], s.f[:, 1], gf*s.big*.024); e = s.lie+(s.up-s.lie)*gf; a = s.az*(1-.25*gf); ty = np.array([0, 1., 0]); tx = np.stack([n[:, 2], np.zeros(len(n)), -n[:, 0]], 1); d0 = np.cos(a)[:, None]*ty+np.sin(a)[:, None]*tx; P = np.zeros((len(p), s.N, 3)); P[:, 0] = p-n*.02; seg = s.len/(s.N-1); ang = e+s.curl*.5*(1-gf*.4)
        for j in range(1, s.N): P[:, j] = P[:, j-1]+seg[:, None]*(np.cos(ang)[:, None]*d0+np.sin(ang)[:, None]*n); ang = ang-s.curl*(1-gf*.45)/(s.N-1)*1.9
        s.cu.attributes['position'].data.foreach_set('vector', P.reshape(-1).astype(np.float32)); s.cu.update_tag()

def mat_skin(name='skin', hex_='#7A4A30'):
    m = principled(name, hex_, rough=.42, spec=.45, sss=1., sss_radius=(1, .36, .19)); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Subsurface Scale'].default_value = .16; N, K_, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); P = tc.outputs['Object']
    def cells(sc, stretch, w):
        v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = sc; K_(mapping(P, stretch), v.inputs['Vector']); return rng(v.outputs['Distance'], 0, w, 0, 1, True)
    h = M('ADD', M('ADD', M('MULTIPLY', cells(9, (1, .72, 1), .16), .55), M('MULTIPLY', cells(23, (.8, 1, 1), .2), .3)), M('MULTIPLY', noise(P, 60, 3, .6), .25)); K_(bump(h, .42, .012), b.inputs['Normal']); blot = noise(P, 1.1, 5, .6); K_(mix(rng(blot, .35, .7, 0, 1), '#5F3522', '#7D4B31'), b.inputs['Base Color']); K_(rng(noise(P, 3.2, 6, .65), .3, .75, .34, .55), b.inputs['Roughness']); return m

def mat_hair(name='hair', hex_='#5A3B28'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = (*lin(hex_), 1); h.inputs['Roughness'].default_value = .28; h.inputs['Radial Roughness'].default_value = .35; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(h.outputs[0], o.inputs[0]); return m
