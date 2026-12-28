"""A frozen moment of a clip as a room one can fly through. cut/prep.py has worked out how far away every point is; here it becomes a mesh with the picture on it, and real light falls on it.
Metres; the phone that filmed stands at 0, 0, 0 and looks along +y. No pictures or names of events belong into this folder: it is public."""
import sys, os, math, numpy as np, bpy; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
from phe3d.core import *
from remember.rig import bake, bake_value, Cam, ramp, smooth, quint, out3, mix, clamp
from ten.small.world import np_mesh, img, ss
from mathutils import Matrix, Vector
WORK = os.environ.get('WRAP', '/opt/phe/work/wrap')
class Nodes:
    """Short forms for shaders."""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.nt.nodes.clear(); s.N = s.nt.nodes.new; s.K = s.nt.links.new
    def put(s, i, v): s.K(v, i) if hasattr(v, 'links') else setattr(i, 'default_value', v)
    def math(s, op, a, b=0., c=0., clamp_=False): n = s.N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp_; [s.put(n.inputs[i], v) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def mix(s, k, a, b): n = s.N('ShaderNodeMix'); n.data_type = 'RGBA'; s.put(n.inputs['Factor'], k); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def add(s, a, b): n = s.N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'ADD'; n.inputs['Factor'].default_value = 1; s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def attr(s, n_): a = s.N('ShaderNodeAttribute'); a.attribute_name = n_; return a.outputs['Fac']
    def value(s, name, v=0.): n = s.N('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return n
    def tex(s, im): t = s.N('ShaderNodeTexImage'); t.image = im; t.extension = 'MIRROR'; t.interpolation = 'Linear'; s.K(s.N('ShaderNodeUVMap').outputs[0], t.inputs[0]); return t.outputs['Color']
def blue(k=1., h='#1450F0'): c = lin(h); return (c[0]*k, c[1]*k, c[2]*k, 1)
class Room:
    """name: files of prep.py. f: focal length of the clip in points. wave(f): how far time has stopped, in metres."""
    def __init__(s, name, f=1000., thr=.055, step=1, flat=()):
        z = np.load('%s/%s.npz' % (WORK, name)); s.Z, s.ZB, s.near = z['z'], z['zb'], z['near']; s.h, s.w = s.Z.shape; s.f, s.name = f, name; s.mats = []; [s.flatten(*q) for q in flat]; s.front = s.sheet(s.Z, np.ones_like(s.near), name+'-a', thr, step); s.back = s.sheet(s.ZB*1.004, bpy_dilate(s.near), name+'-b', .25, step); s.around = s.beyond(name+'-c')
    def P(s, u, v, z): return np.stack([(u-s.w/2)/s.f*z, z, -(v-s.h/2)/s.f*z], -1)
    def flatten(s, poly, box):
        """A wall of light is flat: inside this shape everything that is about as far away as the wall goes on to one plane."""
        import cv2; g = np.random.default_rng(0); u, v = g.integers(box[0], box[2], 600), g.integers(box[1], box[3], 600); A = np.stack([u-s.w/2, v-s.h/2, np.ones(600)], 1); q = 1/s.Z[v, u]; w = np.ones(600, bool)
        for _ in range(4): c, *_ = np.linalg.lstsq(A[w], q[w], rcond=None); r = np.abs(A@c-q); w = r <= np.quantile(r, .75)
        yy, xx = np.mgrid[0:s.h, 0:s.w]; zp = 1/np.clip(c[0]*(xx-s.w/2)+c[1]*(yy-s.h/2)+c[2], 1/45., 9.); M = np.zeros((s.h, s.w), np.uint8); cv2.fillPoly(M, [np.int32(poly)], 1)
        for Z in (s.Z, s.ZB): k = (M > 0) & (np.abs(Z/zp-1) < .38); Z[k] = zp[k]*1.012
        s.wall = c
    def at(s, u, v, z=None):
        """The point of the room at this place of the picture."""
        z = float(s.Z[int(v), int(u)]) if z is None else z; return Vector(s.P(np.float64(u), np.float64(v), np.float64(z)))
    def sheet(s, Z, M, tag, thr, st, B=4):
        """Fine faces near the steps in the distance, coarse ones where a surface is smooth; they overlap a little, so there are no gaps."""
        from scipy import ndimage as nd
        h, w = Z.shape; h, w = (h-1)//B*B+1, (w-1)//B*B+1; Z, M = Z[:h, :w], M[:h, :w]; v, u = np.mgrid[0:h, 0:w]; P = s.P(u.astype(np.float64), v.astype(np.float64), Z.astype(np.float64)).reshape(-1, 3); i = np.arange(h*w).reshape(h, w); c = np.stack([Z[:-1, :-1], Z[1:, :-1], Z[1:, 1:], Z[:-1, 1:]], -1); whole = M[:-1, :-1] & M[1:, :-1] & M[1:, 1:] & M[:-1, 1:]; ok = (c.max(-1)/c.min(-1) < 1+thr) & whole
        bad = (~ok).reshape((h-1)//B, B, (w-1)//B, B).any((1, 3)); zb = Z[::B, ::B]; mid = Z[B//2::B, B//2::B]; mean = (zb[:-1, :-1]+zb[1:, 1:]+zb[1:, :-1]+zb[:-1, 1:])/4; bad |= np.abs(mid-mean)/mean > .004; fine = nd.binary_dilation(bad); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1); Q1 = q[ok & np.repeat(np.repeat(fine, B, 0), B, 1)]; j = i[::B, ::B]; Q2 = np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, 1:]], -1)[~bad]
        return s.made(tag, P, np.concatenate([Q1, Q2]), np.stack([(u+.5)/s.w, 1-(v+.5)/s.h], -1).reshape(-1, 2))
    def beyond(s, tag, px=460, py=400, st=4):
        """What the phone did not see: the walls, the floor and the ceiling go on straight for a while, with the picture mirrored on them."""
        def on(I, p, ax):
            I = np.moveaxis(I, ax, 0)
            def side(J, k=70): e = np.median(J[:8], 0); m = np.median(J[k:k+8], 0); g_ = lambda q, w: np.convolve(np.pad(q, w, 'edge'), np.hanning(2*w+1)/np.hanning(2*w+1).sum(), 'valid'); sl = np.clip(g_((e-m)/k, 60), -.0006, .0012); e = g_(e, 6); t = np.arange(p, 0, -1)[:, None]; return e+sl*t*np.exp(-t/600.)
            return np.moveaxis(np.concatenate([side(I), I, side(I[::-1])[::-1]]), 0, ax)
        I = on(on(1/s.ZB.astype(np.float64), px, 1), py, 0); Z = 1/np.clip(I, 1/45., 1/.45); H_, W_ = Z.shape; v, u = np.mgrid[0:H_:st, 0:W_:st]; z = Z[::st, ::st]*1.006; u = u-px; v = v-py; P = s.P(u.astype(np.float64), v.astype(np.float64), z).reshape(-1, 3); n, k = z.shape; i = np.arange(n*k).reshape(n, k); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1); uu, vv = u[:-1, :-1], v[:-1, :-1]; ok = (uu < 0) | (uu > s.w-1-st) | (vv < 0) | (vv > s.h-1-st); c = np.stack([z[:-1, :-1], z[1:, :-1], z[1:, 1:], z[:-1, 1:]], -1); ok &= c.max(-1)/c.min(-1) < 1.6; Q = q[ok]
        return s.made(tag, P, Q, np.stack([(u+.5)/s.w, 1-(v+.5)/s.h], -1).reshape(-1, 2))
    def made(s, tag, P, Q, uv):
        use = np.zeros(len(P), bool); use[Q] = True; new = np.cumsum(use)-1; P, Q, uv = P[use], new[Q], uv[use]; me = bpy.data.meshes.new(tag); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.float32(P).ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel().astype(np.int32)); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.float32(uv[Q.ravel()]).ravel()); a = me.attributes.new('far', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.float32(np.linalg.norm(P, axis=1))); me.update(); me.validate(); o = bpy.data.objects.new(tag, me); link(o); return o
    def dress(s, wave, FR, own=.34, relit=1., lines=1., rim=.9):
        """Before the wave: the clip in its colours. Behind it time stands still: dark black and white, and the light of the scene counts."""
        for o, k in ((s.front, 'a'), (s.back, 'b'), (s.around, 'b')):
            n = Nodes(o.name); t = n.N('ShaderNodeTexImage'); t.name = 'live'; t.image = img('%s/%s-%s.png' % (WORK, s.name, k)); t.extension = 'MIRROR'; t.interpolation = 'Linear'; n.K(n.N('ShaderNodeUVMap').outputs[0], t.inputs[0]); col = t.outputs['Color']; bw = n.tex(img('%s/%s-%s-bw.png' % (WORK, s.name, k))); far = n.attr('far'); R = n.value('wave', -5.); d = n.math('SUBTRACT', R.outputs[0], far); done = n.math('SMOOTH_MIN', n.math('MAXIMUM', n.math('DIVIDE', d, .30), 0.), 1., .15)
            edge = n.math('EXPONENT', n.math('MULTIPLY', n.math('POWER', n.math('DIVIDE', d, .05), 2.), -1.)); trail = n.math('MULTIPLY', n.math('GREATER_THAN', d, 0.), n.math('EXPONENT', n.math('MULTIPLY', d, -.9))); ring = n.math('POWER', n.math('MULTIPLY_ADD', n.math('SINE', n.math('MULTIPLY', far, 2*math.pi/.20)), .5, .5), 30.); lw = n.N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; r_ = n.math('MULTIPLY', n.math('MULTIPLY', n.math('POWER', lw.outputs['Facing'], 5.), done), rim if o is s.front else 0.)
            glow = n.math('ADD', n.math('ADD', n.math('MULTIPLY', edge, 9.*lines), n.math('MULTIPLY', n.math('MULTIPLY', ring, trail), 2.6*lines)), r_)
            gain = n.math('MULTIPLY_ADD', done, own-1., 1.); cb0 = n.N('ShaderNodeCombineColor'); [n.put(cb0.inputs[i], gain) for i in range(3)]; c = n.N('ShaderNodeMix'); c.data_type = 'RGBA'; c.blend_type = 'MULTIPLY'; c.inputs['Factor'].default_value = 1.; n.put(c.inputs[6], n.mix(done, col, bw)); n.put(c.inputs[7], cb0.outputs[0]); e = n.N('ShaderNodeEmission'); n.put(e.inputs[0], c.outputs[2]); g = n.N('ShaderNodeEmission'); g.inputs[0].default_value = blue(); n.put(g.inputs[1], glow)
            df = n.N('ShaderNodeBsdfDiffuse'); al = n.N('ShaderNodeMix'); al.data_type = 'RGBA'; al.blend_type = 'MULTIPLY'; al.inputs['Factor'].default_value = 1.; n.put(al.inputs[6], n.mix(.12, bw, (1, 1, 1, 1))); rr = n.math('MULTIPLY', done, relit); cb = n.N('ShaderNodeCombineColor'); [n.put(cb.inputs[i], rr) for i in range(3)]; n.put(al.inputs[7], cb.outputs[0]); n.put(df.inputs[0], al.outputs[2]); a1 = n.N('ShaderNodeAddShader'); a2 = n.N('ShaderNodeAddShader'); n.K(e.outputs[0], a1.inputs[0]); n.K(df.outputs[0], a1.inputs[1]); n.K(a1.outputs[0], a2.inputs[0]); n.K(g.outputs[0], a2.inputs[1]); n.K(a2.outputs[0], n.N('ShaderNodeOutputMaterial').inputs[0]); o.data.materials.append(n.m); bake_value(n.nt, R.outputs[0].path_from_id('default_value'), FR, [float(wave(f)) for f in FR]); s.mats.append(n); n.live = t
        return s
    def show(s, path):
        """The clip's own picture of this moment, before everything stops."""
        for n in s.mats: old = n.live.image; n.live.image = img(path); old.users == 0 and old.name.startswith('live') and bpy.data.images.remove(old)
    def dust(s, n=60000, size=(.0025, .008), seed=1, wave=None, FR=(0,)):
        """Where a thing ends, the picture has nothing to say: there the air is full of points, between the edge and what is behind it."""
        Z = s.Z; g = np.random.default_rng(seed); A = []
        for dy, dx in ((0, 1), (1, 0)): a = Z[:s.h-dy, :s.w-dx]; b = Z[dy:, dx:]; v, u = np.nonzero(np.maximum(a, b)/np.minimum(a, b) > 1.055); A.append(np.stack([u, v, u+dx, v+dy], 1))
        A = np.concatenate(A); A = A[g.integers(0, len(A), n)]; k = g.random(n)**1.6; za, zb = Z[A[:, 1], A[:, 0]], Z[A[:, 3], A[:, 2]]; lo, hi = np.minimum(za, zb), np.maximum(za, zb); hi = np.minimum(hi, lo+1.4); z = lo+(hi-lo)*k; P = s.P(A[:, 0]+g.random(n), A[:, 1]+g.random(n), z)+g.normal(0, .012, (n, 3)); r = (size[0]+(size[1]-size[0])*g.random(n)**4)*(.5+z/8)
        far = np.linalg.norm(P, axis=1); hue = g.random(n) < .45; mats = [emission('dust-w', '#E9EEFF', .9), emission('dust-b', '#1450F0', 1.6)]; ed = np.quantile(far, np.linspace(0, 1, 11)); ed[-1] += 1
        for a, b in zip(ed[:-1], ed[1:]):
            for c in (0, 1):
                j = (far >= a) & (far < b) & (hue == bool(c)); k_ = int(j.sum())
                if not k_: continue
                me = bpy.data.pointclouds.new('dust'); me.resize(k_); (me.attributes.get('position') or me.attributes.new('position', 'FLOAT_VECTOR', 'POINT')).data.foreach_set('vector', np.float32(P[j]).ravel()); (me.attributes.get('radius') or me.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', np.float32(r[j])); me.materials.append(mats[c]); o = bpy.data.objects.new('dust', me); link(o); o.visible_shadow = False; from remember.rig import _bag, curve
                curve(_bag(o), o, 'hide_render', 0, FR, [0. if wave(f) > (a+min(b, a+3))/2 else 1. for f in FR], True)
def bpy_dilate(M, k=3):
    from scipy import ndimage as nd; return nd.binary_dilation(M, iterations=k)
def letters(s, size, loc, face='AnekLatin-CondensedSemiBold', depth=.16, glow=1.0, hex_='#1247E6', rot=0., bevel=.010, side=.06, align='CENTER'):
    """Real letters in the room: the faces shine blue, the sides stay dark and catch the light of the room."""
    n = Nodes('letters'); b = n.N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*lin(hex_)[:3], 1); b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = .5; b.inputs['Emission Color'].default_value = (*lin(hex_)[:3], 1); g = n.N('ShaderNodeNewGeometry'); t = n.N('ShaderNodeVectorTransform'); t.vector_type = 'NORMAL'; t.convert_from, t.convert_to = 'WORLD', 'OBJECT'; n.K(g.outputs['True Normal'], t.inputs[0]); x = n.N('ShaderNodeSeparateXYZ'); n.K(t.outputs[0], x.inputs[0]); front = n.math('GREATER_THAN', n.math('ABSOLUTE', x.outputs[2]), .92); n.put(b.inputs['Emission Strength'], n.math('MULTIPLY_ADD', front, glow-side, side)); n.K(b.outputs[0], n.N('ShaderNodeOutputMaterial').inputs[0]); o = text(s, size, n.m, loc, (math.pi/2, 0, rot), face, depth, align, bevel=bevel); return o, n

