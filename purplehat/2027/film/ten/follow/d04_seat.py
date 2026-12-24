"""312-408: up the escalator, the dot one step ahead; down the aisle of the auditorium to row C. The dot climbs up the back of seat 14 and becomes its number. The suitcase stands beside it. The lights go down; the number stays."""
from ten.follow.things import *
A = START['d04_seat']; BOUNCES = (4, 2); TREE = True; RUN, RISE = 40., 21.; SLOPE = RISE/RUN; YT = 330.; ZT = 21.*20; Y0 = YT-RUN*20                    # the escalator ends at YT, ZT high
ROWS = 'HGFEDCBA'; PITCH, Y1 = 104., YT+250.; YC_ = Y1+PITCH*5; SX, SW = 66., 58.; SEAT = (SX+SW/2, YC_)                    # rows from the back; seat 14 is the first one on the right in row C
STOP = YC_-52.; SPD = 10.; LIGHT = 4.2
YCASE = lambda t: YT-34-SPD*(26-t) if t < 26 else go(t, [(26, YT-34), (30, YT+16), (38, YT+170), (48, YT+440), (58, STOP-60), (64, STOP), (70, STOP)])
def zf(y): return ZT if y >= YT-20 else ZT-(YT-20-y)*SLOPE
STEP = lambda y, t: YT-RUN*(math.floor((YT-y)/RUN+.5))                                    # the step under y, not moving: steps move with the case
def case(t):
    y = YCASE(t); v = (YCASE(t+1)-YCASE(t-1))/2; a = YCASE(t+1)-2*y+YCASE(t-1); x = go(t, [(-4, -6.), (28, -6.), (44, 0.), (56, 4.), (66, 14.)]); return dict(x=x, y=y, z=zf(y) if y < YT-20 else ZT, yaw=go(t, [(-4, 0.), (30, 0.), (40, -5.), (50, 4.), (60, -8.), (67, -24.), (99, -20.)]), lean=float(np.clip(1.0*a, -10, 10))*(t > 25)+ring_(t, 64, 5., 1.05, 4.)+ring_(t, 28, 3., 1.4, 3.))
HOP = ((5.5, 1), (11.5, 0), (17.5, 1), (23.5, 0))
def dot(t):
    if t < 28:                                                                              # it rides two steps ahead of us and changes sides on every beat
        K_ = [(-4, 37.), (0, 37.), (5.5, -38.), (6, -38.), (11.5, 37.), (12, 37.), (17.5, -38.), (18, -38.), (23.5, 36.), (29, 36.)]; x = go(t, K_); v = abs(go(t+.5, K_)-go(t-.5, K_)); y = YCASE(t)+RUN*.5-.7; z = zf(YCASE(t))+RISE*.5; r = .68*hops(t, [b for b, _ in HOP], 5.)
        if t < 20.5: return dict(p=(x, y, z), nrm=(0, -1, 0), r=r, sx=1+min(v*.02, .6), sy=1-min(v*.008, .2))
        return dict(p=(x, mix(YT+14, YT+70, smooth(ramp(t, 20.5, 28))), ZT+.4), r=mix(.6, .95, ramp(t, 20, 26))*hops(t, (23.5,), 4.))
    if t < 60: y = go(t, [(28, YT+70), (34, YT+215), (44, YC_-190), (52, YC_-80), (60, YC_-52)]); x = go(t, [(28, 36.), (36, 40.), (44, 38.), (52, 46.), (60, SEAT[0])]); dx, dy = x-go(t-1, [(28, 36.), (36, 40.), (44, 38.), (52, 46.), (60, SEAT[0])]), y-go(t-1, [(28, YT+70), (34, YT+215), (44, YC_-190), (52, YC_-80), (60, YC_-52)]); v = math.hypot(dx, dy); e = min(v*.011, .5); return dict(p=(x, y, ZT), r=.95*(1+.05*math.sin(t*.9)), sy=1+e, sx=1/(1+.7*e), dir=math.degrees(math.atan2(-dx, dy)))
    if t < 65: u = ramp(t, 60, 65); return dict(p=(SEAT[0], YC_-52+(26)*smooth(u), ZT), r=.95-.1*u, sy=1.1, sx=.92)
    u = ramp(t, 65, 72); return dict(p=(SEAT[0], back_y(mix(16., 74., back(u, 1.3))), ZT+mix(16., 74., back(u, 1.3))), nrm=(0, -1, .12), r=.85*hops(t, (72,), 3.), sy=1+.3*math.sin(math.pi*u), sx=1-.12*math.sin(math.pi*u))
