"""The sound of "Who should you meet?": 110.8 bpm, E major. Arjun is a marimba, Leela a viola. They have the same little tune, and each plays it alone, until they clink; then they play it together. The thread is a harp.
python ten/meet/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
E_, A_, B_, C_, F_ = ('E4', 'G#4', 'B4', 'E5'), ('E4', 'A4', 'C#5', 'E5'), ('F#4', 'B4', 'D#5', 'F#5'), ('E4', 'G#4', 'C#5', 'E5'), ('F#4', 'A4', 'C#5', 'F#5')
def arj(f, m, g=-4., d=5): mar(f, m, g, d); play('marimba', midi(m)-12, f, d, g-8, .7, -8, 'tone', .4, pan=-.2)
def lee(f, m, g=-6., d=6, hard=.7): play('vla.sus', m, f, d, g, hard, -7, rel=.18, att=.03, pan=.25)
def lee_(f, m, g=-6.): play('vla.spic', m, f, 2, g, .8, -8, pan=.25)
def tock(f, g=0., st=0, pan=0.): put('chair', (K('cardPlace%d' % (1+abs(int(st)) % 3), semis=-4+st, cut=.09), f, g, pan, -10), (V('Woodblock/wood_click_mp', semis=-6+st, cut=.09), f, g-3, pan, -10), (K('metalClick', semis=6+st, cut=.07, hp=1500), f+.3, g-9, pan, -9))
def creak(f, g=-13., pan=0., st=3): put('rattle', (K('cloth%d' % (1+int(f) % 4), semis=st, cut=.4, fade=.25, hp=500), f, g, pan, -12), (K('metalClick', semis=9, cut=.05, hp=2500), f+1.5, g-6, pan, -10))
def clink(f, g=-8., pan=0., st=0.): put('click', (V('Finger Cymbals/Fing_Cymb' if FC else 'Hand Chimes/x', semis=st, cut=.9, fade=.6, hp=1200) if FC else K('metalClick', cut=.1), f, g, pan, -6), (K('metalClick', semis=10+st, cut=.06, hp=1800), f, g-3, pan, -9))
def film():
    band.tempo(3.25); q = 3.25; r = R.r
    # ------------------------------------------------ 0 two who do not know each other
    [arj(f, m, g) for f, m, g in ((0, 'E4', -6), (6.5, 'G#4', -6))]; creak(0, -13, -.3); by(9, -14, 2, -.3); tock(14, 1, 0, 0); arj(14, 'B4', -4); lee_(17, 'B4', -5); lee_(20.5, 'G#4', -8); creak(22, -14, .3, 5); [play('cb.pizz', m, f, 3, -7, .7, -12) for f, m in ((0, 'E2'), (14, 'B1'))]
    creak(39, -10, -.35, 1); creak(41, -11, .35, 4); lee_(41, 'D#4', -10); play('vc.pizz', 'E3', 45.5, 2, -9, .6, -10)          # silence between 26 and 39: they hold their breath
    # ------------------------------------------------ 52 what he likes, written in light
    bass(52, ((0, 'E2', 4), (4, 'B1', 3), (8, 'C#2', 3)), -4); [key(57+1.6*i, -9, i) for i in range(8) if i != 3]; [arj(f, m, -7) for f, m in ((57, 'E5'), (61.75, 'G#5'), (65, 'B5'), (71.5, 'G#5'))]; [snap(f, -13, i) for i, f in enumerate((65,))]
    [harp(73+1.05*i, m, -9+.2*i, -.4+.05*i) for i, m in enumerate(('E4', 'F#4', 'G#4', 'B4', 'C#5', 'E5', 'F#5', 'G#5', 'B5', 'C#6', 'E6', 'G#6', 'B6'))]; whoosh(82, .25, -11, 6, .2, tail=.25); creak(82, -10, .3, 5); lee_(83, 'C#5', -6); lee_(87, 'E5', -7); whoosh(92, .4, -6, 1, .6, tail=.2)
    # ------------------------------------------------ 91 through the hall
    kick(91, -2); groove(104, 16, -2, (0, 3, 6, 10), (4, 12)); bass(91, ((0, 'E2', 2), (2, 'B1', 1.5)), -1); bass(104, ((0, 'E2', 3), (3, 'E2', 1), (4, 'C#2', 3), (7, 'C#2', 1), (8, 'A1', 3), (11, 'A1', 1), (12, 'B1', 3), (15, 'B1', 1)), 0); arp(91, ('E5', 'B4', 'G#4', 'B4'), 4, -13)
    for i, (f, m, no) in enumerate(((104, 'E5', ('D#5', 'C5')), (117, 'G#5', ('E5', 'C#5')), (130, 'C#6', ('A5', 'F5')))):          # each is asked, and shakes its head
        pan = (-.3, .3, -.3)[i]; [harp(f-4+1.*j, m_, -11, pan) for j, m_ in enumerate((E_, C_, A_)[i])]; marh(f, m, -3); chime(f, 'E5', -14, pan, .4); [(play('vln.pizz' if 0 else 'vln.spic', n, f+5+3.25*j, 1.6, -9, .8, -9, pan=pan), tock(f+5+3.25*j, -7, 5-2*j, pan)) for j, n in enumerate(no)]; whoosh(f+11, .22, -11, 3+i, -pan, tail=.12); arp(f+3.25, (E_, C_, A_)[i], 3, -15)
    groove(156, 6, -1, (0, 3), (4,)); run(143, 1.625, ('E5', 'G#5', 'B5', 'C#6', 'B5', 'G#5', 'F#5', 'G#5', 'A5', 'C#6', 'E6', 'C#6', 'B5', 'A5', 'G#5', 'F#5', 'E5', 'F#5', 'G#5', 'B5', 'C#6', 'E6', 'F#6', 'G#6'), -10, harp, .1); bass(143, ((0, 'F#2', 2), (2, 'F#2', 2), (4, 'B1', 2), (6, 'B1', 2), (8, 'C#2', 2), (10, 'D#2', 2)), 0); arp(143, ('F#4', 'A4', 'C#5', 'F#5'), 11, -11); [by(f, -12, 2+i % 4, .7*(-1)**i) for i, f in enumerate((145, 149, 153, 158, 162, 167, 171, 176))]; riffle([(143+38*u, rnd(.9), 50.) for u in r.random(90)], -17, 6., 50., 'cards', -12); swoosh(182, -3, 1., -9, 0, .8)
    # ------------------------------------------------ 182 two threads
    pad(178, 18, (('vla.trem', 'F#4'), ('vln.trem', 'B4'), ('vc.trem', 'B2')), -18, .5, .1); cymb(194.6, -10, .8); [harp(184+1.3*i, m, -8, -.7+.08*i) for i, m in enumerate(('B4', 'C#5', 'D#5', 'F#5', 'G#5', 'A5', 'B5', 'D#6'))]; [harp(184.6+1.3*i, m, -10, .7-.08*i) for i, m in enumerate(('B5', 'A5', 'G#5', 'F#5', 'E5', 'D#5', 'C#5', 'B4'))]
    hitall(195, 'E2', 'B4', -2, True); chime(195, 'E5', -4, 0, 1.6); clink(195, -9, .1); T = ((0, 'E5'), (2, 'G#5'), (4, 'B5'), (7, 'C#6'), (8, 'B5'), (10, 'G#5'), (12, 'E5'))
    [creak(f, -12, p, 4) for f, p in ((198, -.3), (199.5, .3))]; tock(207, -7, 3); groove(208, 16, -1); bass(195, ((0, 'E2', 3),), 0); bass(208, ((0, 'E2', 3), (3, 'E2', 1), (4, 'G#1', 3), (8, 'A1', 3), (11, 'A1', 1), (12, 'B1', 3)), 0); [marh(208+q*i, m, -4) for i, m in T]; stabs(208, E_, (3, 6), -10); stabs(208, A_, (10, 14), -10); brass(221, 25, 'B4', -14); chord(208, 52, ('E2', 'E3', 'B3', 'E4', 'G#4', 'B4', 'E5'), -15, .6, .5)
    N_ = ('E5', 'F#5', 'G#5', 'B5', 'C#6', 'E6', 'F#6', 'G#6', 'B6', 'C#7', 'E7')                                      # light finds light: at first a few, then everywhere
    for u in np.sort(r.random(64)): f = 217+44*u**.75; play('glock', N_[int(r.integers(len(N_)))], f, 4, -19+4*u+rnd(1.5), .6, -4, 'tone', .4, pan=rnd(.8))
    [harp(221+1.625*i, N_[i % 11], -11+.1*i, rnd(.6)) for i in range(20)]; swoosh(236, 1, .8, -9, 0, 1.2); roll(247, 259, -26, -15)
    # 260 it all goes out of hearing
    chord(260, 20, ('A2', 'E3', 'A3', 'C#4', 'E4'), -16, .2, .6); harp(260, 'E6', -11, .3); harp(266, 'C#6', -13, .2); bass(260, ((0, 'A1', 6),), -4)
    # ------------------------------------------------ 273 home again, tired
    [arj(f, m, g, 7) for f, m, g in ((276, 'B4', -8), (282.5, 'G#4', -10), (292, 'E4', -13))]; harp(279, 'G#5', -15, .2); harp(286, 'E5', -18, .1); play('cb.pizz', 'E2', 292, 5, -12, .5, -10)          # then nobody plays for a second
    creak(306, -8, .3, 3); creak(311, -11, .3, 6); lee(314, 'B4', -9, 6, .5); lee(320, 'G#4', -10, 5, .5); arj(320.5, 'B4', -9); chime(321, 'B4', -17, .1, .6); harp(322, 'E5', -11, 0); harp(323.6, 'B5', -10, .1); chime(325, 'E5', -11, .1, .7)
    creak(327, -10, -.3, 1); creak(328, -10, .3, 2); pad(325, 12.5, (('vla.trem', 'B4'), ('vln.trem', 'F#5'), ('vc.sus', 'B2')), -19, .4, .05); whoosh(337.5, .35, -10, 4, 0, tail=.02); stop(336.8, 337.8, [(0, 0), (336.9, 0), (337.8, -26), (339, -40)])
    # 338 like glasses
    clink(338, 2, 0, 0); clink(338.4, -4, .1, 4); chime(338, 'E5', -2, -.1, 1.8); chime(338, 'B4', -5, .1, 1.8); tock(338, 0, 4); hitall(338, 'E2', 'G#4', -5, True); chord(338, 30, ('E2', 'E3', 'B3', 'E4', 'G#4', 'B4', 'E5'), -13, .05, .8); [(arj(338+q*i, m, -4), lee(338+q*i, n, -9, 5)) for i, m, n in ((2, 'E5', 'G#4'), (3, 'G#5', 'B4'), (4, 'B5', 'E5'), (6, 'G#5', 'E5'))]; clink(353, -11, .1, 2)
    groove(351, 4, -4, (0, 3), ()); bass(338, ((0, 'E2', 5), (4, 'C#2', 3), (6, 'B1', 2)), -1); whoosh(367, .4, -9, -2, 0, tail=.3)
    # ------------------------------------------------ 364 the mark
    hitall(364, 'A1', 'E5', -5, True); chord(364, 54, ('A1', 'A2', 'E3', 'C#4', 'E4', 'A4', 'B4'), -13, .2, .8); [harp(367+1.35*i, m, -8, -.6+.07*i) for i, m in enumerate(('A3', 'C#4', 'E4', 'G#4', 'A4', 'B4', 'C#5', 'E5', 'G#5', 'A5', 'B5', 'C#6', 'E6', 'G#6'))]; [(marh(f, m, -5), pop(f, 3+i, -9)) for i, (f, m) in enumerate(((390, 'B5'), (393.25, 'E6'), (396.5, 'G#6')))]; groove(364, 16, -6, (0, 6, 8), (4, 12), tab=False, ghosts=False)
    [(arj(364+q*i, m, -6), lee(364+q*i, n, -12, 6)) for i, m, n in ((8, 'E5', 'C#5'), (12, 'C#5', 'A4'))]; bass(364, ((0, 'A1', 6), (8, 'B1', 6)), -2)
    # 416 the question, and one thing to do
    chord(416, 66, ('E2', 'E3', 'B3', 'G#4', 'B4', 'E5'), -15, .5, 1.2); keys(416, ('E2', 'B2', 'G#3', 'D#4', 'F#4'), 36, -9, .6, -6); chime(416, 'G#5', -12, -.1, 1.); [harp(416+q*i, m, -11, .2) for i, m in ((0, 'B4'), (2, 'E5'))]; pop(432, 5, -7); bass(416, ((0, 'E2', 8), (8, 'C#2', 4)), -4); put('click', (K('ui/click3', cut=.05), 455, -1, 0, -10), (K('ui/switch4', semis=3, cut=.05), 455, -4, .05, -10)); play('glock', 'B5', 456, 4, -9, .8, -6, 'tone', .4); play('glock', 'E6', 459.25, 6, -8, .8, -6, 'tone', .5); [snap(f, -15, i) for i, f in enumerate((429, 442))]; bass(455, ((0, 'A1', 6),), -6)
    # 494 the sun comes up; back to the beginning
    pad(484, 30, (('vla.sus', 'F#4'), ('vln.sus', 'B4'), ('vc.sus', 'B2')), -18, .6, .4); [harp(494+1.625*i, m, -10, .5-.08*i) for i, m in enumerate(('B6', 'G#6', 'F#6', 'E6', 'C#6', 'B5', 'G#5', 'F#5', 'E5', 'C#5', 'B4'))]; swoosh(508, -2, .7, -9, 0, .3); creak(513, -13, -.3)
import glob
FC = glob.glob('/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/Finger Cymbals/*.wav')
RIDE = ((0, 1), (50, 1), (91, 0), (182, 0), (195, 1), (260, 0), (273, 1), (300, 3), (324, 3), (338, 1.5), (364, 0), (416, 0), (494, 1), (520, 1))          # frame, dB
if __name__ == '__main__': from ten.meet.edit import END; write(film, END, RIDE)
