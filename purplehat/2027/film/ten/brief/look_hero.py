"""Test pictures of the main objects, not part of the film."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
os.environ['FILM'] = 'brief'
from remember.film import start; from remember import hall; from phe3d import grade as G; from phe3d.core import shoot; from ten.brief.things import *
which = sys.argv[1]; sc = start(int(sys.argv[2]), int(sys.argv[3])); FR = [0, 1, 2]; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; cam = begin(50)
if which == 'case':
    light(az=158, el=24); table(-.01); g = np.random.default_rng(3); L = 'aeimnorstuhdlcgpwyfkbvWFRPhE'; y = -14.
    for r in range(16):
        x = -18.+g.uniform(0, 1.5)
        while x < 18: c = L[g.integers(len(L))]; o = sort(c); w = adv(c); o.matrix_world = TR(x, y+r*LEAD, HT+g.normal(0, .05)) @ RY(180) @ TR(-w, 0, 0) @ RZ(g.normal(0, .8)) @ RX(g.normal(0, .9)); x += w+.03
    k = dict(loc=(5., -15., 9.5), at=(0., -1., 1.8), lens=55, fstop=9., roll=-8, focus=(.6, -4., 2.3))
if which == 'card':
    light(az=160, el=22); table(); card_(2, step=1, fine=(.1, .5)); k = dict(loc=(2.6, -9.5, 7.2), at=(-1.2, 3.6, 0), lens=50, fstop=10., roll=5, focus=(-1., 4.6, 0))
if which == 'over':
    light(az=160, el=22); table(); card_(1, step=2, fine=(.1, .5)); r = empty('f'); forme(1, typemetal('b-wet', '#2A0D6E'), r); r.location = (0, 0, 2.6); k = dict(loc=(7., -12, 1.7), at=(0., 3., 1.9), lens=50, fstop=10., roll=0, focus=(1, 3, 2.))
area('soft', (-14, -16, 22), (0, 0, 0), 18, 2600., '#EAF0FF'); area('strip', (12, 14, 12), (0, 2, 1), 3, 2600., '#FFFFFF', 26)
Cam(cam, lambda f: k, FR); hall.thrift(); sc.frame_set(1); import time; t = time.time(); shoot('/tmp/x_%s.exr' % which); G.save('/tmp/hero_%s.jpg' % which, G.finish3(G.load('/tmp/x_%s.exr' % which), 0, clean=1., bloom=.07, vig=.14, contrast=1.1, sat=1.03)); print(which, '%.0f s' % (time.time()-t))
