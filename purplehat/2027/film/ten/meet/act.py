"""How the two badges move. A pendulum each (swing in the plane of the wall, turn about the cord, a little play at the hook), and an intention: where they would like to be. They knock into each other. Worked out once from frame -40 on; no Blender here, sound.py asks it too.
A = Arjun (left), L = Leela (right). Degrees; swing > 0 is to the right."""
import math, functools, numpy as np
R_, GAP_, CLINK = 19.6, 1.55, 338.                                                          # from the peg to the middle of the card; the air between the two; the frame on which they clink
def _s(u): u = min(1., max(0., u)); return u*u*(3-2*u)
def track(f, K):
    """Keys (frame, value), eased, held outside."""
    if f <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K[:-1], K[1:]):
        if f <= b: return x+(y-x)*_s((f-a)/(b-a))
    return K[-1][1]
E = 520
# where each of them leans to
LEAN = dict(A=((-20, 0), (-14, 0), (-3, -5.), (4, -5.), (5, 0), (52, 0), (56, 0), (60, -2.), (66, 0), (276, 0), (290, 1.2), (311, 1.2), (317.3, 0), (325.3, -9), (327.9, -9), (328.3, 0), (341, 0), (347, 2.3), (376, 2.3), (386, 0), (E-20, 0), (E-14, 0), (E-3, -5.), (E+4, -5.), (E+5, 0)),
            L=((-20, 0), (12, 0), (30, 0), (38, .9), (46, .9), (56, 0), (78, 0), (82, 2.), (88, 0), (276, 0), (317.3, 0), (325.3, 9), (327.9, 9), (328.3, 0), (341, 0), (347, -2.3), (376, -2.3), (386, 0), (E-20, 0), (E+12, 0)))
# where each of them looks: 0 at us, > 0 to the right
FACE = dict(A=((-20, 0), (3, 0), (8, 7), (18, 5), (27, 0), (34, 0), (39, -20), (47, -20), (56, 0), (76, 0), (82, 26), (91, 30), (92, 0), (270, 14), (282, 14), (290, -4), (310, -4), (316, 34), (327, 34), (331, 8), (340, 10), (360, 13), (390, 0), (E-20, 0), (E+3, 0)),
            L=((-20, 0), (10, 0), (14, 9), (22, -16), (29, -16), (34, 0), (40, 24), (49, 24), (60, 6), (77, 6), (81, -30), (85, 0), (89, 40), (92, 40), (93, 180), (303, 180), (305, 190), (313, 0), (318, -26), (327, -34), (331, -8), (340, -10), (360, -13), (390, 0), (E-20, 0), (E+10, 0)))
STIFF = (((29, 36), .30), ((278, 302), .20), ((342, 372), .10), ((E-26, E-15), .12))                              # they hold their breath: extra damping
@functools.lru_cache(1)
def play(n=24):
    W = 2*math.pi/25.; hits = []; S = {w: dict(a=0., v=0., b=0., q=0., y=FACE[w][0][1]*1., z=0.) for w in 'AL'}; S['L']['y'] = 0.; T0 = -40; out = {}; dt = 1./n
    for i in range((E+30-T0)*n):
        f = T0+i*dt
        if i % n == 0: out[int(round(f))] = {w: (s['a'], s['b'], s['y'], s['v']) for w, s in S.items()}
        for w, s in S.items():
            damp = .035+sum(k for (p, q), k in STIFF if p <= f <= q); acc = -W*W*(s['a']-track(f, LEAN[w]))-damp*s['v']; s['v'] += acc*dt; s['a'] += s['v']*dt
            s['q'] += (-(.62**2)*(s['b']+3.2*acc)-.16*s['q'])*dt; s['b'] += s['q']*dt                          # the card lags at the hook
            s['z'] += (-(.52**2)*(s['y']-track(f, FACE[w]))-.42*s['z'])*dt; s['y'] += s['z']*dt
        A, L = S['A'], S['L']; hw = [5.2*max(abs(math.cos(math.radians(s['y']))), .25) for s in (A, L)]; room = GAP_+10.4-sum(hw); d = (A['a']-L['a'])*math.pi/180*R_
        if d > room and A['v'] > L['v']:
            u, w_ = A['v'], L['v']; e = .72 if f < 300 else .5; m = (u+w_)/2; k = (u-w_)/2*e; A['v'], L['v'] = m-k, m+k; A['a'] -= (d-room)/2/R_*180/math.pi; L['a'] += (d-room)/2/R_*180/math.pi
            if u-w_ > .25: hits.append((round(f, 2), round(u-w_, 2))); A['z'] -= 1.2*(u-w_)*.5; L['z'] += 1.0*(u-w_)*.5; A['q'] -= .5*(u-w_); L['q'] += .5*(u-w_)
    return out, hits
def pose(f, w):
    """swing, play at the hook, turn of badge w at frame f. The film is a loop."""
    P, _ = play(); f = f if f >= -39 else f+E; a, b, y, _ = P[int(f)][w]
    if f >= E: a, b, y, _ = P[int(f)-E][w]
    return a, max(-7., min(7., b)), y
if __name__ == '__main__':
    P, H = play(); print('hits', H)
    for f in list(range(0, 92, 4))+list(range(273, 400, 4))+list(range(490, 545, 3)): print(f, ' '.join('%s %6.1f %5.1f %6.1f' % (w, *P[f][w][:3]) for w in 'AL'))
