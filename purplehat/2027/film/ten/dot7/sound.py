"""The sound of "Count-in": 102.9 bpm, D minor. One, two, three are drums and a note each; four is empty, a held breath; the one is all of it. Bar by bar the band comes in and goes again, but four stays silent.
python ten/dot7/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.dot7.edit import END
A0, Q_ = 3, 3.5
ROOT = ('D2', 'D2', 'A#1', 'A#1', 'G1', 'A1'); TUNE = (('D5', 'F5', 'A5'), ('D5', 'G5', 'A5'), ('D5', 'F5', 'A#5'), ('F5', 'A#5', 'D6'), ('D5', 'G5', 'A#5'), ('C#5', 'E5', 'A5')); CH = (('D3', 'A3', 'F4'), ('D3', 'A3', 'F4'), ('D3', 'A#3', 'F4'), ('D3', 'A#3', 'F4'), ('D3', 'A#3', 'G4'), ('E3', 'A3', 'C#4'))
def film():
    band.tempo(Q_)
    for b in range(6):
        a = A0+56*b; full = b in (1, 2, 3, 4)
        # one: three balls land, the first flies up again
        kick(a, 2); put('drum', (S('drum_bass_hard', semis=-3, cut=.7, fade=.45), a, -1, 0, -9), (S('drum_tom_lo_hard', semis=-5, cut=.5, fade=.3), a, -4, -.3, -9), (S('drum_heavy_kick', cut=.4, fade=.2), a, -4, 0, -14)); bass(a, ((0, ROOT[b], 4),), 1); crash(a, -6 if b in (0, 3) else -12)
        hitall(a, ROOT[b], TUNE[b][2], -6)
        for i in range(3):
            f = a+14*i; pan = (-.45, 0, .45)[i]; put('drum', (S('drum_tom_%s_hard' % ('lo', 'mid', 'hi')[i], semis=(-3, -2, -1)[i], cut=.38, fade=.2), f, -2, pan, -9)); put('click', (V('Woodblock/wood_click_mp', semis=-3+3*i, cut=.05), f, -8, pan, -10), (K('chipLay1', semis=-4, cut=.05), f, -10, pan, -12))
            mar(f, TUNE[b][i], -3, 7, 1); chime(f, TUNE[b][i], -9, pan, .8); whoosh(f+4, .13, -15, 6+2*i, pan, tail=.16)
            put('click', (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=-7+4*i, cut=.09), f+.8, -7, pan, -9))
            i and put('drum', (S('drum_tom_%s_soft' % ('lo', 'mid', 'hi')[i], semis=-3, cut=.2, fade=.1), a+2.6, -13, pan, -12))          # the little hop
        if full:
            [mput('hat', pick(SHAKE)(), a+Q_*i, -17+(4 if i % 4 == 2 else 0)+rnd(.7), -.3, -18) for i in range(11)]; bass(a, ((3, ROOT[b], 1.6), (6, midi(ROOT[b])+7, 1.6), (8, midi(ROOT[b])+12, 2.2)), -1); [snap(a+q, -8, b) for q in (14, 28)]; kick(a+21, -6); stabs(a, CH[b], (3, 6, 8), -10)
        for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), CH[b]): play(w, q, a, 36, -20, .5, -7, rel=.10, att=.15)
        # four: one very high, very soft string, and the fall
        play('vln.sus', 'A6', a+40, 7, -31, .3, -5, rel=.1, att=.15); whoosh(a+55, .30, -11, -4, 0, tail=.05)
if __name__ == '__main__':
    R_ = [(0, 0)]
    for b in range(6): a = A0+56*b; R_ += [(a+37.5, 0), (a+41, -12), (a+48, -9), (a+54.5, 0)]
    write(film, END, tuple(R_), gains=dict(tone=1), room=(-4., .9))
