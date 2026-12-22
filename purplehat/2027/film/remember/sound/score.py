"""The soundtrack of "Remember this chair.": 26 s at 120 bpm, 3 frames to a sixteenth, beat one on frame 6.
Every thing in the film plays its own noise, and together they play one figure, X . X X X . X . : four strokes and a dot, like the letters of the mark.
The three dots are three notes, A D F#. In the tihai the third one is missing. The chair's clack has that F# in it, the first time we hear it and the last.
python score.py [out.wav]"""
from kit import *
r = np.random.default_rng(7); M = Mix(); E = json.load(open(H+'/events.json')); f_ = lambda n: 6+3*n
def hum(a=.12): return float(r.normal(0, a))                                                    # nobody plays exactly on the grid (frames)
K = lambda n, **k: hit(KN+n+'.ogg', **k)
V = lambda n, **k: hit(VC+n+'.wav', **k)
P = lambda n, **k: hit(VP+n+'.wav', **k)
T = lambda n, st=.83, **k: hit(PI+'tabla_'+n+'.flac', st, **k)                                  # the tabla is tuned a hair over C#; .83 of a semitone brings it to D
S = lambda n, **k: hit(PI+n+'.flac', **k)
def pick(L): return L[int(r.integers(len(L)))]
BD2 = VM+'Struck Membranophones/Bass Drum 2/'; CYM, CYM2 = VC+'Suspended Cymbal 1/susCymb1_cresc_1.5s.wav', VC+'Suspended Cymbal 1/susCymb1_cresc_2s.wav'
PAN = dict(vln=-.35, vla=.12, vc=.30, cb=.12, hn=-.25, tpt=.18, tbn=.30, tba=.10, harp=-.4)
def play(name, note, f, dur, g, hard=.8, send=-9, tr='str', rel=.25, att=.004, pan=None): M.put(tr, tone(name, midi(note) if isinstance(note, str) else note, round(dur/24, 4), hard, rel, att), f+(hum(.10) if dur < 8 else 0), g, PAN[name.split('.')[0]] if name.split('.')[0] in PAN and pan is None else (pan or 0.), send)
# ------------------------------------------------------------------ the chair: wood, steel, floor, and a frame that rings on F#
def clack(f, g=0., send=-7., ring=0.):
    for h, d, a, p in ((K('metalLatch', semis=-2), -.9, -15, .1), (K('chop'), 0, -1, 0), (V('Slapstick/slapstick_rr1', cut=.12), 0, -4, 0), (V('Cajon/Cajon_hit1_fff_rr1', cut=.16), 0, -1.5, 0), (K('bookPlace3'), .12, -5, 0), (K('metalLatch', semis=-5), .15, -9, -.1), (pitched(KN+'metalPot1.ogg', 799.7, 'F#5', cut=.42), 0, -7+ring, .05), (V('Anvil/Anvil_Hit1_v1_rr1_Mid', cut=.10, hp=900), 0, -16, .1), (P('BDrumNewhit_v4_rr1_Sum', cut=.25), 0, -5, 0)): M.put('chair', h, f+d, a+g, p, send)
    M.put('chair', K('footstep03', semis=3), f+3.0, -15+g, .15, send); M.put('chair', K('metalLatch', semis=-7), f+3.1, -23+g, -.15, send); M.put('chair', K('footstep01', semis=4), f+8.9, -25+g, -.1, send)
clack(6)
M.put('chair', K('creak3', semis=5), 1.6, -20, 0, -14); M.put('chair', K('cloth4', semis=3), 4.6, -13, 0, -12)                    # the seat swings down
for h, d, a in ((K('creak3', semis=9), 41.6, -17), (K('metalLatch', semis=-1), 44.4, -5), (K('chop', semis=-4), 44.6, -5), (V('Slapstick/slapstick_quiet_rr1'), 44.6, -7), (K('doorClose_4', semis=5, cut=.2), 44.7, -8)): M.put('chair', h, d, a, .05, -10)   # it snaps shut
M.put('air', swell(PI+'ambi_swoosh.flac', .22, .08, 8), 48.6, -5, 0, -14); M.put('air', K('cloth1', semis=-4), 49.3, -5, 0, -12); M.put('chair', V('Cajon/Cajon_hit2_f_rr1', cut=.2), 49.6, -6, 0, -10)
# ------------------------------------------------------------------ the figure: drums and claps
def drum(n, g=0., low=True):
    M.put('drum', V('Cajon/Cajon_hit1_f_rr%d' % (1+n % 2), cut=.2), f_(n)+hum(), -4+g, 0, -16)
    if low: M.put('drum', P('BDrumNewhit_v%d_rr%d_Sum' % (4+n % 2, 1+n % 2), cut=.30), f_(n), -5+g, 0, -18)
