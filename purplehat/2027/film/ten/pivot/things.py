"""Things of "Pivot.": the sofa, the staircase, the hall behind it, a lectern. 1 unit = 1 cm. The stairs come up from the camera (-y) to a landing at z = 0; everything turns about the axis C."""
from ten.kit import *
from room.r09_seat import pillow
from reels.kit import flat_mark, link_out
from ten.wall.things import plaster_
from ten.pivot.edit import THUDS, TILT, YAW, TURN
BIG, SEMI, MED = 'AnekLatin-ExpandedExtraBold', 'AnekLatin-ExpandedSemiBold', 'AnekLatin-ExpandedMedium'
CY, HW, L, DP, HT = -120., 116., 214., 88., 78.                                                # axis of the turn; half the width of the stairs; length, depth, height of the sofa
def brass_(): return anodised('p-brass', '#D9A85A', rough=.22, wear=.10, scale=.4, metal=1., streak=(1, 1, 1), bump=.01)
def sofa(name='sofa', loose=()):
    """Three seats, blue velvet with a pale welt, brass feet. Origin: the floor under its middle, it looks towards -y. loose: seats without their cushion (0, 1, 2)."""
    r = empty(name); ve = velvet('p-velvet', '#1238D8', '#8FB2FF'); dk = velvet('p-velvet2', '#0E2FC0', '#7FA6FF'); w = principled('p-welt', '#8FB4FF', rough=.6, spec=.2); br = brass_(); A = 19.; IN = L-2*A
    rbox('base', L-4, DP-8, 20, 4., dk, 6, loc=(0, 1, 24), parent=r)
    for s in (-1, 1): rbox('arm', A, DP, 46, 7.5, ve, 10, loc=(s*(L/2-A/2), 0, 37), parent=r)
    b = rbox('back', L-6, 20, 50, 7.5, ve, 10, loc=(0, DP/2-11, 52), parent=r); b.rotation_euler = (math.radians(-7), 0, 0); W_ = IN/3; V, F = pillow(W_-1.2, 60., 12.5, 0., 1, 64, 64, 5); Q = []
    for i in range(3):
        x = (i-1)*W_
        if i not in loose: Q.append(cushion(ve, w, r, (x, -9., 38.5)))
        o = mesh_obj('bcush', *pillow(W_-1.6, 40., 11., 0., 1, 64, 64, 5), ve, True, r); o.location = (x, 17., 69.); o.rotation_euler = (math.radians(-12), 0, 0); weltline(W_-1.6, 40., r, w, Matrix.Translation((x, 17., 69.)) @ Matrix.Rotation(math.radians(-12), 4, 'X'))
    for x in (-1, 1):
        for y in (-1, 1): lathe('foot', [(0, 0), (1.5, 0), (1.7, .4), (2.6, 13.), (2.9, 15.), (0, 15.)], br, 36, r, (x*(L/2-12), y*(DP/2-13), 0))
    return r
def weltline(w_, h_, parent, mat, M, y=0.):
    """The cord round a cushion's edge."""
    P = [(x, y, z-h_/2) for x, z in rounded(w_, h_, 4.2, 10)]; t = tube('welt', P+[P[0]], .42, mat, 10, 2, parent); t.matrix_local = M; return t
def cushion(mat, w, parent=None, loc=(0, 0, 0), size=None):
    """A seat cushion lying on z = 0 of its own, bulging upwards."""
    W_ = (L-38.)/3; root = empty('cush', loc, parent); o = mesh_obj('pad', *pillow(W_-1.2, 60., 12.5, 0., 1, 72, 72, 5), mat, True, root); o.rotation_euler = (-math.pi/2, 0, 0); weltline(W_-1.2, 60., root, w, Matrix.Rotation(-math.pi/2, 4, 'X')); return root
