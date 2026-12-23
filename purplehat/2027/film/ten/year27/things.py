"""What all sets of "Which week is yours?" share: the four digits, always at the same place in the picture, and the lens that circles round them.
Layout: pixels of the 1080 x 1920 picture, measured from the point O (540, 770); x to the right, y up. A set chooses how many pixels one centimetre has."""
from ten.kit import *
from ten.year27.edit import END
FACE_ = 'AnekLatin-ExpandedExtraBold'; OX, OY = 540, 770; U = 400/1312.; GAPY = 44                     # U: pixels per font unit, so a digit is 400 px high
X_0 = -425-66*U; BASE = (GAPY/2, -GAPY/2-400)                                                     # pen start of both rows; the two baselines
def _glyph(ch, n=14):
    """Outlines of a digit in font units: [(points (n, 2), is a hole), ...]."""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = TTFont('/opt/phe/ttf/%s.ttf' % FACE_); gs = f.getGlyphSet(); g = gs[f.getBestCmap()[ord(ch)]]; p = DecomposingRecordingPen(gs); g.draw(p); C, cur = [], []
    for op, a in p.value:
        if op == 'moveTo': cur = [np.array(a[0], float)]
        elif op == 'lineTo': cur.append(np.array(a[0], float))
        elif op == 'qCurveTo':
            q = [np.array(x, float) for x in a]; p0 = cur[-1]
            for i in range(len(q)-1):
                c = q[i]; e = q[-1] if i == len(q)-2 else (q[i]+q[i+1])/2
                for t in np.linspace(0, 1, n//2+1)[1:]: cur.append((1-t)**2*p0+2*t*(1-t)*c+t*t*e)
                p0 = e
        elif op == 'curveTo':
            p0, (a1, a2, a3) = cur[-1], [np.array(x, float) for x in a]
            for t in np.linspace(0, 1, n+1)[1:]: cur.append((1-t)**3*p0+3*t*(1-t)**2*a1+3*t*t*(1-t)*a2+t**3*a3)
        elif op in ('closePath', 'endPath'):
            P = np.array(cur); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .5]; P = P[keep]
            if np.linalg.norm(P[0]-P[-1]) < .5: P = P[:-1]
            C.append(P)
    ar = lambda P: .5*np.sum(P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]); s = np.sign(ar(max(C, key=lambda P: abs(ar(P))))); return [(P if ar(P) > 0 else P[::-1], np.sign(ar(P)) != s) for P in C], g.width
GL = {c: _glyph(c) for c in '0267'}
def place_(ch, row, col): return np.array([X_0+(GL['2'][1]*U if col else 0), BASE[row]])
PLACES = (('2', 0, 0), ('0', 0, 1), ('2', 1, 0), ('7', 1, 1))
def outlines(last='7'):
    """[(digit, [(points in layout px, hole)], ...)] of the four digits."""
    out = []
    for ch, r, c in PLACES: ch = last if (r, c) == (1, 1) else ch; o = place_(ch, r, c); out.append((ch, [(P*U+o, h) for P, h in GL[ch][0]]))
    return out
def raster(res=1., w=1080, h=1920, last='7', ss=2):
    """The digits as a picture (h, w), 0..1, first row on top, res pixels to a layout px, O at (OX, OY)."""
    W_, H_ = int(w*res*ss), int(h*res*ss); im = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(im); k = res*ss
    for ch, L_ in outlines(last):
        for P, hole in sorted(L_, key=lambda q: q[1]): d.polygon([((OX+x)*k, (OY-y)*k) for x, y in P], fill=0 if hole else 255)
    return np.asarray(im.resize((int(w*res), int(h*res)), Image.BOX), np.float32)/255
_D = {}
def dist(P, last='7'):
    """Signed distance (px) of layout points to the edge of the digits: positive inside."""
    from scipy.ndimage import distance_transform_edt as edt
    if last not in _D: from scipy.ndimage import gaussian_filter; m = _big(last); _D[last] = gaussian_filter((edt(m)-edt(~m))*2., .7)
    from scipy.ndimage import map_coordinates
    P = np.atleast_2d(P); return map_coordinates(_D[last].astype(np.float32), [(1500-P[:, 1])/2-.5, (P[:, 0]+1200)/2-.5], order=1, mode='nearest')
