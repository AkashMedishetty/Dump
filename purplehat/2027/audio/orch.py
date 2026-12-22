"""PhE 2027 sound kit: a recorded orchestra, tabla and percussion played from Python.
All samples are public domain (CC0): VSCO-2-CE by Versilian Studios, and Sonic Pi's sample set. Nothing here is a synth beep."""
import glob, os, re, functools
import numpy as np, soundfile as sf, soxr
from scipy import signal

SR = 48000
VSCO = '/opt/phe/samples/vsco/'
PI = '/opt/phe/samples/sp/etc/samples/'
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

def midi(n):
    """'A3' (scientific, A4 = 440 Hz) to a MIDI number."""
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', n); return PC[m[1]]+{'#': 1, 'b': -1, '': 0}[m[2]]+12*(int(m[3])+1)

@functools.lru_cache(400)
def _raw(path):
    x, sr = sf.read(path, dtype='float32', always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    e = np.abs(x).max(1); on = np.argmax(e > max(1e-4, e.max()*.02)); return x[max(0, on-int(.004*sr)):, :2], sr

def load(path, semis=0., gain=1.):
    x, sr = _raw(path); q = 2**(semis/12); y = soxr.resample(x, sr*q, SR, quality='HQ') if (sr*q != SR) else x.copy(); return y.astype(np.float32)*gain

class Section:
    """One instrument folder. The library names middle C as C3, so its octaves are one below scientific pitch."""
    def __init__(s, folder, octave=1, pat='*.wav'):
        s.n = {}
        for p in sorted(glob.glob(glob.escape(VSCO+folder)+'/'+pat)):
            b = os.path.basename(p); m = re.search(r'_([A-G])(#?)(-?\d)(?=[_.])', b)
            if not m: continue
            v = re.search(r'_v(\d)', b); s.n.setdefault(midi(m[1]+m[2]+m[3])+12*octave, {}).setdefault(int(v[1]) if v else 1, []).append(p)
        s.keys = sorted(s.n); s.rr = 0
        if not s.keys: raise ValueError('no samples in '+folder)
    def note(s, m, dur, vel=.8, attack=.004, release=.25, tune=0.):
        k = min(s.keys, key=lambda a: abs(a-m)+(0 if a <= m else .3)); vs = sorted(s.n[k]); v = vs[min(len(vs)-1, int(vel*len(vs)))]; L = s.n[k][v]; s.rr += 1
        x = load(L[s.rr % len(L)], m-k+tune); n = int((dur+release)*SR); x = x[:n].copy(); a = max(1, int(attack*SR)); x[:a] *= np.linspace(0, 1, a)[:, None]**.7
        r = min(len(x), int(release*SR)); st = min(len(x)-r, int(dur*SR)); st = max(0, st); f = np.ones(len(x)); f[st:] = np.exp(-np.arange(len(x)-st)/(release*SR)*4.5); tail = min(256, len(x)); f[-tail:] *= np.linspace(1, 0, tail)
        return x*f[:, None].astype(np.float32)*(.25+.75*vel)

@functools.lru_cache(None)
def section(name):
    T = {'vln.spic': 'Strings/Violin Section/Spic', 'vln.sus': 'Strings/Violin Section/susVib', 'vln.trem': 'Strings/Violin Section/Trem', 'vln.pizz': 'Strings/Violin Section/Pizz', 'vla.spic': 'Strings/Viola Section/spic', 'vla.sus': 'Strings/Viola Section/susvib', 'vla.trem': 'Strings/Viola Section/trem',
         'vc.spic': 'Strings/Cello Section/spic', 'vc.sus': 'Strings/Cello Section/susvib', 'vc.trem': 'Strings/Cello Section/trem', 'vc.pizz': 'Strings/Cello Section/pizzT', 'cb.spic': 'Strings/Solo Contrabass/Spic', 'cb.sus': 'Strings/Solo Contrabass/SusVib', 'cb.trem': 'Strings/Solo Contrabass/Trem', 'cb.pizz': 'Strings/Solo Contrabass/Pizz',
         'hn.sus': 'Brass/F Horn/sus', 'hn.stac': 'Brass/F Horn/stac', 'tbn.stac': 'Brass/Tenor Trombone/stac', 'tbn.sus': 'Brass/Tenor Trombone/sus', 'tba.stac': 'Brass/Tuba/stac', 'tba.sus': 'Brass/Tuba/sus', 'tpt.stac': 'Brass/Trumpet/stac', 'tpt.sus': 'Brass/Trumpet/susvib', 'harp': 'Strings/Harp', 'glock': 'Percussion/Glock', 'marimba': 'Percussion/Marimba', 'piano': 'Keys/Upright Piano'}
    return Section(T[name], 0 if name == 'harp' else 1)                                      # the harp's own files already use scientific pitch

# ------------------------------------------------------------------ timeline
def db(x): return 10**(x/20)
class Bus:
    def __init__(s, seconds): s.x = np.zeros((int(seconds*SR)+SR*4, 2), np.float32); s.sec = seconds
    def add(s, x, t, gain=0., pan=0., width=1.):
        """gain in dB, pan -1..1."""
        if x.ndim == 1: x = np.stack([x, x], 1)
        if width != 1: m = x.mean(1, keepdims=True); x = m+(x-m)*width
        i = int(round(t*SR)); g = db(gain); a = (pan+1)*np.pi/4; y = x*np.array([np.cos(a), np.sin(a)], np.float32)*1.4142*g
        if i < 0: y = y[-i:]; i = 0
        n = min(len(y), len(s.x)-i)
        if n > 0: s.x[i:i+n] += y[:n]
        return s
    def env(s, pts):
        """Automation in dB: [(time, dB), ...]."""
        t = np.arange(len(s.x))/SR; s.x *= db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts])).astype(np.float32)[:, None]; return s

