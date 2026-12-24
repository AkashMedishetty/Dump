"""The sound of "Invisible.": a waltz in G for strings and harp, 160 beats a minute. In the second half the same tune is plucked, twice as fast, and every makeshift has its own noise.
python ten/invisible/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
TUNE = ((0, 'D5', 2), (2, 'G5', 1), (3, 'B5', 2), (5, 'A5', 1), (6, 'G5', 2), (8, 'E5', 1), (9, 'D5', 3), (12, 'E5', 2), (14, 'G5', 1), (15, 'F#5', 2), (17, 'A5', 1), (18, 'G5', 2), (20, 'B5', 1), (21, 'A5', 2), (23, 'F#5', 1), (24, 'G5', 5))
CH = {'G': ('G1', 'D2', ('B3', 'D4', 'G4')), 'C': ('C2', 'G2', ('C4', 'E4', 'G4')), 'D': ('D2', 'A1', ('A3', 'D4', 'F#4')), 'Em': ('E2', 'B1', ('B3', 'E4', 'G4')), 'Am': ('A1', 'E2', ('A3', 'C4', 'E4'))}
BARS = ('G', 'G', 'C', 'G', 'C', 'D', 'Em', 'D', 'G', 'G')
def waltz(a, n=9, g=0., who=('vln.sus', 'vla.sus'), harp_=True):
    """Beat one deep, two and three light; the tune sings above."""
    B = 9.
    for i in range(n):
        lo, lo2, up = CH[BARS[i]]; f = a+27*i; play('cb.pizz', lo if i % 2 == 0 else lo2, f, 8, g-2, .75, -9); play('vc.pizz', midi(lo)+12, f, 8, g-5, .75, -9)
        for b in (1, 2): [play('vla.spic' if j < 2 else 'vln.spic', m, f+B*b, 2.5, g-11, .5, -7) for j, m in enumerate(up)]
        if harp_: [harp(f+B*.5*j, midi(m)+(12 if j > 2 else 0), g-13+(j == 0), -.4+.13*j) for j, m in enumerate((up[0], up[1], up[2], up[0], up[1], up[2]))]
        chord(f, 27, (lo, midi(lo)+12, up[0], up[1], up[2]), g-19, .25, .4)
    for b, m, d in TUNE:
        if b < n*3: play(who[0], m, a+B*b, B*d-.8, g-5, .7, -5, rel=.35, att=.06); play(who[1], midi(m)-12, a+B*b, B*d-.8, g-10, .6, -6, rel=.35, att=.06)
def plucked(a, beats, g=0.):
    """The same tune, twice as fast, plucked: busy, on tiptoe."""
    B = 4.5
    for b, m, d in TUNE:
        if b < beats: play('vc.pizz', midi(m)-12, a+B*b, 2.2, g-4, .8, -10); mar(a+B*b, m, g-7); mput('tone', piano(midi(m)+12, .10, .7), a+B*b, g-15, .2, -10)
    for i in range(beats):
        lo, lo2, up = CH[BARS[(i//3) % 10]]; f = a+B*i
        if i % 3 == 0: play('cb.pizz', lo if (i//3) % 2 == 0 else lo2, f, 3, g-1, .85, -12)
        else: play('vla.spic', up[(i % 3)-1], f, 1.4, g-9, .6, -10); play('vla.spic', up[2], f, 1.4, g-11, .6, -10)
        mput('hat', pick(SHAKE)(), f, g-17+(2 if i % 3 == 0 else 0), -.3, -18)
def creak(f, g=-6, st=0, cut=.5): put('chair', (K('creak1', semis=st, cut=cut, fade=.2), f, g, .1, -9))
def film():
    band.tempo(2.25); r = R.r
    # ------------------------------------------------ 0 what you saw
    waltz(0); put('air', (K('cardSlide5', semis=-12, cut=1.8, fade=.9), 0, -14, 0, -8)); [play('glock', m, f, 5, -15, .7, -4, 'tone', .5, pan=p) for f, m, p in ((62, 'G6', -.3), (67.5, 'B6', 0), (73, 'D7', .3), (78.5, 'G6', -.2), (84, 'D7', .1))]
    for i in range(27): f = 115+34*i/27.; put('click', (K('ui/switch%d' % (4+i % 4), semis=3, cut=.05), f, -21, -.5+i/27., -8)); play('glock', ('D6', 'G6', 'A6', 'B6', 'D7')[i % 5], f, 3, -21, .6, -5, 'tone', .3, pan=-.5+i/27.)
    swoosh(172, -5, .9, -14, 0, .9)
    # 257 it stands still; then everything runs back
    stop(256.4, 258, [(0, 0), (257, 0), (260, -20), (272, -50)]); put('click', (K('ui/switch4', semis=-4, cut=.1), 257, -3, 0, -8)); harp(262, 'G5', -10, .2); harp(266.5, 'D6', -12, -.1)
    put('air', (S('vinyl_rewind', cut=1.1, fade=.1), 288, -4, 0, -13)); [run(288+i*5.4, .55, ('G6', 'E6', 'D6', 'B5', 'A5', 'G5', 'E5', 'D5', 'B4'), -13, harp) for i in range(5)]; whoosh(314, .5, -7, 3, 0, tail=.05); stop(313.6, 314.4, [(0, 0), (314, 0), (315.5, -26), (322, -60)])
    # ------------------------------------------------ 315 what we saw
    kick(315, -2); slap(315, -2); plucked(315, 60)
    # tape under the carpet, sandbag, box, chair
    for i, f in enumerate((321, 325.5, 330)): put('rattle', (K('cloth%d' % (1+i), semis=7, cut=.13, fade=.05, hp=900), f, -2, -.3+.3*i, -13))
    put('chair', (K('bookPlace1', semis=-9, cut=.2), 333, -2, -.4, -10), (K('metalLatch', semis=-6, cut=.2), 337.5, -4, .1, -10), (K('metalClick', semis=-5, cut=.2), 342, -3, .4, -10))
    # the roll of tape: a small slip, and all the glasses hold their breath
    stop(382, 383.6, [(0, 0), (382.6, 0), (385, -14), (392, -30)]); creak(383, -3, 9, .3); [play('glock', m, 384+rnd(3)+i*.9, 2, -13-i*.6, .7, -5, 'tone', .15, pan=rnd(.6)) for i, m in enumerate(('B6', 'D7', 'A6', 'F#7', 'B6', 'E7', 'D7'))]; [put('cups', (P('Triangle6-HitFM_v2_rr1_Sum', cut=.12), 385+i*1.6, -16, rnd(.5), -8)) for i in range(5)]; pop(400.5, -5, -5); plucked(405, 2, -2)
    # one cable tie
    for f, s in ((417, 2), (429, -1), (441, 3)): creak(f, -3, s, .45)
    whoosh(414, .25, -10, 2, 0, tail=.1)
    # behind the wall of light: the fan on its book, the chair
    [mput('air', K('cloth%d' % (1+i % 4), semis=-3, cut=.10, fade=.05, lp=1800), 450+1.63*i, -19+5*math.exp(-((i-13)/8.)**2), .5-.02*i, -14) for i in range(33)]; put('chair', (K('bookPlace2', semis=-3, cut=.2), 472.5, -4, .3, -10)); clack(490.5, 0, 0); put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-3, cut=.25), 490.5, -5, 0, -9)); creak(495, -7, -4, .35)
    # rain, and the cup on the beat
    C_ = [K('chop', semis=14+s, cut=.02, fade=.015, hp=2600) for s in (0, 3, 7, 12)]; riffle([(504+45*x, rnd(.9), 50.) for x in r.random(620)], -15, 1., 50., 'rattle', -12, C_); riffle([(586+22*x**1.6, rnd(.9), 50.) for x in r.random(170)], -17, 1., 50., 'rattle', -12, C_)
    [put('tabla', (T('ghe4', cut=.16, fade=.08), f, -13, .2, -9)) or pop(f, 7+(i % 2)*3, -3+.5*i, .2) for i, f in enumerate((517.5, 526.5, 535.5, 544.5))]
    # the shelf
    for i, f in enumerate((549, 553.5, 558, 562.5)): put('click', (K('ui/click%d' % (1+i), semis=2*i-2, cut=.05), f, -4, -.4+.25*i, -11))
    put('rattle', (K('handleCoins', semis=6, cut=.2, fade=.1, hp=900), 565, -9, .3, -11)); put('chair', (K('cloth4', semis=-6, cut=.25), 578, -4, 0, -10)); pop(578, -9, -5)
    # ------------------------------------------------ 585 and round again: nobody saw anything
    stop(584, 585.4, [(0, 0), (584.6, 0), (587, -20), (594, -50)]); whoosh(604, .8, -10, -2, 0, tail=.3); play('vln.sus', 'D5', 594, 16, -12, .55, -5, rel=.4, att=.12); play('vln.sus', 'G5', 612, 22, -11, .55, -5, rel=.6, att=.12); [harp(594+4.5*i, m, -12, -.3+.1*i) for i, m in enumerate(('G3', 'D4', 'B4', 'D5', 'G5', 'B5'))]; chord(594, 30, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4'), -17, .5, .8)
    # ------------------------------------------------ 621 the heart
    [keys(f, N_, 30, g, .5, -5) for f, N_, g in ((627, ('C2', 'G2', 'E3', 'B3'), -9), (645, ('B1', 'F#2', 'D3', 'A3'), -9), (663, ('A1', 'E2', 'C3', 'G3', 'B3'), -9))]; [mput('tone', piano(midi(m), 1.2, .5), f, -10, .1, -4) for f, m in ((636, 'G4'), (645, 'F#4'), (654, 'D4'), (663, 'E4'), (672, 'F#4'))]; chord(630, 52, ('C2', 'C3', 'G3', 'E4'), -21, 1., .8)
    # ------------------------------------------------ 684 light from the side: the mark. Then the question, and the button
    keys(690, ('G1', 'D2', 'B2', 'F#3', 'D4'), 40, -7, .6, -5); chord(690, 88, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4', 'A4'), -13, .7, 1.); [harp(690+3*i, m, -9, -.5+.12*i) for i, m in enumerate(('G3', 'D4', 'G4', 'B4', 'D5', 'F#5', 'A5', 'B5'))]; swoosh(696, 0, .8, -13, -.5, 1.); harp(720, 'D5', -9, 0); chime(720, 'A4', -12, 0, 1.); pop(736, 5, -7); put('click', (K('ui/click3', cut=.05), 756, -1, 0, -10), (K('ui/switch4', semis=3, cut=.05), 756, -4, .05, -10)); play('glock', 'D6', 756.5, 4, -9, .8, -6, 'tone', .4); play('glock', 'G6', 759.5, 7, -8, .8, -6, 'tone', .5); keys(738, ('C2', 'G2', 'E3', 'B3'), 26, -10, .5, -6); keys(765, ('D2', 'A2', 'F#3', 'C4'), 22, -11, .5, -6)
RIDE = ((0, 0), (250, 0), (258, -4), (287, -5), (288, 0), (314, 0), (315, 2), (380, 2), (384, 0), (404, 2), (584, 2), (587, -2), (621, -4), (680, -4), (690, 0), (760, 0), (783, -2), (792, 0))          # frame, dB
if __name__ == '__main__': from ten.invisible.edit import END; write(film, END, RIDE)
