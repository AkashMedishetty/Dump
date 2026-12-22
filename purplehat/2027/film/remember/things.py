"""Everything in the hall, life size (1 unit = 1 cm), each on its own part of the PhE mark:
badges = P, carpet = h stem, cable = h arch, sign = E top bar, queue = E bowl; tray of chai = P dot, cable reel = h dot, the chair = E dot.
Two casts, one geometry: white things in the blue hall, indigo things in the white hall. The three dots are electric blue in both.
Each thing has a rest state that completes the mark, and a pose function a shot can drive per frame."""
import math, numpy as np, bpy
from mathutils import Matrix, Vector, Quaternion
from phe3d.core import *
from remember.floor import *
from remember.hall import coat, nodes, quiet
from kill_the_lights.plate import node_kit
rng_ = np.random.default_rng
DEEP = '#1B0850'                                                                              # indigo paint, mixed darker so that in full sun it photographs as #2A0D6E

from remember.hall import SUNLIT
def cast(colour):
    """Materials by role. 'main' is the colour of the strokes, 'on' is what is printed on them."""
    b = colour == 'blue'; w, i = ('#F6F7FA', DEEP); main, on = (w, i) if b else (i, w); n = '-'+colour
    return dict(colour=colour, main=coat('t-main'+n, main, .42, .06, spec=.5 if b else .25), gloss=coat('t-gloss'+n, main, .30, .05, spec=.5 if b else .3), on=principled('t-on'+n, on, rough=.55, spec=.2), blue=coat('t-blue'+n, BLUE if b else SUNLIT, .34, .06, spec=.5 if b else .08), blueg=coat('t-blueg'+n, BLUE if b else SUNLIT, .36, .05, spec=.35 if b else .06), white=coat('t-white', w, .34, .06), ink=principled('t-ink', DEEP, rough=.6, spec=.15), wpaint=principled('t-wpaint', '#FFFFFF', rough=.5, spec=.3), steel=anodised('t-steel', '#D3D6DE', rough=.24, wear=.10, scale=.5, metal=1., streak=(1, 9, 1), bump=.02), band=coat('t-band'+n, BLUE if b else DEEP, .34, .06, spec=.5 if b else .3), rubber=coat('t-rubber'+n, main, .50, .16, spec=.35 if b else .22, scale=3.), foot=principled('t-foot', '#15161C', rough=.6), brass=principled('t-brass', '#C99A4B', rough=.24, metal=1.), china=principled('t-china', '#FBFBFC', rough=.14, coat=.6, coat_rough=.04, spec=.5), chai=chai_mat(), pile=pile('t-pile'+n, main), weave=weave('t-weave'+n, main), belt=weave('t-belt'+n, main, .16))

CHAI = ('#A46C38', '#BE8A54', '#DDB98C')                                                     # the tea, its skin, its froth
def chai_mat(name='t-chai'):
    """Irani chai: boiled milk and tea, opaque and tan, a paler skin on top and a ring of fine froth where it meets the cup."""
    m = principled(name, '#A9713C', rough=.13, spec=.45, coat=.35, coat_rough=.03)
    if m.get('done'): return m
    b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); fr = rng(M('ADD', r, M('MULTIPLY', noise(P, 1.7, 5, .6), .55)), 3.42, 3.72, 0, .8, True); sk = rng(noise(P, .55, 5, .62, .8), .42, .66, 0, .35, True); c = mix_(sk, CHAI[0], CHAI[1]); c = mix_(fr, c, CHAI[2]); K_(c, b.inputs['Base Color']); K_(rng(fr, 0, .8, .12, .5), b.inputs['Roughness']); m['done'] = 1; return m
def pile(name, hex_):
    """Exhibition carpet: short needle-felt, ribbed along the roll."""
    dark = hex_ == DEEP; m = principled(name, hex_, rough=1., spec=.04, sheen=.0 if dark else .35, sheen_tint='#FFFFFF')
    if m.get('done'): return m
    b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeUVMap').outputs[0]; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); rib = M('ABSOLUTE', M('SINE', M('MULTIPLY', sp.outputs[0], 3.6))); fz = noise(P, 9., 5, .75); tuft = noise(P, 2.6, 4, .7); walk = noise(P, .06, 5, .6); d = '#CDD2DE' if not dark else '#0F0433'
    k = M('ADD', M('ADD', M('MULTIPLY', rib, .22), M('MULTIPLY', fz, .55)), M('MULTIPLY', tuft, .35)); K_(mix_(rng(k, .38, .74, 0, 1, True), d, hex_), b.inputs['Base Color']); K_(bump(M('ADD', M('ADD', M('MULTIPLY', rib, .30), M('MULTIPLY', fz, .9)), M('ADD', M('MULTIPLY', tuft, .8), M('MULTIPLY', walk, .5))), .8, .20), b.inputs['Normal']); m['done'] = 1; return m
