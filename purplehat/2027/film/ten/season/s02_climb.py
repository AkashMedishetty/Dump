"""52-182: the box lies down, hundreds of lanyards run out like water, round the room, and climb into a tree. 182-286: the tree; the badges turn like ornaments, one hangs upside down and rights itself, a string of warm bulbs lights up from the foot to the tip while the day goes. 286-364: a blue dot rolls up, stops, thinks, and hops to the top. 364-494: the end of the string lies on the floor: the mark, in light."""
from ten.season.things import *
A, B, C_, D_ = START['s02_climb'], START['s03_tree'], START['s04_top'], START['s05_mark']; TREE = bool(int(os.environ.get('LT', '0'))); BOUNCES = (4, 2); FLIP = 238; RD_ = 8.; TOP = HT+5.; MK = 150.; MY = -262.
day = lambda f: 1-.92*smooth(ramp(f, 200, 268))
def fall(f):
    """The box tips over its front edge: angle in degrees."""
    if f < 52: return 0.
    u = ramp(f, 50, TIP); a = 90*in2(u); d = f-TIP; return a-(7*math.exp(-d/3.)*abs(math.sin(d*.75)) if d > 0 else 0)
def upside(f):
    """The odd badge: 180 is upside down. It wobbles, thinks, swings round and overshoots."""
    if f < FLIP: return 180+5*math.sin(f*.5)*ramp(f, FLIP-16, FLIP-6)
    d = f-FLIP; return 180*math.exp(-d/5.5)*math.cos(d*.42)
# the dot: where it is at a frame
HP = [(34., -198., RD_)]+[((float(env(z-16))+8)*math.cos(math.radians(a)), (float(env(z-16))+8)*math.sin(math.radians(a)), z+RD_-2) for z, a in ((58, -66), (112, -106), (164, -72), (214, -104), (258, -80))]+[(0., 0., TOP+RD_-1.5)]
def dot_at(f):
    """(place, squash, turned by) of the dot."""
    if f < GO:
        u = ramp(f, C_-4, C_+27); e = out3(u)*.7+smooth(u)*.3; x = mix(430., HP[0][0], e); y = mix(-300., HP[0][1], e); q = 1.; bounce = 0.
        if f > GO-7: k = ramp(f, GO-7, GO-1); q = 1-.30*math.sin(math.pi*.5*k)
        look = 3*math.sin((f-C_-28)*.55)*ramp(f, C_+28, C_+31)*(1-ramp(f, GO-10, GO-7)); return Vector((x+look, y, RD_*q)), q, (430-x-look)/RD_
    h = 13/3.; i = min(int((f-GO)/h), HOPS); 
    if i >= HOPS: d = f-GO-HOPS*h; q = 1-.26*math.exp(-d/3.2)*math.cos(d*1.0); return Vector(HP[-1])+Vector((0, 0, -RD_*(1-q))), q, 0.
    u = (f-GO)/h-i; p, q_ = Vector(HP[i]), Vector(HP[i+1]); hi = 17 if i < HOPS-1 else 26; st = 1+.22*abs(math.cos(math.pi*u))*(.4 if .1 < u < .9 else -1.0); return p.lerp(q_, u)+Vector((0, 0, hi*4*u*(1-u))), st, i*1.+u*2
def string():
    """The way of the string of bulbs: seven turns up the tree. Points and distances."""
    a = np.linspace(0, 7.4*2*math.pi, 900); z = 16+(HT-24)*(a/a[-1])**1.0; r = env(z-9)+7; return along(np.stack([r*np.cos(a-2.1), r*np.sin(a-2.1), z+2.2*np.sin(a*9)], 1), 2.)
