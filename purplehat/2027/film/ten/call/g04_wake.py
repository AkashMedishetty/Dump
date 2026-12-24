"""234-312: wake-up call. A flip clock beside a bed, one minute to seven. The leaves fall over, the curtain goes, the morning comes in, and the telephone rings."""
from ten.call.things import *
A = START['g04_wake']; BOUNCES = (4, 2); T7 = 26                                                                          # seven o'clock
CW, CH, HW = 5.6, 7.6, 6.9                                                                                               # one leaf pair: width, height; distance of the two pairs
def leaf(parent, s, half, mat, ink, edge):
    """Half a card with half of the digits on it. half = 1: upper, -1: lower. It stands in x-z with its hinge on z = 0."""
    e = empty('leaf', (0, 0, 0), parent); P = rounded(CW, CH, .55, 8); P = [(x, y-CH/2) for x, y in P]; lim = .035; up = half > 0; Q = [(x, max(y, lim) if up else min(y, -lim)) for x, y in P if (y > lim if up else y < -lim)]; xs = [CW/2, -CW/2]; Q = [(xs[0], lim*half)]+Q+[(xs[1], lim*half)] if up else [(xs[1], lim*half)]+Q+[(xs[0], lim*half)]
    c = np.array(Q); ang = np.arctan2(c[:, 1]-CH/4*half, c[:, 0]); c = c[np.argsort(ang)]; cut_sheet('leaf', c, [], .07, [mat, edge], 1, e); return e
