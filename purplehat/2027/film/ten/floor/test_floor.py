"""The hall, the floor and one shoe: python ten/floor/test_floor.py <out.jpg> <view>"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from remember.film import start; from phe3d import grade as G; from phe3d.core import shoot
out, view = sys.argv[1:3]; sc = start(int(os.environ.get('PCT', 40)), int(os.environ.get('SPP', 8))); sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.use_light_tree = 4, 2, False
from ten.floor.made import *; from ten.floor.stage import *; from ten.floor.walk import Track; import time
FR = [0, 1]; cam = begin(50); s_ = daylight(az=212, el=27, power=5.4, hex_='#FFE9CC', sky=.55, angle=.55); windows(s_, (0, 0, 0), shift=float(os.environ.get('SH', 36)))
lit = {(0, 0): (1.0, 1.75, 3.0), (-1, 0): (.05, .32, 1.6), (1, 1): (.05, .32, 1.6)}; col = lambda i, j, f: lit.get((i, j), (.002, .008, .04)); lamps(FR, lit, col); RG, nt, ext = floor_(FR, range(-7, 12), range(-5, 7), col); hall(lambda f: 1., FR, ext)
Shoe('trainer', Track(4, 0), FR, 0, q=.7); Shoe('oxford', Track(52, 60, 200), FR, 0, q=.6)
V = dict(low=((10, -165, 30), (3, 0, 4), 50, 9.), along=((150, -60, 26), (0, 10, 6), 50, 7.), up=((0, -120, 110), (0, 0, 0), 40, 9.))[view]; l, t, f, st = V; t0 = time.time(); look(cam, l, t, 0, f, st, (0, 0, 5)); shoot(out+'.exr'); print('%.1f s' % (time.time()-t0)); G.save(out, G.finish3(G.load(out+'.exr'), 0, clean=1., bloom=.07, vig=.12, contrast=1.12)); os.remove(out+'.exr')
