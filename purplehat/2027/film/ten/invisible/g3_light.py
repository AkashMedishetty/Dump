"""The chandelier. In front, from below: it goes on, light by light. Above the ceiling: all of it hangs on one cable tie. Five more hang beside it, just in case."""
from ten.invisible.things import *
BOUNCES = (5, 2); ZC, HB = 620., 118.                                                        # the ceiling; how far the beam is above it
RINGS = ((128., 26, 330.), (86., 18, 388.), (46., 10, 446.))                                # radius, lamps, height
def drop_():
    g = principled('g-prism', '#FFFFFF', rough=.0, trans=1., ior=1.5, spec=.6); a = lathe('drop', [(0, 0), (1.5, 2.2), (2.1, 4.2), (1.3, 8.5), (.35, 13.), (0, 13.2)], g, 8); a.data.polygons.foreach_set('use_smooth', [False]*len(a.data.polygons)); me = a.data; bpy.data.objects.remove(a); return me
def tie(M, F=None, tail=9., mat=None, open_=False, name='tie'):
    """A cable tie: a loop with a head and a tail. Loop in the x-z plane, hanging from z = 0."""
    m = mat or principled('g-tie', '#F6F8FC', rough=.38, sss=.2, spec=.5); r = empty(name); a = np.linspace(math.radians(95), math.radians(95+352), 70); P = [(3.5*math.cos(t), 0, -4.6+4.7*math.sin(t)) for t in a] if not open_ else [(0, .3*math.sin(i*.3), -i*.42) for i in range(60)]; w = .72; V = [(p[0], y, p[2]) for y in (-w, w) for p in P]; n = len(P); o = mesh_obj('band', V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], m, True, r); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .24
    rbox('head', 1.7, 1.9, 1.25, .15, m, loc=(.15, 0, .1 if not open_ else .2), parent=r)
    if not open_: rbox('tail', .16, .92, tail, .05, m, loc=(.75, 0, tail/2+.4), parent=r).rotation_euler = (0, .28, 0)
    r.matrix_world = M; return r
def link_(P, R, r, mat, turn=0., parent=None):
    a = np.linspace(0, 2*math.pi, 40, endpoint=False); q = [(R*.62*math.cos(t), 0, R*1.0*math.sin(t)) for t in a]; q += q[:3]; o = tube('link', q, r, mat, 12, 2, parent); o.matrix_basis = Matrix.Translation(P) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); return o
