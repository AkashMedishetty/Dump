"""The sound of the five reels: 120 bpm, 3 frames to a sixteenth, beat one on frame 6. Every thing plays its own noise (cards, cups, cables, switches, chairs) and the film's band plays the film's figure behind it.
The question always stands in silence, and every answer brings the band back another way. The files are circular: what rings over the end comes back at the start, so a reel that repeats has no seam.
python sound.py <out folder> [name cup cable switch chairs]          recorded instruments and objects only (CC0), no synthesiser"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../remember/sound', H+'/..']
from kit import *
K = lambda n, **k: hit(KN+n+'.ogg', **k)
V = lambda n, **k: hit(VC+n+'.wav', **k)
P = lambda n, **k: hit(VP+n+'.wav', **k)
S = lambda n, **k: hit(PI+n+'.flac', **k)
T = lambda n, st=.83, **k: hit(PI+'tabla_'+n+'.flac', st, **k)
CYM, CYM2, BD2 = VC+'Suspended Cymbal 1/susCymb1_cresc_1.5s.wav', VC+'Suspended Cymbal 1/susCymb1_cresc_2s.wav', VM+'Struck Membranophones/Bass Drum 2/'
PAN = dict(vln=-.35, vla=.12, vc=.30, cb=.12, hn=-.25, tpt=.18, tbn=.30, tba=.10, harp=-.4); M = r = None
def hum(a=.12): return float(r.normal(0, a))                                                    # nobody plays exactly on the grid
def pick(L): return L[int(r.integers(len(L)))]
def put(tr, *L): [M.put(tr, h, f, g, p, s) for h, f, g, p, s in L]
# ------------------------------------------------------------------ the band
def play(name, note, f, dur, g, hard=.8, send=-9, tr='str', rel=.25, att=.004, pan=None): k = name.split('.')[0]; M.put(tr, tone(name, midi(note) if isinstance(note, str) else note, round(dur/24, 4), hard, rel, att), f+(hum(.10) if dur < 8 else 0), g, PAN.get(k, 0.) if pan is None else pan, send)
def drum(f, g=0., low=True, k=0):
    M.put('drum', V('Cajon/Cajon_hit1_f_rr%d' % (1+k % 2), cut=.2), f+hum(), -4+g, 0, -16)
    if low: M.put('drum', P('BDrumNewhit_v%d_rr%d_Sum' % (4+k % 2, 1+k % 2), cut=.30), f, -5+g, 0, -18)
def tap(f, g=0., k=0): M.put('drum', V('Cajon/Cajon_hit3_mp_rr%d' % (1+k % 2), cut=.12), f+hum(), -9+g, .15, -14)
def clap(f, g=0., k=0): put('drum', (V('Claps/Clap_rr%d' % (1+k % 6)), f+hum(.08), -7+g, -.05, -10), (V('Slapstick/slapstick_quiet_rr%d' % (1+k % 2)), f, -11+g, .1, -10))
def cell(f0, g=0., claps=True, low=True, upto=8):
    """X . X X X . X . : four strokes and a dot, like the letters of the mark. The clap is on the third X."""
    [drum(f0+3*o, a+g, low, o) for o, a in ((0, 0), (3, -2), (6, -.5)) if o < upto]; [tap(f0+3*o, g-(4 if o != 2 else 0), o) for o in (2, 5, 7) if o < upto]
    if claps and 4 < upto: clap(f0+12, g, f0 % 6)
LOW = ('cb.spic', 'vc.spic', 'vc.pizz')
def riff(f0, N, g=0., who=('cb.pizz', 'vc.pizz'), acc=1., dur=2.6):
    for o, m, a in zip((0, 2, 3, 4, 6), N, (0, -2, -1, 0, acc)):
        if m is not None: [play(w, midi(m)+(12 if w[:2] == 'vc' else 0), f0+3*o, dur if o != 6 else dur*1.5, g+a-(2 if w[:2] == 'vc' else 0), .85, -14) for w in who]
D1, D2, D3 = ('D2', 'D2', 'F2', 'G2', 'A2'), ('D2', 'D2', 'C2', 'A1', 'C2'), ('Bb1', 'Bb1', 'C2', 'C2', 'D2'); Z1, Z2, Z3 = ('D2', 'D2', 'F#2', 'G2', 'A2'), ('G1', 'G1', 'A1', 'A1', 'D2'), ('B1', 'B1', 'G1', 'A1', 'A1')
def ost(a, b, N, g, who='vla.spic', acc=2., up=0.): [play(who, N[i % len(N)], a+3*i, 1.6, g+up*i-(0 if i % 8 in (0, 3, 6) else acc), .65, -11) for i in range(int((b-a)/3))]
O1, O2, OM, OH = ('D4', 'A3', 'D4', 'F4', 'D4', 'A3', 'C4', 'A3'), ('A4', 'F4', 'A4', 'D5', 'A4', 'F4', 'G4', 'E4'), ('D4', 'A3', 'F#4', 'A4', 'D4', 'A3', 'E4', 'C#4'), ('D5', 'A4', 'F#4', 'A4', 'D5', 'A4', 'E5', 'C#5')
SHAKE = [lambda k=k: V('Shaker, Small/'+k, cut=.09) for k in [os.path.basename(p)[:-4] for p in sorted(glob.glob(VC+'Shaker, Small/*.wav'))[:4]]]; CARDS = [lambda k=k: K('cardPlace%d' % k, cut=.05, hp=500) for k in (2, 3, 4)]+[lambda: K('chipLay1', semis=-5, cut=.05)]
def hats(a, b, g, src=SHAKE): [M.put('hat', pick(src)(), a+3*i+hum(.10), g+(0 if i % 4 == 2 else -3 if i % 2 == 0 else -6)+float(r.normal(0, .8)), .25*(-1)**i, -20) for i in range(int((b-a)/3))]
TB = ((0, 'ghe4', 0), (0, 'na', -1), (2, 'te1', -2), (3, 'ghe8', -1), (3, 'na_s', -3), (4, 'na', 0), (5, 'te2', -4), (6, 'ghe2', 0), (6, 'tas1', -1), (7, 'te1', -3))
def tabla(f0, g=-7., upto=8): [M.put('tabla', T(b, cut=.30, fade=.12), f0+3*o+hum(.08), g+a, -.2 if b[:3] == 'ghe' else .2, -12) for o, b, a in TB if o < upto]
TIM = dict(D=('Timpani2_Hit_v4_rr1_Sum', 180.5, 'D3'), A=('Timpani2_Hit_v4_rr2_Sum', 180.2, 'A2'), G=('Timpani2_Hit_v3_rr1_Sum', 180.1, 'G3'))
def timp(f, k, g=0., cut=.35): n, hz, m = TIM[k]; M.put('drum', pitched(VP+'Timpani/'+n+'.wav', hz, m, cut=cut, fade=.15), f, -4+g, -.1, -10)
def roll(a, b, g0, g1, step=1.5): n = int((b-a)/step); [M.put('drum', P('Snare2-HitSN_v%d_rr%d_Sum' % ((1, 3, 3, 5)[min(3, 4*i//n)], 1+i % 2), cut=.10), a+step*i, g0+(g1-g0)*i/n, .1, -12) for i in range(n)]
def stroke(f, lo, hi, g=0., long=False):
    """Everyone at once."""
    [play(w, midi(lo)+(12 if w[:2] == 'vc' else 0), f, 2.4, g+1, .95, -13) for w in LOW]; [play(w, midi(hi)+d, f, 2.0, g+a, .95, -9) for w, d, a in (('vln.spic', 12, -3), ('vln.spic', 0, -4), ('vla.spic', 0, -3))]; [play(w, midi(hi)+d, f, 6 if long else 2.6, g+a, .95, -9, 'brass', .12) for w, d, a in (('tbn.stac', -12, -4), ('hn.stac', 0, -4), ('tpt.stac', 0, -6))]
    put('drum', (P('BDrumNewhit_v6_rr1_Sum', cut=.3), f, g+2, 0, -12), (V('Cajon/Cajon_hit1_fff_rr1', cut=.12), f, g+1, 0, -14), (P('Snare2-HitSN_v5_rr1_Sum', cut=.10), f, g-4, .05, -10), (V('Claps/Clap_rr3', cut=.08), f, g-4, -.1, -10))
def pad(f, dur, N, g, att, rel=.4): [play(w, m, f, dur, g, .55, -5, rel=rel, att=att) for w, m in N]
DMAJ = (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vc.sus', 'A3'), ('vla.sus', 'D4'), ('vla.sus', 'F#4'), ('vln.sus', 'A4'))
CHIME = dict(A=('A4', 880.8, 'A4', 'A6'), D=('D5', 1173., 'D5', 'D7'), F=('F#5', 1481.7, 'F#5', 'F#7'))
def dot(f, k, g=0., up=0):
    """One of the mark's three notes: hand chime, marimba, a little glockenspiel. The A chime has overtones that rub against the next note, so they are taken out."""
    n, hz, m, hi = CHIME[k]; x, a = pitched(VC+'Hand Chimes/sus_%s_r01_main.wav' % n, hz, m, cut=1.2, fade=.6)
    if k == 'A':
        for q in (572.4, 544.7, 458.4): c, d = signal.iirnotch(q, 9 if q > 500 else 24, SR); x = signal.lfilter(c, d, x, axis=0).astype(np.float32)
    put('tone', ((x, a), f, g, 0, -5), (tone('marimba', midi(m), .5, .9, .5), f, g-3, 0, -6), (tone('glock', midi(hi), .5, .9, .5), f, g-10, 0, -5))
