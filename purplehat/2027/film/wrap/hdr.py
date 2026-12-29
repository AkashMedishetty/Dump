"""Light as the phone recorded it. Everything in the wrap-up is worked out in linear light with the wide colours of BT.2020; 1 = a white sheet of paper, lamps and screens go up to 3.77.
Files hold the HLG signal: live pictures and finished pictures as 10-bit AVIF, layers as 16-bit PNG. The film leaves as HLG (HDR); sdr() makes the picture for ordinary screens from the same light."""
import os, numpy as np, cv2
A_, B_, C_ = .17883277, .28466892, .55991073; WHITE = .265                                                 # HLG; paper white is 75 % of the signal
TO2020 = np.float32([[.6274, .3293, .0433], [.0691, .9195, .0114], [.0164, .0880, .8956]]); TO709 = np.float32([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]]); LUMA = np.float32([.2627, .6780, .0593])
def light(s): s = np.asarray(s, np.float32); return np.where(s <= .5, s*s/3, (np.exp((s-C_)/A_)+B_)/12)/WHITE
def signal(x): e = np.clip(np.asarray(x, np.float32)*WHITE, 0, 1); return np.where(e <= 1/12, np.sqrt(3*e), A_*np.log(np.maximum(12*e-B_, 1e-6))+C_)
T10, T16 = np.float32(light(np.arange(1024)/1023.)), np.float32(light(np.arange(65536)/65535.)); T64 = np.float32(light(np.minimum(np.arange(65536)/65472., 1.)))
srgb = lambda q: q/12.92 if q <= .04045 else ((q+.055)/1.055)**2.4
S8 = np.float32([srgb(q/255) for q in range(256)])
def lin(h):
    """A colour of the brand (#rrggbb) as light."""
    return np.float32(TO2020@np.float32([srgb(int(h[i:i+2], 16)/255) for i in (1, 3, 5)]))
def read(p):
    """A picture file as light, RGB: AVIF 10 bit or PNG 16 bit (HLG), JPEG and 8-bit PNG (ordinary)."""
    I = cv2.imread(p, cv2.IMREAD_UNCHANGED); assert I is not None, p; I = I[..., 2::-1]
    if I.dtype == np.uint8: return np.float32(S8[I]@TO2020.T)
    return T10[np.minimum(I, 1023)] if p.endswith('.avif') else T16[I]
def write(p, x, q=90, speed=9):
    """Light into a file, by its name: .avif 10 bit or .png 16 bit. A trace of noise instead of steps."""
    s = signal(x)[..., ::-1]
    if p.endswith('.avif'): return cv2.imwrite(p, np.uint16(np.clip(s*1023+np.random.default_rng(1).random(s.shape[:2], np.float32)[..., None], 0, 1023)), [cv2.IMWRITE_AVIF_QUALITY, q, cv2.IMWRITE_AVIF_DEPTH, 10, cv2.IMWRITE_AVIF_SPEED, speed])
    return cv2.imwrite(p, np.uint16(np.clip(s*65535+.5, 0, 65535)), [cv2.IMWRITE_PNG_COMPRESSION, 1])
def sdr(x, dither=0):
    """Light as an ordinary picture (sRGB, 0..1): the colours of BT.709, soft highlights that keep their colour."""
    x = np.maximum(np.asarray(x, np.float32), 0); Y = x@LUMA; x = x*(np.maximum(Y, 1e-6)**.12)[..., None]; x = x@TO709.T; y = np.maximum(x@np.float32([.2126, .7152, .0722]), 1e-6); lo = np.minimum(x.min(-1), 0); k = y/(y-lo+1e-9); x = np.maximum(y[..., None]+(x-y[..., None])*k[..., None], 0)
    t = .62; m = x.max(-1, keepdims=True); f = np.where(m > t, (t+(1-t)*(1-np.exp(-(m-t)/(1-t)/1.35)))/np.maximum(m, 1e-6), 1.); z = x*f; z = np.clip(z*.875+np.minimum(x, 1)*.125, 0, 1); return np.where(z <= .0031308, z*12.92, 1.055*np.power(np.maximum(z, 1e-7), 1/2.4)-.055)
def see(x): return np.uint8(np.clip(sdr(x), 0, 1)[..., ::-1]*255+.5)
def frames(src, t0, t1, w=1080, fps=60, tag=''):
    """Pictures of a clip from t0 to t1 seconds, upright, w wide, HLG signal in 16 bit (as the phone wrote it); clips with fewer than 50 pictures a second get the ones between by movement."""
    import subprocess as sp; h = w*16//9; q = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', src], capture_output=True, text=True, stdin=sp.DEVNULL).stdout.split()[0].strip(',').split('/'); r = float(q[0])/float(q[1])
    a = max(0., t0-.2); vf = 'scale=%d:%d:in_color_matrix=bt2020:in_range=tv:flags=lanczos,format=gbrp10le' % (w, h); p = sp.Popen(['ffmpeg', '-v', 'error', '-nostdin', '-i', src, '-ss', '%.4f' % a, '-to', '%.4f' % (t1+.1), '-vf', vf+',showinfo' if False else vf, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gbrp10le', '-'], stdout=sp.PIPE, bufsize=w*h*6)
    F = []
    while True:
        b = p.stdout.read(w*h*6)
        if len(b) < w*h*6: break
        g = np.frombuffer(b, np.uint16).reshape(3, h, w); F.append(np.stack([g[2], g[0], g[1]], -1))                      # planes G B R
    p.wait(); n = len(F); at = a+np.arange(n)/r; out = []; T = np.arange(int(np.ceil(t0*fps-1e-6)), int(np.floor(t1*fps+1e-6))+1)/float(fps); FL = {}
    for t in T:
        x = min(max((t-at[0])*r, 0.), n-1.); i = int(x); k = x-i
        if r > 50 or k < .04 or i+1 >= n: out.append(np.uint16(np.minimum(np.uint32(F[min(n-1, int(round(x)))])*64, 65535))); continue
        if i not in FL: g = [np.uint8(cv2.resize(cv2.cvtColor(np.float32(f)/1023., cv2.COLOR_RGB2GRAY), (w//3, h//3), interpolation=cv2.INTER_AREA)*255) for f in (F[i], F[i+1])]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); FL[i] = [cv2.resize(cv2.GaussianBlur(d.calc(*q, None), (0, 0), 1.5), (w, h))*3 for q in (g, g[::-1])]
        f0, f1 = FL[i]; y_, x_ = np.mgrid[0:h, 0:w].astype(np.float32); k = float(k); m = lambda f, d, s: cv2.remap(np.float32(f)/1023., np.float32(x_-d[..., 0]*s), np.float32(y_-d[..., 1]*s), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); out.append(np.uint16(np.clip((m(F[i], f0, k)*(1-k)+m(F[i+1], f1, 1-k)*k)*65472+.5, 0, 65535)))
    return T, out
