"""The sound of "Staircase": 120 bpm, D major. A step is a tone: the bass goes down with the stair and never arrives, because every tone is played in several octaves, and the low ones fade out while high ones fade in.
Every contact is a knock of steel on stone and a note, on its own frame: three to a beat, the chord of that step, broken downwards. When the three lie down as the dots of the mark, they are its three notes.
python ten/dot1/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.dot1.edit import T, LAND, JUMP, END
DEG = (62, 61, 59, 57, 55, 54, 52, 57)                                                     # the falling bass: D C# B A G F# E, and A to turn round
TRIAD = ((62, 66, 69), (61, 64, 69), (59, 62, 66), (57, 62, 66), (55, 59, 62), (54, 57, 62), (52, 55, 59), (57, 61, 64))          # D, A, Bm, D, G, D, Em, A
STEP = {**{k: k % 8 for k in range(16)}, 17: 4, 18: 7}                                     # which of them belongs to step k of the loop
def height(k):
    """How far down the stair we are, in octaves, without an end: 0 .. 1 within eight steps."""
    return (k % 8)/8. if k < 17 else (4+(k-17)*2)/8.
def octaves(m, k, mid, wide):
    """The same tone in every octave, loud in the middle, silent at both ends."""
    out = []
    for o in range(-3, 5):
        q = m+12*o; d = (q-mid)/12.
        if abs(d) < wide*1.9: out.append((q, -8.7*(d/wide)**2))
    return out
def knock(f, i, g=0.):
    """A lacquered steel ball on terrazzo: a hard click, a short dark body, and the slab behind it."""
    pan = (-.3, .05, .32)[i]; put('click', (V('Woodblock/wood_click_mp', semis=9-2*i+rnd(.5), cut=.03), f, g-9, pan, -11), (K('metalClick', semis=3-2*i+rnd(.6), cut=.045), f, g-13, pan, -11), (K('chipLay1', semis=-4-2*i+rnd(.5), cut=.05), f, g-10, pan, -11))
    put('drum', (V('Cajon/Cajon_hit1_f_rr%d' % (1+i % 2), semis=2-2*i, cut=.09), f, g-8, pan, -13), (S('drum_tom_lo_hard', semis=5-2*i, cut=.16, fade=.08), f, g-10-2*(i < 2), pan, -14))
def contact(f, k, i, g=0.):
    pan = (-.3, .05, .32)[i]; c = TRIAD[STEP[k]]; m = c[2-i]; knock(f, i, g-(0, 1.2, 0)[i])
    for q, a in octaves(m, k, 74, 1.05): play('marimba', q, f, 9, g-2.5+a-(1.5 if i == 1 else 0), .85, -7, 'tone', .7, pan=pan)
    if i == 0:
        for q, a in octaves(m, k, 90, .8): play('glock', q, f, 8, g-13+a, .8, -5, 'tone', .8, pan=pan)
    if i == 2:                                                                            # the one on the beat carries the bass and the harp
        for q, a in octaves(DEG[STEP[k]], k, 45, .85): play('vc.pizz' if q > 47 else 'cb.pizz', q, f, 8, g-3+a, .85, -13)
        for q, a in octaves(DEG[STEP[k]], k, 62, .8): harp(f, q, g-9+a, .15)
def film():
    band.tempo(3.)
    for i in range(3):
        for k in list(range(16))+[17, 18]: f = T[i][k]; contact(f % END, k, i, 0. if f >= 0 else 0.)
    for k in range(16):                                                                   # strings lie under it, a chord to two steps
        if k % 2 == 0:
            for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), TRIAD[STEP[k]]): play(w, q+(0 if w != 'vln.sus' else 0), 12*k, 23, -20-(2 if k < 2 else 0)+.35*max(0, k-8), .45, -5, rel=.5, att=.3)
    for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), TRIAD[4]): play(w, q, 262, 13, -20, .45, -5, rel=.4, att=.2)
    for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), TRIAD[7]): play(w, q, 275, 13, -20, .45, -5, rel=.4, att=.2)
    for i in range(96):
        f = 3*i; q = 0 if f < LAND-24 or f >= JUMP+10 else 99
        if not q: mput('hat', pick(SHAKE)(), f, -19+(4 if i % 4 == 2 else 0)+rnd(.7), .3, -18)
    [snap(12*k, -10, k) for k in range(1, 14, 2)]; [kick(24*k, -5) for k in range(7)]; kick(264, -5)
    # ---- the mark is complete
    cymb(LAND, -9, 1.0); [knock(LAND, i, 1.) for i in range(3)]; kick(LAND, 1.)
    for f_, k_ in ((LAND, 'A'), (LAND, 'D'), (LAND, 'F')): R.dot(f_, k_, -1.)
    chord(LAND, 46, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -13., .03, 1.2); [harp(LAND+1.2*j, m, -8-.4*j, -.4+.12*j) for j, m in enumerate(('D3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5'))]; bass(LAND, ((0, 'D2', 8),), 1)
    # ---- and the step throws them on
    whoosh(JUMP+4, .3, -8, 4, 0, tail=.45); put('drum', (S('drum_tom_lo_hard', semis=-3, cut=.4, fade=.2), JUMP, -4, 0, -10), (V('Cajon/Cajon_hit1_fff_rr1', semis=-2, cut=.12), JUMP, -6, 0, -12)); [harp(JUMP+1.5*j, m, -10+.4*j, -.35+.1*j) for j, m in enumerate(('G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5'))]
if __name__ == '__main__': write(film, END, gains=dict(tone=2))