# ------------------------------------------------------------------ the things
def whoosh(f, lead=.35, g=-5., st=5, pan=0., tail=.08): M.put('air', swell(PI+'ambi_swoosh.flac', lead, tail, st), f, g, pan, -13)
def by(f, g=-9., st=3, pan=0.): M.put('air', S('perc_swoosh', semis=st), f, g, pan, -15)                      # something passes the lens
def cymb(f, g=-8., lead=1.1): M.put('air', swell(CYM, lead, .25), f, g, 0, -12)
def slap(f, g=0., st=0., pan=0.): put('chair', *[(h, f, a+g, pan, -9) for h, a in ((K('cardPlace1', semis=-3+st, cut=.15), -3), (K('bookPlace1', semis=st), -4), (V('Slapstick/slapstick_rr2', cut=.10), -7), (V('Cajon/Cajon_hit2_f_rr2', cut=.2), -4))])
def rip(a, b, g=-10., pan=0., st=0.):
    """Tape coming off the roll: hundreds of tiny catches, faster and higher as it goes."""
    [M.put('hair', pick([K('cardFan2', semis=7+st, off=.3+.1*int(8*r.random()), cut=.02, fade=.02, hp=1800), K('ui/switch13', semis=2+st, hp=2500), V('Guiro/Guiro_Fast_rr1_Mid', semis=5+st, off=.05*int(4*r.random()), cut=.025, fade=.02, hp=1500)]), a+(b-a)*u, g-5*(1-u)+float(r.normal(0, 2)), pan+.3*(u-.5), -15) for u in (np.arange(int((b-a)*7))/((b-a)*7))**.85]
