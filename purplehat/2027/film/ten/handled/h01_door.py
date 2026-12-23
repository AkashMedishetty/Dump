"""0-60: "Handled." stands on a thick blue double door in the morning sun. The brass lever goes down, clack, and the door takes the lens with it into the light.
580-720: the same door falls shut. It carries the mark, whose last dot is the brass key plate; then the letters of the title come out of the door again: first frame."""
from ten.handled.things import *
A, B = START['h01_door'], START['h09_mark']; BOUNCES = (4, 2); L0 = 13.2; YB = -6.2; Z0 = 105.; HX = 95.; EDGE = -8.9          # length of the lever's grip, how far it stands off the door, its height, the hinge, the leaf's free edge
SHUT = 20; FS_ = 172
E0 = (Vector((0, YB, Z0)), Vector((L0, YB, Z0)))
MATCH = pin(*E0, el=0., lens=50.)
def swing(f):
    """How far the leaf stands open (degrees), and how far the lever is down."""
    if f < 300: t = f-A; o = 74*in2(ramp(t, 33, 66)); l = 5*math.sin(math.pi*ramp(t, 15, 21))+36*back(ramp(t, 26, 31), 1.4)*(1-back(ramp(t, 40, 47), 1.2)); return o, l
    t = f-B; o = 66*(1-in2(ramp(t, -6, SHUT))); k = settle(t, SHUT, 1.5, 3., 1.); return max(o+1.1*abs(k)*(t > SHUT), 0.), 30*(1-back(ramp(t, SHUT-1, SHUT+4), 1.5))*smooth(ramp(t, 5, 12))
def leaf(side, blue, d2):
    """One leaf, front at y = 0, 5.6 thick; its panel stands in a stepped frame."""
    W_ = HX-EDGE; root = empty('leaf', (HX, 0, 0)) if side > 0 else empty('leaf', (EDGE-.35-W_, 0, 0)); x0 = -W_ if side > 0 else 0.; b = rbox('slab', W_, 5.6, 232., .35, blue, loc=(x0+W_/2, 2.8, 118.), parent=root)
    n = 9; w = 2.9; V, F = [], []                                                            # reeds above and below: the lock rail between them is smooth
    for z0, z1 in ((Z0+14.6, 230.), (4., Z0-24.4)):
        for i in range(int(W_/w)-1):
            c = x0+(W_-(int(W_/w)-1)*w)/2+(i+.5)*w; b_ = len(V)
            for z, s in ((z0, 0.), (z0+.5, .72), (z0+1.4, 1.), (z1-1.4, 1.), (z1, 0.)): V += [(c-w/2*math.cos(math.pi*j/n), -.95*s*math.sin(math.pi*j/n)-.01, z) for j in range(n+1)]
            F += [(b_+r*(n+1)+j, b_+r*(n+1)+j+1, b_+(r+1)*(n+1)+j+1, b_+(r+1)*(n+1)+j) for r in range(4) for j in range(n)]
    mesh_obj('reeds', V, F, blue, True, root); return root
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= B; cam = begin(50); s_ = daylight(az=229, el=33, power=5.4, hex_='#FFEBD0', sky_hex='#6E9BFF', sky=.45, angle=.45); _, lv_ = gobo(s_, (10., 0., 109.), 130, (2, 3), (27., 30.), 1.7, 34, 11, 19, (12, -2), 420)
    G0 = lv_.matrix_world.copy(); sw = lambda f: (lambda w: 1.5*math.sin(12*w)+.8*math.sin(29*w))(2*math.pi*f/720.); bake(lv_, FR, [G0 @ Matrix.Translation((-20, 34, 0)) @ Matrix.Rotation(math.radians(1.3*sw(f)), 4, 'Z') @ Matrix.Translation((20, -34, 0)) for f in FR])          # the branch moves in the wind, the same at 0 and 720
    bl = gloss_blue(); br = gold(); wh = principled('d-white', '#FCFCFA', rough=.38, spec=.35, coat=.25, coat_rough=.2, emit=.45); R = leaf(1, bl, None); L_ = leaf(-1, bl, None)
    st = brass('d-edge', '#D8A850', .22); rbox('strip', .5, 3.4, 232., .1, st, loc=(EDGE-HX+.18, 2.8, 118.), parent=R)
    # the lever
    hw = empty('rose', (-HX, 0, Z0), R); turned_('plate', [(0, -.9), (2.9, -.9), (3.12, -.72), (3.2, -.45), (3.2, 0), (0, 0)], br, 96, hw, (0, 0, 0), 'y').rotation_euler = (math.pi/2*-1, 0, 0)
    lv = empty('lever', (0, 0, 0), hw); tube('neck', bez((0, .3, 0), (0, -2.6, 0), (0, -4.6, 0), (.35, -5.75, 0), (1.5, YB, 0), (3.2, YB, 0), n=10), 1.2, br, 48, 6, lv); g = bar(L0-.6, 1.3, br, lv, .14, 'grip', 72, .8); g.location = (.6, YB, 0)
    ky = empty('key', (-HX, 0, Z0-9.5), R)
    # the letters
    k = MATCH; q = 1/(1920*k['lens']/36.); ex = lambda x, y: on_plane(k, x, y, 0.); px = (ex(541, 700)-ex(540, 700)).length; X1 = 930; w = advance('Handled.', 1.); size = 826*px/w; P0 = ex(X1-826, 1392); T = []
    for i, (ch, o, x, w_) in enumerate(solid('Handled.', size, wh, .62, .05)):
        o.parent = R; T.append((o, x, w_)); up_ = [back(ramp(f-B, 104+1.2*i, 110+1.2*i), 1.5) if f > 300 else 1. for f in FR]; bake(o, FR, [Matrix.Translation((P0.x-HX+x-w_/2, .80-1.42*u, P0.z)) @ Matrix.Rotation(math.pi/2, 4, 'X') for u in up_], [u > .01 for u in up_])
    if late: mark_(R, wh, br, FR)
    bake(R, FR, [Matrix.Translation((HX, 0, 0)) @ Matrix.Rotation(math.radians(-swing(f)[0]), 4, 'Z') for f in FR]); bake(L_, FR, [Matrix.Translation((EDGE-.35-(HX-EDGE), 0, 0)) @ Matrix.Rotation(math.radians(1.05*swing(f-1.5)[0]), 4, 'Z') for f in FR]); bake(lv, FR, [Matrix.Rotation(math.radians(swing(f)[1]), 4, 'Y') for f in FR])
    # behind the door: morning
    mo = emission('d-morning', '#FFF2DA', 5.2); o = wall_y(520., mo, 1500., 100., 'morning'); o.visible_diffuse = False; a = area('dawn', (-30, 150, 150), (0, 0, 105), 150, 3.4e6, '#FFE9C4', 220); a.visible_glossy = False
    area('strip', (-46, -52, 128), (0, 0, Z0), 7, 9000., '#FFFFFF', 90); area('low', (30, -90, 40), (0, 0, Z0), 60, 9000., '#8FB2FF'); area('warm', (60, -30, 150), (6, -4, Z0), 14, 12000., '#FFC27A')
    shine((-60, -110, 190), (0, YB, Z0), 90, 60, 3.2, '#FFF4E2'); shine((10, -120, 20), (0, YB, Z0), 160, 30, 1.6, '#FFE9C8')
    global WHERE; WHERE = dict(e1=(lv, (0, YB, 0)), e2=(lv, (L0, YB, 0)))
    def ends(f): o, l = swing(f); H = Matrix.Translation((HX, 0, 0)) @ Matrix.Rotation(math.radians(-o), 4, 'Z'); c = H @ Vector((-HX, YB, Z0)); e = H @ Vector((-HX+L0, YB, Z0)); return c, e          # the bar as if it were not pressed: the lens rides on the door
    if late: P = pins([(-4, dict(el=8, lens=30)), (4, dict(el=5, lens=34)), (14, dict(el=2, lens=40, n=330, roll=4)), (SHUT, dict(lens=46, n=345, roll=2)), (34, dict(el=0, lens=50, n=372, cy=770)), (62, dict(n=388, cy=766)), (92, dict(n=398, cy=764)), (112, dict()), (118, dict()), (140, dict(yaw=-9, n=438)), (143, dict(yaw=-9, n=438))])
    else: P = pins([(-6, dict(yaw=-9, n=438)), (0, dict(yaw=-9, n=438)), (20, dict()), (28, dict()), (36, dict(n=402, el=2)), (47, dict(n=330, el=7, lens=38, roll=-5, cx=585)), (56, dict(el=9, lens=31)), (64, dict(el=11, lens=28))])
    t0 = B if late else A; Cam(cam, lambda f: pin(*ends(f), **P(f-t0)), FR)
    fl = lambda f: in2(ramp(f-A, 40, 60)) if f < 300 else 1-out3(ramp(f-B, 0, 18)); return None, lambda f: dict(bloom=.08+.25*fl(f), vig=.14, contrast=1.09, sat=1.02, ev=1.1*fl(f)*(.4 if f > 300 else 1))
