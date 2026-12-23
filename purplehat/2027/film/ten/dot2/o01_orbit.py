"""The tower in its light well. The lens comes out of the spout behind the ball, chases it round the rim, leans over the whole, goes down with it, and dives after it through the hole on to the next rim."""
from ten.dot2.things import *
from scipy.interpolate import CubicSpline
BOUNCES = (5, 2); SUN_AZ, SUN_EL = -118., 36.; W2 = 300.
# frame, compass angle, radius, height of the lens; what it looks at (x, y, z); roll, lens, f-stop. The dive is not in the list: there it follows the ball
KEYS = []
def cyl(a, r, z): a = math.radians(a); return (r*math.cos(a), r*math.sin(a), z)
OUT = np.array([.80, -.60, 0])                                                           # the way the spout leaves: what is up on the screen while the lens falls
def _keys():
    """t, lens (3), looks at (3), up (3), lens in mm, f-stop"""
    K = []; Z = np.array([0, 0, 1.]); add = lambda t, p, q, le, up=Z: K.append((t, *p, *q, *(np.asarray(up, float)/np.linalg.norm(up)), le, 11))
    for t, bk, li, inw, side, le, lean in ((0, 6.4, 18, 5, 4, 21, .05), (10, 6.2, 16, 8, 3, 21, .14), (20, 6.2, 15, 9, 3, 21, .18), (30, 6.2, 16, 10, 4, 21, .18), (40, 7.4, 22, 11, 11, 21, .14)):
        p, q = ride(t-bk), ride(t+1); d = np.array([-p[0], -p[1], 0]); d /= np.linalg.norm(d); e = np.array([-q[0], -q[1], 0]); e /= np.linalg.norm(e); add(t, p*[1, 1, 0]+d*inw+[0, 0, max(q[2], -4)+li], q+e*side+[0, 0, -5], le, Z+d*lean)
    for t, az, r, z, q, le, up in ((62, 192, 46, 46, (2, 0, -13), 22, Z), (88, 206, 46, 58, (3, 1, -17), 24, Z), (112, 168, 43, 34, (1, 0, -17), 24, Z), (134, 104, 39, 13, (0, 0, -12), 21, Z), (157, 22, 32, 8, (0, 0, -10), 20, Z), (180, -66, 31, 8, (0, 0, -10), 20, Z), (203, -148, 30, 9, (0, 0, -14), 20, Z), (224, -203, 22, 8, (0, 0, -23), 21, Z), (240, -229, 13, 3, (0, 0, -36), 21, Z*.6+_d(311)*.4), (251, -233, 6, 0, (0, 0, -54), 20, _d(312)), (259, -236, 2., -7, (0, 0, -60), 19, _d(318))): add(t, cyl(az, r, z), q, le, up)
    for t, gap in ((265, 24), (270, 27)): b_ = ride(t); add(t, (0, 0, b_[2]+gap), b_*[.4, .4, 1]-[0, 0, 22], 19, OUT)
    for t, bk, li, U in ((274, 5.6, 0, OUT), (278.5, 5.6, 2, OUT*.6+Z*.4), (283, 5.8, 9, OUT*.1+Z)): p = ride(t-bk); add(t, p+[0, 0, li], ride(t+1), 20, U)
    return K
def _d(a): return np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
_K = np.array(_keys(), float); _P = np.vstack([_K+np.r_[TC*n, 0, 0, -H*n, 0, 0, -H*n, 0, 0, 0, 0, 0] for n in (-1, 0, 1)]); _S = CubicSpline(_P[:, 0], _P[:, 1:])
CLEAR = np.array([[0.15, -0.42, -1.34], [-0.38, 1.81, 0.53], [-0.25, 2.3, -6.7]])          # what keeps the lens on the axis of the pipe where it leaves it (else it cuts through the brass at 283)
_K2 = _K.copy()
for _t, _o in zip((274, 278.5, 283), CLEAR): _K2[int(np.argmin(abs(_K[:, 0]-_t))), 1:4] += _o
_S2 = CubicSpline(np.concatenate([_K2[:, 0]+TC*n for n in (-1, 0, 1)]), np.vstack([_K2[:, 1:]+np.r_[0, 0, -H*n, 0, 0, -H*n, 0, 0, 0, 0, 0] for n in (-1, 0, 1)]))
def eye_(f):
    v = _S(f)
    for n in (-1, 0, 1): t = f-TC*n; w = smooth(ramp(t, 267.5, 273))*(1-smooth(ramp(t, 285, 290))); v = v+w*(_S2(f)-_S(f)) if w > 0 else v
    return dict(loc=tuple(v[:3]), at=tuple(v[3:6]), up=tuple(v[6:9]), roll=0., lens=float(v[9]), fstop=float(v[10]))
