"""Test pictures of the hand alone. FILM=touch python ten/touch/look_hand.py <out> <view> [pct]"""
import sys, os; sys.path.insert(0, os.getcwd())
from remember.film import start
from ten.kit import *
from ten.touch.hand import *
from phe3d import grade as G
from phe3d.core import shoot
out, v = sys.argv[1], sys.argv[2]; sc = start(int(sys.argv[3]) if len(sys.argv) > 3 else 60, 10); sc.render.threads = 1; cam = begin(50); lev = 3
VIEW = dict(back=(REST, turned(), (3, -2, 46), (.5, 1.5, 0), 50, 16), palm=(OPEN, turned(0, 0, 180), (-3, -2, 46), (0, 1.5, 0), 50, 16), point=(POINT, turned(0, -8), (-19, 20, 13), (-1.4, 5, -1), 50, 11), side=(HOVER, turned(0, 0), (-30, -4, 9), (0, 2, 0), 50, 11), nail=(FLICK, turned(0, -6), (-9, 19, 9), (-1.5, 8.6, -2.5), 50, 14), tip=(POINT, turned(0, 74), (-3, -13, 8), (-1.6, 0, 9.), 50, 16))
p, R, l, a, le, fs = VIEW[v]; s_ = daylight(az=150, el=38, power=5.2, hex_='#FFF0DC', angle=.5, sky=.40); lev = 4 if v in ('nail', 'tip') else 3
z = -6 if v not in ('tip',) else -12
mesh_obj('wall', [(-260, -260, z), (260, -260, z), (260, 260, z), (-260, 260, z)], [(0, 1, 2, 3)], coat('wallc', '#1F5BEA', .6, .1), False)
h = Hand(range(0, 1), lambda f: p, lambda f: R, lev); look(cam, l, a, 0, le, fs); from remember import hall; hall.thrift(); sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.use_light_tree = 4, 2, False; sc.frame_set(0); shoot(out+'/'+v+'.exr'); G.save(out+'/'+v+'.jpg', G.finish3(G.load(out+'/'+v+'.exr'), 0, bloom=.07, vig=.1, contrast=1.08))
