"""Shared by all sets of "Drop us a line.": the line itself, paper, wood, daylight with a window and leaves in it. 1 unit = 1 cm."""
import os, math, numpy as np, bpy
from room.kit import *
from line.edit import START, CUTS, WORD, NAME, BEAT, BAR
GOLDEN, MORNING = '#FFD9A0', '#FFF0DA'
def begin(lens=35):
    c = camera(lens); c.data.clip_start = .05; c.data.clip_end = 60000; return c
def daylight(az=60., el=30., power=6.8, hex_=MORNING, sky_hex='#5E93FF', sky=.42, angle=.7, low=None):
    """Sun from compass direction az (0 = +x, 90 = +y), el degrees high, and a plain sky for the shade."""
    world(sky_hex, low, sky); a, e = math.radians(az), math.radians(el); d = Vector((-math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), -math.sin(e))); s = sun('key', d, power, hex_, angle); s['dir'] = tuple(d); return s
def sun_uv(cam, d):
    """Where the sun stands in the picture (0..1), None when it is behind the lens."""
    sc = bpy.context.scene; q = cam.matrix_world.to_3x3().inverted() @ (-Vector(d))
    if q.z > -.05: return None
    f = cam.data.lens/36.; w, h = sc.render.resolution_x, sc.render.resolution_y; return (.5+f*(q.x/-q.z)*h/w, .5-f*(q.y/-q.z))
def shade_only(o):
    """An object that is never seen, only its shadow."""
    o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; return o
def gobo(s, at_, dist=170., bars=(3, 4), pitch=(30., 34.), bar=2.6, leaves=60, seed=3, spread=46., shift=(0, 0), frame_=400.):
    """Between sun and set: a window with bars, and a branch or two in front of it. at_: the spot of the set that the middle of the window lights."""
    d = Vector(s['dir']); c = Vector(at_)-d*dist; q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); M = Matrix.Translation(c) @ q @ Matrix.Translation((shift[0], shift[1], 0)); V, F = [], []
    def box(x0, x1, y0, y1): b = len(V); V.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]); F.append((b, b+1, b+2, b+3))
    nx, ny = bars; W_, H_ = nx*pitch[0], ny*pitch[1]
    for i in range(nx+1): x = -W_/2+i*pitch[0]; box(x-bar/2, x+bar/2, -H_/2, H_/2)
    for j in range(ny+1): y = -H_/2+j*pitch[1]; box(-W_/2, W_/2, y-bar/2, y+bar/2)
    if frame_: G = frame_; box(-G, -W_/2, -G, G); box(W_/2, G, -G, G); box(-W_/2, W_/2, H_/2, G); box(-W_/2, W_/2, -G, -H_/2)
    m = principled('gobo', '#000000'); o = mesh_obj('window', V, F, m, False); o.matrix_world = M; shade_only(o)
    if leaves:
        g = np.random.default_rng(seed); V, F = [], []; a = np.linspace(0, 2*math.pi, 15)[:-1]
        for k in range(leaves):
            u = k/leaves; br = g.integers(0, 3); x = -W_/2-6+u*spread*(1+.4*br)+g.normal(0, 2.2); y = H_/2*(.9-.55*br)-u*spread*(.55+.25*br)+g.normal(0, 2.6); r = g.uniform(3.2, 5.8); th = g.uniform(-1.2, .9)-br*.4; e = np.stack([np.cos(a)*r, np.sin(a)*r*.30*(1-.45*np.cos(a))], 1); R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]); e = e @ R.T; b = len(V); V.extend([(x+p, y+q_, 8.+g.uniform(-4, 4)) for p, q_ in e]); F.append(tuple(range(b, b+14)))
        l = mesh_obj('leaves', V, F, m, False); l.matrix_world = M; shade_only(l); return o, l
    return o, None

