"""The mixing desk of "The next room.": one orchestra in one hall from the first to the last second. Every part twice: as the open music model plays it (breath, body, brass, choir) and as recorded players play it (bows, tongues, hammers); large drums on the hits of the score; the few noises the pictures need, clearly under the music. Nothing is cut off; what is quiet is played quietly.
    python ten/nextroom/desk.py players [parts]                        the recorded players (once, as long as the score stays the same)
    python ten/nextroom/desk.py layers <folder of the model's parts>      every group as one layer, with its share of the hall
    python ten/nextroom/desk.py finish <out.wav> [layer=dB ...]           all layers together"""
import os, sys, math, glob, functools; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten.band import R
from scipy import signal as sg
from ten.nextroom import score as SC
from ten.nextroom.edit import END
from ten.nextroom.ui import STROKES, HERS, PING, SENT
import numpy as np, soundfile as sf
N = int(END/24*SR)
# ---------------------------------------------------------------- the parts
def gate(part, pre=2, rel=30, floor=-70.):
    """A part is open while it has notes, and rings for more than a second after them."""
    t = np.arange(0, END+1, .5); o = np.zeros(len(t))
    for q, m, f, d in SC.NOTES:
        if q == part or part == 'tut': o[(t >= f-pre) & (t <= f+d)] = 1
    g = np.full(len(t), floor); last = -999
    for i, x in enumerate(t):
        if o[i]: last = x; g[i] = 0
        else: g[i] = max(floor, -(x-last)/rel*30)
    return list(zip(t, g))