def weave(name, hex_, pitch=.22):
    """Webbing: a flat diagonal rib in the normal and a hair of sheen."""
    m = principled(name, hex_, rough=.62, spec=.25, sheen=.2, sheen_tint='#FFFFFF')
    if m.get('done'): return m
    b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeUVMap').outputs[0]; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); k = 2*math.pi/pitch; h = M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', sp.outputs[0], sp.outputs[1]), k)), M('SINE', M('MULTIPLY', M('SUBTRACT', sp.outputs[0], sp.outputs[1]), k))); K_(bump(h, .5, .04), b.inputs['Normal']); m['done'] = 1; return m

def turned(name, prof, mat, seg=96, n=3, **k):
    """A lathe with its corners rounded off (n passes of cutting them), for turned metal and porcelain seen close."""
    P = np.array(prof, float)
    for _ in range(n): P = np.vstack([P[:1], np.stack([.75*P[:-1]+.25*P[1:], .25*P[:-1]+.75*P[1:]], 1).reshape(-1, 2)[1:-1], P[-1:]])
    return lathe(name, [tuple(q) for q in P], mat, seg, **k)

# ------------------------------------------------------------------ meshes that change shape, with true motion blur
def shape_anim(ob, frames, shapes):
    """One shape key per frame, cross-faded linearly, so the blur between two frames is the real path. Keys that do not change are skipped."""
    from remember.rig import curve, _bag
    me = ob.data; ob.shape_key_add(name='b'); S = [np.asarray(s, np.float32) for s in shapes]; me.vertices.foreach_set('co', S[0].reshape(-1)); me.shape_keys.key_blocks[0].data.foreach_set('co', S[0].reshape(-1)); kd = me.shape_keys; kd.use_relative = True; act = _bag(kd); fr = list(frames); last = S[0]; used = [0]
    for k in range(1, len(S)):
        if np.abs(S[k]-last).max() > 1e-4: used.append(k); last = S[k]
    used = sorted(set(used+[k-1 for k in used if k]))
    for a, k in enumerate(used):
        if a == 0 and k == 0: continue
        key = ob.shape_key_add(name='k%d' % k); key.data.foreach_set('co', S[k].reshape(-1)); key.slider_min = 0; pr = fr[used[a-1]] if a else fr[0]-1; f0 = fr[k]; nx = fr[used[a+1]] if a+1 < len(used) else None; X, Y = [pr, f0], [0., 1.]
        if nx is not None: X.append(nx); Y.append(0.)
        curve(act, kd, 'key_blocks["%s"].value' % key.name, 0, X, Y)
    return ob
def uvs(ob, UV):
    """UV: one (u, v) per vertex, in centimetres."""
    me = ob.data; l = me.uv_layers.new(name='uv'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(UV, np.float32)[idx].reshape(-1)); return ob
def grid(n, m): q = np.arange(n*m).reshape(n, m); return np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4)
def rounded(w, h, r, n=8):
    """Rounded rectangle, counter-clockwise, centred on x, standing on y = 0."""
    P = []
    for cx, cy, a0 in ((w/2-r, r, -90), (w/2-r, h-r, 0), (-w/2+r, h-r, 90), (-w/2+r, r, 180)): P += [(cx+r*math.cos(math.radians(a0+90*k/n)), cy+r*math.sin(math.radians(a0+90*k/n))) for k in range(n+1)]
    return P
def plate(P, t, b=.05):
    """Flat plate from an outline, thickness t along z (0 to t), edges eased by b. Returns verts, faces."""
    P = np.asarray(P, float); m = len(P); c = P.mean(0); d = np.roll(P, -1, 0)-np.roll(P, 1, 0); nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; I = P-nn*b; R = [(I, 0), (P, b), (P, t-b), (I, t)]; V = np.vstack([np.c_[q, np.full(m, z)] for q, z in R]); F = [(a*m+i, a*m+(i+1) % m, (a+1)*m+(i+1) % m, (a+1)*m+i) for a in range(3) for i in range(m)]; return V, F+[tuple(range(m-1, -1, -1)), tuple(range(3*m, 4*m))]
