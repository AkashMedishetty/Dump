"""python film.py <shot> <f0> <f1> <pct> <spp> <outdir> [step]    renders frames [f0, f1) of one shot"""
import sys, os, time, importlib; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import finish as FN
from phe3d.core import *
name, f0, f1, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; step = int(sys.argv[7]) if len(sys.argv) > 7 else 1; os.makedirs(out, exist_ok=True)
sc = reset(); setup(1080, 1920, spp, pct, blur=True, fps=24, view='Raw', bounces=5); sc.render.motion_blur_shutter = .5
if hasattr(sc.render, 'motion_blur_position'): sc.render.motion_blur_position = 'CENTER'
S = importlib.import_module('the_chair.shots.'+name); t0 = time.time(); each, grade = S.build(range(f0-2, f1+3)); print('built %.1f s' % (time.time()-t0), flush=True); t0 = time.time(); n = 0
for f in range(f0, f1, step):
    sc.frame_set(f)
    if each: each(f)
    p = f'{out}/{f:04d}'; shoot(p+'.exr'); FN.save(p+'.jpg', FN.finish2(FN.load(p+'.exr'), f, **grade(f))); os.remove(p+'.exr'); n += 1
print('per frame %.1f s' % ((time.time()-t0)/max(1, n)))