def yaw_at(f):
    """Which way the jammed sofa is turned: it starts, meets the wall, springs back a little."""
    y, prev = -YAW, -1
    for f0, s, k in THUDS:
        go = 5.
        if f < f0-go: break
        a, b = prev*YAW, s*YAW
        if f < f0: return a+(b-a)*in2(ramp(f, f0-go, f0))
        d = f-f0; y = b-s*2.6*k*math.exp(-d/2.2)*abs(math.sin(d*1.15)); prev = s
    return y
def jam(f, more=0.):
    """Pose of the sofa between the walls."""
    k = sum(.9*c*math.exp(-(f-a)/2.)*math.cos((f-a)*2.1) for a, s, c in THUDS if f >= a); worse = 1.6*sum(1 for a, s, c in THUDS if f >= a and a >= 100); return Matrix.Translation((0, CY-92., 76.+.35*k)) @ Matrix.Rotation(math.radians(yaw_at(f)), 4, 'Z') @ Matrix.Rotation(math.radians(-(TILT+worse+.6*k)), 4, 'Y') @ Matrix.Rotation(math.radians(-9.), 4, 'X') @ Matrix.Translation((0, 0, -HT/2))
RD, Y0 = 176., -304.                                                                         # the round platform that stands still; the upper edge of the stairs
def slab_(name, poly, z0, z1, mat, parent=None, bevel=.5):
    """A body from its plan (points in x, y; corners may be hollow)."""
    P = [tuple(p) for p in poly]; n = len(P); o = mesh_obj(name, [(x, y, z0) for x, y in P]+[(x, y, z1) for x, y in P], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], mat, False, parent); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(40)
    return o
def arc_(r, x0, x1, sgn=-1, n=40): return [(x, CY+sgn*math.sqrt(max(r*r-x*x, 0))) for x in np.linspace(x0, x1, n)]
def step_mat(): return principled('p-step', '#F4F5F8', rough=.42, spec=.35)
def niche(parent=None):
    """What stays with the sofa: a round floor, the wall behind and a piece of wall on either side. The sofa hits these."""
    pl = plaster_('p-plaster', '#F6F6F4', '#E8EBF1', .5, up=.5, spec=.2); lathe('disc', [(0, 0), (RD-1.2, 0), (RD-.3, -.5), (RD, -1.4), (RD, -14), (0, -14)], step_mat(), 160, parent, (0, CY, 0)); lathe('rim', [(RD-1.6, .02), (RD-.7, .06), (RD-.2, -.3)], brass_(), 160, parent, (0, CY, 0)); T = 14.
    for s in (-1, 1): slab_('cheek', [(s*HW, CY)]+[(s*x, y) for x, y in arc_(RD, HW, HW+T, -1, 10)]+[(s*(HW+T), CY)], -2, 760, pl, parent)
    rbox('back', 2*HW+1, 12, 770, .5, pl, loc=(0, CY+6, 375), parent=parent)
def stairs(B, steps=5):
    """The staircase: it begins outside the round platform. White walls, white steps with a brass edge, a rail. Everything hangs on B, which turns."""
    pl = plaster_('p-plaster', '#F6F6F4', '#E8EBF1', .5, up=.5, spec=.2); st = step_mat(); br = brass_(); W, T = HW, 14.; D, H = 29., 16.5; low = -H*(steps+1); yl = Y0-D*steps
    for s in (-1, 1): slab_('wall', [(s*x, y) for x, y in arc_(RD+.8, W, W+T, -1, 10)]+[(s*(W+T), Y0-116), (s*W, Y0-116)], low-14, 760, pl, B)
    slab_('landing', arc_(RD+.8, -W, W)+[(W, Y0), (-W, Y0)], -14, -.1, st, B, .2)
    for i in range(1, steps+1): z = -H*i; rbox('step', 2*W, D+3, H+1, .5, st, loc=(0, Y0-D*i+D/2+1.5, z-H/2-.4), parent=B); rbox('nose', 2*W-.2, 1.5, .5, .15, br, loc=(0, Y0-D*i+.9, z-.1), parent=B)
    rbox('nose', 2*W-.2, 1.5, .5, .15, br, loc=(0, Y0+.9, -.1), parent=B); rbox('lower', 2*W, 170, 14, .5, st, loc=(0, yl-84, low-7), parent=B)
    R = [(W-7, Y0-D*.6, 88-H*.6), (W-7, Y0-D*1.6, 88-H*1.6), (W-7, Y0-D*steps, 88-H*steps), (W-7, yl-60, 88-H*steps)]; tube('rail', [tuple(p) for p in bez(*R, n=20)], 2.1, br, 24, 8, B); [tube('arm', [(W-7, y, z-1.5), (W-7, y, z-8), (W, y, z-9)], .7, br, 14, 4, B) for y, z in ((Y0-D*1.2, 88-H*1.2), (Y0-D*3.5, 88-H*3.5), (yl-30, 88-H*steps))]; return low
