"""Renders frames of "It starts small.": python ten/small/run.py <shot|all> <f0> <f1> <percent> <samples> <folder> [step] [k/n]      frames that exist are kept; several of these can run side by side
Every set gives build(F) -> each(f), grade(f). In the grade, 'pre' is a function (picture as linear RGBA, frame) -> linear RGB: what is laid under, over and into the light before the film look."""
import sys, os, time, importlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; os.environ['FILM'] = 'small'
if len(sys.argv) > 1 and sys.argv[1][:3] == 'nr-': from ten.small.guest import main as guest; guest(*sys.argv[1:]); sys.exit()      # another film as a guest
import numpy as np, bpy, OpenEXR, cv2
from remember.film import start
from phe3d import grade as G
from phe3d.core import shoot
from ten.small.edit import CUTS
from ten.small import world as W
def load(p, mask=False):
    """The picture of a file as RGBA; with mask: also how much of every point belongs to the things the words have to stand behind."""
    P = OpenEXR.File(p).parts; C = {k: v for q in P for k, v in q.channels.items()}; A = next((C[k].pixels for k in ('ViewLayer.Combined', 'RGBA') if k in C), None)
    if A is None: A = np.dstack([C['RGB'].pixels, np.ones(C['RGB'].pixels.shape[:2], np.float32)]) if 'RGB' in C else np.stack([C[k].pixels for k in 'RGBA'], -1)
    A = np.float32(A); return (A, np.clip(np.float32(next(v.pixels for k, v in C.items() if 'hero' in k)), 0, 1)) if mask else A
def heroes(sc, pick):
    """Every surface of the picked things writes a 1 into a layer of its own."""
    a = sc.view_layers[0].aovs.add(); a.name = 'hero'; a.type = 'VALUE'; M = {m for o in bpy.data.objects if hasattr(o.data, 'materials') and pick(o.name) for m in o.data.materials if m and m.use_nodes}
    for m in M: n = m.node_tree.nodes.new('ShaderNodeOutputAOV'); n.aov_name = 'hero'; n.inputs['Value'].default_value = 1.
def run(name, F, pct, spp, out):
    F = [f for f in F if not os.path.exists('%s/%04d.jpg' % (out, f))]
    if not F: return
    S = importlib.import_module('ten.small.'+name); sc = start(pct, max(1, int(spp*getattr(S, 'SPP', 1.)+.5))); c = sc.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = getattr(S, 'BOUNCES', (5, 2, 3, 6, 12)); sc.render.image_settings.color_mode = 'RGBA'; sc.render.film_transparent = getattr(S, 'CLEAR', False); sc.render.use_persistent_data = getattr(S, 'STILL', False); sc.render.motion_blur_shutter = float(os.environ.get('SHUTTER', getattr(S, 'SHUTTER', .28))); t0 = time.time(); each, gr = S.build(range(min(F)-2, max(F)+3)); os.environ.get('NODUCKS') or importlib.import_module('ten.late.hide').add(name, range(min(F)-2, max(F)+3), S); W.bake_all(); hero = getattr(S, 'HERO', None); hero and (heroes(sc, hero), os.makedirs(out+'/m', exist_ok=True)); print(name, 'built in %.1f s' % (time.time()-t0), flush=True); t0 = time.time()
    for f in F:
        lock = '%s/.%04d' % (out, f)
        try: os.mkdir(lock)
        except FileExistsError: continue
        sc.frame_set(f); each and each(f); p = '%s/.%04d.exr' % (out, f); g = dict(gr(f)); pre = g.pop('pre', None); post = g.pop('post', None); A = np.zeros((sc.render.resolution_y*pct//100, sc.render.resolution_x*pct//100, 4), np.float32) if g.pop('blank', False) else (shoot(p, bool(hero)), load(p, bool(hero)))[1]; os.path.exists(p) and os.remove(p)
        if isinstance(A, tuple): A, M_ = A; cv2.imwrite('%s/m/%04d.png' % (out, f), np.uint8(M_*255+.5))
        A = pre(A, f) if pre else A[..., :3]; A = W.crisp(np.float32(A)) if g.pop('crisp', True) else A; I = G.finish3(np.float32(A), f, **g); I = post(I, f) if post else I; G.save(p[:-4]+'.jpg', I); os.rename(p[:-4]+'.jpg', '%s/%04d.jpg' % (out, f)); os.rmdir(lock)
    print(name, 'a frame %.1f s' % ((time.time()-t0)/len(F)), flush=True)
if __name__ == '__main__':
    name, a, b, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; step = int(sys.argv[7]) if len(sys.argv) > 7 else 1; k, n = map(int, sys.argv[8].split('/')) if len(sys.argv) > 8 else (0, 1); os.makedirs(out, exist_ok=True); B = int(os.environ.get('BLOCK', 12)); J = []
    for s, x, y in CUTS: q = [f for f in range(a, b, step) if x <= f < y]; J += [(s, q[i:i+B]) for i in range(0, len(q), B)] if name in ('all', s) else []
    for j, (s, q) in enumerate(J): j % n == k and run(s, q, pct, spp, out)