TICK = None
def riffle(ev, g, climb=4., ref=60., tr='cards', send=-15, src=None):
    """Many small sounds: events (frame, pan, distance), rising climb semitones on the way. No bass in any of them, or hundreds add up to a rumble."""
    src = src or [K('chipsStack2', semis=-6, cut=.03, fade=.02), K('chipLay1', semis=-4, cut=.03, fade=.02), K('chipsStack5', semis=-7, cut=.03, fade=.02), K('chipLay1', semis=-8, cut=.04, fade=.02), K('cardPlace2', semis=2, cut=.03, fade=.02), K('chipsCollide2', semis=-6, cut=.03, fade=.02), V('Slapstick/slapstick_quiet_rr1', cut=.03, fade=.02)]; ev = sorted(ev); a, b = ev[0][0], ev[-1][0]+1e-6; C = {}
    for f, pan, d in ev:
        i = int(r.integers(len(src))); st = int(round(climb*(f-a)/(b-a)*2))
        if (i, st) not in C: x, k = src[i]; y = np.vstack([soxr.resample(x, SR*2**(st/24), SR), np.zeros((SR//40, 2), np.float32)]); C[i, st] = (signal.sosfilt(signal.butter(2, 260, 'high', fs=SR, output='sos'), y, axis=0).astype(np.float32), int(k/2**(st/24)))
        M.put(tr, C[i, st], f, g-8*np.log10(max(d, 20)/ref)+float(r.normal(0, 1.5)), .8*float(np.clip(pan, -1, 1)), send)
CUP = ('A5', 'D6', 'F6', 'G6', 'C6', 'A6', 'D7')
def cup(i, f, g, note=None): p = (-.5, .5, -.25, .3, 0, -.6, .6)[i % 7]; put('cups', (tone('glock', midi(note or CUP[i % 7]), .10, .8, .06), f, g-4, p, -13), (P('Triangle6-HitFM_v2_rr%d_Sum' % (1+i % 2), semis=-3+i % 7, cut=.07), f, g-3, p, -14), (K('chipLay1', semis=-6+i % 7, cut=.04), f, g-5, p, -14))
def khat(f, g=0., st=0., pan=0., tr='khat'): put(tr, *[(h, f, a+g, pan, -9) for h, a in ((K('ui/switch4', semis=-3+st), -2), (K('metalLatch', semis=-5+st), 0), (K('chop', semis=2+st, cut=.06), -2), (V('Slapstick/slapstick_rr3', cut=.05), -7), (V('Cajon/Cajon_hit2_f_rr1', cut=.10), -5))])
def clack(f, g=0., st=0., pan=0., ring=0., full=True, send=-8.):
    """A folding chair: wood, steel, floor, and a frame that rings on F sharp."""
    L = [(K('chop', semis=st), 0, -1), (V('Cajon/Cajon_hit1_fff_rr1', semis=st, cut=.16), 0, -2.5), (K('bookPlace3', semis=st), .12, -5), (pitched(KN+'metalPot1.ogg', 799.7, 'F#5', cut=.42 if full else .12), 0, -7+ring)]
    if full: L += [(K('metalLatch', semis=-2), -.9, -15), (V('Slapstick/slapstick_rr1', cut=.12), 0, -4), (K('metalLatch', semis=-5), .15, -9), (V('Anvil/Anvil_Hit1_v1_rr1_Mid', cut=.10, hp=900), 0, -16), (P('BDrumNewhit_v4_rr1_Sum', cut=.25), 0, -5), (K('footstep03', semis=3), 3., -15), (K('footstep01', semis=4), 8.9, -25)]
    put('chair', *[(h, f+d, a+g, pan, send) for h, d, a in L])
GL = VI+'Friction Idiophones/Wine Glasses/Sustains/Slow/'
def glass(k, hz, note, f, dur, g, pan): x, _ = pitched(GL+k, hz, note, cut=dur/24, fade=.5, win=.4); e = np.minimum(1, np.arange(len(x))/(SR*.35))**1.5; M.put('glass', (x*e[:, None].astype(np.float32), 0), f, g, pan, -4)
# ------------------------------------------------------------------ 1. Remember this name.
def name(N):
    import reels.name as R; HT = R.HIT; whoosh(0, .3, -7); slap(6, -1); timp(6, 'D', -2); cell(6, -5, False); riff(6, D1, -4); hats(6, 42, -14); cell(30, -4, False, upto=4); riff(30, ('D2', 'D2', 'F2', None, None), -4)
    SC = ('D4', 'F4', 'G4', 'A4', 'C5', 'D5', 'F5', 'G5', 'A5', 'C6', 'D6', 'F6')
    for i, h in enumerate(HT): by(h-1.2, -16, 5, .3*(-1)**i); slap(h, -.5+.15*i, .35*i, .18*(-1)**i); play('marimba', SC[i], h, 3, -7+.3*i, .85, -9, 'tone', .3, pan=.2*(-1)**i); play('vc.pizz', midi(SC[i])-12, h, 2.4, -8+.2*i, .85, -12)
    for c, D in ((42, D1), (66, D2), (90, D3)): cell(c, (c-42)/40.); riff(c, D, (c-42)/40.); tabla(c, -8)
    cell(114, 1.5, upto=4); riff(114, ('D2', 'D2', 'F2', None, None), 1.5); tabla(114, -7, 4); hats(42, 126, -12); ost(66, 126, O1, -13, up=.1); ost(90, 126, O2, -14, 'vln.spic', up=.12); roll(105, 126, -20, -10)
    riffle([(R.FIELD-5+14*u**.8, float(r.uniform(-1, 1)), 60+240*float(r.random())) for u in r.random(230)], -13, 5., 120.); cymb(126, -7); whoosh(122, .3, -7, 4)
    cell(126, 2.5); riff(126, D1, 2.5, LOW); tabla(126, -5); hats(126, 150, -10); ost(126, 150, O1, -9); ost(126, 150, O2, -9, 'vln.spic'); timp(126, 'D', 2); [play(w, m, 126, 22, g, .7, -7, 'brass', .1, .1) for w, m, g in (('hn.sus', 'D4', -11), ('hn.sus', 'A3', -11), ('tbn.sus', 'D3', -12), ('tpt.sus', 'F4', -13))]
    stroke(150, 'D2', 'D4', 1); M.choke(151.5, 154, [(0, 0), (151.5, 0), (166, -30), (172, -60)])                               # one push, and they all go down
    riffle([(151+21*u, float(r.uniform(-1, 1))*(1-.8*u), 260-220*u) for u in r.random(300)**.9], -11, -7., 100.); put('drum', (hit(BD2+'bassdrum_rub2.wav', 3, cut=.85, fade=.15), 151, -9, 0, -10)); whoosh(173, .3, -6, 6)
    M.choke(173.2, 174., [(0, 0), (173.4, 0), (176, -20), (184, -60)]); slap(174, 0, 2); [M.put('chair', K('metalClick', semis=-2-i, cut=.05), f, -17-3*i, .1*(-1)**i, -10) for i, f in enumerate((178.2, 182.6, 187.2))]                 # she has turned her back
    whoosh(221.5, .3, -7, 6); slap(222, 1, 1); stroke(222, 'D2', 'F#4', -1); timp(222, 'D', 2); pad(222, 22, DMAJ, -17, .05); [dot(f, k, -2) for f, k in ((234, 'A'), (237, 'D'), (240, 'F'))]
    cell(222, 1.5); riff(222, Z1, 1.5); tabla(222, -6); cell(246, 1.5); riff(246, Z2, 1.5); tabla(246, -6); hats(222, 282, -11); ost(222, 276, OM, -11); ost(246, 276, OH, -12, 'vln.spic'); cell(270, 0, upto=3); riff(270, ('D2', 'D2', None, None, None), 0); cymb(288, -9, .7); whoosh(288, .45, -4, 4, tail=.2)
# ------------------------------------------------------------------ 2. Remember this cup.
def cups(N):
    import reels.cup as R; whoosh(0, .3, -8); [cup(i, 6+.28*i, -4) for i in range(7)]; put('cups', (K('bookPlace1', semis=4), 6, -6, 0, -10), (K('metalPot3', semis=-4, cut=.2), 6, -13, 0, -8)); drum(6, 0); rip(3, 8, -20, .2, 2)
    tabla(6, -6); tabla(30, -6, 4); riff(6, D1, -5); riff(30, ('D2', 'D2', 'F2', None, None), -5); [cup(i, 6+3*n, -13) for n, i in ((4, 0), (6, 1), (8, 3), (10, 5), (11, 6))]; hats(6, 42, -15)
    for k, (a, b, m) in enumerate(R.MOVES):
        d = b-a; put('cups', *[(K('cardSlide%d' % (1+(k+j) % 8), semis=-4+2*j, cut=.75*d/24, fade=.05), a+.18*d, -9 if d > 4 else -12, p, -14) for j, p in ((0, -.4), (1, .4))]); [cup((k*2+j*3) % 7, b+.22*j, -5+.15*k) for j in range(3)]; put('cups', (K('bookPlace1', semis=5), b, -12, 0, -11))
    for c, D in ((42, D1), (66, D2)): cell(c, (c-42)/30.); riff(c, D, (c-42)/30.); tabla(c, -6)
    cell(90, 1.2, upto=4); riff(90, ('Bb1', 'Bb1', 'C2', None, None), 1.2); tabla(90, -5, 4); hats(42, 102, -13); ost(66, 102, O1, -13, up=.15)
    ang = np.array([R.SPIN(f) for f in np.arange(102, 126, .02)]); n = 0                                                              # the tray spins: a tick for every cup that comes past
    for q in np.arange(1, 25)*math.pi/6:
        f = 102+.02*int(np.searchsorted(ang, q)); 
        if f < 125.6: cup(n % 7, f, -11+.25*n); n += 1
    roll(102, 126, -22, -9); play('cb.trem', 'A1', 102, 23, -11, .6, -12, rel=.05, att=.4); play('vc.trem', 'A2', 102, 23, -12, .6, -12, rel=.05, att=.4); play('vln.trem', 'A5', 108, 17, -17, .5, -9, rel=.05, att=.5); whoosh(125.4, .7, -7, 2); cymb(125.6, -9)
    M.choke(125.2, 126.2, [(0, 0), (125.6, 0), (130, -22), (140, -60)]); put('cups', (K('bookPlace1', semis=1), 126, 0, 0, -8), (K('metalPot3', semis=-5, cut=.3), 126, -8, 0, -7), (V('Cajon/Cajon_hit1_fff_rr1', cut=.2), 126, -2, 0, -10)); [cup(i, 126+.25*i, -7) for i in range(7)]; [cup(i, f, g) for i, f, g in ((3, 129.2, -15), (5, 131.4, -18), (3, 133., -21), (3, 134.2, -24))]
    put('cups', (K('cardSlide1', semis=-9, cut=.42, fade=.1), 174.5, -3, 0, -12), (K('cardSlide5', semis=-6, cut=.34, fade=.08), 178, -6, .1, -12)); whoosh(182, .35, -9, 3)                                               # the tray leaves
    put('cups', (K('bookPlace1', semis=3), 186, -2, 0, -9), (V('Cajon/Cajon_hit2_f_rr1', cut=.2), 186, -4, 0, -11)); cup(1, 186, -2, 'D6'); cup(3, 187.4, -13, 'F#6'); drum(186, 1)
    for c, D in ((186, Z1), (210, Z2)): cell(c, 0); riff(c, D, .5); tabla(c, -5)
    hats(186, 234, -13); ost(186, 234, OM, -12); [(cup(j, f, 0, n), dot(f, k, -7)) for j, (f, n, k) in enumerate(((198, 'A5', 'A'), (201, 'D6', 'D'), (204, 'F#6', 'F')))]; pad(186, 40, DMAJ, -20, .3)
    cell(234, -2, upto=2); whoosh(240, .5, -5, 3, tail=.2)
# ------------------------------------------------------------------ 3. Remember this cable.
def cable(N):
    slap(5, -1, 1); timp(6, 'D', -2); cell(6, -4, False); riff(6, D1, -3); cell(30, -3, False, upto=4); riff(30, ('D2', 'D2', 'F2', None, None), -3); hats(6, 42, -13)
    put('rattle', (K('clothBelt2', semis=-6, cut=.6, fade=.2), 37, -5, -.3, -12), (K('drawKnife1', semis=-5, cut=.5, fade=.2), 40, -14, .3, -10)); whoosh(50, .55, -8, 2)                                                    # the colour runs off
    for i, (n, st) in enumerate((('dieShuffle1', -3), ('chipsHandle6', -5), ('dieShuffle3', -5), ('chipsHandle4', -6), ('dieShuffle2', -2), ('chipsHandle2', -4), ('dieShuffle1', -1))): M.put('rattle', K(n, semis=st, cut=.7, fade=.15), 45+11*i, -9+.3*i, .35*(-1)**i, -15)
    for c, D in ((42, D2), (66, D1), (90, D3)): cell(c, (c-42)/35.); riff(c, D, (c-42)/35., acc=1); tabla(c, -6)
    cell(114, 1.5, upto=4); riff(114, ('D2', 'D2', 'C2', None, None), 1.5); tabla(114, -5, 4); hats(42, 126, -11); ost(42, 126, O1, -13, up=.09); ost(78, 126, O2, -14, 'vln.spic', up=.12)
    for i, f in enumerate((66, 78, 90, 96, 102, 108)): p = .7*(-1)**i; by(f-.4, -4, 1+i*.8, p); put('rattle', (K('clothBelt2', semis=2+i, cut=.2, fade=.1), f, -6, p, -13)); timp(f, 'DDGDAG'[i], 1); put('drum', (V('Cajon/Cajon_hit1_fff_rr1', cut=.16), f, -2, 0, -12))   # a cable jumps the road on every beat
    roll(108, 126, -20, -9); [put('click', (K('metalLatch', semis=5-i, cut=.05), 114+1.5*i, -9, -.6+.17*i, -11)) for i in range(8)]; cymb(125.6, -8); rip(120, 126, -9, -.2)
    M.choke(125.4, 126.2, [(0, 0), (125.6, 0), (131, -22), (142, -60)]); slap(126, 1); rip(126.3, 129, -10, .1, 2); slap(129, 0, 2, .1)
    whoosh(183, .4, -5, 4); play('cb.trem', 'A1', 177, 32, -12, .5, -12, rel=.06, att=.5); play('vc.trem', 'A2', 177, 32, -13, .5, -12, rel=.06, att=.5)
    for i, m in enumerate(('D4', 'E4', 'F#4', 'G4', 'A4', 'B4', 'C#5', 'E5')):                                                       # the labels turn over, one a sixteenth
        f, g, p = 180+3*i, -4+.4*i, .5-.14*i; put('click', (K('metalLatch', semis=-3+.6*i), f, g-2, p, -11), (K('cardPlace2', semis=-1+.4*i, cut=.08), f, g, p, -12), (K('cardFan1', semis=4+.5*i, cut=.03), f-2.4, g-9, p, -13)); play('marimba', m, f, 3, g-3, .85, -10, 'tone', .3, pan=p); play('vc.pizz', midi(m)-12, f, 2, g-5, .85, -12); tap(f, -3, i)
    roll(192, 210, -20, -10); rip(204, 210, -10, -.2); cymb(209.6, -9, .8); M.choke(209., 209.8, [(0, 0), (209.4, 0), (214, -24), (224, -60)])
    slap(210, 2); stroke(210, 'D2', 'F#4', 0); timp(210, 'D', 2); dot(210, 'F', -3); rip(210.4, 213, -11, .1, 2); slap(213, 0, 2, .1); cell(210, 1.5); riff(210, Z1, 1.5, LOW); tabla(210, -5); cell(234, 1.5); riff(234, Z3, 1.5, LOW); tabla(234, -5); hats(210, 264, -10); ost(210, 264, OM, -10); ost(222, 258, OH, -12, 'vln.spic'); pad(210, 30, DMAJ, -18, .05)
    cell(258, 0, upto=2); whoosh(256, .5, -5, 3); put('rattle', (K('dieShuffle3', semis=-4, cut=.6, fade=.2), 248, -9, -.2, -13), (K('clothBelt2', semis=-3, cut=.4, fade=.1), 256, -7, .3, -12)); rip(260, 266, -11, -.2); rip(263, 269, -11, .1, 2)
# ------------------------------------------------------------------ 4. Remember this switch.
def switch(N):
    import reels.switch as R; rip(0, 8, -7, .1); put('chair', (K('cardPlace1', semis=2, cut=.1), 8, -6, .1, -10)); drum(6, -1); cell(6, -5, False); riff(6, D1, -4); cell(30, -4, False, upto=4); riff(30, ('D2', 'D2', 'F2', None, None), -4)
    ev, off, first = [], [], []
    for g in [(p, q, i, j) for p in range(-1, 3) for q in range(-1, 2) for i in range(5) for j in range(5)]:
        x, y = R.place(*g)-R.CC; [(first if t < 42 and g in R.EARLY else off if t > 212 else ev).append((float(t), float(x)/190., 140+abs(float(y))*.4)) for t, s in R.score(*g)]
    [khat(f, -7+i*.3, 3+i % 3, p) for i, (f, p, d) in enumerate(sorted(first))]
    CL = [K('ui/switch4', semis=s, cut=.035, fade=.02, hp=250) for s in (-2, 1, 4)]+[K('metalClick', semis=s, cut=.03, fade=.02, hp=250) for s in (-3, 2)]+[K('metalLatch', semis=s, cut=.03, fade=.02, hp=250) for s in (0, 4)]; riffle([e for e in ev if e[0] < 126], -31, 3., 160., 'click', -17, CL)
    for c, D in ((42, D2), (66, D1), (90, D3)): cell(c, (c-42)/32.); riff(c, D, (c-42)/32.); tabla(c, -7); [khat(c+3*o, -7+a, 0, .1) for o, a in ((0, 0), (2, -4), (3, -2), (4, 0), (6, -1))]
    hats(66, 114, -13); ost(66, 114, O1, -13, up=.1); ost(90, 114, O2, -14, 'vln.spic', up=.12)
    for i, (f, a, b) in enumerate(((114, 'D2', 'D4'), (117, 'F2', 'F4'), (120, 'G2', 'G4'), (123, 'A2', 'A4'))): stroke(f, a, b, -4+i*.8); khat(f, -3+i*.5, i)      # row, row, column, column
    stroke(126, 'D2', 'D5', 0); khat(126, 2); riffle([(126+float(r.normal(0, .25)), float(r.uniform(-1, 1)), 150.) for _ in range(150)], -20, 0., 160., 'click', -17, CL); M.choke(128.5, 131, [(0, 0), (129, 0), (133, -26), (135, -45), (140, -70)])
    khat(135, 1, 4, -.35)                                                                                                             # one of them is late
    glass('glass4_D5_Slow_2_Main.wav', 1177.9, 'D6', 141, 40, -17, -.3); play('vln.trem', 'A5', 144, 32, -22, .4, -7, rel=.03, att=1.); play('vla.trem', 'D5', 150, 26, -23, .4, -7, rel=.03, att=.8)
    M.choke(173.4, 174., [(0, 0), (173.8, 0), (175, -20), (180, -70)]); khat(174, 5); put('khat', (P('BDrumNewhit_v7_rr1_Sum', cut=.6), 174, 0, 0, -8))                      # khat, and the sun goes out
    glass('glass2_F#4_Slow_1_Main.wav', 735., 'F#5', 181, 34, -12, .1); glass('glass3_A#4_Slow_1_Main.wav', 962.8, 'A5', 184, 30, -14, -.2)
    M.choke(209., 210., [(0, 0), (209.4, 0), (214, -20), (224, -60)]); khat(210, 4, 3); stroke(210, 'D2', 'F#4', 0); timp(210, 'D', 2); pad(210, 22, DMAJ, -17, .05)
    riffle(off, -19, -6., 160., 'click', -17, CL); cell(210, 1); riff(210, Z1, 1); tabla(210, -6); whoosh(231, .45, -7, 4); rip(228, 233.6, -10, 0.)
    slap(234, 2); put('chair', (K('bookPlace2', semis=-3), 234, 0, 0, -9)); cell(234, 1.5); riff(234, Z2, 1.5); tabla(234, -6); cell(258, 1); riff(258, Z3, 1); tabla(258, -6); hats(210, 288, -11); ost(234, 282, OM, -11); cell(282, -1, upto=2)
    [(khat(f, -5, s, .2), dot(f, k, -4)) for f, k, s in ((246, 'A', 3), (249, 'D', 5), (252, 'F', 8))]; rip(270, 288, -19, .3, 3)
# ------------------------------------------------------------------ 5. Count the chairs.
def chairs(N):
    import reels.chairs as R; HT = sorted(R.HIT.items(), key=lambda a: a[1]); px = lambda k: float(np.clip((R.seat(*k)[0][0]-R.O[0])/330., -1, 1))
    for i, (f, m) in enumerate(((6, 'D2'), (18, 'F2'), (30, 'G2'), (42, 'A2'))): p = (0, -.35, .35, -.6)[i]; put('chair', (K('creak3', semis=5+i), f-4.4, -20, p, -14)); by(f-2, -18, 2, p); clack(f, 0, 0, p*.7); [play(w, midi(m)+(12 if w[:2] == 'vc' else 0), f, 5, -1, .9, -13) for w in ('cb.pizz', 'vc.pizz')]; play('marimba', midi(m)+24, f, 4, -8, .8, -9, 'tone', .4)
    [tap(f, -4, i) for i, f in enumerate((12, 24, 36, 39))]; n = 0; SC = ('D4', 'E4', 'F4', 'G4', 'A4', 'C5', 'D5')
    for (k, i), f in HT:                                                                                                              # the roll: forty chairs, faster and faster
        if 42 < f < 126: clack(f, -4.5-.55*k, .5*k, .8*px((k, i)), -3, False, -11); play('marimba', midi(SC[n % 7])+(12 if k > 3 else 0), f, 2, -13+.1*n, .8, -11, 'tone', .15, pan=.6*px((k, i))); n += 1
    cell(42, -1, False); riff(42, D1, 0); cell(66, 0); riff(66, D2, 1); tabla(66, -8); cell(90, 1.5); riff(90, D3, 1.5); tabla(90, -7); hats(66, 114, -13); ost(66, 114, O1, -13, up=.12); ost(90, 114, O2, -14, 'vln.spic', up=.15); roll(90, 120, -21, -9); cymb(119.6, -8)
    M.choke(119.2, 120.2, [(0, 0), (119.6, 0), (123, -14), (127, -40), (130, -60)]); put('chair', (K('creak1', semis=6, cut=.12), 119.6, -13, 0, -12)); whoosh(125., .2, -12, 7)                                              # they all hop
    stroke(126, 'D2', 'D4', 1); clack(126, 2); [clack(126+float(r.normal(0, .28)), -11, float(r.uniform(-1, 3)), float(r.uniform(-.9, .9)), -4, False, -10) for _ in range(26)]; M.choke(129., 132., [(0, 0), (129, 0), (134, -22), (142, -60)])
    [tap(f, -6-1.5*i, i) for i, f in enumerate((138, 150, 162))]                                                                       # somebody counts
    whoosh(183.5, .4, -5, 4); rip(181, 187, -17, .2, 2); dot(186, 'A', -4); dot(192, 'D', -4); play('cb.trem', 'D2', 187, 21, -15, .5, -12, rel=.05, att=.4)                                                           # two notes; the third one is missing
    whoosh(209.6, .3, -9, 7, .2); M.choke(208.8, 209.8, [(0, 0), (209.4, 0), (214, -18), (224, -60)]); clack(210, 2.5, 0, .15, 3); dot(210, 'F', 1); stroke(210, 'D2', 'F#4', -2); timp(210, 'D', 2); pad(210, 40, DMAJ, -17, .05)
    for c, D in ((210, Z1), (234, Z2)): cell(c, 1); riff(c, D, 1); tabla(c, -6)
    hats(210, 262, -11); ost(222, 262, OM, -11); ost(234, 262, OH, -12, 'vln.spic'); cell(258, 0, upto=2); L = sorted((R.leave(*k), k) for k in R.HIT); riffle([(t+d, px(k), 160.) for t, k in L for d in (0, 3.4)], -11, 5., 160., 'chair', -12, [K('metalLatch', semis=-2, cut=.06), K('chop', semis=1, cut=.06), K('doorClose_4', semis=6, cut=.07)]); whoosh(275, .5, -4, 4, tail=.3); by(272, -9, 2, -.4); by(276, -10, 4, .4)
# ------------------------------------------------------------------ mix
REELS = dict(name=(name, 288), cup=(cups, 240), cable=(cable, 264), switch=(switch, 288), chairs=(chairs, 288))
GAIN = dict(chair=2, air=-1, drum=2, hat=1, cards=2, rattle=3, tabla=2, click=1.5, tone=-3, brass=-1, str=-5, cups=2, khat=2.5, glass=-2, hair=0)
def make(which):
    global M, r; fn, N = REELS[which]; sec = N/24.; M = Mix(sec); r = np.random.default_rng(7+list(REELS).index(which)); fn(N); n = int(round(sec*SR))
    x = sum(M.t[k]*db(GAIN[k]) for k in M.t if k in GAIN)+M.halls(rt=1.6, bright=.6, pre=.02)*db(-1.5); y = x[:n].copy(); e = x[n:]; y[:len(e)] += e[:n]                       # what rings over the end comes back at the start
    y = shelf(y, 130, -3., False); y = shelf(y, 1900, 4.); y = shelf(y, 7000, 1.5); y = comp(y, -13, 2., .015, .14, 0.); return master(y, sec, -14., -1.8, 32)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for w in sys.argv[2:] or list(REELS): sf.write('%s/%s.wav' % (out, w), make(w), SR, subtype='PCM_24'); print(w, 'done', flush=True)