def build(F):
    FR = list(F); cam = begin(35); room(FR, day); sw = Swarm(); late = min(FR) > 215; P = {f: sw.run(float(f)) for f in FR}; q0 = sw.mesh(*P[FR[0]]); o = ribbons_mesh('lanyards', q0, np.repeat(sw.col, 2), ribbon_mat(), sw.W); shape_anim(o, FR, [sw.mesh(*P[f]).reshape(-1, 3) for f in FR]); Tags(sw).bake(FR, P, upside)
    global ODD; e_ = sw.C1[sw.odd, -1]; ODD = V3((float(e_[0]), float(e_[1]), float(e_[2])))
    ker = principled('s-core', '#040B38', rough=.9); lathe('core', [(0, 34), (RB-52, 36), (RB-54, 44), (2, HT-30), (0, HT-26)], ker, 48) if min(FR) > 165 else None
    # the box: it lies down, later it stands aside with its lid leaning on it
    b, hinge = box(); aside = min(FR) >= 150
    if aside: b.location = (-196, 60, 0); b.rotation_euler = (0, 0, math.radians(24)); hinge.location = (BX/2+9, 0, 21); hinge.rotation_euler = (0, math.radians(72), 0)
    else:
        e = Vector((BOXAT[0], BOXAT[1]-BY/2, 0)); bake(b, FR, [Matrix.Translation(e) @ Matrix.Rotation(math.radians(fall(f)), 4, 'X') @ Matrix.Translation((0, BY/2, 0)) for f in FR]); heap(b, 60, 4, 27.); M = []
        for f in FR: d = max(0., f-50); M.append(Matrix.Translation((6.*d, BY/2-3.2*d, BZ+.6+9.5*d-.42*d*d)) @ Matrix.Rotation(math.radians(-24-15*d), 4, 'X') @ Matrix.Rotation(math.radians(9*d), 4, 'Y'))
        bake(hinge, FR, M, [f < 74 for f in FR]); [bake_vis(c, FR, [f < 74 for f in FR]) for c in hinge.children]
    if max(FR) >= 196:                                                                           # the string winds round, the bulbs light up behind one another
        S, u = string(); L_ = u[-1]; cord = principled('s-cord', '#F3F1EA', rough=.6); grow = lambda f: L_*smooth(ramp(f, 198, 238)); idx = np.arange(4, len(S)-4, 7); Line('cord', S[::2], .28, cord, FR, grow, step=4.) if min(FR) < 240 else tube('cord', S[::2], .28, cord, 6, 2)
        gl = principled('s-bulb0', '#FFE9C4', rough=.12, trans=.4, coat=.6); lm = emission('s-bulb1', '#FFC46A', 9.); prof = [(0, -1.1), (.55, -1.0), (1.15, -.3), (1.35, .5), (1.05, 1.4), (.45, 1.95), (0, 2.1)]; m0, m1 = [link_out(lathe('bulb', prof, m, 14)) for m in (gl, lm)]; g = np.random.default_rng(2); N_ = len(idx)
        for j, i in enumerate(idx):
            p = S[i]; r = Vector((p[0], p[1], 0)).normalized(); M = Matrix.Translation(Vector(p)+r*1.8) @ (r+Vector((0, 0, -.25+.5*g.uniform()))).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(1.12, 4); t = ON+(283-ON)*j/N_
            for me, v in ((m0, [grow(f) > u[i] and f < t for f in FR]), (m1, [f >= t for f in FR])):
                if any(v): q = link(bpy.data.objects.new('bulb', me)); q.matrix_basis = M; all(v) or bake_vis(q, FR, v)
        for z in (40, 110, 185, 255):                                                             # their light on the room
            l = area('warm', (0, -float(env(z))-26, z), (0, -400, z-20), 60, 1., '#FFB655'); l.visible_camera = l.visible_glossy = False; t = ON+(283-ON)*z/HT; bake_value(l.data, 'energy', FR, [34000.*smooth(ramp(f, t-3, t+6)) for f in FR])
    if max(FR) >= C_-6:
        bd = principled('s-dot', '#2560F5', rough=.14, coat=1., coat_rough=.03, spec=.5, emit=.3); d_ = ball('dot', RD_, bd, seg=64); K = [dot_at(f) for f in FR]; bake(d_, FR, [Matrix.Translation(p) @ Matrix.Diagonal((1/math.sqrt(q), 1/math.sqrt(q), q, 1)) for p, q, a in K])
    if max(FR) >= 330: mark_(FR)
    area('fill', (260, -480, 330), (0, 0, 130), 260, 300000., '#A9C4FF').visible_glossy = False; area('rim', (330, 210, 300), (0, 0, 150), 120, 420000., '#FFD9A6').visible_glossy = False
    if max(FR) >= 200: q = area('dusk', (-420, -300, 420), (0, 0, 120), 300, 1., '#4A7DFF'); q.visible_glossy = False; bake_value(q.data, 'energy', FR, [2.6e6*(1-day(f)) for f in FR])
    Cam(cam, lens, FR); global WHERE; WHERE = {}
    return None, lambda f: dict(ev=.16+.14*smooth(ramp(f, 92, 112))*(1-smooth(ramp(f, 160, 178))), bloom=.08+.05*ramp(f, 240, 280), vig=.13, contrast=1.07, sat=1.03)
