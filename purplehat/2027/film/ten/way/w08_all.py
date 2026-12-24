"""396-440: halfway. The carpet ends. The rest of it lies there, a roll as high as your chest. Nothing happens.
440-528: all the way. It goes: down the hall between the chairs; the lens after it, past it, up three steps on to the stage, and on up through the lamps."""
from ten.way.things import *
from ten.way.w04_hall import carpet
from room.night import chords, pleats
from room.kit import oak, alu
from room.kit import merged, tube_part
W0, A = START['w07_half'], START['w08_all']; BOUNCES = (4, 2); CW_ = 150.; TK = 1.5; STG, SH, SD = 7600., 32., 62.; R1 = 58.; END_ = STG-40.
ROLL = lambda t: float(spline(t, [(-60, 0.), (-24, 0.), (-19, -9.), (-14, 3.), (-11, 0.), (-6, -16.), (0, 0.), (4, 130.), (10, 800.), (20, 2350.), (32, 4600.), (43, END_), (60, END_)]))
def radius(x): return math.sqrt(max(R1**2*(1-max(x, 0.)/END_), 0.)+3.2**2)
def chair_(m, met):
    """White shell, chrome legs. Merged to one mesh."""
    V, F = [], []; prof = [(-21, 46), (-14, 43.5), (0, 43), (12, 44), (18, 48), (21, 58), (24, 72), (27, 86)]; n = 9; wd = [20, 21.5, 22, 22, 21.5, 21, 20.5, 18]
    for (y, z), w in zip(prof, wd): V += [(w*u, y-3.2*abs(u)**2.2*(1 if z > 46 else 0), z+2.6*abs(u)**2.4*(1 if z < 50 else 0)) for u in np.linspace(-1, 1, n)]
    F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(prof)-1) for j in range(n-1)]; o = mesh_obj('shell', V, F, m, True); a = o.modifiers.new('s', 'SOLIDIFY'); a.thickness = 1.4; b = o.modifiers.new('b', 'SUBSURF'); b.levels = b.render_levels = 1
    parts = [tube_part((x*.7, y*.6, 43), (x, y, 0), 1.0, 10) for x in (-19, 19) for y in (-19, 20)]+[tube_part((-14, y*.62, 42), (14, y*.62, 42), .9, 8) for y in (-19, 20)]; q = merged('legs', [(v, f, 0) for v, f in parts], [met]); return o, q
