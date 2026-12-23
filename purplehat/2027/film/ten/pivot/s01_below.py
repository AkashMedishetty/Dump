"""0-144. The stairs. A sofa that wanted to go round the corner. From below, close at the wall, from above; at every word it turns until it meets the other wall."""
from ten.pivot.things import *
from ten import film
BOUNCES = (5, 3)
def fallen(f, t0=124, y0=CY-150., z0=44.):
    """The cushion that gives up: it slides off and flops down the steps."""
    if f < t0: return None
    t = f-t0; K = [(0, (-34, y0, 66), 0), (6, (-36, -290, 30), 70), (9, (-36, -318, 12), 118), (13, (-37, -350, 0), 190), (16, (-37, -372, -26), 240), (20, (-38, -404, -36), 318), (24, (-38, -428, -58), 360), (30, (-38, -438, -72), 368)]
    p = [np.interp(t, [k[0] for k in K], [k[1][i] for k in K]) for i in range(3)]; a = np.interp(t, [k[0] for k in K], [k[2] for k in K]); hop = 9*abs(math.sin(math.pi*clamp((t-9)/7))) if 9 < t < 16 else 7*abs(math.sin(math.pi*clamp((t-16)/8))) if 16 < t < 24 else 0; return Matrix.Translation((p[0], p[1], p[2]+hop)) @ Matrix.Rotation(math.radians(12), 4, 'Z') @ Matrix.Rotation(math.radians(a), 4, 'X')
def build(F):
    FR = list(F); s = film.shot((min(FR)+max(FR))//2)[0]; cam = begin(34); sunlight(); B = empty('building'); stairs(B); niche(); top = s == 's03_above'; so = sofa('sofa', (0,) if top else ()); bake(so, FR, [jam(f) for f in FR])
    if top:
        ve, w = velvet('p-velvet', '#1238D8', '#8FB2FF'), principled('p-welt', '#8FB4FF', rough=.6, spec=.2); c = cushion(ve, w); W_ = (L-38.)/3; bake(c, FR, [fallen(f) or jam(f) @ Matrix.Translation((-W_, -9., 38.5)) for f in FR])
    for i, (f0, sd, k) in enumerate(THUDS):
        if min(FR)-26 < f0 <= max(FR) and k > .6: dust(FR, (sd*(HW-1.5), CY-70., 128. if sd > 0 else 40.), f0, 40, 20+i)
    rbox('scuff', .3, 34, 2.2, .1, principled('p-scuff', '#5C86F0', rough=.8), loc=(HW-.1, CY-88., 131.)).visible_shadow = False
    if s == 's01_below': pc = path_cam([(-3, (-34., -760., 6.), (4., -180., 78.), -1.5, 40, 9.), (20, (-30., -736., 4.), (3., -180., 76.), -1., 40, 9.), (62, (-22., -680., 0.), (0., -180., 76.), 1., 40, 9.)]); A = 0
    elif s == 's02_corner': pc = path_cam([(-3, (6., -452., 196.), (86., -190., 122.), 4., 44, 5.), (14, (8., -446., 192.), (86., -190., 122.), 3., 45, 5.), (38, (16., -430., 184.), (84., -190., 118.), 1., 47, 5.)]); A = 60
    else: pc = path_cam([(-3, (0., -350., 540.), (0., -232., 40.), 0., 40, 11.), (28, (2., -352., 525.), (0., -238., 34.), 1., 41, 11.), (50, (4., -385., 500.), (0., -300., 0.), 2., 41, 11.)]); A = 96
    Cam(cam, lambda f: pc(f-A), FR); return None, lambda f: dict(bloom=.07, vig=.16, contrast=1.08, sat=1.04)
