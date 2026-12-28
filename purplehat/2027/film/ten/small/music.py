"""Puts the orchestra together: python ten/small/music.py layers <folder with the model's parts> <folder for layers> [seeds]; then: finish <folder of layers> <out.wav> [layer=dB ...]. Parts played by the model, recorded strings, drums, cymbals and bells on the hits, the noises of the film, one big hall for everybody.
The level of every part rides with the picture; nothing is cut off, everything rings out."""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../..']
from ten.small.gear import *
from ten.small.edit import *
from ten.small import score as SC
import numpy as np, soundfile as sf, json
from scipy import signal
N = int(END/24*SR)
def curve(P): t = np.arange(N)/SR*24; return db(np.interp(t, [q[0] for q in P], [q[1] for q in P])).astype(np.float32)[:, None]
def gate(part, pre=2, rel=26, floor=-70.):
    """A part is open while it has notes, and rings for about a second after them."""
    t = np.arange(0, END+1, .5); o = np.zeros(len(t))
    for q, m, f, d in SC.NOTES:
        if q == part or (part == 'tut' and q in ('str', 'ost', 'brs', 'cho')): o[(t >= f-pre) & (t <= f+d)] = 1
    g = np.full(len(t), floor); last = -999
    for i, x in enumerate(t):
        if o[i]: last = x; g[i] = 0
        else: g[i] = max(floor, -(x-last)/rel*30)
    return list(zip(t, g))
# ---------------------------------------------------------------- recorded drums and metal
VP1 = '/opt/phe/samples/vsco/VSCO 1 Percussion/drums/'; CYM = [q for q in glob.glob(VSCO+'Percussion/*ymbal*') + glob.glob(VI+'Struck Idiophones/Suspended Cymbal*/*.wav')]
def B1(name, **k): return hit(VP1+'bass/'+name+'.wav', **k)
def big(f, g=0., huge=0):
    """The large drums of the hall: three different ones, never exactly together."""
    r = R.r; put('drum', (P('BDrumNewhit_v7_rr%d_Sum' % (1+int(r.integers(2))), semis=float(r.uniform(-.5, .5)), cut=.7, fade=.3), f, -2+g, -.10, -7), (B1('bdrum_fff_%d' % (1+int(r.integers(2))), semis=-1, cut=.9, fade=.5), f+.15, -4+g, .25, -6), (S('drum_tom_lo_hard', semis=-6, cut=.5, fade=.25), f+.1, -8+g, -.35, -7))
    if huge: put('drum', (P('BDrumNewhit_v7_rr2_Sum', semis=-5, cut=1.3, fade=.7), f, -2+g, .1, -5), (S('misc_cineboom', cut=2.4, fade=1.6), f, -7+g, 0, -10)); boom(f, -5+g, 41, 1.7, -18)