def back_y(z): return YC_-21.2-(z-40)*-.12-.0                                             # the walnut back leans a little
DARK = lambda t: 1-.985*smooth(ramp(t, 78, 93))
def seats():
    """One auditorium seat: a blue cushion in a walnut shell, arm rests, a steel foot. Looks towards +y."""
    r = empty('seat'); vb = velvet('o-velvet', '#1C55EE', '#7FA6FF'); wn = walnut('o-shell', axis=2, rough=.30); st = alu('o-steel', '#C9CFDC', .3, 2, .4); dk = principled('o-dark', '#15104A', rough=.45, spec=.4)
    b = empty('back', (0, -21, 40), r); b.rotation_euler = (math.radians(-6.8), 0, 0); P = [(x, z-6) for x, z in rounded(51, 66, 7, 10)]; o = cut_sheet('shell', np.array(P), [], 2.2, [wn, wn], 1, b); o.location = (0, 0, 0); md = o.modifiers.new('bv', 'BEVEL'); md.width = .5; md.segments = 3; rbox('pad', 47, 9, 58, 4, vb, loc=(0, 6.2, 27), parent=b); q = rbox('cush', 48, 46, 11, 4.5, vb, loc=(0, 6, 43), parent=r); rbox('pan', 46, 42, 3, 1.4, wn, loc=(0, 5, 36.6), parent=r)
    for sx in (-1, 1): rbox('arm', 5.4, 34, 3.4, 1.5, wn, loc=(sx*SW/2, 2, 63), parent=r); rbox('leg', 3.4, 24, 62, 1.2, dk, loc=(sx*SW/2, 0, 31), parent=r)
    return r
