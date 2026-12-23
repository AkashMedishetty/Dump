"""372-480. The wall turns once more. On its other side stands who did it."""
from ten.pivot.things import *
from ten.card.c01_card import solid_, islands
A = START['s07_mark']; MW, MZ, D = 70., 19.5, 300.
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); sn = daylight(az=-138., el=40., power=6.3, hex_='#FFF0DA', sky_hex='#4C84FF', sky=.36, angle=.42); wh = plaster_('p-white2', '#F6F6F4', '#E8EBF1', .5, up=.5, spec=.2); bl = plaster_('p-blue2', '#2A68F8', '#1C55E2', .30, up=.55, spec=.30); mk = principled('p-mark', '#FFFFFF', rough=.34, coat=.35, coat_rough=.12, spec=.5); K = 1.; r = empty('door')
    a = rbox('front', 170, 5, 330, .6, bl, loc=(0, 2.6, 0), parent=r); b = rbox('rear', 170, 5, 330, .6, wh, loc=(0, 7.7, 0), parent=r); [setattr(solid_(P, f_, mk, 'stroke'), 'parent', r) for q in ([(P, f_) for P, f_, k in flat_mark(MW, 0, MZ) if k == 'stroke'][0],) for P, f_ in islands(*q)]
    for P, f_, k in flat_mark(MW, 0, MZ):
        if k == 'dot': solid_(P, f_, mk, 'dot', 4.8, .6).parent = r
    for x in (-1, 1): rbox('jamb', 300, 12, 700, .6, wh, loc=(x*(85.8+150), 5, 0))
    rbox('shaft', 700, 5, 700, .5, principled('p-shaft', '#0F2C96', rough=.8), loc=(0, 130, 0))
    def ang(f): t = T_(f); return 180*(1-quint(ramp(t, -4, 13)))-3.2*math.exp(-(t-13)/4.)*math.sin((t-13)*.75)*(t > 13)
    bake(r, FR, [Matrix.Translation((0, 5, 0)) @ Matrix.Rotation(math.radians(ang(f)), 4, 'Z') @ Matrix.Translation((0, -5, 0)) for f in FR]); w, l = gobo(sn, (6, 0, 4), dist=170., bars=(2, 3), pitch=(56., 62.), bar=4.2, leaves=54, seed=6, spread=60., frame_=700.); W0 = w.matrix_world.copy(); bake(w, FR, [W0 @ Matrix.Translation((.10*T_(f), -.05*T_(f), 0)) for f in FR])
    Cam(cam, lambda f: dict(loc=(1.2*math.sin(T_(f)/40.), -(D+18*(1-out5(ramp(T_(f), -2, 26)))-.10*T_(f)), 0), at=(0, 0, 0), lens=50., fstop=8., focus=D-4.), FR); return None, lambda f: dict(bloom=.10, vig=.12, contrast=1.08, sat=1.03)