def seats(B, rows=6, cols=7):
    """The hall on the other side: backs of chairs, seen from behind once the building has turned. They look at the sofa."""
    ve = velvet('p-velvet', '#1238D8', '#8FB2FF'); fr = principled('p-frame', '#F4F6FB', rough=.35, coat=.4); V, F = pillow(46., 44., 5., 0., 1, 40, 40, 5); me = link_out(mesh_obj('sb', V, F, ve, True)); fl = link_out(rbox('sh', 47., 3.4, 45., 1.6, fr)); FLOOR = -84.
    for r in range(rows):
        for c in range(cols): x = (c-(cols-1)/2)*56.+(28 if r % 2 else 0); y = 2*CY*-1*0+CY+300+88.*r; e = empty('seat', (x, y, FLOOR+66), B); a = link(bpy.data.objects.new('a', me), e); a.location = (0, -2, 0); b = link(bpy.data.objects.new('b', fl), e); b.location = (0, 2.2, 0)
    mesh_obj('hall', [(-700, CY+150, FLOOR), (700, CY+150, FLOOR), (700, CY+1200, FLOOR), (-700, CY+1200, FLOOR)], [(0, 1, 2, 3)], principled('p-hall', '#1740C8', rough=.6, spec=.3), False, B); slab_('stage', [(-460, CY+2)]+[(-RD-.8, CY+2)]+arc_(RD+.8, -RD-.7, RD+.7, 1, 90)+[(RD+.8, CY+2), (460, CY+2), (460, CY+286), (-460, CY+286)], -14, -.1, step_mat(), B, .3); rbox('apron', 920, 4, 72, .4, principled('p-apron', '#1C55EE', rough=.5), loc=(0, CY+288, -48), parent=B)
def lectern(front=True):
    """Walnut board on a white body, our mark on the front. Origin: floor under its middle; the speaker stands at +y."""
    r = empty('lectern'); wn = walnut('p-walnut', axis=0); wh = principled('p-lwhite', '#F6F7FB', rough=.34, coat=.4, coat_rough=.12, spec=.45); bl = principled('p-lblue', '#1C55EE', rough=.32, coat=.5, coat_rough=.1); rbox('body', 56, 38, 100, 2.4, bl, 6, loc=(0, 0, 53), parent=r); rbox('foot', 66, 48, 5, 1.2, wh, loc=(0, 0, 2.5), parent=r); t = rbox('top', 70, 52, 5, 1.6, wn, 6, loc=(0, 1, 109), parent=r); t.rotation_euler = (math.radians(12), 0, 0); rbox('lip', 70, 2.4, 5, .7, wn, loc=(0, -25.6, 106.5), parent=r); tube('goose', [tuple(p) for p in bez((14, 10, 112), (14, 9, 126), (12, 2, 138), (8, -7, 143), n=14)], .5, brass_(), 14, 4, r); lathe('mic', [(0, 0), (1.0, .2), (1.3, 1.6), (1.2, 4.), (0, 4.6)], rubber('p-foam', '#0A0E22', .9), 32, r, (8, -7, 141)).rotation_euler = (math.radians(60), 0, 0)
    for P, f_, k in flat_mark(38., 0, 62.): mesh_obj('m', [(x, -19.12, z) for x, z in P], [tuple(f) for f in f_], principled('p-lmark', '#FFFFFF', rough=.4), False, r)
    return r
