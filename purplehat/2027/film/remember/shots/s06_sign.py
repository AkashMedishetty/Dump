"""198-234. One thin white line on blue. It turns: an arrow, 2.4 m long. Up, and the camera is thrown up. No: right. No: left. It spins, and stops: down.
The camera obeys every time."""
from remember.world import *
P = (298., 170.); H_ = 178.                                                                   # the pole stands here, the bolt is this high
TH = [(203, 90), (207.2, 90, lambda t: t), (210, 0, lambda t: back(t, 1.5)), (213.4, 0, lambda t: t), (216, 180, lambda t: back(t, 1.2)), (218.8, 180, lambda t: t), (227.6, 180+360+90, lambda t: 1-(1-t)**2.3)]
def build(F):
    w = World('blue', ('sign',), ring=False, lit=(156, -149), fill=1.2, win=(300, 46, 640), pitch=470, bars=(0, 0), roof=True); s = w.sign; M, C_ = w.M, w.C
    pole = empty('pole', (P[0], P[1], 0)); lathe('base', [(0, 2.6), (4, 2.6), (5, 2.2), (24, 1.4), (25.4, 1.), (26, .5), (26, 0)], C_['gloss'], 96, parent=pole); lathe('tube', [(2.4, 2), (2.4, H_+16), (2.1, H_+17), (0, H_+17.4)], C_['steel'], 48, parent=pole); lathe('collar', [(2.5, H_-7), (3.6, H_-6.6), (3.6, H_+6.6), (2.5, H_+7)], M['foot'], 48, parent=pole)
    nut = lathe('nut', [(0, 1.5), (1.5, 1.5), (1.9, 1.2), (1.9, .2), (3.6, .15), (3.6, 0)], C_['steel'], 48, parent=s.root, loc=(0, 0, s.t+.05))
    def yaw(f): return 90*(1-back(ramp(f, 199.8, 204.6), 1.1))
    def th(f): return float(keys(f, TH, smooth))+(-9*settle(f, 227.6, 1.25, 3.) if f > 227.6 else 0)
    def pose_(f): return Matrix.Translation((P[0], P[1], H_)) @ Matrix.Rotation(math.radians(yaw(f)+180), 4, 'Z') @ Matrix.Translation((0, -4.2, 0)) @ Matrix.Rotation(math.pi/2, 4, 'X') @ Matrix.Rotation(math.radians(th(f)), 4, 'Z')
    s.bake(F, pose_); motes(260, (100, 500, -260, 150, 30, 330), (.06, .18), 13, 2.2, (.3, -.2, .1), F)
    # the push the arrow gives the lens: up, right, left, and at last all the way down
    U = [(198, 0), (203.6, 0), (207, 1, out3), (211, .15, smooth), (228, 0, smooth)]; R = [(198, 0), (208.6, 0), (211.6, 1, out3), (214.4, .8, smooth), (217.6, -1, out3), (224, -.25, smooth), (228, 0, smooth)]
    def cam(f):
        u, r = float(keys(f, U)), float(keys(f, R)); push = float(keys(f, [(198, 0), (206, 14, smooth), (228, 52, smooth)])); l = np.array([P[0]-8+34*r, P[1]-352+push, 152+26*u]); t = np.array([P[0]+58*r, P[1], H_-6+84*u]); g = in2(ramp(f, 227.4, 234))
        if g > 0: l = l+(np.array([P[0]-4, P[1]-118, 128])-l)*g; e = -math.radians(86)*in2(ramp(f, 227, 233.5)); t = l+np.array([0, math.cos(e), math.sin(e)])*200
        l = l+np.array([drift(f, 1, 1.2), 0, drift(f, 2, 1.)])*(1-g); fo = float(np.linalg.norm(l[:2]-np.array(P)))+4 if g == 0 else 130.; l, t = (np.array([2*P[0]-v[0], 2*P[1]-v[1], v[2]]) for v in (l, t))   # we stand with our backs to the windows
        return dict(loc=l, at=t, lens=float(keys(f, [(198, 33), (206, 31, smooth), (228, 30, smooth), (234, 24, smooth)])), roll=float(keys(f, [(198, 0), (206, -3, smooth), (211.6, 6, out3), (217.6, -7, out3), (228, 0, smooth)])), fstop=.9, focus=fo)
    w.camera(cam, F); return None, grade(w)
