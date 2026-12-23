"""Shared by the sets of "Handled.": the lens that is pinned to a handle, and the handles. 1 unit = 1 cm.
Every handle is a bar with two ends. pin() solves the camera so that these two ends land on two given points of the picture: x 330 and 750, y 760 at every cut. What is free (height of the lens round the bar, focal length) may go on moving while the bar stands still in the picture."""
from ten.kit import *
from ten.film import E as _E
CX, CY, LEN = 540., 760., 420.
def pin(E1, E2, el=0., lens=50., cx=CX, cy=CY, n=LEN, roll=0., yaw=0., fstop=8., focus=0., up=(0, 0, 1)):
    """E1 (left) and E2 (right end) in the world -> a camera pose in which they lie n pixels apart round (cx, cy), turned by roll degrees (anticlockwise). el: the lens stands so many degrees above the bar. yaw: it stands to the right of it. focus: so many cm behind the bar."""
    a, b = Vector(E1), Vector(E2); L_ = (b-a).length; a_ = (b-a)/L_; m = (a+b)/2; f = 1920*lens/36.; D = L_*f/n; d0 = Vector(up).cross(a_).normalized(); u0 = a_.cross(d0); e = math.radians(el); d = d0*math.cos(e)-u0*math.sin(e); u = a_.cross(d); r = a_
    if yaw: R = Matrix.Rotation(math.radians(yaw), 3, u); d = R @ d; r = R @ r
    if roll: R = Matrix.Rotation(math.radians(-roll), 3, d) if False else Matrix.Rotation(math.radians(roll), 3, d); r, u = R @ r, R @ u
    loc = m-d*D-r*((cx-540)/f*D)-u*((960-cy)/f*D); return dict(loc=tuple(loc), at=tuple(loc+d*D), up=tuple(u), lens=lens, fstop=fstop, focus=D+focus)
KEYS = ('el', 'lens', 'cx', 'cy', 'n', 'roll', 'yaw', 'fstop', 'focus'); BASE = dict(el=0., lens=50., cx=CX, cy=CY, n=LEN, roll=0., yaw=0., fstop=8., focus=0.)
def pins(K):
    """K: [(t, dict of what differs from the match), ...] -> t -> the values between, on smooth paths. What a key leaves out keeps the value of the match, but el and lens, fstop, focus keep the last one given."""
    out, last = [], dict(BASE)
    for t, k in K: last = {**BASE, **{q: last[q] for q in ('el', 'lens', 'fstop', 'focus')}, **k}; out.append((t, np.array([float(last[q]) for q in KEYS])))
    return lambda t: dict(zip(KEYS, map(float, spline(t, out))))
def pinned(cam, FR, T_, K, ends):
    """Hangs the camera on the bar. ends(t) -> its two ends at that moment."""
    P = pins(K); Cam(cam, lambda f: pin(*ends(T_(f)), **P(T_(f))), FR); return P
def hold(H, n=2, back_=5):
    """Time stands still for n frames at H and has caught up after back_ more."""
    return lambda t: t if t <= H else H+.02*(t-H) if t <= H+n else t if t >= H+n+back_ else mix(H+.02*n, H+n+back_, smooth((t-H-n)/back_)*.5+.5*(t-H-n)/back_)
def on_plane(k, x, y, y0=0.):
    """Where the point x, y of the picture lies on the wall Y = y0."""
    M = cam_matrix(k); f = 1920*k['lens']/36.; d = M.to_3x3() @ Vector(((x-540)/f, (960-y)/f, -1.)); l = Vector(k['loc']); return l+d*((y0-l.y)/d.y)
def bar(L_, r, mat, parent=None, belly=.0, name='bar', seg=72, end=.35):
    """The grip: a turned bar along x from 0 to L_, soft ends, a little thicker in the middle if belly."""
    P = [(0, 0)]; e = r*end
    for a in np.linspace(0, math.pi/2, 9): P.append((r-e+e*math.sin(a), e-e*math.cos(a)))
    for u in np.linspace(0, 1, 26)[1:-1]: P.append((r+belly*math.sin(math.pi*u), e+(L_-2*e)*u))
    for a in np.linspace(math.pi/2, 0, 9): P.append((r-e+e*math.sin(a), L_-e+e*math.cos(a)))
    P.append((0, L_)); o = lathe(name, P, mat, seg, parent); o.rotation_euler = (0, math.pi/2, 0); return o
def quad(name, V, mat, parent=None): return mesh_obj(name, V, [(0, 1, 2, 3)], mat, False, parent)
def wall_y(y, mat, s=400., z=0., name='wall'): return quad(name, [(-s, y, z-s), (s, y, z-s), (s, y, z+s), (-s, y, z+s)], mat)
def gold(): return brass('d-brass', '#F4C062', .17)
def gloss_blue(name='d-blue', hex_='#1C55EE', rough=.30, co=.75): return principled(name, hex_, rough=rough, coat=co, coat_rough=.05, spec=.45)
class _Id: M = Matrix.Identity(4)
def shine(loc, to, w, h, k=3., hex_='#FFFFFF', soft=.28): return mirror(_Id, loc, to, w, h, k, hex_, soft)          # a bright card that only metal and glass can see
def vtube(name, P, r, mat, seg=18, cap=4, parent=None):
    """A tube whose radius changes along the path (r: one number per point)."""
    P = np.asarray(P, float); r = np.maximum(np.asarray(r, float), 1e-3); V, F = tube_mesh(P, 1., seg, cap); V = np.array(V); n = (len(V)-2)//seg-2*cap
    if n != len(P): raise ValueError('points of a vtube lie too close')
    ix = np.r_[np.zeros(cap, int), np.arange(n), np.full(cap, n-1)]; ix = np.r_[np.repeat(ix, seg), 0, n-1]; return mesh_obj(name, P[ix]+(V-P[ix])*r[ix][:, None], F, mat, True, parent)
def glass(name='i-glass'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, g, x, f, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (.80, .90, 1., 1); g.inputs['Roughness'].default_value = .03; f.inputs[0].default_value = 1.55; K(f.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
