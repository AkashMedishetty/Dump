"""The sound of "Up": 120 bpm, D major. Every contact is a drum, a click of steel and a note, on its own frame; the notes climb with the drums, the harmony changes with every flight (D, G, A), and the long jump is a run on the harp.
python ten/dot3/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
SCALE = (('D4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5'), ('D4', 'G4', 'A4', 'B4', 'D5', 'E5', 'G5'), ('E4', 'A4', 'B4', 'C#5', 'E5', 'F#5', 'A5'))
GLISS = (('F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6', 'B6'), ('G5', 'A5', 'B5', 'D6', 'E6', 'G6', 'A6', 'B6'), ('A5', 'B5', 'C#6', 'E6', 'F#6', 'A6', 'B6', 'C#7'))
LOW = (('D2', 'A2'), ('G1', 'D2'), ('A1', 'E2')); PAD = (('D3', 'A3', 'F#4'), ('D3', 'B3', 'G4'), ('E3', 'A3', 'C#4'))
def contact(f, n, k, j):
    """One ball on one drum. j = 1 is the chrome one: it rings an octave higher too."""
    g = (0, -2.5, -1.5)[j]; pan = (-.28, 0., .28)[j]; m = SCALE[n][k]
    put('drum', (S('drum_tom_mid_hard', semis=-6+2.1*k, cut=.42, fade=.2), f, g-1.5-.25*k, pan, -12), (V('Cajon/Cajon_hit1_f_rr%d' % (1+j % 2), semis=-3+k, cut=.10), f, g-9, pan, -14))
    put('click', (V('Woodblock/wood_click_mp', semis=7+j, cut=.03), f, g-9, pan, -12), (K('metalClick', semis=5+j, cut=.04), f, g-15, pan, -12))
    play('marimba', m, f, 7, g-1.5, .85, -8, 'tone', .5, pan=pan)
    if j == 1: play('glock', midi(m)+12, f, 6, g-11, .8, -6, 'tone', .6, pan=pan)
def film():
    band.tempo(3.)
    for m in range(0, 32):
        n, k = divmod(m, 8)
        if k == 7: continue
        for j in range(3):
            f = 12*m+8*j-36
            if 0 <= f < 288: contact(f, n % 3, k, j)
    for t in range(3):
        a = 96*t-36                                                                       # this flight begins here
        for o, i, d in ((0, 0, 5), (18, 0, 3), (24, 1, 4), (48, 0, 5), (66, 1, 3)):
            f = (a+o) % 288; bass(f, ((0, LOW[t][i], d),), -1 if o in (0, 48) else -4)
        kick(a % 288, -1); kick((a+48) % 288, -4); [snap((a+24+48*q) % 288, -9, q) for q in (0, 1)]
        for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), PAD[t]): play(w, q, a % 288, 88, -21, .45, -5, rel=.5, att=.4)
        J = a+72; [harp((J+4+2.4*i) % 288, q, -15+.7*i, -.4+.1*i) for i, q in enumerate(GLISS[t])]; whoosh((J+9) % 288, .32, -13, 6, 0, tail=.35)
    for i in range(96): mput('hat', pick(SHAKE)(), 3*i, -19+(4 if i % 4 == 2 else 0)+rnd(.7), .3, -18)
if __name__ == '__main__': from ten.dot3.edit import END; write(film, END, gains=dict(tone=2))
