"""The music of "It starts small.": seven notes. A piano says them once, slowly, over the ticking of a watch: D A D C D F E. In the storm trombones, a growling saxophone and an electric guitar hammer them out; a tenor saxophone plays them to a rubber duck as if in a bar at two in the morning;
keyboards run away with them; in the rain they get up and go to work. For love they need two hands, after that there is one hand left and a gap where the tune was. A pipe organ carries them into the black hole. Silence. One small flap; the seven notes start again, slowly, faster, and everything there is comes in at once, in major.
120 beats a minute, a sixteenth is 3 frames, everything counted in frames.   python ten/small/sound.py out.wav [test: only these frames a b]"""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../..']
from ten.small.gear import *
from ten.small.edit import *
B7 = (0, 2, 4, 6, 8, 11, 14); DARK = ('D3', 'A2', 'D3', 'C3', 'D3', 'F3', 'Eb3'); LIGHT = ('D3', 'A2', 'D3', 'C#3', 'D3', 'F#3', 'E3'); OPEN = ('D3', 'A2', 'D3', 'C3', 'D3', 'F3', 'E3')
def up(N, k): return [mm(n)+k for n in N]
def seven(a, N=DARK, g=0., st=3., who='tbsg', B=B7, acc=1.5):
    """The seven notes. who: t trombones, b tuba and basses, s saxophone low, S saxophone high, g guitar, h horns, p trumpets, k keyboard, v strings."""
    for i, (o, n) in enumerate(zip(B, N)):
        f = a+o*st; m = mm(n); lng = i > 4; d = (st*2.5 if lng else st*1.35); x = g+(acc if i in (0, 5, 6) else 0)
        if 't' in who: tromb(f, m, d, -6.5+x, .30); tromb(f, m-12 if m-12 >= 34 else m, d, -8.5+x, -.25)
        if 'b' in who: play('tba.stac', m-12, f, d, -7+x, .95, -13, 'brass'); play('cb.spic', m-12, f, d, -8+x, .95, -16); play('vc.spic', m, f, d, -9+x, .95, -14)
        if 's' in who: bari(f, m-12, d, -8.5+x)
        if 'S' in who: sax(f, m+12, d*1.1, -8+x)
        if 'g' in who: guitar(f, m-12, d*1.25, -10.5+x, 0. if lng else .55)
        if 'h' in who: play('hn.stac' if not lng else 'hn.sus', m+12, f, d, -9+x, .95, -8, 'brass')
        if 'p' in who: play('tpt.stac' if not lng else 'tpt.sus', m+24, f, d, -10+x, .95, -8, 'brass')
        if 'k' in who: key_(f, m+12, d*1.1, -14+x, 3800, 2.5); key_(f, m, d*1.1, -14+x, 1800, 2., sub=.5)
        if 'v' in who: play('vln.spic', m+24, f, d, -11+x, .9, -9); play('vla.spic', m+12, f, d, -11+x, .9, -10)
def war(f, g=0., big=False):
    """Big drums."""
    put('drum', (P('BDrumNewhit_v7_rr1_Sum', cut=.5), f, -1+g, 0, -12), (S('drum_tom_lo_hard', semis=-5, cut=.5), f, -5+g, -.25, -9), (S('drum_heavy_kick', semis=-2, cut=.3), f, -5+g, .1, -14)); big and (put('drum', (S('misc_cineboom', cut=2.6, fade=1.6), f, -4+g, 0, -9), (P('BDrumNewhit_v7_rr2_Sum', semis=-4, cut=.9), f, -2+g, .2, -8)), boom(f, -4+g))
