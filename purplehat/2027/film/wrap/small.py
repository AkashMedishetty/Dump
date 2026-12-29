"""Small living pictures of every clip, for the tunnel, and small still ones, for the swarm at the end: python wrap/small.py <folder with the clips>        /opt/phe/b3d
Writes <work>/v2/tun/<name>.npy (up to 72 pictures, 30 a second, 640 x 360, HLG in 8 bit) and <work>/v2/thumbs/<name>-<k>.avif"""
import sys, os, glob, numpy as np, cv2; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from wrap import hdr
V2 = os.environ.get('WRAP', '/opt/phe/work/wrap')+'/v2/'
def calm(x):
    """Exposure and whites like take.grade, short."""
    L = x.reshape(-1, 3)[::3]; y = L@hdr.LUMA; m = float(np.exp(np.mean(np.log(np.maximum(y, 3e-3))))); e = float(np.clip((.155/m)**.55, .55, 1.6)); return lambda p: (lambda q: q*np.where((Y := np.maximum(q@hdr.LUMA, 1e-5)) < .5, (Y/.5)**.16, 1.)[..., None])(p*e)
def one(p, n=72):
    name = os.path.splitext(os.path.basename(p))[0]; o = V2+'tun/'+name+'.npy'
    if os.path.exists(o): return
    if p.endswith('.jpg'): I = cv2.imread(p); h, w = I.shape[:2]; I = cv2.resize(I[:, (w-h*9//16)//2:(w+h*9//16)//2], (360, 640), interpolation=cv2.INTER_AREA); F = [np.float32(hdr.S8[I[..., ::-1]]@hdr.TO2020.T)]
    else: d = {'drummed': (1.0, 9), 'party': (1.9, 9), 'filmed': (.6, 9), 'came': (0, 9), 'plant': (1.6, 9)}.get(name, (0, 9)); T, F = hdr.frames(p, d[0], d[0]+n/30-.02, 360, 30); F = [hdr.T64[q] for q in F]
    f = calm(F[len(F)//2]); S = np.stack([np.uint8(np.clip(hdr.signal(f(q))*255+np.random.default_rng(1).random((640, 360, 1)), 0, 255)) for q in F]); np.save(o, S)
    for k in range(5 if len(F) > 1 else 1): hdr.write(V2+'thumbs/%s-%d.avif' % (name, k), f(F[int((k+.5)/5*len(F)) if len(F) > 1 else 0]), 88, 8)
    print(name, S.shape, flush=True)
if __name__ == '__main__':
    os.makedirs(V2+'tun', exist_ok=True); os.makedirs(V2+'thumbs', exist_ok=True); L = sorted(glob.glob(sys.argv[1]+'/*.mov')+glob.glob(sys.argv[1]+'/*.jpg')); [one(p) for p in L[int(sys.argv[2]) if len(sys.argv) > 2 else 0::int(sys.argv[3]) if len(sys.argv) > 3 else 1]]
