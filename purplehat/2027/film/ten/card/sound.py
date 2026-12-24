"""The sound of the closing shot, 120 bpm, D major, two bars: six knocks for three letters and three dots, a held chord, a soft note for the question, a button that is pressed once.
python ten/card/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.card.edit import END, POP
def film(O=6):
    put_ = R.M.put; R.M.put = lambda k, h, f, *a, **q: put_(k, h, f+O, *a, **q)                       # six frames of bare wall first, so that the hit falls on the beat
    band.tempo(3.); L = [(POP['P'], 'D5'), (POP['h'], 'F#5'), (POP['E'], 'A5')]
    whoosh(0, .22, -9, 5, -.2, tail=.12); hitall(0, 'D2', 'F#4', -4)
    for i, (f, m) in enumerate(L): marh(f, m, -5); pop(f, 2*i, -6, .4*(i-1)); put('chair', (K('cardPlace1', semis=-2+2*i, cut=.10), f, -7, .3*(i-1), -12))
    [dot(f, k, -1) for f, k in zip(POP['dots'], 'ADF')]
    chord(0, 60, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'), -14, .10, .7); chord(48, 46, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4'), -15, .5, .6)
    bass(0, ((0, 'D2', 4), (6, 'A1', 2), (8, 'B1', 4), (14, 'A1', 2), (16, 'G1', 6), (24, 'A1', 5)), -4); [snap(f, -9, i) for i, f in enumerate((12, 36, 60))]
    harp(16, 'A4', -8, -.3); harp(19, 'D5', -9, -.1); harp(26, 'B4', -9, .1); harp(29, 'F#5', -10, .3)                      # the question, word by word
    pop(30, 7, -6, 0); mar(30, 'D5', -8)                                                                                 # the button
    put('click', (K('ui/switch7', cut=.08), 54, -2, 0, -10), (K('metalClick', semis=7, cut=.06), 54, -12, .1, -10)); chime(56, 'A5', -7, -.15, .9); chime(59, 'D6', -5, .15, 1.2)      # pressed, and sent
    harp(66, 'F#4', -11, -.2); harp(72, 'A4', -11, 0); harp(78, 'E5', -12, .2); whoosh(94, .30, -13, 5, .2, tail=.05)
RIDE = ((0, 0), (14, 0), (18, -1), (96, -1))
if __name__ == '__main__': write(film, 96, RIDE)
