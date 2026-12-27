"""GO LIVE score: 16 s, 120 BPM, E minor / G. Every hit sits on a picture event in film.py.
Samples are CC0 (VCSL by Versilian Studios; Sonic Pi sample set). Sub, bass, risers, whooshes and interface sounds are synthesised here.
  VCSL=/path/vcsl SONICPI=/path/etc/samples python score.py out.wav"""
import os, sys, glob
import numpy as np, soundfile as sf, scipy.signal as ss, soxr
from pedalboard import Pedalboard, Reverb, Compressor, Limiter, HighpassFilter, LowpassFilter, HighShelfFilter, LowShelfFilter, PeakFilter, Delay, Chorus, Distortion, Convolution
SR = 48000; DUR = 16.0; N = int(SR * (DUR + 2)); VC, SP = os.environ['VCSL'], os.environ['SONICPI']; R = np.random.default_rng(12)
bus = {k: np.zeros((N, 2), np.float64) for k in ('kick', 'drum', 'sub', 'music', 'mallet', 'fx', 'ui')}
NN = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; midi = lambda s: NN[s[:-1]] + 12 * (int(s[-1]) + 1); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR; db = lambda x: 10 ** (x / 20)
_c = {}
def load(p, trim=True):
    if p not in _c:
        x, sr = sf.read(p, always_2d=True); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]; x = soxr.resample(x, sr, SR) if sr != SR else x
        if trim: a = np.abs(x).max(1); i = np.argmax(a > a.max() * .06); x = x[max(0, i - 48):]
        _c[p] = x / (np.abs(x).max() + 1e-9)
    return _c[p]
