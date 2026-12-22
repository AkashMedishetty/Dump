"""The last pass over the finished frames. It keeps the blue blue (true_blue), and it lays the small line that names the service. It is laid over the finished frames: white on blue, blue on white, and where a sheet or a shadow passes behind it, each letter changes with what is behind it.
python caps.py <folder of %04d.jpg> <out folder> [a-b]"""
import os, sys, math, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..']
from PIL import Image, ImageDraw, ImageFont
from room.edit import CUTS, NAME, END
F = '/opt/phe/ttf/AnekLatin-ExpandedMedium.ttf'; X, Y, PX, DOT = 90, 1484, 47, 19                    # left edge, baseline, size, the blue dot of the mark in front
IN, UP, OUT = 5, {'r03_build': 96, 'r09_seat': 86}, {'r06_code': 33, 'r12_all': 47}
def smooth(u): u = np.clip(u, 0, 1); return u*u*(3-2*u)
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]); I1, I2 = np.linalg.inv(M1), np.linalg.inv(M2)
def true_blue(A, to=263., a=267., b=326., c=350., k=.22):
    """No violet. To the eye a pale or a very dark tint of electric blue slides towards violet, and so does warm light on blue. Here every hue between a and b (OKLCH) is pulled most of the way back to the blue of the brand; up to c the pull fades out, so brass, oak and chai stay as they are. A is 0..255."""
    x = np.clip(np.asarray(A, np.float32)/255, 0, 1); x = np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4).astype(np.float32); L = np.cbrt(np.maximum(x @ M1.T.astype(np.float32), 0)) @ M2.T.astype(np.float32); C, h = np.hypot(L[..., 1], L[..., 2]), np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360
    g = smooth((h-a)/6)*(1-smooth((h-b)/(c-b)))*smooth((C-.008)/.02); n = np.radians(h+(to+(h-to)*k-h)*g); L[..., 1], L[..., 2] = C*np.cos(n), C*np.sin(n); y = np.clip((L @ I2.T.astype(np.float32))**3 @ I1.T.astype(np.float32), 0, 1); return 255*np.where(y <= .0031308, y*12.92, 1.055*np.maximum(y, 1e-9)**(1/2.4)-.055)
def amber(A):
    """The bulb shot only: a warm wire mirrored in glass in front of blue mixes to pink. The mirror pictures get the colour of the wire back."""
    x = np.clip(np.asarray(A, np.float32)/255, 0, 1); x = np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4).astype(np.float32); L = np.cbrt(np.maximum(x @ M1.T.astype(np.float32), 0)) @ M2.T.astype(np.float32); C, h = np.hypot(L[..., 1], L[..., 2]), (np.degrees(np.arctan2(L[..., 2], L[..., 1]))+60) % 360   # 60 = red's zero, so the pinks do not wrap round
    g = smooth((h-15)/40)*(1-smooth((h-95)/22))*smooth((C-.008)/.02); n = np.radians(h-60+(70-(h-60))*.9*g); C = C*(1-.35*g); L[..., 1], L[..., 2] = C*np.cos(n), C*np.sin(n); y = np.clip((L @ I2.T.astype(np.float32))**3 @ I1.T.astype(np.float32), 0, 1); return 255*np.where(y <= .0031308, y*12.92, 1.055*np.maximum(y, 1e-9)**(1/2.4)-.055)
WARM = [(a, b) for s, a, b in CUTS if s == 'r04_light']
def layer(s, k, w, h):
    """Letters and dot as two pictures 0..1 at the size of the frame, k = 0..1 how far the line has come in."""
    q = w/1080; ss = 2; W, T = int(860*q)*ss, int(120*q)*ss; a, b = Image.new('L', (W, T), 0), Image.new('L', (W, T), 0); f = ImageFont.truetype(F, PX*q*ss); y = 84*q*ss; r = DOT*q*ss/2; d = ImageDraw.Draw(b); c = r*min(1, k*1.8); d.ellipse([r-c+2, y-PX*q*ss*.335-c, r+c+2, y-PX*q*ss*.335+c], fill=255); ImageDraw.Draw(a).text((2+DOT*q*ss*1.95-(1-smooth(k))*16*q*ss, y), s, int(255*smooth(k*1.25-.25)), font=f, anchor='ls'); g = lambda i: np.asarray(i.resize((W//ss, T//ss), Image.BOX), np.float32)/255; return g(a), g(b), int(X*q), int((Y-84)*q)
def lay(im, f):
    """The frame with its line."""
    for s, a, b in CUTS:
        if a <= f < b and s in NAME:
            t = f-a; e = OUT.get(s, 999); k = min((t-IN+1)/6., (e-t)/3.) if t < e else 0
            if k <= 0: return im
            A = np.asarray(im.convert('RGB'), np.float32); h, w = A.shape[:2]; L, D, x, y = layer(NAME[s], min(k, 1), w, h); y -= int(UP.get(s, 0)*w/1080); B = A[y:y+L.shape[0], x:x+L.shape[1]]; L, D = L[:B.shape[0], :B.shape[1]], D[:B.shape[0], :B.shape[1]]; n = max(4, int(9*w/1080)); wide = lambda c: np.asarray(Image.fromarray(np.uint8(np.clip(c, 0, 255))).resize((max(2, B.shape[1]//(5*n)), max(2, B.shape[0]//(5*n))), Image.BOX).resize((B.shape[1], B.shape[0]), Image.BICUBIC), np.float32); S = np.stack([wide(B[..., i]) for i in range(3)], 2); lum = (S*[.2126, .7152, .0722]).sum(2); full = smooth((1-S.min(2)/np.maximum(S.max(2), 1)-.4)/.25)
            m = smooth((lum-108-44*full)/24)[..., None]                       # on grey the line turns dark early, on full blue it stays white
            ink = 255*(1-m)+np.array([12, 38, 150.])*m; dot = np.array([255., 255, 255])*(1-m)+np.array([37, 99, 235.])*m; C = B*(1-L[..., None])+ink*L[..., None]; C = C*(1-D[..., None])+dot*D[..., None]; A = A.copy(); A[y:y+B.shape[0], x:x+B.shape[1]] = C; return Image.fromarray(np.uint8(np.clip(A+.5, 0, 255)))
    return im
if __name__ == '__main__':
    src, out = sys.argv[1:3]; a, b = map(int, sys.argv[3].split('-')) if len(sys.argv) > 3 else (0, END); os.makedirs(out, exist_ok=True)
    for f in range(a, b):
        p = '%s/%04d.jpg' % (src, f)
        if not os.path.exists(p): continue
        A = Image.open(p).convert('RGB'); A = amber(A) if any(u <= f < v for u, v in WARM) else A; lay(Image.fromarray(np.uint8(true_blue(A)+.5)), f).save('%s/%04d.jpg' % (out, f), quality=95, subsampling=0)