def lectern(wh, bl):
    r = empty('lectern', (-250, STG+640, 3*SH)); rbox('foot', 70, 46, 4, 1.5, wh, loc=(0, 0, 2), parent=r); rbox('stem', 40, 14, 104, 3, bl, loc=(0, 6, 56), parent=r); o = rbox('desk', 66, 44, 4, 1.5, wh, loc=(0, 0, 112), parent=r); o.rotation_euler = (.28, 0, 0); tube('mic', bez((0, 12, 114), (0, 14, 132), (0, 4, 146), (0, -8, 150), n=10), .7, chrome(), 10, 3, r); ball('head', 2.6, principled('y-mic', '#17131C', rough=.6), (0, -11, 151), 24, r)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(22); s_ = daylight(az=238, el=44, power=4.9, hex_='#FFE8CA', angle=.6); sky(((-.5, '#DCE8FF'), (0, '#CFE0FF'), (.3, '#6CA2FF'), (.8, '#1F5BEA')), Vector(s_['dir']), .95, .72, '#FFF1D8', (4., 40.), (.2, 2.))
    wh = coat('y-w8', '#F7F9FC', .38, .05, spec=.45); bl = coat('y-b8', PATH, .42, .05, spec=.4); fl = oak('y-floor8', '#9C7048', '#6E4726', 1, .30); cp = carpet('y-carp8', half=CW_/2, rim=(60., 65.)); quad(-1600, 1600, -2500, STG+30, 0, fl)
    # the carpet behind us, the part that lies down already, and the roll
    late = T_(max(FR)) > -30; H = CW_/2; hd = [ROLL(T_(f)) for f in FR]; q = boxes([(-H, H, -2500, 0, .1, TK)], cp, 'lies')
    if max(hd) > 1:
        S = []; 
        for x in hd: x = max(x, .5); S.append(np.array([(a, b, c) for c in (.1, TK) for a, b in ((-H, 0), (H, 0), (H, x), (-H, x))], float))
        o = boxes([(-H, H, 0, 1., .1, TK)], cp, 'new'); shape_anim(o, FR, S)
    # the roll: one long strip wound up, an open end in front; every frame as thick as what is left
    sp = np.r_[np.linspace(0, .9, 1300)[:-1], np.linspace(.9, 1, 330)]; xs = np.array([-H, -65.2, -59.8, 59.8, 65.2, H]); nx = len(xs)
    def wound(x):
        R = radius(x); turns = max(R-3., .3)/TK; r = 3.+(R-3.)*sp; th = 2*math.pi*turns*(1-sp); a = -math.pi/2-th-0.; y, z = r*np.cos(a), r*np.sin(a); return np.stack([np.tile(xs, len(sp)), np.repeat(y+x, nx), np.repeat(z+R+.3, nx)], 1)
    Q = [(i*nx+j, i*nx+j+1, (i+1)*nx+j+1, (i+1)*nx+j) for i in range(len(sp)-1) for j in range(nx-1)]; o = mesh_obj('roll', wound(hd[0]), Q, cp, True); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = TK*.8; m.offset = 1
    if max(hd)-min(hd) > 1e-3: shape_anim(o, FR, [wound(x) for x in hd])
    bake_vis(o, FR, [T_(f) < 43 for f in FR]); core = turned_('core', [(1.9, -H+2), (3., -H+2), (3., H-2), (1.9, H-2), (1.9, -H+2)], paper('y-core', '#C9A77C', '#A98558'), 32, None, (0, 0, 0), 'x'); bake(core, FR, [Matrix.Translation((0, x, radius(x)+.3)) @ Matrix.Rotation(math.pi/2, 4, 'Y') for x in hd])
    # chairs
    a, b = chair_(coat('y-shell', PATH, .34, .05, spec=.5), chrome()); ma, mb = a.data, b.data; a.location = b.location = (0, 0, -900)
    dg = bpy.context.evaluated_depsgraph_get(); ma = bpy.data.meshes.new_from_object(a.evaluated_get(dg)); g = np.random.default_rng(3)
    for r in range(62):
        y = 520+r*106.
        for c in range(10):
            for sx in (-1, 1):
                x = sx*(158+c*56); rz = g.normal(0, .015)
                for me in (ma, mb)[:2 if c < 5 else 1]: o = link(bpy.data.objects.new('ch', me)); o.location = (x, y+g.normal(0, 1), 0); o.rotation_euler = (0, 0, math.pi+rz)
    # hall: tall windows left, white ribs, a blue wall behind the stage
    hh = 1150.; boxes([(sx*1000-20*(sx < 0), sx*1000+20*(sx > 0), y-55, y+55, 0, hh) if sx < 0 else (1000, 1030, y-260, y+260, 0, hh) for y in range(-2400, 9000, 520) for sx in (-1, 1)]+[(-1020, 1020, y-22, y+22, hh, hh+70) for y in range(-2400, 9000, 520)]+[(x-10, x+10, -2500, 9000, hh+66, hh+90) for x in range(-875, 1001, 250)]+[(-1022, -1004, -2500, 9000, z-7, z+7) for z in (300, 620, 940)], wh, 'ribs')
    pleats('curtain', -1000, 1000, STG+1480, 0, hh, velvet('y-velvet', '#1C55EE', '#7FA6FF'), 34, 14., 4); lectern(wh, bl)
    # stage: three steps, a white deck; the path goes on up and over it
    sw = coat('y-deck8', '#F9FAFC', .30, .05, spec=.4); boxes([(-900, 900, STG+i*SD, STG+1500, i*SH, (i+1)*SH) for i in range(3)], sw, 'steps'); pt = [(STG-70, TK), (STG-1.2, TK)]
    for i in range(3): pt += [(STG+i*SD-1.2, (i+1)*SH+1.2), (STG+(i+1)*SD-1.2, (i+1)*SH+1.2)]
    pt[-1] = (STG+1500, 3*SH+1.2); V = [(x, y, z) for y, z in pt for x in (-H, H)]; up_ = carpet('y-carp8b', half=H, rim=(60., 65.)); mesh_obj('runner', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(pt)-1)], up_, False)
    for i in range(3): ln = boxes([(-900, 900, STG+i*SD-1., STG+i*SD-.2, (i+1)*SH-4, (i+1)*SH-1.6)], glow('y-st%d' % i, '#FFE9C4', FR, lambda f, i=i: 1.+13.*math.exp(-max(T_(f)-44-11*i, 0)/6.)*(T_(f) >= 44+11*i)), 'edge')
    # three white arches at the end of the path, light along their inner edge, a round morning behind them
    for i, (y, w, h) in enumerate(((STG+980, 330., 520.), (STG+1160, 262., 440.), (STG+1330, 200., 366.))):
        ar = lambda r, z1, n=40: [(-r, 0)]+[(r*math.cos(a), z1-r+r*math.sin(a)) for a in np.linspace(math.pi, 0, n)]+[(r, 0)]; A_, B_ = ar(w, h), ar(w+64, h+64); g_ = empty('arch', (0, y, 3*SH)); n = len(A_); V = [(x, yy, z) for yy in (0, 60) for q in (A_, B_) for x, z in q]; Fq = []
        for j in range(n-1): Fq += [(j, j+1, n+j+1, n+j), (2*n+j+1, 2*n+j, 3*n+j, 3*n+j+1), (j+1, j, 2*n+j, 2*n+j+1), (n+j, n+j+1, 3*n+j+1, 3*n+j)]
        mesh_obj('arch', V, Fq, wh, False, g_); e = tube('edge', [(x, -1, z) for x, z in ar(w+4, h+4)], 3.2, emission('y-edge%d' % i, '#FFF3DE', 7.), 10, 2, g_); e.visible_diffuse = False
    dsk = mesh_obj('morning', [(168*math.cos(a), STG+1440, 3*SH+178+168*math.sin(a)) for a in np.linspace(0, 2*math.pi, 65)[:-1]], [tuple(range(64))], emission('y-morn', '#FFF1DA', 3.2), False)
    # lamps over the stage: a white truss, warm lenses
    al = alu('y-truss', '#D5DAE6', .28, 0, .5); tr = []; Z1 = 3*SH+760
    for y in (STG+420, STG+700, STG+980): tr += chords((-900, y, Z1), (900, y, Z1), 34, 2.6, 1.2, 40)
    merged('truss', tr, [al]); bk = principled('y-can', '#E9EDF6', rough=.35); le = emission('y-lens8', '#FFF1D8', 16.)
    for y in (STG+420, STG+700, STG+980):
        for i in range(-5, 6):
            if i == 0: continue
            q = empty('can', (i*140, y, Z1-34)); turned_('can', [(0, 34), (9, 34), (13, 8), (14, -22), (12.6, -22), (11.6, 0), (0, 0)], bk, 32, q); lathe('lens', [(0, -17), (12.4, -17)], le, 32, q)
    area('stage', (0, STG+500, 1000), (0, STG+600, 90), 700, 3.2e6, '#FFEFD6', 700).visible_glossy = False
    Yc = lambda t: float(spline(t, [(-60, -330.), (0, -330.), (6, -300.), (12, 20.), (22, 1750.), (34, 4400.), (43, 6950.), (50, 7470.), (58, 7600.), (66, 7760.), (76, 8180.), (91, 8300.)]))
    def fn(f):
        t = T_(f); y = Yc(t); st = sum(SH*smooth(ramp(t, 41+11*i, 46+11*i)) for i in range(3)); j = sum(5.*math.exp(-(t-44-11*i)/2.6)*math.cos((t-44-11*i)*1.2) for i in range(3) if t >= 44+11*i)
        if t < 0:
            e = back(ramp(t, -48, -41), 1.); L_ = (0, mix(-760, -330, out3(ramp(t, -49, -42)))+22*ramp(t, -40, 0), mix(30, 104, e)); return dict(loc=L_, at=(0, mix(L_[1]+70, 0, e), mix(-20, 71, e)), roll=0., lens=24., fstop=11., focus=300.)
        up_ = in2(ramp(t, 66, 91)); z = float(spline(t, [(0, 104.), (6, 100.), (14, 116.), (30, 158.), (42, 172.), (91, 140.)]))+st+j+3300.*up_; x = float(spline(t, [(0, 0.), (12, 34.), (24, 96.), (34, 64.), (42, 0.), (91, 0.)])); pit = smooth(ramp(t, 60, 74)); hx = ROLL(t); at = Vector((0, max(hx, y+500), 80+st*.9+float(spline(t, [(0, -9.), (30, 40.), (44, 60.), (91, 60.)])))); dn = Vector((0, y+16, z-500)); at = at.lerp(dn, pit); d = (at-Vector((x, y, z))).normalized(); u = Vector((0, 0, 1)).lerp(Vector((0, 1, 0)), pit); u = (u-d*u.dot(d)).normalized(); return dict(loc=(x, y, z), at=tuple(at), up=tuple(u), roll=float(spline(t, [(0, 0.), (10, -4.), (22, 7.), (34, -5.), (44, 0.), (91, 0.)])), lens=float(spline(t, [(0, 24.), (10, 20.), (40, 20.), (60, 22.), (91, 24.)])), fstop=11., focus=max(200., (at-Vector((x, y, z))).length))
    Cam(cam, lambda f: fn(f), FR); return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.09, sat=1.03, ev=.8*in2(ramp(T_(f), 78, 88)))