def band(name, id_, th, mat, h=None, nw=9):
    """The exact stroke, round ends included, as a thin slab lying on the floor."""
    u, q, t, n = path(id_); h = h or W/2; L_ = u[-1]; a = np.linspace(0, math.pi/2, 22); sg = np.r_[-h*np.cos(a)[:-1], np.arange(0, L_, 2.), L_+h*np.sin(a)]; hw = np.sqrt(np.maximum(h*h-np.maximum(np.maximum(-sg, sg-L_), 0)**2, 1e-6)); P = np.array([at(id_, x)[0] for x in sg]); A = np.array([at(id_, x)[1] for x in sg]); N_ = np.stack([-np.sin(A), np.cos(A)], 1); w = np.linspace(-1, 1, nw); T_ = P[:, None]+(hw[:, None]*w[None])[..., None]*N_[:, None]; k = len(sg)*nw; V = np.concatenate([np.c_[T_.reshape(-1, 2), np.full(k, th)], np.c_[T_.reshape(-1, 2), np.zeros(k)]]); F = grid(len(sg), nw); e = lambda i, j: i*nw+j; rim = [(e(i, 0), e(i+1, 0), e(i+1, 0)+k, e(i, 0)+k) for i in range(len(sg)-1)]+[(e(i, nw-1), e(i, nw-1)+k, e(i+1, nw-1)+k, e(i+1, nw-1)) for i in range(len(sg)-1)]; o = mesh_obj(name, V, [tuple(f) for f in F]+rim, mat); uv = np.stack([(hw[:, None]*w[None]).reshape(-1), np.repeat(sg, nw)], 1); return uvs(o, np.vstack([uv, uv]))
def inst(name, me, parent=None): return link(bpy.data.objects.new(name, me), parent)

