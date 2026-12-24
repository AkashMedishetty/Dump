"""All throws of the film. python ten/holi/sims.py [name ...] works them out (one to three minutes each) and keeps them; get(name) loads one."""
import os, sys, math, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]
from ten.holi.powder import sim, throw, Cloud
def leap(r):
    """Powder lying on a drum skin (radius 25, at z = 0) when the stick comes down: it jumps in cells, highest in the middle."""
    n = 2200000; a, q = r.uniform(0, 2*math.pi, n), 21*np.sqrt(r.random(n)); x, y = q*np.cos(a), q*np.sin(a); c = r.uniform(-22, 22, (90, 2)); d = ((x[:, None]-c[:, 0])**2+(y[:, None]-c[:, 1])**2 if False else None); cell = np.zeros(n); k = r.uniform(.45, 1.25, 90); best = np.full(n, 1e9)
    for i in range(90): e = (x-c[i, 0])**2+(y-c[i, 1])**2; m = e < best; cell[m] = i; best[m] = e[m]
    i = cell.astype(int); h = r.random(n)**1.4; prof = (1-(q/27)**2)**.6; vz = 430*prof*k[i]*(.35+.75*h); out = np.stack([x-c[i, 0], y-c[i, 1]], 1)*7+np.stack([x, y], 1)*3.2; P = np.stack([x, y, .5+h*3.4*prof], 1); V = np.c_[out+r.normal(0, 6, (n, 2)), vz]; return [(P.astype(np.float32), V.astype(np.float32), np.zeros(n, np.uint8), np.zeros(n, np.float32))]
def cross(r):
    """Six handfuls, six colours, from all round into the middle."""
    B = []; R = 62
    for i, (az, el) in enumerate(((200, 8), (20, -4), (265, 32), (120, 24), (330, 40), (75, -22))):
        a, e = math.radians(az), math.radians(el); d = np.array([math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)]); B.append(throw(850000, d*R+r.normal(0, 4, 3), 9.5, -d*r.uniform(760, 940)+r.normal(0, 40, 3), i, r, spread=.12, clumps=50))
    return B
DEF = dict(
    leap=dict(make=leap, lo=(-44, -44, -10), hi=(44, 44, 78), T=.42, solids=[('capsule', (0, 0, -40), (0, 0, -25), 25.)], n=176, stick=.02, every=3, load=1.6, tau=.012),
    wall=dict(make=lambda r: [throw(3000000, (0, -52, 0), 7.5, (0, 940, 50), 0, r, spread=.12, clumps=60)], lo=(-64, -78, -64), hi=(64, 6, 64), T=.30, solids=[('plane', (0, 0, 0), (0, -1, 0))], n=192, stick=.30, every=3),
    knob=dict(make=lambda r: [throw(2600000, (-38, -6, 2), 5.6, (820, 120, 0), 0, r, spread=.12, clumps=50)], lo=(-50, -42, -42), hi=(62, 42, 42), T=.26, solids=[('sphere', (0, 0, 0), 4.6)], n=192, stick=.35, every=3),
    plate=dict(make=lambda r: [throw(2600000, (-26, -34, 5), 5.6, (560, 740, -60), 0, r, spread=.12, clumps=50)], lo=(-48, -52, -44), hi=(52, 40, 44), T=.26, solids=[('box', (0, 0, 0), (5.4, 1.2, 7.4), .6)], n=192, stick=.35, every=3),
    cross=dict(make=cross, lo=(-80, -80, -72), hi=(80, 80, 72), T=.34, n=200, every=3, load=2., g=(0, 0, -500)))
def get(name): D = dict(DEF[name]); return sim(name, D.pop('make'), **D)
if __name__ == '__main__': [get(n) for n in (sys.argv[1:] or DEF)]