def tap(n, g=0.): M.put('drum', V('Cajon/Cajon_hit3_mp_rr%d' % (1+n % 2), cut=.12), f_(n)+hum(), -9+g, .15, -14)
def clap(n, g=0.):
    M.put('drum', V('Claps/Clap_rr%d' % (1+n % 6)), f_(n)+hum(.08), -7+g, -.05, -10); M.put('drum', V('Slapstick/slapstick_quiet_rr%d' % (1+n % 2)), f_(n), -11+g, .1, -10)
def cell(n0, g=0., claps=True, low=True, upto=8):
    """X . X X X . X . with the clap on the third X."""
    for o, a in ((0, 0), (3, -2), (6, -.5)):
        if o < upto: drum(n0+o, a+g, low)
    for o in (2, 5, 7):
        if o < upto: tap(n0+o, g-(4 if o != 2 else 0))
    if claps and 4 < upto: clap(n0+4, g)
def riff(n0, N, g=0., who=('cb.pizz', 'vc.pizz'), acc=2., dur=2.6):
    """The same figure as a bass line. N: five notes (None leaves a hole)."""
    for o, m, a in zip((0, 2, 3, 4, 6), N, (0, -2, -1, 0, acc)):
        if m is None: continue
        for w in who: up = 12 if w.split('.')[0] in ('vc', 'vla') else 0; play(w, midi(m)+up, f_(n0+o), dur if o != 6 else dur*1.5, g+a-(0 if up == 0 else 2), .85, -14)
D1, D2, D3 = ('D2', 'D2', 'F2', 'G2', 'A2'), ('D2', 'D2', 'C2', 'A1', 'C2'), ('Bb1', 'Bb1', 'C2', 'C2', 'D2')
def hats(n0, n1, src, g, pan=.25, every=1):
    for n in range(n0, n1, every): M.put('hat', pick(src)(), f_(n)+hum(.10), g+(0 if n % 4 == 2 else -3 if n % 2 == 0 else -6)+float(r.normal(0, .8)), pan*(-1)**n, -20)
CARDS = [lambda k=k: K('cardPlace%d' % k, cut=.05, hp=500) for k in (2, 3, 4)]+[lambda: K('chipLay1', semis=-5, cut=.05)]
SHAKE = [lambda k=k: V('Shaker, Small/'+k, cut=.09) for k in [os.path.basename(p)[:-4] for p in sorted(glob.glob(VC+'Shaker, Small/*.wav'))[:4]]]
# ------------------------------------------------------------------ badges, 54-90
TICK = [K('chipsStack2', semis=-6, cut=.03, fade=.02), K('chipLay1', semis=-4, cut=.03, fade=.02), K('chipsStack5', semis=-7, cut=.03, fade=.02), K('chipLay1', semis=-8, cut=.04, fade=.02), K('cardPlace2', semis=2, cut=.03, fade=.02), K('chipsCollide2', semis=-6, cut=.03, fade=.02), V('Slapstick/slapstick_quiet_rr1', cut=.03, fade=.02)]
def riffle(ev, g, tr='cards', climb=4., ref=60., send=-15):
    a, b = ev[0][0], ev[-1][0]; T_ = {}
    for i, (f, pan, d) in enumerate(ev):
        x, k = TICK[int(r.integers(len(TICK)))]; st = int(round(climb*(f-a)/(b-a)*2)); key = (id(x), st)
        if key not in T_: T_[key] = (soxr.resample(x, SR*2**(st/24), SR), int(k/2**(st/24)))
        M.put(tr, T_[key], f, g-8*np.log10(max(d, 20)/ref)+float(r.normal(0, 1.5)), .8*pan, send)
riffle(E['s02'], -14)
cell(16, -2, low=False); riff(16, D1, -2, who=('cb.pizz', 'vc.pizz')); drum(24, 0); riff(24, ('D2', None, None, None, None), 0)
for f, g in ((83.2, -14), (84.6, -18)): M.put('cards', K('cardPlace3', semis=5, cut=.05), f, g, .1, -14)                  # the last one wobbles
def slap(f, g=0.):
    for h, a in ((K('cardPlace1', semis=-3, cut=.15), -3), (K('bookPlace1'), -4), (V('Slapstick/slapstick_rr2', cut=.10), -7), (V('Cajon/Cajon_hit2_f_rr2', cut=.2), -4)): M.put('chair', h, f, a+g, 0, -9)
