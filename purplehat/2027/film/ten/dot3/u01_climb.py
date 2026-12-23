"""The climb. The lens goes up with the balls: beside them, then below them with the light coming through the skins, then ahead of them, looking back down the whole flight."""
from ten.dot3.things import *
from scipy.interpolate import CubicSpline
BOUNCES = (5, 2); SUN_AZ, SUN_EL = -127., 36.
# frame; the lens seen from the heart of the group: compass direction, height angle, distance; what it looks at (right, front, up, from the heart); roll, lens, f-stop
KEYS = ((0, -106, 33, 94, 8, 0, 0, -6, 30, 11), (30, -98, 20, 92, 10, 0, 1, -3, 30, 11), (58, -84, 0, 102, 16, 0, -2, 3, 28, 11), (92, -92, -36, 92, 14, 0, 6, 3, 26, 11), (124, -104, -62, 90, 10, 0, 8, -5, 25, 11), (156, -94, -42, 100, 15, 0, 2, -3, 26, 11), (190, -66, 16, 92, 9, 0, -3, 4, 30, 11), (222, -60, 50, 96, 4, 0, -13, 6, 28, 11), (256, -84, 46, 104, 10, 0, -17, 0, 27, 11), (288, -106, 33, 94, 8, 0, 0, -6, 30, 11))
_K = np.array(KEYS, float); _S = CubicSpline(_K[:, 0], _K[:, 1:], bc_type='periodic')
def eye_(f):
    az, el, d, x, y, z, ro, le, fs = _S(f % 288); a, e = math.radians(az), math.radians(el); g = middle(f); return dict(loc=tuple(g+d*np.array([math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)])), at=tuple(g+[x, y, z]), roll=float(ro), lens=float(le), fstop=float(fs))
def cells(n0, n1, me, off=(0, 0, 0), M=None):
    for n in range(n0, n1): link(bpy.data.objects.new('cell', me)).matrix_world = Matrix.Translation((n*PX+off[0], off[1], n*PZ+off[2])) @ (M or Matrix())
def wall(M, n0, n1):
    """Blue panels with a shadow gap, half a period wide and high, so that they too stand where they stood."""
    w, h, g, b = PX/2, PZ/2, .32, .25; V = [(g, 1.8, g), (w-g, 1.8, g), (w-g, 1.8, h-g), (g, 1.8, h-g), (g, b, g), (w-g, b, g), (w-g, b, h-g), (g, b, h-g), (g+b, 0, g+b), (w-g-b, 0, g+b), (w-g-b, 0, h-g-b), (g+b, 0, h-g-b)]; F = [(8, 9, 10, 11)]+[(k*4+i, k*4+(i+1) % 4, k*4+4+(i+1) % 4, k*4+4+i) for k in (0, 1) for i in range(4)]; o = mesh_obj('panel', V, F, M['wall'], False); o.hide_render = True
    for i in range(2*n0-12, 2*n0+16):
        for k in range(2*n0-24, 2*n0+24): link(bpy.data.objects.new('panel', o.data)).location = (i*w, WALL, k*h)
    mesh_obj('behind', [(-9e3, WALL+1.9, -9e3), (9e3, WALL+1.9, -9e3), (9e3, WALL+1.9, 9e3), (-9e3, WALL+1.9, 9e3)], [(0, 1, 2, 3)], principled('u-gap', '#1A50D6', rough=.9), False)