sp = lambda n: load(os.path.join(SP, n + '.flac')); vc = lambda pat: load(sorted(glob.glob(os.path.join(VC, 'Idiophones/Struck Idiophones', pat)))[0])
def shift(x, semi): return x if abs(semi) < .01 else soxr.resample(x, SR * 2 ** (semi / 12), SR)
def put(b, t, x, g=1., pan=0., dur=None, fade=.02):
    x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x
    if dur: n = min(len(x), int(dur * SR)); x = x[:n].copy(); k = min(n, int(fade * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
    i = int(round(t * SR)); s = max(0, -i); i = max(0, i); n = min(len(x) - s, N - i)
    if n > 0: a = (pan + 1) * np.pi / 4; bus[b][i:i + n] += x[s:s + n] * g * np.array([np.cos(a), np.sin(a)]) * 2 ** .5
def filt(x, lo=None, hi=None, o=2):
    if lo: x = ss.sosfilt(ss.butter(o, lo, 'hp', fs=SR, output='sos'), x, axis=0)
    if hi: x = ss.sosfilt(ss.butter(o, hi, 'lp', fs=SR, output='sos'), x, axis=0)
    return x
# --- pitched samples (true pitches measured; marimba, chimes and glock files are labelled an octave low)
def bank(pat, off, rx):
    import re; o = []
    for p in glob.glob(os.path.join(VC, pat)):
        m = re.search(rx, os.path.basename(p));
        if m: o.append((midi(m.group(1)) + off, p))
    return sorted(o)
B = {'mar': bank('Idiophones/Struck Idiophones/Marimba/*med*', 12, r'_([A-G]#?\d)_'), 'ep': bank('Electrophones/TX81Z/FM Piano/*vl2*', 0, r'_([A-G]#?\d)_'), 'epl': bank('Electrophones/TX81Z/FM Piano/*vl3*', 0, r'_([A-G]#?\d)_'),
     'chi': bank('Idiophones/Struck Idiophones/Hand Chimes/*', 12, r'_([A-G]#?\d)_'), 'glo': bank('Idiophones/Struck Idiophones/Glockenspiel/*soft*', 12, r'_([A-G]#?\d)_')}
def note(b, inst, n, t, g=1., d=1., pan=0.):
    m = midi(n) if isinstance(n, str) else n; r, p = min(B[inst], key=lambda q: abs(q[0] - m)); put(b, t, shift(load(p), m - r), g, pan, d, .12)
# --- synthesis
def glide(f0, f1, d, tau=None, h=(1, .25)): t = T(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(a * np.sin((i + 1) * ph) for i, a in enumerate(h)); return x * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .012) * (np.exp(-t / tau) if tau else 1)
def tick(f=2400, d=.018, body=.4): t = T(.06); return (R.normal(0, 1, len(t)) * np.exp(-t / (d * .16)) * .5 + body * np.sin(2 * np.pi * f * t) * np.exp(-t / d)) * np.minimum(1, t / .0004)
def click(g=1.):                                                   # mouse: down transient, body, soft release
    a = filt(tick(3100, .006, .9), 500); b = tick(1500, .010, .8); x = np.zeros(int(.16 * SR)); x[:len(a)] += a; x[:len(b)] += .6 * b; i = int(.058 * SR); u = filt(tick(3900, .005, .6), 900); x[i:i + len(u)] += .45 * u; return x * g
def whoosh(d, f0, f1, peak=.5, q=1.1, seed=0):
    r = np.random.default_rng(seed); n = int(d * SR); x = r.normal(0, 1, (n, 2)); k = 24; out = np.zeros((n, 2)); hop = n // k; w = np.hanning(2 * hop)
    for i in range(k + 1):                                         # sweeping band-pass, overlap-added
        a = (i - 1) * hop; s, e = max(0, a), min(n, a + 2 * hop)
        if e <= s: continue
        fc = f0 * (f1 / f0) ** (i / k); lo, hi = fc / (1 + q * .6), min(fc * (1 + q * .6), 20000); y = ss.sosfilt(ss.butter(2, [lo, hi], 'bp', fs=SR, output='sos'), x[s:e], axis=0); out[s:e] += y * w[s - a:e - a, None]
    t = np.linspace(0, 1, n); env = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6); out *= env[:, None]; return out / np.abs(out).max()
def pop(f=420, g=1.): t = T(.11); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t / .009))) / SR) * np.exp(-t / .026) * g
def boom(d=1.5, f=46): t = T(d); return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f + 120 * np.exp(-t / .035)) / SR) * np.exp(-t / .42)) * np.minimum(1, t / .001)

# ================================================================ groove
CUT, DROP, KILL = 4.0, 4.5, 15.38
kt = [0, 1, 2, 3] + [4.5 + .5 * i for i in range(22)]; kt = [t for t in kt if t < KILL]
tk = T(.34); kick = np.tanh(2.0 * np.sin(2 * np.pi * np.cumsum(49 + 165 * np.exp(-tk / .017) + 40 * np.exp(-tk / .06)) / SR) * np.exp(-tk / .125)) * .92; kick[:len(kick)] *= np.minimum(1, tk / .0006); kick *= np.minimum(1, (.34 - tk) / .05)
top = filt(sp('bd_haus')[:, 0][:int(.09 * SR)], 900); top *= np.exp(-np.arange(len(top)) / SR / .02)
for t in kt: g = .86 if t < 4 else 1.; put('kick', t, kick, g); put('kick', t, top, .30 * g)
clap = filt(sp('sn_dolf'), 700); snap = sp('perc_snap')
for t in [.5, 1.5, 2.5, 3.5] + [5.0 + i for i in range(11)]:
    if t >= KILL: continue
    e = t < 4; put('drum', t, snap, .55 if e else .42, .06, .3)
    if not e:
        put('drum', t, clap, .30, 0, .25)
        for j in range(3): put('drum', t + [0, .009, .017][j], filt(vc(f'Claps/Clap_rr{j + 1}.wav'), 500), [.40, .24, .22][j], [0, -.5, .5][j], .22)