M.put('air', K('cloth2', semis=2), 88.6, -13); slap(90, 1); clap(28)
# ------------------------------------------------------------------ carpet, 90-126
M.put('roll', hit(BD2+'bassdrum_rub2.wav', 5, cut=1.05, fade=.12), 92, -6, -.1, -12); M.put('roll', hit(BD2+'bassdrum_rub12.wav', 9, cut=.9, fade=.12), 95, -8, .15, -12)
for i, n in enumerate(range(29, 36)): M.put('roll', K(('cloth1', 'cloth3', 'cloth2', 'dropLeather')[i % 4], semis=-1+.8*i, cut=.14), f_(n), -13+1.1*i, .2*(-1)**i, -13)
drum(30, -1); tap(29, -2); tap(31, 0); cell(32, 0); riff(32, D1, 0, acc=0); hats(32, 40, CARDS, -13)
for h, a in ((K('cloth1', semis=-2, cut=.3), -1), (K('bookPlace2', semis=-3), -2), (P('BDrumNewhit_v6_rr1_Sum', cut=.4), 0), (K('cardShove4', semis=-3, cut=.1), -8)): M.put('chair', h, 114, a, 0, -7)   # the end slaps down
for f, st, a in ((116.8, 3, -8), (119.4, 0, -6), (122.4, -3, -5), (125.2, -7, -3)): M.put('chair', P('LogDrumLo_MedM_v2_rr1_Sum', semis=st, cut=.2), f, a, 0, -10)                            # the tube, hollow, coming for us
# ------------------------------------------------------------------ cables, 126-162
for f, n, st, g, p in ((128, 'dieShuffle1', -3, -9, -.3), (137, 'dieShuffle3', -5, -8, .3), (146, 'dieShuffle2', -2, -9, -.2), (131, 'chipsHandle6', -5, -11, .2), (141, 'chipsHandle4', -6, -11, -.3), (150, 'chipsHandle2', -4, -10, .1)): M.put('rattle', K(n, semis=st, cut=.9, fade=.15), f, g, p, -15)
for f, p, st in ((141.2, .15, 2), (147.6, -.6, 4), (153.2, .6, 6)): M.put('rattle', K('clothBelt2', semis=st, cut=.22, fade=.1), f, -7, p, -14); M.put('air', S('perc_swoosh', semis=st+3), f, -13, p, -16)   # three cables shoot past right under the lens
cell(40, 0); riff(40, D2, 0); cell(48, .5); riff(48, D1, .5, acc=0)
def tabla(n0, B, g=-7.):
    for o, b, a in B: M.put('tabla', T(b, cut=.30, fade=.12), f_(n0+o)+hum(.08), g+a, -.2 if b.startswith(('ghe', 'ke')) else .2, -12)
TB = ((0, 'ghe4', 0), (0, 'na', -1), (2, 'te1', -2), (3, 'ghe8', -1), (3, 'na_s', -3), (4, 'na', 0), (5, 'te2', -4), (6, 'ghe2', 0), (6, 'tas1', -1), (7, 'te1', -3))
tabla(40, TB); tabla(48, TB[:-1])
def ost(n0, n1, N, g, who='vla.spic', acc=2.):
    for n in range(n0, n1): play(who, N[(n-n0) % len(N)], f_(n), 1.6, g+(0 if (n-n0) % 8 in (0, 3, 6) else -acc), .6, -11)
O1 = ('D4', 'A3', 'D4', 'F4', 'D4', 'A3', 'C4', 'A3'); ost(32, 40, O1, -13); ost(40, 48, O1, -12); ost(48, 53, O1, -11); ost(40, 48, ('A4', 'F4', 'A4', 'D5', 'A4', 'F4', 'G4', 'E4'), -14, 'vln.spic'); ost(48, 53, ('A4', 'F4', 'A4', 'D5', 'A4', 'F4', 'G4', 'E4'), -13, 'vln.spic')
M.put('air', swell(PI+'ambi_swoosh.flac', .42, .16, 5), 160, -4, .4, -12)     # the camera whips round
# ------------------------------------------------------------------ belts, 162-198: eight clicks up a scale, a breath, and they all let go
clap(52, 1); drum(52, 1)
for i, m in enumerate(('D4', 'E4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5')):
    n = 53+i; g = -3+.45*i; p = -.5+.14*i; M.put('click', K('metalLatch', semis=-3+.6*i), f_(n), g, p, -11); M.put('click', K('clothBelt', semis=2+i, cut=.05, fade=.05), f_(n)-1.3, g-13, p, -14); play('marimba', midi(m), f_(n), 3, g-3, .8, -10, 'tone', .3, pan=p); play('vla.pizz' if False else 'vc.pizz', midi(m)-12, f_(n), 2, g-6, .8, -12)
    if i % 2 == 1: tap(n, -2)
