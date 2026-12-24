"""The sound of "The clicker.": 120 bpm. Plucked strings, snaps and an old piano that stops whenever somebody says something. Everybody has an own voice: the chair a double bass, the microphone a trumpet and a sorry trombone, the printer its motor, the clicker a marimba under water, the spare a glockenspiel, the third one a harp.
python ten/clicker/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.clicker.edit import END, FOLD, PRESS, SHUT
def talk(who, L, g=-3., d=2.6, st=0, pan=0., wet=-9, tr='str'):
    """Syllables: (frame, note)."""
    for i, (f, m) in enumerate(L): play(who, midi(m)+st, f, d, g-(0 if i % 2 == 0 else 1.5), .85, wet, tr, pan=pan)
def plop(f, g=0., st=0): put('chair', (K('dropLeather', semis=-3+st, cut=.30, fade=.12, lp=1900), f, -3+g, 0, -12), (K('cloth3', semis=-8+st, cut=.26, fade=.12, lp=2400), f+.6, -6+g, 0, -12)); play('cb.pizz', midi('D2')+st, f, 4, -6+g, .9, -14)
def wobble(f, g=0., st=0, n=7):
    """Jelly: a finger drum whose skin is pulled and let go."""
    for i in range(n): k = (-1)**i*(1-i/n)*3.2; put('tabla', (T(TB[0][1], st=.83+6+st+k, cut=.11, fade=.05), f+2.9*i, -7+g-2.1*i, .25*(-1)**i, -13)); play('vc.pizz', midi('A3')+st+k, f+2.9*i, 2.2, -12+g-2.*i, .7, -13)
def vamp(a, n=16, g=0., root='D2', fifth='A1', third='F2'):
    """The walk of somebody who pretends to know nothing."""
    L = [(0, root, 2), (4, fifth, 2), (8, root, 2), (11, third, 1.5), (12, 'E2', 2)]; bass(a, [q for q in L if q[0] < n], -3+g); [snap(a+3*i, -7+g, i) for i in (4, 12) if i < n]; [play('vc.pizz', m, a+3*i, 1.8, -11+g, .7, -12) for i, m in ((2, 'F4'), (2, 'A4'), (6, 'F4'), (6, 'A4'), (10, 'E4'), (10, 'G4'), (14, 'E4'), (14, 'C#5')) if i < n]
def tag(f, g=0.): keys(f, ('D2', 'A2', 'F4', 'A4'), 2.5, -7+g, .9); kick(f, -5+g); snap(f, -6+g)                                     # the end of a joke
def film():
    band.tempo(3.); r = R.r
    # 0 the jelly
    wobble(0, 1); plop(0, -3); vamp(0, 14, 0); put('air', (K('beltHandle1', semis=-3, cut=.25, fade=.1), 1, -14, -.3, -12)); pop(38, -2, -8); whoosh(37, .18, -10, 6, 0, tail=.1); tag(46, 1); wobble(47, -3, 2)
    # 72 the chair: a double bass, dry as wood
    vamp(72, 4, -4); put('chair', (K('creak1', semis=-3, cut=.5, fade=.2), 77, -11, .1, -13)); talk('cb.pizz', ((80, 'D3'), (83, 'F3'), (88, 'A2'), (91.5, 'G2')), 0, 3.2); talk('vc.pizz', ((80, 'D3'), (83, 'F3'), (88, 'A2'), (91.5, 'G2')), -6); snap(96, -10); vamp(96, 5, -6); whoosh(103, .18, -11, 5, 0, tail=.1)
    talk('cb.pizz', ((116, 'F3'), (119, 'E3'), (124, 'D3')), 0, 3.); clack(FOLD+.5, -3, 3, -.2); clack(FOLD+4.6, 3, -2, .1, 1); put('chair', (K('metalLatch', semis=-2, cut=.2), FOLD+5, -4, .1, -10)); tag(132, -1); put('chair', (K('creak2', semis=2, cut=.3, fade=.1), 141, -14, .2, -12)); vamp(144, 4, -7)
    # 156 the microphone: a trumpet that thinks a lot of itself
    put('click', (K('ui/switch3', cut=.08), 157, -8, 0, -12)); vamp(156, 3, -6); talk('tpt.stac', ((164, 'A4'), (167, 'D5'), (172, 'F5'), (174.5, 'E5'), (177, 'D5')), -6, 2.6, 0, .1, -10, 'brass'); vamp(180, 5, -5); whoosh(183, .18, -11, 6, 0, tail=.1)
    M = 202; R.M.choke(M-.6, M+.4, [(0, 0), (M-.6, 0), (M+3, -24), (M+9, -60)]); put('click', (K('ui/switch7', semis=-3, cut=.08), M, 0, 0, -20)); [play('tbn.sus', m, f, d, -7, .75, -8, 'brass', .10, .03) for f, m, d in ((206, 'F3', 2.6), (209.5, 'E3', 2.8), (213, 'D#3', 3.2), (217, 'D3', 13))]; tag(234, -4)
    # 240 the printer: its motor does the talking
    [put('click', (K('chipLay1', semis=9, cut=.04, hp=900), 243+1.5*i, -13, -.2, -12)) for i in range(4)]
    for i, (f, m) in enumerate(((254, 'D5'), (260, 'E5'), (266, 'F5'), (272, 'A5'))): [put('rattle', (K('dieShuffle%d' % (1+(i+j) % 3), semis=7+i, cut=.05, fade=.02, hp=1300), f+.8*j, -5, .1*(-1)**j, -13)) for j in range(5)]; mar(f, m, -7); put('chair', (K('cardShove%d' % (1+i), semis=2, cut=.12), f, -6, 0, -12)); pop(f+4, i, -13)
    whoosh(277, .18, -10, 6, 0, tail=.1); marh(279, 'D6', -4); tag(279, 0); vamp(288, 8, -5)
    # 312 the clicker: a marimba that has been under water since 9:40
    plop(316, -6, 2); wobble(317, -4, 5, 5); U = ((318, 'A4'), (322, 'D5')); [play('marimba', m, f, 5, -4, .7, -6, 'tone', .4) for f, m in U]; [play('vc.pizz', midi(m)-12, f, 3, -9, .7, -9) for f, m in U]; wobble(323, -3, 7, 6); vamp(336, 4, -7); whoosh(349, .18, -11, 5, 0, tail=.1)
    U = ((353, 'D4'), (357, 'E4'), (359, 'F#4'), (362, 'G4'), (366, 'A4'), (369, 'D5')); [play('marimba', m, f, 4, -4, .7, -6, 'tone', .35) for f, m in U]; [play('vc.pizz', midi(m)-12, f, 2.6, -10, .7, -9) for f, m in U]; wobble(371, -4, 4, 5); snap(384, -9); keys(390, ('A2', 'E3', 'C#5', 'G5'), 2.4, -10, .7)
    # 396 the spare: the same trouble, one size smaller
    plop(396, -5, 5); wobble(397, -5, 12, 4); [play('glock', m, f, 4, -8, .8, -6, 'tone', .4) for f, m in ((404, 'F#5'), (406, 'E5'), (409, 'D5'))]; [play('vln.spic', m, f, 2.4, -9, .7, -9) for f, m in ((404, 'F#5'), (406, 'E5'), (409, 'D5'))]; tag(416, -2); wobble(417, -5, 9, 5); roll(420, 431.5, -26, -14)
    # 432 the third: a harp, clean and awake
    hitall(432, 'D2', 'D4', -5); chord(432, 58, ('D2', 'A2', 'F#3', 'A3', 'D4', 'F#4'), -16, .2, .3); [harp(f, m, -2, p) for f, m, p in ((444, 'D5', -.2), (448, 'F#5', 0), (456, 'A5', .2))]; [harp(f+1.2, m, -9, p) for f, m, p in ((444, 'A4', -.2), (448, 'D5', 0), (456, 'F#5', .2))]; bass(432, ((0, 'D2', 4), (6, 'A1', 2), (8, 'B1', 3), (12, 'A1', 2)), -3); [snap(f, -8, i) for i, f in enumerate((444, 468))]; whoosh(457, .18, -12, 6, 0, tail=.1)
    put('click', (K('ui/switch7', cut=.10), PRESS, 3, 0, -10), (K('metalClick', semis=5, cut=.08), PRESS, -4, 0, -9)); chime(PRESS+2, 'D6', -7, .1, .8); run(PRESS+6, 2.2, ('D5', 'E5', 'F#5', 'A5', 'B5', 'D6'), -11, harp, .6)
    # 492 the next slide: camera 2 saw it all
    R.M.choke(491.4, 492.4, [(0, 0), (491.4, 0), (496, -20), (504, -60)]); whoosh(493, .30, -3, 1, .2, tail=.25); put('chair', (K('bookClose', semis=-4, cut=.3, fade=.1), 498, -4, 0, -10)); keys(499, ('D1', 'D2', 'F2', 'G#2'), 14, -2, .95, -8); play('cb.trem', 'D2', 499, 30, -13, .6, -12, rel=.3, att=.2); [put('click', (K('chipLay2', semis=12, cut=.03, hp=2500), 500+4*i, -20, .4, -14)) for i in range(8)]; keys(517, ('D1', 'D2', 'F2', 'G#2'), 10, -7, .8, -8)
    # 534 not folded at all; it tries to be
    R.M.choke(533.4, 534.2, [(0, 0), (533.4, 0), (537, -22), (545, -60)]); play('cb.pizz', 'G2', 538, 5, -4, .8, -12); C_ = [(543, 'creak3', -7), (550, 'creak1', -9), (558, 'creak3', -4), (566, 'creak2', -6)]; [put('chair', (K(n, semis=s, cut=.42, fade=.15), f, -3-(i == 3), -.1+.1*i, -11)) for i, (f, n, s) in enumerate(C_)]
    [put('chair', (K('metalPot3', semis=9+2*i, cut=.35, fade=.15), f, -5-4*i, .25, -8), (K('metalClick', semis=3+i, cut=.10), f, -9-3*i, .25, -9)) for i, f in enumerate((563.5, 567.5, 570., 571.6))]
    # 576 dessert
    O = 576; plop(O+2, 1); hitall(O, 'D2', 'F#4', -4); [marh(O+f, m, -5) for f, m in ((0, 'D5'), (3, 'F#5'), (6, 'A5'))]; [dot(O+f, k, -1) for f, k in ((9, 'A'), (11, 'D'), (13, 'F'))]; chord(O, 60, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'), -14, .10, .7); chord(O+48, 46, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4'), -15, .5, .6); bass(O, ((0, 'D2', 4), (6, 'A1', 2), (8, 'B1', 4), (14, 'A1', 2), (16, 'G1', 6), (24, 'A1', 5)), -4); [snap(O+f, -9, i) for i, f in enumerate((12, 36, 60))]
    harp(O+16, 'A4', -8, -.3); harp(O+19, 'D5', -9, -.1); harp(O+22, 'B4', -9, .1); harp(O+27, 'F#5', -10, .3); pop(O+32, 7, -6); mar(O+32, 'D5', -8); put('click', (K('ui/switch7', cut=.08), O+38, -2, 0, -10), (K('metalClick', semis=7, cut=.06), O+38, -12, .1, -10)); wobble(O+39, -6, 9, 5); chime(O+40, 'A5', -7, -.15, .9); chime(O+43, 'D6', -5, .15, 1.2); harp(O+66, 'F#4', -11, -.2); harp(O+72, 'A4', -11, 0); harp(O+78, 'E5', -12, .2)
RIDE = ((0, 0), (72, 0), (73, 1), (200, 1), (202, 0), (240, 1), (432, 0), (490, -.5), (492, 0), (534, 0), (536, 2), (574, 2), (577, -1), (672, -1))
if __name__ == '__main__': write(film, END, RIDE)
