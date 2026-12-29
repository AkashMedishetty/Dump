"""The pictures after the stop (1001 ...) for rooms that were made without them, and pictures of the year for the cutouts.   python wrap/after.py rooms <seconds> <name ...>  |  python wrap/after.py clip <name>:<file>:<from>:<to> ...  |  python wrap/after.py mini <folder of small clips>      /opt/phe/cut/venv"""
import sys, os, glob; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/opt/phe/cut', H, os.path.dirname(H)]
import numpy as np, cv2
from wrap import hdr, take
WORK = take.WORK
if sys.argv[1] == 'rooms':
    for n in sys.argv[3:]:
        q = open('%s/v2/%s/from.txt' % (WORK, n)).read().split(); src, t = q[0], float(q[1])
        if not src.endswith('.mov'): continue
        L = '%s/v2/%s/live' % (WORK, n); w = cv2.imread(L+'/1000.avif', -1).shape[1]; light = [x for x in q[3:] if x.startswith('.') or x.startswith('0.')]; os.environ.pop('LIGHT', 0)
        if n == 'last': os.environ['LIGHT'] = '.62'
        T, F = hdr.frames(src, t-.05, t, w); tone = take.grade(hdr.T64[F[-1]]); n0 = int(np.floor(t*60+1e-6)); q0, end, done = t, t+float(sys.argv[2]), 0
        ref = hdr.read(L+'/1000.avif'); e = float(np.abs(tone(hdr.T64[F[-1]])-ref).mean())
        while q0 < end-1e-4:
            T, G = hdr.frames(src, q0, min(q0+.4, end), w)
            for x, g in zip(T, G):
                k = 1000+int(round(x*60))-n0; p = '%s/%04d.avif' % (L, k)
                if not os.path.exists(p): hdr.write(p, tone(hdr.T64[g]), 90, 8); done += 1
            q0 += .4
        print(n, done, 'pictures after the stop, difference of the frozen one %.4f' % e, flush=True)
elif sys.argv[1] == 'clip':                                                               # clip <name>:<file>:<from s>:<to s> ...: only the running pictures, graded, from number 1000 on
    for a in sys.argv[2:]:
        n, src, t0, t1 = a.split(':'); t0, t1 = float(t0), float(t1); L = '%s/v2/%s/live' % (WORK, n)
        if os.path.isdir(L) and len(os.listdir(L)) >= (t1-t0)*60-2: continue
        os.makedirs(L, exist_ok=True); m = (t0+t1)/2; T, F = hdr.frames(src, m, m+.04, 1080); tone = take.grade(hdr.T64[F[0]]); q0 = t0
        while q0 < t1-1e-4:
            T, G = hdr.frames(src, q0, min(q0+.4, t1), 1080)
            for x, g in zip(T, G): p = '%s/%04d.avif' % (L, 1000+int(round((x-t0)*60))); os.path.exists(p) or hdr.write(p, tone(hdr.T64[g]), 90, 8)
            q0 += .4
        print(n, len(os.listdir(L)), 'pictures', tone.info, flush=True)
else:
    O = WORK+'/v3/mini'; os.makedirs(O, exist_ok=True)
    for p in sorted(glob.glob(sys.argv[2]+'/*.mov')):
        n = os.path.basename(p)[:-4]
        if os.path.exists(O+'/%s.npy' % n): continue
        try: T, F = hdr.frames(p, 1.0, 1.21, 540)
        except Exception as x: print(n, x); continue
        if len(F) < 3: print(n, 'short', len(F)); continue
        G = np.stack([np.uint8(np.uint16(F[i])/257.+.5) for i in np.linspace(0, len(F)-1, 3).astype(int)]); np.save(O+'/%s.npy' % n, G)
    print(len(glob.glob(O+'/*.npy')), 'small clips')
