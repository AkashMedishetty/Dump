"""The sound of "Plan B is a plan.": 102.9 bpm, G major. One glass is hit: ting. Then a slow waltz for furniture: marimba and pizzicato, the chairs are the brushes, all in step. The door clicks on the one, and the rain comes in, thousands of recorded taps.
python ten/planb/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
Q = 3.5; FC = 'Finger Cymbals/'; import glob
FCS = [os.path.basename(p)[:-4] for p in sorted(glob.glob('/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/Finger Cymbals/*.wav'))[:5]]
def ting(f, m, g=-4., pan=0., d=16): play('glock', m, f, d, g, .85, -4, 'tone', 1.2, pan=pan); put('cups', (V(FC+FCS[0], semis=2, cut=.9, fade=.6, hp=2500), f, g-9, pan, -5), (P('Triangle6-HitFM_v2_rr1_Sum', semis=-2, cut=.5, fade=.35), f, g-10, pan, -6), (K('chipLay1', semis=7, cut=.05), f, g-6, pan, -10))
def glass(f, m, g=-8., pan=0.): put('cups', (tone('glock', midi(m), .16, .8, .1), f, g-2, pan, -9), (P('Triangle6-HitFM_v2_rr2_Sum', semis=-4, cut=.10), f, g-9, pan, -10), (K('chipLay2', semis=5, cut=.05), f, g-2, pan, -11))
def wood(f, g=-8., st=0, pan=0.): put('chair', (V('Cajon/Cajon_hit3_mp_rr%d' % (1+int(f) % 2), semis=st, cut=.12), f, g, pan, -11), (K('bookPlace1', semis=st-2, cut=.12), f, g-4, pan, -11), (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=st-7, cut=.07), f, g-6, pan, -11))
def creak(f, g=-10., st=3, pan=0., cut=.3): put('chair', (K('creak%d' % (1+int(f) % 3), semis=st, cut=cut, fade=.15), f, g, pan, -11))
def land(f, g=-5.):
    """Ten chairs come down on grass at the same moment: soft, wooden, together."""
    put('drum', (V('Cajon/Cajon_hit1_f_rr1', semis=-2, cut=.18), f, g, 0, -10), (K('cloth4', semis=-3, cut=.16, fade=.08), f, g-3, 0, -11)); [wood(f+.12*i, g-5-.4*i, (0, 2, -1, 3)[i], (-.5, .5, -.25, .3)[i]) for i in range(4)]
def waltz(a, root, ch, tune, g=0., n=3, w=2):
    """One bar in three: bass on the one, plucked chord on two and three; tune in eighths (7 frames)."""
    bass(a, ((0, root, 5),), -2+g); [[play('vln.pizz' if j else 'vc.pizz', m, a+14*k, 2.5, -10+g-(1.5 if k == 2 else 0), .7, -9) for j, m in enumerate(ch)] for k in (1, 2) if k < n]; [keys(a+14*k, ch, 3, -15+g, .5, -9) for k in (1, 2) if k < n]
    for i, m in tune: mar(a+7*i, m, -4+g, 6); w > 1 and play('glock', midi(m)+12, a+7*i, 5, -13+g, .7, -6, 'tone', .5, pan=.25); w > 2 and play('vln.pizz', midi(m), a+7*i, 3, -10+g, .75, -8)
def rain_(a, b, n, shape, g=-19., lp=0.):
    r = R.r; C = [K('chipLay%d' % k, semis=s, cut=.03, fade=.02, hp=1500, lp=lp) for k in (1, 2, 3) for s in (4, 8, 12)]+[T(t, .83, semis=s, cut=.04, fade=.02) if False else K('cardPlace%d' % k, semis=s+5, cut=.035, fade=.02, hp=900, lp=lp) for k in (1, 2, 3) for s, t in ((0, 0), (4, 0), (7, 0))]+[V('Woodblock/wood_click_mp', semis=s, cut=.03, fade=.02, hp=700, lp=lp) for s in (-9, -5, 2)]
    for f in r.uniform(a, b, n):
        p = shape(f)
        if r.random() < p: put('hat', (C[int(r.integers(len(C)))], float(f), g+float(r.normal(0, 3.2)), float(r.uniform(-.95, .95)), -15))
def film():
    band.tempo(Q); r = R.r
    # ------------------------------------------------ 704 = -24 .. 0 a table in the evening: the glasses chat a little
    for f, m, g, p in ((706, 'D6', -17, -.5), (712, 'B5', -18, .4), (717, 'G6', -19, -.2), (722, 'D6', -17, .5), (3, 'B5', -18, -.4), (8, 'G6', -17, .3)): glass(f, m, g, p)
    [harp(f, m, -12, p) for f, m, p in ((707, 'G4', -.4), (714, 'D5', .2), (721, 'B4', -.2), (0, 'G5', .3), (7, 'D5', -.2))]; play('vc.pizz', 'G2', 714, 4, -10, .6, -9); play('vc.pizz', 'D3', 0, 4, -10, .6, -9)
    stop(12.4, 13.4, [(0, 0), (13, 0), (14, -20), (18, -60)])
    ting(14, 'D7', -1, .15); play('marimba', 'D6', 14, 8, -8, .8, -5, 'tone', .6); [glass(16+2.3*i, m, -22-1.5*i, .3) for i, m in enumerate(('B6', 'G6', 'D7'))]
    [play(w, m, 28, 7, g, .6, -7, 'brass', .12, .02) for w, m, g in (('tbn.sus', 'B2', -10), ('hn.sus', 'B2', -13))]; play('cb.pizz', 'B1', 28, 4, -8, .7, -10)           # hm
    [glass(40+.9*i, m, -12+.5*i, -.6+.15*i) for i, m in enumerate(('G5', 'A5', 'B5', 'D6', 'E6', 'G6', 'A6', 'B6'))]; whoosh(56, .3, -8, 1, -.4, tail=.18)
    # ------------------------------------------------ 56 everybody turns round
    [(wood(67+1.1*o+.4*s, -8, o, -.6+1.2*s), creak(68+1.1*o+.4*s, -15, 4+o, -.6+1.2*s, .25)) for o in range(5) for s in (0, 1)]; creak(74, -8, -1, 0, .5); wood(81, -7, -3)
    [play(w, m, 70, 42, g, .4, -5, rel=.5, att=.9) for w, m, g in (('cb.sus', 'D2', -16), ('vc.trem', 'D3', -21), ('vla.trem', 'G#3', -23))]; put('drum', (S('drum_bass_soft', semis=-7, cut=1.3, fade=.9), 88, -9, -.3, -3), (S('drum_bass_soft', semis=-10, cut=1.4, fade=.9), 95, -11, .2, -3), (P('BDrumNewhit_v3_rr1_Sum', semis=-6, cut=1., fade=.7), 90, -14, 0, -4))
    ting(98, 'D7', -16, .3, 8)
    [play(w, m, f, d, -7, .8, -9) for f, m, d in ((112, 'D3', 3), (119, 'G3', 4)) for w in ('vc.pizz', 'cb.pizz')]; [mar(f, m, -5) for f, m in ((112, 'D5'), (119, 'G5'))]
    [wood(113+1.0*o+.4*s, -10, 3+o, -.6+1.2*s) for o in range(5) for s in (0, 1)]; [play('vln.pizz', m, f, 2, -12, .6, -9) for f, m in ((126, 'A3'), (133, 'C4'))]; [harp(f, m, -10, .2) for f, m in ((126, 'D5'), (129.5, 'E5'), (133, 'F#5'), (136.5, 'A5'))]
    # ------------------------------------------------ 140 the hats, one, two, three, four; knives and forks; the cloth
    GC, EM, CC, D7, AM = ('B3', 'D4', 'G4'), ('B3', 'E4', 'G4'), ('C4', 'E4', 'G4'), ('C4', 'D4', 'F#4'), ('C4', 'E4', 'A4')
    waltz(140, 'G1', GC, ((0, 'D5'), (2, 'G5'), (3, 'A5'), (4, 'B5'), (5, 'A5')), -1, w=1)
    [(glass(147+7*i, m, -5, -.4+.25*i), ting(147+7*i, m, -13, -.4+.25*i, 6)) for i, m in enumerate(('B5', 'D6', 'G6', 'B6'))]
    [(put('click', (K('metalClick', semis=5+i % 4, cut=.06, hp=1200), 152+1.0*i, -14, -.6*(-1)**i, -10), (K('knifeSlice', semis=7, cut=.07, fade=.04), 152+1.0*i, -18, -.6*(-1)**i, -11))) for i in range(20)]
    put('rattle', (K('cloth2', semis=2, cut=.35, fade=.15), 169, -5, 0, -10), (K('clothBelt', semis=1, cut=.12), 172.5, -2, 0, -9)); [play('vln.pizz', m, 175+1.75*i, 2, -11, .7, -8) for i, m in enumerate(('D5', 'E5', 'F#5', 'A5'))]; whoosh(182, .35, -14, 5, 0, tail=.3)
    # ------------------------------------------------ 182 they go. In step.
    waltz(182, 'E1', EM, ((0, 'B5'), (2, 'G5'), (4, 'E5'), (5, 'F#5')), 0, w=3); waltz(224, 'C2', CC, ((0, 'G5'), (2, 'E5'), (4, 'C5'), (5, 'D5')), 0, w=3); [land(182+14*i, -4-(1 if i % 3 else 0)) for i in range(5)]; [put('rattle', (K('cloth%d' % (1+i % 4), semis=-4, cut=.4, fade=.25, lp=2500), 184+14*i, -15, .3, -11)) for i in range(4)]
    [snap(f, -13, i) for i, f in enumerate((196, 210, 238, 252))]
    # 245 on the table: glasses, close; the bulbs are reeled in
    waltz(266, 'D2', D7, ((0, 'A5'), (1, 'B5'), (2, 'C6'), (3, 'B5'), (4, 'A5'), (5, 'F#5')), .5, w=3); [land(252+14*i, -13) for i in range(3)]; [glass(247+4.67*i, ('B6', 'D7', 'G6', 'A6')[i % 4], -20+rnd(1.5), rnd(.7)) for i in range(9)]; [put('click', (K('metalLatch', semis=9, cut=.03, hp=1500), 246+1.75*i, -20, .5*(-1)**i, -12)) for i in range(23)]; pad(245, 40, [('vla.sus', 'F#4'), ('vln.sus', 'A4'), ('vc.sus', 'D3')], -19, .8, .3)
    # 287 up the steps
    waltz(308, 'G1', GC, ((0, 'G5'), (2, 'B5'), (4, 'D6'), (5, 'B5')), 1, w=3); [land(294+14*i, -8+(2 if i > 1 else 0)) for i in range(4)]; [wood(294+14*i+.8, -8, 5+i % 2, .3*(-1)**i) for i in range(4)]; harp(296, 'D5', -9); harp(301, 'G5', -9)
    # ------------------------------------------------ 350 the last one. The door.
    waltz(350, 'C2', AM, ((0, 'C6'), (2, 'A5'), (4, 'F#5'),), .5, w=2); [wood(f, -2, s) for f, s in ((350, 2), (364, 4), (378, 6))]; creak(374, -12, -3, .2, .5); [play('vln.trem', m, 372, 17, -22, .5, -5, rel=.05, att=.5) for m in ('F#5', 'A5')]
    stop(390.4, 391.4, [(0, 0), (391, 0), (393, -14), (400, -50)])
    put('chair', (K('metalLatch', semis=-1), 392, 5, 0, -9), (K('doorClose_1', semis=2, cut=.4, fade=.2), 392, 1, 0, -8), (K('metalClick', semis=-2, cut=.08), 392, 1, 0, -9)); kick(392, -2)
    # 393 the sky opens
    lv = lambda f: float(np.interp(f, (392, 394, 400, 434, 517, 521, 560, 600, 660, 690), (0, 1, 1, .95, 1, .55, .5, .33, .12, 0))); rain_(392, 694, 9000, lv, -16.5)
    for f0, st, g in ((395, 0, -15), (440, -2, -16), (486, 1, -15)): put('air', (S('ambi_sauna', semis=st, cut=2.3, fade=1.0, hp=300), f0, g, .3*(-1)**int(f0), -9))
    put('drum', (S('drum_bass_soft', semis=-8, cut=1.6, fade=1.2), 396, 0, -.2, -3), (P('BDrumNewhit_v5_rr1_Sum', semis=-7, cut=1.2, fade=.9), 399, -4, .2, -3)); [mput('tabla', T(('te1', 'na_s', 'tas1', 'te2')[i % 4], cut=.06), float(393+r.random()*122), -20+4*float(r.random()), rnd(.9), -10) for i in range(150)]
    keys(403, ('C3', 'G3', 'E4', 'B4'), 26, -8, .5, -6); [harp(f, m, -8, p) for f, m, p in ((406, 'E5', -.3), (413, 'G5', .1), (420, 'B5', .3), (427, 'D6', .1))]; pad(400, 34, [('cb.sus', 'C2'), ('vc.sus', 'G3'), ('vla.sus', 'E4'), ('vln.sus', 'B4')], -15, .8, .6)
    # ------------------------------------------------ 434 one chair. Almost nothing: rain on a cushion, and a cello
    for i in range(26): f = 436+3.1*i+rnd(1.); put('chair', (K('dropLeather', semis=9+rnd(3), cut=.05, fade=.03), f, -13+rnd(3), rnd(.15), -13))
    [play('vc.sus', m, a, d, g, .5, -4, rel=.35, att=.12) for m, a, d, g in (('D3', 448, 13, -9), ('E3', 462, 11, -10), ('D3', 474, 16, -11))]; [(creak(f, -6, st, 0, .28), wood(f+5, -9, st)) for f, st in ((466, 3), (475, 5), (487, 1))]; play('vln.pizz', 'G5', 497, 3, -9, .7, -7); creak(495, -13, -4, .2, .5); ting(496, 'B6', -17, .1, 8)
    [wood(f, -3, s) for f, s in ((504, 0), (518, 2))]; [play('vc.pizz', m, f, 3, -6, .8, -9) for f, m in ((504, 'D3'), (518, 'F#3'))]; [play('cb.pizz', m, f, 3, -7, .8, -10) for f, m in ((504, 'D2'), (518, 'D2'))]
    # ------------------------------------------------ 518 on the mat. It shakes itself.
    put('chair', (K('cloth4', semis=-4, cut=.2), 532, 0, 0, -9), (K('bookPlace2', semis=-3, cut=.18), 532, 0, 0, -9)); wood(532, 0, 0); play('cb.pizz', 'G1', 532, 5, -5, .85, -10)
    [(wood(540+2*i, -7+(1 if i < 3 else -2*(i-2)), 3*(i % 2), .3*(-1)**i), put('rattle', (K('cloth%d' % (1+i % 4), semis=6, cut=.09, fade=.05), 540+2*i, -5, .3*(-1)**i, -10))) for i in range(6)]; riffle([(541+13*u, rnd(.9), 40.) for u in r.random(120)], -13, 6., 40., 'cards', -9); wood(554, -7, 5); put('chair', (K('metalLatch', semis=1, cut=.12), 542, -6, .3, -9))
    # ------------------------------------------------ 560 the mark: three notes, and the room is warm
    [(marh(f, m, -5), chime(f, m, -8, 0, 1.3)) for f, m in ((560, 'G5'), (567, 'B5'), (574, 'D6'))]; run(577, 1.75, ('E5', 'G5', 'A5', 'B5', 'D6', 'E6', 'G6'), -11, harp, .3)
    waltz(560, 'G1', GC, (), -3, w=1); waltz(602, 'C2', CC, ((2, 'E5'), (4, 'G5')), -4, w=1); chord(588, 84, ('C2', 'C3', 'G3', 'E4', 'G4', 'B4', 'D5'), -13, .9, 1.)
    # 614 the question; the button
    [harp(614+3.5*i, m, -7, -.3+.2*i) for i, m in enumerate(('D5', 'G5', 'B5'))]; pop(626, 7, -6); marh(626, 'D6', -8); put('click', (K('ui/switch7', cut=.08), 644, -3, 0, -10), (K('metalClick', semis=7, cut=.06), 644, -12, .1, -10)); marh(646, 'B5', -6); marh(649.5, 'G6', -5); bass(644, ((0, 'G1', 8),), -5); keys(644, ('G2', 'D3', 'B3', 'G4', 'A4'), 40, -12, .5, -6)
    # 676 the sun is back
    [harp(676+3.5*i, m, -8, -.4+.12*i) for i, m in enumerate(('G4', 'B4', 'D5', 'G5', 'B5', 'D6', 'G6'))]; pad(674, 34, [('vc.sus', 'G3'), ('vla.sus', 'D4'), ('vln.sus', 'B4')], -17, .8, .7); [glass(f, m, -16, p) for f, m, p in ((680, 'G6', .4), (687, 'D7', -.4), (697, 'B6', .2))]
RIDE = ((0, 1), (13, 2), (40, 2), (56, 0), (70, -1), (108, 0), (112, 1), (140, 2), (182, 1.5), (287, 1.5), (350, 1.5), (380, 0), (391, 0), (392, 4.5), (425, 4), (434, 2.5), (440, 3), (517, 3), (519, 1), (532, 2.5), (556, 1), (560, 1), (614, 0), (676, 0), (704, 1), (728, 1))          # frame, dB
if __name__ == '__main__': from ten.planb.edit import END; write(film, END, RIDE, loud=-13.5)
