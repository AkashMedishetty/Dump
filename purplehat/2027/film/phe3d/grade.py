"""The grade. Tone mapping happens in a perceptual space (OKLab), because a pale tint of electric blue mixed in RGB looks lilac to the eye.
Here blue stays blue all the way up to white, whites are white, blacks settle on the brand's ink."""
import numpy as np, cv2
from phe3d.finish import glow, aberration, vignette, grain, load, save, _oetf, INK
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]], np.float32)
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .4505937099-.0-.0+.3321766-.3321766, -.8086757660]], np.float32); M2[2, 1] = .7827717662
I1, I2 = np.linalg.inv(M1).astype(np.float32), np.linalg.inv(M2).astype(np.float32)
def oklab(a): return np.cbrt(np.maximum(a@M1.T, 0))@M2.T
def rgb(l): return ((l@I2.T)**3)@I1.T
def sstep(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def unmix(L, k=1., blue=263., warm=48.):
    """Warm light on blue mixes to pink and violet. Here such a colour is taken apart into the brand's blue and the colour of brass and wood; the smaller part takes the same amount of the larger one with it. So blue goes over into wood through grey: no violet, no pink, and no hard edge, as there is when hues are turned."""
    b, w = ((np.cos(np.radians(h)), np.sin(np.radians(h))) for h in (blue, warm)); d = b[0]*w[1]-b[1]*w[0]; x, y = L[..., 1], L[..., 2]; p, q = (x*w[1]-y*w[0])/d, (b[0]*y-b[1]*x)/d; m = k*np.maximum(np.minimum(p, q), 0); L = L.copy(); L[..., 1], L[..., 2] = (p-m)*b[0]+(q-m)*w[0], (p-m)*b[1]+(q-m)*w[1]; return L

def tone(a, start=.60, contrast=1.08, pivot=.18, desat=.10, sat=1.0, lilac=1., deep=7.5, ink=.045, white=1., cream=0., fade=.42, sky=0., clean=0.):
    a = np.maximum(a, 0); l = a.max(2, keepdims=True); a = a*(np.maximum(l, 1e-6)/pivot)**(contrast-1); pk = a.max(2, keepdims=True); d = 1-start; new = np.where(pk < start, pk, 1-d*d/(np.maximum(pk, start)+d-start)); c = a*new/np.maximum(pk, 1e-6)
    g = 1-1/(desat*np.maximum(pk-new, 0)*2.2+1); L = oklab(c); w = np.cbrt(new); L = np.concatenate([L[..., :1]*(1-g)+w*g, L[..., 1:]*(1-g)*sat], 2)
    if clean: L = unmix(L, clean)
    if lilac:
        C = np.hypot(L[..., 1], L[..., 2]); h = np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360; k = lilac*sstep(L[..., 0], .42, .66)*(1-sstep(C, .105, .165))*sstep(h, 252, 266)*(1-sstep(h, 322, 345))
        h2 = np.radians(h+(248-h)*.82*k); C2 = C*(1-fade*k); L[..., 1], L[..., 2] = C2*np.cos(h2), C2*np.sin(h2)
    if deep:                                                                                # saturated blue in the shade leans violet: hold it on the brand's own hue
        C = np.hypot(L[..., 1], L[..., 2]); h = np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360; k = sstep(C, .06, .12)*sstep(h, 255, 262)*(1-sstep(h, 270, 279))*(1-.2*sstep(L[..., 0], .50, .72)); h2 = np.radians(h-deep*k); L[..., 1], L[..., 2] = C*np.cos(h2), C*np.sin(h2)
    if sky:                                                                                 # a light tint of the brand blue reads lavender: sunlit blue turns a few degrees towards the sky
        C = np.hypot(L[..., 1], L[..., 2]); h = np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360; k = sky*sstep(L[..., 0], .57, .68)*sstep(C, .03, .08)*sstep(h, 250, 256)*(1-sstep(h, 284, 296)); h2 = np.radians(h+(254.5-h)*.85*k); L[..., 1], L[..., 2] = C*np.cos(h2), C*np.sin(h2)
    if cream: k = cream*(1-sstep(np.hypot(L[..., 1], L[..., 2]), .02, .06))*sstep(L[..., 0], .80, .96); L[..., 2] += .010*k; L[..., 1] += .0015*k     # sunlit white keeps a trace of morning
    v = _oetf(np.clip(rgb(L)*white, 0, 1)).astype(np.float32); y = v.max(2, keepdims=True); return np.clip(v+INK*(1-y)**3*(ink/.055), 0, 1)

def shafts(a, vp, amount=.10, thr=1.7, reach=.55, tint=(1., .97, .92)):
    """Light hanging in the air of the hall: the bright windows smeared away from the sun's vanishing point vp (x, y in 0..1 of the frame, may lie outside)."""
    h, w = a.shape[:2]; sw, sh = 216, int(216*h/w); m = cv2.resize(np.minimum(np.maximum(a.min(2)-thr, 0), 1.2), (sw, sh), interpolation=cv2.INTER_AREA); cx, cy = vp[0]*sw, vp[1]*sh; k = reach/32
    for _ in range(6): z = 1+k; M = np.float32([[z, 0, (1-z)*cx], [0, z, (1-z)*cy]]); m = .5*(m+cv2.warpAffine(m, M, (sw, sh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)); k *= 2
    return a+cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.6), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]*amount*4*np.array(tint, np.float32)

def finish3(a, frame=0, ev=0., sun=None, haze=.10, bloom=.07, thr=1.15, halo=.015, ca=.35, vig=.14, grain_amt=.012, warm=0., air=(1., .97, .92), **k):
    a = a*2**ev; h = a.shape[0]/1920.
    if sun is not None and haze: a = shafts(a, sun, haze, tint=air)
    if warm: a = a*np.array([1+warm, 1, 1-warm], np.float32)
    a = glow(a, bloom, thr); a = glow(a, halo, thr*1.5, (1., .82, .62), (12, 40), (.6, .4)); a = aberration(a, ca*h); a = vignette(a, vig); return grain(tone(a, **k), grain_amt*min(1, h+.25), frame)
