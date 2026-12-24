"""The sound of "Cradle": 120 bpm, E minor. The clicks are the clock: steel on steel, once a second, left and right, each with a note. Between them the ball sings through the air. Bass and drums play round the clock, never on top of it.
python ten/dot5/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.dot5.edit import CLICK, END
A0 = 4; NOTES = ('E5', 'B5', 'G5', 'D6', 'E5', 'B5', 'C6', 'G5', 'A5', 'E6', 'B5', 'F#5')
def click(f, n):
    big = n == 7; pan = -.45 if n % 2 == 0 else .45; g = 2 if big else 0
    put('click', (K('metalClick', semis=-7, cut=.10), f, 0+g, pan, -7), (V('Woodblock/wood_click_mp', semis=5, cut=.05), f, -3+g, pan, -9), (V('Anvil/Anvil_Hit1_v3_rr1_Mid', semis=4, cut=.35, fade=.3), f, -7+g, pan, -6), (P('BDrumNewhit_v3_rr1_Sum', semis=3, cut=.12), f, -8+g, 0, -14))
    put('click', (K('metalClick', semis=-6, cut=.06), f+.55, -9, 0, -9), (K('metalClick', semis=-5, cut=.05), f+1.1, -13, -pan, -9))          # the shock runs through the row
    play('glock', NOTES[n], f, 16, -10, .9, -5, 'tone', 1.0, pan=pan); chime(f, NOTES[n], -7, pan, 1.3); play('marimba', midi(NOTES[n])-12, f, 8, -8, .85, -7, 'tone', .6, pan=pan)
    whoosh(f+12, .42, -14 if not big else -10, -5, -pan if n % 2 else -pan, tail=.30)                      # out and back
def film():
    band.tempo(3.); [click(f, n) for n, f in enumerate(CLICK)]
    B = (('E2', 'E2', 'G2', 'B2'), ('E2', 'D2', 'E2', 'G2'), ('C2', 'C2', 'E2', 'G2'), ('C2', 'B1', 'C2', 'E2'), ('A1', 'A1', 'C2', 'E2'), ('B1', 'B1', 'D#2', 'F#2')); PADS = (('E3', 'B3', 'G4'), ('E3', 'B3', 'G4'), ('E3', 'C4', 'G4'), ('E3', 'C4', 'G4'), ('E3', 'A3', 'C4'), ('F#3', 'B3', 'D#4'))
    for b in range(6):
        a = A0+48*b; quiet = b == 3
        bass(a, [(i, m, d) for i, m, d in zip((0, 6, 10, 14), B[b], (5, 3, 3, 2))], -1); kick(a, -3); quiet or kick(a+18, -6); kick(a+30, -5); [snap((a+q) % END, -9, q) for q in (12, 36)]
        [mput('hat', pick(SHAKE)(), (a+3*i) % END, -18+(4 if i % 4 == 2 else 0)+rnd(.7), .3, -18) for i in range(16)]
        for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), PADS[b]): play(w, q, a, 47, -20, .45, -5, rel=.5, att=.35)
        for i, m in enumerate((PADS[b]*3)[:6]): play('vla.spic', midi(m)+(12 if i > 2 else 0), (a+3*(1+2*i+(i > 2))) % END, 1.5, -15, .6, -10)
    whoosh(160, .5, -5, 3, -.3, tail=.4); by(158, -8, -2, .5); crash(172, -9); swoosh(112, -4, .4, -11, 0, .4); whoosh(232, .5, -10, -3, 0, tail=.5)
if __name__ == '__main__': write(film, END, gains=dict(tone=1))
