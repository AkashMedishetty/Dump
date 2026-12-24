"""The sound of "The floor that answers.": 120 bpm, 3 frames to a sixteenth, A major. Every pair of shoes has one instrument: trainers marimba, office shoes double bass, sandals harp, rain boots drums and horns, high heels piano and glockenspiel. A step is heard twice: the sole on the glass, and the note the floor gives back.
python ten/floor/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.floor.edit import END
SHAKE_ = [3*i for i in range(16)]
def sole(f, kind, g=0., pan=0.):
    """The sole on the glass."""
    i = int(f*7) % 5
    if kind == 'trainer': put('drum', (K('footstep0%d' % i, semis=1, cut=.16, fade=.08), f, -6+g, pan, -12), (K('bookPlace1', semis=3, cut=.07), f+1.6, -13+g, pan, -14))
    if kind == 'oxford': put('chair', (V('Woodblock/wood_click_mp', semis=-12, cut=.07), f, -4+g, pan, -10), (K('bookPlace2', semis=-3, cut=.10), f, -8+g, pan, -11), (V('Woodblock/wood_click_mp', semis=-7, cut=.05), f+2.4, -11+g, pan, -11))
    if kind == 'sandal': put('drum', (V('Slapstick/slapstick_quiet_rr%d' % (1+i % 2), semis=-7, cut=.09, fade=.04), f+2.2, -9+g, pan, -12), (K('footstep0%d' % (4+i), semis=-2, cut=.14), f, -9+g, pan, -13))
    if kind == 'boot': put('drum', (K('footstep0%d' % i, semis=-6, cut=.22, fade=.1), f, -3+g, pan, -10), (S('drum_heavy_kick', cut=.25, fade=.15), f, -8+g, pan, -14))
    if kind == 'pump': put('click', (V('Woodblock/wood_click_mp', semis=5, cut=.035), f, -6+g, pan, -10), (K('chipLay1', semis=1, cut=.04), f, -11+g, pan, -12))
def heels(f, m, g=-5., pan=0.): mput('tone', piano(midi(m), .16, .85), f, g, pan, -8); play('glock', midi(m), f, 3, g-7, .8, -6, 'tone', .4, pan=pan)
def horn(f, m, d=4., g=-7.): [play(w, midi(m)+o, f, d, g+x, .9, -7, 'brass', .06, .02) for w, o, x in (('hn.sus', 0, 0), ('tbn.sus', -12, 0))]
def film():
    band.tempo(3.); r = R.r; Q = 3.
    A_, FS, D_, E_ = ('A3', 'C#4', 'E4', 'A4'), ('A3', 'C#4', 'F#4', 'A4'), ('A3', 'D4', 'F#4', 'A4'), ('G#3', 'B3', 'E4', 'B4')
    # ------------------------------------------------ 0 a step, a note; again
    put('rattle', (K('cloth1', semis=5, cut=.35, fade=.2, hp=900), 3, -19, -.3, -12)); chord(-0+1, 58, ('A1', 'A2', 'E3', 'A3', 'C#4'), -25, .8, .8)
    for f, m, m2, g, p in ((12, 'A4', 'E5', -2, 0), (30, 'C#5', 'F#5', -3, -.3), (54, 'E5', 'A5', -2, .1)): sole(f, 'trainer', 1, p); marh(f+.5, m, g, 9); mar(f+3, m2, g-6, 7); chime(f+.5, m, g-8, p)
    sole(44, 'trainer', -3, -.3); marh(44.5, 'D5', -7); whoosh(24, .2, -15, 6, -.3, tail=.12); put('click', (K('ui/switch3', cut=.05), 12, -10, 0, -10), (K('ui/switch4', cut=.05), 30, -10, -.3, -10)); [mar(f, m, -14) for f, m in ((16, 'C#5'), (34, 'A5'))]
    # ------------------------------------------------ 60 walk, run
    groove(60, 12, -2, back=snap, tab=False, ghosts=False); bass(60, ((0, 'A1', 3), (4, 'E2', 2), (6, 'F#2', 2), (8, 'A2', 2), (10, 'B2', 2)), -4)
    for i, (f, m) in enumerate(((63, 'A4'), (73, 'C#5'), (82, 'E5'), (88, 'F#5'), (94, 'A5'))): sole(f, 'trainer', 2, .3*(-1)**i); marh(f+.4, m, -2, 6); mar(f+3, midi(m)+4 if m in ('A4', 'E5') else midi(m)+3, -7)
    [whoosh(f, .14, -14+i, 5+i, .4*(-1)**i, tail=.12) for i, f in enumerate((79, 85, 91))]; whoosh(95.5, .3, -8, 5, .5, tail=.12)
    # ------------------------------------------------ 96 at the edge: it thinks
    stop(96, 97.2, [(0, 0), (96, 0), (98.5, -16), (104, -50)]); put('rattle', (K('creak1', semis=7, cut=.28, fade=.15), 101, -15, -.2, -10)); play('cb.pizz', 'E2', 108, 5, -4, .6, -9); sole(108, 'oxford', -7, 0)
    for i, m in enumerate(('E5', 'G#5', 'B5')): f = 109.8+3.4*i; put('chair', (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=1+2*i, cut=.10), f, -8, -.2+.25*i, -9)); play('glock', m, f, 3, -14, .7, -5, 'tone', .4, pan=-.2+.25*i)
    sole(120, 'oxford', 3); bass(120, ((0, 'A1', 7),), 4); keys(120, ('A1', 'A2', 'E3', 'C#4'), 8, -6, .85); kick(120, -1); sole(130, 'oxford', 2, .1); bass(130, ((0, 'C#2', 5),), 3); hat(126, -12)
    # ------------------------------------------------ 132 sandals: a stroll
    groove(132, 6, -5, (0, 4), (2,), back=snap, tab=False, ghosts=False); [mput('hat', pick(SHAKE)(), 132+1.5*i, -15+(3 if i % 4 == 2 else 0), -.3, -16) for i in range(12)]
    for f, L in ((133, ('D4', 'F#4', 'A4', 'D5')), (144, ('E4', 'G#4', 'B4', 'E5'))): sole(f, 'sandal', 3); [harp(f+.7*i, m, -3-i*.6, -.3+.2*i) for i, m in enumerate(L)]
    bass(132, ((0, 'D2', 3), (4, 'E2', 2)), -4)
    # ------------------------------------------------ 150 the jump
    stop(150, 151, [(0, 0), (150, 0), (152.5, -14), (157, -45)]); put('rattle', (K('handleSmallLeather', semis=-2, cut=.3, fade=.15), 151, -7, 0, -11)); roll(152, 156, -16, -12, 1.); whoosh(158, .16, -7, 3, 0, tail=.3); horn(156, 'E4', 3, -9); play('vln.trem', 'E6', 157, 10, -22, .4, -5, rel=.05, att=.2)
    sole(168, 'boot', 5); hitall(168, 'A1', 'A4', 1); crash(168, 1); horn(168, 'A4', 7, -5); toms(168, -9, 1.5); swoosh(169, 5, .1, -7, 0, 1.); run(169, 1.4, ('A4', 'C#5', 'E5', 'F#5', 'A5', 'C#6', 'E6', 'F#6', 'A6'), -10, harp, .5); sole(177.3, 'boot', -4); play('hn.sus', 'E4', 177.3, 3, -12, .7, -7, 'brass', .05, .02)
    for i, m in enumerate(('E5', 'A5', 'C#6', 'F#5', 'A5', 'D6', 'E6')): f = 172+4*i; sole(f, 'pump', 2, -.6+.2*i) if f < 200 else 0; heels(f, m, -6 if i % 3 else -4, -.6+.2*i)
    # ------------------------------------------------ 192 everybody
    for b, (st, bs) in enumerate(((A_, ((0, 'A1', 3), (3, 'A1', 2), (6, 'C#2', 2), (8, 'F#1', 3), (11, 'F#1', 2), (14, 'G#1', 2))), (D_, ((0, 'D2', 3), (3, 'D2', 2), (4, 'E2', 2), (6, 'E2', 2))))): a = 192+48*b; groove(a, 16 if b == 0 else 8, 1.5); bass(a, bs, 2); stabs(a, st, (2, 6, 10, 14) if b == 0 else (2, 6), -8)
    crash(192, 0); T1 = ('A4', 'C#5', 'E5', None, 'F#5', 'E5', 'C#5', None, 'A5', 'F#5', 'E5', 'C#5', 'D5', 'F#5', 'A5', 'B5', 'A5', None, 'F#5', 'A5', 'B5', 'C#6', 'B5', 'E5'); [marh(192+3*i, m, -4 if i % 4 else -2) for i, m in enumerate(T1) if m]
    for h in range(204, 264, 12): sole(h, 'boot', -3, .4); horn(h, {204: 'C#4', 216: 'F#4', 228: 'F#4', 240: 'F#4', 252: 'E4'}[h], 2.6, -11)
    for h in range(204, 264, 12): sole(h, 'oxford', -1, -.4)
    [heels(196+8*i, m, -11, .5) for i, m in enumerate(('E6', 'C#6', 'F#6', 'A6', 'E6', 'F#6', 'D6', 'E6'))]; [(sole(h, 'sandal', -4, -.2), harp(h, m, -9, -.2), harp(h+1, m2, -11, 0)) for h, m, m2 in ((204, 'E5', 'A5'), (228, 'F#5', 'A5'), (252, 'E5', 'B5'))]; sole(228, 'trainer', 2); fill(258, 4, -9, 2, 1.5)
    # ------------------------------------------------ 264 one perfect slide
    stop(263.6, 264.6, [(0, 0), (264, 0), (266.5, -18), (272, -50)]); put('air', (K('cardSlide1', semis=-9, cut=.8, fade=.3), 264, 2, -.4, -9)); whoosh(272, .3, -7, -1, 0, tail=.5)
    for i in range(20): play('cb.pizz' if i % 4 == 0 else 'vc.pizz', midi('A3')-i*.8 if i % 4 else midi('A2')-i*.6, 264+.95*i, 1.6, -13+.05*i, .6, -9)
    [play('vc.trem', 'E3', 264, 19, -17, .5, -7, rel=.08, att=.1)]; snap(283, -8); sole(288, 'oxford', 5); bass(288, ((0, 'A1', 6),), 5); keys(288, ('A1', 'E3', 'A3', 'C#4'), 4, -7, .85); snap(288, -2, 2)
    # ------------------------------------------------ 300 the lamps go out; two stay
    put('chair', (K('metalLatch', semis=-3), 300, 2, 0, -5), (K('ui/switch5', semis=-5, cut=.1), 300, -4, 0, -6)); chord(301, 54, ('A1', 'E3', 'A3', 'B3', 'E4'), -21, .5, .6); chime(306, 'C#5', -5, -.3, 1.5); marh(306, 'C#5', -9); chime(318, 'E5', -5, .3, 1.5); play('cb.pizz', 'E2', 318, 8, -4, .7, -7); play('vln.trem', 'A5', 312, 24, -19, .4, -5, rel=.1, att=.6); [harp(313+2.3*i, m, -15+.4*i, -.3+.06*i) for i, m in enumerate(('A4', 'B4', 'C#5', 'E5', 'F#5', 'A5', 'B5', 'C#6', 'E6', 'F#6'))]
    chime(336, 'A5', -3, 0, 1.8); marh(336, 'A5', -6); bass(336, ((0, 'A1', 9),), 0); sole(342, 'trainer', -4, -.3); sole(348, 'oxford', -5, .3); marh(342.4, 'E5', -9); play('cb.pizz', 'A2', 348, 5, -7, .7, -8)
    # ------------------------------------------------ 352 up; plate after plate
    whoosh(372, .7, -8, -1, 0, tail=.6); L = ('A3', 'C#4', 'E4', 'F#4', 'A4', 'B4', 'C#5', 'E5', 'F#5', 'A5', 'B5', 'C#6', 'E6'); roll(366, 391, -24, -12, 1.5)
    for i in range(46): u = i/45; f = 358+34*u**.9; mar(f, L[min(12, int(u*12.99+rnd(.8)+.4)) if i else 0], -15+7*u); put('click', (K('ui/switch%d' % (4+i % 6), semis=2, cut=.04), f+.3, -15+2*u, rnd(.7), -10))
    bass(360, ((0, 'D2', 6), (8, 'E2', 6)), -1); [kick(f, -6+i) for i, f in enumerate((360, 372, 384))]; chord(360, 32, ('D2', 'D3', 'A3', 'F#4', 'A4'), -19, .8, .2)
    hitall(396, 'A1', 'A5', 0, True); crash(396, -1); chord(396, 92, ('A1', 'A2', 'E3', 'C#4', 'E4', 'A4', 'C#5'), -13, .1, 1.); keys(396, ('A1', 'E2', 'C#3', 'A3', 'E4'), 40, -7, .7, -6); [harp(400+3*i, m, -9, p) for i, (m, p) in enumerate((('A4', -.3), ('E5', 0), ('C#6', .3)))]
    for n, k in enumerate(('sandal', 'trainer', 'boot', 'oxford', 'pump')): [sole(384+2.2*n+5*i+s, k, -8, -.6+.3*n) for i in (0, 1) for s in (0, 10, 20)]
    for n, (k, fn) in enumerate((('sandal', lambda f: harp(f, 'C#5', -8)), ('trainer', lambda f: mar(f, 'E5', -9)), ('boot', lambda f: horn(f, 'E4', 2.5, -15)), ('oxford', lambda f: play('cb.pizz', 'A2', f, 4, -9, .7, -9)), ('pump', lambda f: heels(f, 'A5', -13)))): f = 432+3*n; sole(f, k, -9, -.6+.3*n); fn(f)
    harp(420, 'E5', -8, 0); harp(421, 'A5', -11, .1); pop(441, 5, -4); put('click', (K('ui/click3', cut=.05), 456, -1, 0, -10)); play('glock', 'E6', 456.5, 3, -8, .8, -6, 'tone', .4); play('glock', 'A6', 459.5, 5, -7, .8, -6, 'tone', .5); bass(456, ((0, 'A1', 8),), -5); [harp(f, m, -13, p) for f, m, p in ((468, 'F#5', -.3), (474, 'C#5', .2), (480, 'E5', 0))]
    # ------------------------------------------------ 488 one by one they go; the last one stays, and that is the beginning
    for i in range(30): u = i/29; f = 488+27*u**.85; mar(f, L[::-1][min(12, int(u*12.99))], -13-3*u); put('click', (K('ui/switch%d' % (4+i % 6), semis=-3, cut=.04), f, -15, rnd(.7), -10))
    for n, k in enumerate(('sandal', 'trainer', 'boot', 'oxford', 'pump')): [sole(494+1.3*n+4*i, k, -9, -.6+.3*n) for i in (0, 1)]
    whoosh(516, .5, -7, -2, 0, tail=.45); chime(520, 'A4', -9, 0, 1.6)
RIDE = ((0, 0), (59, 0), (60, .5), (95, 1), (97, 0), (120, 1), (150, 0), (167, -1), (168, 2), (191, 1.5), (192, 2), (263, 2), (265, 0), (300, 0), (352, -.5), (392, .5), (396, 1.5), (430, -.5), (486, -1.5), (520, -1), (528, 0))
if __name__ == '__main__': write(film, END, RIDE, gains=dict(tone=1), room=(-2.5, 1.3))
