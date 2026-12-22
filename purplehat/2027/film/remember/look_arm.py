"""python look_arm.py <view 0|1|2> <wave 0..1> <pct> <spp> <out.jpg>"""
import sys, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import grade as G
from remember.arm import *
v, w, pct, spp, out = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=6); t0 = time.time(); arm = Arm(skin=mat_skin(), hair=mat_hair(), step=.036 if pct < 70 else .026); print('hairs', len(arm.f), 'verts', arm.A.size)
front = -13+21*w; g = lambda y, a, l: np.clip((front-y+.5*l)/3.2, 0, 1)**1.5; arm.set(g); b = band(); light(b); cam = camera(lens=85); cam.data.clip_start = .5
look(cam, *(((.5, -1.0, 38), (0, -1.5, 0)), ((-4.5, -7, 24), (-3.2, -6.4, 0)), ((3, -9, 34), (0, -1, 0)))[v], roll=180, fstop=.30, focus=((0, .8, 2.2), (-3.4, -6, .6), (0, .8, 2.2))[v]); cam.data.lens = (85, 85, 85)[v]
e = '/tmp/arm_%s.exr' % os.path.basename(out); shoot(e); a = G.load(e); G.save(out, G.finish3(a, 1, bloom=.10, thr=.9, halo=.05, vig=.25, lilac=0.)); print('ok %.1f s' % (time.time()-t0), out, 'max', a.max().round(2), 'mean', a.mean().round(4))
