"""The hero: a white cabin suitcase. Ribbed polycarbonate shell in two halves, a zip between them, four twin wheels that turn after the way they go, a chrome handle, a blue tag. 1 unit = 1 cm. It looks along +y; the handle is at its back."""
from ten.kit import *
W, D, H, Z0 = 37., 22., 49., 6.6          # shell; how high its underside is
def shell_mesh(w, d, h, r=5.2, ribs=7, g=.42, nx=150, ny=26, nz=36, name='shell'):
    """A rounded box with ribs that run up the front, over the top and down the back, and a waist where the two halves meet."""
    hx, hy, hz = w/2, d/2, h/2; V, F = [], []; rw = (w-2*r-1.)/ribs
    def face(u, v, fix, su, sv, axis, flip):
        P = np.empty((len(u), len(v), 3)); U, Vv = np.meshgrid(u, v, indexing='ij'); ax = [0, 1, 2]; ax.remove(axis); P[..., ax[0]], P[..., ax[1]] = U, Vv; P[..., axis] = fix; b = sum(map(len, V)); n, m = U.shape; V.append(P.reshape(-1, 3)); q = np.arange(n*m).reshape(n, m)+b; f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); F.append(f[:, ::-1] if flip else f)
    fine = lambda L, n: np.unique(np.r_[np.linspace(-L, -L+r, 11), np.linspace(-L+r, L-r, n), np.linspace(L-r, L, 11)]); X, Y, Z = fine(hx, nx), np.unique(np.r_[fine(hy, ny), np.linspace(-.9, .9, 13)]), fine(hz, nz)
    face(X, Z, -hy, 0, 0, 1, False); face(X, Z, hy, 0, 0, 1, True); face(X, Y, hz, 0, 0, 2, False); face(X, Y, -hz, 0, 0, 2, True); face(Y, Z, hx, 0, 0, 0, False); face(Y, Z, -hx, 0, 0, 0, True)
    P = np.vstack(V); c = np.clip(P, [-hx+r, -hy+r, -hz+r], [hx-r, hy-r, hz-r]); n = P-c; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; Q = c+n*r
    x = Q[:, 0]; ph = ((x+hx-r-.5)/rw) % 1.; e = np.minimum(ph, 1-ph)*rw; inside = np.clip((hx-r-.3-np.abs(x))/.5, 0, 1); dent = g*np.clip(1-(e-.28)/.34, 0, 1)*inside*(1-np.abs(n[:, 0]))          # grooves
    low = np.clip((-hz+6.-Q[:, 2])/1.5, 0, 1); dent *= 1-low; dent = dent*np.clip((np.abs(Q[:, 1])-1.6)/.6, 0, 1); dent += .55*np.clip(1-(np.abs(Q[:, 1])-.35)/.35, 0, 1)*np.clip(1-np.abs(n[:, 1])*2, 0, 1); Q = Q-n*dent[:, None]
    o = mesh_obj(name, Q, np.vstack(F), None, True); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); return o