def active(x):
    """How loud a part is while it plays: the upper range of its 400 ms windows, K-weighted."""
    from kit import kweight
    y = (kweight(x.astype(np.float64))**2).sum(1)/2; n = int(.4*SR); c = np.cumsum(np.r_[0., y]); w = 10*np.log10((c[n::n//2][:len(c[:-n:n//2])]-c[:-n:n//2])/n+1e-12); return np.percentile(w[w > w.max()-25], 80)
LAG = dict(pno=.045, str=.045, ost=.055, brs=.062, cho=.075, mag=.045, tut=.060)               # the model answers a note about a twentieth of a second late
MODEL = dict(pno=(1., 1.2, -7), str=(-8., .9, -5), ost=(-10., .8, -8), brs=(-1., .8, -5), cho=(-3., .9, -3), mag=(-8., .9, -4), tut=(-7., 1., -6))         # dB, width between two takes, share of the hall
REAL = dict(pno=(-7., -7), str=(0., -4), ost=(-5., -6), brs=(-7., -4), mag=(-9., -5))          # the recorded players: the strings mostly from here, brass, choir and piano mostly from the model
RIDE = dict(pno=((0, 3), (30, 3), (54, 0), (290, 0), (300, 5), (364, 4), (372, 0), (456, 0), (474, 5), (640, 5), (694, 2), (708, 5), (776, 4), (780, 0), (840, 1), (END, 2)), str=((0, 0), (298, 0), (316, -4), (344, -2), (372, 0), (470, 0), (500, -5), (640, -5), (656, 0), (700, 0), (712, -5), (768, -3), (780, 0), (END, 0)), ost=((0, -3), (84, 0), (232, 0), (250, -2), (276, 0), (END, -2)))
def takes(folder, part, seeds):
    o = []
    for s in seeds:
        p = '%s/%s-%s.wav' % (folder, part, s)
        if os.path.exists(p): x, r = sf.read(p, dtype='float32', always_2d=True); x = np.repeat(x, 2, 1)[:, :2] if x.shape[1] == 1 else x[:, :2]; x = x[int(LAG.get(part, .05)*r):]; x = x[:N+4*SR]; o.append(np.pad(x, ((0, max(0, N+4*SR-len(x))), (0, 0))))
    return o
@functools.lru_cache(6000)
def from_root(name, m, k, dur, hard, rel, att, det):
    """A note made from the recording of another key: the same note, another bow."""
    from kit import TUNE, loud, attack; from orch import section, load
    q = section(name); vs = sorted(q.n[k]); L = q.n[k][vs[min(len(vs)-1, int(hard*len(vs)))]]; x = load(L[(m+k) % len(L)], m-k+TUNE.get(name, {}).get(str(k), 0.)+det/100.); n = int((dur+rel)*SR); x = x[:n].copy(); a = max(1, int(att*SR)); x[:a] *= np.linspace(0, 1, a)[:, None]**.7; st = min(len(x), int(dur*SR)); f = np.ones(len(x)); f[st:] = np.exp(-np.arange(len(x)-st)/(rel*SR)*4.5); t = min(400, len(x)); f[-t:] *= np.linspace(1, 0, t); x = x*f[:, None].astype(np.float32); return (x*db(-20-loud(x, .06 if dur < .5 else .4))).astype(np.float32), (attack(x) if dur < .5 else 0)
SEAT = dict(vln=-.42, vla=.08, vc=.34, cb=.42)
def lush(w, m, f, d, g, tr, hard=.8, rel=.4, att=.05, n=4):
    """A large section: up to n recordings of neighbouring keys play the same note, a few hundredths of a second and a few cents apart, each on its own chair."""
    from orch import section
    K_ = [k for k in sorted(section(w).keys, key=lambda k: abs(k-m)+(.3 if k > m else 0)) if abs(k-m) <= 6][:n] or [min(section(w).keys, key=lambda k: abs(k-m))]; r = R.r; c = SEAT[w.split('.')[0]]
    for i, k in enumerate(K_): R.M.put(tr, from_root(w, m, k, round(d/24, 3), hard, rel, att, (0, 5, -5, 8, -8)[i % 5]), f+(0 if i == 0 else abs(r.normal(0, .22 if d < 6 else .45))), g-3.*math.log2(max(1, len(K_))), float(np.clip(c+(0, .30, -.30, .5, -.5)[i % 5], -.9, .9)), None)
def real(part):
    """The same notes on recorded instruments (VSCO-2-CE, CC0; the piano: Salamander or VCSL, as in ten/band.py)."""
    tr = 'real_'+part
    for q, m, f, d in [n for n in SC.NOTES if n[0] == part]:
        b = 1.5 if f % 12 == 0 else 0.
        if part == 'pno': mput(tr, piano(m, round(max(d, 14)/24, 3), .5), f, -8+b*.5, float(np.clip((m-62)/50, -.4, .4)), None)
        elif part == 'ost': w = 'vln.spic' if m >= 62 else 'vla.spic' if m >= 55 else 'vc.spic'; lush(w, m, f, 2.4, -8+b, tr, .9, .16, .004, 3)
        elif part == 'brs':
            w = 'tpt' if m >= 69 else 'hn' if m >= 55 else 'tbn' if m >= 41 else 'tba'
            if d < 9: play(w+'.stac', m, f, d+1, -8+b, .95, None, tr, .15)
            else: play(w+'.stac', m, f, 4, -12, .8, None, tr, .15); play(w+'.sus', m, f-.6, d, -9, .85, None, tr, .35, .06)
        elif part == 'str': w = 'vln' if m >= 62 else 'vla' if m >= 55 else 'vc' if m >= 41 else 'cb'; lush(w+'.sus', m, f-(1.5 if d < 14 else 3), d+(2.5 if d < 14 else 5), -9, tr, .8, .65, .08 if d < 14 else .24, 4)
        elif part == 'mag': R.M.put(tr, tone('harp', m, .9, .8, .5), f+rnd(.05), -8, float(np.clip((m-72)/40, -.5, .5)), None) if m < 96 else None; m >= 86 and play('glock', m, f, 8, -14, .7, None, tr, .5)
WORK = '/opt/phe/work/ten/nextroom/snd/'
def play_one(part):
    """The recorded players of one part, dry, as a file."""
    R.M = Mix(END/24.); R.r = np.random.default_rng(3); real(part); y = R.M.t.get('real_'+part); os.makedirs(WORK+'players', exist_ok=True); sf.write(WORK+'players/%s.wav' % part, y if y is not None else np.zeros((SR, 2)), SR, subtype='FLOAT'); print('players', part, flush=True)
# ---------------------------------------------------------------- recorded drums and metal
VP1 = '/opt/phe/samples/vsco/VSCO 1 Percussion/drums/bass/'
def big(f, g=0., huge=0):
    """The large drums of the hall: three different ones, never exactly together."""
    r = R.r; put('drum', (P('BDrumNewhit_v7_rr%d_Sum' % (1+int(r.integers(2))), semis=float(r.uniform(-.5, .5)), cut=.8, fade=.4), f, -2+g, -.10, -6), (hit(VP1+'bdrum_fff_%d.wav' % (1+int(r.integers(2))), semis=-1, cut=1., fade=.6), f+.15, -4+g, .25, -6), (S('drum_tom_lo_hard', semis=-6, cut=.5, fade=.25), f+.1, -8+g, -.35, -7))
    if huge: put('drum', (P('BDrumNewhit_v7_rr2_Sum', semis=-5, cut=1.6, fade=1.), f, -2+g, .1, -5))
TIMN = dict(D='D3', F='F3', G='G3', A='A2', Bb='Bb2', C='C3', B='B2')
def timpa(f, n, g=-4.): put('drum', (pitched(VP+'Timpani/Timpani2_Hit_v4_rr1_Sum.wav', 180.5, TIMN[n], cut=1.2, fade=.8), f, -4+g, -.15, -6))
def rise(a, b, g=-8.):
    """A drum roll that grows until frame b and then belongs to the next beat."""
    n = int((b-a)/24*SR); x, sr = rd(VP1+'bdrum_roll_long1.wav'); x = np.concatenate([x]*(1+n//max(1, len(x))))[:n]; e = np.linspace(0, 1, n)**2.2; x = (x*e[:, None]).astype(np.float32); k = min(len(x), int(.05*SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]; R.M.put('drum', ((x*db(-20-loud_(x))).astype(np.float32), 0), a, g, 0, -6)
def loud_(x): from kit import loud; return loud(x, .3)
def cym(f, g=-6., lead=1.4): mput('air', swell(VC+'Suspended Cymbal 1/susCymb1_cresc_2s.wav', lead, .12), f, g-3, 0, -8); crash(f, g+1)
def drums():
    [big(f, -3+g, b) for f, g, b in SC.HIT]; [cym(f, g) for f, g in ((84, -11), (168, -9), (290, -4), (372, -4), (420, -8), (456, -5), (780, -15))]; [rise(a, b, g) for a, b, g in ((70, 84, -16), (150, 168, -13), (264, 290, -9), (356, 372, -10), (444, 456, -11), (678, 694, -19))]
    [timpa(f, n, g) for f, n, g in ((84, 'D', -5), (108, 'Bb', -6), (132, 'C', -6), (156, 'F', -6), (168, 'F', -4), (180, 'Bb', -4), (192, 'D', -4), (204, 'C', -4), (216, 'A', -4), (290, 'D', -1), (372, 'D', -2), (396, 'A', -4), (408, 'B', -4), (420, 'G', -3), (444, 'A', -3), (456, 'D', -1), (694, 'D', -14), (780, 'D', -11))]
# ---------------------------------------------------------------- the noises, under the music
CR = lambda: [K('chop', semis=14+s, cut=.02, fade=.015, hp=2600) for s in (0, 3, 7, 12)]
def fx(h, f, g, pan=0., send=-9): R.M.put('fx', h, f, g, pan, send)
def crackle(a, d, n, g, shape=1.6, climb=1.): riffle([(a+d*x**shape, rnd(.9), 50.+120*float(R.r.random())) for x in R.r.random(n)], g, climb, 50., 'fx', -7, CR())
def far(f, g=-14., pan=0.): fx(P('BDrumNewhit_v5_rr1_Sum', semis=-6, cut=.8, fade=.6, lp=380), f, g, pan, -3); crackle(f+2, 9, 36, g-10)
def flap(f, g=-8., st=0., pan=0., cut=.16): fx(K('cloth%d' % (1+int(R.r.integers(4))), semis=st, cut=cut, fade=cut*.5), f, g, pan, -10)
def bed(a, b, lo, hi, g, shape=((0, 0), (.1, 1), (.9, 1), (1, 0)), wob=0.):
    """Air, water, gas: noise in a band, with a shape."""
    n = int((b-a)/24*SR); x = sg.sosfilt(sg.butter(2, (lo, hi), 'band', fs=SR, output='sos'), R.r.normal(0, 1, (n, 2)), axis=0); u = np.linspace(0, 1, n); s = u*(b-a)/24; e = np.interp(u, *zip(*shape))*(1+wob*(np.sin(s*2*np.pi*2.3)+.6*np.sin(s*2*np.pi*7.1))); x = (x*e[:, None]).astype(np.float32); R.M.put('fx', ((x*db(-20-loud_(x))).astype(np.float32), 0), a, g, 0, -16)
def drop(f, hz, g, pan=0.):
    """A bubble."""
    n = int(.09*SR); t = np.arange(n)/SR; x = np.sin(2*np.pi*(hz*t+hz*3.2*t*t))*np.exp(-t*38)*np.minimum(t*400, 1); fx((np.stack([x, x], 1).astype(np.float32)*.3, 0), f, g, pan, -6)
def tap(f, g, st=0., low=0.): fx(K('ui/click%d' % (1+int(R.r.integers(5))), semis=st+rnd(.8), cut=.06), f, g, .05, -10); fx(K('chipLay%d' % (1+int(R.r.integers(3))), semis=st+3+rnd(.8), cut=.04, hp=400), f, g-5, .05, -11); low and fx(V('Cajon/Cajon_hit3_mp_rr1', semis=7, cut=.05), f, g-10, 0, -12)
def press(f, g): fx(K('ui/switch7', cut=.08), f, g, 0, -10); fx(K('metalClick', semis=7, cut=.06), f, g-10, .1, -10); swoosh(f+7, 9, .22, g-8, .1, .12)
def noises():
    [tap(f, -4, -1, 1) for f, c in STROKES]; far(24, -14, -.5); far(28, -18, -.3); press(30, -4)
    [flap(33.5+20*u**1.15, -19+9*u, -4+9*u, .7*(-1)**i*(1-u), .20-.09*u) for i, u in enumerate(np.linspace(0, 1, 15))]; swoosh(53.4, 0, .8, -9, 0, .3); bed(33, 58, 60, 500, -15, ((0, 0), (.8, 1), (1, 0)))
    riffle([(56+28*x**.8, rnd(.9), 60+200*float(R.r.random())) for x in R.r.random(160)], -27, 7., 90., 'fx', -12); swoosh(73, -5, .35, -14, 0, .5); [by(100+2.55*i-1, -24, 3+i % 6, .75*(-1)**i) for i in range(25)]; bed(84, 168, 200, 2600, -27, ((0, .3), (.8, 1), (1, .4)))
    for i in range(1, 5): whoosh(168+12*i-1, .18, -15, 3+i, .3*(-1)**i, tail=.08)
    [fx(tone('glock', midi('D7'), .10, .5, .1), 182+4.5*j, -26, .3, -8) for j in range(2)]; [fx(P('Triangle6-HitFM_v2_rr1_Sum', semis=2+3*j, cut=.10), 194+1.7*j, -21, .3*(-1)**j, -9) for j in range(4)]; [fx(K('metalLatch', semis=-9, cut=.10), 218+q, -17, .3*(-1)**j, -9) for j, q in enumerate((0, 2.2, 6, 8.2))]
    bed(227, 247, 300, 7000, -13, ((0, .3), (.08, 1), (.35, .35), (1, 0))); bed(228, 280, 40, 200, -15, ((0, 0), (.15, 1), (.7, .8), (1, 0))); [drop(228+40*float(u), 300+700*float(R.r.random()), -24+8*float(R.r.random()), rnd(.7)) for u in R.r.random(46)**1.6]
    swoosh(289.6, 6, .55, -10, 0, .05); bed(270, 291, 900, 6000, -21, ((0, 0), (.95, 1), (1, 0))); fx(P('BDrumNewhit_v7_rr1_Sum', semis=-9, cut=2.4, fade=1.8), 290, 0, 0, -4); bed(290, 340, 60, 900, -14, ((0, 1), (.15, .4), (1, 0))); crackle(291, 60, 460, -20, 2.0, -3.)
    [far(f, -13, rnd(.7)) for f in (384, 390, 396, 408, 414, 420, 432, 438, 442)]; [crackle(f, 16, 60, -24) for f in (384, 396, 408, 420, 432)]; [whoosh(f, .3, -15, 3, p, tail=.2) for f, p in ((378, -.4), (402, .4), (428, -.4))]
    bed(462, 712, 700, 6500, -33, ((0, 0), (.10, .5), (.2, 1), (.9, 1), (1, .25)), .07); bed(700, 776, 300, 1500, -39, ((0, .6), (1, .8)), .07); bed(766, 912, 700, 6500, -33, ((0, .2), (.08, 1), (.85, 1), (1, 0)), .07); fx(K('cloth2', semis=-8, cut=.3, fade=.2, lp=1500), 475, -15)
    for f0 in (PING, PING+10): [(fx(K('chipsStack2', semis=-12+(i % 2), cut=.03, fade=.02, lp=2600), f0+.45*i, -15, .1), fx(V('Guiro/Guiro_Fast_rr1_Mid', semis=-14, off=.05*(i % 4), cut=.03, fade=.02, lp=900), f0+.45*i, -13, .1)) for i in range(15)]
    [tap(f, -9, -5, 1) for f, c in HERS]; press(SENT, -8); fx(K('metalPot3', semis=2, cut=.25, fade=.15), 562, -27, -.5, -6)
    bed(652, 700, 250, 3000, -24, ((0, 0), (.7, 1), (1, 0))); [fx(K('ui/switch%d' % (4+i % 4), semis=6-.45*i, cut=.05), f, -15, 0, -9) for i, f in enumerate(np.arange(681, 694, 1.))]
    for i, f in enumerate(range(708, 768, 12)): fx(K('footstep0%d' % (i % 5), semis=-2, cut=.2), f, -10, .12*(-1)**i, -9); fx(K('cloth%d' % (1+i % 4), semis=3, cut=.12, fade=.06), f+3, -21, .12*(-1)**i, -10)
    far(720, -27, -.6); far(748, -27, -.6); fx(K('metalLatch', semis=-3, cut=.25), 770, -8, 0, -7); fx(K('doorOpen_1', semis=-2, cut=.9, fade=.4), 772, -9, 0, -7); fx(K('creak2', semis=2, cut=.7, fade=.3), 776, -18, .1, -7); [fx(K('ui/click3', semis=-6, cut=.05), f, -16, p, -10) for f, p in ((840, .2), (852, -.2))]; press(888, -7)
# ---------------------------------------------------------------- the desk
SEA = ((0, 16000), (225.5, 16000), (229, 900), (246, 1100), (264, 3200), (280, 16000), (END+99, 16000))
def curve(P, n): t = np.arange(n)/SR*24; return db(np.interp(t, [q[0] for q in P], [q[1] for q in P])).astype(np.float32)[:, None]
CUT = dict(ost=180, mag=250, cho=110, pno=40, str=50)
def layers(folder, seeds=('1', '2')):
    """n_ the model's players, p_ recorded players, metal (drums, timpani, cymbals), film (its noises). The balance may depend on nothing but the picture: DYN and RIDE."""
    from kit import lp_sweep; M = Mix(END/24.); n = M.n; dyn = curve(SC.DYN, n); L = {}; h = hall(rt=2.9, bright=.55, pre=.028); room = lambda x: sg.fftconvolve(x, h, axes=0)[:n].astype(np.float32)*db(-3.5); ride = lambda part, x: lp_sweep(filt(x, 'high', CUT.get(part, 32), 2)*dyn*(curve(RIDE[part], n) if part in RIDE else 1.), SEA)
    for part, (g, width, send) in MODEL.items():
        T = takes(folder, part, seeds)
        if not T: print('missing:', part); continue
        gt = curve(gate(part), n); y = np.zeros((n, 2), np.float32)
        for i, x in enumerate(T): x = x[:n]*gt; x = x*db(-20-active(x)); m = x.mean(1, keepdims=True); d = x-m; q = 0. if len(T) == 1 else width*(-1 if i == 0 else 1); a = (q+1)*np.pi/4; y += (m*np.array([[np.cos(a), np.sin(a)]], np.float32)*1.4142+d*1.6)/math.sqrt(len(T))
        y = ride(part, y)*db(g); L['n_'+part] = y+room(y*db(send))
    for part, (g, send) in REAL.items():
        p = WORK+'players/%s.wav' % part; os.path.exists(p) or play_one(part); y = np.zeros((n, 2), np.float32); q = sf.read(p, dtype='float32', always_2d=True)[0][:n]; y[:len(q)] = q; y = ride(part, y*db(-20-active(y))); y = y*db(g); L['p_'+part] = y+room(y*db(send))
    G_ = dict(drum=-1, air=-4, fx=0)
    for name, fn in (('metal', drums), ('film', noises)): R.M = M = Mix(END/24.); R.r = np.random.default_rng(31); fn(); L[name] = sum([M.t[k]*db(G_.get(k, 0)) for k in M.t if k[:4] != 'hall'], np.zeros((n, 2), np.float32))+M.halls(rt=2.9, bright=.55, pre=.028)*db(-3.5)
    os.makedirs(WORK+'layers', exist_ok=True); [sf.write(WORK+'layers/%s.wav' % k, v[:N], SR, subtype='FLOAT') for k, v in L.items()]; print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in L.items()}, flush=True)
def finish(out, G, loud=-14.):
    """All layers together, the peaks rounded instead of squeezed."""
    import pyloudnorm as pl; y = sum(sf.read(p, dtype='float32')[0]*db(G.get(os.path.basename(p)[:-4], 0.)) for p in sorted(glob.glob(WORK+'layers/*.wav')) if G.get(os.path.basename(p)[:-4], 0.) > -60); y = shelf(y, 130, G.get('low', -1.5), False); y = shelf(y, 2600, G.get('high', 2.)); y = shelf(y, 7500, G.get('air', 3.)); f = int(1.1*SR); y[-f:] *= (np.linspace(1, 0, f)**1.4)[:, None]; m = pl.Meter(SR); y = filt(y, 'high', 28, 2); g = 0.
    for _ in range(6): z = db(-1.6)*np.tanh(y*db(g)/db(-1.6)); g += float(np.clip(loud-m.integrated_loudness(z.astype(np.float64)), -9, 9))
    pk = 20*np.log10(np.abs(sg.resample_poly(z, 4, 1, axis=0)).max()+1e-9); print('finish %.1f LUFS, true peak %.2f dB, rounded %.2f %% of the time' % (m.integrated_loudness(z.astype(np.float64)), pk, 100*np.mean(np.abs(y*db(g)).max(1) > db(-1.6)*.8))); sf.write(out, z.astype(np.float32), SR, subtype='PCM_24'); return z
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'players': [play_one(q) for q in (sys.argv[2:] or REAL)]
    elif w == 'layers': layers(sys.argv[2])
    elif w == 'finish': finish(sys.argv[2], dict((a, float(b)) for a, b in (q.split('=') for q in sys.argv[3:])))
