"""Where every card is when it falls, as the camera hears it: frame, pan, distance. Run once with Blender's python after the picture moves; writes events.json."""
import sys, os, json, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H)), os.path.dirname(os.path.dirname(os.path.dirname(H)))]
import numpy as np, bpy, importlib
import remember.world as W
_i = W.World.__init__
def init(s, *a, **k): _i(s, *a, **k); W.LAST = s
W.World.__init__ = init
def heard(shot, frames, front, reach, lag, at_=.6, clear=None):
    m = importlib.import_module('remember.shots.'+shot); F = list(range(frames[0], frames[1])); m.build(F); b = W.LAST.badges; sc = bpy.context.scene; cam = []
    for f in F: sc.frame_set(f); M = sc.camera.matrix_world; cam.append(np.array(M))
    X = np.array([front(m, f) for f in np.arange(frames[0], frames[1], .05)]); f_ = np.arange(frames[0], frames[1], .05); out = []
    for i in range(b.n):
        t = b.s[i]+lag*b.jit[i, 0]+reach*at_; j = int(np.searchsorted(X, t))
        if j >= len(f_) or X[0] > t: continue
        f = f_[j]; M = cam[min(len(F)-1, int(round(f-F[0])))]; p = np.array(b.base[i].translation)-M[:3, 3]; r = p @ M[:3, 0]; u = p @ -M[:3, 2]; d = float(np.linalg.norm(p)); out.append([round(float(f), 2), round(float(np.clip(r/max(d, 1e-3), -1, 1)), 3), round(d, 1)])
    return sorted(out)
E = {'s02': heard('s02_badges', (50, 90), lambda m, f: m.RUN(f), 74., 3.), 's10': heard('s10_mark', (342, 384), lambda m, f: m.UP(f), 70., 4., .5)}
json.dump(E, open(H+'/events.json', 'w')); print({k: (len(v), v[0], v[-1]) for k, v in E.items()})
