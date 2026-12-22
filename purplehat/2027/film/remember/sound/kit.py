"""Sound kit for "Remember this chair.": recorded objects, percussion, tabla and orchestra, all public domain (CC0). No synthesiser anywhere.
Every sample is trimmed to its attack and brought to the same perceived loudness, so a gain in dB means the same thing for a card and for a drum.
Libraries: Kenney (cards, latches, cloth), VCSL and VSCO-2-CE by Versilian Studios, Sonic Pi's sample set."""
import math, os, sys, json, glob, functools; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../../audio'))
import numpy as np, soundfile as sf, soxr
from scipy import signal
from orch import SR, midi, filt, shelf, sat, hall, comp, limit, master, db, section, Section, PI, VSCO
FPS, N16 = 24., 3.
KN, VC, VM = '/opt/phe/samples/kenney/', '/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/', '/opt/phe/samples/vcsl/Membranophones/'
VI = '/opt/phe/samples/vcsl/Idiophones/'; VP = VSCO+'Percussion/'
TUNE = json.load(open('/opt/phe/work/snd/tune.json')) if os.path.exists('/opt/phe/work/snd/tune.json') else {}
SEC = 26.
def _kw():
    import pyloudnorm as p; m = p.Meter(SR); return [f for f in m._filters.values()]
_K = _kw()
def kweight(x):
    for f in _K: x = signal.lfilter(f.b, f.a, x, axis=0)
    return x
def loud(x, win=.06):
    """Loudest 60 ms, K-weighted, dB."""
    y = kweight(x.astype(np.float64)); e = (y**2).sum(1)/2; n = max(1, int(win*SR)); e = np.concatenate([e, np.zeros(n)]); c = np.cumsum(np.r_[0., e]); return 10*np.log10(((c[n:]-c[:-n])/n).max()+1e-12)
def attack(x, lv=.5):
    """The sample at which the ear hears it: the smoothed envelope first reaches half its early peak."""
    e = np.abs(x).max(1); n = int(.0015*SR); e = np.convolve(e, np.ones(n)/n, 'same'); a = np.argmax(e > e.max()*.06); w = e[a:a+int(.09*SR)]; return int(a+np.argmax(w >= w.max()*lv))
def rd(path):
    x, sr = sf.read(path, dtype='float32', always_2d=True); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]; return x, sr
@functools.lru_cache(4000)
def hit(path, semis=0., cut=0., fade=.04, hp=0., lp=0., off=0., back=False, win=.06, width=1.):
    """(samples, attack index) at -20 dB loudness. off skips into the file (s), cut is the length kept after the attack, back plays it backwards."""
    x, sr = rd(path); x = x[int(off*sr):]; q = sr*2**(semis/12); x = soxr.resample(x, q, SR, quality='HQ') if abs(q-SR) > .01 else x
    if hp: x = signal.sosfilt(signal.butter(2, hp, 'high', fs=SR, output='sos'), x, axis=0)
    if lp: x = signal.sosfilt(signal.butter(2, lp, 'low', fs=SR, output='sos'), x, axis=0)
    a = attack(x); s = max(0, a-int(.03*SR)); x = x[s:].copy(); a -= s; n = int(.001*SR); x[:n] *= np.linspace(0, 1, n)[:, None]
    if cut: x = x[:a+int((cut+fade)*SR)]
    m = min(len(x), int(fade*SR)); x[-m:] *= (np.linspace(1, 0, m)**1.6)[:, None]
    if width != 1: c = x.mean(1, keepdims=True); x = c+(x-c)*width
    x = (x*db(-20-loud(x, win))).astype(np.float32)
    if back: x = x[::-1].copy(); a = len(x)-1-a
    return x, a
@functools.lru_cache(200)
def swell(path, lead, tail=.03, semis=0., hp=0.):
    """A crescendo or a rush of air: the last `lead` seconds before its peak, lined up on the peak."""
    x, sr = rd(path); q = sr*2**(semis/12); x = soxr.resample(x, q, SR, quality='HQ') if abs(q-SR) > .01 else x
    if hp: x = signal.sosfilt(signal.butter(2, hp, 'high', fs=SR, output='sos'), x, axis=0)
    w = int(.04*SR); p = int(np.argmax(np.convolve(np.abs(x).max(1), np.ones(w)/w, 'same'))); a = max(0, p-int(lead*SR)); x = x[a:p+int(tail*SR)].copy(); p -= a; n = max(1, int(p*.6)); x[:n] *= (np.linspace(0, 1, n)**1.5)[:, None]; m = max(1, min(len(x)-p, int(tail*SR))); x[-m:] *= np.linspace(1, 0, m)[:, None]
    return (x*db(-20-loud(x, .1))).astype(np.float32), p
