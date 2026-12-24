"""The sound of "2 June.": 90 bpm, 4 frames to a sixteenth, D major. A low string note before sunrise, a horn when the first ray comes, big drums from far away, a harp of shadows that run into place, and one blow when they fit. Then water.
python ten/formation/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
def drum_(f, g=0., n='D3', far=True): put('drum', (pitched(VP+'Timpani/Timpani2_Hit_v4_rr1_Sum.wav', 180.5, n, cut=.9, fade=.5), f, g-3, -.1, -3 if far else -7), (P('BDrumNewhit_v5_rr1_Sum', semis=-5, cut=.6, fade=.3), f+.05, g-1, .1, -3 if far else -8), (V('Cajon/Cajon_hit1_fff_rr1', semis=-9, cut=.3), f, g-7, 0, -5))
def stone_(f, g=0., st=0., pan=0.): put('chair', (K('bookPlace1', semis=-9+st, cut=.12), f, g-3, pan, -8), (V('Woodblock/wood_click_mp', semis=-14+st, cut=.09), f, g-8, pan, -9))
def drip(f, m, g=-8., pan=0.): put('tone', (tone('marimba', midi(m), .3, .9, .4), f, g, pan, -4)); put('click', (K('chipLay2', semis=9, cut=.04), f, g-9, pan, -7))
def film():
    band.tempo(4.); r = R.r
    # ------------------------------------------------ 0 before sunrise
    pad(-4, 104, (('cb.sus', 'D1'), ('cb.sus', 'D2'), ('vc.sus', 'A2')), -11, .4, .8); pad(4, 92, (('vla.trem', 'D4'), ('vln.trem', 'A4')), -23, 1.2, .6)
    [harp(f, m, -13, p) for f, m, p in ((4, 'D5', -.4), (20, 'A5', .3), (36, 'E5', -.1))]; put('rattle', (K('cardSlide4', semis=-14, cut=1.2, fade=.5, lp=2600), 6, -17, -.3, -8), (K('cloth2', semis=-7, cut=1., fade=.5, hp=500), 26, -19, .3, -8)); drum_(16, -13); drum_(32, -11)
    # 48 the first ray
    brass(44, 26, 'D4', -12); brass(64, 32, 'A4', -9); pad(46, 54, (('vc.sus', 'D3'), ('vla.sus', 'F#4'), ('vln.sus', 'A4'), ('vln.sus', 'D5')), -16, 1.0, .5); [harp(48+4*i, m, -9, -.5+.13*i) for i, m in enumerate(('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'))]; drum_(48, -6); drum_(64, -7); drum_(72, -10); drum_(80, -5); cymb(95.5, -10, 1.2)
    # ------------------------------------------------ 96 the shadows run
    for a, k in ((96, -6), (128, -4), (160, -2)): [drum_(a+q, k+g, 'D3' if q % 16 == 0 else 'A2') for q, g in ((0, 0), (12, -5), (16, -2), (24, -6), (28, -4))]
    pad(96, 110, (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vc.sus', 'A3')), -14, .3, .1); L = ('D4', 'E4', 'F#4', 'A4', 'B4', 'A4', 'F#4', 'E4')
    for i in range(24): play('vla.spic' if i < 12 else 'vln.spic', midi(L[i % 8])+(0 if i < 12 else 12), 100+4*i, 2.6, -15+.35*i, .7, -8)
    ev = []; f = 104.
    while f < 205: ev.append(f); f += max(.7, 5.2*(1-(f-104)/108)**1.1)
    [stone_(q, -15+7*(q-104)/100, -3+9*(q-104)/100, rnd(.8)) for q in ev]; [whoosh(q, .5, -17+i, 2+i, .5*(-1)**i, tail=.2) for i, q in enumerate((124, 150, 176, 198))]
    [brass(a, d, m, g) for a, d, m, g in ((128, 16, 'B3', -13), (144, 16, 'D4', -12), (160, 16, 'E4', -11), (176, 24, 'F#4', -9))]; roll(184, 206, -26, -11, 2.); cymb(207.4, -5, 1.4)
    # ------------------------------------------------ 208 it fits
    drum_(208, 5, 'D3', False); drum_(208, 1, 'A2'); crash(208, -1); hitall(208, 'D2', 'A4', 0, True); chord(208, 62, ('D1', 'D2', 'A2', 'F#4', 'A4', 'D5', 'F#5'), -8, .05, .5); brass(208, 30, 'D5', -5); brass(240, 24, 'A4', -7); [play('tbn.sus', m, 208, 46, -10, .85, -6, 'brass', .3, .03) for m in ('D3', 'A3')]
    [drum_(208+q, g, n) for q, g, n in ((16, -4, 'D3'), (32, -1, 'D3'), (44, -6, 'A2'), (48, -3, 'A2'), (56, -5, 'D3'))]; [harp(212+4*i, m, -8, -.4+.1*i) for i, m in enumerate(('D5', 'F#5', 'A5', 'D6', 'E6', 'F#6', 'A6'))]
    # 268 it falls apart, we pass over the rock
    [stone_(268+2.2*i, -9-.35*i, 6-.5*i, rnd(.8)) for i in range(18)]; swoosh(312, -3, .9, -9, 0, .6); chord(270, 60, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4'), -13, .5, .6); drum_(272, -6, 'A2'); drum_(288, -5, 'D3'); drum_(304, -8, 'A2'); drum_(320, -7, 'D3')
    # ------------------------------------------------ 326 water
    W_ = ('D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6'); [drip(326+1.7*i+rnd(.4), W_[(i*3+i//5) % 8], -13+rnd(2), rnd(.7)) for i in range(26)]; put('rattle', (K('chipsHandle3', semis=8, cut=1.6, fade=.6, hp=1800), 330, -20, -.2, -6), (K('chipsHandle5', semis=9, cut=1.4, fade=.6, hp=1800), 350, -21, .2, -6)); chord(328, 60, ('D2', 'A2', 'D3', 'F#4', 'A4', 'D5'), -14, .8, .8)
    [dot(359+3*i, k, -1) for i, k in enumerate(('D', 'A', 'F'))]; keys(376, ('D2', 'A2', 'F#3', 'A3', 'D4'), 40, -9, .6, -5); drum_(376, -9)
    chord(390, 72, ('B1', 'B2', 'F#3', 'D4', 'F#4', 'A4', 'D5'), -14, .8, .8); [harp(f, m, -11, p) for f, m, p in ((398, 'F#5', -.3), (404, 'A5', 0), (410, 'D6', .3))]; brass(396, 28, 'F#4', -15)
    # 424 a question; a button, pressed once: sent
    harp(424, 'A5', -8, -.1); harp(428, 'D6', -10, .1); chord(440, 62, ('G1', 'D2', 'B2', 'F#4', 'B4', 'D5'), -15, .8, .9); pop(446, 7, -6, .1); put('click', (K('ui/click3', cut=.05), 464, -8, .05, -9), (K('ui/switch4', semis=3, cut=.05), 464, -11, .05, -10)); [play('glock', m, f, 5, -7+i, .85, -6, 'tone', .4, pan=.1) for i, (f, m) in enumerate(((466, 'A5'), (470, 'D6')))]
    # 488 down to the rock again
    swoosh(500, -4, .5, -8, 0, .6); drum_(504, -9, 'D3'); pad(490, 26, (('cb.sus', 'D1'), ('cb.sus', 'D2')), -13, .5, .5)
RIDE = ((0, -3), (40, -2), (64, 0), (96, 0), (180, 1), (205, 0), (208, 3), (262, 2), (300, 0), (330, 0), (400, 0), (480, -1), (512, -3))
if __name__ == '__main__': from ten.formation.edit import END; write(film, END, RIDE, loud=-13.8)