hat, hato = filt(sp('hat_cab'), 5000), filt(sp('hat_gem'), 4500)
for i in range(128):
    t = i * .125
    if CUT <= t < DROP or t >= KILL: continue
    sw = .012 if i % 2 else 0; q = i % 4
    if t < 2: g = .16 if q in (0, 2) else 0
    elif t < 4: g = .16 * (1 - .8 * (t - 2) / .5) if t < 2.5 and q % 2 == 0 else .05 if q == 2 else 0
    else: g = [.09, .07, .0, .08][q]
    if g > 0: put('drum', t + sw, hat, g * R.uniform(.85, 1.1), .18, .07, .03)
    if t >= DROP and q == 2: put('drum', t, hato, .20, -.12, .16, .08)
    if t >= 6.5: put('drum', t + sw, vc(f'Shaker, Small/Mid_ShakerHighFaster_{"Down" if i % 2 == 0 else "Up"}_rr{1 + (i // 2) % 2}.wav'), .10 * [1, .55, .8, .55][q], .42, .12)
for t0, k in ((7.25, 4), (9.25, 4), (11.75, 4), (13.75, 4)):       # tiny fills into the cuts
    for j in range(k): put('drum', t0 + j * .0625, snap, .12 + .07 * j, (-1) ** j * .35, .10)

