"""The sound of "Monsoon": 110.8 bpm, A minor to C major. Every drop that is seen is heard on its frame, on its vessel: small steel rings high, pots low, tabla and tin are the drums. Alone at first, then a groove; with the sun come bass and strings; then the one bowl again.
python ten/dot4/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.dot4.score import *
def plop(f, st, g, pan): put('click', (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=st, cut=.07, fade=.04), f, g, pan, -9), (K('chipLay2', semis=st-6, cut=.05), f, g-6, pan, -12))
def drop(f, v, a, k):
    kind, R, h, x, y = VESSELS[v]; pan = max(-.8, min(.8, x/75.)); far = min(8., max(0., (y+20)/14.)); solo = f < 104 or f > 262; g = -4-.6*far+(3 if solo else 0)
    if v in NOTE:
        m = midi(NOTE[v]); steel = kind in ('bowl', 'katori', 'tumbler')
        if steel: play('glock', m if m >= 79 else m+12, f, 14, g-7, .85, -5, 'tone', 1.0, pan=pan); chime(f, NOTE[v], g-5, pan, 1.5 if solo else .7); put('cups', (P('Triangle6-HitFM_v2_rr%d_Sum' % (1+k % 2), semis=(m-88)*.5, cut=.10), f, g-13, pan, -10))
        else: play('marimba', m, f, 8, g-3, .85, -7, 'tone', .6, pan=pan); put('click', (V('Anvil/Anvil_Hit2_v1_rr1_Mid', semis=(m-70)*.6, cut=.30, fade=.2), f, g-13, pan, -8))
        plop(f, (m-76)*.45, g-5, pan)
        if solo: plop(f+10.5, (m-76)*.45+5, g-12, pan)                                                    # the bead of the jet falls back
    elif kind == 'bucket': kick(f, -3); put('drum', (S('drum_tom_lo_hard', semis=-3 if v == 5 else 0, cut=.4, fade=.25), f, -6, pan, -9)); plop(f, -10, -8, pan)
    elif kind == 'dayan': mput('tabla', T(('na', 'te1', 'tas1')[k % 3], cut=.35, fade=.15), f, -5, pan, -10)
    elif kind == 'bayan': mput('tabla', T(('ghe4', 'ghe8', 'ghe2')[k % 3], cut=.5, fade=.2), f, -5, pan, -10)
    elif kind == 'tin': put('drum', (K('metalPot3', semis=-2, cut=.16, fade=.08), f, -5, .5, -8), (S('drum_snare_soft', cut=.18, fade=.08), f, -9, .4, -10), (V('Brake Drum/BrakeDrum1_YarnM_v2_rr1_Mid', semis=3, cut=.2, fade=.1), f, -13, .5, -8))
def film():
    band.tempo(STEP)
    for k, (f, v, a) in enumerate(HIT): drop(f, v, a, k)
    r = R.r                                                                                           # the small rain: hundreds of tiny taps, more and fewer
    for i in range(620):
        f = float(r.uniform(60, 285)); p = np.interp(f, (60, 84, 118, 226, 262, 285), (.03, .1, 1, 1, .12, 0))
        if r.random() < p: mput('hat', (V('Shaker, Small/%s' % 'x') if False else K('chipLay%d' % (1+i % 3), semis=float(r.uniform(6, 14)), cut=.025, fade=.015, hp=2600)), f, -24+rnd(3), rnd(.8), -14)
    [mput('hat', pick(SHAKE)(), 105+STEP*i, -18+(4 if i % 4 == 2 else 0)+rnd(.6), -.3, -18) for i in range(46)]
    play('cb.sus', 'A1', 78, 26, -22, .4, -6, rel=.5, att=.8); put('drum', (S('drum_bass_soft', semis=-7, cut=1.2, fade=.8), 86, -16, -.3, -3), (S('drum_bass_soft', semis=-9, cut=1.2, fade=.8), 92, -18, .2, -3))          # far thunder
    whoosh(103, .5, -11, 0, 0, tail=.2)
    for b, L in ((2, ((0, 'A1', 5), (6, 'A1', 2), (10, 'E2', 3), (14, 'G2', 2))), (3, ((0, 'F1', 5), (6, 'F1', 2), (10, 'C2', 3), (14, 'E2', 2))), (4, ((0, 'C2', 5), (6, 'C2', 2), (10, 'G1', 4), (14, 'G1', 2)))): bass(1+52*b, L, 0)
    for a, N_ in ((105, ('A3', 'E4', 'C5')), (157, ('A3', 'F4', 'C5')), (209, ('G3', 'E4', 'C5'))):
        for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), N_): play(w, q, a, 50 if a < 200 else 62, -21 if a < 150 else -17, .5, -5, rel=.7, att=.4)
    [brass(a, d, m, -13) for a, d, m in ((157, 20, 'C5'), (183, 20, 'E5'), (209, 30, 'G5'))]; crash(157, -8); [harp(150+1.0*i, m, -10, -.4+.1*i) for i, m in enumerate(('C5', 'E5', 'G5', 'A5', 'C6', 'E6', 'G6'))]
    bass(261, ((0, 'A1', 7),), -4)
if __name__ == '__main__': write(film, END, gains=dict(tone=2, tabla=1), room=(-1., 1.7))