def half_text(parent, s, half, ink, y, flip=False):
    """Digits cut by a boolean-free trick: the mesh of the text, sliced at the hinge with bisect."""
    import bmesh
    c = bpy.data.curves.new('d', 'FONT'); c.body = s; c.size = 5.4/TYPE_K; from phe3d.core import font; c.font = font('AnekLatin-ExpandedSemiBold'); c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 8; t = bpy.data.objects.new('d', c); bpy.context.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); bm = bmesh.new(); bm.from_mesh(me); zs = [v.co.y for v in bm.verts]; m = (max(zs)+min(zs))/2
    for v in bm.verts: v.co.y -= m; v.co.x *= .86
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, .035*half, 0), plane_no=(0, half, 0), clear_inner=True, clear_outer=False); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(ink); o = link(bpy.data.objects.new('digits', me), parent); o.matrix_basis = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi/2, 4, 'X') if not flip else Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Rotation(math.pi/2, 4, 'X'); return o
def clock(FR, T_):
    root = empty('clock'); w = principled('g-card', '#F7F8FC', rough=.38, coat=.3, coat_rough=.15); ink = principled('i-ink', '#1B0850', rough=.5, spec=.3); ed = principled('g-edge', '#C9CEDC', rough=.5); b = blue(); rbox('case', 18.5, 9.2, 12.2, 1.9, b, 8, loc=(0, 5.4, 6.1), parent=root); rbox('well', 15.6, 1.0, 9.6, .7, principled('g-well', '#0B0833', rough=.6), 6, loc=(0, .95, 6.1), parent=root)
    for x, a, c in ((-HW/2-.1, '06', '07'), (HW/2+.1, '59', '00')):
        h = empty('hinge', (x, .15, 6.1), root)
        up_new = leaf(h, c, 1, w, ink, ed); half_text(up_new, c, 1, ink, -.006); lo_old = leaf(h, a, -1, w, ink, ed); half_text(lo_old, a, -1, ink, -.006)                      # behind: the new upper half, the old lower half
        fl = empty('flap', (0, -.09, 0), h); f1 = leaf(fl, a, 1, w, ink, ed); half_text(f1, a, 1, ink, -.006); half_text(f1, c, -1, ink, .078, True)                                                                  # the leaf that falls: old digits in front, new ones on its back
        d = 0 if x < 0 else 1.2; M = []
        for f in FR: t = T_(f)-T7-d+3.5; u = clamp(t/3.6); a_ = 180*u*u if t < 3.6 else 180-7*abs(math.sin((t-3.6)*1.1))*math.exp(-(t-3.6)/2.); M.append(Matrix.Translation((0, -.09, 0)) @ Matrix.Rotation(math.radians(a_), 4, 'X'))
        bake(fl, FR, M); tube('pin', [(-CW/2-.25, .02, 0), (CW/2+.25, .02, 0)], .13, brass(), 12, 4, h)
    for z in (-1.5, 1.5): rbox('colon', .62, .3, .62, .15, w, loc=(0, .25, 6.1+z), parent=root)
    return root
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=236, el=19, power=8.4, hex_='#FFEBCB', sky_hex='#4F74FF', sky=.55, angle=.5); gobo(s_, (-4, 14, 14), 190, (3, 3), (44., 50.), 3.0, 40, 11, 34, (0, 0), 700); on = lambda f: 1-(1-ramp(T_(f), T7-1.7, T7+11.3))**2.2; beat = lambda t: math.cos(math.pi*t/2); W_ = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN')
    # the curtain: a dark sheet between window and room that slides away
    d = Vector(s_['dir']); q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); V, Fc = [], []; n = 90
    for i in range(n): x = -260+i*3.; V += [(x, -260, 5*math.sin(i*.9)), (x, 260, 5*math.sin(i*.9))]; Fc += [(2*i, 2*i+1, 2*i+3, 2*i+2)] if i < n-1 else []
    cu = mesh_obj('curtain', V, Fc, principled('gobo', '#000000'), True); shade_only(cu); bake(cu, FR, [Matrix.Translation(Vector((-4, 14, 14))-d*150) @ q @ Matrix.Translation((mix(130., -330., on(f)), 0, 0)) for f in FR])
    bg = bpy.context.scene.world.node_tree.nodes; [bake_value(bpy.context.scene.world.node_tree, n_.inputs[1].path_from_id('default_value'), FR, [n_.inputs[1].default_value*(.35+.65*on(f)) for f in FR]) for n_ in bg if n_.type == 'BACKGROUND']
    mesh_obj('top', [(-140, -46, 0), (160, -46, 0), (160, 60, 0), (-140, 60, 0)], [(0, 1, 2, 3)], walnut('l-walnut', axis=0), False); mesh_obj('front', [(-140, -46, 0), (-140, -46, -200), (160, -46, -200), (160, -46, 0)], [(0, 1, 2, 3)], walnut('l-walnut', axis=0), False); mesh_obj('wall', [(-400, 62, -200), (400, 62, -200), (400, 62, 300), (-400, 62, 300)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.25), False)
    ck = clock(FR, T_); ck.location = (-7, -6, 0); ck.rotation_euler = (math.radians(0), 0, math.radians(-9)); ph, wl = telephone(); hd, cups = handset(blue(), principled('g-hole', '#0A0830', rough=.6)); PB = Matrix.Translation((21, 18, 0)) @ Matrix.Rotation(math.radians(20), 4, 'Z'); M, H_ = [], []
    for f in FR: t = T_(f); e = max(smooth(ramp(t, a, a+1.5))*(1-smooth(ramp(t, b-1.5, b))) for a, b in ((27, 38), (43, 54), (58, 70), (74, 86))); j = e*beat(t); M.append(PB @ Matrix.Translation((-.18*j, 0, .15*e*(1-abs(beat(t))))) @ Matrix.Rotation(math.radians(-2.2*j), 4, 'Z')); H_.append(PB @ Matrix.Translation(Vector(REST)+Vector((.28*j, 0, e*(.4+1.0*abs(beat(t)))))) @ Matrix.Rotation(math.radians(5.5*j), 4, 'Z') @ Matrix.Rotation(math.radians(8.*j), 4, 'Y'))
    bake(ph, FR, M); bake(hd, FR, H_); cord('cord', blue('g-cord'), [FR[0]], {FR[0]: way_((12, 24, .6), (4, 34, .6), (-14, 32, .6), (-30, 22, .6), (-36, 34, .6), (-60, 40, .6))}, pitch=.62)
    # a carafe-glass and a book, so that it is somebody's bedside
    rbox('book', 17, 23, 2.6, .25, principled('g-book', '#F7F8FC', rough=.6), loc=(-31, 4, 1.3)).rotation_euler = (0, 0, math.radians(14)); rbox('book2', 15, 21, 1.8, .2, blue('g-book2', '#0E0A5E'), loc=(-30.5, 5, 3.5)).rotation_euler = (0, 0, math.radians(6))
    lamp = area('lamp', (-40, -30, 44), (-7, -6, 6), 16, 1., '#8FB2FF'); bake_value(lamp.data, 'energy', FR, [5200*(1-.7*on(f)) for f in FR]); a2 = area('moon', (30, -50, 30), (0, 0, 6), 30, 1., '#5E93FF'); bake_value(a2.data, 'energy', FR, [6500*(1-.75*on(f)) for f in FR])
    pc = path_cam([(-3, (-15.5, -35., 9.5), (-7.4, -6, 6.6), -7., 50, 6.3), (T7-4, (-11.8, -31., 7.6), (-7.1, -6, 5.6), -2., 52, 6.3), (T7+4, (-11.0, -34., 8.), (-6.6, -6, 5.0), 0., 50, 6.3), (T7+20, (-13., -66., 22.), (1., 2, 1.6), 4., 38, 6.3), (T7+34, (-6., -74., 26.), (5., 4, 1.4), 2., 38, 6.3), (T7+46, (6., -58., 22.), (14., 12, 5.), -4., 40, 6.3), (81, (17., -34., 17.), (20., 18, 8.), -12., 42, 6.3)]); Cam(cam, lambda f: pc(T_(f)), FR); lift(cam, FR, lambda f: .17-.07*smooth(ramp(T_(f), T7, T7+16))); return None, lambda f: dict(bloom=.10, vig=.18, contrast=1.10, sat=1.03, ev=.15*(1-on(f)))
def way_(*P): return [tuple(p) for p in bez(*P, n=30)]
