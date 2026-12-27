"""Puts the orchestra together: the parts played by the model (python ten/small/music.py <folder with pno-1.wav ...> <out.wav> [seed]), recorded drums, cymbals and bells on the hits, the noises of the film, one big hall for everybody.
The level of every part rides with the picture; nothing is cut off, everything rings out."""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../..']
from ten.small.gear import *
from ten.small.edit import *
from ten.small import score as SC
import numpy as np, soundfile as sf
N = int(END/24*SR)
def curve(P): t = np.arange(N)/SR*24; return db(np.interp(t, [q[0] for q in P], [q[1] for q in P])).astype(np.float32)[:, None]
def gate(part, pre=2, rel=26, floor=-70.):
    """A part is open while it has notes, and rings for about a second after them."""
    t = np.arange(0, END+1, .5); o = np.zeros(len(t))
    for q, m, f, d in SC.NOTES:
        if q == part: o[(t >= f-pre) & (t <= f+d)] = 1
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
DYN = ((0, -9), (60, -8), (100, -5), (118, -3), (120, 0), (178, 0), (181, -8), (205, -8), (208, 1), (228, 0), (234, -5), (290, -4), (300, -3), (358, 0), (360, 0), (456, .5), (491, 1.5), (563, 1.5), (566, -6), (598, -7), (658, -8), (662, -11), (706, -12), (709, -9), (739, -5), (741, 1), (752, -3), (767, -2), (769, -9), (800, -4), (827, 1), (828, 2), (911, 2.5), (914, 0), (924, -7), (936, -9), (971, 0), (972, 2.5), (1079, 2), (1080, 3), (END, 0))
PART = dict(pno=(0., 1.5, -7), str=(0., .9, -5), ost=(-6., .8, -8), brs=(0., .8, -5), cho=(-4., .9, -3), mag=(-7., .9, -4), all=(-5., .5, -6), drm=(-7., .7, -7))   # dB, width of the two takes, share of the hall
DROP = dict(ost=((0, 0), (180, 0), (182, -4), (206, -4), (208, 0), (END, 0)), pno=((0, 0), (110, 0), (120, -4), (121, -30), (590, -30), (600, 0), (END, 0)))
def active(x, part):
    """How loud a part is while it plays: the upper range of its 400 ms windows, K-weighted."""
    from kit import kweight
    y = (kweight(x.astype(np.float64))**2).sum(1)/2; n = int(.4*SR); c = np.cumsum(np.r_[0., y]); w = 10*np.log10((c[n::n//2][:len(c[:-n:n//2])]-c[:-n:n//2])/n+1e-12); return np.percentile(w[w > w.max()-25], 80)
def takes_(folder, part, seeds):
    o = []
    for s in seeds:
        p = '%s/%s-%s.wav' % (folder, part, s)
        if os.path.exists(p): x = sf.read(p, dtype='float32', always_2d=True)[0]; x = x[LAG:]; x = x[:N+4*SR]; o.append(np.pad(x, ((0, max(0, N+4*SR-len(x))), (0, 0))))
    return o
LAG = int(.047*SR)                                                                       # the model answers a note about a twentieth of a second late
def desk(folder, out, seeds=('1',), parts=None, loud=-13.5, only=None):
    R.M = M = Mix(END/24.); R.r = np.random.default_rng(31); n = M.n; t = np.arange(n)/SR*24; dyn = db(np.interp(t, *zip(*DYN))).astype(np.float32)[:, None]; mus = np.zeros((n, 2), np.float32); wet = np.zeros((n, 2), np.float32)
    for part in (parts or PART):
        g, width, send = PART[part]; T = takes_(folder, part, seeds)
        if not T: print('missing', part); continue
        gt = db(np.interp(t, *zip(*gate(part)))).astype(np.float32)[:, None] if part != 'drm' else 1.; dp = db(np.interp(t, *zip(*DROP[part]))).astype(np.float32)[:, None] if part in DROP else 1.; y = np.zeros((n, 2), np.float32)
        for i, x in enumerate(T):
            x = x[:n]*gt; x = x*db(-20-active(x, part)); m = x.mean(1, keepdims=True); s = x-m; q = 0. if len(T) == 1 else width*(-1 if i == 0 else 1); a = (q+1)*np.pi/4; y += (m*np.array([[np.cos(a), np.sin(a)]], np.float32)*1.4142+s*1.6)/math.sqrt(len(T))
        y = filt(y, 'high', dict(ost=180, mag=250, cho=110, pno=45, str=60).get(part, 32), 2)*dp*db(g); print(part, len(T), 'takes'); mus += y; wet += y*db(send)
    mus = mus*dyn; wet = wet*dyn
    # under water the orchestra goes on, far away
    from kit import lp_sweep
    P_ = [(0, 16000), (179.5, 16000), (181.5, 420), (200, 300), (206.5, 380), (208, 16000), (END+99, 16000)]; mus = lp_sweep(mus, P_); wet = lp_sweep(wet, P_)
    drums(); noises(); G_ = dict(drum=0, air=-3, fx=-2, sub=-3, click=-2, crowd=-3, tone=-2); print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in M.t.items()}, 'music', round(float(20*np.log10(np.abs(mus).max())), 1))
    rest = sum(M.t[k]*db(G_.get(k, 0)) for k in M.t if k[:4] != 'hall'); M.tr('hall0')[:] += wet; x = mus+rest+M.halls(rt=2.9, bright=.55, pre=.028)*db(-3.5)
    y = x[:N].copy(); y = shelf(y, 110, -1., False); y = shelf(y, 3000, 2.); y = comp(y, -10, 1.8, .02, .18, 0.); f = int(.9*SR); y[-f:] *= (np.linspace(1, 0, f)**1.4)[:, None]; y = master(y, END/24., loud, -1.6, 28); sf.write(out, y, SR, subtype='PCM_24'); return y
if __name__ == '__main__': desk(sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '1').split(','), sys.argv[4].split(',') if len(sys.argv) > 4 else None)
