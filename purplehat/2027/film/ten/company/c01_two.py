"""0-78: a table for two in the morning sun. A card, one blue glass, two chairs, nobody. On the third beat the second glass comes sliding in.
756-780: the same table again. The lens comes down out of the white linen and is where it was."""
from ten.company.things import *
A, B = START['c01_two'], START['c09_again']; BOUNCES = (4, 2); G1, G2 = (7.9, -3.6), (17.0, -5.0); SLIDE = (30, 41); CARD = (-4.0, 1.5); WALL = 118.
def build(F):
    FR = list(F); cam = begin(50); deep_rays(); s = daylight(az=212, el=30, power=6.6, hex_='#FFF0DC', sky_hex='#7FA6FF', sky=.40, angle=.45); s['dir'] = tuple(s['dir'])
    gobo(s, (3, 20., 14.), 200, (4, 4), (40., 44.), 2.6, 30, 5, 30, (-14, 14), 700)
    mesh_obj('wall', [(-700, WALL, -80), (700, WALL, -80), (700, WALL, 700), (-700, WALL, 700)], [(0, 1, 2, 3)], coat('c-wall', '#1F5BEA', .7, .06, spec=.2), False); mesh_obj('floor', [(-700, -700, -75), (700, -700, -75), (700, WALL, -75), (-700, WALL, -75)], [(0, 1, 2, 3)], walnut('c-floor', axis=0, s=.5), False)
    round_cloth(43., 34., linen('c-linen1', crease=26., wrinkle=1.)); chair((-17, 58, -71), -64); chair((24, 62, -71), -112)
    c = tent(size=1.76); c.location = (*CARD, 0); c.rotation_euler = (0, 0, math.radians(7))
    global WHERE; g1 = tumbler((*G1, 0)); WHERE = dict(glass=(g1, (0, 0, 9.6)), card=(c, (0, 0, 14))); throw(s, (*G1, 0))
    t_ = lambda f: f if f < B else 0; g2 = tumbler((*G2, 0), rot=.3); th2 = throw(s, (*G2, 0)); M, M2 = [], []; vis = [SLIDE[0]-3 <= f < 300 for f in FR]
    for f in FR: u = ramp(f, *SLIDE); x = 40*(1-out3(u))**1.15+.35*math.exp(-(max(f-SLIDE[1], 0))/2.5)*math.sin(max(f-SLIDE[1], 0)*1.3); y = -7.*(1-out3(u)); M.append(Matrix.Translation((G2[0]+x, G2[1]+y, 0)) @ Matrix.Rotation(.3+1.6*(1-out3(u)), 4, 'Z')); M2.append(Matrix.Translation((G2[0]+x, G2[1]+y, 0)) @ th2.matrix_basis.to_3x3().to_4x4())
    bake(g2, FR, M, vis); bake(th2, FR, M2, vis)
    window_card((-60, -80, 60), (6, 0, 6), 46, 62, 7.)
    area('front', (-40, -90, 60), (0, 0, 6), 60, 26000., '#DCE8FF')
    P0 = (0, (.6, -63., 15.), (1.6, 0, 3.4), 0., 50, 5.6, (1., -2.2, 6.))
    a = path_cam([(-3, *P0[1:]), (14, (.9, -61.5, 14.4), (1.8, 0, 3.5), 0., 50, 5.6, (1., -2.2, 6.)), (30, (7., -44., 10.5), (4.6, 0, 5.0), 1., 48, 5.6, (4., -3., 6.)), (44, (12., -35., 8.8), (8.2, 0, 5.0), 1.5, 47, 5.6, (9., -4., 6.)), (62, (13.5, -28., 8.0), (10.2, 0, 5.0), 1., 48, 5.6, (10., -4.6, 6.)), (80, (12.2, -17., 8.4), (11.1, 0, 6.6), -2., 50, 6.3, (11., -4.8, 7.5))])
    b = path_cam([(-2, (4., -7., 9.), (3.6, 1., 0.), 12., 40, 8., (3.6, 0., 0.)), (8, (3., -30., 24.), (2.8, 0, 3.), 5., 45, 5.6, (1.5, -2., 4.)), (17, (.7, -61., 16.), (1.6, 0, 3.4), .4, 50, 5.6, (1., -2.2, 6.)), (24, *P0[1:])])
    Cam(cam, lambda f: a(f) if f < 300 else b(f-B), FR); return None, lambda f: dict(bloom=.07, vig=.12, contrast=1.10, sat=1.04)