def window(n0, n1):
    """The shadow of an endless tall window, and leaves in front of it, repeating with the flight."""
    m = principled('gobo', '#000000'); y = -520.; a, e = math.radians(SUN_AZ), math.radians(SUN_EL); t = -y/(-math.sin(a)*math.cos(e)); ox, oz = math.cos(a)*math.cos(e)*t, math.sin(e)*t; V, F = [], []
    def box(x0, x1, z0, z1): b = len(V); V.extend([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)]); F.append((b, b+1, b+2, b+3))
    for i in range(3): x = PX*(i+.42)/3; box(x-2.6, x+2.6, 0, PZ)
    for i in range(2): z = PZ*(i+.3)/2; box(0, PX, z-2.6, z+2.6)
    o = mesh_obj('bars', V, F, m, False); o.hide_render = True
    for n in range(n0, n1):
        for i in range(-3, 4): c = shade_only(link(bpy.data.objects.new('bars', o.data))); c.location = (ox+(n+i)*PX, y, oz+n*PZ)
    g = np.random.default_rng(5); a_ = np.linspace(0, 2*math.pi, 15)[:-1]; V, F = [], []
    for k in range(30): u = k/30; r = g.uniform(6, 11); x = 150-u*110+g.normal(0, 7); z = 150-60*u+g.normal(0, 8); th = g.uniform(-1.3, .6); q = np.stack([np.cos(a_)*r, np.sin(a_)*r*.3*(1-.45*np.cos(a_))], 1); R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]); b = len(V); V.extend([(x+p, 8., z+q_) for p, q_ in q @ R.T]); F.append(tuple(range(b, b+14)))
    l = mesh_obj('leaves', V, F, m, False); l.hide_render = True
    for n in range(n0, n1): c = shade_only(link(bpy.data.objects.new('leaves', l.data))); c.location = (ox+n*PX, y, oz+n*PZ)
def panes(n0, n1):
    """Tall bright windows on the other side, seen only by what mirrors: lacquer, chrome and brass get a clean white shape."""
    m = emission('u-pane', '#FFFFFF', 3.0); y = -300.; V, F = [], []
    for x0, x1 in ((0, .24), (.255, .50)):
        for z0, z1 in ((0, .30), (.315, .62)): b = len(V); V += [(PX*x0, 0, PZ*z0), (PX*x1, 0, PZ*z0), (PX*x1, 0, PZ*z1), (PX*x0, 0, PZ*z1)]; F.append((b, b+1, b+2, b+3))
    o = mesh_obj('pane', V, F, m, False); o.hide_render = True; d = principled('u-dark', '#0A2FA8', rough=.9); q = mesh_obj('back', [(0, -4, 0), (PX, -4, 0), (PX, -4, PZ), (0, -4, PZ)], [(0, 1, 2, 3)], d, False); q.hide_render = True
    for n in range(n0, n1):
        for i in range(-2, 3):
            for me in ((o.data, q.data) if i == 0 else (q.data,)): c = link(bpy.data.objects.new('pane', me)); c.location = ((n+i)*PX, y, n*PZ); c.visible_camera = c.visible_diffuse = c.visible_shadow = c.visible_transmission = False
def bright_sky():
    """The lens sees a brighter sky than the shade gets."""
    nt = bpy.context.scene.world.node_tree; bg = nt.nodes['Background']; o = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (*lin('#C9DCFF'), 1); b2.inputs[1].default_value = 1.15; lp, mx = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMixShader'); L = nt.links.new; L(lp.outputs['Is Camera Ray'], mx.inputs[0]); L(bg.outputs[0], mx.inputs[1]); L(b2.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
def build(F):
    FR = list(F); MADE.clear(); cam = begin(30); M = finishes(); M.update(skin=skin(), inside=principled('u-in', '#EBCB9C', rough=.5, spec=.3), wall=paper('u-wall', '#1F5BEA', '#1A50D6', scale=.22, rough=.8), ball=principled('u-ball', '#1C55EE', rough=.10, coat=1., coat_rough=.03, spec=.55), steel=chrome('u-steel', '#EEF0F4', .035), chalk=principled('u-chalk', '#FFFFFF', rough=.9), stick=oak('u-stick', '#D9AE74', '#B98A4F', axis=2, rough=.36))
    daylight(az=SUN_AZ, el=SUN_EL, power=6.0, hex_='#FFE6C2', sky_hex='#B4CCFF', sky=.66, angle=.42); n = int(math.floor((FR[len(FR)//2]+F0)/96)); wall(M, n-3, n+5); window(n-3, n+5); panes(n-3, n+4); bright_sky(); bpy.context.scene.render.motion_blur_shutter = .3
    for t in range(n-3, n+5):
        for k in range(7):
            m = 8*t+k; turn_drum(m, M, FR, abs(t-n) < 3)
            if abs(t-n) < 3: chalk(m, FR, M['chalk'])
            if abs(t-n) < 3 and k == (0, 2, 1)[t % 3]: sticks(m, FR, M['stick'])
    balls(FR, M); Cam(cam, eye_, FR); return None, lambda f: dict(bloom=.10, vig=.12, contrast=1.08, sat=1.03)