def rr(w, d, r, n=10):
    """A closed rounded rectangle, points (n, 2)."""
    return np.array([(sx*(w/2-r)+r*math.cos(a), sy*(d/2-r)+r*math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in np.linspace(a0*math.pi/2, (a0+1)*math.pi/2, n)])
_ME = {}
def shared(key, make):
    """One mesh, many cases."""
    try:
        if key in _ME: _ME[key].name; return _ME[key]
    except ReferenceError: pass
    o = make(); _ME[key] = o.data; o.data.use_fake_user = True; bpy.data.objects.remove(o); return _ME[key]
def paint(o, m):
    o.data = o.data if o.data.materials else o.data; 
    if not len(o.data.materials): o.data.materials.append(None)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m; return o
class Case:
    """parts that move: root (place, yaw, tilt), grip (how far the handle is out), four casters, their wheels, the tag."""
    def __init__(s, shell, trim=None, size=(W, D, H), name='case', hero=False):
        w, d, h = s.size = size; s.root = empty(name); s.body = empty('body', (0, 0, 0), s.root); B = s.body; ch = chrome(); dk = principled('f-dark', '#17142E', rough=.42, spec=.5); hs = trim or shell
        P = lambda key, make, m, parent=B, loc=(0, 0, 0): paint(setloc(link(bpy.data.objects.new(key, shared((key,)+size, make)), parent), loc), m)
        P('shell', lambda: shell_mesh(w, d, h), shell, B, (0, 0, Z0+h/2))
        def zipm():                                                                               # the zip lies in the waist, all round
            q = rr(w-.75, h-.75, 4.9, 14); a = np.array([(x, 0, z) for x, z in q]); n = len(a); V = []; pr = ((-.62, .0), (-.62, .32), (-.2, .46), (.2, .46), (.62, .32), (.62, 0.)); k = len(pr); c = np.array([(math.copysign(1, x)*0+x, 0, z) for x, z in q]); nr = np.roll(a, -1, 0)-np.roll(a, 1, 0); nr = np.stack([nr[:, 2], 0*nr[:, 0], -nr[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1)[:, None]
            for i in range(n):
                for y, u in pr: V.append(a[i]+nr[i]*u+[0, y, 0])
            return mesh_obj('zip', V, [(i*k+j, ((i+1) % n)*k+j, ((i+1) % n)*k+j+1, i*k+j+1) for i in range(n) for j in range(k-1)], None, False)
        P('zip', zipm, dk, B, (0, 0, Z0+h/2)); tp = Z0+h
        # handle: a dished plate, two rods, a grip that comes out
        P('plate', lambda: rbox('p', 21, 4.4, .9, .4, None), dk, B, (0, -d/2+4.6, tp-.05)); s.grip = empty('grip', (0, 0, 0), B); [P('rod%d' % (i > 0), lambda: tube('rod', [(0, 0, -34), (0, 0, 0)], .62, None, 24, 4), ch, s.grip, (i*8.4, -d/2+4.6, tp+1.2)) for i in (-1, 1)]; [P('rodb%d' % (i > 0), lambda: tube('rodb', [(0, 0, -34), (0, 0, 0)], .85, None, 24, 4), ch, s.grip, (i*8.4, -d/2+4.6, tp-14)) for i in (-1, 1)]
        P('grip', lambda: rbox('g', 21, 3.4, 2.5, 1.2, None, 7), hs, s.grip, (0, -d/2+4.6, tp+2.2)); P('button', lambda: rbox('b', 4.4, 1.7, .5, .24, None), dk, s.grip, (0, -d/2+4.6, tp+3.5))
        # carrying handles, top and side
        def carry(l): return tube('carry', bez((-l, 0, 0), (-l+.2, 0, 1.0), (-l+1.6, 0, 1.9), (0, 0, 2.1), (l-1.6, 0, 1.9), (l-.2, 0, 1.0), (l, 0, 0), n=8), .78, None, 16, 5)
        P('carry', lambda: carry(6.6), dk, B, (0, 2.2, tp-.2)); o = P('carryS', lambda: carry(6.6), dk, B, (-w/2+.2, 0, Z0+h/2+6)); o.rotation_euler = (0, -math.pi/2, 0)
        P('lock', lambda: rbox('lock', 1.2, 3.4, 5.6, .5, None), ch, B, (w/2-.3, 0, Z0+h*.80))
        # corners of the underside, casters
        [P('corner', lambda: rbox('c', 8.6, 7.4, 4.4, 1.9, None, 6), dk, B, (sx*(w/2-4.8), sy*(d/2-4.0), Z0+1.7)) for sx in (-1, 1) for sy in (-1, 1)]; s.cast, s.wheel = [], []
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = empty('caster', (sx*(w/2-5.2), sy*(d/2-4.3), 0), B); s.cast.append(c); P('fork', lambda: rbox('fork', 2.3, 4.6, 3.4, 1.0, None, 5), hs, c, (0, -.7, 4.9)); P('cap', lambda: turned_('cap', [(0, 0), (2.4, 0), (2.4, .9), (0, .9)], None, 32), dk, c, (0, 0, 5.8)); wh = empty('axle', (0, -1.3, 2.75), c); s.wheel.append(wh)
                for q in (-1, 1): t = P('tyre', lambda: lathe('tyre', [(1.7, -.78), (2.45, -.78), (2.75, -.45), (2.75, .45), (2.45, .78), (1.7, .78)], None, 40), dk, wh, (q*1.95, 0, 0)); t.rotation_euler = (0, math.pi/2, 0); t = P('hub', lambda: lathe('hub', [(0, -.62), (.5, -.62), (.55, -.4), (1.3, -.4), (1.72, -.66), (1.72, .66), (1.3, .4), (.55, .4), (.5, .62), (0, .62)], None, 40), hs, wh, (q*1.95, 0, 0)); t.rotation_euler = (0, math.pi/2, 0); [P('spoke', lambda: rbox('sp', .2, 3.2, .55, .08, None, 2), dk, wh, (q*2.42, 0, 0)) for _ in (0,)]
        s.tag = None
        if hero: s.make_tag(tp, d)
    def make_tag(s, tp, d):
        """The luggage tag on its strap: the only thing about it that dangles."""
        s.tag = empty('tag', (-s.size[0]/2-1.7, 0, Z0+s.size[2]/2+4.), s.body); bl = coat('f-tag', '#1C55EE', .42, .06, spec=.45); wh = principled('f-tagw', '#FFFFFF', rough=.5); st = [tube('strap', bez((0, 0, .9), (.75, .5, .2), (.9, .55, -1.4), (.35, .2, -3.4), (0, .1, -4.4), n=8), .17, bl, 10, 3, s.tag), tube('strap', bez((0, 0, .9), (-.75, -.5, .2), (-.8, -.3, -1.4), (-.3, .1, -3.4), (0, .1, -4.4), n=8), .17, bl, 10, 3, s.tag)]
        o = slab(np.array(fillet_([(-2.6, -12.6), (2.6, -12.6), (2.6, -5.0), (1.3, -3.9), (-1.3, -3.9), (-2.6, -5.0)], .55)), -.16, .16, .07, bl, 'tag', s.tag); o.rotation_euler = (math.pi/2, 0, 0); q = slab(np.array(fillet_([(-1.9, -11.6), (1.9, -11.6), (1.9, -7.2), (-1.9, -7.2)], .3)), .16, .2, .02, wh, 'card', s.tag); q.rotation_euler = (math.pi/2, 0, 0)
def fillet_(P, R, n=6):
    from ten.way.things import fillet
    return fillet(P, R, n)
def setloc(o, l): o.location = l; return o
def shells():
    """Polycarbonate in the colours of the house, one real aluminium one."""
    return dict(white=coat('f-shell', '#F5F6FA', .30, .05, spec=.5), blue=coat('f-shellb', '#1C55EE', .30, .05, spec=.5), indigo=coat('f-shelli', '#2A1577', .30, .05, spec=.5), sky=coat('f-shells', '#8FB6FF', .32, .05, spec=.5), alu=anodised('f-shella', '#C9CED8', rough=.30, wear=.12, scale=.5, metal=1., streak=(1, 1, 9), bump=.02), gold=coat('f-shellg', '#E3A83C', .32, .05, spec=.5))