def well(n0, n1):
    """A square light well: three blue walls of plaster panels, the fourth all window. One storey is built, the rest repeats it."""
    w = paper('o-wall', '#1F5BEA', '#1A50D6', scale=.12, rough=.82); fr = principled('o-frame', '#F6F7FA', rough=.4, spec=.4); O = []; g, b = .5, .35
    def panel(o_, u, wd):
        u = np.array(u, float); z = np.array([0, 0, 1.]); nrm = np.cross(u, z); q = []
        for x0, x1, z0, z1, d in ((g, wd-g, g, H-g, 1.6), (g, wd-g, g, H-g, b), (g+b, wd-g-b, g+b, H-g-b, 0)): q += [np.array(o_)+u*x+z*y+nrm*d for x, y in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        O.append(mesh_obj('panel', q, [(8, 9, 10, 11)]+[(k*4+i, k*4+(i+1) % 4, k*4+4+(i+1) % 4, k*4+4+i) for k in (0, 1) for i in range(4)], w, False))
    k = 5; wd = 2*W2/k
    for i in range(k): panel((-W2+i*wd, W2, 0), (1, 0, 0), wd); panel((W2, W2-i*wd, 0), (0, -1, 0), wd); panel((-W2, -W2+i*wd, 0), (0, 1, 0), wd)
    gap = principled('o-gap', '#1747C4', rough=.9); q = W2+1.7; O.append(mesh_obj('behind', [(-q, -q, 0), (-q, q, 0), (q, q, 0), (q, -q, 0), (-q, -q, H), (-q, q, H), (q, q, H), (q, -q, H)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], gap, False))
    for x in (-W2+6, -100, 100, W2-6): O.append(rbox('post', 7, 16, H, .4, fr, 2, (x, -W2, H/2)))
    for z in (8.,): O.append(rbox('sill', 2*W2, 13, 5, .4, fr, 2, (0, -W2, z)))
    card = emission('o-card', '#FFFFFF', 1.55)                                                    # tall white panes that only the metal sees
    for x0, x1, ax in ((-170, 130, 'y'), (-150, 90, 'x')):
        P = [(x, W2-12, z) if ax == 'y' else ((W2-12 if ax == 'x' else 12-W2), x, z) for x, z in ((x0, 0), (x1, 0), (x1, H), (x0, H))]; q = mesh_obj('card', P, [(0, 1, 2, 3)], card, False); q.visible_camera = q.visible_diffuse = q.visible_shadow = q.visible_transmission = False; O.append(q)
    m = principled('gobo', '#000000'); r = np.random.default_rng(4); a_ = np.linspace(0, 2*math.pi, 15)[:-1]; V, F = [], []
    for j in range(34):
        u = j/34; R = r.uniform(7, 12); x = 60+u*150+r.normal(0, 9); z = 98-62*u+r.normal(0, 10); th = r.uniform(-1.3, .5); q = np.stack([np.cos(a_)*R, np.sin(a_)*R*.3*(1-.45*np.cos(a_))], 1); c, s = math.cos(th), math.sin(th); q = q @ np.array([[c, s], [-s, c]]); e = len(V); V.extend([(x+p, -W2-60+r.uniform(-9, 9), z+t) for p, t in q]); F.append(tuple(range(e, e+14)))
    O.append(shade_only(mesh_obj('leaves', V, F, m, False))); return O
def repeat(O, n0, n1):
    """Storey n stands n storeys lower."""
    for o in O:
        L0 = o.matrix_basis.copy()
        for n in range(n0, n1):
            c = link(o.copy()); c.matrix_basis = Matrix.Translation((0, 0, -n*H)) @ L0
            for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(c, a, getattr(o, a))
        o.hide_render = True
def bright_sky():
    nt = bpy.context.scene.world.node_tree; bg = nt.nodes['Background']; o = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (*lin('#D3E3FF'), 1); b2.inputs[1].default_value = 1.2; lp, mx, mxx = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeMath'); mxx.operation = 'MAXIMUM'; L = nt.links.new; L(lp.outputs['Is Camera Ray'], mxx.inputs[0]); L(lp.outputs['Is Glossy Ray'], mxx.inputs[1]); L(mxx.outputs[0], mx.inputs[0]); L(bg.outputs[0], mx.inputs[1]); L(b2.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
def build(F):
    FR = list(F); cam = begin(24); M = finishes(); f0 = FR[len(FR)//2]; n = math.floor(f0/TC); daylight(az=SUN_AZ, el=SUN_EL, power=6.4, hex_='#FFE3BC', sky_hex='#BCD2FF', sky=.8, angle=.4); bright_sky(); bpy.context.scene.render.motion_blur_shutter = .35
    repeat(storey(M)+well(0, 1), n-4, n+6)
    for k in range(math.floor(FR[0]/96)-14, math.floor(FR[-1]/96)+13):                          # all balls that are within a few storeys
        o = ball('ball', RB, M['steel' if k % 3 == 1 else 'ball'], seg=112); bake(o, FR, [Matrix.Translation(tuple(ball_at(f, k))) for f in FR])
    Cam(cam, eye_, FR); return None, lambda f: dict(bloom=.09, vig=.12, contrast=1.08, sat=1.03)
