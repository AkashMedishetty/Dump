"""Try-out pictures: python ten/committee/t.py <out.jpg> <pct> <spp> "<frame>|<camera pose>[|<room arguments>]" ...      several side by side, four at a time"""
import sys, os, subprocess, time; sys.path[:0] = [os.path.abspath(os.path.dirname(__file__)+'/../..')]; os.environ['FILM'] = 'committee'
out, pct, spp, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
if len(L) > 1:
    for k in range(0, len(L), 4): [p.wait() for p in [subprocess.Popen([sys.executable, '-W', 'ignore', __file__, '%s.%d.jpg' % (out, k+j), str(pct), str(spp), q], env=dict(os.environ, THREADS='1')) for j, q in enumerate(L[k:k+4])]]
    from PIL import Image; I = [Image.open('%s.%d.jpg' % (out, k)) for k in range(len(L)) if os.path.exists('%s.%d.jpg' % (out, k))]; n = 6; w, h = I[0].size; o = Image.new('RGB', (w*min(n, len(I)), h*((len(I)-1)//n+1))); [o.paste(i, (w*(k % n), h*(k//n))) for k, i in enumerate(I)]; o.save(out, quality=88); [os.remove('%s.%d.jpg' % (out, k)) for k in range(len(L)) if os.path.exists('%s.%d.jpg' % (out, k))]; sys.exit()
from remember.film import start
from remember import hall
from phe3d import grade as G
from phe3d.core import shoot
q = L[0].split('|'); f = int(q[0]); sc = start(pct, spp)
from ten.committee.things import *
c = sc.cycles; c.max_bounces, c.diffuse_bounces = 4, 2; c.use_light_tree = False
K = eval(q[1]); cam = begin(40); FR = range(f-1, f+2); room(FR, **(eval(q[2]) if len(q) > 2 else {})); stand_(FR); Cam(cam, lambda f: K, FR); hall.thrift(); sc.frame_set(f); t = time.time(); shoot(out+'.exr'); print('SEC %d %.0f' % (f, time.time()-t), flush=True); G.save(out, G.finish3(G.load(out+'.exr'), f, clean=1., bloom=.10, vig=.16, contrast=1.08)); os.remove(out+'.exr')