# ------------------------------------------------------------------ materials
def paper(name='l-paper', hex_='#F8F6F0', low='#EEEAE0', through=.0, scale=1., rough=.9):
    """Heavy cotton paper: fibres and tooth. through: how much light comes through a sheet."""
    m, k = fresh(name, hex_, rough=rough, spec=.14)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; s = scale; f1 = noise(mapping(P, (1.*s, .16*s, 1.*s)), 7., 5, .7); f2 = noise(mapping(P, (.16*s, 1.*s, .3*s)), 8., 5, .7); t = noise(P, 11.*s, 6, .72); h = M('ADD', M('MULTIPLY', t, .6), M('MULTIPLY', M('ADD', f1, f2), .35)); c = mix_(rng(h, .4, .85, 0, 1, True), low, hex_); K_(c, b.inputs['Base Color']); K_(bump(h, .5, .05/s), b.inputs['Normal'])
    if through:
        nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def ink_blue(name='l-ink', hex_='#1C55EE', rough=.26, coat_=.6): return principled(name, hex_, rough=rough, coat=coat_, coat_rough=.08, spec=.5)
def walnut(name='l-walnut', a='#7A4A2A', b_='#3B1F10', axis=0, rough=.34, s=1.):
    """Oiled walnut: cathedral grain, dark pores, a soft sheen with hand marks in it."""
    m, k = fresh(name, a, rough=rough, coat=.35, coat_rough=.18)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; q = [1.*s]*3; q[axis] = .05*s; g1 = noise(mapping(P, tuple(q)), .22, 7, .6, 1.6); g2 = noise(mapping(P, tuple(q)), 1.6, 5, .66, .5); q2 = [1.*s]*3; q2[axis] = .035*s; pore = noise(mapping(P, tuple(q2)), 9., 3, .6); hand = noise(P, .05, 6, .62)
    c = mix_(rng(g1, .34, .66, 0, 1, True), b_, a); c = mix_(M('MULTIPLY', rng(g2, .45, .7, 0, 1, True), .55), c, '#9A6238'); c = mix_(M('MULTIPLY', rng(pore, .58, .70, 0, 1, True), .7), c, '#241108'); K_(c, b.inputs['Base Color']); K_(rng(hand, .35, .65, rough-.10, rough+.16), b.inputs['Roughness']); K_(rng(hand, .35, .65, .10, .34), b.inputs['Coat Roughness']); K_(bump(M('SUBTRACT', M('MULTIPLY', g2, .3), rng(pore, .58, .70, 0, 1, True)), .22, .03), b.inputs['Normal']); return m

# ------------------------------------------------------------------ the line
class Line:
    """One blue line along a path. It grows: at frame f it reaches from tail(f) to head(f), measured along the path in cm, and its end is round.
    P: points (n, 3). r: half its width, a number or a function of the length. flat: height against width (1 a round cord, small = ink lying on a surface)."""
    def __init__(s, name, P, r, mat, F, head, tail=None, flat=1., seg=16, step=None, up=(0, 0, 1), sink=0., parent=None):
        r0 = r if callable(r) else (lambda u: np.full(np.shape(u), float(r))); P, u = along(P, step or .5); s.P, s.u, s.L = P, u, u[-1]; up = np.asarray(up, float); n = len(u); a = np.linspace(0, 2*math.pi, seg, endpoint=False); T = np.gradient(P, u, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        def pose_(q): return np.stack([np.interp(q, u, P[:, i]) for i in range(3)], 1), np.stack([np.interp(q, u, T[:, i]) for i in range(3)], 1)
        def shape(h, t):
            m = n+12; base = np.linspace(0, 1, m); R = float(np.max(r0(np.array([h])))); q = np.clip(u, t, h); e = h-R*(1-np.sin(np.linspace(0, math.pi/2, 12))) if h-t > R else np.linspace(t, h, 12); q = np.sort(np.concatenate([np.minimum(q, max(h-R, t)), e])); c, d = pose_(q); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; x = np.cross(d, up); x /= np.maximum(np.linalg.norm(x, axis=1), 1e-9)[:, None]; z = np.cross(x, d); w = r0(q)*np.sqrt(np.clip(1-np.clip((q-(h-R))/R, 0, 1)**2, 0, 1)) if h > t+1e-6 else np.zeros(m); w = w*np.sqrt(np.clip(1-np.clip(1-(q-t)/R, 0, 1)**2, 0, 1)) if s.round_tail else w
            return (c[:, None]+w[:, None, None]*(np.cos(a)[None, :, None]*x[:, None]+(np.sin(a)*flat)[None, :, None]*z[:, None])-sink*z[:, None]).reshape(-1, 3)
        s.round_tail = tail is not None; tail = tail or (lambda f: 0.); FR = list(F); S = [shape(max(min(head(f), s.L), tail(f)+1e-4), max(tail(f), 0.)) for f in FR]; m = n+12; Q = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(m-1) for j in range(seg)]; s.o = mesh_obj(name, S[0], Q, mat, True, parent)
        if len(FR) > 1 and max(np.abs(v-S[0]).max() for v in S) > 1e-6: shape_anim(s.o, FR, S)
    def at(s, d): return np.array([np.interp(d, s.u, s.P[:, i]) for i in range(3)])
