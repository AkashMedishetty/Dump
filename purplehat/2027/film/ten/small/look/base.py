"""First pictures of the ball that does not stop. python base.py <scene> <out.jpg> [percent] [samples] [t]"""
import sys, os, math, time; sys.path.insert(0, '/home/user/Dump/purplehat/2027/film'); os.environ.setdefault('FILM', 'year27')
import numpy as np, bpy
from line.kit import *
from remember.film import start
from phe3d import grade as G
from phe3d.core import *
from mathutils import Vector, Matrix
smooth01 = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
def np_mesh(name, V, Q, mats, uv=None, smooth=False, mi=None, col=None):
    """Quads (n, 4) or triangles (n, 3) straight from arrays."""
    V = np.asarray(V, np.float32); Q = np.asarray(Q, np.int32); me = bpy.data.meshes.new(name); k = Q.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, k, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(Q), smooth))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    if uv is not None: u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if col is not None: a = me.attributes.new('tint', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.asarray(col, np.float32))
    me.update(calc_edges=True); return link(bpy.data.objects.new(name, me))
def nodes_of(m): nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); return nt, b, (lambda t, **k: (lambda n: ([setattr(n, a, v) for a, v in k.items()], n)[1])(nt.nodes.new(t))), nt.links.new
def ballmat(name='ball', hex_='#1C55EE', emit=.16):
    """The hero: deep glossy electric blue, lacquer over lacquer."""
    m = principled(name, hex_, rough=.22, coat=.75, coat_rough=.03, spec=.35, emit=emit, emit_hex='#1B4FF0'); return m
def hero(c, r, m=None, seg=128): o = ball('hero', r, m or ballmat(), c, seg); return o
def boxes(C, S, Z0, Z1, N=None, lean=None):
    """Upright blocks. C centres (n, 2), S half sizes (n, 2), Z0 floor, Z1 roof; N: the up direction of each (n, 3), P: where it stands (n, 3). Gives V, Q, UV in metres, roof flag."""
    n = len(C); sx, sy = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1]); L = np.zeros((n, 8, 3)); h = Z1-Z0
    for k in range(4): L[:, k, 0] = L[:, k+4, 0] = sx[k]*S[:, 0]; L[:, k, 1] = L[:, k+4, 1] = sy[k]*S[:, 1]; L[:, k+4, 2] = h
    if N is None: V = L.copy()
    else: X = np.cross(np.tile([0, 1., 0], (n, 1)), N); X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(N, X); V = L[..., 0:1]*X[:, None]+L[..., 1:2]*Y[:, None]+L[..., 2:3]*N[:, None]
    V[..., 0] += C[:, 0:1]; V[..., 1] += C[:, 1:2]; V[..., 2] += Z0[:, None]; b = (np.arange(n)*8)[:, None]; Q, U, R = [], [], []
    for a, c, w in ((0, 1, S[:, 0]), (1, 2, S[:, 1]), (2, 3, S[:, 0]), (3, 0, S[:, 1])): Q.append(b+np.array([a, c, c+4, a+4])); z = np.zeros(n); U.append(np.stack([np.stack([z, z], 1), np.stack([2*w, z], 1), np.stack([2*w, h], 1), np.stack([z, h], 1)], 1)); R.append(np.zeros(n))
    Q.append(b+np.array([4, 5, 6, 7])); U.append(np.zeros((n, 4, 2))-5); R.append(np.ones(n)); return V.reshape(-1, 3), np.concatenate(Q), np.concatenate(U), np.concatenate(R)