drum(60, 0); play('cb.trem', 'D2', 164, 21, -13, .5, -12, rel=.1); play('vc.trem', 'A2', 164, 21, -15, .5, -12, rel=.1)
for h, f, g, p in ((V('Guiro/Guiro_Fast_rr1_Mid', semis=5, cut=.10), 192, -5, 0), (K('clothBelt2', semis=5, cut=.16, fade=.08), 192, -5, -.4), (K('knifeSlice2', semis=-2, cut=.12), 192.2, -9, .4), (S('perc_swoosh', semis=3), 193, -8, 0)): M.put('click', h, f, g, p, -10)
clap(62, 0); drum(62, 0)
for i, d in enumerate((.4, .1, .6, 0, .3, .8, .2, .5)): M.put('click', K('metalLatch', semis=-4+i*.7), 194.6+d*2.2, -9, -.7+.2*i, -11)
# ------------------------------------------------------------------ the arrow, 198-234: the band does what it is told
cell(64, 1.5); riff(64, D1, 1.5, acc=0); drum(72, 1.5); tap(73, 0); ost(64, 72, O1, -9); hats(64, 73, SHAKE, -10); tabla(64, TB, -6)
def stab(f, N, g, d=3.2):
    for w, m in N: play(w, m, f, d, g-(2 if w.startswith('hn') else 0), .9, -8, 'brass', .18)
