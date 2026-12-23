"""python lit.py <picture.png> <out.npy> [height]   What a display has to glow so that after the grade the picture looks exactly as drawn (whites a touch under paper white). Linear light, float."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import numpy as np; from PIL import Image; from phe3d.grade import tone
def lit(im, contrast=1.08, top=.972):
    t = np.clip(np.asarray(im.convert('RGB'), np.float32)/255, .02, top); u, inv = np.unique((t*255).round().astype(np.uint8).reshape(-1, 3), axis=0, return_inverse=True); c = u.astype(np.float64)/255; f = lambda v: tone(np.exp(v).astype(np.float32)[None], contrast=contrast)[0].astype(np.float64); v = np.log(np.maximum(np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4), 2e-3)); best, e0 = v.copy(), np.full(len(c), 9.)
    for i in range(40):
        o = f(v); e = np.abs(o-c).max(1); b = e < e0; best[b], e0[b] = v[b], e[b]
        if e0.max() < .004: break
        J = np.stack([(f(v+np.eye(3)[k]*.02)-o)/.02 for k in range(3)], 2); d = np.linalg.solve(np.einsum('nji,njk->nik', J, J)+1e-5*np.eye(3), np.einsum('nji,nj->ni', J, c-o)[..., None])[..., 0]; v = np.clip(v+np.clip(d, -.6, .6), -8, 1.6)
    print(len(u), 'colours, worst miss %.3f, median %.4f' % (e0.max(), np.median(e0))); return np.exp(best)[inv.ravel()].reshape(*t.shape).astype(np.float32)
if __name__ == '__main__':
    im = Image.open(sys.argv[1]); h = int(sys.argv[3]) if len(sys.argv) > 3 else im.height; np.save(sys.argv[2], lit(im.resize((round(im.width*h/im.height), h), Image.LANCZOS)).astype(np.float16))
