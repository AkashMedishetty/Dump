"""Film finish: HDR frames in, graded frames out. Bloom and halation happen in linear light, before tone mapping."""
import cv2, numpy as np

def load(p, z=False):
    import OpenEXR
    with OpenEXR.File(p) as f:
        ch = f.channels(); names = list(ch); k = next((n for n in names if n in ('RGB', 'RGBA') or 'Combined' in n), None)
        a = ch[k].pixels if k and ch[k].pixels.ndim == 3 else np.stack([ch[next(n for n in names if n.endswith(c))].pixels for c in 'RGB'], -1)
        d = next((ch[n].pixels for n in names if 'Depth' in n or n == 'Z' or n.endswith('.Z')), None) if z else None
    a = np.nan_to_num(a[..., :3].astype(np.float32), posinf=64, neginf=0).copy(); return (a, None if d is None else np.minimum(d.astype(np.float32), 1e4).reshape(a.shape[:2])) if z else a

def _blur(a, s): return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REPLICATE)

def glow(a, amount=.12, thr=.9, tint=(1, 1, 1), radii=(6, 18, 52, 140), weights=(.42, .28, .19, .11)):
    """Lens bloom: energy above thr, summed over octaves, small radii at full res, wide ones on a pyramid."""
    h, w = a.shape[:2]; k = h/1920.; lum = a.max(2, keepdims=True); src = a*np.clip((lum-thr)/np.maximum(lum, 1e-4), 0, 1); src = np.minimum(src, 24)
    out = np.zeros_like(a)
    for r, wt in zip(radii, weights):
        r = r*k; d = max(1, int(r//4)); s = cv2.resize(src, (max(2, w//d), max(2, h//d)), interpolation=cv2.INTER_AREA) if d > 1 else src
        out += wt*cv2.resize(_blur(s, r/d), (w, h), interpolation=cv2.INTER_LINEAR)
    return a+out*amount*np.array(tint, np.float32)*4

def aberration(a, px=1.2):
    h, w = a.shape[:2]; out = a.copy(); s = px/(w/2)
    for ch, z in ((0, 1+s), (2, 1-s)):
        M = np.float32([[z, 0, (1-z)*w/2], [0, z, (1-z)*h/2]]); out[..., ch] = cv2.warpAffine(a[..., ch], M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out

def vignette(a, amount=.35, cy=.5):
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.sqrt(((x/w-.5)/.62)**2+((y/h-cy)/.62)**2); return a*(1-amount*np.clip(r-.35, 0, 1)**1.6)[..., None]

# AgX (Troy Sobotka), compact fit; keeps saturated coloured light from clipping into flat patches
_IN = np.array([[.842479062253094, .0784335999999992, .0792237451477643], [.0423282422610123, .878468636469772, .0791661274605434], [.0423756549057051, .0784336, .879142973793104]], np.float32)
_OUT = np.array([[1.19687900512017, -.0980208811401368, -.0990297440797205], [-.0528968517574562, 1.15190312990417, -.0989611768448433], [-.0529716355144438, -.0980434501171241, 1.15107367264116]], np.float32)
def agx(a, power=1.25, sat=1.35, slope=1., offset=0.):
    v = np.clip(a, 0, None)@_IN.T; v = np.clip(np.log2(np.maximum(v, 1e-10)), -12.47393, 4.026069); v = (v+12.47393)/(4.026069+12.47393)
    v2 = v*v; v4 = v2*v2; v = 15.5*v4*v2-40.14*v4*v+31.96*v4-6.868*v2*v+.4298*v2+.1191*v-.00232
    v = np.clip(v*slope+offset, 0, None)**power; l = v@np.array([.2126, .7152, .0722], np.float32); v = l[..., None]+sat*(v-l[..., None])
    v = v@_OUT.T; return np.clip(v, 0, 1)   # display-referred (already gamma-like)

def grain(a, amt=.022, seed=0):
    h, w = a.shape[:2]; r = np.random.default_rng(seed); n = r.standard_normal((h, w)).astype(np.float32); n = _blur(n, .7); n /= n.std()
    l = a.mean(2); return np.clip(a+(n*amt*(1-l)**.6*(.35+l**.5))[..., None], 0, 1)

def finish(a, frame=0, bloom=.14, thr=.85, halation=.05, ca=1.1, vig=.35, ev=0., power=1.22, sat=1.38, grain_amt=.02, tint_shadow=(.010, .004, .022)):
    a = a*2**ev; a = glow(a, bloom, thr); a = glow(a, halation, thr*1.6, (1., .28, .12), (10, 34), (.6, .4)); a = aberration(a, ca); a = vignette(a, vig)
    v = agx(a, power, sat); lum = v.mean(2, keepdims=True); v = v+np.array(tint_shadow, np.float32)*(1-lum)**4
    return grain(np.clip(v, 0, 1), grain_amt, frame)

# ------------------------------------------------------------------ brand grade
INK = np.array([13, 8, 34], np.float32)/255          # #0D0822, the brand's night
def _oetf(x): return np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-8)**(1/2.4)-.055)

def brand(a, start=.52, desat=.16, contrast=1.10, pivot=.18, ink=.055, sat=1.04):
    """Hue-true tone map (Khronos PBR Neutral idea, longer shoulder): one scale factor for all three channels, so electric
    blue stays 221 degrees at every exposure, highlights bend to clean white, blacks settle on the brand's ink instead of grey."""
    a = np.maximum(a, 0); l = a.max(2, keepdims=True); a = a*(np.maximum(l, 1e-6)/pivot)**(contrast-1)          # contrast on the peak, not per channel
    pk = a.max(2, keepdims=True); d = 1-start; new = np.where(pk < start, pk, 1-d*d/(np.maximum(pk, start)+d-start))
    c = a*new/np.maximum(pk, 1e-6); g = 1-1/(desat*np.maximum(pk-new, 0)+1); c = c*(1-g)+new*g
    if sat != 1: y = c@np.array([.2126, .7152, .0722], np.float32); c = np.clip(y[..., None]+sat*(c-y[..., None]), 0, 1)
    v = _oetf(np.clip(c, 0, 1)).astype(np.float32); y = v.max(2, keepdims=True)
    return np.clip(v+INK*(1-y)**3*(ink/.055), 0, 1)

def finish2(a, frame=0, bloom=.10, thr=1.0, halo=.03, ca=1.0, vig=.28, ev=0., grain_amt=.018, **k):
    """Finish for the brand film: neutral bloom (no red halation), hue-true tone map, ink blacks, fine grain."""
    a = a*2**ev; a = glow(a, bloom, thr); a = glow(a, halo, thr*1.6, (.55, .72, 1.), (12, 40), (.6, .4)); a = aberration(a, ca); a = vignette(a, vig)
    return grain(brand(a, **k), grain_amt, frame)

def save(p, v): cv2.imwrite(p, (np.clip(v, 0, 1)*255+.5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95] if p.endswith('jpg') else [])
