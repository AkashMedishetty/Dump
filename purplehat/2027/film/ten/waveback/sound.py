"""The sound of "Hello, wall.": 120 bpm, D major. Every disc that turns in state.py is heard, at its own moment and from its own side; that is the percussion. The visitor waves on a marimba, the wall answers on chimes, a beat late.
python ten/waveback/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.waveback import state as W
def clacks():
    """At most a dozen real clicks to a third of a frame; more discs make them louder, not more."""
    S = W.simulate(); ev, P, C0 = S['ev'], S['P'], int(S['C0']); T = ev[:, 1]+ev[:, 2]; I = ev[:, 0].astype(int); g = np.random.default_rng(9)
    SRC = [V('Woodblock/wood_click_mp', semis=s, cut=.045, fade=.03, hp=500) for s in (-5, -2, 0, 3, 5)]+[K('chipLay%d' % k, semis=s, cut=.045, fade=.03, hp=400) for k in (1, 2, 3) for s in (-7, -3, 1)]+[K('ui/switch%d' % k, semis=s, cut=.04, fade=.03, hp=400) for k in (3, 5, 6) for s in (-6, -1)]
    here = np.abs(P[I, 0]) < 330; x = np.where((T > 238) & (T < 268), (P[I, 0]-np.array([W.crest(t) if t > 238 else 0 for t in T]))/300., P[I, 0]/260.); keep = here | ((T > 238) & (T < 268) & (np.abs(x) < 1.6)); T, I, x = T[keep], I[keep], x[keep]; b = np.floor(T*3).astype(int)
    for q in np.unique(b):
        k = np.nonzero(b == q)[0]; n = len(k); m = min(n, 12); j = g.choice(k, m, replace=False); lv = -21+7.*math.log10(max(n/m, 1)+0.)+(0 if n > 3 else 3)
        for a in j: put('cards', (SRC[int(g.integers(len(SRC)))], T[a], lv+g.normal(0, 1.8), float(np.clip(x[a], -.9, .9)), -14))
    for i, s, d, w in ev[ev[:, 0] == C0]:                                                      # the first disc, close by
        if s < 40 or s > 478 or s > 340 and s < 350: f = s+d; put('chair', (K('metalLatch', semis=2 if w else -1, cut=.16), f, 1, 0, -9), (K('chipLay2', semis=-5 if w else -8, cut=.10), f, 2, 0, -9), (V('Woodblock/wood_click_mp', semis=-7 if w else -10, cut=.10), f, -1, 0, -9)); put('rattle', (K('metalClick', semis=9, cut=.05), f+2.3, -13, 0, -10), (K('cardSlide2', semis=5, cut=.1, hp=900), s+.5, -15, 0, -14))
def film():
    band.tempo(3.); Q = 3.; r = R.r; D_, G_, A_, B_ = ('D4', 'F#4', 'A4', 'E5'), ('D4', 'G4', 'B4', 'F#5'), ('C#4', 'E4', 'A4', 'D5'), ('D4', 'F#4', 'B4', 'E5')
    # ------------------------------------------------ 0 one disc, in the quiet
    harp(28, 'D5', -10, 0); harp(34, 'A5', -12, .2); pad(26, 40, (('vla.sus', 'D4'), ('vln.sus', 'A4'), ('vln.sus', 'F#5')), -19, 1.2, .5); swoosh(44, 2, .7, -10, 0, .6); bass(48, ((0, 'A1', 3),), -4)
    # ------------------------------------------------ 60 the visitor waves; the wall answers a beat late
    whoosh(66, .3, -13, 2, -.5, tail=.2); [kick(f, -7) for f in range(60, 168, 24)]; [snap(f, -8, i) for i, f in enumerate(range(72, 168, 24))]; bass(60, ((0, 'D2', 4), (6, 'A1', 2), (8, 'B1', 4), (14, 'A1', 2)), -1); bass(108, ((0, 'G1', 5), (8, 'A1', 5)), -2)
    mot = ((78, 'F#5'), (84, 'A5'), (90, 'F#5'), (96, 'A5'), (102, 'F#5'), (108, 'D5'))
    for f, m in mot: mar(f, m, -4); mar(f, midi(m)-12, -9)
    for f, m in mot: chime(f+12, m, -7, .35, .9); play('glock', midi(m)+12, f+12, 4, -14, .8, -6, 'tone', .4, pan=.4)
    pad(80, 40, (('vc.sus', 'D3'), ('vla.sus', 'A3')), -19, .8, .4)
    for f, m, l in ((130, 'E5', 4), (134, 'G5', 4), (146, 'B5', 1.5), (150, 'D5', 1.5), (158, 'A5', 1.5)): mar(f, m, -3); mar(f+1, midi(m)-12, -9); chime(f+l, m, -6, .35, .8)
    [by(f, -14, s, p) for f, s, p in ((131, 4, -.4), (135, 7, .4), (147, 2, -.4), (149, 5, .4))]; whoosh(177, .3, -13, -3, -.6, tail=.2)
    # ------------------------------------------------ 168 on its own: it looks about, drums its fingers
    pad(170, 36, (('vla.trem', 'A3'), ('vln.trem', 'E4')), -23, .8, .3); [play('vc.pizz', m, f, 2, -5, .8, -10) for f, m in ((178, 'D3'), (182, 'E3'), (189, 'A3'), (194, 'G3'))]; [chime(f, m, -11, p, .5) for f, m, p in ((180, 'A4', -.3), (191, 'D5', .4))]
    for a in (200, 205.5): [put('chair', (V('Cajon/Cajon_hit3_mp_rr%d' % (1+i % 2), semis=2+i, cut=.07), a+1.5*i, -5, -.2+.1*i, -11)) for i in range(4)]
    for i, (f, m) in enumerate(((211, 'D5'), (223, 'F#5'), (230, 'A5'))): snap(f, -3, i); kick(f, -5); keys(f, (D_, G_, A_)[i], 2.5, -8); marh(f, m, -5); by(f-2.5, -13, 5, 0)
    # 239 the wave: it runs
    groove(240, 8, 0, (0, 3, 6), (4,), tab=True); low = ((0, 'D2', 2), (2, 'D2', 1.5), (3, 'F#2', 2), (5, 'A2', 1.5), (6, 'B2', 2)); bass(240, low, 1); arp(240, ('D5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6'), 8, -9, 'vln.spic'); run(240, 1.5, ('D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6', 'B6', 'D7'), -7, harp, .2); swoosh(258, 0, .9, -4, .4, .4); whoosh(263, .5, -6, 4, .5, tail=.1); roll(250, 263, -24, -11, 1.5)
    # ------------------------------------------------ 264 a palm, as big as a door. It waits
    hitall(264, 'D2', 'A4', -2); ti = lambda f, m, g: mput('drum', pitched(VP+'Timpani/Timpani2_Hit_v4_rr1_Sum.wav', 180.5, m, cut=.6, fade=.35), f, -4+g, -.1, -9); ti(264, 'D3', -1); stop(268, 270, [(0, 0), (268.5, 0), (273, -14), (280, -40)]); [play('vc.pizz', m, f, 2, -7, .7, -10) for f, m in ((276, 'A2'), (282, 'A2'), (288, 'A2'))]; [put('chair', (V('Cajon/Cajon_hit3_mp_rr%d' % (1+i % 2), semis=3+i, cut=.07), 282+1.2*i, -7, .1*i, -11)) for i in range(4)]; whoosh(297, .4, -8, 3, .4, tail=.02); stop(298.2, 299.4, [(0, 0), (298.6, 0), (301, -30), (306, -60)])
    # 300 high five
    put('drum', *[(V('Claps/Clap_rr%d' % k, semis=s), 300+o, 4-abs(s)*.4, p, -4) for k, s, o, p in ((1, -4, 0, -.2), (3, 0, .1, .2), (5, -7, .05, 0), (2, 3, .12, 0))], (V('Cajon/Cajon_hit1_fff_rr1', cut=.3), 300, 0, 0, -7)); hitall(300, 'D2', 'F#5', 3, True); ti(300, 'D3', 3); crash(300, 2); brass(300, 22, 'F#5', -8); groove(300, 12, 1, (0, 3, 6, 10), (4, 8)); bass(300, ((0, 'D2', 4), (4, 'D2', 2), (6, 'F#2', 2), (8, 'G2', 3), (10, 'A2', 2)), 1); stabs(300, D_, (3, 6), -8); stabs(300, G_, (10,), -8); swoosh(305, 4, .15, -5, 0, 1.2); run(302, 1.4, ('D7', 'B6', 'A6', 'F#6', 'E6', 'D6', 'B5', 'A5', 'F#5', 'E5', 'D5'), -9, harp)
    # ------------------------------------------------ 336 the mark
    ti(336, 'D3', 0); kick(336, 0); keys(336, ('D2', 'A2', 'F#3', 'C#4', 'E4'), 32, -5, .7, -6); chord(336, 80, ('D2', 'A2', 'F#3', 'A3', 'E4', 'A4', 'C#5'), -13, .3, .8); bass(336, ((0, 'D2', 8), (16, 'G1', 8)), 0); [marh(f, m, -6) for f, m in ((348, 'D6'), (351, 'F#6'), (354, 'A6'))]; [harp(f, m, -10, p) for f, m, p in ((360, 'A5', -.3), (366, 'D6', 0), (372, 'F#6', .3), (396, 'E5', -.2), (402, 'A5', .2))]; keys(384, ('G1', 'D2', 'B2', 'F#3', 'A3'), 28, -8, .6, -6); [snap(f, -13, i) for i, f in enumerate((372, 396))]
    # 396 the question, the button, and it is pressed
    chime(396, 'F#5', -10, -.1, 1.2); harp(396, 'D5', -11, .1); pop(412, 5, -8); put('click', (K('ui/click3', cut=.05), 432, -1, 0, -10), (K('ui/switch4', semis=3, cut=.05), 432, -4, .05, -10)); play('glock', 'A5', 432.5, 4, -9, .8, -6, 'tone', .4); play('glock', 'D6', 435.5, 6, -8, .8, -6, 'tone', .5)
    chord(414, 52, ('D2', 'A2', 'F#3', 'A3', 'E4', 'A4'), -16, 1., 1.); bass(432, ((0, 'D2', 8),), -5)
    # ------------------------------------------------ 468 back to white, down to the last one
    pad(462, 30, (('vla.sus', 'D4'), ('vln.sus', 'A4')), -20, .6, .6); swoosh(486, -2, .8, -12, 0, .4); harp(484, 'A4', -13, .2); harp(494, 'D5', -14, -.1)
    clacks()          # last: a stop of the band does not stop the wall
RIDE = ((0, -1), (24, -2), (60, 0), (110, -1), (128, 0), (168, -3), (204, -2), (216, 0), (240, 2), (263, 2.5), (264, 1), (276, -3), (298, -4), (300, 3.5), (334, 2), (348, 0), (462, -2), (504, -1))          # frame, dB
if __name__ == '__main__': from ten.waveback.edit import END; write(film, END, RIDE)