def dust(FR, at_, f0, n=46, seed=1, mat=None):
    """Plaster that comes off the wall when it is hit: small crumbs, a second long."""
    g = np.random.default_rng(seed); me = link_out(rbox('crumb', 1., .8, .7, .15, mat or principled('p-crumb', '#FFFFFF', rough=.9), 2))
    for i in range(n):
        v = g.normal(0, 1, 3)*[1.6, 3.2, 2.6]+[(-2.6 if at_[0] > 0 else 2.6), -1.5, 2.2]; s = g.uniform(.25, .95); a = g.uniform(-.5, .5, 3); p0 = np.array(at_)+g.normal(0, 1, 3)*[.5, 16, 20]; M = [Matrix.Translation(Vector(p0+v*max(0, f-f0)+np.array([0, 0, -.62])*max(0, f-f0)**2)) @ Euler_(a*max(0, f-f0)) @ Matrix.Scale(s, 4) for f in FR]; bake(link(bpy.data.objects.new('c', me)), FR, M, [f >= f0 for f in FR])
def Euler_(a): from mathutils import Euler; return Euler(tuple(a)).to_matrix().to_4x4()
def sunlight(power=6.0, az=-112., el=41., at_=(10, CY-70, 60), bars=(4, 5), pitch=(66., 88.), sky=.95, seed=3, leaves=46):
    """Late morning through a tall window on the lens's side: panes of sun over wall, sofa and steps."""
    s_ = daylight(az=az, el=el, power=power, hex_='#FFEFD6', sky_hex='#B9CCFF', sky=sky, angle=.5); w, l = gobo(s_, at_, 560, bars, pitch, 5., leaves, seed, 60., (0, 0), 900.); return s_, w, l
def shown(root, FR, on):
    """Everything that hangs on root is only there while on(f)."""
    for o in [root]+list(root.children_recursive):
        if o.type != 'EMPTY': bake(o, FR, [o.matrix_basis.copy()]*len(FR), [bool(on(f)) for f in FR])
def set_piece(FR, t0):
    """What a talk needs: a low table with three glasses and a ring of light on the wall. Each jumps up on its beat."""
    br = brass_(); wh = principled('p-lwhite', '#F6F7FB', rough=.34, coat=.4, coat_rough=.12, spec=.45); pop = lambda f, a: max(.015, back(ramp(f, a-5, a+2), 1.5)); X = CY-150.
    t = empty('table'); lathe('top', [(0, 36.4), (31, 36.4), (32, 36.0), (32, 34.6), (31, 34.2), (0, 34.2)], wh, 112, t); lathe('leg', [(1.6, 34.2), (1.6, 3.), (2.4, 1.6), (15, 1.0), (16, .4), (16, 0), (0, 0)], br, 72, t); g = principled('p-glass', '#FFFFFF', rough=.02, trans=1., ior=1.46, spec=.5); wa = principled('p-water', '#BFD6FF', rough=.03, trans=1., ior=1.33)
    for x, y in ((-14, 4), (3, -9), (15, 8)): lathe('glass', [(0, .8), (3.0, .8), (3.3, 11.6), (3.45, 11.6), (3.2, 0), (0, 0)], g, 48, t, (x, y, 36.4)); lathe('water', [(0, .85), (2.95, .85), (3.14, 8.), (0, 8.)], wa, 48, t, (x, y, 36.4))
    bake(t, FR, [Matrix.Translation((0, X, .5)) @ Matrix.Diagonal((1, 1, pop(f, t0), 1)) for f in FR]); shown(t, FR, lambda f: f > t0-5)
    r = 84.; ring = glow('p-ring', '#FFF1D8', FR, lambda f: 7.5*smooth(ramp(f, t0-6, t0+2))); P = [(r*math.cos(q), CY-1.6, 146+r*math.sin(q)) for q in np.linspace(0, 2*math.pi, 121)]; h = tube('halo', P, 1.7, ring, 16, 2); shown(h, FR, lambda f: f > t0-7)
