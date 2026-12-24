"""480-576. The mark in porcelain on blue, and its three dots are cups, full to the brim with milk."""
from ten.onbreak.things import *
from ten.card.c01_card import solid_, islands, rise
A = START['b09_mark']; MW, MZ, D = 74., 20.4, 300.
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); sn = daylight(az=-138., el=40., power=6.2, hex_='#FFF0DA', sky_hex='#4C84FF', sky=.42, angle=.42); K = 5.2; from ten.wall.things import plaster_
    cl = plaster_('o-cloth', '#2A68F8', '#1C55E2', .12, up=.30, spec=.25); t = mesh_obj('table', [(-900*K, 0, -900*K), (900*K, 0, -900*K), (900*K, 0, 900*K), (-900*K, 0, 900*K)], [(0, 1, 2, 3)], cl, False); t.scale = (1/K,)*3; ch = china(); fm = flat_mark(MW, 0, MZ); st = [(P, f_) for P, f_, k in fm if k == 'stroke']; dt = [(P, f_) for P, f_, k in fm if k == 'dot']
    for i, (P, f_) in enumerate(islands(*st[0])): x = P[:, 0].min(); t0 = 0 if x < -MW*.12 else 3 if x < MW*.14 else 6; o = solid_(P, f_, ch, 'stroke', 3.6, .62); bake(o, FR, [Matrix.Diagonal((1, rise(T_(f), t0), 1, 1)) for f in FR])
    me = cup_mesh(level=5.55, milk=True, ear=False); r0 = np.mean([np.linalg.norm(np.asarray(P)-np.mean(P, 0), axis=1).mean() for P, _ in dt]); s = r0/3.92
    for i, ((P, f_), t0) in enumerate(zip(sorted(dt, key=lambda x: np.mean([p[0] for p in x[0]])), (9, 11, 13))):
        c = np.mean(P, 0); o = link(bpy.data.objects.new('cup', me)); M = []
        for f in FR: u = T_(f)-t0; h = 46*max(0, 1-(u+5)/5.)**2 if u < 0 else 2.2*abs(math.sin(u*.8))*math.exp(-u/2.6); w = 5*math.exp(-max(0, u)/6.)*math.sin(max(0, u)*1.0) if u > 0 else 0; p2 = 4*math.exp(-(T_(f)-38)/5.)*math.sin((T_(f)-38)*1.1) if T_(f) > 38 else 0; M.append(Matrix.Translation((c[0], -h, c[1])) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians((-38, 52, -28)[i]), 4, 'Z') @ Matrix.Rotation(math.radians(.35*(w+p2)), 4, 'Y') @ Matrix.Scale(s, 4))
        bake(o, FR, M, [T_(f) > t0-6 for f in FR])
    w, l = gobo(sn, (-6, 0, 14), dist=170., bars=(1, 1), pitch=(124., 92.), bar=4.2, leaves=0, frame_=700.); W0 = w.matrix_world.copy(); bake(w, FR, [W0 @ Matrix.Translation((.10*T_(f), -.05*T_(f), 0)) for f in FR])
    Cam(cam, lambda f: dict(loc=(0, -(D+18*(1-out5(ramp(T_(f), -2, 26)))-.10*T_(f)), 0), at=(0, 0, 0), up=(0, 0, 1), lens=50., fstop=9., focus=D-4.), FR); return None, lambda f: dict(bloom=.08, vig=.12, contrast=1.08, sat=1.03)