def _big(last):
    im = Image.new('L', (1200, 1500), 0); d = ImageDraw.Draw(im)
    for ch, L_ in outlines(last):
        for P, hole in sorted(L_, key=lambda q: q[1]): d.polygon([((x+1200)/2, (1500-y)/2) for x, y in P], fill=0 if hole else 255)
    return np.asarray(im) > 128
def solid_digit(name, L_, k, depth, bevel, mat, parent=None, res=1):
    """One digit as a solid with round edges, in the x-z plane, from its outlines in layout px; k: cm to a px. Front at y = -depth/2."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth/2-bevel; c.bevel_depth = bevel; c.bevel_resolution = 4; c.offset = -bevel; c.resolution_u = res
    for P, _ in L_:
        s = c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u = True
        for p, (x, y) in zip(s.points, P): p.co = (x*k, y*k, 0, 1)
    c.materials.append(mat); o = link(bpy.data.objects.new(name, c), parent); o.rotation_euler = (math.pi/2, 0, 0); return o
def smooth_by_angle(o, deg=35):
    """Curve to mesh, round where it is round, crisp where there is an edge."""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = link(bpy.data.objects.new(o.name, me), o.parent); q.matrix_basis = o.matrix_basis.copy(); bpy.data.objects.remove(o); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(deg)); return q
def cloth(rings, step, keep):
    """Triangles over the inside of rings (layout px), with a hexagonal grid of inner points step apart. keep(points) -> which triangles' middles belong. Returns points (n, 2), triangles."""
    from mathutils.geometry import delaunay_2d_cdt as cdt
    R_ = []
    for P in rings: P = np.vstack([P, P[:1]]); Q, _ = along(P, step); R_.append(Q[:-1])
    A = np.vstack(R_); lo, hi = A.min(0), A.max(0); x, y = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step*.866)); x[1::2] += step/2; G_ = np.stack([x.ravel(), y.ravel()], 1); from scipy.spatial import cKDTree; G_ = G_[cKDTree(A).query(G_)[0] > step*.6]; G_ = G_[keep(G_)]; E, b = [], 0
    for q in R_: n = len(q); E += [(b+i, b+(i+1) % n) for i in range(n)]; b += n
    V = np.vstack([A, G_]); v, _, f, *_ = cdt([Vector(p) for p in V], E, [], 0, 1e-4); v = np.array([p[:] for p in v]); f = np.array([t for t in f if len(t) == 3]); f = f[keep(v[f].mean(1))]; c = v[f]; a = (c[:, 1, 0]-c[:, 0, 0])*(c[:, 2, 1]-c[:, 0, 1])-(c[:, 1, 1]-c[:, 0, 1])*(c[:, 2, 0]-c[:, 0, 0]); f[a < 0] = f[a < 0][:, ::-1]; return v, f

# ------------------------------------------------------------------ the lens: it circles round the digits, a half turn to a month, fastest through the cuts
def turn(f):
    """Phase of the circle (radians) at a global frame. Months begin at 60 + 48 n; the film closes after 744 frames = 15.5 months, so the whole runs 8 full circles."""
    u = (f-60)/48.; n = math.floor(u); q = u-n; e = q-.62*math.sin(2*math.pi*q)*-1/(2*math.pi)*1.; return math.pi*(16/15.5)*(n+e)
def lens_at(f, amp=(25., 14.), size=1.):
    """(azimuth, elevation, roll in degrees, distance factor) at frame f: wide at the cuts, calmer in the middle of the month."""
    if f >= 732: f -= 744                                                                      # after the last cut the lens is already on its way into frame 0
    u = ((f-60)/48.) % 1.; k = .5+.5*math.cos(2*math.pi*u); a = (.52+.48*k)*size; th = turn(f)+.9; return amp[0]*a*math.cos(th), amp[1]*a*math.sin(th), 3.2*a*math.sin(th+.6), 1.-.06*(1-k)