def lens(t):
    c = case(t); y = c['y']; D = go(t, [(-4, 158.), (10, 172.), (26, 168.), (44, 164.), (58, 156.)]); a = np.array([go(t, [(-4, -14.), (12, -30.), (26, -10.), (44, -28.), (58, -18.)]), y-D, zf(y-D)+go(t, [(-4, 60.), (14, 96.), (26, 92.), (44, 78.), (58, 84.)])]); at = np.array([c['x']+go(t, [(0, 4.), (30, 10.), (58, 26.)]), y+50, zf(y+50)*(1.)+go(t, [(-4, 34.), (24, 30.), (44, 34.), (58, 36.)])]); u = smooth(ramp(t, 56, 78)); v = smooth(ramp(t, 78, 99)); a1 = np.array([SEAT[0]-34+go(t, [(56, 0.), (96, 8.)]), YC_-158, ZT+129]); at1 = np.array([SEAT[0]-17, YC_-24, ZT+60.]); a2 = np.array([SEAT[0], YC_-86, ZT+80.5]); at2 = np.array([SEAT[0], back_y(74.), ZT+74.]); a = mix(mix(a, a1, u), a2, v); a[2] += 13*math.sin(math.pi*v); at = mix(mix(at, at1, u), at2, v); return dict(loc=tuple(a), at=tuple(at), roll=go(t, [(-4, 0.), (12, 3.), (28, -2.), (44, 2.), (60, 0.), (99, 0.)]), lens=go(t, [(-4, 25.), (40, 26.), (74, 30.), (96, 36.)]), fstop=mix(8., 5.6, u), focus=float(mix(np.linalg.norm(np.array([c['x'], y, c['z']+40])-a), np.linalg.norm(at2-a), smooth(ramp(t, 62, 74)))))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); dark = lambda f: DARK(T_(f)); wh = coat('o-wall', '#F5F7FB', .5, .05, spec=.35); bl = coat('o-dwall', '#1F5BEA', .42, .05, spec=.35); ch = chrome(); al = alu('o-tread', '#C4CBD9', .34, 1, .6); dk = principled('o-dark', '#15104A', rough=.4, spec=.4); wl = walnut('o-slat', axis=2, rough=.36); gl = glass_mat()
    world('#6E9BFF', None, .32); bg = bpy.context.scene.world.node_tree.nodes['Background']; bake_value(bpy.context.scene.world.node_tree, bg.inputs[1].path_from_id('default_value'), FR, [.95*dark(f)+.014 for f in FR])
    # the steps: they carry the suitcase, so they move as it does
    tr = [(-52+i*2.6, -52+i*2.6+1.5) for i in range(40)]; G = [(x0, x1, -RUN/2, RUN/2, -1.2, 0) for x0, x1 in tr]+[(-52, 52, -RUN/2, RUN/2, -4, -1.2)]; me = boxes(G, al, 'step'); ris = boxes([(-52+i*2.6, -52+i*2.6+1.5, RUN/2-.2, RUN/2+.9, 0, RISE) for i in range(40)]+[(-52, 52, RUN/2, RUN/2+3, -3, RISE)], dk, 'riser'); ed = boxes([(-52, 52, -RUN/2, -RUN/2+1.6, .02, .10)], emission('o-edge', '#FFE9C0', 2.), 'yl'); D_ = [o.data for o in (me, ris, ed)]; [setattr(o, 'location', (0, 0, -900)) for o in (me, ris, ed)]
    Y_ = lambda t: YCASE(min(t, 26))+SPD*max(0., t-26)
    for k in range(-14, 9):
        M, vis = [], []
        for f in FR: y = Y_(T_(f))+k*RUN; y = (y-Y0) % (23*RUN)+Y0-3*RUN; z = min(zf(y), ZT); M.append(Matrix.Translation((0, y, z-.1))); vis.append(y < YT+10)
        for d_ in D_: o = link(bpy.data.objects.new('st', d_)); bake(o, FR, M, vis)
    for sx in (-1, 1):                                                                      # sides: steel skirt, glass, a blue belt on top, light under it
        X = sx*55; za = lambda y: zf(y); ys = (Y0-200, YT-20, YT+36); mesh_obj('skirt', [(X, y, za(y)+z) for y in ys for z in (-60, 26)], [(0, 1, 3, 2), (2, 3, 5, 4)], ch, False); q = mesh_obj('pane', [(sx*58, y, za(y)+z) for y in ys for z in (26, 88)], [(0, 1, 3, 2), (2, 3, 5, 4)], gl, False); q.visible_shadow = False; tube('belt', bez(*[(sx*58, y, za(y)+92) for y in ys], (sx*58, YT+58, ZT+72), n=16), 4.4, coat('o-belt', BLUE_, .35, .05), 20, 6); q = tube('under', bez(*[(sx*56.5, y, za(y)+85.5) for y in ys], n=10), .9, glow('o-under%d' % sx, '#DCE8FF', FR, lambda f: 5.*dark(f)), 10, 3); q.visible_diffuse = False
    # the walls of the way up, the opening, the auditorium
    XW = 640.; boxes([(-XW, -62, Y0-300, YT+40, -300, ZT-.2), (62, XW, Y0-300, YT+40, -300, ZT-.2)] if False else [(-240, -200, Y0-300, YT+90, -300, 1500), (200, 240, Y0-300, YT+90, -300, 1500)], bl, 'shaft'); boxes([(-200, -62, Y0-300, YT+40, -300, -250)], wh, 'x'); mesh_obj('slope', [(sx*x, y, zf(y)+20) for sx in (-1, 1) for y in (Y0-300, YT-20, YT+40) for x in (63, 200)], [(0, 1, 3, 2), (2, 3, 5, 4), (6, 7, 9, 8), (8, 9, 11, 10)], wh, False)
    cp = principled('o-carpet', '#123FC0', rough=.95, spec=.05, sheen=.5, sheen_tint='#7FA6FF'); quad(-XW, XW, YT+36, YT+2600, ZT-.3, cp); mesh_obj('ap', [(-XW, YT+90, ZT+330), (XW, YT+90, ZT+330), (XW, YT+90, ZT+900), (-XW, YT+90, ZT+900), (-XW, YT+90, ZT), (-200, YT+90, ZT), (-200, YT+90, ZT+330), (200, YT+90, ZT), (XW, YT+90, ZT), (XW, YT+90, ZT+330), (200, YT+90, ZT+330)], [(0, 1, 2, 3), (4, 5, 6, 0), (7, 8, 9, 10)], bl, False)
    boxes([(sx*XW-8, sx*XW+8, YT+90, YT+2600, ZT, ZT+640) for sx in (-1, 1)], wl, 'wood'); boxes([(sx*(XW-14)-3, sx*(XW-14)+3, y-5, y+5, ZT, ZT+640) for sx in (-1, 1) for y in np.arange(YT+110, YT+2600, 26.)], wl, 'slat'); strip = glow('o-floorl', '#FFDFAE', FR, lambda f: 6.*mix(.10, 1., dark(f))); q = boxes([(sx*50-1.2, sx*50+1.2, YT+120, YC_+PITCH*2.4, ZT, ZT+.6) for sx in (-1, 1)], strip, 'aisle'); q.visible_diffuse = False
    SY = YC_+PITCH*3.6; rbox('stage', 2*XW, 500, 78, 1.5, wh, loc=(0, SY+250, ZT+39)); from room.night import pleats; pleats('curtain', -XW, XW, SY+260, ZT+78, ZT+640, velvet('o-curt', '#1C55EE', '#7FA6FF'), 26, 14., 4); boxes([(-XW, XW, SY-1, SY, ZT+70, ZT+73)], strip, 'lip').visible_diffuse = False
    ss = seats(); parts = [o for o in ss.children_recursive if o.type == 'MESH']; bpy.context.view_layer.update(); L_ = [(o, o.matrix_world.copy()) for o in parts]; dg = bpy.context.evaluated_depsgraph_get(); ms = [(bpy.data.meshes.new_from_object(o.evaluated_get(dg)), m) for o, m in L_]; ss.location = (0, 0, -2000); lt = coat('o-let', '#FBFCFE', .35, .04); plate = coat('o-plate', '#1C55EE', .3, .04)
    for r, ch_ in enumerate(ROWS):
        y = Y1+PITCH*r
        for sx in (-1, 1):
            for c in range(9):
                x = sx*(SX+SW/2+c*SW); O = Matrix.Translation((x, y, ZT)); [setattr(link(bpy.data.objects.new('s', me_)), 'matrix_world', O @ m) for me_, m in ms]
                n = 14+c if sx > 0 else 13-c
                if c < 4 and not (ch_ == 'C' and n == 14): t = text(str(n), 9/TYPE_K, lt, (x, back_y(74.)-YC_+y-.25, ZT+74), (math.pi/2-.119, 0, 0), 'AnekLatin-ExpandedExtraBold', 0.); t.data.align_y = 'CENTER'
            e = rbox('end', 4, 46, 74, 3, wl, loc=(sx*(SX-2.6), y+1, ZT+37)); pl = rbox('plate', .8, 20, 20, .35, plate, loc=(sx*(SX-5.1), y-2, ZT+58)); t = text(ch_, 15/TYPE_K, lt, (sx*(SX-5.7), y-2, ZT+58), (math.pi/2, 0, -sx*math.pi/2), 'AnekLatin-ExpandedExtraBold', 0.); t.data.align_y = 'CENTER'; lb = rbox('front', 1., 1., 1., .2, plate, loc=(0, 0, -900)); t2 = text(ch_, 13/TYPE_K, lt, (sx*(SX-2.6), y-22.6, ZT+62), (math.pi/2, 0, 0), 'AnekLatin-ExpandedExtraBold', .1); t2.data.align_y = 'CENTER'
    # lamps
    def lit(name, loc, to, w, p, col, h=None, floor_=.0): a = area(name, loc, to, w, 1., col, h); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [LIGHT*p*max(dark(f), floor_)+1. for f in FR]); return a
    lit('up', (0, YT-260, 760), (0, YT-200, 200), 360, 1.1e6, '#EAF1FF', 700); lit('hall1', (-160, YC_-120, ZT+600), (0, YC_-80, ZT), 420, 1.15e6, '#FFE6C4', 700, .006); lit('hall2', (300, YC_+330, ZT+600), (0, YC_+300, ZT+60), 300, 9.e5, '#FFF0DC', 500); lit('back', (0, YT+160, ZT+560), (0, YT+300, ZT), 380, 4.5e5, '#FFE6C4', 200)
    for x in (-420, -140, 140, 420): lit('wash', (x, SY+120, ZT+620), (x, SY+260, ZT+200), 60, 2.2e5, '#FFE9CC')
    [turned_('can', [(0, 0), (9, 0), (9, 1.4), (0, 1.4)], glow('o-down%d%d' % (i, j), '#FFF0D8', FR, lambda f: 9.*dark(f)), 32, None, (-480+i*240, YT+260+j*230, ZT+640)) for i in range(5) for j in range(6)]; quad(XW, -XW, YT+90, YT+2600, ZT+644, principled('o-ceil', '#E9EDF6', rough=.8), 'ceiling')
    c = Case(); c.bake(FR, lambda f: case(T_(f))); d = Dot(FR); d.bake(FR, lambda f: dot(T_(f))); num = emission('o-num', '#FFFFFF', 1.6)
    n = text('14', 9.6/TYPE_K, num, (0, 0, .012), (0, 0, 0), 'AnekLatin-ExpandedExtraBold', 0.); n.data.align_y = 'CENTER'; qn = empty('nq'); n.parent = qn; bake(qn, FR, [Matrix.Translation((SEAT[0], back_y(74.)-.9, ZT+74)) @ Matrix.Rotation(math.pi/2-.119, 4, 'X') @ Matrix.Scale(max(.01, back(ramp(T_(f), 72, 78), 2.2)), 4) for f in FR], [T_(f) > 72 for f in FR]); n.visible_diffuse = False
    V_ = lambda f: lens(T_(f)); global WHERE; WHERE = dict(case=(c.root, (0, 0, 40)), dot=(d.root, (0, 0, 0))); wiper(FR, V_, A-.5, 1, BLUE_, floor=zf(YCASE(0)-150)-10, k=2.3)
    Cam(cam, V_, FR); return None, lambda f: dict(bloom=.12, thr=1.1, vig=.15, contrast=1.08, sat=1.03, ink=.04)