def build(F):
    FR = list(F); sd, T = times(FR); cam = begin(28); back_ = sd == 'b'; g = gold_(); st = steel_(); world('#2A62FF', '#0B2A9C', .38 if not back_ else .55); bpy.context.scene.cycles.transmission_bounces = 6
    sway = lambda f: math.radians(1.6*math.sin(T[f]*.35)+.5*math.sin(T[f]*.83)) if back_ else math.radians(.5*math.sin(T[f]*.06)); top = Vector((0, 0, ZC+HB-9)); R_ = empty('chandelier'); bake(R_, FR, [Matrix.Translation(top) @ Matrix.Rotation(sway(f), 4, 'X') @ Matrix.Rotation(math.radians(.22*T[f]), 4, 'Z') @ Matrix.Translation(-top) for f in FR]); dm = drop_(); k = 0; tot = sum(r[1] for r in RINGS)
    for q, (R, n, z) in enumerate(RINGS):
        a = np.linspace(0, 2*math.pi, 97); [tube('ring', [(R*math.cos(t), R*math.sin(t), z+dz) for t in a], rr, g, 14, 2, R_) for dz, rr in ((0, 2.2), (9, 1.1))]
        for i in range(n):
            t = 2*math.pi*(i+.5*q)/n; x, y = R*math.cos(t), R*math.sin(t); on = 7+34*(k/tot)+q*1.2; k += 1; m = glow('g-lamp%d' % k, '#FFD18A', FR, lambda f, on=on: (.05 if T[f] < on else 7.5+16*math.exp(-(T[f]-on)/2.)) if not back_ else 9.); lathe('candle', [(0, 0), (2.3, 0), (2.3, 9.), (0, 9.)], principled('g-wax', '#F6F8FF', rough=.4), 20, R_, (x, y, z+11)); ball('bulb', 3.7, m, (x, y, z+24.5), 20, R_).visible_diffuse = False
        for i in range(n*2): t = 2*math.pi*(i+.5)/(n*2); o = link(bpy.data.objects.new('drop', dm), R_); o.matrix_basis = Matrix.Translation((R*math.cos(t), R*math.sin(t), z-2)) @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Rotation(t, 4, 'Z'); o.visible_shadow = False
        for i in range(6): t = 2*math.pi*i/6+q*.4; up_ = RINGS[q+1][2] if q < 2 else 520; ru = RINGS[q+1][0] if q < 2 else 6; tube('wire', [(R*math.cos(t), R*math.sin(t), z+9), (ru*math.cos(t), ru*math.sin(t), up_)], .5, g, 8, 2, R_)
        l = area('ringlight', (0, 0, z+14), (0, 0, z-100), 2*R, 1., '#FFC880'); l.parent = R_; l.visible_camera = l.visible_glossy = False; vary_(l.data, FR, lambda f, q=q: 2.0e6*(R/90.)*(smooth(ramp(T[f], 8+q*12, 22+q*12)) if not back_ else 1.)); l2 = area('uplight', (0, 0, z+16), (0, 0, z+200), 2*R, 1., '#FFC880'); l2.parent = R_; l2.visible_camera = l2.visible_glossy = False; vary_(l2.data, FR, lambda f, q=q: 1.6e6*(R/90.)*(smooth(ramp(T[f], 8+q*12, 22+q*12)) if not back_ else .5))
    lathe('hub', [(0, 505), (5, 507), (9, 515), (9, 522), (4, 530), (3, 536), (0, 537)], g, 48, R_)
    top_z = ZC+HB-9; z = 538.; i = 0
    while z < top_z-19: link_((0, 0, z+3.4), 4.2, .62, g, 90*(i % 2)+12, R_); z += 6.6; i += 1
    link_((0, 0, z+3.4), 4.2, .62, g, 90*(i % 2)+12, R_)
    # the ceiling: coffers in blue, white ribs, a hole in the middle with a gold rose
    bl = coat('g-ceil', '#1C52E6', .55, .05); wh = coat('g-white', '#F3F5FA', .42, .04); n = 72; a = np.linspace(0, 2*math.pi, n, endpoint=False); Rr = (17., 700.); mesh_obj('ceiling', [(r*math.cos(t), r*math.sin(t), ZC) for r in Rr for t in a], [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)], bl, False).modifiers.new('s', 'SOLIDIFY').thickness = 3.
    for r in (60, 175, 300, 440): tube('rib', [(r*math.cos(t), r*math.sin(t), ZC-4) for t in np.linspace(0, 2*math.pi, 97)], 4.6, wh, 14, 2)
    for i in range(16): t = 2*math.pi*(i+.5)/16; tube('rib', [(60*math.cos(t), 60*math.sin(t), ZC-4), (620*math.cos(t), 620*math.sin(t), ZC-4)], 3.4, wh, 12, 2)
    lathe('rose', [(17, 0), (19, -5), (30, -7), (40, -3.5), (52, -2), (54, 0)], g, 96, None, (0, 0, ZC-3))
    for i in range(12): t = 2*math.pi*i/12; rbox('wall', 300, 16, 1100, 2., wh if i % 2 else bl, loc=(720*math.cos(t), 720*math.sin(t), 100)).rotation_euler = (0, 0, t+math.pi/2)
    floor_('#DCE4F6', rough=.10, vein='#A9BDEB')
    # above it
    b1 = principled('g-beam', '#E9EEF8', rough=.45, spec=.4); zb = ZC+HB; rbox('web', 560, 1.4, 26, .3, b1, loc=(0, 0, zb+13)); [rbox('flange', 560, 15, 1.8, .4, b1, loc=(0, 0, zb+dz)) for dz in (0, 26)]; hk = tube('eye', [(5.2*math.sin(t), 0, zb-1-5.2+5.2*math.cos(t)) for t in np.linspace(0, 2*math.pi, 50)], .85, st, 14, 2); hk.scale = (.8, 1, 1)
    if back_:
        jx = lambda f: .10*math.sin(T[f]*1.7)*math.exp(-(T[f] % 18)/5.); e = tie(Matrix()); bake(e, FR, [Matrix.Translation((0, 0, zb-7.4)) @ Matrix.Rotation(sway(f)*.8, 4, 'X') @ Matrix.Rotation(jx(f), 4, 'Y') @ Matrix.Rotation(math.radians(38), 4, 'Z') @ Matrix.Diagonal((.86, 1, 1.26, 1)) for f in FR])
        nail = lathe('nail', [(0, 0), (.4, 0), (.4, 6), (1.0, 6), (1.0, 6.5), (0, 6.6)], st, 20, None, (0, 0, 0)); nail.matrix_world = Matrix.Translation((12.8, -5, zb+.2)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        for i in range(5): s = tie(Matrix(), open_=True, name='spare'); bake(s, FR, [Matrix.Translation((9.+1.9*i, -8.2-.25*i, zb+.4)) @ Matrix.Rotation(math.radians(5*math.sin(T[f]*.3+i*.7)+(i-2)*3.0), 4, 'Y') @ Matrix.Rotation(math.radians(62+6*i), 4, 'Z') for f in FR])
        nt_ = quad('note', [(-17.5, -8.6, zb-13), (-5.4, -8.6, zb-12.7), (-5.7, -8.4, zb-.8), (-17.7, -8.2, zb-1.2)], principled('g-note', '#FFD65C', rough=.7)); up_ = (math.pi/2, 0, 0); text('Do not', 2.9, principled('g-noteink', '#1B0A55', rough=.6), (-11.5, -8.9, zb-5.2), (math.pi/2, -.03, 0), SEMI); text('sneeze.', 2.9, principled('g-noteink', '#1B0A55', rough=.6), (-11.4, -8.95, zb-9.2), (math.pi/2, -.03, 0), SEMI)
        quad('attic', [(-900, 260, ZC), (900, 260, ZC), (900, 260, ZC+500), (-900, 260, ZC+500)], coat('g-wall', '#1F5BEA', .7, .04)); [rbox('joist', 9, 420, 20, .6, b1, loc=(x, 60, ZC+12)) for x in (-180, -95, 95, 180)]
        area('work', (-80, -150, zb+70), (0, 0, zb), 30, 1.3e5, '#FFF3E0'); area('work2', (110, -100, zb-30), (0, 0, zb-10), 40, 5e4, '#8FB4FF'); area('attwash', (0, 60, zb+160), (0, 260, zb-20), 140, 5e5, '#CFE0FF')
    front = path_cam([(-9, (30, -330, 150), (0, 0, 445), -5., 26, 8.), (0, (26, -322, 150), (0, 0, 442), -4., 26, 8.), (54, (-24, -236, 140), (0, 0, 420), 5., 26, 8.), (60, (-26, -232, 139), (0, 0, 418), 5.5, 26, 8.)])
    rear = path_cam([(-3, (16, -118, zb+44), (0, 0, zb-34), 0., 40, 8.), (0, (16, -114, zb+42), (0, 0, zb-32), 0., 40, 8.), (12, (4, -98, zb-2), (0, 0, zb-13), .6, 46, 8.), (36, (-1, -88, zb-5), (-2.2, 0, zb-12.5), 1.4, 46, 8.), (39, (-1, -87.5, zb-5), (-2.2, 0, zb-12.5), 1.5, 46, 8.)])
    def fn(f): k = (rear if back_ else front)(T[f]); k['focus'] = (0, -30, 400) if not back_ else (0, 0, zb-4); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.20, thr=1.15, vig=.18, contrast=1.08, sat=1.03, clean=.9)
