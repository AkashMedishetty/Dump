"""72-144: apply. The tile lies in the groove of a long white console and slides towards us. Behind it, field after field fills itself with raised letters, and a brass switch flips at the end of every line."""
from ten.app.things import *
A = START['p02_apply']; BOUNCES = (8, 2); ROWS_ = (('Name', 'Zoya'), ('City', 'Hyderabad'), ('Date', '12.03.27'), ('Meal', 'Veg'), ('Seat', 'B 14'), ('Table', 'Seven'), ('Name', 'Kiran'), ('City', 'Pune')); P_ = 10.4; GX = -7.6; FX0, FX1 = .9, 17.6; SX = 21.6
way = lambda t: 46.-6.*out5(ramp(t, 0, 5))-68.*(.62*ramp(t, 6, 58)+.38*smooth(ramp(t, 5, 58)))                      # y of the tile
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = daylight(az=152, el=36, power=5.4, hex_='#FFE6C4', angle=.5); gobo(s_, (4, 6, 0), 130, (2, 4), (34., 34.), 2.0, 34, 9, 20, (4, 4), 420)
    W0, W1, Y0_, Y1_ = -16.6, 27.4, -70., 66.; wh = white_('a-console', '#F7F7F5', .34); dk = walnut('a-walnut', '#8A5430', '#4A2814', axis=1); DP = 1.0
    plane_('table', -500, 500, -400, 700, floor_blue(), -9.)
    # the console: a thick white block with real recesses
    def hole(x0, x1, y, h, r): return [(x+(x0+x1)/2, z+y-h/2) for x, z in rounded(x1-x0, h, r, 7)]
    ys = [30.-P_*i for i in range(len(ROWS_))]; H_ = [hole(FX0, FX1, y, 6.0, 1.7) for y in ys]+[hole(SX-1.5, SX+1.5, y, 5.4, 1.5) for y in ys]+[hole(GX-6.55, GX+6.55, (Y0_+Y1_)/2-2, Y1_-Y0_-14, 3.4)]
    out = sq(W1-W0, Y1_-Y0_, 5.)+[(W0+W1)/2, (Y0_+Y1_)/2]; o = cut_sheet('top', out, [np.array(h)[::-1] for h in H_], DP, [wh, wh], 1); o.matrix_world = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    slab_('bed', out, -8.8, -DP+.002, white_('a-bed', '#F1F2F4', .4), .6, None); q = np.array(hole(GX-6.4, GX+6.4, (Y0_+Y1_)/2-2, Y1_-Y0_-14.3, 3.3)); mesh_obj('lane', np.c_[q, np.full(len(q), -DP+.02)], [tuple(range(len(q)))], dk, False)
    ink = ink_(); br = brass('a-brass', '#E6B457', .12); blu = blue_()
    for (lab, val), y, i in zip(ROWS_, ys, range(99)):
        hit = next((t for t in np.arange(-5, 90, .25) if way(t) < y-1.5), 99.)                                         # when the tile has passed this line
        t_ = text(lab, 1.35/TYPE_K, ink, (FX0+.7, y+3.95, .012), (0, 0, 0), 'AnekLatin-ExpandedMedium', 0., 'LEFT')
        for k, (ch, o, x, w) in enumerate(solid(val, 3.4*min(1, 14.8/advance(val, 3.4)), ink if i % 2 == 0 else blu, .42, .05)):
            t0 = hit+k*.75; M = []
            for f in FR: u = T_(f)-t0; h = -1.15+1.5*back(clamp(u/6.), 2.6) if u > 0 else -1.15; M.append(Matrix.Translation((FX0+1.1+x-w/2, y-1.1, h-.35)))
            bake(o, FR, M, [T_(f) > t0 for f in FR])
        turned_('collar', [(0, 0), (1.15, 0), (1.15, .3), (.95, .5), (.6, .55), (0, .55)], br, 40, None, (SX, y, -DP)); lv = empty('lever', (SX, y, -DP+.5)); turned_('arm', [(0, 0), (.34, 0), (.30, 1.6), (.52, 2.6), (.58, 2.95), (.40, 3.25), (0, 3.35)], br, 32, lv)
        bake(lv, FR, [Matrix.Translation((SX, y, -DP+.45)) @ Matrix.Rotation(math.radians(-32+64*back(ramp(T_(f), hit+2.5, hit+6), 1.8)), 4, 'X') for f in FR])
    tile = glass_tile(); M = []
    for f in FR:
        t = T_(f); u = clamp((3-t)/6.); h = 26*u*u; k = math.exp(-(t-3)/2.5)*math.cos((t-3)*1.7) if t > 3 else 0; M.append(Matrix.Translation((GX, way(t), -DP+.05+h+.22*max(k, 0))) @ Matrix.Rotation(math.radians(-1.8*k-9*u), 4, 'X') @ Matrix.Rotation(math.radians(5*u), 4, 'Y'))
    bake(tile, FR, M); global WHERE; WHERE = dict(tile=(tile, (0, 0, 2)))
    area('strip', (-60, 40, 50), (0, 0, 0), 5, 21000., '#FFFFFF', 100); area('front', (40, -120, 60), (0, 0, 0), 60, 30000., '#BFD2FF').visible_glossy = False
    pc = path_cam([(-4, (-7., -20., 58.), (-7.4, 1.2, 0), -4., 42, 8.), (4, (-6., -25., 45.), (-5., 2.5, 0), -5., 38, 8.), (18, (4., -36., 37.), (.6, 3.2, 0), 3., 29, 8.), (38, (9., -33., 40.), (3.2, 4.2, 0), 4.5, 28, 8.), (56, (5., -29., 44.), (2.6, 4., 0), 2., 29, 8.), (66, (-7., -17., 36.), (-7.6, 0., 1.), -2., 36, 8.), (75, (-7.6, -3., 27.), (-7.6, .4, 1.), 0., 36, 9.)])
    def fn(f): t = T_(f); k = pc(t); y = way(t); k['loc'] = (k['loc'][0], k['loc'][1]+y, k['loc'][2]); k['at'] = (k['at'][0], k['at'][1]+y, k['at'][2]); k['focus'] = (GX+3, y+3, 1.); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.02)