UPc, RTc, LTc = (('tpt.stac', 'D5'), ('tpt.stac', 'A4'), ('hn.stac', 'F4'), ('tbn.stac', 'D4'), ('tbn.stac', 'A3')), (('tpt.stac', 'D5'), ('tpt.stac', 'Bb4'), ('hn.stac', 'F4'), ('tbn.stac', 'D4'), ('tbn.stac', 'Bb3')), (('tpt.stac', 'C#5'), ('tpt.stac', 'A4'), ('hn.stac', 'E4'), ('tbn.stac', 'C#4'), ('tbn.stac', 'A3'))
stab(204, UPc, -8); stab(210, RTc, -7); stab(216, LTc, -6); stab(228, (('tbn.stac', 'D3'), ('tbn.stac', 'A2'), ('tba.stac', 'D2'), ('hn.stac', 'D3')), -5, 5)
for f, p in ((201.6, 0), (208.6, .5), (214.8, -.5)): M.put('air', S('perc_swash', semis=4), f, -13, p, -13)
for f, a, p in ((204.6, -9, 0), (210, -7, .3), (216, -7, -.3), (227.8, -4, 0)): M.put('click', V('Brake Drum/BrakeDrum1_Hammer_v2_rr1_Mid', cut=.14, semis=2), f, a, p, -10)
for d in range(30, 451, 30): t = 1-(1-d/450)**(1/2.3); M.put('click', V('Ratchet/Ratchet1_Crank_rr1_Mid', cut=.03) if d % 60 else K('metalLatch', semis=4, cut=.03), 218.8+8.8*min(t, 1), -12+3*t, .4*math.sin(d/40) if False else .3*(-1)**(d//30), -14)
drum(74, 2); M.put('air', swell(PI+'ambi_swoosh.flac', .26, .08, 6), 233.2, -5, 0, -12); M.put('air', hit(VC+'Flexatone/flexatone_fast.wav', -3, cut=.4), 229, -24, 0, -10)
# ------------------------------------------------------------------ cups, 234-264: seven of them, in tune
CUP = ('A5', 'D6', 'F6', 'G6', 'C6', 'A6', 'D7'); st = np.random.default_rng(6).integers(0, 3, 7)
def cup(i, f, g):
    p = (-.5, .5, -.25, .3, 0, -.6, .6)[i]; M.put('cups', tone('glock', midi(CUP[i]), .10, .8, .06), f, g-4, p, -13); M.put('cups', P('Triangle6-HitFM_v2_rr%d_Sum' % (1+i % 2), semis=-3+i, cut=.07), f, g-3, p, -14); M.put('cups', K('chipLay1', semis=-6+i, cut=.04), f, g-5, p, -14)
for i in range(7): cup(i, 234+.25*i, -7); 
M.put('cups', K('bookPlace1', semis=4), 234, -8, 0, -10)
for f in range(236, 264):
    for i in range(7):
        if (f+st[i]) % 3 == 2 and r.random() < .35+.6*(f-236)/28: cup(i, f+hum(.2), -22+11*(f-236)/28+(3 if f % 6 == 0 else 0)+float(r.normal(0, 1.5)))
for w, N, g in (('vln.trem', ('D5', 'A5'), -17), ('vla.trem', ('F4', 'A4'), -18)):
    for m in N: play(w, m, 236, 33.6, g, .5, -8, rel=.03, att=.9)
for m, w in (('A1', 'cb.sus'), ('A2', 'vc.sus'), ('A1', 'cb.trem')): play(w, m, 257, 12.8, -8, .9, -10, rel=.03, att=.25)
M.put('drum', P('BDrumNewhit_v7_rr1_Sum', cut=.5), 258, 0, 0, -8); M.put('drum', swell(BD2+'bassdrum_cresc_short.wav', .9), 269.6, -3, 0, -12)
for n in (76, 78, 79, 80, 82): tap(n, -3 if n > 76 else 0)
for i, n in enumerate(range(84, 88)): M.put('drum', P('Snare2-HitSN_v3_rr%d_Sum' % (1+i % 2), cut=.12), f_(n), -10+2*i, 0, -12); drum(n, -5+1.5*i, i % 2 == 0)
M.put('air', swell(CYM, 1.2), 269.6, -6, 0, -14)
# ------------------------------------------------------------------ khat, 270: the light goes and takes the band with it
M.choke(269.6, 270.2, [(0, 0), (269.8, 0), (271, -8), (274, -34), (278, -60)])
for h, g in ((K('ui/switch4', semis=-3), -2), (K('metalLatch', semis=-5), 0), (K('chop', semis=2, cut=.06), -2), (V('Slapstick/slapstick_rr3', cut=.05), -7), (V('Cajon/Cajon_hit2_f_rr1', cut=.10), -5)): M.put('khat', h, 270, g+3, 0, -8)
M.put('khat', K('ui/switch28'), 268.7, -14, 0, -14)
# ------------------------------------------------------------------ skin, 284-342
GL = VI+'Friction Idiophones/Wine Glasses/Sustains/Slow/'
def glass(k, hz, note, f, dur, g, pan): x, _ = pitched(GL+k, hz, note, cut=dur/24, fade=.9, win=.4); e = np.minimum(1, np.arange(len(x))/(SR*.9))**1.5; M.put('glass', (x*e[:, None].astype(np.float32), 0), f, g, pan, -4)
glass('glass4_D5_Slow_2_Main.wav', 1177.9, 'D6', 282, 44, -15, -.3); glass('glass3_A#4_Slow_1_Main.wav', 962.8, 'A5', 288, 40, -13, .3); glass('glass2_F#4_Slow_1_Main.wav', 735., 'F5', 294, 40, -13, 0); glass('glass2_F#4_Slow_1_Main.wav', 735., 'G5', 316, 14, -12, -.1)
def pad(f, dur, N, g, att, rel=.35):
    for w, m in N: play(w, m, f, dur, g, .55, -5, rel=rel, att=att)
pad(289, 29, (('cb.sus', 'Bb1'), ('vc.sus', 'F2'), ('vc.sus', 'D3'), ('vla.sus', 'F3'), ('vla.sus', 'C4'), ('vln.sus', 'A4')), -14, .8); pad(317, 24.5, (('cb.sus', 'C2'), ('vc.sus', 'G2'), ('vc.sus', 'E3'), ('vla.sus', 'G3'), ('vla.sus', 'D4'), ('vln.sus', 'B4'), ('vln.sus', 'G5')), -11, .5, .12)
for i in range(420):                                                                         # the hairs: a prickle that runs up the arm
    u = float(r.random()); f = 291+34*u**.9; M.put('hair', pick([K('cardFan2', semis=12, off=.3+.8*float(r.random())//.1*.1, cut=.02, fade=.02, hp=5000), K('ui/switch13', semis=5, hp=4000), K('ui/switch14', semis=7, hp=4000)]), f, -27+9*math.sin(math.pi*u)+float(r.normal(0, 2.5)), -.7+1.4*u+float(r.normal(0, .2)), -12)
M.put('air', swell(CYM2, 1.3, .3), 341.6, -8, 0, -12); M.put('drum', swell(BD2+'bassdrum_cresc_med.wav', .9), 341.6, -9, 0, -12)
# ------------------------------------------------------------------ the mark, 342-450
riffle(E['s10'], -12, climb=7., ref=160.); M.put('drum', P('BDrumNewhit_v7_rr2_Sum', cut=.6), 342, 3, 0, -8); M.put('drum', hit(VM+'Struck Membranophones/Timpani 2/x') if False else P('Timpani/Timpani1_Hit_v3_rr2_Sum' if False else 'BDrumNewhit_v6_rr1_Sum', cut=.5), 342, 0, 0, -8); M.put('air', V('Suspended Cymbal 1/susCymb1_hit_f1', cut=1.6, fade=.8), 342, -9, .2, -10)
TIM = dict(D=('Timpani2_Hit_v4_rr1_Sum', 180.5, 'D3', -3), A=('Timpani2_Hit_v4_rr2_Sum', 180.2, 'A2', -3), G=('Timpani2_Hit_v3_rr1_Sum', 180.1, 'G3', -3), F=('Timpani2_Hit_v4_rr2_Sum', 180.2, 'F3', -3), C=('Timpani2_Hit_v4_rr1_Sum', 180.5, 'C3', -3))
def timp(f, k, g=0., cut=.35): n, hz, m, _ = TIM[k]; M.put('drum', pitched(VP+'Timpani/'+n+'.wav', hz, m, cut=cut, fade=.15), f, -4+g, -.1, -10)
LOW = ('cb.spic', 'vc.spic', 'vc.pizz')
cell(112, 2); riff(112, D1, 2, LOW, acc=1); tabla(112, TB, -4); [timp(f_(112+o), 'D', a) for o, a in ((0, 2), (3, 0), (6, 0))]
cell(120, 2.5, upto=6); riff(120, D3[:4]+(None,), 2.5, LOW); tabla(120, TB[:7], -3); timp(f_(120), 'F', 0); timp(f_(123), 'G', 0); timp(f_(124), 'G', 1)
UPR = ('D4', 'F4', 'A4', 'D5', 'A4', 'F4', 'A4', 'D5', 'F4', 'Bb4', 'D5', 'E5', 'G4', 'C5', 'E5', 'G5'); [play('vln.spic', m, f_(112+i), 1.6, -9+.35*i-(0 if i % 3 == 0 else 2), .7, -9) for i, m in enumerate(UPR[:14])]; [play('vla.spic', midi(m)-12, f_(112+i), 1.6, -10+.35*i, .7, -9) for i, m in enumerate(UPR[:14])]
for w, m, g in (('hn.sus', 'D4', -13), ('hn.sus', 'A3', -13), ('tbn.sus', 'D3', -14)): play(w, m, 343, 23, g, .5, -7, 'brass', att=.35)
for w, m, g in (('hn.sus', 'F4', -10), ('tbn.sus', 'Bb2', -11), ('tpt.sus', 'Bb4', -12)): play(w, m, 366, 8.5, g, .7, -7, 'brass', .1, .12)
for w, m, g in (('hn.sus', 'G4', -9), ('tbn.sus', 'C3', -10), ('tpt.sus', 'C5', -11)): play(w, m, 375, 7.6, g, .8, -7, 'brass', .06, .1)
for i in range(16): M.put('drum', P('Snare2-HitSN_v%d_rr%d_Sum' % ((1, 3, 3, 5)[i//4], 1+i % 2), cut=.10), 360+1.5*i, -18+.75*i, .1, -12)
M.put('air', swell(CYM, 1.1, .25), 384, -5, 0, -12)
# the tihai: one figure three times. A ... D ... and the F# does not come.
TI = ((('D2', 'D2', 'F2', 'G2'), 'A', ('D4', 'D4', 'F4', 'G4')), (('G2', 'G2', 'A2', 'C3'), 'D', ('G4', 'G4', 'A4', 'C5')), (('A1', 'A1', 'A1', 'A1'), None, ('C5', 'C5', 'D5', 'E5')))
def chime(n, hz, m):
    """A hand chime tuned to m. The A chime has overtones a quarter tone off D and C sharp; they rub against the next note, so they are taken out."""
    x, a = pitched(VC+'Hand Chimes/sus_%s_r01_main.wav' % n, hz, m, cut=1.2, fade=.6)
    if n == 'A4':
        for q in (572.4, 544.7, 458.4): c, d = signal.iirnotch(q*2**((midi(m)-69)/12), 9 if q > 500 else 24, SR); x = signal.lfilter(c, d, x, axis=0).astype(np.float32)
    return x, a
def dot(f, N, g=0., send=-5):
    for w, m, a in N: M.put('tone', chime(w[0], w[1], m) if isinstance(w, tuple) else tone(w, midi(m), .5, .9, .5), f, a+g, 0, send)
A_ = ((('A4', 880.8), 'A4', 0), (('A4', 880.8), 'A5', -3), ('glock', 'A6', -8), ('marimba', 'A4', -3)); D_ = ((('D5', 1173.), 'D5', 0), (('D5', 1173.), 'D6', -3), ('glock', 'D7', -8), ('marimba', 'D5', -3)); Fs = ((('F#5', 1481.7), 'F#5', 0), (('F#5', 1481.7), 'F#6', -5), ('glock', 'F#7', -10), ('marimba', 'F#5', -3))
def stroke(f, lo, hi, lv, big=False):
    """Everyone at once: low strings, brass, drums, tabla."""
    for w in LOW: play(w, midi(lo)+(12 if w[:2] == 'vc' else 0), f, 2.4, lv+1, .95, -13)
    for w, d, a in (('vln.spic', 12, -3), ('vln.spic', 0, -4), ('vla.spic', 0, -3)): play(w, midi(hi)+d, f, 2.0, lv+a, .95, -9)
    for w, d, a in (('tbn.stac', -12, -4), ('hn.stac', 0, -4), ('tpt.stac', 0, -6)): play(w, midi(hi)+d, f, 2.6, lv+a, .95, -9, 'brass', .12)
    M.put('drum', P('BDrumNewhit_v6_rr1_Sum', cut=.16), f, lv+2, 0, -12); M.put('drum', V('Cajon/Cajon_hit1_fff_rr1', cut=.12), f, lv+1, 0, -14); M.put('drum', P('Snare2-HitSN_v5_rr1_Sum', cut=.10), f, lv-4, .05, -10); M.put('drum', V('Claps/Clap_rr3', cut=.08), f, lv-4, -.1, -10)
for p, (L_, d, U) in enumerate(TI):
    f0, lv = 384+24*p, -2+1.2*p
    for o, a, b, t in zip((0, 6, 9, 12), L_, U, (('ghe4', 'na'), ('te1',), ('na_s', 'ghe8'), ('ghe2', 'na'))):
        stroke(f0+o, a, b, lv); timp(f0+o, dict(D='D', F='F', G='G', A='A', C='C')[a[0]], lv+1, .14); [M.put('tabla', T(x, cut=.2, fade=.06), f0+o, lv-2, .2, -12) for x in t]
    if d:
        f = f0+18; stroke(f, 'D2' if d == 'A' else 'G1', 'A4' if d == 'A' else 'D5', lv+.5); dot(f, A_ if d == 'A' else D_, 1); timp(f, 'D' if d == 'A' else 'G', lv+2, .3); M.put('tabla', T('ghe2', cut=.4), f, lv, -.2, -10); M.put('tabla', T('tas2', cut=.4), f, lv-2, .2, -10)
for h, f, g in [(K('cardShove%d' % (1+i), semis=-4, cut=.10), f, -3) for i, f in enumerate((384, 390, 393, 396))]+[(K('bookPlace1', semis=2), 402, -3), (K('metalPot3', cut=.25), 402, -12), (K('cloth1', semis=-1, cut=.25), 402.5, -4), (K('cloth2', semis=2), 408, -4), (K('bookPlace2', semis=-2), 408, -5)]+[(K('dieGrab1', semis=-4, cut=.12), f, -4) for f in (414, 417, 420)]+[(K('knifeSlice', semis=-3, cut=.1), f-.3, -11) for f in (414, 417, 420)]+[(K('doorClose_2', semis=-2, cut=.2), 426, -4), (V('Brake Drum/BrakeDrum1_Hammer_v3_rr1_Mid', cut=.2), 432, -4), (V('Anvil/Anvil_Hit1_v2_rr1_Mid', cut=.12), 432, -10)]+[(K('metalLatch', semis=-2+2*i), f, -1) for i, f in enumerate((438, 441, 444))]+[(K('clothBelt', semis=3+i, cut=.09, fade=.05), f+.8, -9) for i, f in enumerate((438, 441, 444))]: M.put('click', h, f, g, float(r.uniform(-.3, .3)), -11)
# ------------------------------------------------------------------ 450-498: the dot that does not come, and the fall
M.choke(446.4, 448.8, [(0, 0), (446.4, 0), (450.5, -60)])
M.put('air', swell(PI+'ambi_swoosh.flac', .62, .05, 3), 496.8, -4, 0, -12)
x, _ = pitched(VC+'Hand Chimes/sus_F#5_r01_main.wav', 1481.7, 'F#5', cut=.65, fade=.05, win=.3); M.put('glass', (x[::-1].copy(), len(x)-1), 497.6, -13, 0, -3)                                                                         # the note, backwards, drawn in
clack(498, 1., -6, 2.); dot(498, Fs[:2], -10, -4)
pad(499, 38, (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vc.sus', 'A3'), ('vla.sus', 'D4'), ('vla.sus', 'F#4'), ('vln.sus', 'A4'), ('vln.sus', 'F#5')), -21, 1.1, .5)
for f, N in ((519, ('D3', 'A3', 'F#4')), (525, ('A4', 'D5'))): [play('harp', m, f+.35*i, 20, -17, .7, -8, 'tone', .8) for i, m in enumerate(N)]
# ------------------------------------------------------------------ the name, 540-612: the figure, whole at last, in the major
riffle([[540.5+17*(i/90)**.8, float(r.uniform(-.7, .7)), 90.] for i in range(90)], -19, climb=9.); M.put('air', swell(CYM, .75, .3), 558, -7, 0, -12); M.put('air', swell(PI+'ambi_swoosh.flac', .6, .2, 2), 556, -9, 0, -14)
ost(180, 184, ('D4', 'F#4', 'A4', 'D5'), -11, 'vln.spic', 0); ost(180, 184, ('A3', 'D4', 'F#4', 'A4'), -12, 'vla.spic', 0); [M.put('drum', P('Snare2-HitSN_v3_rr%d_Sum' % (1+i % 2), cut=.1), 546+1.5*i, -18+1.2*i, 0, -12) for i in range(8)]
Z1, Z2 = ('D2', 'D2', 'F#2', 'G2', 'A2'), ('G1', 'G1', 'A1', 'A1', None)
cell(184, 2.5); riff(184, Z1, 2.5, LOW, acc=1); cell(192, 2.5, upto=6); riff(192, Z2, 2.5, LOW); tabla(184, TB, -4); tabla(192, TB[:6], -4); hats(184, 196, SHAKE, -9)
[timp(f_(184+o), k, a) for o, k, a in ((0, 'D', 2), (3, 'D', 0), (6, 'A', 0), (8, 'G', 1), (11, 'A', 0), (12, 'A', 1))]; M.put('air', V('Suspended Cymbal 1/susCymb1_hit_f1', cut=1.6, fade=.8), 558, -9, .2, -10)
UQ = ('D5', 'A4', 'F#4', 'A4', 'D5', 'A4', 'E5', 'C#5', 'D5', 'B4', 'G4', 'B4', 'C#5', 'E5'); [play('vln.spic', m, f_(184+i), 1.6, -8-(0 if i % 3 == 0 else 2), .75, -9) for i, m in enumerate(UQ)]; [play('vla.spic', midi(m)-12, f_(184+i), 1.6, -9, .7, -9) for i, m in enumerate(UQ)]
for w, m, f, d, g in (('hn.sus', 'A4', 558, 11, -10), ('hn.sus', 'F#4', 558, 11, -11), ('tbn.sus', 'D3', 558, 11, -11), ('tpt.sus', 'D5', 558, 11, -12), ('hn.sus', 'B4', 582, 10, -9), ('hn.sus', 'G4', 582, 10, -10), ('tbn.sus', 'G2', 582, 10, -10), ('tpt.sus', 'D5', 582, 10, -11)): play(w, m, f, d, g, .75, -7, 'brass', .15, .05)
dot(594, A_, -3); dot(597, D_, -3); dot(600, Fs, -3); clack(600, 0., -7, 2.); stroke(600, 'D2', 'F#4', -1); timp(600, 'D', 3, .8)
pad(600, 7, (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vc.sus', 'A3'), ('vla.sus', 'D4'), ('vla.sus', 'F#4'), ('vln.sus', 'A4'), ('vln.sus', 'D5')), -10, .03, .9)
# ------------------------------------------------------------------ mix
M.gain('str', [(0, 0), (283, 0), (284, -13), (300, -9), (318, -5), (341, 2), (342, 0), (497, 0), (498, -4), (540, -3), (541, 0), (700, 0)]); M.gain('glass', [(0, 0), (284, -3), (300, 0), (342, 0), (700, 0)])
G = dict(chair=2, air=-1, drum=2, hat=1, cards=2, roll=1, rattle=4, tabla=2, click=1.5, tone=-3, brass=-1, str=-5, cups=1, khat=3, glass=-3, hair=-3)
def main(out):
    t = np.arange(M.n)/SR*FPS; music = sum(M.t[k]*db(G[k]) for k in G if k in M.t and k != 'khat'); x = music+M.halls(rt=1.9, bright=.6, pre=.022)*db(-1.)
    x = lp_sweep(x, [(0, 20000), (118.5, 20000), (125.5, 620), (126.5, 620), (131, 20000), (700, 20000)]); d = int(.0069*SR); c = np.zeros_like(x); c[d:] = x[:-d]; x = x+c*(np.interp(t, [120, 125, 127, 131], [0, .55, .55, 0]).astype(np.float32))[:, None]                                 # inside the cardboard tube
    x = x+M.t['khat']*db(G['khat']); x = shelf(x, 130, -3., False); x = shelf(x, 1900, 4.5); x = shelf(x, 7000, 1.5); x = comp(x, -13, 2., .015, .14, 0.); y = master(x, SEC, -14., -1.8, 32); sf.write(out, y, SR, subtype='PCM_24'); return y
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/opt/phe/work/snd/mix.wav')