class Lens:
    """k: centimetres of the set to one px of the layout. lens: mm. The plane of the digits faces the direction n (towards the camera), up is up. O is the origin unless at is given."""
    def __init__(s, k, lens=50, n=(0, -1, 0), up=(0, 0, 1), at=(0, 0, 0), fstop=8., size=1., amp=(25., 14.), focus=None):
        s.k, s.lens, s.at, s.fstop, s.size, s.amp, s.fo = k, lens, Vector(at), fstop, size, amp, focus; s.D = 1920*k*lens/36.; s.n = Vector(n).normalized(); s.r = Vector(up).cross(s.n).normalized(); s.u = s.n.cross(s.r)
    def pose(s, f):
        a, e, r, d = lens_at(f, s.amp, s.size); a, e = math.radians(a), math.radians(e); q = s.n*math.cos(a)*math.cos(e)+s.r*math.sin(a)*math.cos(e)+s.u*math.sin(e); return dict(loc=tuple(s.at+q*s.D*d), at=tuple(s.at), up=tuple(s.u), roll=r, lens=s.lens, fstop=s.fstop, focus=tuple(s.fo) if s.fo is not None else tuple(s.at))
    def go(s, cam, F, fn=None):
        cam.data.shift_y = -(960-OY)/1920.; Cam(cam, fn or s.pose, F)
    def base(s):
        """The still pose in the middle: from here the layout is exact."""
        return dict(loc=tuple(s.at+s.n*s.D), at=tuple(s.at), up=tuple(s.u), roll=0., lens=s.lens)
    def ground(s, P, z=0., nrm=(0, 0, 1)):
        """Layout points (n, 2) -> where they lie on the plane through (0, 0, z) with this normal, seen from the still pose."""
        P = np.atleast_2d(P); c = np.array(s.at+s.n*s.D); r, u, n = map(np.array, (s.r, s.u, s.n)); d = P[:, :1]*s.k*r+P[:, 1:]*s.k*u-s.D*n; N_ = np.array(nrm, float); t = ((np.array([0, 0, z])-c)@N_)/(d@N_); return c+d*t[:, None]
def field(step, X=(-640, 640), Y=(-1250, 860), hexa=True, jit=0., seed=1):
    """An even field of layout points over the whole picture and a margin."""
    x, y = np.meshgrid(np.arange(X[0], X[1], step), np.arange(Y[0], Y[1], step*(.866 if hexa else 1)));
    if hexa: x[1::2] += step/2
    P = np.stack([x.ravel(), y.ravel()], 1); return P+np.random.default_rng(seed).uniform(-jit, jit, P.shape)*step
