"""120-180: "Two." Sixty organ pipes rise out of the floor behind the microphone like a choir, and hold one chord. Light runs up them."""
from ten.miccheck.things import *
A = START['m03_two']; BOUNCES = (4, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(24); H = Hall('blue', FR, front=False, wash=lambda f: 1.15); Mic(parent=H.root); asleep(H, FR); hp = Heap(); P, e = hp.at(60.); confetti('heap', [FR[0]], lambda f: pieces(P, *e), hp.n, H.root); mesh_fast('core', hp.core(60.), hp.core_faces(), [core_mat()], H.root, True)
    up = lambda f, i, row: back(ramp(T_(f), 5+row*4+abs(i-9.5)*.35, 15+row*4+abs(i-9.5)*.35), 1.25); pipes(H, FR, up, lambda f: -120+ramp(T_(f), 20, 44)*760 if T_(f) < 44 else -120+ramp(T_(f), 44, 66)*760)
    cards(H)
    pc = path_cam([(-3, (-30, -190, 176), (-24, 0, 160), 0., 25, 5.6, (0, 40, 150)), (8, (-30, -180, 170), (-24, 0, 170), 0., 24, 5.6, (0, 40, 150)), (24, (-30, -162, 160), (-24, 0, 182), 0., 22, 5.6, (0, 40, 150)), (62, (-26, -138, 156), (-20, 0, 176), 0., 22, 5.6, (0, 40, 150))]); Cam(cam, lambda f: pc(T_(f)), FR)
    return None, lambda f: dict(bloom=.16, thr=1.1, vig=.16, contrast=1.07, ink=.03)