@functools.lru_cache(4000)
def tone(name, m, dur, hard=.8, rel=.25, att=.004):
    """One note of a section, in tune, at -20 dB."""
    s = section(name); k = min(s.keys, key=lambda a: abs(a-m)+(0 if a <= m else .3)); x = s.note(m, dur, hard, att, rel, TUNE.get(name, {}).get(str(k), 0.)); a = attack(x) if dur < .5 else 0; return (x*db(-20-loud(x, .06 if dur < .5 else .4))).astype(np.float32), a
@functools.lru_cache(600)
def pitched(path, hz, note, cut=0., fade=.2, **k):
    """A struck thing whose strongest partial is hz, tuned to a note."""
    return hit(path, 12*np.log2(440*2**((midi(note)-69)/12)/hz), cut, fade, **k)
class Mix:
    """Named dry tracks plus one hall."""
    def __init__(s, sec=SEC): s.n = int((sec+4)*SR); s.t = {}; s.sec = sec; s.seg = 0; s.wet = []
    def tr(s, k):
        if k not in s.t: s.t[k] = np.zeros((s.n, 2), np.float32)
        return s.t[k]
    def put(s, k, h, f, g=0., pan=0., send=None, wide=1.):
        """Put a hit on track k so that its attack falls on frame f. g in dB, send to the hall in dB."""
        x, a = h; i = int(round(f/FPS*SR))-a; th = (np.clip(pan, -1, 1)+1)*np.pi/4; y = x*np.array([np.cos(th), np.sin(th)], np.float32)*1.4142*db(g)
        if i < 0: y = y[-i:]; i = 0
        n = min(len(y), s.n-i)
        if n <= 0: return
        s.tr(k)[i:i+n] += y[:n]
        if send is not None: s.tr('hall%d' % s.seg)[i:i+n] += y[:n]*db(send)
    def choke(s, a, b, wet=None, keep=()):
        """Everything played so far stops between frames a and b, for good; its hall dies along the curve wet. What comes later is untouched."""
        t = np.arange(s.n)/SR*FPS; g = np.interp(t, [a, b], [0, -90])
        for k in s.t:
            if k in keep or (k[:4] == 'hall' and k != 'hall%d' % s.seg): continue
            s.t[k] *= db(g).astype(np.float32)[:, None]*(t < b)[:, None]
        s.wet.append(wet); s.seg += 1
    def halls(s, **k):
        """The room, one tail per stretch so that a choke can kill the old one."""
        h = hall(**k); t = np.arange(s.n)/SR*FPS; out = np.zeros((s.n, 2), np.float32)
        for i in range(s.seg+1):
            if 'hall%d' % i not in s.t: continue
            y = signal.fftconvolve(s.t['hall%d' % i], h, axes=0)[:s.n]; w = s.wet[i] if i < len(s.wet) else None
            if w: y = y*(db(np.interp(t, [p[0] for p in w], [p[1] for p in w]))*(t < w[-1][0]))[:, None]
            out += y.astype(np.float32)
        return out
    def gain(s, k, pts):
        """Automation: [(frame, dB), ...], straight lines between."""
        t = np.arange(s.n)/SR*FPS; s.t[k] *= db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts])).astype(np.float32)[:, None]
def lp_sweep(x, pts, order=2):
    """A low-pass whose corner follows [(frame, Hz), ...]: blends between fixed filters a third of an octave apart."""
    C = np.array([350*2**(i/2) for i in range(12)]); t = np.arange(len(x))/SR*FPS; w = np.interp(np.interp(t, [p[0] for p in pts], [np.log(p[1]) for p in pts]), np.log(C), np.arange(len(C))); out = np.zeros_like(x); on = w < len(C)-1.001; lo = max(0, np.argmax(on)-SR//4); hi = min(len(x), len(x)-np.argmax(on[::-1])+SR//4) if on.any() else 0
    if not on.any(): return x
    seg = x[lo:hi]; ws = w[lo:hi]; o = np.zeros_like(seg)
    for i, c in enumerate(C):
        g = np.clip(1-np.abs(ws-i), 0, 1)
        if g.max() > 0: o += (seg if i == len(C)-1 else signal.sosfilt(signal.butter(order, min(c, SR*.45), 'low', fs=SR, output='sos'), seg, axis=0))*g[:, None].astype(np.float32)
    y = x.copy(); y[lo:hi] = o; return y.astype(np.float32)