def roll(a, b, g=-8.):
    """A drum roll that grows until frame b."""
    n = int((b-a)/24*SR); x, sr = rd(VP1+'bass/bdrum_roll_long1.wav'); x = np.concatenate([x]*(1+n//max(1, len(x))))[:n]; e = np.linspace(0, 1, n)**2.2; R.M.put('drum', (level((x*e[:, None]).astype(np.float32), .3), 0), a, g, 0, -6); k = int((b-a)/1.0); [snare(a+(b-a)*i/k, g-9+9*(i/k)**1.5, i) for i in range(k)]
def cym(f, g=-6., lead=1.4, tail=2.2): mput('air', swell(CYM2 if 'CYM2' in globals() else VC+'Suspended Cymbal 1/susCymb1_cresc_2s.wav', lead, .12), f, g-3, 0, -8); crash(f, g+2)
def timpa(f, n, g=-4.): timp(f, n, g)
# ---------------------------------------------------------------- the noises of the film, under the music
def thunder(f, g=-6., d=2.6, seed=1):
    n = int(d*SR); r = np.random.default_rng(seed); x = np.cumsum(r.normal(size=(n, 2)), 0); x = sg.sosfilt(sg.butter(2, [28, 260], 'band', fs=SR, output='sos'), x, axis=0); t = np.arange(n)/SR; e = np.exp(-t*1.5)*.6
    for k in range(9): c = r.random()**1.7*d*.7; e += r.uniform(.3, 1.)*np.exp(-((t-c)/r.uniform(.04, .16))**2)*(1-c/d)
    c = sg.sosfilt(sg.butter(2, [900, 7000], 'band', fs=SR, output='sos'), r.normal(size=(n, 2)), axis=0)*(np.exp(-t*26)+.35*np.exp(-((t-.09)/.02)**2))[:, None]; x = x/np.abs(x).max()*e[:, None]+c/np.abs(c).max()*.28; x[:40] *= np.linspace(0, 1, 40)[:, None]; R.M.put('fx', (level(x.astype(np.float32), .2), 0), f, g, 0, -11)
def bed(a, b, lo, hi, g, seed=0, shape=None, tr='fx', send=-20): x, i = noise((b-a)/24., lo, hi, seed, shape or [(0, 0), (.06, 1), (.94, 1), (1, 0)]); R.M.put(tr, (x, i), a, g, 0, send)
def fx(h, f, g, pan=0., send=-8): R.M.put('fx', h, f, g, pan, send)
def noises():
    g = np.random.default_rng(4); [tick(12*i, -17-(2 if i % 2 else 0), i % 2) for i in range(10)]; fx(K('cloth3', semis=5, cut=.16), 107.4, -9); fx(K('cardFan1' if os.path.exists(KN+'cardFan1.ogg') else 'cloth1', semis=2, cut=.20), 108.4, -11, .1); swoosh(118, 0, .45, -9)
    thunder(150, -5); thunder(121, -10, 2.2, 5); bed(114, 182, 180, 7000, -24, 3); bed(116, 184, 40, 240, -15, 4, [(0, 0), (.1, 1), (.45, .5), (.62, 1.), (1, .8)])
    bed(180, 209, 30, 150, -12, 7, [(0, 1), (.8, .7), (1, 0)]); [heart(f, -6) for f in (186, 198)]
    for i in range(34): f = 183+24*g.random(); u = g.uniform(260, 900); chirp(f, [(0, u), (1, u*g.uniform(1.5, 2.6))], g.uniform(.03, .09), -26+6*g.random(), g.uniform(-.6, .6), -6, 0., i, 'fx', (1.,))
    chirp(209.5, [(0, 560), (.12, 1550), (.45, 1380), (.62, 1180), (1, 640)], .50, -5., 0, -3, .010, 3, 'fx'); bed(208, 250, 300, 9000, -13, 9, [(0, 1), (.2, .55), (1, 0)]); bed(229, 296, 5000, 13000, -34, 2); swoosh(300, 4, 1.1, -9); swoosh(360, 5, .7, -9)
    bed(358, 494, 2500, 12000, -36, 5); [swoosh(360+f, s, .22, -14, q) for f, s, q in ((30, 5, .3), (58, 7, -.3), (84, 4, .3), (104, 8, -.2), (120, 2, 0))]; fx(V('Hand Chimes/sus_A4_r01_main', semis=12, cut=.7), 373, -17, .3)
    [fx(S('elec_tick' if i % 2 else 'elec_blip2', semis=g.uniform(4, 14), cut=.02, hp=3000), 396+18*g.random(), -29+6*g.random(), g.uniform(-.2, .7)) for i in range(60)]; bed(394, 416, 4000, 12000, -24, 8, [(0, 0), (.4, 1), (1, 0)]); [fx(K('bookFlip%d' % (1+i % 3), semis=i-2, cut=.2), 424+3.5*i, -17, .4-.2*i) for i in range(4)]
    bed(491, 529, 350, 3600, -13, 11, [(0, .2), (.08, 1), (.75, .75), (1, 0)], 'fx', -10); people(492, 34, 150, -23); swoosh(528, 9, .3, -11); [chirp(564+q, [(0, h), (1, h)], .20, -29, .3, -8, 0., 0, 'fx', (1.,)) for q, h in ((9, 2525), (24, 2475))]; heart(576, -14)
    [fx(K('creak%d' % (1+i % 3), semis=-4+i, cut=.35), 600+f, -23, -.2+.4*(i % 2), -10) for i, f in enumerate((8, 23, 39, 54))]; swoosh(661, -3, .4, -15); bed(660, 710, 250, 1500, -24, 13, [(0, 0), (.2, .8), (.5, .4), (.75, 1), (1, .2)]); [fx(K('creak%d' % (1+i % 3), semis=-7+2*i, cut=.45), 660+f, -16, .35, -5) for i, f in enumerate((9, 24, 40))]
    for i, o in enumerate((0, 2, 4, 6, 8)):
        for h in range(5): fx(K('ui/click3', semis=-14, cut=.03), 708+o*3+.42*h, -14, .05, -12); chirp(708+o*3, [(0, 172), (1, 168)], .085, -13, .05, -14, .02, i, 'fx', (1., .8, .6, .5, .3))
    [fx(K('creak%d' % (1+i), semis=3-i, cut=.4), 708+f, -15+i, (-.5, .5, -.4)[i], -4) for i, f in enumerate((4, 14, 24))]; [heart(708+f, -8+i) for i, f in enumerate((12, 21, 28))]
    fx(S('perc_snap', cut=.12), 769, 0, 0, -2); fx(V('Claps/Clap_rr2', semis=7, cut=.05, hp=1200), 769, -8, 0, -5); bed(770, 830, 3000, 14000, -26, 17, [(0, 0), (.25, .6), (.8, 1), (1, .7)]); bed(828, 912, 60, 900, -18, 19, [(0, .2), (1, 1)]); chirp(903, [(0, 700), (.2, 1700), (1, 1250)], .22, -11, .1, -5, .012, 6, 'fx')
    fl = lambda f, x, q: fx(K('cloth%d' % (1+int(g.integers(4))), semis=6+4*g.random(), cut=.07, fade=.05), f, x, q, -6); [fl(f, -13, 0.) for f in (921, 927)]; u = g.random(460)**.36; [fl(934+37*q, -33+17*q+3*g.random(), float(g.uniform(-.9, .9))) for q in u]; bed(940, 972, 500, 9000, -17, 21, [(0, 0), (.6, .3), (1, 1)]); people(972, 100, 220, -27)
    [chime(e, n, -7, q) for e, n, q in ((1083, 'A5', -.2), (1089, 'D6', 0), (1095, 'F#6', .2))]
def drums():
    [big(f, -3+g, b) for f, g, b in SC.HIT]; [cym(f, g) for f, g in ((120, -7), (208, -5), (360, -8), (492, -5), (528, -9), (828, -5), (972, -3), (1032, -6), (1080, -4))]; [roll(a, b, g) for a, b, g in ((102, 120, -13), (196, 208, -13), (340, 360, -11), (474, 492, -10), (800, 828, -10), (888, 911, -10), (946, 972, -8), (1062, 1080, -9))]
    [timpa(f, n, g) for f, n, g in ((120, 'D', -3), (208, 'Bb', -3), (360, 'D', -4), (420, 'Bb', -4), (456, 'C', -4), (492, 'F', -3), (828, 'D', -2), (840, 'F', -4), (852, 'Bb', -3), (864, 'F', -4), (876, 'G', -3), (888, 'Bb', -3), (900, 'A', -2), (972, 'D', -1), (1032, 'G', -2), (1056, 'A', -2), (1080, 'D', 0))]; swoosh(828, 0, 1.2, -9); swoosh(972, 0, 1.4, -8)
TIMN = dict(D='D3', F='F3', G='G3', A='A2', Bb='Bb2', C='C3')
def timpa(f, n, g=-4.): put('drum', (pitched(VP+'Timpani/Timpani2_Hit_v4_rr1_Sum.wav', 180.5, TIMN[n], cut=1.0, fade=.6), f, -4+g, -.15, -6))
# ---------------------------------------------------------------- the desk
DYN = ((0, -6.5), (60, -5.5), (100, -3.5), (118, -2), (120, 0), (178, 0), (181, -6), (205, -6), (208, 1), (228, 0), (234, -4), (290, -3), (300, -2.5), (358, 0), (360, 0), (456, .5), (491, 1.5), (563, 1.5), (566, -5), (598, -5), (658, -5.5), (662, -7.5), (706, -8.5), (709, -7), (739, -4), (741, 1), (752, -3), (767, -2), (769, -7), (800, -3), (827, 1), (828, 2), (911, 2.5), (914, 0), (924, -4.5), (936, -7), (971, 0), (972, 2.5), (1079, 2), (1080, 3), (END, 0))
PART = dict(pno=(0., 1.5, -7), str=(-8., .9, -5), ost=(-9., .8, -8), brs=(-2., .8, -5), cho=(-2., .9, -3), mag=(-8., .9, -4), tut=(0., 1., -5), all=(-90., .5, -6), drm=(-90., .7, -7))   # the model's parts: dB, width of two takes, share of the hall
REAL = dict(ost=(-3., -6), brs=(-8., -4), str=(1., -4), mag=(-9., -5))                         # the recorded players: strings mostly from here, brass mostly from the model
DROP = dict(ost=((0, 0), (180, 0), (182, -4), (206, -4), (208, 0), (END, 0)), pno=((0, 0), (110, 0), (120, -4), (121, -30), (590, -30), (600, 0), (END, 0)))
def active(x, part):
    """How loud a part is while it plays: the upper range of its 400 ms windows, K-weighted."""
    from kit import kweight
    y = (kweight(x.astype(np.float64))**2).sum(1)/2; n = int(.4*SR); c = np.cumsum(np.r_[0., y]); w = 10*np.log10((c[n::n//2][:len(c[:-n:n//2])]-c[:-n:n//2])/n+1e-12); return np.percentile(w[w > w.max()-25], 80)
def takes_(folder, part, seeds):
    o = []
    for s in seeds:
        p = '%s/%s-%s.wav' % (folder, part, s)
        if os.path.exists(p): x = sf.read(p, dtype='float32', always_2d=True)[0]; x = x[int(LAG[part]*SR):]; x = x[:N+4*SR]; o.append(np.pad(x, ((0, max(0, N+4*SR-len(x))), (0, 0))))
    return o
@functools.lru_cache(6000)
def from_root(name, m, k, dur, hard, rel, att, det):
    """A note made from the recording of another key: the same note, another bow."""
    from kit import TUNE, tone, loud, attack; from orch import section, load
    q = section(name); vs = sorted(q.n[k]); L = q.n[k][vs[min(len(vs)-1, int(hard*len(vs)))]]; x = load(L[(m+k) % len(L)], m-k+TUNE.get(name, {}).get(str(k), 0.)+det/100.); n = int((dur+rel)*SR); x = x[:n].copy(); a = max(1, int(att*SR)); x[:a] *= np.linspace(0, 1, a)[:, None]**.7; st = min(len(x), int(dur*SR)); f = np.ones(len(x)); f[st:] = np.exp(-np.arange(len(x)-st)/(rel*SR)*4.5); t = min(400, len(x)); f[-t:] *= np.linspace(1, 0, t); x = x*f[:, None].astype(np.float32); return (x*db(-20-loud(x, .06 if dur < .5 else .4))).astype(np.float32), (attack(x) if dur < .5 else 0)
SEAT = dict(vln=-.42, vla=.08, vc=.34, cb=.42)
def lush(w, m, f, d, g, tr, hard=.8, rel=.4, att=.05, n=4):
    """A large section: up to n recordings of neighbouring keys play the same note, a few hundredths of a second and a few cents apart, each on its own chair."""
    from orch import section
    K_ = [k for k in sorted(section(w).keys, key=lambda k: abs(k-m)+(.3 if k > m else 0)) if abs(k-m) <= 6][:n] or [min(section(w).keys, key=lambda k: abs(k-m))]; r = R.r; c = SEAT[w.split('.')[0]]
    for i, k in enumerate(K_): R.M.put(tr, from_root(w, m, k, round(d/24, 3), hard, rel, att, (0, 5, -5, 8, -8)[i % 5]), f+(0 if i == 0 else abs(r.normal(0, .22 if d < 6 else .45))), g-3.*math.log2(max(1, len(K_))), float(np.clip(c+(0, .30, -.30, .5, -.5)[i % 5], -.9, .9)), None)
def real(part):
    """The same notes on recorded instruments (VSCO-2-CE, CC0): they give the model's orchestra its bite: bows on strings, tongues on brass."""
    tr = 'real_'+part; L = [n for n in SC.NOTES if n[0] == part]; r = R.r
    for q, m, f, d in L:
        b = 1.5 if f % 12 == 0 else 0.
        if part == 'ost': w = 'vln.spic' if m >= 62 else 'vla.spic' if m >= 55 else 'vc.spic'; lush(w, m, f, 2.4, -8+b, tr, .9, .16, .004, 3)
        elif part == 'brs':
            w = 'tpt' if m >= 69 else 'hn' if m >= 55 else 'tbn' if m >= 41 else 'tba'
            if d < 9: play(w+'.stac', m, f, d+1, -8+b, .95, None, tr, .15)
            else: play(w+'.stac', m, f, 4, -10, .95, None, tr, .15); play(w+'.sus', m, f-.6, d, -9, .9, None, tr, .3, .05)
        elif part == 'str': w = 'vln' if m >= 62 else 'vla' if m >= 55 else 'vc' if m >= 41 else 'cb'; lush(w+'.sus', m, f-(1.5 if d < 14 else 3), d+(2.5 if d < 14 else 5), -9, tr, .9, .55, .08 if d < 14 else .22, 4)
        elif part == 'mag': harp_(f, m, -8, tr) if m < 96 else None; m >= 86 and play('glock', m, f, 8, -13, .7, None, tr, .5)
def harp_(f, m, g, tr): R.M.put(tr, tone('harp', m, .9, .8, .5), f+hum(.05), g, float(np.clip((m-72)/40, -.5, .5)), None)
LAG = dict(tut=.060, pno=.045, str=.045, ost=.055, brs=.062, cho=.075, mag=.045, all=.062, drm=.045)      # the model answers a note about a twentieth of a second late (measured, part by part)
PLAYERS = '/opt/phe/work/ten/small/snd/players'
def play_one(part):
    """The recorded players of one part, dry, as a file (made once, as long as the score stays the same)."""
    keep = R.M, R.r; R.M = Mix(END/24.); R.r = np.random.default_rng(3); real(part); y = R.M.t.get('real_'+part); os.makedirs(PLAYERS, exist_ok=True); sf.write(PLAYERS+'/real_%s.wav' % part, y if y is not None else np.zeros((SR, 2)), SR, subtype='FLOAT'); R.M, R.r = keep; print('players', part, flush=True)
GAIN_ = json.load(open(H+'/look/balance.json')) if os.path.exists(H+'/look/balance.json') else {}                 # found by trying: dB per layer
def layers(folder, seeds=('1',), out=None):
    """Every group with its own share of the hall, riding with the picture, as one layer each: n_ from the model, p_ recorded players, metal (drums, cymbals, bells), film (its noises)."""
    from kit import lp_sweep; R.M = M = Mix(END/24.); R.r = np.random.default_rng(31); n = M.n; t = np.arange(n)/SR*24; dyn = db(np.interp(t, *zip(*DYN))).astype(np.float32)[:, None]; L = {}; h = hall(rt=2.9, bright=.55, pre=.028); room = lambda x: signal.fftconvolve(x, h, axes=0)[:n].astype(np.float32)*db(-3.5); P_ = [(0, 16000), (179.5, 16000), (181.5, 420), (200, 300), (206.5, 380), (208, 16000), (END+99, 16000)]; ride = lambda part, x: x*dyn*(db(np.interp(t, *zip(*DROP[part]))).astype(np.float32)[:, None] if part in DROP else 1.)
    for part, (g, width, send) in PART.items():
        T = takes_(folder, part, seeds) if g > -60 else []
        if not T: continue
        gt = db(np.interp(t, *zip(*gate(part)))).astype(np.float32)[:, None]; y = np.zeros((n, 2), np.float32)
        for i, x in enumerate(T): x = x[:n]*gt; x = x*db(-20-active(x, part)); m = x.mean(1, keepdims=True); s = x-m; q = 0. if len(T) == 1 else width*(-1 if i == 0 else 1); a = (q+1)*np.pi/4; y += (m*np.array([[np.cos(a), np.sin(a)]], np.float32)*1.4142+s*1.6)/math.sqrt(len(T))
        y = lp_sweep(ride(part, filt(y, 'high', dict(ost=180, mag=250, cho=110, pno=45, str=60).get(part, 32), 2)*db(g)), P_); L['n_'+part] = y+room(y*db(send))
    for part, (g, send) in REAL.items():
        pf = PLAYERS+'/real_%s.wav' % part; os.path.exists(pf) or play_one(part); y = np.zeros((n, 2), np.float32); q = sf.read(pf, dtype='float32', always_2d=True)[0][:n]; y[:len(q)] = q; y = lp_sweep(ride(part, y*db(-20-active(y, part)+g)), P_); L['p_'+part] = y+room(y*db(send))
    G_ = dict(drum=0, air=-3, fx=-2, sub=-3, click=-2, crowd=-3, tone=-2)
    for name, fn in (('metal', drums), ('film', noises)): R.M = M = Mix(END/24.); fn(); L[name] = sum([M.t[k]*db(G_.get(k, 0)) for k in M.t if k[:4] != 'hall'], np.zeros((n, 2), np.float32))+M.halls(rt=2.9, bright=.55, pre=.028)*db(-3.5)
    if out: os.makedirs(out, exist_ok=True); [sf.write('%s/%s.wav' % (out, k), v[:N], SR, subtype='FLOAT') for k, v in L.items()]
    print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in L.items()}, flush=True); return L
def finish(L, out, loud=-14., gains=None):
    """All layers together, a little light on top, the peaks rounded instead of squeezed."""
    G = {**GAIN_, **(gains or {})}; y = sum(v[:N]*db(G.get(k, 0.)) for k, v in L.items()); y = shelf(y, 130, G.get('low', 0.), False); y = shelf(y, 2600, G.get('high', 2.5)); y = shelf(y, 7500, G.get('air', 4.)); f = int(.9*SR); y[-f:] *= (np.linspace(1, 0, f)**1.4)[:, None]; import pyloudnorm as pl; m = pl.Meter(SR); y = filt(y, 'high', 28, 2); g = 0.
    for _ in range(6): z = db(-1.6)*np.tanh(y*db(g)/db(-1.6)); g += float(np.clip(loud-m.integrated_loudness(z.astype(np.float64)), -9, 9))
    pk = 20*np.log10(np.abs(signal.resample_poly(z, 4, 1, axis=0)).max()+1e-9); print('finish %.1f LUFS, true peak %.2f dB, rounded %.2f %% of the time' % (m.integrated_loudness(z.astype(np.float64)), pk, 100*np.mean(np.abs(y*db(g)).max(1) > db(-1.6)*.8))); sf.write(out, z.astype(np.float32), SR, subtype='PCM_24'); return z
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'players': [play_one(q) for q in sys.argv[2:]]                                       # after a change of the score: str ost brs mag
    elif w == 'layers': layers(sys.argv[2], sys.argv[4].split(',') if len(sys.argv) > 4 else ('1',), sys.argv[3])
    elif w == 'finish': finish({os.path.basename(p)[:-4]: sf.read(p, dtype='float32')[0] for p in glob.glob(sys.argv[2]+'/*.wav')}, sys.argv[3], gains=dict((a, float(b)) for a, b in (q.split('=') for q in sys.argv[4:])))