def wall(y, mat, s=400): return mesh_obj('wall', [(-s, y, -s), (s, y, -s), (s, y, s), (-s, y, s)], [(0, 1, 2, 3)], mat, False)
def noise1(t, s=0.): return math.sin(t*.9+s)*.5+math.sin(t*2.13+s*1.7)*.3+math.sin(t*3.7+s*.6)*.2
def backdrop(y, top, low, size, z0=0., z1=1., streaks=0., k=1.):
    """The sky as a lit picture far behind, seen only by the lens: from low (z0) to top (z1), with fair-weather wisps."""
    m = bpy.data.materials.new('y-sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc, sp, mr, mx, e, o = [N('ShaderNode'+q) for q in ('TexCoord', 'SeparateXYZ', 'MapRange', 'Mix', 'Emission', 'OutputMaterial')]; mx.data_type = 'RGBA'; K(tc.outputs['Object'], sp.inputs[0]); K(sp.outputs[2], mr.inputs[0]); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value, mr.inputs[2].default_value = z0, z1; K(mr.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (*lin(low), 1); mx.inputs[7].default_value = (*lin(top), 1); c = mx.outputs[2]
    if streaks:
        mp, no, r2, m2 = N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); m2.data_type = 'RGBA'; K(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (.9/size, 1., 2.6/size); mp.inputs['Rotation'].default_value = (0, .35, 0); K(mp.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value = 3.2; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .62; no.inputs['Distortion'].default_value = .5; K(no.outputs[0], r2.inputs[0]); r2.inputs[1].default_value, r2.inputs[2].default_value, r2.inputs[4].default_value = .50, .82, streaks; K(r2.outputs[0], m2.inputs['Factor']); K(c, m2.inputs[6]); m2.inputs[7].default_value = (1, 1, 1, 1); c = m2.outputs[2]
    K(c, e.inputs[0]); e.inputs[1].default_value = k; K(e.outputs[0], o.inputs[0]); w = mesh_obj('sky', [(-size, y, -size), (size, y, -size), (size, y, size), (-size, y, size)], [(0, 1, 2, 3)], m, False); w.visible_diffuse = w.visible_shadow = False; return w
def through(name, hex_, glow_hex, share, rough=.7, spec=.2, weave_=0.):
    """Thin cloth or petal: part of the light goes through."""
    m, k = fresh(name, hex_, rough=rough, spec=spec)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin(glow_hex), 1); mx.inputs[0].default_value = share; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    if weave_:                                                                               # ripstop: a square net of thicker threads
        sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['UV'], sp.inputs[0]); ln = [M('GREATER_THAN', M('FLOORED_MODULO', M('DIVIDE', sp.outputs[i], weave_), 1.), .86) for i in (0, 1)]; K_(mix_(M('MULTIPLY', M('MAXIMUM', ln[0], ln[1]), .5), hex_, '#B9C8EE'), b.inputs['Base Color']); K_(bump(M('MAXIMUM', ln[0], ln[1]), .3, .05), b.inputs['Normal'])
    return m
def link_out(o):
    """Keep only the mesh of an object, for many copies."""
    me = o.data; bpy.data.objects.remove(o); return me
def tri(name, V, T, mat, uv=None, parent=None, smooth=True):
    o = mesh_obj(name, V, T, mat, smooth, parent); uv is not None and uvs(o, uv); return o
def painted(name, a, y, half_w, z0, z1, k=1., seen=True):
    """A painted picture (h, w, 3) in linear light, first row on top, as a lit wall at y from z0 to z1: only the lens (and glass) sees it."""
    h, w_ = a.shape[:2]; im = bpy.data.images.new(name, w_, h, alpha=False, float_buffer=True, is_data=True); q = np.ones((h, w_, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, e, o = N('ShaderNodeTexImage'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); t.image = im; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; K(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = k; K(e.outputs[0], o.inputs[0])
    p = mesh_obj(name, [(-half_w, y, z0), (half_w, y, z0), (half_w, y, z1), (-half_w, y, z1)], [(0, 1, 2, 3)], m, False); u = p.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); p.visible_diffuse = p.visible_shadow = False; return p, im
LIN = lambda h: np.array(lin(h), np.float32)
def fbm(x, s=0, o=6): return sum(np.interp(x*2**i+i*17.3+s*31.7, np.arange(4096), np.random.default_rng(s*9+i).uniform(-1, 1, 4096))*.55**i for i in range(o))
def level(d, px=2., last='7', least=40.):
    """Closed lines (layout px) at the distance d from the edge of the digits (positive: inside), smooth and without folds."""
    from skimage.measure import find_contours; from scipy.ndimage import gaussian_filter
    dist([0, 0], last); D = gaussian_filter(_D[last], 1.); out = []
    for c in find_contours(D, d):
        if len(c) > 12 and np.hypot(*(c[0]-c[-1])) < 2: P = np.stack([c[:, 1]*2-1200+1, 1500-c[:, 0]*2-1], 1)[:-1]; out.append(along(np.vstack([P, P[:1]]), 6.)[0][:-1])
    return [P for P in out if np.linalg.norm(np.diff(P, axis=0), axis=1).sum() > least]