def tomrun(a, L, g=-6., st=3.): [put('drum', (S('drum_tom_%s_hard' % dict(h='hi', m='mid', l='lo')[c], semis=-3, cut=.35), a+st*i, g+.5*i, dict(h=.35, m=0, l=-.35)[c], -10)) for i, c in enumerate(L) if c != '.']
def pno(f, n, d, g=-10., hard=.45, send=-6, pan=0.): mput('piano', piano(mm(n), round(d/24, 3), hard), f+hum(.10), g, pan, send)
def thunder(f, g=-6., d=2.6, seed=1):
    n = int(d*SR); r = np.random.default_rng(seed); x = np.cumsum(r.normal(size=(n, 2)), 0); x = sg.sosfilt(sg.butter(2, [28, 260], 'band', fs=SR, output='sos'), x, axis=0); t = np.arange(n)/SR; e = np.exp(-t*1.5)*.6
    for k in range(9): c = r.random()**1.7*d*.7; e += r.uniform(.3, 1.)*np.exp(-((t-c)/r.uniform(.04, .16))**2)*(1-c/d)
    c = sg.sosfilt(sg.butter(2, [900, 7000], 'band', fs=SR, output='sos'), r.normal(size=(n, 2)), axis=0)*(np.exp(-t*26)+.35*np.exp(-((t-.09)/.02)**2))[:, None]; x = x/np.abs(x).max()*e[:, None]+c/np.abs(c).max()*.28; x[:40] *= np.linspace(0, 1, 40)[:, None]; R.M.put('air', (level(x.astype(np.float32), .2), 0), f, g, 0, -11)
def bed(a, b, lo, hi, g, seed=0, shape=None, tr='bed', send=-20): x, i = noise((b-a)/24., lo, hi, seed, shape or [(0, 0), (.06, 1), (.94, 1), (1, 0)]); R.M.put(tr, (x, i), a, g, 0, send)
# ---------------------------------------------------------------- the scenes
def wing():
    [tick(12*i, -15-(2 if i % 2 else 0), i % 2) for i in range(9)]; CH = (('D2', 'A2', 'D3', 'F3'), ('Bb1', 'F2', 'Bb2', 'D3'), ('F2', 'C3', 'F3', 'A3'), ('C2', 'G2', 'C3', 'E3'))
    for b, C in enumerate(CH): [pno(24*b+6*i, C[i], 30, -13.5+1.1*b+(1 if i == 0 else 0), .40+.05*b, -5, -.25+.12*i) for i in range(4)]
    for i, n in enumerate(('D5', 'A4', 'D5', 'C5', 'D5', 'F5', 'E5')): pno(12*i, n, 22 if i < 6 else 34, -8.5+.7*i, .50+.05*i, -4, .15); i > 3 and pno(12*i, mm(n)-12, 20, -15+.7*i, .4, -4, .05)
    chord(44, 60, ('D2', 'A2', 'F3', 'A3', 'C4', 'E4', 'A4'), -23, 1.3, .3); swoosh(108, 6, .9, -16); K_ = R.M; stop(103, 106.5)
    put('air', (K('cloth3', semis=5, cut=.16), 107.4, -7, 0, -4), (K('cardFan1' if os.path.exists(KN+'cardFan1.ogg') else 'cloth1', semis=2, cut=.20), 108.4, -9, .1, -4)); boom(110, -3, 44, 2.0); swoosh(118, 0, .45, -7)
def storm():
    a = 120; war(a, 1., True); crash(a, 0.); timp(a, 'D', 2); thunder(150, -4); thunder(121, -9, 2.2, 5); bed(114, 184, 180, 7000, -21, 3); bed(116, 186, 40, 240, -13, 4, [(0, 0), (.1, 1), (.45, .5), (.62, 1.), (1, .8)])
    seven(a, DARK, 1., who='tbsg'); ost(a, 180, ('D4', 'D4', 'A4', 'D4', 'F4', 'D4', 'A4', 'Eb5'), -10., 'vln.spic'); ost(a, 180, ('D3', 'D3', 'A3', 'D3'), -10., 'vla.spic'); guitar(a, 'D2', 44, -15, 0.); [war(a+3*o, -2.5 if o else 0) for o in (6, 11, 14, 16, 19)]; [snare(a+3*o, -4+.5*i, i) for i, o in enumerate((4, 12, 16, 17, 18, 19))]
    seven(168, ('D3', 'D3', 'Eb3', 'F3'), 2., who='tbgh', B=(0, 1, 2, 3)); [fall(179.2, n, -5, p) for n, p in (('D3', .3), ('A2', -.3))]; swoosh(180, -5, .5, -5); stop(180, 182.5, [(0, 0), (180, 0), (184, -9), (207, -30), (209, -70)])
