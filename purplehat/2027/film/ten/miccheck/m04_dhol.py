"""180-240: "Check." A big dhol swings in on its strap. The stick hits, the skin throws a ring through the confetti, everything jumps, and the microphone stands there as before."""
from ten.miccheck.things import *
A = START['m04_dhol']; BOUNCES = (4, 2); H1, H2 = 20, 40; TOP = np.array([-58., 40., 760.]); D0 = np.array([-58., 40., 222.])
def swing(t):
    """How far the drum hangs out of its place, in degrees: it comes in from the left and settles; each stroke pushes it."""
    a = -64*(1-ramp(t, 1, 14))**1.7 if t < 14 else 9*math.sin((t-14)*.26)*math.exp(-(t-14)/22.); return a-sum(3.2*math.exp(-(t-h)/8.)*math.sin((t-h)*.5) for h in (H1, H2) if t > h)
def stick_a(t):
    a = 0.
    for h in (H1, H2):
        if h-9 <= t <= h: a = max(a, 74*math.sin(math.pi*min(1, (t-h+9)/9*.5+.5))**.8 if t > h-4.5 else 74*smooth(ramp(t, h-9, h-4.5)))
        if h < t < h+9: a = max(a, 30*math.sin(math.pi*(t-h)/9.))
    return a
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); H = Hall('blue', FR, front=False, wash=lambda f: 1.1+.6*sum(math.exp(-(T_(f)-h)/4.) for h in (H1, H2) if T_(f) >= h)); Mic(parent=H.root); asleep(H, FR); hp = Heap()
    def sh(f): P, e = hp.blown(T_(f)-H1); P = P.copy(); k = T_(f)-H2; P[:, 2] += 26*np.clip(np.sin(math.pi*np.clip((k-np.hypot(P[:, 0], P[:, 1])/62.)/9., 0, 1)), 0, 1)*(.4+hp.late); return pieces(P, *e)
    confetti('heap', FR, sh, hp.n, H.root); c = mesh_fast('core', hp.core_blown(T_(FR[0])-H1), hp.core_faces(), [core_mat()], H.root, True); shape_anim(c, FR, [hp.core_blown(T_(f)-H1) for f in FR]); pipes(H, FR, lambda f, i, r: 1.+.02*sum(math.exp(-(T_(f)-h)/3.)*math.cos((T_(f)-h)*2.) for h in (H1, H2) if T_(f) >= h)*(1 if r else .5), lambda f: -200)
    # the drum on its strap: everything hangs on one point
    pv = empty('pivot', tuple(TOP), H.root); bake(pv, FR, [Matrix.Translation(TOP) @ Matrix.Rotation(math.radians(swing(T_(f))), 4, 'Y') @ Matrix.Rotation(math.radians(-38), 4, 'Z') for f in FR]); d = dhol(H); d.parent = pv; d.location = tuple(D0-TOP); d.rotation_euler = (0, math.radians(-7), 0); wb = weave('md-web', '#1B52EA', .5); L_ = TOP[2]-D0[2]
    for q in (-1, 1): s = strap(H, [(q*36*(1-u)**.9, 0, -L_+34+(L_-34)*u) for u in np.linspace(0, 1, 30)], 7., wb); s.parent = pv
    # the stick: a bent cane on a loop at the upper rim
    M = empty('stickp', (52, 0, 0), d); u = np.linspace(0, 1, 40); pts = np.stack([4.-9*np.sin(u*math.pi)*.6-5.5*u**6, 0*u, 38-41*u], 1); st = tube('stick', pts, 1.05, principled('md-stick', '#D9A15A', rough=.35, coat=.4), 20, 5, M); lp = 38.
    bake(M, FR, [Matrix.Translation((44.6, 0, 0)) @ Matrix.Translation((0, 0, lp)) @ Matrix.Rotation(math.radians(-stick_a(T_(f))), 4, 'Y') @ Matrix.Translation((0, 0, -lp)) for f in FR])
    # the ring the skin throws: a thin hoop of light in the air
    for j, h in enumerate((H1, H2)):
        if any(0 <= T_(f)-h < 12 for f in FR):
            m = glow('md-ring%d' % j, '#BFD6FF', FR, lambda f, h=h: 7*max(0, 1-(T_(f)-h)/9.) if T_(f) >= h else 0.); o = empty('r', (45.5, 0, 0), d); a = np.linspace(0, 2*math.pi, 121); P = np.stack([0*a, np.cos(a), np.sin(a)], 1)
            def rg(f, h=h): k = max(0., T_(f)-h); r = 4+34*k; w = .9*max(.02, 1-k/9.); return np.vstack([P*(r-w)+[k*14, 0, 0], P*(r+w)+[k*14, 0, 0]])
            q = mesh_obj('ring', rg(FR[0]), [(i, i+1, 122+i, 121+i) for i in range(120)], m, False, o); shape_anim(q, FR, [rg(f) for f in FR]); q.visible_shadow = False; bake_vis(q, FR, [0 <= T_(f)-h < 9 for f in FR])
    cards(H); k = area('drum', (120, -190, 330), (-60, 50, 230), 70, 6.5e5, '#FFF3DF'); k.visible_glossy = False
    pc = path_cam([(-3, (-34, -180, 162), (-30, 0, 178), 0., 24, 5.6, (0, 0, 150)), (12, (-30, -178, 160), (-34, 0, 180), 1., 24, 5.6, (0, 20, 160)), (20, (-28, -178, 160), (-34, 0, 180), 0., 24, 5.6, (-10, 20, 170)), (30, (-26, -200, 158), (-34, 0, 176), -1., 23, 5.6, (0, 0, 155)), (62, (-28, -205, 154), (-34, 0, 172), 0., 23, 5.6, (0, 0, 155))]); Cam(cam, lambda f: pc(T_(f)), FR)
    return None, lambda f: dict(bloom=.15, thr=1.1, vig=.16, contrast=1.07, ink=.03)
