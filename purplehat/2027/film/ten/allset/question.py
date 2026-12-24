"""The end of "All set.": a question above the mark, and PurpleHat Events is the answer. Nothing is rendered for it: the frames 606-668 of the finished film (720 frames, with words) are stretched by 48 in 2D, light runs over the LED wall, and question and button are laid over.
python ten/allset/question.py <finished frames> <work folder>      -> <work folder>/out, 768 frames"""
import os, sys, glob, shutil, subprocess as sp, numpy as np, cv2; H = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, H); os.chdir(H)
from tools import ending
from tools.ending import words, lay
H0, H1, M, N, T0, END = 606, 668, 48, 720, 616, 716
def light(a, i):
    """Two soft reflections cross the wall, and its panels shimmer a little. Only the blue takes them; the white mark stays white."""
    h, w = a.shape[:2]; q = w/1080; X, Y = np.meshgrid((np.arange(w, dtype=np.float32)+.5)/q, (np.arange(h, dtype=np.float32)+.5)/q); fade = min(1., (i-H0)/8, (H1+M-1-i)/8); b = 0.
    for t0 in (602, 658): b = b+np.exp(-(((X-540)*.80+(Y-960)*.60+1250-46*(i-t0))/210)**2)
    P = 118.; cx, cy = np.floor((X-540)/P), np.floor((Y-960)/P); s = .012*np.sin(i*.21+cx*2.1+cy*3.7); blue = np.clip((a[..., 0]-a[..., 2])/150, 0, 1); g = (blue*fade)[..., None]; k = (.20*b)[..., None]
    return np.clip(a+g*(a*s[..., None]+(np.float32([255, 196, 120])-a)*k), 0, 255)                          # BGR
def make(i, src, out):
    if i < H0 or i >= H1+M: shutil.copy('%s/%04d.jpg' % (src, i if i < H0 else i-M), '%s/%04d.jpg' % (out, i)); return
    x = H0+(i-H0)*(H1-H0)/(H1-H0+M); j = int(x); w = x-j; r = lambda k: cv2.imread('%s/%04d.jpg' % (src, k)).astype(np.float32); a = r(j)*(1-w)+r(j+1)*w if w > .004 else r(j); cv2.imwrite('%s/%04d.jpg' % (out, i), np.uint8(light(a, i)+.5), [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
if __name__ == '__main__':
    src, D = sys.argv[1:3]; [shutil.rmtree(D+'/'+k, ignore_errors=True) for k in ('new', 'out')]; [os.makedirs(D+'/'+k) for k in ('new', 'out')]; ending.Z = max(1, round(cv2.imread(src+'/0000.jpg').shape[1]/1080))
    if 'NODE_PATH' not in os.environ: os.environ['NODE_PATH'] = sp.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as p: list(p.map(lambda i: make(i, src, D+'/new'), range(N+M)))
    env = words('ending', dict(t0=T0, q=['Who sets', 'your stage?'], o=dict(yb=1404, at=24, press=44, out=END-T0)), T0, END, D+'/w'); lay(D+'/new', D+'/w', D+'/out', T0, END, env)
    for i in range(N+M): os.path.exists('%s/out/%04d.jpg' % (D, i)) or os.link('%s/new/%04d.jpg' % (D, i), '%s/out/%04d.jpg' % (D, i))
    print(len(glob.glob(D+'/out/*.jpg')), 'frames')
