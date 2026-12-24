"""216-312: Dr. Menon hangs the head, very slowly. A drop runs down the glass."""
from ten.committee.things import *
BOUNCES = (4, 2)
def build(F):
    FR = list(F); cam = begin(45); room(FR, fill=.8); stand_(FR); x, y = laid(2)[2]; hx = (-22, 27, 26); dm = principled('c-drop', '#F2F7FF', rough=.03, trans=1., ior=1.33); g_ = np.random.default_rng(3)
    lens_ = np.array([x+34, y-26, 0]); a0 = math.atan2(lens_[1]-y, lens_[0]-x); R_ = lambda z: 2.95+.43*(z-.2)/11.1; P, F_, k = [], [], 0
    for j in range(46):                                                                      # cold water: the glass is wet outside
        a, z, r = a0+g_.uniform(-1.3, 1.3), g_.uniform(1., 8.6), g_.uniform(.05, .13)
        if abs(a-a0-.10) < .09: continue
        P.append((*ball_part((x+R_(z)*math.cos(a), y+R_(z)*math.sin(a), z), r, (1, 1, 1.25), 7, 10), 0))
    merged('dew', P, [dm], True)
    z_ = lambda f: float(np.interp(f, (236, 244, 250, 262, 268, 284, 290, 300), (8.4, 8.2, 7.0, 6.7, 5.2, 4.7, 2.2, .35))); a = a0+.10; d = ball('tear', .36, principled('c-tear', '#CFE2FF', rough=.03, coat=1., coat_rough=.01, trans=.55, ior=1.33, spec=1.), (0, 0, 0), 28); bake(d, FR, [Matrix.Translation((x+(R_(z_(f))+.06)*math.cos(a), y+(R_(z_(f))+.06)*math.sin(a), z_(f))) @ Matrix.Diagonal((1, 1, 1.35+.25*clamp(z_(f-1)-z_(f+1)), 1)) for f in FR])
    K = lambda t, q, roll, fs, fo, e: (t, q[0], q[1], roll, q[2], fs, fo, e)
    seen = [(z_(f), min(8.4, 8.4)) for f in FR]; V = [[(x+(R_(zz)+.015)*math.cos(a+q*.05*min(1, (8.4-zz)*2)), y+(R_(zz)+.015)*math.sin(a+q*.05*min(1, (8.4-zz)*2)), max(zz, .3)) for zz in np.linspace(8.4, min(z0, 8.39), 24) for q in (-1, 1)] for z0, _ in seen]; tr = mesh_obj('trail', V[0], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(23)], clear('c-trail', (.86, .94, 1.), .16, .8), True); len(FR) > 1 and shape_anim(tr, FR, V)
    pc = shots([K(213, por(2, -22, 86, 32, 112, 9, -3), 4., 5.6, (-34, 33, 38), None), K(236, por(2, -20, 80, 26, 104, 9, -3), 2.5, 5., (-31, 32, 38), smooth), K(254, por(2, -16, 74, 21, 92, 8, -2), 1., 5., (-27, 31, 32), smooth), K(276, ((x+34, y-26, 11.5), (x-.5, y-1.5, 5.8), 40.), 0., 11., (x+2.2, y-2.2, 6), smooth), K(315, ((x+31, y-23.5, 9.5), (x-.5, y-1.5, 5.2), 42.), -1., 11., (x+2.2, y-2.2, 5), None)])
    Cam(cam, pc, FR); return None, lambda f: dict(bloom=.12, vig=.20, contrast=1.10, sat=1.02)