def facade(name, wall, glass, floor=3.6, col=3.2, win=.62, lit=0., lit_hex='#FFC46B', rough=.5, lit_part=.0):
    """Walls with rows of windows, drawn from metres (UV), a different tone for each house."""
    m = principled(name, wall, rough=rough, spec=.35)
    if m.get('done'): return m
    m['done'] = 1; nt, b, N, K = nodes_of(m); uv = N('ShaderNodeUVMap'); sp = N('ShaderNodeSeparateXYZ'); K(uv.outputs[0], sp.inputs[0])
    def M(op, a, c=None): n = N('ShaderNodeMath', operation=op); (K(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)); (c is not None) and (K(c, n.inputs[1]) if not isinstance(c, (int, float)) else setattr(n.inputs[1], 'default_value', c)); return n.outputs[0]
    fu, fv = M('FRACT', M('DIVIDE', sp.outputs[0], col)), M('FRACT', M('DIVIDE', sp.outputs[1], floor)); wx = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', fu, .5)), win/2); wy = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', fv, .52)), win/2+.04); w = M('MULTIPLY', M('MULTIPLY', wx, wy), M('GREATER_THAN', sp.outputs[1], 0.))
    cell = N('ShaderNodeCombineXYZ'); K(M('FLOOR', M('DIVIDE', sp.outputs[0], col)), cell.inputs[0]); K(M('FLOOR', M('DIVIDE', sp.outputs[1], floor)), cell.inputs[1]); t = N('ShaderNodeAttribute', attribute_name='tint'); K(M('MULTIPLY', t.outputs['Fac'], 977.), cell.inputs[2]); wn = N('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); K(cell.outputs[0], wn.inputs['Vector'])
    mx = N('ShaderNodeMix', data_type='RGBA'); K(w, mx.inputs['Factor']); hv = N('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = (*lin(wall), 1); K(M('ADD', .80, M('MULTIPLY', t.outputs['Fac'], .32)), hv.inputs['Value']); K(hv.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin(glass), 1); K(mx.outputs[2], b.inputs['Base Color']); K(M('SUBTRACT', rough, M('MULTIPLY', w, rough-.12)), b.inputs['Roughness'])
    if lit: b.inputs['Emission Color'].default_value = (*lin(lit_hex), 1); K(M('MULTIPLY', M('MULTIPLY', w, M('LESS_THAN', wn.outputs['Value'], lit_part)), M('MULTIPLY', lit, M('ADD', .35, M('MULTIPLY', M('FRACT', M('MULTIPLY', wn.outputs['Value'], 91.7)), 1.3)))), b.inputs['Emission Strength'])
    return m
def haze(m, hex_, D, start=0., most=.94):
    """Air between the lens and the thing: the farther, the more of the sky's colour. Works with blur and motion."""
    nt = m.node_tree
    if m.get('air'): return m
    m['air'] = 1; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; N = lambda t, **k: (lambda n: ([setattr(n, a, v) for a, v in k.items()], n)[1])(nt.nodes.new(t)); K = nt.links.new
    cd = N('ShaderNodeCameraData'); a = N('ShaderNodeMath', operation='SUBTRACT'); K(cd.outputs['View Distance'], a.inputs[0]); a.inputs[1].default_value = start; b = N('ShaderNodeMath', operation='MULTIPLY'); K(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = -1./D; c = N('ShaderNodeMath', operation='EXPONENT'); K(b.outputs[0], c.inputs[0]); d = N('ShaderNodeMath', operation='SUBTRACT', use_clamp=True); d.inputs[0].default_value = 1.; K(c.outputs[0], d.inputs[1]); e = N('ShaderNodeMath', operation='MULTIPLY'); K(d.outputs[0], e.inputs[0]); e.inputs[1].default_value = most
    lp = N('ShaderNodeLightPath'); f = N('ShaderNodeMath', operation='MULTIPLY'); K(e.outputs[0], f.inputs[0]); K(lp.outputs['Is Camera Ray'], f.inputs[1]); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*lin(hex_), 1); em.inputs[1].default_value = 1.; mx = N('ShaderNodeMixShader'); K(f.outputs[0], mx.inputs[0]); K(src, mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], out.inputs[0]); return m
def rays(A, uv, k=.5, reach=.9, thr=.8, tint=(1., .86, .66), tall=1.):
    """Light that hangs in the air: what is bright near the sun is drawn out away from it (linear light in, linear light out)."""
    import cv2; h, w = A.shape[:2]; sw, sh = 270, int(270*h/w); L = A.max(2); m = cv2.resize(np.minimum(np.maximum(L-thr, 0), 2.5), (sw, sh), interpolation=cv2.INTER_AREA); cx, cy = uv[0]*sw, uv[1]*sh; Y, X = np.mgrid[0:sh, 0:sw].astype(np.float32); m = m*np.exp(-(np.hypot(X-cx, (Y-cy))/(sw*.75))**2); q = reach/40
    for _ in range(7): z = 1+q; M = np.float32([[z, 0, (1-z)*cx], [0, z, (1-z)*cy]]); m = .5*(m+cv2.warpAffine(m, M, (sw, sh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)); q *= 2
    r = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC); return A+np.maximum(r, 0)[..., None]*k*np.float32(tint)
def flare(A, uv, k=1., tint=(1., .74, .42)):
    """The sun in the glass: a veil, a star of six thin points, and a faint chain of ghosts through the middle."""
    h, w = A.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); x, y = X/w*1.-uv[0], (Y/h-uv[1])*h/w; r = np.hypot(x, y)+1e-4; a = np.arctan2(y, x); v = .10*np.exp(-r/.30)+.22*np.exp(-(r/.055)**1.2)+.9*np.exp(-(r/.013)**2); st = sum(np.abs(np.cos(a-math.pi*i/6-.22))**420 for i in (0, 2, 4)); v += .20*st*np.exp(-r/.13); o = np.float32(tint)*v[..., None]
    for f, s, c in ((.55, .030, (.35, .55, 1.)), (1.35, .055, (.9, .55, .25)), (1.62, .022, (.3, .6, 1.)), (2.05, .085, (.5, .45, .9))): gx, gy = x-f*(.5-uv[0]), y-f*(.5-uv[1])*h/w; q = np.hypot(gx, gy); o += np.float32(c)*(.018*np.clip((s-q)/(.10*s)+.5, 0, 1)*(.55+.45*np.clip(q/s, 0, 1)**3))[..., None]
    return A+o*k
