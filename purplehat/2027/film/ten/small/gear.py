"""More players for the band: a tenor saxophone (one octave down it growls like a bass sax), an old trombone, a pipe organ (all recorded, CC0: VCSL and VSCO-2-CE by Versilian Studios), and two that are worked out:
an electric guitar (a plucked string, a loud amplifier, a loudspeaker) and a synthesiser keyboard."""
from ten.band import *
from ten.band import R
import glob, re, functools
from scipy import signal as sg
from orch import midi as _midi
SAX = '/opt/phe/samples/vcsl/Aerophones/Reed Aerophones/Tenor Saxophone/'; ORG = '/opt/phe/samples/vcsl/Aerophones/Edge-blown Aerophones/Pipe Organ/Loud/'; ORP = ORG[:-1]+' Pedal/'; OTB = '/opt/phe/samples/vsco/Brass/OldTrombone/'
@functools.lru_cache(None)
def lib(name):
    """midi -> files. The libraries call middle C 'C3' (sax, trombone); the organ has been measured."""
    D = dict(sax=(SAX+'Non-Vibrato/*vl3*.wav', 12), saxv=(SAX+'Vibrato/*.wav', 12), saxs=(SAX+'Staccato/*vl2*.wav', 12), org=(ORG+'*.wav', 12), orp=(ORP+'*.wav', 12), tb=(OTB+'Short/*_v3_*.wav', 12), fall=(OTB+'Fall/*.wav', 12)); pat, up = D[name]; o = {}
    for p in sorted(glob.glob(pat)): m = re.search(r'_([A-G])(#?)(-?\d)(?=[_.])', os.path.basename(p)); m and o.setdefault(_midi(m[1]+m[2]+m[3])+up, []).append(p)
    return o
RR = {}
def shp(x, dur, rel, att=.004):
    n = min(len(x), int((dur+rel)*SR)); x = x[:n].copy(); a = max(1, int(att*SR)); x[:a] *= np.linspace(0, 1, a)[:, None]**.7; s = min(n, int(dur*SR)); f = np.ones(n); f[s:] = np.exp(-np.arange(n-s)/(rel*SR)*4.5); t = min(256, n); f[-t:] *= np.linspace(1, 0, t); return (x*f[:, None]).astype(np.float32)
def level(x, win=.06): from kit import loud; return (x*db(-20-loud(x, win))).astype(np.float32)
@functools.lru_cache(2000)
def smp(name, m, dur, rel=.12, k=0, att=.004, grit=0.):
    """A note of one of the recorded players: (samples, attack)."""
    import soxr; from kit import attack; L = lib(name); q = min(L, key=lambda a: abs(a-m)+(0 if a >= m else .3)); p = L[q][k % len(L[q])]; x, sr = sf.read(p, dtype='float32', always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1); e = np.abs(x).max(1); x = x[max(0, int(np.argmax(e > e.max()*.03))-int(.004*sr)):]; r = sr*2**((m-q)/12); x = soxr.resample(x, r, SR) if abs(r-SR) > .01 else x
    if grit: x = x/np.abs(x).max(); y = np.tanh(x*(1+grit*6)); x = (1-.6*grit)*x+.6*grit*y
    x = shp(x, dur, rel, att); return level(x, .06 if dur < .5 else .3), (attack(x) if dur < .5 else 0)