def under():
    boom(180.5, -2, 38, 1.6); bed(180, 209, 30, 150, -11, 7, [(0, 1), (.8, .7), (1, 0)]); [heart(f, -5) for f in (186, 198)]; g = np.random.default_rng(4)
    for i in range(34): f = 183+24*g.random(); u = g.uniform(260, 900); chirp(f, [(0, u), (1, u*g.uniform(1.5, 2.6))], g.uniform(.03, .09), -25+6*g.random(), g.uniform(-.6, .6), -6, 0., i, 'air', (1.,))
    pno(188, 'D4', 20, -13, .3, -1); pno(200, 'A3', 12, -15, .3, -1); swoosh(208, -8, .7, -8)
def duck():
    f = POP+.6; stop(f-1, f-.2); war(f, 2., True); crash(f, 1.); chirp(f+1.2, [(0, 560), (.12, 1550), (.45, 1380), (.62, 1180), (1, 640)], .50, -2., 0, -3, .010, 3, 'lead'); bed(f, f+42, 300, 9000, -11, 9, [(0, 1), (.2, .55), (1, 0)]); [play(w, m, f, 13, -5, .95, -5, 'brass', .2) for w, m in (('tbn.sus', 'D3'), ('tbn.sus', 'A3'), ('hn.sus', 'D4'), ('hn.sus', 'F#4'), ('tpt.sus', 'A4'), ('tpt.sus', 'D5'))]; tba = play('tba.sus', 'D2', f, 12, -5, .95, -8, 'brass'); timp(f, 'D', 2)
    stop(FREEZE-2, FREEZE+.5, [(0, 0), (FREEZE, 0), (FREEZE+6, -14), (FREEZE+30, -40), (FREEZE+31, -80)]); put('air', (S('elec_pop', cut=.1), FREEZE, -10, 0, -6)); [tick(FREEZE+4+12*i, -13, i % 2) for i in range(5)]
    # time stands still: somebody plays the saxophone to a duck
    a = 231.; P_ = ((0, 'D4', 6), (8, 'A3', 6), (16, 'D4', 6), (24, 'C4', 6), (32, 'D4', 9), (44, 'F4', 11), (56, 'Eb4', 9)); [(sax(a+o, n, d, -4.5, .05, -3.5, .12, 'sax'), sax(a+o, mm(n)-12, d, -13, -.2, -6, .4, 'sax')) for o, n, d in P_]; [play('cb.pizz', n, a+o, 6, -5, .8, -9) for o, n in ((0, 'D2'), (12, 'F2'), (24, 'G2'), (36, 'Ab2'), (48, 'A2'))]; [snap(a+o, -5, i) for i, o in enumerate((12, 36, 60))]; [hat(a+o, -13) for o in (0, 8, 12, 20, 24, 32, 36, 44, 48, 56)]; bed(229, 296, 5000, 13000, -32, 2)
    swoosh(300, 4, 1.1, -6); chirp(290, [(0, 180), (1, 1500)], .42, -17, 0, -6, .0, 1, 'air', (1., .5)); stop(298.6, 300)
