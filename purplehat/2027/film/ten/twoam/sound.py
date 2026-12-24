"""The sound of "2 a.m.": 131 bpm, 2.75 frames to a sixteenth, D minor. A clock on wood blocks, brushes, a walking bass. The client is a muted trumpet, a note for every syllable; the studio is one dry, low note on the piano.
python ten/twoam/sound.py <out.wav>          recorded instruments and objects only (CC0)"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
import soxr, functools
from orch import Section
from kit import loud, db as _db
from ten.twoam.edit import END
@functools.lru_cache(None)
def horn(): return Section('Brass/Trumpet/harmonM-sus', 1)
def client(f, note, d, g=0., bend=0.):
    """One syllable on a trumpet with a harmon mute. bend: half tones it slides to by its end."""
    x = horn().note(midi(note), d/24.+.02, .9, .010, .07)
    if bend: n = len(x); t = np.arange(n)/n; p = np.cumsum(2**(bend*np.clip((t-.25)/.6, 0, 1)**1.3/12)); p = p[p < n-1]; i = p.astype(int); q = (p-i)[:, None]; x = (x[i]*(1-q)+x[i+1]*q).astype(np.float32); k = min(len(x), int(.05*SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
    x = x*_db(-20-loud(x, .1)); mput('voice', (x.astype(np.float32), int(.012*SR)), f, 3+g, .12, -13)
def studio(f, m='D2', g=0.): mput('voice', piano(midi(m), .55, .95), f, 5+g, -.05, -22); mput('voice', piano(midi(m)-12, .5, .9), f, g-1, -.05, -24)
def tick(f, i, g=-8.): put('click', (V('Woodblock/wood_click_%s' % ('f_rr1' if i % 2 == 0 else 'mp'), semis=0 if i % 2 == 0 else -5, cut=.09), f, g, .25*(-1)**i, -13))
def brush(f, g=-14., L=.12): mput('hat', K('cloth%d' % (1+int(R.r.integers(3))), semis=7, cut=L, fade=.06, hp=2600), f+rnd(.05), g, -.15, -16)
def swing(a, n, g=-14.):
    for i in range(n): f = a+BEAT_*i; brush(f, g, .2); i % 2 and (brush(f, g+4, .08), mput('drum', S('drum_snare_soft', cut=.07), f, g-1, .05, -14)); brush(f+BEAT_*.66, g-3, .07)
def walk(a, L, g=-1.): [bass(a+BEAT_*i, ((0, m, 3.4),), g+rnd(.6)) for i, m in enumerate(L) if m]
BEAT_ = 11.
def buzz(a, b, g=-6., case=False):
    """A phone that shakes on wood: small knocks, forty a second."""
    f = a
    while f < b: put('rattle', (V('Woodblock/wood_click_pp_rr%d' % (1+int(R.r.integers(3))), semis=-14 if not case else -9, cut=.035, fade=.02), f, g+rnd(1.2), .05, -15), (K('chipLay%d' % (1+int(R.r.integers(3))), semis=-9, cut=.03, fade=.02), f+.25, g-5+rnd(1.5), -.05, -15)); f += .6
def film():
    band.tempo(2.75); Q = 2.75; r = R.r; DM = ('C4', 'F4', 'A4', 'E5'); GM = ('Bb3', 'D4', 'F4', 'A4'); A7 = ('G3', 'C#4', 'F4', 'Bb4'); BB = ('A3', 'D4', 'F4', 'C5')
    # ------------------------------------------------ 0 night: the clock, the bass, the phone
    [tick(11*i, i) for i in range(13)]; swing(0, 4, -13); walk(0, ('D2', 'F2', 'A2', 'B2')); [buzz(a, b-.6) for a, b in ((0, 5.5), (8.25, 13.75), (22, 27.5), (30.25, 35.75))]; buzz(44, 46.8, -4)
    for f in (0, 8.25, 22, 30.25): [play('glock', m, f+1.4*j, 2, -17, .5, -7, 'tone', .4, pan=-.5) for j, m in enumerate(('A6', 'D7'))]          # the water
    whoosh(52, .22, -9, -2, 0, tail=.05); put('drum', (V('Cajon/Cajon_hit1_f_rr1', semis=-5, cut=.25), 55, -4, 0, -14)); put('rattle', (K('cloth2', semis=-4, cut=.3, fade=.2), 55, -5, 0, -12)); stop(43, 44, [(0, 0), (43.6, 0), (45, -8), (50, -14)])
    put('click', (K('ui/switch7', semis=-2, cut=.08), 66, -1, .3, -12), (K('metalClick', semis=-3, cut=.06), 66, -7, .3, -12)); swing(66, 7, -16); walk(66, ('D2', None, 'A1', None, 'Bb1', None, 'A1'), -4); pad(67, 70, (('vc.sus', 'D3'), ('vla.sus', 'F3'), ('vla.sus', 'C4')), -23, 1., .6)
    for f, n, d, b in ((59, 'D4', 3, 0), (63, 'E4', 3.6, 0), (67.5, 'A4', 4, 0), (72, 'G4', 4.4, 0), (77, 'Bb4', 4.4, 0), (82, 'G4', 2.8, 0), (85, 'C5', 9, 3.), (112, 'E4', 4, 0), (116.5, 'D4', 4, 0), (121, 'A4', 4.8, 0), (126, 'F4', 8, -2.)): client(f, n, d, 0, b)
    # ------------------------------------------------ 143 the duvet goes. Nobody sleeps
    swoosh(146, 0, .35, -5, 0, .5); whoosh(147, .3, -4, -3, 0, tail=.25); put('rattle', (K('cloth3', semis=-3, cut=.7, fade=.3), 143, -2, 0, -10)); stop(142.6, 143, [(0, 0), (142.8, 0), (143.6, -10), (147, -30)]); studio(153, 'D2'); [put('cups', (K('chipLay2', semis=5, cut=.08), f, -20, p, -10)) for f, p in ((157, .4), (163, -.3))]
    # ------------------------------------------------ 176 it flies, and is a backdrop
    whoosh(179, .5, -4, -2, -.3, tail=.3); whoosh(187, .4, -6, 2, .3, tail=.2); [put('rattle', (K('cloth%d' % (1+i % 4), semis=-6, cut=.3, fade=.15), 178+3.4*i, -8, .4*(-1)**i, -10)) for i in range(5)]; run(178, 2.75, ('D4', 'F4', 'A4', 'C5', 'E5', 'F5'), -8, harp, .5); hitall(192.5, 'D2', 'D5', -2); put('drum', (V('Cajon/Cajon_hit1_fff_rr1', cut=.25), 192.5, -2, 0, -10)); crash(192.5, -4)
    for j in range(7): f = 196+2.75*j; put('chair', (K('metalClick', semis=-2+j, cut=.06), f, -4, -.6+.2*j, -10), (V('Slapstick/slapstick_quiet_rr1', semis=j, cut=.06), f, -4, -.6+.2*j, -10)); marh(f, ('D5', 'F5', 'A5', 'C6', 'D6', 'F6', 'A6')[j], -9)
    groove(198, 8, -4, (0, 3, 6), (4,), tab=False, back=snap); walk(198, ('D2', 'A1'), 0); fill(214.5, 2, -10, 3)
    # ------------------------------------------------ 220 the rush
    groove(220, 16, 0); groove(264, 16, 1); groove(308, 8, 1.5); walk(220, ('D2', 'F2', 'G2', 'G#2', 'A2', 'C3', 'A2', 'F2', 'E2', 'C#2'), 1); stabs(220, DM, (3, 6, 10, 14), -8); stabs(264, GM, (3, 6), -8); stabs(286, A7, (3, 6), -7); stabs(308, A7, (3, 6), -6)
    put('cards', (K('cardFan1', semis=0), 221, 1, 0, -10)); [put('cards', (K('cardPlace%d' % (1+i % 4), semis=i, cut=.05, hp=300), 220+.85*i, -7, -.5+.1*i, -12)) for i in range(9)]; put('cards', (K('cardSlide3', semis=2, cut=.3), 231, 0, .1, -10)); marh(231, 'D6', -4); by(240, -7, 2, .3)
    for i in range(3): a = 242+11*i; put('air', S('perc_swash', semis=-4+2*i, cut=.42, fade=.1), a+5, -9, 0, -13) if False else whoosh(a+6, .3, -8, 3+i, .5*(-1)**i, tail=.12); [put('click', (V('Guiro/Guiro_Fast_rr1_Mid', semis=4+i, off=.04*int(4*r.random()), cut=.03, fade=.02, hp=1200), a+.5*k, -13, (-.7+1.4*k/20)*(-1)**i, -14)) for k in range(20)]; put('chair', (K('metalLatch', semis=2, cut=.1), a+10.4, -8, .6*(-1)**i, -11))
    riffle([(275+11*u, rnd(.6), 40.) for u in r.random(80)], -11, 5., 40., 'cards', -13); whoosh(281, .35, -8, -1, 0, tail=.2); put('rattle', (K('cloth4', semis=3, cut=.42, fade=.15), 286, -1, .3, -11)); put('hair', (K('cardSlide5', semis=-4, cut=.4, fade=.1), 287, -4, -.2, -12))
    put('drum', (V('Anvil/Anvil_Hit1_v2_rr1_Mid', semis=-2, cut=.25, fade=.2), 302.5, -7, 0, -9), (V('Cajon/Cajon_hit1_fff_rr1', cut=.2), 302.5, 1, 0, -12)); put('chair', (K('metalLatch', semis=-4), 302.5, 3, .1, -9)); chime(303, 'A5', -10, .2, .8)
    [tick(308+1.0*i, i, -7+.2*i) for i in range(11)]; whoosh(318, .3, -9, 6, 0, tail=.1); [put('chair', (K('metalClick', semis=-8+i, cut=.08), 319+1.8*i, -6, .3*(-1)**i, -11)) for i in range(6)]; whoosh(328, .45, -6, 1, 0, tail=.1); roll(319, 329, -22, -9, 1.4); run(319, 1.4, ('A4', 'C#5', 'E5', 'G5', 'A5', 'C#6', 'E6'), -8, harp, .6)
    # ------------------------------------------------ 330 the nice one. Proud
    stop(329.6, 330, [(0, 0), (329.8, 0), (330.6, -16), (336, -40)]); chord(330, 19, ('D3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5'), -7, .08, .35); [harp(330+1.2*i, m, -5, -.5+.12*i) for i, m in enumerate(('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6', 'F#6', 'A6'))]; chime(330, 'D5', -4, .1, 1.4); chime(331, 'F#5', -6, -.1, 1.4); [play('glock', m, f, 5, -9, .7, -4, 'tone', .5, pan=.2) for m, f in (('A6', 334), ('D7', 338))]; mput('air', S('ambi_choir', semis=2, cut=.85, fade=.45), 331, -8, 0, -5); kick(330, -4)
    stop(350, 351.4, [(0, 0), (350, 0), (353, -20), (358, -60)]); buzz(352, 357, -5, True); buzz(359, 364, -7, True)
    client(363, 'F4', 14, 1, -3.); [client(f, n, d, 0, b) for f, n, d, b in ((389, 'D4', 3.4, 0), (393, 'E4', 3.4, 0), (397, 'A4', 3.6, 0), (401, 'G4', 4, 0), (406, 'Bb4', 5, 0), (412, 'A4', 9, 4.))]; [tick(374+11*i, i, -15) for i in range(5)]
    # ------------------------------------------------ 440 nothing, and then: the old one
    whoosh(445.4, .28, -2, -4, 0, tail=.03); put('rattle', (K('cloth3', semis=-5, cut=.3, fade=.1), 440.6, -3, 0, -10)); M_ = 446
    put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-4, cut=.4), M_, 4, 0, -8), (S(KICK, cut=.4, fade=.2), M_, 4, 0, -12)); timp(M_, 'D', 2, .7); put('rattle', (K('cloth1', semis=-7, cut=.6, fade=.3), M_, 2, 0, -9), (K('bookPlace1', semis=-6), M_, 1, 0, -9)); put('chair', (K('metalPot1', semis=-7, cut=.3, fade=.2), M_+.4, -9, .3, -9)); [put('rattle', (K('creak%d' % (1+i), semis=3, cut=.25, fade=.1), f, -16, .4*(-1)**i, -10)) for i, f in enumerate((456, 471))]
    studio(451, 'D2', 1); studio(495, 'D2', 1); put('click', (V('Woodblock/wood_click_mp', semis=-5, cut=.09), 478, -14, -.2, -13))
    # ------------------------------------------------ 484 round behind it: the store
    whoosh(499, .5, -7, -2, -.4, tail=.35); swing(506, 10, -13); [tick(506+11*i, i, -12) for i in range(10)]; walk(506, ('D2', 'F2', 'A2', 'B2', 'C3', 'B2', 'Bb2', 'A2', 'G2', 'A2'), 0); riffle([(496+34*u**.8, rnd(.9), 50.) for u in r.random(150)], -13, 4., 50., 'cards', -13); [mar(f, m, -10) for f, m in ((511, 'F4'), (516.5, 'A4'), (522, 'C5'), (527.5, 'E5'))]; swoosh(536, 2, .5, -8, 0, .5)
    [dot(f, k, 1) for f, k in ((550, 'D'), (555.5, 'A'), (561, 'F'))]; chord(550, 110, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'E5'), -12, .35, .7); keys(550, ('D2', 'A2', 'F#3', 'C#4', 'E4'), 26, -7, .6, -7); [harp(f, m, -9, p) for f, m, p in ((572, 'A4', -.3), (577.5, 'C#5', 0), (583, 'E5', .3), (594, 'F#5', -.2), (599.5, 'A5', .1))]; kick(550, -4)
    # ------------------------------------------------ 583 the question; 627 the button is pressed
    harp(583, 'D5', -8, -.1); harp(588.5, 'A5', -10, .1); pop(600, 3, -7); put('click', (K('ui/click3', semis=-2, cut=.05), 627, -1, .05, -13)); [play('glock', m, f, 4, -8, .8, -7, 'tone', .4, pan=.1) for m, f in (('A6', 628), ('D7', 630.75))]; [harp(f, m, -11, p) for f, m, p in ((605, 'F#5', -.2), (616, 'C#5', .2), (638, 'E5', 0), (649, 'A5', .2))]
    # ------------------------------------------------ 660 into the moon, and the phone rings
    swoosh(681, 3, .8, -5, 0, .7); whoosh(681, .5, -8, 4, 0, tail=.2); chord(682, 24, ('D2', 'A2', 'D3', 'F3', 'C4', 'E4'), -19, .2, .4); chime(682, 'D5', -9, 0, .9); play('glock', 'A6', 684, 5, -14, .6, -4, 'tone', .5); [tick(682+11*i, i, -10+i) for i in range(2)]
RIDE = ((0, 1), (54, 1), (58, 0), (142, 0), (150, 1), (176, 0), (220, 0), (328, 0), (330, 0), (352, 1), (440, 1), (446, 2.5), (452, 1), (484, 0), (549, 1), (656, 0), (704, 1))
if __name__ == '__main__':
    write(film, END, RIDE, gains=dict(voice=2), loud=-14.)
    from orch import limit                                                                  # AAC adds up to a decibel and a half to the sharpest knocks: take their tips off first
    x, sr = sf.read(sys.argv[1], dtype='float32'); y = limit(x, -3.6); sf.write(sys.argv[1], y, sr, subtype='PCM_24')