def mm(n): return _midi(n) if isinstance(n, str) else n
def sax(f, n, d, g=-8., pan=.12, send=-9, grit=.35, st='saxs', tr='brass', att=.004): k = RR['s'] = RR.get('s', 0)+1; R.M.put(tr, smp(st if d < 5 else 'sax', mm(n), round(d/24, 3), .10, k, att, grit), f, g, pan, send)
def bari(f, n, d, g=-7., pan=-.18, send=-12, grit=.6): sax(f, n, d, g, pan, send, grit)
def tromb(f, n, d, g=-7., pan=.30, send=-9, grit=.2): k = RR['t'] = RR.get('t', 0)+1; (R.M.put('brass', smp('tb', mm(n), round(d/24, 3), .09, k, .003, grit), f, g, pan, send) if d < 9 else play('tbn.sus', mm(n), f, d, g, .95, send, 'brass', .12, .02))
def fall(f, n, g=-7., pan=.3, send=-8): R.M.put('brass', smp('fall', mm(n), 1.2, .3, 0, .003, .2), f, g, pan, send)
def organ(f, d, N_, g=-13., send=-4, rel=.5, att=.03): [R.M.put('organ', smp('orp' if mm(n) < 50 else 'org', mm(n), round(d/24, 3), rel, 0, att), f, g-(0 if i else -2), -.3+.6*i/max(1, len(N_)-1), send) for i, n in enumerate(N_)]
# ------------------------------------------------ electric guitar
def string(hz, dur, bright=.5, mute=0., seed=0, pick=.13):
    """Karplus and Strong's plucked string."""
    n = int(dur*SR); N = SR/hz; g = np.random.default_rng(seed); b = g.uniform(-1, 1, int(N)+1); b = sg.lfilter([1-.0], [1], b); c = int(max(1, pick*N)); b = b-np.r_[np.zeros(c), b[:-c]]; b = sg.lfilter([bright], [1, -(1-bright)], b); x = np.zeros(n); x[:len(b)] = b[:n]; D = int(N-.5); a = N-.5-D; loss = 10**(-3./(hz*(4.5 if not mute else .30/mute))); s = .5 if not mute else .5; h = np.convolve([1-a, a], [s, 1-s])*loss; A_ = np.zeros(D+4); A_[0] = 1; A_[D:D+3] -= h; return sg.lfilter([1], A_, x)
def amp(x, gain=26., tight=110.):
    """Tight low end, two stages of overdrive, a twelve-inch loudspeaker in front of a microphone."""
    f = lambda b, a, y: sg.lfilter(b, a, y); hp = sg.butter(2, tight, 'high', fs=SR, output='sos'); y = sg.sosfilt(hp, x); m = sg.butter(1, [500, 1500], 'band', fs=SR, output='sos'); y = y+.9*sg.sosfilt(m, y); u = np.repeat(y, 1); y = np.tanh(u*gain); y = sg.sosfilt(sg.butter(1, 160, 'high', fs=SR, output='sos'), y); y = np.tanh(y*2.6+.12)-np.tanh(.12); y = sg.sosfilt(sg.butter(4, 4700, 'low', fs=SR, output='sos'), y); y = sg.sosfilt(sg.butter(2, 85, 'high', fs=SR, output='sos'), y); pk = sg.butter(1, [2100, 3400], 'band', fs=SR, output='sos'); lo = sg.butter(1, [95, 170], 'band', fs=SR, output='sos'); return y+.55*sg.sosfilt(pk, y)+.5*sg.sosfilt(lo, y)
@functools.lru_cache(800)
def gtr(m, dur, mute, seed, power=True, gain=26.):
    S_ = [0, 7, 12] if power else [0]; o = []
    for ch in (0, 1): x = sum(string(440*2**((m+s-69)/12)*(1+(.0011 if ch else -.0009)), dur+.12, .62 if not mute else .42, mute, seed*7+i+13*ch)*(1., .8, .55)[i] for i, s in enumerate(S_)); x = x/np.abs(x).max(); o.append(amp(x, gain))
    x = np.stack(o, 1); return level(shp(x, dur, .06 if dur < .3 else .2, .001), .06 if dur < .5 else .3), 0
def guitar(f, n, d, g=-9., mute=0., send=-14, power=True, gain=26., pan=0.):
    k = RR['g'] = (RR.get('g', 0)+1) % 6; R.M.put('guitar', gtr(mm(n), round(d/24, 3), mute, k, power, gain), f, g, pan, send)
