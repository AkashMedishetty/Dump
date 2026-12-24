"""0-56: a glass on a white table in the last sun. One drop falls on its rim: ting. Everything on the table stops, even the flames; then all the glasses look up.
704-728: the evening is back, and the next drop is on its way."""
from ten.planb.things import *
A, B = START['p01_drop'], START['p07_again']; BOUNCES = (9, 2); HIT = 14; G = 7
def T_(f): return f-728 if f > 400 else f
def tm(f):
    """The clock of the table: it stops with the drop."""
    t = T_(f); return float(min(t, HIT) if t < 40 else HIT+(t-40)*1.)
def build(F):
    FR = list(F); cam = begin(50); deep_rays(9, 8); s = golden(az=164., top='#7FA9F6', mid='#FFDCA6', low='#FFB865'); garden(FR, front=False, back_=False, trees=False, keep=lambda x, y: x < 60 and abs(y) < 560, sides=(1,)); T = [tree_mesh(k) for k in (1, 2)]; [tree(T[i % 2], x, y, h, k, i, False) for i, (x, y, h, k) in enumerate(((-3300, -300, 150, 1.6), (-3000, 520, 230, 1.7), (-3400, 1250, 330, 2.0), (-2900, -1100, 260, 1.8), (-3600, 160, 120, 1.9), (-3000, 2000, 260, 2.0), (-2300, 900, 150, 1.1)))]
    pre = lambda t: smooth(ramp(t, -30, -10)) if t < 0 else 1.
    def rock(f, i):
        t = T_(f); up_ = back(ramp(t, 40+.6*(i % 5), 47+.6*(i % 5)), 1.6)*math.radians(9); w = 0 if i == G else math.radians(2.6)*math.sin(tm(f)*.45+i*1.9); sh = math.radians(.9)*settle(t, HIT, 2.6, 3.2) if i == G else 0; return (w*.6, w+sh+up_)
    Tb = Table(FR, sunny=s, rock=rock, tm=tm); K = chair_set(); [chair_at(K, M=seat_M(i)) for i in range(11)]
    for x in (-150,): [post(x, y) for y in (-230, 230)]
    festoon(FR, lambda f: np.vstack([sag((-150, -230, 298), (-150, 230, 298), 46+1.5*math.sin(tm(f)*.12))]), 11, k=lambda f: 11.)
    gx, gy = 12.5, ROW[2]+14.5; rim = Vector((gx+3.6, gy-1.9, HT+HG+.12)); wm = water_mat(); r = .56; d = ball('drop', r, wm, seg=48); d.visible_shadow = False; M, vis = [], []
    for f in FR: t = T_(f); q = HIT-t; h = .0125*q*q+.20*q; w = .05*math.sin(t*.8); M.append(Matrix.Translation(rim+Vector((0, 0, r+max(h, 0)))) @ Matrix.Diagonal((1-w, 1-w, 1.06+2*w, 1))); vis.append(t <= HIT)
    bake(d, FR, M, vis); g = np.random.default_rng(3)
    for i in range(16):                                                                    # what flies up from the rim
        a = g.uniform(0, 6.28); v = Vector((math.cos(a)*g.uniform(.12, .42), math.sin(a)*g.uniform(.12, .42), g.uniform(.45, 1.15))); q = g.uniform(.05, .15); o = ball('spray', q, wm, seg=20); o.visible_shadow = False; bake(o, FR, [Matrix.Translation(rim+v*max(T_(f)-HIT, 0)+Vector((0, 0, -.045*max(T_(f)-HIT, 0)**2))) for f in FR], [HIT < T_(f) < HIT+24 and v.z*(T_(f)-HIT)-.045*(T_(f)-HIT)**2 > -HG for f in FR])
    run_ = ball('run', .22, wm, seg=32); out = Vector((3.6, -1.9, 0)).normalized(); run_.visible_shadow = False                              # and what is left runs down outside
    def rn(f): t = max(T_(f)-HIT, 0); z = HG-.4-.5*ramp(t, 1, 6)-2.6*smooth(ramp(t, 12, 30))-.4*ramp(t, 30, 45); return Matrix.Translation((gx, gy, HT+.1+z)) @ Matrix.Translation(out*(RO(z)+.05)) @ out.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((.55, 1., 1.35, 1))
    bake(run_, FR, [rn(f) for f in FR], [T_(f) > HIT for f in FR])
    area('front', (120, -60, 140), (gx, gy, 82), 60, 26000., '#CFE0FF')
    global WHERE; WHERE = dict(rim=(Tb.glass[G], (0, 0, HG)), drop=(d, (0, 0, 0)))
    at0 = (gx-1., gy+.6, HT+9.6); K_ = [(-26, (gx+35., gy-12.6, HT+12.2), at0, 0., 50, .09, tuple(rim)), (0, (gx+34.5, gy-12.4, HT+12.), at0, 0., 50, .09, tuple(rim)), (18, (gx+34.8, gy-12.5, HT+12.), at0, 0., 50, .09, tuple(rim)), (42, (gx+62., gy-40., HT+27.), (gx-14, gy+18, HT+13), -1.5, 40, .09, (gx, gy, HT+8)), (58, (gx+72., gy-46., HT+32.), (gx-16, gy+20, HT+18), -2., 38, .09, (gx, gy, HT+8))]; pc = path_cam(K_)
    def fn(f): t = T_(f); return whip(pc(t), 62*in3(ramp(t, 48, 57)), 9*in2(ramp(t, 48, 57)))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12, vig=.13, contrast=1.10, sat=1.04, warm=.03, ev=.15)