def rgb8(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)/255
def duo(A, stops, keep=(225., 300.), k=.9, curve=1.):
    """Two inks. The picture's lightness runs through the stops [(0, hex), (.5, hex), (1, hex)]; what is blue (the ball) stays as it is. A: 0..1, h x w x 3."""
    from phe3d.grade import oklab, sstep; X = np.where(A <= .04045, A/12.92, ((A+.055)/1.055)**2.4); L = oklab(X.astype(np.float32)); C = np.hypot(L[..., 1], L[..., 2]); h = np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360; b = sstep(h, keep[0], keep[0]+14)*(1-sstep(h, keep[1]-14, keep[1]))*sstep(C, .022, .055); l = np.clip(L[..., 0], 0, 1)**curve
    p = np.array([s[0] for s in stops], np.float32); c = np.stack([rgb8(s[1]) for s in stops]); D = np.stack([np.interp(l, p, c[:, i]) for i in range(3)], -1); w = (k*(1-b))[..., None]; return np.clip(A*(1-w)+D*w, 0, 1)
def picture(out, pct, spp, cam, grade, frame=0):
    p = out[:-4]+'.exr'; t = time.time(); shoot(p); g2 = dict(grade); st = g2.pop('duo', None); pre = g2.pop('pre', None); A = G.load(p)[..., :3].astype(np.float32); A = pre(A) if pre else A; A = G.finish3(A, frame, **g2); A = duo(A, st) if st else A; G.save(out, A); print(out, '%.0f s' % (time.time()-t), flush=True); return A
if __name__ == '__main__':
    import importlib; name, out = sys.argv[1:3]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 33; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 24; t = float(sys.argv[5]) if len(sys.argv) > 5 else 0.; os.environ.setdefault('THREADS', '4'); sc = start(pct, spp); c = sc.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 3, 3; t0 = time.time(); S = importlib.import_module(name); cam, gr = S.build(t); print('built %.1f s' % (time.time()-t0)); sc.render.use_motion_blur = False; picture(out, pct, spp, cam, gr)