def chug(a, L, g=-11., d=1.7): [guitar(a+Q_()*i, n, d, g-(0 if i % 4 == 0 else 2.), 1.) for i, n in enumerate(L) if n]
def Q_(): from ten import band; return band.Q
# ------------------------------------------------ keyboard
def saw(hz, n, ph=0.): t = (np.arange(n)*hz/SR+ph) % 1.; k = hz/SR; y = 2*t-1; a = t < k; b = t > 1-k; u = t[a]/k; y[a] -= u+u-u*u-1; v = (t[b]-1)/k; y[b] -= v*v+v+v+1; return y
@functools.lru_cache(3000)
def synth(m, dur, cut=3200., env=3., seed=0, voices=5, sub=0.):
    """Detuned saws through a filter that closes."""
    hz = 440*2**((m-69)/12); n = int((dur+.18)*SR); g = np.random.default_rng(seed+m); o = np.zeros((n, 2))
    for i in range(voices): d = (i-(voices-1)/2)*.0032; s = saw(hz*(1+d), n, g.random()); p = .5+.42*(i-(voices-1)/2)/max(1, (voices-1)/2); o += s[:, None]*np.array([math.cos(p*math.pi/2), math.sin(p*math.pi/2)])
    if sub: o += (sub*voices*.7*np.sin(2*np.pi*hz/2*np.arange(n)/SR))[:, None]
    t = np.arange(n)/SR; e = np.exp(-t*env/dur if dur > .3 else -t*env*5); hi = sg.sosfilt(sg.butter(2, min(cut*2.6, 15000), 'low', fs=SR, output='sos'), o, axis=0); lo = sg.sosfilt(sg.butter(2, max(cut*.28, 180), 'low', fs=SR, output='sos'), o, axis=0); x = hi*e[:, None]+lo*(1-e[:, None]); return level(shp(x, dur, .12, .003), .06 if dur < .5 else .3), 0
def key_(f, n, d, g=-12., cut=3200., env=3., send=-9, pan=0., voices=5, sub=0.): R.M.put('synth', synth(mm(n), round(d/24, 3), cut, env, 0, voices, sub), f, g, pan, send)
def arpk(a, L, n, g=-13., cut=2600., st=None, up=0., d=1.5, open_=0.): [key_(a+(st or Q_())*i, L[i % len(L)], d, g+up*i-(0 if i % 4 == 0 else 1.5), cut*(1+open_*i/n), 2., -10, .35*(-1)**i) for i in range(n)]
# ------------------------------------------------ noises
def noise(sec, lo, hi, seed=0, shape=None): n = int(sec*SR); g = np.random.default_rng(seed); x = g.normal(size=(n, 2)); x = sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0); t = np.linspace(0, 1, n); e = np.ones(n) if shape is None else np.interp(t, [p[0] for p in shape], [p[1] for p in shape]); return level((x*e[:, None]).astype(np.float32), .3), 0
def boom(f, g=-3., hz=52., d=1.6, send=-14):
    n = int(d*SR); t = np.arange(n)/SR; x = np.sin(2*np.pi*(hz*t+hz*1.6*.055*(1-np.exp(-t/.055))))*np.exp(-t*3./d); x[:60] *= np.linspace(0, 1, 60); R.M.put('sub', ((np.stack([x, x], 1)*.35).astype(np.float32), 0), f, g, 0, send)
def heart(f, g=-6.): [boom(f+o, g-a, 46, .35, -20) for o, a in ((0, 0), (4.2, 3.5))]
def chirp(f, pts, d, g=-12., pan=0., send=-10, rough=0., seed=0, tr='air', harm=(1., .45, .22, .1)):
    """A voice for things that squeak: pitch along points (part of its length, Hz)."""
    n = int(d*SR); t = np.linspace(0, 1, n); hz = np.exp(np.interp(t, [p[0] for p in pts], [math.log(p[1]) for p in pts])); hz = hz*(1+rough*np.interp(t, np.linspace(0, 1, int(d*180)+2), np.random.default_rng(seed).normal(0, 1, int(d*180)+2))); p = 2*np.pi*np.cumsum(hz)/SR; x = sum(a*np.sin(p*(i+1)) for i, a in enumerate(harm)); e = np.interp(t, [0, .04, .7, 1], [0, 1, .8, 0]); x = np.tanh(x*1.4)*e; R.M.put(tr, (level(np.stack([x, x], 1).astype(np.float32)), 0), f, g, pan, send)
def tick(f, g=-16., k=0): R.M.put('click', V('Claves/Claves1_Hit_v1_rr1_Sum', cut=.03) if 0 else K('ui/click%d' % (1+k % 5), semis=7-3*(k % 2), cut=.03, hp=1400), f, g, .1, -12)