def weird():
    a = 300; war(a, 0.); crash(a, -3); L = ('D4', 'A4', 'D5', 'E5', 'F5', 'A5', 'F5', 'E5')
    for b in range(5):
        q = [mm(n)-b for n in L]; arpk(a+12*b, q, 8, -10.5, 2400+700*b, 1.5, .1, 1.4); arpk(a+12*b, [n-12 for n in q], 4, -14, 1800, 3.); arpk(a+12*b, [n+12 for n in q][::-1], 8, -18+b, 5000, 1.5, 0., 1.); kick(a+12*b, 1); boom(a+12*b, -9, 50, .3, -30); hat(a+12*b+6, -6, True); snap(a+12*b+6, -6, b); key_(a+12*b, mm('D2')-b, 9, -9, 900, 1.2, -16, 0, 5, .8)
    for i, (o, n) in enumerate(zip(B7, up(DARK, 24))): key_(a+3*o, n-int(3*o//12), 5 if i > 4 else 3, -8.5, 5200, 1.2, -6, .2 if i % 2 else -.2)
    put('air', (S('guit_e_slide', semis=-2, cut=1.0, fade=.4), a+22, -12, .3, -6), (S('vinyl_rewind', cut=.5), a+46, -9, -.2, -8)); seven(348, ('F3', 'Eb3', 'D3', 'C3'), 0., who='gk', B=(0, 1, 2, 3)); swoosh(360, 5, .7, -6); stop(358.6, 360)
def work():
    a = 360; war(a, 1., True); crash(a, 0.); bed(358, 494, 2500, 12000, -33, 5)
    for b, w, N in ((0, 'tbsg', DARK), (48, 'tbsghk', DARK)): seven(a+b, N, .5+.8*(b > 0), who=w)
    for b in (0, 48): groove(a+b, 16, 0., (0, 3, 6, 10), (4, 12), True, True, True, snare, -1.5); [war(a+b+3*o, -4) for o in (0, 6, 14)]; chug(a+b, ('D2', None, None, 'D2', None, 'D2', None, None, None, 'D2', None, None, 'D2', None, None, 'D2'), -13)
    ost(a+48, a+96, ('D5', 'A4', 'D5', 'E5', 'F5', 'E5', 'D5', 'A4'), -13., 'vln.spic', 2., .12); arpk(a+48, ('D4', 'A4', 'D5', 'F5'), 16, -19, 2600, None, .3)
    # up over the umbrellas
    c = a+96; [seven(c+12*i, (n,)*4, .6*i, who='tbg' if i < 2 else 'tbgh', B=(0, 1, 2, 3)) for i, n in enumerate(('Bb2', 'C3', 'D3'))]; [snare(c+3*i, -9+.7*i, i) for i in range(12)]; [war(c+12*i, -2+i) for i in range(3)]; chord(c, 36, ('Bb1', 'Bb2', 'F3', 'Bb3', 'D4', 'F4', 'Bb4'), -10, .5, .2); play('vln.sus', 'D5', c, 36, -9, .8, -6, att=.6); swoosh(492, 7, .9, -6); tomrun(c+24, 'hhml', -5)
    # what stands in the air, passed by
    [swoosh(a+f, s, .22, -11, p) for f, s, p in ((30, 5, .3), (58, 7, -.3), (84, 4, .3), (104, 8, -.2), (120, 2, 0))]; put('air', (V('Bicycle Bell/bell' if os.path.exists(VC+'Bicycle Bell/bell.wav') else 'Hand Chimes/sus_A4_r01_main', semis=12, cut=.7), a+13, -15, .3, -5)); g = np.random.default_rng(1); [put('air', (S('elec_tick' if i % 2 else 'elec_blip2', semis=g.uniform(4, 14), cut=.02, hp=3000), a+36+18*g.random(), -27+6*g.random(), g.uniform(-.2, .7), -10)) for i in range(60)]; bed(a+34, a+56, 4000, 12000, -22, 8, [(0, 0), (.4, 1), (1, 0)]); [put('air', (K('cardFan%d' % (1+i % 2) if os.path.exists(KN+'cardFan1.ogg') else 'bookFlip%d' % (1+i % 3), semis=i-2, cut=.2), a+64+3.5*i, -15, .4-.2*i, -8)) for i in range(4)]; [chirp(a+86+6*i, [(0, h), (1, h)], .22, -22, .4-.1*i, -4, 0., i, 'air', (1., .3)) for i, h in enumerate((587, 440, 587))]; put('air', (V('Anvil/anvil' if os.path.exists(VC+'Anvil/anvil.wav') else 'Woodblock/wood_click_mp', semis=9, cut=.3), a+106, -12, -.3, -7))
def won():
    a = 492; war(a, 1., True); crash(a, 1.); bed(a-1, a+37, 350, 3600, -9, 11, [(0, .2), (.08, 1), (.75, .75), (1, 0)], 'crowd', -10); people(a, 34, 150, -20); [play(w, m, a, 34, g, .9, -5, 'brass', .3, .02) for w, m, g in (('tbn.sus', 'Bb2', -7), ('tbn.sus', 'F3', -7), ('hn.sus', 'D4', -8), ('hn.sus', 'F4', -8), ('tpt.sus', 'Bb4', -9))]; chord(a, 36, ('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'Bb4', 'D5'), -8, .05, .3); organ(a, 34, ('Bb2', 'F3', 'Bb3', 'D4'), -18)
    seven(a, up(OPEN, 0), -1., 3., 'tbg', (0, 2, 4, 6, 8, 10, 11)); groove(a, 12, -2., (0, 3, 6), (4,), True, False, False)
    b = 528; war(b, 0.); crash(b, -1); swoosh(b, 9, .3, -8); chord(b, 36, ('F1', 'F2', 'C3', 'A3', 'C4', 'F4', 'A4'), -8, .05, .3); [play(w, m, b, 34, g, .9, -5, 'brass', .3, .02) for w, m, g in (('tbn.sus', 'F2', -8), ('tbn.sus', 'C3', -8), ('hn.sus', 'A3', -8), ('hn.sus', 'F4', -8), ('tpt.sus', 'C5', -9))]; ost(b, b+36, ('F5', 'C5', 'A4', 'C5'), -11., 'vln.spic', 2., .2); harp_ = [harp(b+1.5*i, m, -9+.2*i, -.4+.06*i) for i, m in enumerate(('F3', 'A3', 'C4', 'F4', 'A4', 'C5', 'F5', 'A5', 'C6'))]; groove(b, 12, -3., (0, 3, 6, 10), (4,), True, False, False); [play('hn.stac', n, b+3*o, 3, -8, .9, -7, 'brass') for o, n in ((0, 'F4'), (2, 'C4'), (4, 'F4'), (6, 'E4'), (8, 'F4'), (10, 'A4'))]
    # out there nobody hears anything
    c = 564; stop(c-1.2, c, [(0, 0), (c, 0), (c+5, -14), (c+24, -45), (c+25, -80)]); boom(c, -5, 40, 2.2); organ(c, 34, ('A2', 'E3', 'A3', 'C#4', 'E4'), -15, -3, .8, .25); play('vln.sus', 'A5', c+4, 28, -15, .5, -3, rel=.6, att=.7); [chirp(c+q, [(0, h), (1, h)], .20, -27, .3, -8, 0., 0, 'air', (1.,)) for q, h in ((9, 2525), (24, 2475))]; heart(c+12, -13); swoosh(600, 2, .6, -14)
def love():
    a = 600; stop(a-1, a+1, [(0, 0), (a, 0), (a+8, -14), (a+30, -40), (a+31, -80)]); C = (('F2', 'C3', 'F3', 'A3'), ('D2', 'A2', 'D3', 'F3'), ('Bb1', 'F2', 'Bb2', 'D3'), ('C2', 'G2', 'C3', 'E3'))
    for b in range(5): c = C[(0, 0, 1, 2, 2)[b]]; [pno(a+12*b+3*i, c[(0, 1, 2, 3)[i]], 20, -13+(1 if i == 0 else 0), .42, -5, -.25+.12*i) for i in range(4)]
    [pno(a+12*i, n, 20, -6.5, .58, -4, .15) for i, n in enumerate(('C5', 'A4', 'C5', 'Bb4', 'C5'))]; chord(a, 58, ('F2', 'C3', 'A3', 'C4', 'F4', 'A4', 'C5'), -20, .8, .5); play('vc.sus', 'F3', a+24, 34, -13, .5, -5, att=.4); [put('air', (K('creak%d' % (1+i % 3), semis=-4+i, cut=.35), a+f, -21, -.2+.4*(i % 2), -10)) for i, f in enumerate((8, 23, 39, 54))]; swoosh(661, -3, .4, -13)
def loss():
    a = 660; stop(a-.6, a+1.5, [(0, 0), (a, 0), (a+10, -16), (a+34, -44), (a+35, -80)]); bed(a, a+50, 250, 1500, -21, 13, [(0, 0), (.2, .8), (.5, .4), (.75, 1), (1, .2)])
    for b, c in enumerate((('D2', 'A2', 'D3', 'F3'), ('D2', 'A2', 'D3', 'F3'), ('Bb1', 'F2', 'Bb2', 'D3'))): [pno(a+12*b+3*i, c[i], 24, -12-.8*b-(0 if i == 0 else 1), .38, -3, -.3+.08*i) for i in range(4)]                # the other hand has stopped
    pno(a+36, 'A1', 30, -14, .35, -2, -.3); [put('air', (K('creak%d' % (1+i % 3), semis=-7+2*i, cut=.45), a+f, -13, .35, -5)) for i, f in enumerate((9, 24, 40))]
def panic():
    a = 708; stop(a-1.5, a, [(0, 0), (a, 0), (a+4, -30), (a+5, -80)]); bed(a, 741, 35, 110, -10, 15, [(0, .4), (1, 1)]); [play('vln.trem', n, a, 32, g, .5, -6, att=.7) for n, g in (('D6', -19), ('Eb6', -19), ('A5', -21))]; play('cb.trem', 'D2', a, 32, -13, .6, -8, att=.4)
    for i, o in enumerate((0, 2, 4, 6, 8, 11)):                                              # a phone on old boards; it has the rhythm too
        for h in range(5): put('air', (K('ui/click3', semis=-14, cut=.03), a+o*3+.42*h, -11, .05, -12)); chirp(a+o*3, [(0, 172), (1, 168)], .085, -10, .05, -14, .02, i, 'air', (1., .8, .6, .5, .3))
    [put('air', (K('creak%d' % (1+i), semis=3-i, cut=.4), a+f, -13+i, (-.5, .5, -.4)[i], -4)) for i, f in enumerate((4, 14, 24))]; [heart(a+f, -7+i) for i, f in enumerate((12, 21, 28))]; stop(738, 739.5, [(0, 0), (738, 0), (741, -40), (742, -80)])
    s = 741; war(s, 2., True); [play(w, m, s, 9, g, .98, -5, 'str' if w[0] == 'v' else 'brass', .15) for w, m, g in (('vln.sus', 'D6', -5), ('vln.sus', 'Eb6', -5), ('vla.sus', 'Ab5', -7), ('tpt.sus', 'C#5', -7), ('tbn.sus', 'G#2', -6), ('tbn.sus', 'D3', -6))]; sax(s, 'Eb5', 9, -6, -.2, -4, .8); sax(s, 'D5', 9, -7, .3, -4, .8); guitar(s, 'D2', 16, -9); [(play('vln.spic', n, s+9+3*i, 2.4, -6, .98, -7), play('vln.spic', mm(n)-1, s+9+3*i, 2.4, -7, .98, -7)) for i, n in enumerate(('D6',)*5)]; stop(766.5, 767.6)
def snapp():
    a = 768; put('drum', (S('perc_snap', cut=.12), a+1, 1, 0, -2), (V('Claps/Clap_rr2', semis=7, cut=.05, hp=1200), a+1, -7, 0, -5)); boom(a+1.5, -7, 40, 2.); bed(a+2, 830, 3000, 14000, -23, 17, [(0, 0), (.25, .6), (.8, 1), (1, .7)]); CH = (('D2', 'D3', 'A3', 'D4', 'F4', 'A4', 'D5'), ('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'Bb4', 'D5'), ('F2', 'F3', 'C4', 'F4', 'A4', 'C5', 'F5'), ('C2', 'C3', 'G3', 'E4', 'G4', 'C5', 'E5'), ('G2', 'G2', 'D3', 'Bb3', 'D4', 'G4', 'Bb4'))
    for i, c in enumerate(CH): chord(a+3+12*i if i else a+3, 12 if i else 9, c, -14+1.4*i, .12, .4); pno(a+3+12*i if i else a+3, c[1], 14, -10, .6, -4)
    [play('hn.sus', n, a+3+o, d, -8+.03*o, .7, -5, 'brass', .2, .06) for o, n, d in ((0, 'D4', 8), (9, 'A3', 8), (18, 'D4', 8), (27, 'C4', 8), (36, 'D4', 9), (45, 'F4', 6), (51, 'E4', 6))]; [war(a+f, -7+i) for i, f in enumerate((21, 33, 45, 51, 57))]; swoosh(828, 0, 1.2, -5); tomrun(816, 'hmml', -6)
def hole():
    a = 828; war(a, 1., True); crash(a, 0.)
    for i, (c, b) in enumerate(((('D4', 'F4', 'A4', 'D5'), 'D2'), (('Bb3', 'D4', 'F4', 'D5'), 'Bb1'), (('F4', 'A4', 'C5', 'F5'), 'F2'), (('E4', 'A4', 'C#5', 'E5'), 'A2'))):
        f = a+24*i; d = 24 if i < 3 else 11; organ(f, d-1, (b,)+c, -7+.8*i, -4, .25); bari(f, mm(b)-0, d-2, -7+.5*i); [play(w, mm(b)+k, f, d-1, g+.5*i, .98, -6, 'brass', .15, .01) for w, k, g in (('tba.sus', 0, -5), ('tbn.sus', 12, -5), ('tbn.sus', 19, -6), ('hn.sus', 24, -7))]; guitar(f, mm(b)-0 if mm(b) > 37 else mm(b)+12, d-2, -11+.5*i); war(f, .5+.4*i, i == 3); war(f+12, -2+.4*i) if i < 3 else None; [war(f+3*o, -5+.4*i) for o in (3, 5, 6) if 3*o < d]
    ost(a, 911, ('D5', 'A4', 'F5', 'A4'), -10., 'vln.spic', 2., .12); ost(a, 911, ('D4', 'A3', 'F4', 'A3'), -10., 'vla.spic', 2., .12); arpk(a, ('D5', 'F5', 'A5', 'D6'), 27, -20, 3000, None, .25, 1.4, .8); [snare(888+1.5*i, -16+.8*i, i) for i in range(15)]
    for k in range(4): chirp(a, [(0, 55*2**k), (1, 55*2**(k+1.6))], 3.46, -17-2*abs(k-1), 0, -8, .001, k, 'air', (1., .6, .4))
    bed(a, 912, 60, 900, -14, 19, [(0, .2), (1, 1)]); chirp(903, [(0, 700), (.2, 1700), (1, 1250)], .22, -8, .1, -5, .012, 6, 'lead'); stop(911, 911.9, [(0, 0), (911, 0), (913, -26), (922, -60), (923, -90)])
def dark():
    a = 912; g = np.random.default_rng(3); heart(918, -10)
    fl = lambda f, x, p: put('air', (K('cloth%d' % (1+int(g.integers(4))), semis=6+4*g.random(), cut=.07, fade=.05), f, x, p, -6)); [fl(f, -11, 0.) for f in (921, 927)]
    for i, (f, n) in enumerate(zip((924, 936, 946, 954, 960, 965, 969), up(LIGHT, 24))): pno(f, n, 26 if i < 3 else 14, -8+.7*i, .5+.06*i, -3, .1); i > 2 and play('vln.spic', n, f, 2, -14+i, .7, -5); i > 1 and pno(f, n-12, 12, -12+.8*i, .5, -4)
    n = 460; u = g.random(n)**.36; [fl(934+37*q, -31+17*q+3*g.random(), float(g.uniform(-.9, .9))) for q in u]; chord(936, 35, ('D2', 'A2', 'D3', 'A3', 'D4', 'F#4', 'A4'), -13, 1.2, .1); swoosh(972, 0, 1.4, -4); put('air', (swell(CYM2 if 'CYM2' in globals() else VC+'Suspended Cymbal 1/susCymb1_cresc_2s.wav', 1.5, .1), 971.5, -7, 0, -10)); bed(940, 972, 500, 9000, -14, 21, [(0, 0), (.6, .3), (1, 1)]); tomrun(960, 'hhmmllll', -9, 1.5); stop(970.8, 972)
def bang():
    a = 972; war(a, 3., True); crash(a, 2.); timp(a, 'D', 3); W = 'tbsghpkv'
    seven(a, LIGHT, 2.2, who=W); seven(1032, LIGHT, 2.8, who=W); [groove(x, 16, .5, (0, 3, 6, 8, 11, 14), (4, 12), True, True, True, snare, -1.) for x in (a, 1032)]; [war(x+3*o, -1.5) for x in (a, 1032) for o in (6, 11, 14)]
    organ(a, 47, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4'), -10); organ(1032, 47, ('G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -10); chord(a, 48, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -7, .03, .2); chord(1032, 48, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -7, .03, .2); guitar(a, 'D2', 46, -14); guitar(1032, 'G2', 46, -14); ost(a, 1080, ('D5', 'F#5', 'A5', 'F#5', 'D5', 'A4', 'E5', 'C#5'), -11., 'vln.spic'); arpk(a, ('D4', 'A4', 'D5', 'F#5'), 36, -18, 3400)
    b = 1020; seven(b, ('A2', 'B2', 'C#3', 'D3'), 1.5, who='tbgh', B=(0, 1, 2, 3)); tomrun(b, 'hmll', -3); [snare(b+1.5*i, -10+.9*i, i) for i in range(8)]; crash(1032, 1.); war(1032, 2., True); people(a, 100, 220, -24)
    # the last word: one chord, and the three dots of the mark
    e = 1080; stop(e-1.2, e, [(0, 0), (e, 0), (e+8, -12), (e+40, -50), (e+41, -90)]); war(e, 2., True); crash(e, 0.); D_ = ('D1', 'D2', 'A2', 'D3', 'F#3', 'A3', 'D4'); chord(e, 32, ('D2', 'A2', 'D3', 'A3', 'D4', 'F#4', 'A4'), -8, .02, 1.); organ(e, 28, ('D2', 'A3', 'D4', 'F#4'), -13, -3, 1.2); [play(w, m, e, 20, g, .9, -4, 'brass', .8, .02) for w, m, g in (('tbn.sus', 'D3', -8), ('tbn.sus', 'A3', -8), ('hn.sus', 'D4', -8), ('hn.sus', 'F#4', -8))]; sax(e, 'A4', 18, -9, .1, -3, .12, 'sax'); guitar(e, 'D2', 20, -14); [chime(e+6*i+3, n, -5, (-.2, 0, .2)[i]) for i, n in enumerate(('A5', 'D6', 'F#6'))]; [tick(e+12*i, -17, i % 2) for i in range(1, 4)]; put('air', (K('cloth2', semis=7, cut=.1), 1119, -15, .2, -4))
RIDE = ((0, -5.), (60, -3.), (106, -2.), (119, -1.), (120, 0.), (600, 0.), (601, -1.), (659, -1.), (662, -3.), (706, -3.), (709, -.5), (768, 0.), (912, 0.), (916, 0.), (971, 0.), (972, 1.), (END, 1.))
def film(): [f() for f in (wing, storm, under, duck, weird, work, won, love, loss, panic, snapp, hole, dark, bang)]; stop(END-12, END-.5, [(0, 0), (END-18, 0), (END-.5, -60), (END, -90)])                       # the ring dies before the watch ticks again
if __name__ == '__main__': write(film, END, RIDE, gains=dict(piano=1.5, sub=-2, bed=-1, crowd=-2, guitar=-1.5, synth=-1, organ=0, sax=2, lead=0, brass=1, str=-2, air=-1), room=(-2.5, 1.8), loud=-13.5)