def mark_(FR):
    """The end of the string on the floor: bulb beside bulb along the strokes of the mark."""
    from remember.floor import path, W as SW, RD, DOT
    k = MK/840.; pts = []
    for n in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl'): u, q, t, nn = path(n, 4.); c = max(2, int(round(u[-1]/(SW*.56)))); x = np.linspace(0, u[-1], c+1); pts += [(np.interp(a, u, q[:, 0])*k, np.interp(a, u, q[:, 1])*k, SW*k*.46) for a in x]
    pts += [(DOT[n][0]*k, DOT[n][1]*k, RD*k*.98) for n in ('P', 'h', 'E')]; pts = np.array(pts); lm = emission('s-markbulb', '#FFD794', 3.2); un = principled('s-bulb0', '#FFE9C4', rough=.12, trans=.4, coat=.6); m1, m0 = link_out(ball('b', 1., lm, seg=28)), link_out(ball('b', 1., un, seg=28)); o_ = np.argsort(pts[:, 0]+.2*pts[:, 1])
    for r_, i in enumerate(o_):
        x, y, r = pts[i]; t = D_+3+11*r_/len(o_)
        for me, v in ((m0, [352 <= f < t for f in FR]), (m1, [f >= t for f in FR])):
            if any(v): b = link(bpy.data.objects.new('mb', me)); b.matrix_basis = Matrix.Translation((x, MY+y*1.16, r*.8)) @ Matrix.Diagonal((r, r*1.16, r*.8, 1)); all(v) or bake_vis(b, FR, v)
    ld = tube('lead', bez((MK/2-4, MY+MK*.16, .5), (MK/2+30, MY+60, .5), (70, -118, .5), (74, -62, 3), (60, -58, 18), n=18), .3, principled('s-cord', '#F3F1EA', rough=.6), 6, 2)
class V3(tuple):
    def __add__(s, o): return tuple(a+b for a, b in zip(s, o))
ODD = V3((0., -60., 150.))                                                                    # where the odd badge hangs; build() sets it
def lens(f):
    K = path_cam([
        (50, (3, -356, 34), (0, -222, 15), 0., 35, 8., (0, -240, 15)), (TIP+1, (0, -370, 15), (0, -236, 12), -2., 32, 8., (0, -255, 10)), (76, (30, -392, 15), (18, -246, 14), 4., 28, 6.3, (18, -270, 8)), (96, (150, -330, 44), (14, -60, 34), 7., 27, 6.3, (40, -90, 24)),
        (118, (306, -110, 92), (0, 0, 56), 5., 27, 6.3, (40, -10, 50)), (138, (232, 170, 150), (0, 0, 108), 3., 26, 6.3, (30, 25, 105)), (156, (-40, 262, 214), (0, 0, 165), 0., 26, 6.3, (-5, 40, 165)), (170, (-262, 60, 286), (0, 0, 206), -5., 27, 6.3, (-20, 5, 210)), (186, (-250, -400, 252), (0, 0, 108), -3., 30, 7., (-20, -30, 140)), (204, (-60, -600, 176), (0, 0, 76), 0., 33, 8., (0, -50, 120)),
        (222, (10, -560, 168), (2, -10, 84), 1., 34, 7., (4, -50, 130)), (234, ODD+(8, -98, 5), ODD+(0, 0, -8), 2., 50, 8., ODD+(0, 0, -8)), (249, ODD+(-8, -104, 2), ODD+(0, 0, -8), -1., 49, 8., ODD+(0, 0, -8)), (260, (-120, -420, 90), (0, 0, 96), -2., 34, 8., (0, -50, 95)), (276, (-60, -560, 170), (0, 0, 128), 0., 33, 8., (0, -50, 130)), (288, (70, -500, 60), (30, -120, 74), 1., 32, 7., (60, -190, 40)),
        (308, (52, -318, 13), (30, -120, 34), 2., 30, 6.3, (36, -198, 10)), (322, (46, -312, 12), (28, -120, 36), 1., 30, 6.3, (34, -198, 10)), (334, (36, -270, 116), (4, -40, 116), 0., 30, 6.3, (0, -66, 110)), (346, (20, -230, 246), (0, -14, 238), -1., 32, 6.3, (0, -34, 236)), (356, (14, -250, 312), (0, 0, 296), 0., 36, 6.3, (0, 0, 308)), (364, (6, -330, 330), (0, -20, 262), 0., 34, 7., (0, 0, 300)),
        (375, (-4, -474, 252), (0, -286, 10), 0., 33, 8., (0, -250, 5)), (400, (4, -486, 266), (0, -288, 8), .6, 33, 8., (0, -250, 5)), (428, (0, -478, 256), (0, -286, 10), 0., 33.5, 8., (0, -250, 5)), (454, (-5, -470, 262), (0, -287, 9), -.5, 33.5, 8., (0, -250, 5)), (479, (0, -462, 254), (0, -286, 10), 0., 33.5, 8., (0, -250, 5)), (486, (0, -300, 190), (0, -30, 130), 0., 33, 6.3, (0, -80, 130)), (490, (0, -92, 152), (0, 0, 138), 1., 31, 6.3, (0, -40, 140)), (495, (0, -14, 138), (0, 40, 134), 3., 30, 6.3, (0, 10, 138))])
    return K(f)