PROG = [('E', ['G3', 'B3', 'D4', 'F#4']), ('C', ['G3', 'B3', 'D4', 'E4']), ('G', ['G3', 'B3', 'D4', 'A4']), ('D', ['F#3', 'A3', 'D4', 'E4'])]; ROOT = {'E': 28, 'C': 24, 'G': 31, 'D': 26}
def chord(t): return PROG[int((t - DROP) // 1) % 4] if t >= DROP else PROG[0]
def bass(m, d, g, bright=1.):
    t = T(d); f = hz(m); ph = 2 * np.pi * f * t; e = np.minimum(1, t / .006) * np.minimum(1, (d - t) / .02); x = np.sin(ph) + .16 * np.sin(2 * ph)
    y = np.tanh(2.4 * (np.sin(ph * 2) + .5 * np.sign(np.sin(ph * 2 + .3)) * .6)); y = filt(y, 90, 340 + 900 * bright) * np.exp(-t / .16); return (x * .82 + y * .34 * bright) * e * g
t4 = T(2.0); put('sub', 0.02, bass(28, 1.98, .55, .3) * 1.); fade = 1 - .55 * np.clip(t4 / .5, 0, 1); put('sub', 2.0, bass(28, 2.0, .55, .12)[:len(t4)] * fade)
for i in range(88):
    t = DROP + i * .125
    if t >= KILL: break
    r = ROOT[chord(t)[0]] + (12 if ROOT[chord(t)[0]] < 28 else 0); p = i % 8
    pat = {0: (0, .20, .62), 2: (0, .11, .95), 3: (12, .09, .55), 5: (0, .11, .80), 6: (0, .11, .95), 7: (7, .09, .6)}
    if p in pat: o, d, g = pat[p]; put('sub', t + (.012 if p % 2 else 0), bass(r + o, d, g * .62))
# stabs: 3-3-2 against the kick, voiced in the middle
def stab(t, ch, g, d=.24, inst='ep'):
    for j, n in enumerate(ch): note('music', inst, n, t + j * .003, g * [1, .9, .9, .8][j], d, [-.45, .3, -.2, .5][j])
for t, g in ((0, .16), (.75, .10), (1.0, .14), (1.75, .10), (2.0, .16), (3.0, .13), (3.5, .10)): stab(t, PROG[0][1], g * .9, .5)
for b in range(11):
    t0 = DROP + b; ch = chord(t0)[1]
    for k, g in ((0, .22), (3, .17), (6, .19)) if b % 2 == 0 else ((0, .22), (3, .17), (5, .13), (7, .16)):
        t = t0 + k * .125 + (.012 if k % 2 else 0)
        if t < KILL: stab(t, ch, g, .19 if k else .34, 'epl' if k == 0 else 'ep')
for i in range(88):                                               # glass-clean top line, answers the stabs
    t = DROP + i * .125
    if t < 6.5 or t >= KILL or i % 8 not in (1, 4, 6): continue
    ch = chord(t)[1]; note('music', 'chi', midi(ch[(i * 5 + i // 8) % 4]) + 24, t + .006, .045, .7, (-1) ** i * .6)
def pad(t0, d, ch, g):
    t = T(d); x = np.zeros((len(t), 2))
    for j, n in enumerate(ch):
        for c in (0, 1):
            for det in (-.07, .05): f = hz(midi(n) + det * (1 if c else -1.3)); x[:, c] += 2 * ((f * t + .13 * j + .31 * c) % 1) - 1
    x = filt(x, 220, 1500); e = np.minimum(1, t / .06) * np.minimum(1, (d - t) / .10); put('music', t0, x / np.abs(x).max() * e[:, None], g)
for b in range(11): t0 = DROP + b; pad(t0, min(1.04, KILL - t0), chord(t0)[1], .13)

# ================================================================ picture events
DOTS = ['G5', 'B5', 'D6']; ui = lambda t, x, g=1., pan=0.: put('ui', t, x, g, pan)
def dot(t, i, g=.5, p=None): note('mallet', 'mar', DOTS[i], t, g, .9, (i - 1) * .4 if p is None else p); ui(t, pop([360, 420, 500][i]), .22 * g / .5, (i - 1) * .4)
# build
ui(.0, glide(240, 560, .28), .055); ui(.29, click(), .34); ui(.5, click(), .30); ui(.5, glide(300, 760, .30), .05, .15); ui(.80, tick(2600), .16, .2)
ui(1.0, click(), .30, -.2); ui(1.0, glide(330, 880, .36), .05, -.35); ui(1.25, glide(420, 1050, .32), .042, .4); put('fx', .92, whoosh(.55, 500, 2600, .45, seed=1), .10); ui(1.60, tick(2600), .15, .4)
for i, t in enumerate((1.5, 1.625, 1.75)): dot(t, i, .52)
# house lights: detents run down the fader, the room closes
k0 = lambda u: 16 * u ** 5 if u < .5 else 1 - (-2 * u + 2) ** 5 / 2; tt = np.linspace(0, 1, 2000); pos = np.array([k0(u) for u in tt])
ui(1.96, click(), .32, -.4)
for d in np.linspace(.04, .96, 17): t = 2.0 + .42 * tt[np.searchsorted(pos, d)]; ui(t, tick(2300 - 1100 * d, .012), .20, -.4 + .8 * d)
put('fx', 1.98, whoosh(.62, 4200, 160, .35, seed=2), .16); ui(2.42, tick(420, .03, 1.2), .38, .4); put('fx', 2.42, boom(.6, 40), .16)
put('fx', 2.62, whoosh(.36, 900, 2200, .5, seed=3), .05); ui(3.0, click(), .40); note('mallet', 'mar', 'E5', 3.0, .30, .6); note('mallet', 'mar', 'B5', 3.06, .22, .6)
ui(3.5, click(), .30); put('fx', 3.48, whoosh(.40, 1500, 380, .3, seed=4), .12); ui(3.5, glide(520, 240, .3), .05)
for j in range(4): ui(3.74 + j * .045, tick(1500 + 260 * j, .012), .15, -.35)
ui(3.96, tick(2800, .010), .16, -.2)
# the silence, the click, the breath in
ui(4.215, click(), .85); rev = vc('Suspended Cymbal 1/susCymb1_hit_mp1.wav')[:int(.34 * SR)][::-1] * np.linspace(0, 1, int(.34 * SR))[:, None] ** 3; put('fx', 4.16, rev, .34); put('fx', 4.22, whoosh(.28, 300, 5200, .96, seed=5), .16)
# GO
put('fx', 4.5, boom(1.7, 43), .60); put('fx', 4.5, vc('Suspended Cymbal 1/susCymb1_hit_f1.wav'), .20, 0, 2.2, 1.2); put('fx', 4.5, filt(sp('misc_cineboom'), 60, 5000), .20, 0, 1.6, .8); put('fx', 4.5, whoosh(.5, 5200, 500, .04, seed=6), .16)
def applause(t0, d, dens, g, seed, a=.15, r=.5):                   # real single claps, scattered: a real (small) room
    q = np.random.default_rng(seed)
    for _ in range(int(dens * d)):
        u = q.random() * d; e = min(1, u / a) * min(1, (d - u) / r); s = q.integers(1, 5); x = filt(shift(vc(f'Claps/SoloClap_vl{s}.wav'), q.uniform(-3, 4)), 500, q.uniform(3500, 9000)); put('fx', t0 + u, x, g * e * q.uniform(.4, 1), q.uniform(-.95, .95), .14)
applause(4.56, 1.5, 85, .10, 21, .1, 1.0)
for t, p, s in ((5.12, -.7, 7), (5.25, .7, 8)): put('fx', t - .04, whoosh(.44, 420, 3000, .72, seed=s), .20, p); ui(t + .36, tick(700, .03, 1.1), .20, p * .5)
for i, t in enumerate((5.62, 5.74, 5.87)): dot(t, i, .50)
put('fx', 5.56, whoosh(.5, 600, 2400, .7, seed=9), .09); ui(6.08, tick(520, .035, 1.2), .30); note('mallet', 'chi', 'B5', 6.1, .14, 1.4, .3); note('mallet', 'chi', 'E6', 6.1, .10, 1.4, -.3)
put('fx', 6.70, whoosh(.32, 2600, 520, .6, seed=10), .13); ui(6.98, pop(300), .28)
for i, t in enumerate((7.06, 7.185, 7.31)): dot(t + .02, i, .36)
# wordmark
put('fx', 7.46, whoosh(.36, 1200, 4800, .2, seed=11), .12)
for i in range(15): ui(7.5 + i * .024, tick(1700 + 90 * (i * 7 % 11), .010, .5), .15, -.6 + 1.2 * i / 14)
for t, f in ((8.0, 300), (8.5, 250), (9.0, 340)): ui(t, pop(f), .22); put('fx', t, whoosh(.16, 3800, 900, .05, seed=int(t * 10)), .10)
for i, n in enumerate(('B5', 'D6', 'E6', 'G6', 'A6', 'B6')): note('mallet', 'glo', n, 9.0 + i * .045, .075, .7, -.5 + .2 * i)
put('fx', 9.22, whoosh(.32, 500, 4200, .88, seed=12), .20)
# giant type
put('fx', 9.48, whoosh(.95, 190, 420, .35, 1.3, seed=13), .30); put('fx', 9.5, boom(.8, 50), .26); put('fx', 10.18, whoosh(.36, 600, 5200, .9, seed=14), .20)
# palette pills
for i, n in enumerate(('E4', 'G4', 'B4', 'D5')): t = 10.5 + i * .055; note('mallet', 'mar', n, t, .46, .8, -.5 + .33 * i); ui(t, pop(230 + 50 * i), .28, -.5 + .33 * i)
put('fx', 11.34, whoosh(.40, 700, 2600, .6, seed=15), .16); ui(11.36, glide(220, 620, .34), .05)
for i, n in enumerate(DOTS): note('mallet', 'mar', n, 11.70 + .035 * i, .40, .9, (i - 1) * .4)
ui(11.72, tick(600, .03, 1.1), .24)
# colour bands
put('fx', 12.0, vc('Bell Tree/Stroke/*Stroke_3*') if glob.glob(os.path.join(VC, 'Idiophones/Struck Idiophones/Bell Tree/Stroke/*Stroke_3*')) else vc('Bell Tree/*/*'), .055, .2, 1.1, .5); put('fx', 11.98, whoosh(.9, 900, 3600, .3, seed=16), .09); ui(12.0, pop(280), .30)
# one dot, then a crowd
put('fx', 12.80, whoosh(.36, 5200, 260, .62, seed=17), .20); ui(13.10, pop(210), .50); note('mallet', 'mar', 'E4', 13.12, .50, .8)
for (t, k), n in zip(((13.25, 2), (13.375, 3), (13.5, 4), (13.625, 5), (13.6875, 6), (13.75, 7)), ('G4', 'B4', 'D5', 'E5', 'G5', 'B5')):
    note('mallet', 'mar', n, t, .44, .6, (-1) ** k * .3)
    for j in range(k): ui(t + .006 * j + R.random() * .02, pop(R.uniform(320, 760)), .10, R.uniform(-.8, .8))
put('fx', 13.76, whoosh(.30, 2600, 300, .7, seed=18), .20)
# the set goes up: base, truss, wall, PA, then people
bd = os.path.join(VC, 'Idiophones/Struck Idiophones'); br = [load(p) for p in sorted(glob.glob(bd + '/Brake Drum/*Susp*v[12]*'))]; an = [load(p) for p in sorted(glob.glob(bd + '/Anvil/*v1*'))]
put('fx', 14.0, boom(.7, 52), .42); ui(14.0, tick(300, .04, 1.4), .40)
for t, x, g, p, s in ((14.06, 0, .16, -.2, -5), (14.11, 1, .10, -.6, 2), (14.15, 2, .10, .6, 4), (14.26, 0, .16, .1, 5), (14.30, 1, .06, .5, 9)): put('fx', t, filt(shift(br[x % len(br)], s), 200, 7000), g, p, .35, .2); ui(t, tick(500 + 90 * x, .03, 1.2), .18, p)
for i in range(74): t = 14.40 + .26 * R.random() + .14 * i / 74; note('mallet', 'mar', int(R.choice([64, 67, 71, 74, 76, 79, 83])), t, R.uniform(.035, .10), .25, R.uniform(-.8, .8)); ui(t, tick(R.uniform(700, 1500), .010, .9), R.uniform(.03, .07), R.uniform(-.8, .8))
applause(14.55, .86, 120, .12, 22, .22, .05)
# select, menu, STRIKE
ui(14.985, click(), .42); note('mallet', 'mar', 'B5', 15.0, .26, .5)
for j in range(4): ui(15.09 + j * .04, tick(1500 + 260 * j, .012), .15, .3)
ui(15.22, tick(2800, .010), .16, .3); ui(KILL, click(), .85, .15)
# everything drops
q = np.random.default_rng(5); put('fx', 15.5, boom(.5, 44), .46); put('fx', 15.46, whoosh(.54, 1800, 130, .25, 1.3, seed=19), .34)
for i in range(16): u = q.random() ** 1.6 * .34; x = (br + an)[q.integers(len(br + an))]; put('fx', 15.5 + u, filt(shift(x, q.uniform(-6, 7)), 250, 6500), q.uniform(.03, .085) * (1 - u), q.uniform(-.9, .9), .26, .2)
for i in range(46): u = q.random() ** 1.4 * .38; note('mallet', 'mar', int(q.choice([64, 67, 71, 74, 76, 79, 83])), 15.5 + u, q.uniform(.03, .10) * (1 - 1.6 * u), .16, q.uniform(-.9, .9))

# ================================================================ mix
def fx(b, chain): return Pedalboard(chain)(b.T.astype(np.float32), SR).T.astype(np.float64)
duck = np.ones(N)
for t in kt: i = int(t * SR); n = int(.24 * SR); u = np.linspace(0, 1, n); duck[i:i + n] = np.minimum(duck[i:i + n], .22 + .78 * u ** 1.4)
d2 = 1 - (1 - duck) * .62
gate = np.ones(N); a, b = int(CUT * SR), int(DROP * SR); gate[a:b] = 0; gate[a - 480:a] = np.linspace(1, 0, 480); z = int(KILL * SR); gate[z:] = 0; gate[z - 240:z] = np.linspace(1, 0, 240)
# house lights: low-pass closes on the music from 2.0 to 2.45
mus = bus['music']; dark = filt(mus, None, 420, 2); cf = np.interp(np.arange(N) / SR, [0, 2.0, 2.42, 4.49, 4.5], [0, 0, 1, 1, 0])[:, None]; mus = mus * (1 - cf) + dark * 1.5 * cf
dr = bus['drum']; cd = np.interp(np.arange(N) / SR, [0, 2.0, 2.42, 4.49, 4.5], [0, 0, .75, .75, 0])[:, None]; dr = dr * (1 - cd) + filt(dr, None, 1200) * cd
room = [HighpassFilter(320), Reverb(room_size=.32, damping=.45, wet_level=1, dry_level=0, width=1.)]; hall = [HighpassFilter(420), Reverb(room_size=.72, damping=.5, wet_level=1, dry_level=0, width=1.)]
music = fx(mus, [HighpassFilter(150), Chorus(rate_hz=.6, depth=.12, mix=.22), Compressor(-20, 2.2, 8, 90)]); music = (music + .16 * fx(music, room)) * d2[:, None] * gate[:, None]
echo = fx(bus['mallet'], [HighpassFilter(500), Delay(.1875, .28, 1.0), LowpassFilter(5200)]); mal = bus['mallet'] + .16 * echo + .20 * fx(bus['mallet'], hall)
fxb = bus['fx'] + .14 * fx(bus['fx'], room); uib = bus['ui'] + .10 * fx(bus['ui'], room)
drum = fx(dr, [HighpassFilter(180), Compressor(-16, 2.5, 4, 70)]); drum = (drum + .07 * fx(drum, room)) * gate[:, None]
sub = fx(bus['sub'], [LowpassFilter(1800), Compressor(-14, 3, 6, 80)]) * duck[:, None] * gate[:, None]; sub = np.repeat(sub.mean(1, keepdims=True), 2, 1); kk = bus['kick'] * gate[:, None]
stems = {'kick': kk * .76, 'sub': sub * 1.10, 'drum': drum * 1.75, 'music': music * 1.45, 'mallet': mal * .66, 'fx': fxb * 1.0, 'ui': uib * .95}
mix = sum(stems.values()); mix = fx(mix, [HighpassFilter(26), LowShelfFilter(90, -1.0), PeakFilter(320, -1.5, .9), HighShelfFilter(6500, 2.5), Compressor(-13, 1.8, 18, 130)])
if __name__ == '__main__':
    out = sys.argv[1]; n = int(DUR * SR); mix = mix[:n]; k = int(.05 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]; 
    import pyloudnorm as pl; M = pl.Meter(SR); g = db(-14 - M.integrated_loudness(mix))      # -14 LUFS, true peak under -1 dB (4x oversampled limiter)
    for _ in range(4):
        up = soxr.resample(mix * g, SR, SR * 4); up = np.tanh(up * .85) / .85; lm = Pedalboard([Limiter(-1.6, 60)])(up.T.astype(np.float32), SR * 4).T; y = soxr.resample(np.clip(lm, -db(-1.2), db(-1.2)).astype(np.float64), SR * 4, SR)[:n]; g *= db(-14 - M.integrated_loudness(y))
    tp = np.abs(soxr.resample(y, SR, SR * 4)).max(); y *= min(1, db(-1.0) / tp); print('LUFS', round(M.integrated_loudness(y), 2), 'true peak dB', round(20 * np.log10(np.abs(soxr.resample(y, SR, SR * 4)).max()), 2)); sf.write(out, y, SR, subtype='PCM_24')
    if len(sys.argv) > 2: [sf.write(os.path.join(sys.argv[2], k_ + '.wav'), v[:n], SR) for k_, v in stems.items()]
