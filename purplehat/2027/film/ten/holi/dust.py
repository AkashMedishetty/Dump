"""Brings the powder of powder.py into a set: a sheet before the lens for what flies in front of a thing, one behind it, a sheet between sun and set for the shadow, and the stain it leaves."""
from ten.kit import *
from ten.holi import powder as PW
BLU, WHI, IND, YEL, RED, GRE = range(6); HEX = ('#1F5BEA', '#F6F5F1', '#2A0D6E', '#FFB100', '#EE2E1C', '#0B9E55')
PAL = np.float32([lin(h) for h in ('#1C58F2', '#F7F6F3', '#2D1083', '#FFD000', '#E4142A', '#0A9F52')])
FEW = float(os.environ.get('FEW', 1))                                                      # FEW=.3: fewer grains for quick looks
def _img(name, w, h):
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
def _sheet(name, mats, parent=None):
    o = mesh_obj(name, [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], mats, False, parent); u = o.data.uv_layers.new(name='uv'); e = .01; u.data.foreach_set('uv', [-e, -e, 1+e, -e, 1+e, 1+e, -e, 1+e]); return o
def _glass(name, a, b):
    """What the powder sends to the lens (a) is added, what is behind it comes through the open part (b)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o, ad, tr = N('ShaderNodeOutputMaterial'), N('ShaderNodeAddShader'), N('ShaderNodeBsdfTransparent'); t = N('ShaderNodeTexImage'); t.image = b; t.extension = 'EXTEND'; K(t.outputs[0], tr.inputs[0]); K(tr.outputs[0], ad.inputs[1])
    if a: e, s = N('ShaderNodeEmission'), N('ShaderNodeTexImage'); s.image = a; s.extension = 'EXTEND'; K(s.outputs[0], e.inputs[0]); K(e.outputs[0], ad.inputs[0])
    K(ad.outputs[0], o.inputs['Surface']); return m
def _put(im, A):
    h, w = A.shape[:2]; q = np.ones((h, w, 4), np.float32); q[..., :3] = A[::-1] if A.ndim == 3 else A[::-1, :, None]; im.pixels.foreach_set(q.ravel()); im.update()
def thinner(k, least=.4):
    """A cloud that goes: fewer grains only down to `least`, then the ones that stay get fainter. Never single flakes."""
    k = max(k, 1e-3); n = max(k, least); return n, n/k
class Dust:
    """what(f) -> list of (Cloud, time in s, 4 x 4 matrix or None, colours: {old: new} or None, share of the grains 0..1, how much of the cloud they stand for); rate(f): seconds of the throw that pass in one frame. split(f): the point whose depth divides front from back."""
    def __init__(s, cam, sun_, what, split=None, near=None, rate=None, body=3., shade=True, thin=1., floor=None, clear=6., **k):
        s.cam, s.what, s.split, s.near, s.k, s.body, s.shade = cam, what, split, near, k, body, shade; s.thin, s.floor, s.clear = thin, floor, clear; r = bpy.context.scene.render; p = r.resolution_percentage/100; s.w, s.h = int(r.resolution_x*p), int(r.resolution_y*p); s.sun = Vector(sun_['dir']); s.sheets = []
        for n in ('front', 'back') if split else ('front',):
            a, b = _img('d-%s-a' % n, s.w, s.h), _img('d-%s-b' % n, s.w, s.h); o = _sheet('d-'+n, _glass('d-'+n, a, b), cam); o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; s.sheets.append((o, a, b))
        s.li = 900; s.sh = _img('d-shade', s.li, s.li); s.so = _sheet('d-shade', _glass('d-shade', None, s.sh)); s.so.visible_camera = s.so.visible_diffuse = s.so.visible_glossy = s.so.visible_transmission = False
    def pose(s, f):
        sc = bpy.context.scene; q = math.floor(f); sc.frame_set(q, subframe=f-q); M = s.cam.matrix_world.inverted(); return np.array(M), s.cam.data.lens
    def _grains(s, f):
        P, C = [], []; s.wt = []
        for c, t, M, cm, *few in s.what(f):
            if t is None: continue
            keep = c.live(t); n = int(len(keep)*FEW*(few[0] if few else 1)); s.wt.append(few[1] if len(few) > 1 else 1.); keep = keep.copy(); keep[n:] = False; p = c.at(t)[keep]; k = c.col[keep]
            if M is not None: M = np.float32(np.array(M)); p = p@M[:3, :3].T+M[:3, 3]
            if cm: q = np.arange(256, dtype=np.uint8); q[list(cm)] = list(cm.values()); k = q[k]
            P.append((p, keep)); C.append(k)
        return P, C
    def __call__(s, f):
        (V0, _), (V1, _) = s.pose(f-.25), s.pose(f+.25); bpy.context.scene.frame_set(f); L = s.cam.data.lens; A0, C = s._grains(f); hide = not C or sum(map(len, C)) < 50
        for o, *_ in s.sheets: o.hide_render = hide
        s.so.hide_render = hide or not s.shade
        if hide: return
        on = [i for i, c in enumerate(s.what(f)) if c[1] is not None]; A1, _ = s.one(f+.25, on); A0_, _ = s.one(f-.25, on); K = [a[1] for a in A0]; P0 = np.concatenate([a[k] for a, k in zip(A0_, K)]); P1 = np.concatenate([a[k] for a, k in zip(A1, K)]); V = np.array(s.cam.matrix_world.inverted()); foc = L/36.*s.h; sp = 1e9
        z = lambda p: -(V@np.r_[np.array(p, float), 1])[2]
        if s.split: sp = z(s.split(f))
        k = {**s.k, **(dict(body=s.body) if not callable(s.body) else dict(body=s.body(f)))}; few = max(1e-3, FEW); ms = np.concatenate([np.full(len(k_), 1./w_, np.float32) for k_, w_ in zip(C, s.wt)]) if max(s.wt) < 1 or min(s.wt) < 1 else None
        if s.thin < 1 or s.floor is not None:
            ms = np.ones(len(P0), np.float32) if ms is None else ms; zz = -(P0@np.float32(V[2, :3])+V[2, 3]); ms[zz < sp] *= s.thin
            if s.floor is not None: ms[P0[:, 2] < s.floor] = 0
        (A, T, B, TB), (I, F, mid, size) = PW.draw(P0, P1, np.concatenate(C), PAL, V0, V1, foc, s.w, s.h, s.sun, split=sp, light=s.li, seed=f, mass=ms, ref=2.6e6*FEW, **k)
        zz = -(P0[::199]@np.float32(V[2, :3])+V[2, 3]); zz = zz[zz > 0]; d0 = float(np.percentile(zz, 4)) if len(zz) else 50.; d1 = float(np.percentile(zz, 60)) if len(zz) else 60.
        depths = [max(d0 if s.split is None else max(min(d0, sp-.5), sp-s.clear) if s.near is None else s.near(f), .5), min(max(d1, sp+.8), sp+s.clear)]
        for (o, a, b), (X, Y), d in zip(s.sheets, ((A, T), (B, TB)), depths): _put(a, X); _put(b, Y); hh = d*36/L*1.02; o.matrix_basis = Matrix.LocRotScale(Vector((0, 0, -d)), None, Vector((hh*s.w/s.h, hh, 1)))
        if s.shade: e = np.minimum(1, np.minimum(np.arange(s.li), np.arange(s.li)[::-1])/(.07*s.li)); _put(s.sh, np.exp(-I*e*e[:, None])[::-1]); c = Vector(F.T@np.float32(mid)); s.so.matrix_world = Matrix.Translation(c) @ Matrix([[*F[:, i], 0] for i in range(3)]+[[0, 0, 0, 1]]) @ Matrix.Diagonal((size*1.02, size*1.02, 1, 1))
        bpy.context.view_layer.update()
    def one(s, f, on):
        """All grains of a moment, before those that lie or have gone are left out."""
        P = []
        for i, (c, t, M, cm, *few) in enumerate(s.what(f)):
            if i not in on: continue
            p = c.at(max(t or 0., 0.))
            if M is not None: M = np.float32(np.array(M)); p = p@M[:3, :3].T+M[:3, 3]
            P.append(p)
        return P, None
def stain(c, t, axes, lo, hi, res=512, k=1.4, blur=1.2, dens=1.):
    """How much of a surface is covered by what stuck to it until t: a picture (rows from below) over lo..hi in the two axes."""
    from scipy.ndimage import gaussian_filter as gf
    q = (c.S >= 0) & (c.S <= t); T = min(t, (c.n-1)*c.dt); p = c.at(T)[q][:, axes]; H, *_ = np.histogram2d(p[:, 1], p[:, 0], res, ((lo[1], hi[1]), (lo[0], hi[0]))); H = H*(3e6/len(c.S))*(res/512)**2*dens; return 1-np.exp(-k*(gf(H, blur)*.6+gf(H, blur*5)*.6)*.12)