def bez(*K, n=60):
    """A smooth path through points (Catmull-Rom, centripetal)."""
    K = np.array(K, float); K = np.vstack([2*K[0]-K[1], K, 2*K[-1]-K[-2]]); out = []
    for i in range(1, len(K)-2):
        p0, p1, p2, p3 = K[i-1:i+3]; t0 = 0.; t1 = t0+np.linalg.norm(p1-p0)**.5; t2 = t1+np.linalg.norm(p2-p1)**.5; t3 = t2+np.linalg.norm(p3-p2)**.5; t = np.linspace(t1, t2, n, endpoint=False)[:, None]; A1 = (t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1; A2 = (t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2; A3 = (t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3; B1 = (t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2 = (t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    return np.vstack(out+[K[-2:-1]])
def ribbon(name, P, w, mat, z=.02, parent=None, off=0.):
    """A flat line of width w on the floor through points (n, 2)."""
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); L_, R_ = P+n*(off+w/2), P+n*(off-w/2); k = len(P); return mesh_obj(name, [(*p, z) for p in np.vstack([L_, R_])], [(i, k+i, k+i+1, i+1) for i in range(k-1)], mat, False, parent)
def track(f, K, i): return float(spline(f, [(k[0], k[i]) for k in K]))
def path_cam(K, focus=None):
    """Camera keys [(t, loc, at, roll, lens, fstop[, focus distance or point]), ...] on smooth paths."""
    def fn(t): v = {n: spline(t, [(k[0], np.atleast_1d(np.array(k[i], float))) for k in K]) for i, n in ((1, 'loc'), (2, 'at'), (3, 'roll'), (4, 'lens'), (5, 'fstop'))}; o = dict(loc=tuple(v['loc']), at=tuple(v['at']), roll=float(v['roll'][0]), lens=float(v['lens'][0]), fstop=float(v['fstop'][0])); o['focus'] = tuple(spline(t, [(k[0], np.array(k[6], float)) for k in K])) if len(K[0]) > 6 else o['at']; return o
    return fn

def cut_sheet(name, outer, holes, th, mats, rim=1, parent=None):
    """A sheet of card standing in the x-z plane, thickness th towards +y, with holes cut through. The cut edges get material number rim."""
    from mathutils.geometry import delaunay_2d_cdt as cdt
    L_ = [np.asarray(outer, float)]+[np.asarray(h, float) for h in holes]; V = [Vector(p) for q in L_ for p in q]; F, b = [], 0
    for q in L_: F.append(tuple(range(b, b+len(q)))); b += len(q)
    v, _, f, *_ = cdt(V, [], F, 3, 1e-5); v = np.array([p[:] for p in v]); n = len(v); A2 = lambda t: sum(v[t[i]][0]*v[t[(i+1) % 3]][1]-v[t[(i+1) % 3]][0]*v[t[i]][1] for i in range(3)); f = [tuple(t) if A2(t) > 0 else tuple(t)[::-1] for t in f]
    P = [(x, 0, z) for x, z in v]+[(x, th, z) for x, z in v]; Q = [t for t in f]+[tuple(i+n for i in t[::-1]) for t in f]; MI = [0]*len(Q); E = {}
    for t in f:
        for i in range(3): E[t[i], t[(i+1) % 3]] = 1
    for (i, j) in E:
        if (j, i) not in E: Q.append((j, i, i+n, j+n)); MI.append(rim)
    o = mesh_obj(name, P, Q, mats, False, parent); o.data.polygons.foreach_set('material_index', MI); return o
def offset(P, d):
    """An open line of points (n, 2) moved sideways by d (left of its direction), corners mitred."""
    P = np.asarray(P, float); e = np.diff(P, axis=0); e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); m = np.vstack([n[:1], n[:-1]+n[1:], n[-1:]]); m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]; c = np.r_[1., np.clip((m[1:-1]*n[1:]).sum(1), .35, 1), 1.]; return P+m*(d/c)[:, None]

def bake_vis(o, F, vis):
    """Show or hide an object per frame."""
    act = o.animation_data.action if o.animation_data and o.animation_data.action else None
    from remember.rig import _bag, curve
    curve(act or _bag(o), o, 'hide_render', 0, list(F), [0. if v else 1. for v in vis], True)
def cam_matrix(k):
    """Where the camera of a pose dict stands and looks (same rule as rig.Cam)."""
    l, a = Vector(k['loc']), Vector(k['at']); q = (facing(a-l, k['up']) if 'up' in k else (a-l).to_track_quat('-Z', 'Y')) @ Quaternion((0, 0, 1), math.radians(k.get('roll', 0))); return Matrix.LocRotScale(l, q, Vector((1, 1, 1)))
def whip(k, a, b=0.):
    """The same pose with the head turned: a degrees to the left, b up. For whip pans over a cut."""
    if not a and not b: return k
    M = cam_matrix(k); l = Vector(k['loc']); d = Vector(k['at'])-l; fo = k.get('focus', k['at']); fd = fo if isinstance(fo, (int, float)) else abs((M.inverted() @ Vector(fo)).z); u = M.to_3x3() @ Vector((0, 1, 0)); r = M.to_3x3() @ Vector((1, 0, 0)); R = Matrix.Rotation(math.radians(a), 3, u) @ Matrix.Rotation(math.radians(b), 3, r); return dict(k, at=tuple(l+R @ d), up=tuple(R @ u), roll=0., focus=float(fd))
def before_lens(o, F, cam, way):
    """Hang an object in front of the lens: way(f) -> (x, y, depth, turn in degrees), x and y as part of half the picture's width and height."""
    M = []
    for f in F: k = cam(f); x, y, z, t = way(f); h = z*18/k['lens']; M.append(cam_matrix(k) @ Matrix.Translation((x*h*9/16, y*h, -z)) @ Matrix.Rotation(math.radians(t), 4, 'Z'))
    bake(o, F, M)

# ---- the lens is held by a hand, and it feels every hit
import remember.rig as _rig
HITS = ((108, .75), (162, .22), (254, .95), (312, .65), (320, .8), (330, .9), (335, .8), (340, 1.25), (434, .8), (480, .22), (490, .28), (500, .36), (510, 1.15), (520, .5), (561, .45), (572, .30))          # global frame, degrees
def shake(f):
    """Right, up and roll in degrees: a slow breath, and a knock that dies in half a beat. Nothing while the message is typed."""
    q = smooth(ramp(f, 22, 34)); n = lambda s, *w: sum(a*math.sin(2*math.pi*h*f/24.+s*7.1+i*2.3) for i, (a, h) in enumerate(w)); x, y, r = n(1, (.13, .43), (.07, 1.07), (.03, 2.9)), n(2, (.12, .37), (.07, 1.21), (.035, 3.3)), n(3, (.16, .29), (.07, .83)); x, y, r = x*q, y*q, r*q
    for i, (h, a) in enumerate(HITS):
        d = f-h
        if 0 <= d < 14: k = 2.*a*math.exp(-d/2.6); y += k*math.cos(d*2.35); x += .45*k*math.sin(d*2.0+.6)*(1 if i % 2 else -1); r += .55*k*math.cos(d*1.8+.4)*(-1 if i % 2 else 1)
    return x, y, r
def Cam(cam, fn, frames):
    def g(f):
        k = dict(fn(f)); x, y, r = shake(f); L, A = Vector(k['loc']), Vector(k['at']); d = A-L
        if 'up' in k: u0 = Vector(k['up'])
        else: u0 = Vector((0, 0, 1))
        s_ = d.cross(u0)
        if s_.length < 1e-3*d.length: s_ = Vector((1, 0, 0))
        s_.normalize(); u = s_.cross(d).normalized(); ro = math.radians(k.get('roll', 0)); c, n = math.cos(ro), math.sin(ro); rt, up_ = s_*c+u*n, u*c-s_*n; k.setdefault('focus', k['at']); k['at'] = tuple(A+(rt*math.tan(math.radians(x))+up_*math.tan(math.radians(y)))*d.length); k['roll'] = k.get('roll', 0)+r; return k
    Cam.last = g; return _rig.Cam(cam, g, frames)                                            # last: the way of the lens as a function, also for frames that are not rendered (ten/late/hide.py)
