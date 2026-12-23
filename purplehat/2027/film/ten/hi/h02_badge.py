"""78-156: the lens lies on the table behind the phone. Out of its upper edge comes a badge, like a receipt, in three pulls. A blue ribbon threads itself, and the badge bends over us until all is white."""
from ten.hi.things import *
from ten.hi import h01_hi
A = START['h02_badge']; BOUNCES = (4, 2)
def feed(f):
    t = f-A; a = 0.
    for k, (t0, d) in enumerate(((0, 3.5), (13, 3.3), (26, 3.2))): u = ramp(t, t0, t0+5.5); a += d*(u+.045*math.sin(u*math.pi*10)*(0 < u < 1))
    return a
def sway(f): t = f-A; return sum(k*math.exp(-(t-t0)/4.)*math.sin((t-t0)*1.1) for t0, k in ((5.5, 5), (18.5, 6), (31.5, 9)) if t > t0)-1.5*math.sin(t*.11)
def over(f): return in2(ramp(f-A, 63, 79))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); room(az=66, el=33, at_=(0, 10, 3), leaves=22, pitch=(27., 27.), bar=1.4, shift=(2, 0), spread=34, seed=9, power=6.2); cloth(); phone_(FR, (('s3', -99),)); chai_(FR); _, sh = badge_(FR, feed, sway, over)
    ribbon_(FR, sh, lambda f: smooth(ramp(T_(f), 35, 58))); a, b = h01_hi.pose(75), h01_hi.pose(78); K = lambda k, t: (t, k['loc'], k['at'], k['roll'], k['lens'], k['fstop'], k['focus'])
    pc = path_cam([K(a, -3), K(b, 0), (8, (7.5, 19.5, 3.2), (0, 9., 2.4), -5., 27, 9., (0, 8.6, 2.4)), (20, (1.6, 23.2, 1.5), (.1, 9., 3.2), -3., 27, 10., (0, 9.6, 4.)), (36, (.3, 22.9, 1.3), (0, 9.2, 4.2), 0., 28, 10., (0, 10.2, 5.6)), (60, (-.5, 22.2, 1.5), (.1, 9.6, 4.5), 1.5, 28, 10., (0, 10.4, 6.)), (72, (-.2, 17.2, 1.6), (0, 10.4, 6.6), 0., 28, 11., (0, 11, 6)), (81, (0, 13.6, 2.6), (0, 10.8, 7.), 0., 30, 12., (0, 11, 6.5))])
    area('front', (-14, 34, 10), (0, 9, 5), 16, 7000., '#EAF0FF'); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.07, sat=1.03)
