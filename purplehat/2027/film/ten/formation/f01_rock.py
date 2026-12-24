"""0-96: before sunrise. The lens glides a hand's breadth over cold granite; before it stand boulders as big as houses, one resting on another at a single point. The first ray strikes the top one and runs down."""
from ten.formation.rock import *
A = START['f01_rock']; BOUNCES = (3, 2); X, Y = C_ROCK
def rocks(streak=.8):
    """The great pile: three that carry, one that balances. And others, all round, back to the horizon."""
    m = granite('g-big', streak=streak, crack=0); O = [boulder('base', (560, 470, 330), 3, m, 7, .9, 2.8, loc=(X-70, Y, 215), rot=(0, .05, .3)), boulder('left', (330, 300, 250), 8, m, 6, 1., 2.6, loc=(X-690, Y+120, 170), rot=(0, 0, 1.1)), boulder('right', (300, 340, 215), 12, m, 6, 1., 2.6, loc=(X+610, Y-120, 140), rot=(0, .1, .2)), boulder('top', (330, 300, 372), 21, m, 7, .95, 2.4, loc=(X-20, Y-10, 880), rot=(.10, -.13, .5)), boulder('small', (120, 105, 84), 31, m, 6, 1., 2.5, loc=(X+330, Y-500, 60), rot=(0, 0, .4))]
    hills(m, X, Y, 2400, 9000, 60, 5, 20, 160)
    return O
def SUN_(t): return 202.+.03*t, .7+8.6*smooth(ramp(t, 24, 104))
PC = path_cam([(-3, (-60, 1046, 10.5), (0, 3300, 540), 0., 24, 11., (0, 1118, 6)), (24, (-44, 1092, 11.5), (0, 3300, 580), 0., 24, 11., (0, 1200, 8)), (50, (-10, 1290, 32), (0, 3300, 640), 0., 24, 11., (0, 2900, 100)), (99, (30, 1620, 120), (0, 3300, 640), 0., 24, 11., (0, 3000, 300))])
def rake(FR, k):
    """A little light from the side, low over the rock before the lens: it wakes the crystals."""
    a = area('rake', (-330, 1330, 46), (0, 1160, 0), 70, 1., '#EEF0FF', 26); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [4.2e5*k(f)+1. for f in FR])
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); daytime(FR, lambda f: hours(T_(f), [(0, DAWN), (22, DAWN), (40, RAY), (96, RAY)]), lambda f: SUN_(T_(f))); gm = granite('g-ground')
    land(gm, None, False); rocks(); rake(FR, lambda f: 1-smooth(ramp(T_(f), 30, 60)))
    d = to_sun(202., 0); e = Vector((-d.y, d.x, 0)); c = Vector((X, Y, 0))+d*9000; ridge = [c+e*q+Vector((0, 0, 1290+70*math.sin(q*.004)+40*math.sin(q*.013))) for q in range(-6000, 6001, 150)]; n = len(ridge); shade_only(mesh_obj('ridge', [tuple(q) for q in ridge]+[(q.x, q.y, -100) for q in ridge], [(i, i+1, n+i+1, n+i) for i in range(n-1)], gm, False))          # hills on the other side hold the light back
    st = principled('g-grass', '#B08A4A', rough=.8, spec=.1); grass([(-70, 1420, 0), (64, 1530, 0), (-150, 1700, 0), (170, 1800, 0), (40, 2050, 0)], st)
    Cam(cam, lambda f: PC(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.14, contrast=1.12, sat=1.05, ev=mix(.95, .45, smooth(ramp(T_(f), 30, 90))))
