"""60-120: "One." A single piece of confetti falls past the microphone. Then a ton of it, as one block."""
from ten.miccheck.things import *
A = START['m02_one']; BOUNCES = (3, 2); HIT = 30
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); H = Hall('blue', FR, wash=lambda f: .85+.35*smooth(ramp(T_(f), 28, 34)), front=False); Mic(parent=H.root); asleep(H, FR); hp = Heap()
    # the one
    g = np.random.default_rng(1); u0, w0 = np.array([[.82, .12, .2]]), np.array([[.1, .5, .85]]); u0 /= np.linalg.norm(u0); w0 -= u0*(u0*w0).sum(); w0 /= np.linalg.norm(w0)
    def one(f):
        t = T_(f); q = clamp(t/24.); z = 1.0+186*(1-q)**1.02; P = np.array([[-14.+9*math.sin(q*9.), -26+5*math.cos(q*7.), z]]); return pieces(P, *spin(u0, w0, np.array([t*.42 if q < 1 else 24*.42])), 1.25)
    if T_(FR[0]) < HIT+3: o = mesh_fast('one', one(FR[0]), np.arange(4).reshape(1, 4), conf_mats()[:1], H.root); shape_anim(o, FR, [one(f) for f in FR])
    if T_(FR[-1]) >= HIT-6:
        def sh(f): P, e = hp.at(T_(f)-HIT); return pieces(P, *e)
        confetti('heap', FR, sh, hp.n, H.root); c = mesh_fast('core', hp.core(T_(FR[0])-HIT), hp.core_faces(), [core_mat()], H.root, True); shape_anim(c, FR, [hp.core(T_(f)-HIT) for f in FR])
    pc = path_cam([(-3, (-40, -128, 172), (-17, 0, 146), -3., 30, 4., (-10, -20, 160)), (10, (-42, -140, 150), (-19, 0, 138), -2., 30, 4., (-10, -20, 140)), (20, (-46, -190, 132), (-26, 0, 122), 0., 28, 4., (-4, -10, 140)), (28, (-62, -395, 196), (-46, 0, 168), 0., 26, 5.6, (0, 0, 150)), (34, (-62, -420, 204), (-48, 0, 164), 0., 26, 5.6, (0, 0, 150)), (46, (-50, -300, 200), (-36, 0, 136), 0., 27, 5.6, (0, 0, 150)), (62, (-36, -225, 188), (-26, 0, 132), 0., 28, 5.6, (0, 0, 150))]); Cam(cam, lambda f: pc(T_(f)), FR)
    return None, lambda f: dict(bloom=.14, thr=1.1, vig=.16, contrast=1.07, ink=.03)
