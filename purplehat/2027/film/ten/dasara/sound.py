"""The sound of "A day off for the tools.": 110.8 bpm, F major. A sleepy double bass, brushes, a horn that has slept late, marimba. Every garland that lands is a soft chord; the radio is nothing but noise.
python ten/dasara/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
FC = VC+'Finger Cymbals/'
B = 13.
def brush(f, g=0., d=.12): mput('drum', S('drum_snare_soft', cut=d, fade=d*.8, hp=600), f, -15+g, .1, -10); mput('hat', pick(SHAKE)(), f+rnd(.1), -14+g, -.2, -14)
def lazy(a, n=4, g=0.):
    """A bar for somebody who does not have to go anywhere: brushes, now and then a foot."""
    for i in range(n): f = a+B*i; brush(f, g+(2 if i % 2 else -1), .16); brush(f+B*.66, g-5, .07); i % 2 == 0 and kick(f, -10+g)
def land(f, ch, g=0., pan=0.): [mar(f+.7*i, m, -6+g-.6*i, 7) for i, m in enumerate(ch)]; put('cards', (K('cloth%d' % (1+int(f) % 4), semis=3, cut=.22, fade=.14), f, -4+g, pan, -9), (K('cardPlace%d' % (1+int(f) % 4), semis=-3, cut=.08), f, -10+g, pan, -10)); by(f-4, -15+g, 2, pan)
def dab(f, m='F6', pan=.2): put('click', (K('chipLay2', semis=7, cut=.05, lp=4000), f, -10, pan, -8)); harp(f+1, m, -9, pan)
def horn(L, g=-9.): [play('hn.sus', m, f, d, g+(q[0] if q else 0), .5, -5, 'solo', .25, .05, -.2) for f, m, d, *q in L]
def radio(a, b, g=0.):
    """Nothing but noise: a click, hiss, crackle in the rhythm of somebody who speaks; a click."""
    put('radio', (K('ui/switch4', semis=3, cut=.05), a-1, -2+g, .15, -14)); f = a+.5; r = R.r
    for i, d in enumerate((2.4, 1.7, 3.0, 1.6, 4.2) if b-a > 18 else (2.2, 1.6, 2.8, 3.4)):
        mput('radio', hit(PI+'vinyl_hiss.flac', 5+2*(i % 3), off=.3+.37*i, cut=d/24*1.5, fade=.03, hp=900, lp=3600), f, -3+g+(2 if i in (0, 2) else 0), .15, -16); [mput('radio', hit(VC+'Guiro/Guiro_Fast_rr1_Mid.wav', 9, off=.05*int(r.integers(4)), cut=.02, fade=.015, hp=1400, lp=4200), f+x, -9+g, .15, -16) for x in r.uniform(0, d*1.4, 3)]; f += d+1.7
    put('radio', (K('ui/switch7', semis=1, cut=.05), b, -3+g, .15, -14))
def film():
    band.tempo(3.25); F7, BB, GM, C7 = ('F4', 'A4', 'C5', 'E5'), ('F4', 'Bb4', 'D5', 'A5'), ('F4', 'G4', 'Bb4', 'D5'), ('E4', 'G4', 'Bb4', 'D5')
    # ------------------------------------------------ 0 the latches, the lid
    [put('chair', (K('metalLatch', semis=s, cut=.35), f, 2, p, -9), (K('metalClick', semis=s-4, cut=.12), f, 1, p, -10), (V('Anvil/Anvil_Hit1_v1_rr1_Mid' if False else 'Brake Drum/'+BRK, semis=6, cut=.08, fade=.06), f, -17, p, -9)) for f, s, p in ((4, 0, -.4), (9, 2, .4))]
    put('chair', (K('creak2', semis=-3, cut=.6, fade=.3), 18, -8, 0, -8), (K('doorOpen_1', semis=-3, cut=.5, fade=.25), 16, -4, 0, -8)); whoosh(24, .3, -13, -3, 0, tail=.3); put('chair', (K('cloth3', semis=-4, cut=.2, fade=.15), 33, -3, 0, -8))
    chord(26, 52, ('F2', 'C3', 'A3', 'E4', 'A4', 'C5'), -17, .8, .6); [harp(f, m, -10, p) for f, m, p in ((26, 'F4', -.3), (29, 'A4', -.15), (32, 'C5', 0), (35, 'E5', .15), (38, 'G5', .3))]; bass(39, ((0, 'F2', 6), (6, 'C2', 3), (9, 'D2', 2.5), (11, 'E2', 2)), -2); lazy(39, 3); horn(((52, 'C4', 12), (65, 'A3', 11)), -11)
    # ------------------------------------------------ 78 one after the other
    P = {91: F7, 104: ('A5', 'C6'), 143: BB, 156: ('D5', 'F5'), 195: GM, 202: ('Bb5', 'D6'), 208: ('G6',)}
    [land(f, c, 0 if len(c) > 2 else -3, p) for (f, c), p in zip(P.items(), (.2, .3, -.2, -.3, .05, -.35, .3))]; [lazy(a, 4) for a in (78, 130, 182)]
    bass(78, ((0, 'F2', 3), (4, 'A2', 3), (8, 'C3', 3), (12, 'A2', 2.5), (14.6, 'A2', 1.5)), -1); bass(130, ((0, 'Bb1', 3), (4, 'D2', 3), (8, 'F2', 3), (12, 'D2', 2.5), (14.6, 'F2', 1.5)), -1); bass(182, ((0, 'G1', 3), (4, 'Bb1', 3), (8, 'D2', 3), (12, 'C2', 2.5)), -1)
    [keys(f+B, c, 5, -14, .4) for f, c in ((78, F7), (104, F7), (130, BB), (156, BB), (182, GM), (208, C7))]; horn(((91, 'A4', 9), (101, 'C5', 9), (112, 'A4', 15), (143, 'Bb4', 9), (153, 'D5', 9), (164, 'F4', 15), (195, 'Bb4', 6), (202, 'A4', 6), (208.5, 'G4', 12)), -12)
    [dab(f, m, p) for f, m, p in ((105, 'C6', .3), (161, 'D6', .2), (218, 'E6', -.4))]
    put('rattle', (K('cardSlide3', semis=8, cut=.3, fade=.1, hp=1500), 207, -5, -.4, -10), (K('cardSlide6', semis=11, cut=.3, fade=.1, hp=1800), 209, -8, -.4, -10)); put('rattle', (K('cardSlide1', semis=16, cut=.10, fade=.04, hp=2000), 226, 0, -.4, -9)); put('chair', (K('metalClick', semis=7, cut=.12), 229, 3, -.4, -8), (K('chipLay1', semis=-2, cut=.08), 229, 1, -.4, -9)); stop(230, 231.5, [(0, 0), (230.5, 0), (234, -22), (244, -60)])
    # ------------------------------------------------ 234 dust in the sun; then the radio
    play('vln.sus', 'C6', 236, 70, -29, .3, -2, rel=.6, att=1.2); play('vla.sus', 'A4', 238, 66, -29, .3, -2, rel=.6, att=1.2); radio(247, 270); radio(279, 295, 1)
    [mar(f, m, -13, 4) for f, m in ((292, 'E6'), (295, 'D6'), (298, 'C6'), (301, 'A5'), (304, 'G5'))]; put('cards', (K('cloth2', semis=5, cut=.5, fade=.3), 294, -10, .2, -8))
    [put('click', (K('ui/switch%d' % (1+i % 5), semis=-2-i*.6, cut=.03), 303+i*1.1, -13-i*.2, 0, -12)) for i in range(8)]; put('click', (K('metalLatch', semis=6, cut=.12), 312, 0, 0, -8), (K('ui/switch7', semis=-4, cut=.08), 312, 3, 0, -9)); bass(312, ((0, 'C2', 3), (4, 'C2', 1.5), (5, 'D2', 1.5), (6, 'E2', 2)), 0); horn(((317, 'E4', 6), (324, 'G4', 13)), -11); lazy(312, 2, -2)
    # ------------------------------------------------ 338 the last garland
    bass(338, ((0, 'F2', 3), (4, 'A2', 3), (8, 'Bb2', 3), (12, 'C3', 3)), 1); lazy(338, 4, 1); chord(338, 50, ('F2', 'C3', 'A3', 'E4', 'A4', 'C5'), -16, .5, .4); SC = ('F4', 'G4', 'A4', 'C5', 'D5', 'F5', 'G5', 'A5', 'C6', 'D6', 'F6', 'G6')
    [(mar(349+36*i/48, SC[int(i/48*12)], -11+.06*i, 4), i % 3 == 0 and put('cards', (K('cloth%d' % (1+i % 4), semis=6, cut=.07, fade=.05), 349+36*i/48, -13, rnd(.6), -10))) for i in range(48)]; [dot(f, k, 0) for f, k in ((390, 'A'), (392.5, 'F'), (395, 'D'))]
    for a, ch, bs in ((390, ('F2', 'C3', 'A3', 'F4', 'A4', 'C5'), ((0, 'F2', 6), (8, 'C2', 4))), (442, ('Bb1', 'F2', 'D3', 'A3', 'D4', 'F4'), ((0, 'Bb1', 6), (8, 'C2', 4)))): chord(a, 54, ch, -14, .3, .6); bass(a, bs, 0); lazy(a, 3, 0)
    horn(((390, 'C5', 12), (403, 'A4', 12), (416, 'F4', 22), (455, 'D5', 11), (468, 'C5', 12)), -11); mar(408, 'C6', -10); harp(411, 'E6', -11); pop(424, 4, -6); put('click', (K('ui/switch7', cut=.06), 442, 0, 0, -10)); chime(443, 'C6', -8, -.1, .5); chime(446.2, 'F6', -7, .1, .8)
    # ------------------------------------------------ 482 the lid comes down. click
    whoosh(496, .5, -10, -2, 0, tail=.3); bass(490, ((0, 'F2', 3), (3, 'E2', 2), (5, 'D2', 2), (7, 'C2', 2)), -2); put('chair', (K('creak1', semis=-4, cut=.6, fade=.3), 500, -10, 0, -8), (K('doorClose_2', semis=-5, cut=.35, fade=.2), 518, 2, 0, -9), (V('Cajon/Cajon_hit1_fff_rr1', semis=-4, cut=.2), 518, -2, 0, -10)); chord(482, 36, ('F2', 'C3', 'A3', 'E4', 'G4', 'C5'), -18, .5, .5)
import glob
BRK = os.path.basename(sorted(glob.glob(VC+'Brake Drum/*.wav'))[0])[:-4]
RIDE = ((0, 1), (40, 0), (78, 0), (229, 1), (236, 0), (310, 0), (338, 1), (390, 2), (440, 1), (482, 0), (520, 1))
if __name__ == '__main__': from ten.dasara.edit import END; write(film, END, RIDE, gains=dict(solo=9, radio=1, chair=-3, str=2, drum=8, hat=5, rattle=-2, tone=2))
