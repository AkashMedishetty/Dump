"""396-492. The mark on the disc, and its last dot stands 2 mm wrong. For a moment."""
from ten.twomm.things import *
from ten.card.c01_card import solid_, islands, rise
A = START['b09_mark']; MW, MZ, D, TS = 74., 20.4, 300., film.E.SHIFT-START['b09_mark']
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); sn = daylight(az=-138., el=40., power=5.6, hex_='#FFF0DA', sky_hex='#4C84FF', sky=.46, angle=.35); from ten.wall.things import plaster_
    K = 5.2; cl = plaster_('q-cloth', '#2A68F8', '#1C55E2', .10, up=.24, spec=.28); t = mesh_obj('table', [(-900*K, 0, -900*K), (900*K, 0, -900*K), (900*K, 0, 900*K), (-900*K, 0, 900*K)], [(0, 1, 2, 3)], cl, False); t.scale = (1/K,)*3; wt = coat('q-mark', '#F6F8FC', .26, .05); fm = flat_mark(MW, 0, MZ); st = [(P, f_) for P, f_, k in fm if k == 'stroke']; dt = [(P, f_) for P, f_, k in fm if k == 'dot']
    for i, (P, f_) in enumerate(islands(*st[0])): x = P[:, 0].min(); t0 = 0 if x < -MW*.12 else 3 if x < MW*.14 else 6; o = solid_(P, f_, wt, 'stroke', 3.6, .62); bake(o, FR, [Matrix.Diagonal((1, rise(T_(f), t0), 1, 1)) for f in FR])
    r0 = np.mean([np.linalg.norm(np.asarray(P)-np.mean(P, 0), axis=1).mean() for P, _ in dt])
    for i, ((P, f_), t0) in enumerate(zip(sorted(dt, key=lambda x: np.mean([p[0] for p in x[0]])), (9, 11, 13))):
        c = np.mean(P, 0); a = np.linspace(0, math.pi/2, 20); o = lathe('dot', [(0, 3.9)]+[(r0-.75+.75*math.sin(q), 3.15+.75*math.cos(q)) for q in a]+[(r0, 0)], wt, 128); M = []
        for f in FR:
            t = T_(f); u = t-t0; h = 40*max(0, 1-(u+5)/5.)**2 if u < 0 else 1.6*abs(math.sin(u*.8))*math.exp(-u/2.4); k = 0.
            if i == 2: v = t-TS; k = 1. if v <= 0 else 1-out3(ramp(v, 0, 3))-(.16*math.exp(-(v-3)/2.2)*math.sin((v-3)*1.2) if v > 3 else 0)
            M.append(Matrix.Translation((c[0]+1.25*k, -h, c[1]-.55*k)) @ Matrix.Rotation(math.pi/2, 4, 'X'))
        bake(o, FR, M, [T_(f) > t0-6 for f in FR])
    w, l = gobo(sn, (-6, 0, 14), dist=170., bars=(9, 8), pitch=(56., 64.), bar=3.4, leaves=0, frame_=700.); W0 = w.matrix_world.copy(); bake(w, FR, [W0 @ Matrix.Translation((.10*T_(f), -.05*T_(f), 0)) for f in FR])
    Cam(cam, lambda f: dict(loc=(0, -(D+18*(1-out5(ramp(T_(f), -2, 26)))-.10*T_(f)), 0), at=(0, 0, 0), up=(0, 0, 1), lens=50., fstop=9., focus=D-4.), FR); return None, lambda f: dict(bloom=.08, vig=.12, contrast=1.08, sat=1.03)