# ------------------------------------------------------------------ P: the badges, a domino run in four lanes
BW, BH, BT, LANE, GAP = 10.6, 14.6, .42, 11.5, 7.4
ROLE = ['Delegate', 'Speaker', 'Delegate', 'Crew', 'Delegate', 'Faculty', 'Delegate', 'Guest', 'Delegate', 'Press', 'Delegate', 'Volunteer']
NAME = ['Ananya', 'Dr. Rahul', 'Farah', 'Kiran', 'Dr. Meera', 'Imran', 'Divya', 'Joseph', 'Dr. Lakshmi', 'Arjun', 'Zoya', 'Dr. Vikram', 'Nisha', 'Samuel', 'Dr. Priya', 'Omar', 'Tara', 'Dev', 'Dr. Asha', 'Naveen', 'Leela', 'Dr. Yusuf', 'Ritu', 'Sanjay']
class Badges:
    """s.n badges. set(phi) wants one angle per badge: 90 stands, REST lies on its neighbour. s.s is the distance of each along the run."""
    REST = 3.2
    def __init__(s, C, names=24):
        s.C = C; u, q, t, n = path('P'); L_ = u[-1]; s.items = []; k = 0; tm = []
        V, F = plate(rounded(BW, BH, 1.0), BT, .06); s.me = []
        for j in range(names):                                                              # one mesh per name: card, blue band, slot, name, role
            me = bpy.data.meshes.new('badge%d' % j); parts = [(V, F, 0)]; band = [(x, y) for x, y in rounded(BW-.02, BH-.01, 1.0) if y > 7.3]; y0 = BH-3.5; bp = [(-BW/2+.01, y0), (BW/2-.01, y0)]+[p for p in band if p[1] >= y0]
            for z, nz in ((BT+.012, 1), (-.012, -1)): parts.append((np.array([(x, y, z) for x, y in bp]), [tuple(range(len(bp)))[::nz]], 1))
            sl = [(x*1.0, y+BH-1.55) for x, y in rounded(2.6, .72, .35, 6)]; parts += [(np.array([(x, y, z) for x, y in sl]), [tuple(range(len(sl)))[::nz]], 3) for z, nz in ((BT+.02, 1), (-.02, -1))]
            for body, size, yy, mi in ((NAME[j % len(NAME)], 2.25, 9.15, 2), (ROLE[j % len(ROLE)], 1.12, 6.2, 2)):
                o = text(body, size, None, (0, yy, BT+.02), align='CENTER', face='AnekLatin-ExpandedSemiBold' if size > 2 else 'AnekLatin-ExpandedMedium'); bpy.context.view_layer.update(); fit = min(1., 9.1/max(o.dimensions.x, 1e-3)); o.data.size = size*fit; bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); vv = np.array([v.co[:] for v in ev.vertices])+np.array([0, yy, BT+.02]); ff = [tuple(p.vertices) for p in ev.polygons]; parts.append((vv, ff, mi)); back = vv*np.array([-1, 1, 1]); back[:, 2] = -.02; parts.append((back, [f[::-1] for f in ff], mi)); bpy.data.objects.remove(o)
            VV, FF, MI, b = [], [], [], 0
            for v, f, mi in parts: VV.append(v); FF += [tuple(i+b for i in x) for x in f]; MI += [mi]*len(f); b += len(v)
            me.from_pydata(np.vstack(VV).tolist(), [], FF); me.update(); [me.materials.append(C[x]) for x in ('gloss', 'band', 'on', 'foot')]; me.polygons.foreach_set('material_index', MI); s.me.append(me)
        r = rng_(3); lanes = [(-1.5+a)*LANE for a in range(4)]
        for a, off in enumerate(lanes):
            pad = math.sqrt(max(0, (W/2)**2-(abs(off)+BW/2)**2)) if abs(off)+BW/2 < W/2 else 0.; z = -pad+.3
            while z < L_+pad-BH*.55:
                p, ang = at('P', z, off); c = np.interp(z, u, np.gradient(np.unwrap(np.arctan2(t[:, 1], t[:, 0])), u)); s.items.append((p[0], p[1], ang, z, a, (7*int(z/GAP)+5*a+(int(z/GAP)//24)*3) % names)); k += 1; z += GAP/max(.45, 1-c*off)                     # same gap on the ground in every lane
        s.s = np.array([i[3] for i in s.items]); s.lane = np.array([i[4] for i in s.items]); s.n = len(s.items); s.ob = [inst('b', s.me[i[5]]) for i in s.items]; s.jit = r.normal(0, 1, (s.n, 3)); s.base = [Matrix.Translation((x+.10*j[0], y+.10*j[1], .02)) @ Matrix.Rotation(ang-math.pi/2+.012*j[2], 4, 'Z') for (x, y, ang, *_), j in zip(s.items, s.jit)]; s.set(np.full(s.n, s.REST))
    def mat(s, i, phi): return s.base[i] @ Matrix.Rotation(math.radians(phi), 4, 'X')                       # falls forward along the run, face up
    def set(s, phi):
        for i, o in enumerate(s.ob): o.matrix_basis = s.mat(i, phi[i])
    def bake(s, frames, fn):
        """fn(f) -> angles for all badges (degrees)."""
        from remember.rig import bake
        A = np.array([fn(f) for f in frames])
        for i, o in enumerate(s.ob): bake(o, frames, [s.mat(i, a) for a in A[:, i]])
    def fall(s, front, reach=34., lag=1.6):
        """The wave: front is how far along the run (cm) the push has come. Cards ahead stand, cards behind lie."""
        d = np.clip((front-s.s-lag*s.jit[:, 0]*.6)/reach, 0, 1); return 90-(90-s.REST)*d**1.9

# ------------------------------------------------------------------ h stem: the carpet
class Carpet:
    """A runner with a round end, unrolling down the stem. set(x): how many cm lie flat (0 = a fat roll at the top, s.L = all down)."""
    T, CORE = .62, 4.2
    def __init__(s, C, NW=15):
        s.C = C; u, q, t, n = path('h-stem'); s.q0, s.d, s.nn = q[0]-t[0]*W/2, t[0], n[0]; s.L = u[-1]+W; s.w = np.linspace(-1, 1, NW); s.sg = np.r_[W/2*(1-np.cos(np.linspace(0, math.pi/2, 20)))[:-1], np.arange(W/2, s.L-W/2, 1.15), s.L-W/2+W/2*np.sin(np.linspace(0, math.pi/2, 20))]; s.hw = np.sqrt(np.maximum((W/2)**2-np.maximum(np.maximum(W/2-s.sg, s.sg-(s.L-W/2)), 0)**2, 1e-4)); n_, m_ = len(s.sg), NW; F = grid(n_, m_); k = n_*m_; F2 = F[:, ::-1]+k; rim = []; e = lambda i, j: i*m_+j
        for i in range(n_-1): rim += [(e(i, 0), e(i, 0)+k, e(i+1, 0)+k, e(i+1, 0)), (e(i, m_-1), e(i+1, m_-1), e(i+1, m_-1)+k, e(i, m_-1)+k)]
        for j in range(m_-1): rim += [(e(0, j), e(0, j+1), e(0, j+1)+k, e(0, j)+k), (e(n_-1, j), e(n_-1, j)+k, e(n_-1, j+1)+k, e(n_-1, j+1))]
        s.ob = mesh_obj('carpet', s.verts(s.L), [tuple(f) for f in np.vstack([F, F2])]+rim, C['pile']); uv = np.stack([np.repeat(s.w[None], n_, 0)*s.hw[:, None], np.repeat(s.sg[:, None], m_, 1)], -1).reshape(-1, 2); uvs(s.ob, np.vstack([uv, uv]))
    def radius(s, x): return math.sqrt(s.CORE**2+s.T*max(0., s.L-x)/math.pi)
    def verts(s, x, lift=0.):
        """The strip's top and underside when x cm are down: flat up to x, then an Archimedean roll."""
        T, sg = s.T, s.sg; r0 = s.radius(x); rest = np.maximum(sg-x, 0); r = np.sqrt(np.maximum(r0**2-T*rest/math.pi, s.CORE**2*.9)); th = 2*math.pi*(r0-r)/T; flat = sg <= x; cx, cz = x, r0+.02+lift
        out = []
        for side in (1, 0):                                                                    # 1: the face that ends up on top (inside of the roll)
            rr = r-(T if side else 0.); X = np.where(flat, sg, cx+rr*np.sin(th)); Z = np.where(flat, T if side else 0., cz-rr*np.cos(th))+.02; P = s.q0[None]+X[:, None]*s.d[None]; hw = s.hw[:, None]*s.w[None]; V = np.stack([P[:, 0:1]+hw*s.nn[0], P[:, 1:2]+hw*s.nn[1], np.repeat(Z[:, None], len(s.w), 1)], -1); out.append(V.reshape(-1, 3))
        return np.vstack(out)
    def bake(s, frames, fn): shape_anim(s.ob, frames, [s.verts(*np.atleast_1d(fn(f))) for f in frames])
    def head(s, x): p = s.q0+s.d*x; return Vector((p[0], p[1], s.radius(x)))
    def core(s, over=5.):
        """The cardboard tube inside the roll, its own object with its axis along x: place it with head(x), turn it about x. It is hollow, a lens can go through it."""
        m = coat('t-card', '#C9A77C', .75, .20, spec=.15); r, t_, l = s.CORE-.75, .55, W/2+over; o = lathe('core', [(r, -l), (r, l), (r+t_, l), (r+t_, -l), (r, -l)], m, 96); e = empty('core'); o.parent = e; o.rotation_euler = (0, math.pi/2, 0); return e

# ------------------------------------------------------------------ h arch: the cable
class Cable:
    """Twelve cables side by side round the bend, each led by its plug. set by how far each plug has run (cm)."""
    N, R = 12, 1.62
    def __init__(s, C, turn=True):
        s.C = C; u, q, t, n = path('h-arch'); s.u = u; s.off = (np.arange(s.N)-(s.N-1)/2)*(W/s.N); s.P = []; s.ob = []; s.plug = []
        for o in s.off:                                                                         # from the reel, up over the arch, into the stem
            cap = math.sqrt(max(0, (W/2-s.R)**2-o*o)); P = (q+n*o)[::-1]; e = q[-1]+t[-1]*cap+n[-1]*o; P = np.vstack([e, P]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s.P.append((d, P)); cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); k = np.linspace(0, d[-1], 260); sp.points.add(259); xy = np.stack([np.interp(k, d, P[:, 0]), np.interp(k, d, P[:, 1])], 1); sp.points.foreach_set('co', np.c_[xy, np.full(260, s.R+.02), np.ones(260)].reshape(-1).astype(np.float32)); cu.bevel_depth = s.R; cu.bevel_resolution = 7; cu.use_fill_caps = True; cu.materials.append(C['rubber']); cu.bevel_factor_mapping_end = 'SPLINE'; sp.use_smooth = True; s.ob.append(link(bpy.data.objects.new('cable', cu)))
        for i in range(s.N): s.plug.append(s.make_plug())
        s.len = np.array([d[-1] for d, P in s.P]); s.set(s.len)
    def make_plug(s):
        C, e = s.C, empty('plug'); R = s.R; prof = [(0, 0), (R*1.02, 0), (R*1.02, 1.2), (R*1.10, 1.5), (R*1.10, 5.4), (R*1.0, 5.8), (R*.86, 6.0), (R*.86, 8.4), (R*.78, 8.6), (R*.60, 8.6), (R*.60, 7.4), (0, 7.4)]; o = lathe('body', prof, C['blue'], 40, parent=e); o.rotation_euler = (0, math.pi/2, 0); r2 = lathe('ring', [(R*1.12, 3.0), (R*1.17, 3.1), (R*1.17, 3.7), (R*1.12, 3.8)], C['white'], 40, parent=e); r2.rotation_euler = (0, math.pi/2, 0)
        for a in range(3): w = 2*math.pi*a/3+.5; p = lathe('pin', [(0, 8.3), (.22, 8.3), (.24, 8.2), (.24, 7.3)], C['brass'], 14, parent=e); p.rotation_euler = (0, math.pi/2, 0); p.location = (0, R*.33*math.cos(w), R*.33*math.sin(w))
        for a in range(4): l = lathe('grip', [(R*1.04, -1.1*a-.3), (R*1.13-.06*a, -1.1*a-.45), (R*1.13-.06*a, -1.1*a-.95), (R*1.04, -1.1*a-1.1)], C['blue'], 36, parent=e); l.rotation_euler = (0, math.pi/2, 0)
        return e
    def pt(s, i, x): d, P = s.P[i]; x0 = min(max(x, 0), d[-1]); p = np.array([np.interp(x0, d, P[:, 0]), np.interp(x0, d, P[:, 1])]); e = min(max(x, 1.), d[-1]-1.); q = np.array([np.interp(e+1, d, P[:, 0])-np.interp(e-1, d, P[:, 0]), np.interp(e+1, d, P[:, 1])-np.interp(e-1, d, P[:, 1])]); a = math.atan2(q[1], q[0]); return p+(x-x0)*np.array([math.cos(a), math.sin(a)]), a
    def pmat(s, i, x, z=0., show=True): p, a = s.pt(i, x-7.); return Matrix.Translation((p[0], p[1], s.R*1.0+.05+z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(1. if show else 1e-3, 4)
    def set(s, x, plugs=False):
        for i, o in enumerate(s.ob): o.data.bevel_factor_end = max(1e-3, min(1, x[i]/s.len[i])); s.plug[i].matrix_basis = s.pmat(i, x[i], 0, plugs)
    def bake(s, frames, fn, plugs=True):
        """fn(f) -> how far each of the twelve has run."""
        from remember.rig import bake, bake_value
        A = np.array([fn(f) for f in frames])
        for i, o in enumerate(s.ob): bake_value(o.data, 'bevel_factor_end', frames, np.clip(A[:, i]/s.len[i], 1e-3, 1)); bake(s.plug[i], frames, [s.pmat(i, x, 0, plugs) for x in A[:, i]])

# ------------------------------------------------------------------ E top bar: the sign
class Sign:
    """A direction sign, 2.4 m. Local x runs along the board, the face is +z. set(matrix). At rest it lies on the bar, face up."""
    def __init__(s, C):
        s.C = C; u, q, t, n = path('E-top'); s.l = u[-1]+W; s.t = 3.2; c = (q[0]+q[-1])/2; s.root = empty('sign'); P = rounded(s.l, W, W/2-.01, 24); V, F = plate(P, s.t, .35); V[:, 1] -= W/2; s.board = mesh_obj('board', V, F, C['main'], smooth=False, parent=s.root); m = s.board.modifiers.new('n', 'WEIGHTED_NORMAL'); s.board.data.polygons.foreach_set('use_smooth', [True]*len(F)); s.rest = Matrix.Translation((c[0], c[1], .02)); x0, x1, h, z = -s.l/2+26, s.l/2-19, 4.3, s.t+.03; a = 16.5; s.arrow = []
        g = h*math.sqrt(2); pts = [(x0, -h), (x1-2*g-.0-h+h, -h), (x1-a-g+0., -a+g-0.), (x1-a, -a), (x1, 0), (x1-a, a), (x1-a-g, a-g), (x1-2*g, h), (x0, h)]; tri = [(0, 1, 7), (0, 7, 8), (1, 2, 3), (1, 3, 4), (1, 4, 7), (7, 4, 5), (7, 5, 6)]
        for zz, sg in ((z, 1), (-.03, -1)): s.arrow.append(mesh_obj('arrow', [(x, y*sg, zz) for x, y in pts], [f[::sg] for f in tri], C['on'], smooth=False, parent=s.root))
        s.set(s.rest)
    def set(s, M): s.root.matrix_basis = M
    def bake(s, frames, fn):
        from remember.rig import bake
        bake(s.root, frames, [fn(f) for f in frames])

# ------------------------------------------------------------------ E bowl: the queue
class Queue:
    """Belt posts down the middle of the lane, belts between them. set(k): how far each belt is pulled out (0 in its cassette, 1 clipped to the next post)."""
    H, N = 96., 9
    def __init__(s, C, lane=True):
        s.C = C; u, q, t, n = path('E-bowl'); L_ = u[-1]; s.L = L_; s.at = np.linspace(0, L_, s.N); s.posts = []; s.root = []
        if lane: s.lane = band('lane', 'E-bowl', .35, C['pile'])
        prof = [(0, 2.6), (3.2, 2.6), (4.2, 2.3), (15.4, 1.3), (16.6, 1.0), (17., .5), (17., 0)]; me = None; s.p = [at('E-bowl', x)[0] for x in s.at]; s.a = [at('E-bowl', x)[1] for x in s.at]
        for (x, y), a in zip(s.p, s.a):
            e = empty('post', (x, y, .37)); e.rotation_euler = (0, 0, a); lathe('base', prof, C['gloss'], 72, parent=e); lathe('tube', [(3.2, 2.4), (3.2, s.H-9.5), (3.35, s.H-9.4)], C['steel'], 48, parent=e); lathe('head', [(3.9, s.H-9.6), (4.1, s.H-9.3), (4.1, s.H-.9), (3.8, s.H-.35), (2.2, s.H-.1), (0, s.H)], C['gloss'], 56, parent=e); rbox('slot', .5, 1.5, 6.4, .15, C['foot'], loc=(4.0, 0, s.H-5.1), parent=e); s.root.append(e)
        s.belt = []
        for i in range(s.N-1):
            a, b = np.array(s.p[i]), np.array(s.p[i+1]); d = (b-a)/np.linalg.norm(b-a); a, b = a+d*4.2, b-d*4.2; n_ = 40; o = mesh_obj('belt', s.strip(a, b, 1., n_), [tuple(f) for f in grid(n_, 5)], C['belt']); uu = np.repeat(np.linspace(0, np.linalg.norm(b-a), n_)[:, None], 5, 1); vv = np.repeat(np.linspace(-2.6, 2.6, 5)[None], n_, 0); uvs(o, np.stack([uu, vv], -1).reshape(-1, 2)); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .16; so.offset = 0; clip = rbox('clip', 1.5, 1.6, 6.6, .3, C['foot']); s.belt.append((o, clip, a, b)); clip.matrix_basis = s.clip(i, 1.)
    def strip(s, a, b, k, n=40, wob=0., ph=0.):
        k = max(k, .012); x = np.linspace(0, 1, n); L_ = np.linalg.norm(b-a); d = (b-a)/L_; nn = np.array([-d[1], d[0]]); P = a[None]+(x*k*L_)[:, None]*d; sag = 1.5*k*k*np.sin(math.pi*x); w = wob*np.sin(math.pi*x)*np.sin(9*x+ph); z = s.H-5.1+.37; V = np.zeros((n, 5, 3)); y = np.linspace(-2.6, 2.6, 5)
        for j in range(5): V[:, j, 0] = P[:, 0]+nn[0]*w*(1+.25*y[j]/2.6); V[:, j, 1] = P[:, 1]+nn[1]*w*(1+.25*y[j]/2.6); V[:, j, 2] = z+y[j]-sag
        return V.reshape(-1, 3)
    def clip(s, i, k): a, b = s.belt[i][2:]; d = b-a; p = a+d*max(k, .012); return Matrix.Translation((p[0], p[1], s.H-4.73)) @ Matrix.Rotation(math.atan2(d[1], d[0]), 4, 'Z')
    def bake(s, frames, fn, wob=None):
        """fn(f) -> how far each belt is out. wob(f) -> sideways flutter in cm for each."""
        from remember.rig import bake
        A = np.array([fn(f) for f in frames]); Wb = np.array([wob(f) for f in frames]) if wob else np.zeros_like(A)
        for i, (o, c, a, b) in enumerate(s.belt): shape_anim(o, frames, [s.strip(a, b, k, 40, w, f*1.9) for k, w, f in zip(A[:, i], Wb[:, i], frames)]); bake(c, frames, [s.clip(i, k) for k in A[:, i]])

# ------------------------------------------------------------------ P dot: the tray of chai
class Tray:
    """Seven small cups of Irani chai on a round blue tray. Cups can walk (dx, dy), tilt and hop."""
    R = RD
    def __init__(s, C, h=3.2, cups=None):
        cups = C['colour'] == 'blue' if cups is None else cups                                # by the time the hall is white the chai is gone: an empty blue tray
        s.C = C; x, y = DOT['P']; s.root = empty('tray', (x, y, 0)); r = s.R; s.z = .85; lathe('tray', [(0, .85), (r-1.7, .85), (r-1.2, 1.1), (r-.55, h-.15), (r-.25, h), (r, h-.12), (r, h-.4), (r-.6, .9), (r-1.2, .1), (r-2., 0), (0, 0)], C['blueg'], 144, parent=s.root); s.home = [(0., 0.)]+[(15.2*math.cos(a), 15.2*math.sin(a)) for a in np.radians(np.arange(6)*60+30)]; s.cups = []
        for i, (cx, cy) in enumerate(s.home if cups else []):
            e = empty('cup', (cx, cy, s.z), s.root); rc, hc = 3.9, 5.6; lathe('cup', [(0, .35), (1.9, .35), (2.0, 0), (2.35, 0), (2.5, .3), (3.1, 1.5), (3.6, 3.3), (rc, hc-.12), (rc-.05, hc), (rc-.18, hc-.02), (rc-.30, hc-.3), (3.32, 3.3), (2.8, 1.6), (1.8, .75), (0, .7)], C['china'], 72, parent=e); z = hc-1.05; n = 44; m = 72; R_ = 3.60; rr = R_*np.linspace(0, 1, n)[1:]; a = 2*math.pi*np.arange(m)/m; V = [(0, 0, z)]+[(q*math.cos(b), q*math.sin(b), z) for q in rr for b in a]; F = [(0, 1+k, 1+(k+1) % m) for k in range(m)]+[(1+j*m+k, 1+(j+1)*m+k, 1+(j+1)*m+(k+1) % m, 1+j*m+(k+1) % m) for j in range(n-2) for k in range(m)]; tea = mesh_obj('chai', V, F, C['chai'], parent=e)
            pts = [(3.35+.0, 0, 4.4), (4.6, 0, 4.7), (5.5, 0, 4.0), (5.55, 0, 2.9), (4.7, 0, 1.9), (3.05, 0, 1.6)]; from scipy.interpolate import CubicSpline as CS; k = np.arange(6); hp = CS(k, np.array(pts))(np.linspace(0, 5, 40)); ho = tube('handle', hp, .34, C['china'], 16, 4, parent=e); ho.rotation_euler = (0, 0, i*1.3+.4); s.cups.append((e, tea, np.array(V)))
    def spun(s, th, a, z=0.):
        """The tray rocking on its rim like a dropped coin: th is the tilt, a where the low point is (both radians)."""
        x, y = DOT['P']; r = s.R; ax = Vector((-math.sin(a), math.cos(a), 0)); return Matrix.Translation((x, y, z+r*math.sin(th))) @ Matrix.Rotation(th, 4, ax)
    def ripple(s, V, amp, ph, lam=.62, decay=.35):
        """One ring running out from the middle: ph in cm from the centre."""
        r = np.hypot(V[:, 0], V[:, 1]); W_ = V.copy(); W_[:, 2] += amp*np.sin(2*math.pi*(r-ph)/lam)*np.exp(-((r-ph)/decay)**2/2); return W_

# ------------------------------------------------------------------ h dot: the cable reel, with an old tumbler switch in the middle
class Reel:
    """Blue cable reel lying flat; in its hub a round porcelain switch with a brass lever. lever(a): -1 on, 1 off."""
    def __init__(s, C):
        s.C = C; x, y = DOT['h']; s.root = empty('reel', (x, y, 0)); r = RD; z = 11.; s.z = z; s.spin = empty('spin', parent=s.root); lathe('drum', [(0, z-.9), (r*.30, z-.9), (r*.33, z-.6), (r*.35, z-.05), (r*.37, z), (r-1.1, z), (r-.35, z+.28), (r, z-.05), (r, z-.75), (r-.8, z-1.1), (r*.55, z-1.1), (r*.55, 1.1), (r-.8, 1.1), (r, .8), (r, .1), (r-.3, 0), (0, 0)], C['blue'], 144, parent=s.spin)
        for a in range(6): w = math.radians(60*a+30); lathe('bolt', [(0, .5), (.7, .5), (.85, .35), (.85, 0)], C['steel'], 6 if False else 24, parent=s.spin, loc=(r*.80*math.cos(w), r*.80*math.sin(w), z))
        s.sw = empty('switch', (0, 0, z-.9), s.root); turned('base', [(0, 1.9), (2.0, 1.9), (2.4, 1.75), (4.6, 1.35), (5.6, .9), (6.0, .3), (6.0, 0)], C['china'], 120, parent=s.sw); turned('collar', [(0, 2.35), (1.0, 2.35), (1.55, 2.25), (1.75, 2.0), (1.75, 1.7)], C['brass'], 72, parent=s.sw); s.pivot = empty('pivot', (0, 0, 1.95), s.sw); turned('lever', [(0, 3.7), (.32, 3.66), (.56, 3.45), (.62, 3.1), (.52, 2.7), (.34, 2.2), (.27, .2), (.27, 0)], C['brass'], 40, parent=s.pivot)
        for sx in (-1, 1): turned('screw', [(0, .22), (.42, .2), (.5, .05), (.5, 0)], C['brass'], 28, parent=s.sw, loc=(sx*3.9, 0, 1.42))
        s.lever(-1)
    def lever(s, a): s.pivot.rotation_euler = (math.radians(27*a), 0, 0)
    def bake(s, frames, fn, spin=None):
        from remember.rig import bake
        bake(s.pivot, frames, [Matrix.Translation((0, 0, 1.95)) @ Matrix.Rotation(math.radians(27*fn(f)), 4, 'X') for f in frames])
        if spin: bake(s.spin, frames, [Matrix.Rotation(spin(f), 4, 'Z') for f in frames])
