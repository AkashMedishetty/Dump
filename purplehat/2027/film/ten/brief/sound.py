"""The sound of "Five lines.": 120 beats a minute, 3 frames to a sixteenth, A major. A printing shop as a rhythm section: type that rains, a stick, number wheels, a brass weight, the press; walking bass, marimba, hand chimes.
python ten/brief/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
Q = 3.
def lead(f, g=0., st=0., pan=0., k=0):
    """One sort of type metal set down: short, heavy, dull."""
    put('click', (K('metalClick', semis=-4+st, cut=.07), f, g, pan, -11), (K('chipLay%d' % (1+k % 3), semis=-5+st, cut=.05), f, g-4, pan, -12), (K('ui/switch%d' % (3+k % 5), semis=-6+st, cut=.05), f, g-6, pan, -12))
def stamp(f, m, g=0.):
    """The line meets the card: iron, paper, floor; and one clear note."""
    put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-3, cut=.26), f, g, 0, -10), (P('BDrumNewhit_v6_rr1_Sum', cut=.32), f, g+1, 0, -12)); put('chair', (K('metalLatch', semis=-7), f, g-3, .1, -9), (K('bookPlace1', semis=-4), f, g-1, 0, -10), (V('Anvil/Anvil_Hit1_v2_rr1_Mid', semis=-2, cut=.20, fade=.14), f, g-13, 0, -7)); chime(f, m, g-4, 0, 1.4); play('cb.pizz', 'A1', f, 6, g-2, .95, -13); put('cards', (K('cardSlide2', semis=-3, cut=.14, fade=.07), f+3, g-9, 0, -12)); whoosh(f+7, .22, g-13, 5, 0, tail=.2)
def shop(a, n=16, g=0.):
    """The groove: a treadle press going round."""
    for i in range(n):
        f = a+Q*i
        if i in (0, 8, 11): kick(f, -3+g-(0 if i != 11 else 3))
        if i in (4, 12): snap(f, -4+g, i); put('chair', (K('metalLatch', semis=5, cut=.06), f, -11+g, .2, -11))
        mput('hat', K('ui/click%d' % (1+i % 5), semis=5, cut=.03, hp=2500), f+rnd(.05), -11+g+(3 if i % 4 == 2 else 0), .3*(-1)**i, -16)
def film():
    band.tempo(3.); r = R.r; A6 = ('A3', 'C#4', 'E4', 'F#4'); D7 = ('A3', 'D4', 'F#4', 'C#5'); E7 = ('G#3', 'D4', 'E4', 'B4')
    # 0 the case: send us five lines, struck like type
    for i, f in enumerate((4, 9, 13, 18)): key(f, 2, i); lead(f, -1, i); mar(f, ('A4', 'C#5', 'E5', 'A5')[i], -4)
    bass(0, ((0, 'A1', 4), (4, 'C#2', 3), (8, 'E2', 3), (12, 'F#2', 2), (14, 'G#2', 2)), -2); [snap(f, -6, i) for i, f in enumerate((12, 36))]
    for f, n, g in ((12, 26, -13), (24, 46, -8), (36, 70, -5)): riffle([(f+1+7*r.random()**.8, rnd(.8), 50.) for _ in range(n)], g, 3., 50., 'rattle', -13); put('drum', (V('Cajon/Cajon_hit3_mp_rr1', semis=-4, cut=.15), f, g+3, 0, -11)); [lead(f+6.5+rnd(1.5), g-2, rnd(3), rnd(.6), k) for k in range(7)]
    whoosh(47.5, .45, -7, 3, 0, tail=.12)
    # 48 why: the rain
    shop(48, 16, -2); bass(48, ((0, 'A1', 4), (3, 'A1', 2), (6, 'C#2', 3), (10, 'E2', 2), (12, 'F#2', 3), (14, 'E2', 2)), 0); riffle([(46+18*r.random(), rnd(.9), 50.) for _ in range(60)], -9, 2., 50., 'rattle', -13)
    for i, f in enumerate((51, 54, 57, 60)): lead(f, 2, 2*i, -.1, i); mar(f, ('E4', 'A4', 'C#5', 'E5')[i], -3)
    whoosh(70, .3, -7, 2, -.3, tail=.05); stamp(72, 'A4', 1); [marh(f, m, -6) for f, m in ((78, 'C#5'), (84, 'E5'))]; whoosh(95, .3, -9, 5, .3, tail=.15)
    # 96 for whom: feet, hundreds of small feet
    shop(96); bass(96, ((0, 'F#1', 4), (3, 'F#1', 2), (6, 'A1', 3), (8, 'B1', 3), (12, 'C#2', 2), (14, 'D2', 2)), 1); riffle([(96+14*u, .8*(1-u)*(.4+.6*r.random()), 50.) for u in r.random(150)**.8], -6, 4., 50., 'rattle', -13); [tap(96+2.8*i, -4+.6*i, i) for i in range(5)]; put('chair', (K('metalLatch', semis=-3), 110, 0, .2, -9), (K('chop', semis=-4), 110, -2, .2, -10)); lead(110.3, 0, -4)
    [mar(f, m, -5) for f, m in ((99, 'F#4'), (102, 'A4'), (105, 'C#5'), (108, 'F#5'))]; whoosh(118, .3, -7, 2, -.3, tail=.05); stamp(120, 'C#5', 1); [marh(f, m, -6) for f, m in ((126, 'E5'), (129, 'F#5'), (132, 'A5'))]; whoosh(143, .3, -9, 5, .3, tail=.15)
    # 144 when: six wheels, six clicks
    shop(144); bass(144, ((0, 'D2', 4), (3, 'D2', 2), (6, 'F#2', 3), (8, 'E2', 3), (12, 'E2', 2), (14, 'G#1', 2)), 1)
    for i, f in enumerate((147, 150, 153, 156, 158, 160)): rip(f-3.4, f-.3, -12, .4*(i-2.5)/2.5, 4); put('click', (K('metalLatch', semis=2+i, cut=.08), f, 1, .3*(i-2.5)/2.5, -9), (K('ui/switch4', semis=1+i), f, 0, .3*(i-2.5)/2.5, -9)); mar(f, ('A4', 'B4', 'C#5', 'E5', 'F#5', 'A5')[i], -4)
    whoosh(166, .3, -7, 2, -.3, tail=.05); stamp(168, 'D5', 1); [marh(f, m, -6) for f, m in ((174, 'F#5'), (180, 'A5'), (183, 'B5'))]; whoosh(191, .25, -11, 5, 0, tail=.1)
    # 192 where: stamped at once, then the pin
    shop(192); bass(192, ((0, 'B1', 4), (3, 'B1', 2), (6, 'D2', 3), (8, 'E2', 3), (12, 'E2', 2), (14, 'G#2', 2)), 1); stamp(202, 'E5', 1); by(212, -8, 6, .3); put('air', (S('perc_swoosh', semis=9), 214, -9, .3, -13)); put('click', (K('knifeSlice2', semis=2, cut=.16, fade=.08), 216, 0, .25, -9), (K('chop', semis=6, cut=.07), 216, 0, .25, -10)); mput('tone', V('Flexatone/Flexatone_v1_rr1', semis=2, cut=.8, fade=.5) if False else tone('glock', midi('B5'), .3, .8, .3), 216, -6, .25, -6)
    for i in range(9): f = 217.8+1.8*i; play('vc.pizz', 'E4' if i % 2 else 'F4', f, 1.2, -8-1.4*i, .6, -10); put('click', (K('ui/click2', semis=4, cut=.04), f, -9-1.3*i, .25, -11))
    whoosh(239, .3, -9, 5, .3, tail=.15)
    # 240 roughly how much: too far, back, rest
    shop(240); bass(240, ((0, 'D2', 4), (3, 'D2', 2), (6, 'C#2', 3), (8, 'B1', 3), (12, 'E2', 2), (14, 'E2', 2)), 1); put('rattle', (K('drawKnife1', semis=-5, cut=.40, fade=.2), 240, -5, -.4, -10), (K('drawKnife2', semis=-8, cut=.25, fade=.12), 249, -8, .3, -10)); rip(240, 248, -12, .1, 5); put('click', (K('metalLatch', semis=-4), 248.5, -1, .4, -9), (K('metalClick', semis=-7), 258, -4, .1, -9)); run(240, 1.1, ('A4', 'B4', 'C#5', 'D5', 'E5', 'F#5', 'G#5', 'A5'), -7, up=.3); run(249.5, 1.6, ('G#5', 'F#5', 'E5'), -7); mar(258, 'C#5', -5)
    whoosh(262, .3, -7, 2, -.3, tail=.05); stamp(264, 'F#5', 2); [marh(f, m, -6) for f, m in ((270, 'E5'), (273, 'F#5'), (276, 'A5'), (282, 'C#6'))]; whoosh(287, .35, -8, 1, 0, tail=.1)
    # 288 the press: tock, tock, tock
    pad(288, 24, (('cb.trem', 'E1'), ('vc.trem', 'E3'), ('vla.trem', 'B3'), ('vln.trem', 'D4')), -13, .3, .05)
    for i, f in enumerate((293, 299, 305)): clack(f, -5+2*i, -5-i, 0, 0, True); put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-7-i, cut=.3), f, -4+2*i, 0, -10)); play('cb.spic', 'E2', f, 2, -5+i, .85, -13); put('chair', (K('creak2', semis=-4+i, cut=.25, fade=.1), f-3, -9, .3, -9))
    roll(300, 312, -26, -14, 1.5); band.stop(309.8, 311.4, [(0, 0), (310, 0), (311.6, -22), (316, -60)]); slap(312, 2, -4); hitall(312, 'A1', 'C#5', 0); timp(312, 'A', 1); put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-8, cut=.5, fade=.3), 312, 2, 0, -8)); put('chair', (V('Anvil/Anvil_Hit1_v2_rr1_Mid', semis=-7, cut=.6, fade=.4), 312, -7, 0, -4), (K('metalPot1', semis=-9, cut=.7, fade=.4), 312, -9, 0, -4))
    for i, f in enumerate((318, 321, 324, 328, 334)): key(f, 0, i); lead(f, -4, i); play('vc.pizz' if i < 3 else 'vln.pizz', ('E4', 'A4', 'C#5', 'E5', 'A5')[i], f, 2.4, -4, .8, -9)
    whoosh(323, .4, -8, 0, 0, tail=.3); chord(312, 40, ('A1', 'A2', 'E3', 'C#4', 'E4', 'A4', 'C#5'), -13, .1, .4); [snap(f, -9, i) for i, f in enumerate((336, 348))]
    # 352 card, envelope, stamp
    put('cards', (K('cardSlide5', semis=-4, cut=.5, fade=.1), 356, 0, 0, -11), (K('cardSlide1', semis=-7, cut=.4, fade=.1), 359, -3, .1, -11)); put('cards', (K('cardPlace2', semis=-3, cut=.1), 367, -2, 0, -10)); put('cards', (K('bookFlip2', semis=2, cut=.2, fade=.1), 373, 0, 0, -10), (K('cardPlace1', semis=-2, cut=.12), 378.5, 0, 0, -10)); put('cards', (K('bookFlip1', semis=-1, cut=.3, fade=.12), 383, 0, 0, -10)); whoosh(388, .25, -9, 4, 0, tail=.2); flap_ = put('cards', (K('bookPlace1', semis=2, cut=.12), 391.5, -2, 0, -10))
    [mar(f, m, -6) for f, m in ((360, 'A4'), (366, 'C#5'), (372, 'E5'), (378, 'F#5'), (384, 'G#5'))]; bass(360, ((0, 'E2', 3), (4, 'E2', 3), (8, 'G#1', 3)), -2); whoosh(395, .2, -8, 1, .2, tail=.05); slap(396, 1, -3, .2); put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-3, cut=.25), 396, 1, .15, -10), (P('BDrumNewhit_v6_rr1_Sum', cut=.3), 396, 0, 0, -12)); put('chair', (K('metalLatch', semis=-5), 396, -2, .2, -9)); hitall(396, 'A1', 'E5', -3); whoosh(403, .25, -13, 5, .2, tail=.2)
    # the mark in the sun
    chord(396, 48, ('A1', 'A2', 'E3', 'C#4', 'F#4', 'A4', 'E5'), -13, .3, .6); [chime(f, m, g, p, 2.) for f, m, g, p in ((408, 'A5', -4, -.2), (411, 'C#6', -5, 0), (414, 'E6', -6, .2))]; [snap(f, -10, i) for i, f in enumerate((420, 432, 456, 468, 492, 504))]
    for a, L in ((420, ('A4', None, 'C#5', 'E5', None, 'F#5', 'E5', None)), (468, ('D5', None, 'F#5', 'A5', None, 'G#5', 'F#5', None)), (492, ('C#5', None, 'E5', 'A5', None, 'B5', 'A5', None))): [mar(a+Q*i, m, -9) for i, m in enumerate(L) if m]
    bass(420, ((0, 'F#1', 6), (8, 'D2', 6)), -3); bass(468, ((0, 'D2', 6), (8, 'A1', 6), (16, 'E2', 6)), -3); chord(444, 78, ('D2', 'D3', 'A3', 'F#4', 'A4', 'C#5', 'E5'), -15, .5, .5)
    # 444 who needs only five lines? 480: the button
    [harp(444+d, m, -8, p) for d, m, p in ((0, 'E5', -.3), (3, 'A5', -.1), (8, 'F#5', .1), (11, 'C#5', .3))]; pop(462, 7, -6); mar(462, 'A5', -8); put('click', (K('ui/switch7', cut=.08), 480, -2, 0, -10), (K('metalClick', semis=7, cut=.06), 480, -12, .1, -10)); chime(482, 'E6', -7, -.15, .9); chime(485, 'A6', -5, .15, 1.2)
    # 522 through the slot, and there they lie again
    slidef = put('cards', (K('cardSlide4', semis=-2, cut=.3, fade=.1), 522, -2, 0, -11)); whoosh(533, .4, -7, 2, 0, tail=.1); put('chair', (K('metalLatch', semis=-3), 537, -3, 0, -8), (K('doorClose_4', semis=5, cut=.25, fade=.12), 541, -4, 0, -7)); put('cards', (K('cardPlace3', semis=-6, cut=.2), 545, -6, 0, -5)); riffle([(543+16*r.random(), rnd(.8), 50.) for _ in range(26)], -16, -3., 50., 'rattle', -9); [harp(f, m, -11, p) for f, m, p in ((552, 'E5', -.2), (558, 'C#5', .1), (564, 'B4', .2))]; bass(552, ((0, 'E2', 4), (4, 'G#1', 3)), -4); hat(570, -14); hat(573, -13)
RIDE = ((0, 0), (47, 1), (48, 1), (288, 2), (309, 1), (312, 3), (352, 1), (396, 1), (420, -1), (520, -1), (545, -3), (576, -1))
if __name__ == '__main__': from ten.brief.edit import END; write(film, END, RIDE, gains=dict(cards=2, rattle=1), loud=-13.7)