# ------------------------------------------------------------------ processing
def filt(x, kind, f, order=2): return signal.sosfiltfilt(signal.butter(order, f, kind, fs=SR, output='sos'), x, axis=0).astype(np.float32)
def shelf(x, f, gain, high=True):
    A = 10**(gain/40); w = 2*np.pi*f/SR; c, s_ = np.cos(w), np.sin(w); al = s_/2*np.sqrt(2.); q = 2*np.sqrt(A)*al; sg = 1 if high else -1
    b = [A*((A+1)+sg*(A-1)*c+q), -sg*2*A*((A-1)+sg*(A+1)*c), A*((A+1)+sg*(A-1)*c-q)]; a = [(A+1)-sg*(A-1)*c+q, sg*2*((A-1)-sg*(A+1)*c), (A+1)-sg*(A-1)*c-q]; return signal.lfilter(np.array(b)/a[0], np.array(a)/a[0], x, axis=0).astype(np.float32)
def sat(x, drive=1.5): return np.tanh(x*drive)/np.tanh(drive)
def rev(x): return x[::-1].copy()
def fade(x, a=.005, b=.02): n, m = int(a*SR), int(b*SR); y = x.copy(); y[:n] *= np.linspace(0, 1, n)[:, None]; y[-m:] *= np.linspace(1, 0, m)[:, None]**1.5; return y

@functools.lru_cache(8)
def hall(rt=2.6, pre=.018, bright=.55, size=1., seed=4):
    """A large room: sparse early reflections, then a diffuse tail whose top end dies first."""
    r = np.random.default_rng(seed); n = int((rt*1.25+pre)*SR); t = np.arange(n)/SR; out = np.zeros((n, 2), np.float32)
    for lo, hi, k in ((40, 180, 1.12), (180, 700, 1.05), (700, 2500, .88), (2500, 6000, .30+.5*bright), (6000, 14000, .12+.3*bright)):
        w = r.standard_normal((n, 2)).astype(np.float32); w = signal.sosfilt(signal.butter(2, (lo, hi), 'band', fs=SR, output='sos'), w, axis=0); w /= w.std()+1e-9; out += (w*np.exp(-6.9*t/(rt*k))[:, None]*{40: .75, 180: 1, 700: .9, 2500: .55, 6000: .3}[lo]).astype(np.float32)
    out *= (1-np.exp(-t/(.028*size)))[:, None].astype(np.float32); er = np.zeros_like(out)
    for i in range(26): d = int((.007+.075*size*r.random()**1.3)*SR); er[d, i % 2] += r.choice([-1, 1])*.9*np.exp(-d/SR*22)
    out = out/np.sqrt((out**2).sum(0).mean())*.9; er = signal.sosfilt(signal.butter(1, (150, 7000), 'band', fs=SR, output='sos'), er, axis=0); er = er/np.sqrt((er**2).sum(0).mean()+1e-9)*.55; h = np.zeros((n+int(pre*SR), 2), np.float32); h[int(pre*SR):] = out+er; return h
def reverb(x, wet=-12., **k): h = hall(**k); y = signal.fftconvolve(x, h, axes=0)[:len(x)]; return y.astype(np.float32)*db(wet)

def comp(x, thr=-18., ratio=3., att=.008, rel=.14, makeup=0., key=None):
    e = np.abs(x if key is None else key).max(1); hop = 48; m = len(e)//hop; e = e[:m*hop].reshape(m, hop).max(1); a, r = np.exp(-hop/(att*SR)), np.exp(-hop/(rel*SR)); g = np.zeros(m); s_ = 0.
    lv = 20*np.log10(e+1e-7); red = np.maximum(0, (lv-thr)*(1-1/ratio))
    for i in range(m): c = red[i]; s_ = a*s_+(1-a)*c if c > s_ else r*s_+(1-r)*c; g[i] = s_
    return x*db(makeup-np.interp(np.arange(len(x)), np.arange(m)*hop, g)).astype(np.float32)[:, None]

def limit(x, ceil=-1.2, look=.004, rel=.09):
    up = signal.resample_poly(x, 2, 1, axis=0); pk = np.abs(up).max(1).reshape(-1, 2).max(1)[:len(x)]; c = db(ceil); g = np.minimum(1, c/np.maximum(pk, 1e-9)); L = int(look*SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(g, 2*L+1); a = np.exp(-1/(rel*SR)); y = np.empty_like(g); s_ = 1.
    for i in range(0, len(g), 16):
        t = g[i:i+16].min(); s_ = t if t < s_ else 1-(1-s_)*a**16 if t > 1-(1-s_)*a**16 else t; y[i:i+16] = s_
    return (x*uniform_filter1d(y, L)[:, None]).astype(np.float32)

def master(x, sec, lufs=-14., ceil=-1.2, low=28):
    import pyloudnorm as pyln
    x = x[:int(sec*SR)]; x = filt(x, 'high', low, 2); m = pyln.Meter(SR)
    for _ in range(4): x = limit(x*db(np.clip(lufs-m.integrated_loudness(x.astype(np.float64)), -12, 14)), ceil)
    f = int(.03*SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; pk = 20*np.log10(np.abs(signal.resample_poly(x, 4, 1, axis=0)).max()+1e-9)
    print(f'master {sec:.2f}s  {m.integrated_loudness(x.astype(np.float64)):.1f} LUFS  true peak {pk:.2f} dB'); return x

def write(path, x): sf.write(path, x, SR, subtype='PCM_24')
def pi(name, semis=0., gain=1.): return load(PI+name+'.flac', semis, gain)
def vs(path, semis=0., gain=1.): return load(VSCO+path, semis, gain)
