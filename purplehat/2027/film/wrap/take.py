"""A clip becomes a room: python wrap/take.py <clip.mov or photo.jpg> <second when time stops> <name> <cuts in metres> [seconds before it, 1.6] [people: u0,v0,u1,v1,layer ...]        /opt/phe/cut/venv
Writes <work>/v2/<name>/: live (60 pictures a second, 10 bit HDR, number 1000 is the frozen one), the layers (16 bit HDR), and <work>/sound/<name>.wav, the real sound until time stops.
WIDTH=1620 makes the room finer, for clips in 4K. LIGHT=0.7 sets the exposure by hand. FIT=near,far (metres) sets the distances by hand, for pictures out of doors. AFTER=1.2 also takes the pictures after the stop (1001, 1002 ...). "auto" for the cuts finds them itself. With "-" for the cuts it stops after the distances and draws map.jpg, from which the cuts are chosen."""
import sys, os, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/opt/phe/cut', H, os.path.dirname(H)]
import cv2, numpy as np, layers as Y
from wrap import hdr
WORK = os.environ.get('WRAP', '/opt/phe/work/wrap')
def grade(x):
    """Calm exposure, neutral whites and a little more depth for one clip, from its frozen picture (light). Returns a function for all its pictures."""
    L = x.reshape(-1, 3)[::7]; y = L@hdr.LUMA; q = L[(y > np.quantile(y, .70)) & (y < np.quantile(y, .97))]; g = np.median(q, 0); g = np.clip(g.mean()/np.maximum(g, 1e-4), .86, 1.16); g = 1+(g-1)*.5; m = float(np.exp(np.mean(np.log(np.maximum(y, 3e-3))))); e = float(os.environ.get('LIGHT') or np.clip((.155/m)**.55, .55, 1.6))
    def f(p): p = p*np.float32(g)*e; Y_ = np.maximum(p@hdr.LUMA, 1e-5); k = np.where(Y_ < .5, (Y_/.5)**.16, 1.); s = 1.05; return np.float32(np.maximum((Y_[..., None]+(p-Y_[..., None])*s)*k[..., None], 0))
    f.info = 'light x %.2f, white %s' % (e, np.round(g, 2)); return f
def main(src, t, name, cuts, before='1.6', *who):
    O = '%s/v2/%s' % (WORK, name); L = O+'/live'; t = float(t); os.makedirs(L, exist_ok=True); same = O+'/from.txt'; key = ' '.join(('%s %.4f %s %s %s %s' % (src, t, before, os.environ.get('FIT', ''), os.environ.get('WIDTH', ''), os.environ.get('LIGHT', ''))).split())
    if not (os.path.exists(same) and ' '.join(open(same).read().split()) == key and os.path.exists(O+'/base.pkl')):
        [os.remove(L+'/'+q) for q in os.listdir(L)]; [os.remove(O+'/'+q) for q in ('base.pkl', 'from.txt') if os.path.exists(O+'/'+q)]
        if src.lower().endswith(('.jpg', '.png')):
            I = cv2.imread(src); h, w = I.shape[:2]; I = I[:, (w-h*9//16)//2:(w+h*9//16)//2] if w*16 > h*9 else I; X = np.float32(hdr.S8[cv2.resize(I, (1080, 1920), interpolation=cv2.INTER_AREA)[..., ::-1]]@hdr.TO2020.T); y = X@hdr.LUMA; X = X*(1+1.3*np.clip((y-.72)/.28, 0, 1)**2)[..., None]; tone = grade(X); X = tone(X); F = [X]; hdr.write(L+'/1000.avif', X, 92, 7)
        else:
            W_, aft = int(os.environ.get('WIDTH', 1080)), float(os.environ.get('AFTER', 0)); T, F = hdr.frames(src, t-.14, t, W_); tone = grade(hdr.T64[F[-1]]); F = [tone(hdr.T64[q]) for q in F]; n0 = int(np.floor(t*60+1e-6)); done = 0; a = max(0., t-float(before)); q0 = a
            while q0 < t+aft-1e-4:                                                             # in small pieces, so that it needs little memory; number 1000 is the frozen one
                T, G = hdr.frames(src, q0, min(q0+.4, t+aft), W_)
                for x, g in zip(T, G): k = 1000+int(round(x*60))-n0; p = '%s/%04d.avif' % (L, k); os.path.exists(p) or (hdr.write(p, tone(hdr.T64[g]), 90, 8), done := done+1)
                q0 += .4
            os.makedirs(WORK+'/sound', exist_ok=True); sp.run(['ffmpeg', '-v', 'error', '-y', '-nostdin', '-i', src, '-t', str(t), '-vn', '-ar', '48000', '-ac', '2', '%s/sound/%s.wav' % (WORK, name)])
        Y.base(F[-7:], O); open(same, 'w').write(key); print(name, len(os.listdir(L)), 'pictures,', tone.info, flush=True)
    if cuts == '-': return Y.chart(O)
    Y.main(O, 'auto' if cuts == 'auto' else [float(x) for x in cuts.split(',')] if cuts else [], who=[[float(v) for v in q.split(',')] for q in who])
if __name__ == '__main__': main(*sys.argv[1:])