def mark_(R, wh, br, FR):
    """The mark over the lever, name and sentence under it; all of it goes back into the door at the end."""
    W = 19.6; gone = lambda f, k=0: in3(ramp(f-B, 98+k, 105+k)); root = empty('m', (0, 0, 0), R); k_ = MATCH; c = on_plane(k_, 540, 500, 0.); th = .5
    sink = lambda i: [Matrix.Translation((0, .56*(1.-back(ramp(f-B, 26+2.5*i, 33+2.5*i), 1.2))+.62*gone(f, i), 0)) for f in FR]
    for j, (V, F, kind) in enumerate(flat_mark(W, 0, 0)):
        S = empty('s', (c.x-HX, 0, c.z), root)
        o = mesh_obj('mk', [(x, 0, z) for x, z in V], [tuple(q) for q in F], wh, False, S); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = th; m.offset = -1 if False else 1
        if j == 3 or (kind == 'dot' and j == len(flat_mark(W, 0, 0))-1): o.data.materials[0] = principled('d-dot', '#F0B850', rough=.3, metal=.55, emit=.3)
        bake(S, FR, [Matrix.Translation((c.x-HX, 0, c.z)) @ M for M in sink(j)])
    for i, (s, sz, y, face) in enumerate((('PurpleHat Events', 62, 1010, 'AnekLatin-ExpandedSemiBold'), ('We compose experiences.', 46, 1098, 'AnekLatin-ExpandedMedium'))):
        p = on_plane(k_, 540, y, 0.); px = (on_plane(k_, 541, y, 0.)-p).length; S = empty('s', (0, 0, 0), root); text(s, sz*px/TYPE_K, wh, (p.x-HX, 0, p.z), (math.pi/2, 0, 0), face, .10, 'CENTER', S, .01); bake(S, FR, [Matrix.Translation((0, .14-.2*out3(ramp(f-B, 38+7*i, 46+7*i))+.3*gone(f, 2+i), 0)) for f in FR])