def screen(name, P, k=1., grid=0.):
    """A screen in the room: four corners (top left, top right, bottom right, bottom left); shines by itself. Give it pictures with .show(path)."""
    n = Nodes(name); t = n.N('ShaderNodeTexImage'); t.extension = 'CLIP'; t.interpolation = 'Cubic'; uv = n.N('ShaderNodeUVMap'); n.K(uv.outputs[0], t.inputs[0]); e = n.N('ShaderNodeEmission'); n.K(t.outputs['Color'], e.inputs[0]); e.inputs[1].default_value = k; n.K(e.outputs[0], n.N('ShaderNodeOutputMaterial').inputs[0]); me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], [(3, 2, 1, 0)]); l = me.uv_layers.new(name='UVMap'); [l.data[i].uv.__init__(c) if False else setattr(l.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(n.m); o = link(bpy.data.objects.new(name, me)); n.o, n.live, n.e = o, t, e; return n

def hole(o, which=0, px=260):
    """The hole in a letter (the 0, the o): its middle in the room, its width and height. which: counted from the left."""
    import cv2; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); V = np.array([v.co[:2] for v in me.vertices]); lo = V.min(0)-.05; W, H_ = np.int32((V.max(0)-lo+.05)*px)+1; A = np.zeros((H_, W), np.uint8)
    for p in me.polygons:
        if abs(p.normal.z) > .9: cv2.fillPoly(A, [np.int32((V[list(p.vertices)]-lo)*px)], 1)
    e.to_mesh_clear(); n, L, S, C = cv2.connectedComponentsWithStats(1-A, connectivity=4); K = sorted((S[k][0], k) for k in range(1, n) if S[k][0] > 0 and S[k][1] > 0 and S[k][0]+S[k][2] < W and S[k][1]+S[k][3] < H_ and S[k][4] > 60); x, y, w, h = S[K[which][1]][:4]; m = Vector((lo[0]+(x+w/2)/px, lo[1]+(y+h/2)/px, 0)); return o.matrix_world @ m, w/px, h/px
