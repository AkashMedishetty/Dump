"""The sound of "On a break.": 120 bpm. A very small detective film: double bass, finger snaps, an old piano, a trumpet that suspects everybody. The cup answers with a glockenspiel, the urn with a tuba. In the foyer the whole band plays, a bell, and 300 cups come back.
python ten/onbreak/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.onbreak.edit import END, RING
def walk(a, L, g=0.): [(play('cb.pizz', m, a+6*i, 4.6, -3+g, .9, -13), play('vc.pizz', midi(m)+12, a+6*i, 3.4, -9+g, .8, -12)) for i, m in enumerate(L) if m]
def noir(f, N_, g=-6.): keys(f, N_, 9, g, .85, -8)
def rattle(a, b, g=-14., st=0, k=1.6): [cup(i % 7, a+k*i, g-(i % 3), ('D6', 'F6', 'E6', 'A5')[i % 4]) for i in range(int((b-a)/k))]
def talk(who, L, g=-3., d=2.8, tr='str', wet=-9): [play(who, m, f, d, g-(0 if i % 2 == 0 else 1.2), .85, wet, tr) for i, (f, m) in enumerate(L)]
def hiss(f, g=-12., d=.5): put('air', (K('cloth1', semis=9, cut=d, fade=.3, hp=3200), f, g, .1, -12))
def film():
    band.tempo(3.)
    # 0 nobody
    noir(0, ('D1', 'D2', 'A2', 'F3'), -4); walk(0, ('D2', None, 'F2', None, 'G2', None, 'A2', 'C#2')); [snap(f, -7, i) for i, f in enumerate((12, 36))]; whoosh(8, .4, -8, 1, 0, tail=.4); talk('tpt.stac', ((15, 'A3'), (18, 'D4'), (21, 'F4'), (24, 'E4'), (27, 'D4')), -8, 2.8, 'brass'); play('vln.trem', 'A5', 18, 24, -22, .5, -6, rel=.5, att=.5); [put('cards', (K('cardSlide%d' % (1+i), semis=5, cut=.3, hp=900), 14+11*i, -19, .3*(-1)**i, -10)) for i in range(4)]
    R.M.choke(42.6, 43.6, [(0, 0), (42.6, 0), (48, -16), (62, -60)]); noir(44, ('D1', 'D2', 'G#2', 'F3'), -1); timp(44, 'D', 0); put('chair', (K('creak3', semis=-2, cut=.5, fade=.2), 56, -12, .3, -7))
    # 72 the clue
    put('cards', (K('cardPlace2', semis=-2, cut=.12), 73, -6, 0, -10)); walk(72, ('D2', None, 'F2', None, 'G#2', None, 'A2', None), -2); [snap(f, -8, i) for i, f in enumerate((84, 108))]; talk('tpt.stac', ((76, 'D4'), (82, 'F4')), -9, 3, 'brass'); whoosh(95, .18, -9, 5, 0, tail=.1); [mput('tone', tone('glock', midi(m), .5, .7, .4), f, g, .15, -5) for f, m, g in ((97, 'A5', -9), (99, 'D6', -7), (101, 'G#6', -9))]
    # 120 five suspects; a photograph of each
    noir(120, ('D1', 'A1', 'D2', 'F2'), -5); walk(120, ('D2', 'D2', 'F2', 'F2', 'G2', 'G2', 'G#2', 'A2', 'D2', None, None, None))
    for i, f in enumerate((121, 132, 144, 154, 166)): put('click', (K('ui/switch7', semis=-5, cut=.09), f, -1, .3*(-1)**i, -9), (K('metalLatch', semis=5, cut=.07), f+.6, -8, .3*(-1)**i, -9)); snap(f, -8, i); whoosh(f+1, .12, -13, 7, 0, tail=.08) if i else None
    rattle(122, 164, -20); [hiss(f, -17) for f in (128, 146)]; R.M.choke(163.4, 164.2, [(0, 0), (163.4, 0), (168, -16), (180, -60)]); talk('tpt.stac', ((165, 'D4'), (169, 'E4'), (174, 'A3')), -8, 3, 'brass'); rattle(166, 190, -13, 0, 1.4); hiss(176, -10, .8); play('cb.trem', 'D2', 168, 23, -14, .5, -12, rel=.1, att=.3)
    # 192 under the lamp
    R.M.choke(191.2, 192, [(0, 0), (191.2, 0), (196, -20), (206, -60)]); noir(192, ('D1', 'D2'), -4); [put('chair', (K('creak%d' % (1+i % 3), semis=6, cut=.35, fade=.12), 194+19*i, -17, .2*(-1)**i, -9)) for i in range(4)]
    talk('glock', ((200, 'A5'), (206, 'G5'), (212, 'F5'), (215, 'F5'), (218, 'D5')), -8, 3.2, 'tone'); talk('vc.pizz', ((200, 'A3'), (206, 'G3'), (212, 'F3'), (215, 'F3'), (218, 'D3')), -7, 3); cup(2, 199, -12, 'A5'); whoosh(231, .16, -10, 6, 0, tail=.1); noir(230, ('G#1', 'D2', 'F2'), -6); rattle(236, 262, -11, 0, 1.4); play('vln.trem', 'G#5', 232, 30, -21, .5, -7, rel=.1, att=.6)
    # 264 the urn
    R.M.choke(263.2, 264, [(0, 0), (263.2, 0), (268, -20), (276, -60)]); walk(264, ('D2', None, None, None, None, None, None, None, 'F2', 'A2'), -3); [(play('tba.stac', m, f, 3.4, -2, .9, -11, 'brass'), play('cb.pizz', m, f, 3, -5, .9, -13), put('cups', (K('metalPot2', semis=6, cut=.10, fade=.04), f, -12, .1, -10)), hiss(f, -13, .4)) for f, m in ((272, 'A2'), (277, 'G2'), (282, 'F2'), (285, 'F2'), (288, 'D2'))]; whoosh(293, .16, -11, 6, 0, tail=.1); noir(294, ('D2', 'A2', 'C#3', 'F3'), -7); hiss(296, -8, 1.2); [snap(f, -7, i) for i, f in enumerate((300, 312))]; roll(312, 323.5, -20, -7)
    # 324 the foyer: everybody
    hitall(324, 'D2', 'F#4', 1); cymb(324, -6, 1.2); groove(324, 24, 0, (0, 3, 8, 11), (4, 12)); L = ((0, 'D2', 3), (3, 'D2', 2), (4, 'F#2', 3), (8, 'G2', 3), (11, 'G2', 2), (12, 'A2', 3), (16, 'B1', 3), (19, 'B1', 2), (20, 'A1', 3)); bass(324, L, 1); stabs(324, ('F#4', 'A4', 'D5'), (3, 6), -6); stabs(348, ('G4', 'B4', 'D5'), (2, 5), -7); stabs(372, ('F#4', 'B4', 'D5'), (3, 6), -7); T_ = ('D5', 'F#5', 'A5', 'F#5', 'B5', 'A5', 'F#5', 'D5', 'E5', 'G5', 'B5', 'G5', 'A5', 'F#5', 'E5', 'D5', 'F#5', 'A5', 'D6', 'B5', 'A5', 'F#5', 'E5', 'C#5'); [mar(324+3*i, m, -6) for i, m in enumerate(T_)]; brass(336, 9, 'F#4', -8); brass(360, 9, 'G4', -8); [cup(i % 7, 325+2.35*i+hum(.5), -11-3*hash1_(i), None) for i in range(29)]
    # 404 the bell
    R.M.choke(395.4, 396.4, [(0, 0), (395.4, 0), (400, -14), (410, -60)]); put('click', (K('metalClick', semis=-2, cut=.05), RING-2.6, -8, 0, -12)); chime(RING, 'D6', 3, 0, 2.2); chime(RING, 'A6', -5, .1, 1.8); mput('tone', tone('glock', midi('D7'), 1.2, .9, .9), RING, -4, 0, -4)
    # 420 they come back, row by row
    whoosh(423, .5, -5, 0, 0, tail=.3); S_ = ('D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6'); [(cup(i % 7, 424+.62*i, -12+.08*i, S_[min(12, i//4)]), clack(424+.62*i, -17+.07*i, 3, .5*(-1)**i, 0, False)) for i in range(48)]; run(424, 2.2, S_, -7, marh, .3); roll(430, 452, -20, -4, 1.2); toms(437, -5, 2.5); hitall(453, 'D2', 'F#4', 2); hitall(459, 'D2', 'A4', 2, True); timp(453, 'D', 1); timp(459, 'D', 3); brass(459, 15, 'F#4', -4); chord(459, 22, ('D2', 'A2', 'F#3', 'D4', 'F#4', 'A4'), -12, .05, .4)
    # 480 the answer
    O = 480; hitall(O+1, 'D2', 'F#4', -4); [marh(O+f, m, -5) for f, m in ((1, 'D5'), (4, 'F#5'), (7, 'A5'))]; [(dot(O+f, k, -1), cup(i, O+f, -6, m)) for i, (f, k, m) in enumerate(((9, 'A', 'A5'), (11, 'D', 'D6'), (13, 'F', 'F#6')))]; chord(O, 60, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'), -14, .10, .7); chord(O+48, 46, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4'), -15, .5, .6); bass(O, ((0, 'D2', 4), (6, 'A1', 2), (8, 'B1', 4), (14, 'A1', 2), (16, 'G1', 6), (24, 'A1', 5)), -4); [snap(O+f, -9, i) for i, f in enumerate((12, 36, 60))]
    harp(O+16, 'A4', -8, -.3); harp(O+19, 'D5', -9, -.1); harp(O+22, 'B4', -9, .1); harp(O+27, 'F#5', -10, .3); pop(O+32, 7, -6); mar(O+32, 'D5', -8); put('click', (K('ui/switch7', cut=.08), O+38, -2, 0, -10), (K('metalClick', semis=7, cut=.06), O+38, -12, .1, -10)); chime(O+40, 'A5', -7, -.15, .9); chime(O+43, 'D6', -5, .15, 1.2); harp(O+66, 'F#4', -11, -.2); harp(O+72, 'A4', -11, 0); harp(O+78, 'E5', -12, .2)
def hash1_(i): import math; x = math.sin(i*127.1)*43758.5453; return x-math.floor(x)
RIDE = ((0, 1), (120, 1), (192, 2), (262, 2), (264, 1.5), (322, 1), (324, -.5), (394, -.5), (398, 1), (420, 0), (478, 0), (482, -1), (576, -1))
if __name__ == '__main__': write(film, END, RIDE, loud=-14.3)
