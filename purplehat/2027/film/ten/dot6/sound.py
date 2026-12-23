"""The sound of "Seven": 120 bpm, D major. Each bar has one note and keeps it (A5 F#5 E5 D5 B4 A4 F#4), the brass one rings. Three balls, a beat and a half apart, play the same tune against each other; the harmony below changes with every round (D, B minor, G to A). While the lens is among the tubes, the tubes hum.
python ten/dot6/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
BARS = ('A5', 'F#5', 'E5', 'D5', 'B4', 'A4', 'F#4'); LOW = (('D2', 'A2', 'F#2', 'D2'), ('B1', 'F#2', 'D2', 'B1'), ('G1', 'D2', 'A1', 'E2')); PAD = ((('D3', 'A3', 'F#4'),)*2, (('D3', 'B3', 'F#4'),)*2, (('D3', 'B3', 'G4'), ('C#3', 'A3', 'E4')))
def contact(f, k, j):
    """A steel ball on oiled walnut, or on brass."""
    g = (0, -1.5, -2.5)[j]; pan = .12+.10*(j-1); under = max(0., 1-abs(f-140)/46.)                                 # below the bars the wood is softer and the tube louder
    put('click', (V('Woodblock/wood_click_mp', semis=5-.8*k+j, cut=.04), f, g-8-4*under, pan, -12), (K('metalClick', semis=4+j, cut=.04), f, g-14-3*under, pan, -12))
    if k < 7: m = BARS[k]; play('marimba', m, f, 9, g-1, .9, -8+3*under, 'tone', .7, pan=pan); under > .1 and play('marimba', midi(m)-12, f, 9, g-13+8*under, .6, -4, 'tone', .9, pan=-pan); j == 1 and play('glock', midi(m)+12, f, 6, g-13, .8, -6, 'tone', .6, pan=pan)
    else: chime(f, 'D6', g-5, pan, 1.6); play('glock', 'D7', f, 10, g-10, .9, -5, 'tone', .9, pan=pan); put('cups', (P('Triangle6-HitFM_v2_rr1_Sum', semis=-5, cut=.3), f, g-13, pan, -8))
def film():
    band.tempo(3.)
    for m in range(-2, 34):
        for j in range(3):
            f = 12*m+18*j-24
            if 0 <= f < 288: contact(f, m % 8, j)
    for t in range(3):
        a = 96*t-24
        for i, (o, d) in enumerate(((0, 6), (24, 4), (48, 6), (72, 4))): f = (a+o) % 288; bass(f, ((0, LOW[t][i], d),), -2 if i % 2 == 0 else -5)
        kick(a % 288, -5); kick((a+48) % 288, -7); [snap((a+q) % 288, -11, q) for q in (36, 84)]
        for h in (0, 1):
            for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), PAD[t][h]): play(w, q, (a+48*h) % 288, 46, -21, .45, -5, rel=.5, att=.4)
    whoosh(92, .4, -13, 0, -.4, tail=.4); whoosh(196, .4, -13, 3, .4, tail=.4)
    for i in range(48): mput('hat', pick(SHAKE)(), 6*i, -18+(3 if i % 2 else 0)+rnd(.7), -.3, -18)
if __name__ == '__main__': from ten.dot6.edit import END; write(film, END, gains=dict(tone=2))
