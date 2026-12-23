"""python3 wcag2.py <folder> <n>: flashes of areas (WCAG 2.3.1). The brightness of every window as large as a quarter of the picture's width and height (about a tenth of the picture), over time: pairs of opposite changes of 10 % or more within a second. More than 3 is not allowed."""
import sys, os, numpy as np; from PIL import Image
d, n = sys.argv[1], int(sys.argv[2]); a0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; L = []
for f in range(a0, n): a = np.asarray(Image.open('%s/%04d.jpg' % (d, f)).convert('RGB').resize((27, 48), Image.BOX), np.float32)/255; a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4); L.append((a*[.2126, .7152, .0722]).sum(2))
L = np.stack(L); m = len(L); C = np.cumsum(np.cumsum(np.pad(L, ((0, 0), (1, 0), (1, 0))), 1), 2)
for name, w, h in (('window 1/2 x 1/4', 13, 12), ('window whole width x 1/4', 27, 12)):
    W = [(x, y) for y in range(0, 48-h+1, 3) for x in range(0, 27-w+1, 3)]; best = []; full = np.zeros((m, len(W)))
    for j, (x, y) in enumerate(W):
        v = (C[:, y+h, x+w]-C[:, y, x+w]-C[:, y+h, x]+C[:, y, x])/(w*h); T = []; lo = hi = v[0]; s = 0
        for f in range(1, m):
            hi, lo = max(hi, v[f]), min(lo, v[f])
            if s >= 0 and hi-v[f] >= .1 and v[f] < .8: T.append(f); s = -1; lo = hi = v[f]
            elif s <= 0 and v[f]-lo >= .1 and lo < .8: T.append(f); s = 1; lo = hi = v[f]
        T = np.array(T, int)
        for f in range(m): full[f, j] = ((T >= f) & (T < f+24)).sum()/2
    q = full.max(1); print(name, '| most flashes in a second: %.1f' % q.max(), '| more than 3 in the second from:', ' '.join(str(a0+f) for f in range(0, m) if q[f] > 3 and (f == 0 or not q[f-1] > 3)) or 'none', '| exactly 3 or 3.5 from:', ' '.join('%d' % (a0+f) for f in range(m) if 3 <= q[f] < 4 and (f == 0 or not 3 <= q[f-1] < 4)) or 'none')
    f = int(q.argmax()); j = int(full[f].argmax()); print('   worst: from frame', a0+f, 'window x %d-%d %%, y %d-%d %%' % (100*W[j][0]/27, 100*(W[j][0]+w)/27, 100*W[j][1]/48, 100*(W[j][1]+h)/48))
