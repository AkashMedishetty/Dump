"""The sound of "Mic check.": 144 beats a minute, 2.5 frames to a sixteenth, D major. Every word of the test is one dry rim and one low piano note; what it sets off is enormous. The delegate at the door is a small horn. Nobody speaks.
python ten/miccheck/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
_m = band.midi
def midi(m): return m if isinstance(m, (int, float)) else _m(m)
band.midi = band.R.midi = midi
D = ('A3', 'D4', 'F#4', 'A4'); BM = ('B3', 'D4', 'F#4', 'B4'); G_ = ('B3', 'D4', 'G4', 'B4'); A7 = ('A3', 'C#4', 'G4', 'A4')
def word(f, m='D2', g=0.):
    """One syllable of the crew."""
    put('click', (P('../VSCO 1 Percussion/drums/snare/drum1/snare1_rim_fff_1', cut=.14, fade=.06), f, 0+g, .05, -16), (V('Slapstick/slapstick_quiet_rr1', semis=4, cut=.05, fade=.03), f, -3+g, -.05, -16)); keys(f, (m,), 7, -1+g, .7, -14)
def tok(f, g=0.): put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-5, cut=.16), f, 1+g, 0, -9), (P('BDrumNewhit_v3_rr1_Sum', cut=.22), f, -2+g, 0, -8)); put('click', (K('chipLay2', semis=-6, cut=.05), f, -5+g, .1, -10))
def dhol(f, g=0.):
    put('drum', (P('BDrumNewhit_v7_rr1_Sum', cut=.7, fade=.3), f, 1+g, 0, -6), (P('Tumba-HitN_v3_rr1_Sum', semis=-7, cut=.5), f, 0+g, -.1, -7), (P('Conga-HitN_v3_rr1_Sum', semis=-3, cut=.3), f+.1, -3+g, .1, -8)); mput('tabla', T('ghe4', cut=.5, fade=.2), f, 2+g, -.1, -8); mput('tabla', T('na', cut=.3, fade=.1), f, -3+g, .2, -8); slap(f, -4+g, 3)
def rain(a, d, n, g, p=.6): u = R.r.random(n)**p; riffle([(a+d*x, rnd(.9), 45.) for x in u], g, 4., 45., 'cards', -14)
def film():
    band.tempo(2.5); r = R.r
    # ------------------------------------------------ 0 a dark hall, a fingertip
    put('air', (S('ambi_dark_woosh', semis=-7, cut=2.2, fade=1.2), 0, -27, 0, -10)); tok(10, 0); tok(20, 1); riffle([(11+u*8, .3, 60.) for u in r.random(14)], -26, 2., 60., 'rattle', -10); riffle([(21+u*8, .3, 60.) for u in r.random(14)], -26, 2., 60., 'rattle', -10)
    whoosh(35, .35, -14, -3, 0, tail=.12); word(30, 'A1'); word(40, 'D2'); put('chair', (K('metalLatch', semis=-7), 40, 5, 0, -5), (K('doorClose_4', semis=-6), 40, 3, 0, -5), (P('Anvil_Hit1_v2_Sum', semis=-9, cut=.5, fade=.3), 40, -11, 0, -5)); kick(40, -2); play('vln.trem', 'A5', 42, 17, -27, .3, -5, rel=.4, att=.4)
    # ------------------------------------------------ 60 one
    word(60, 'D2'); [put('rattle', (K('cardSlide%d' % (1+i % 4), semis=14, cut=.06, fade=.04, hp=2500), 62+4*i, -26+rnd(1), rnd(.4), -10)) for i in range(5)]; put('click', (K('cardPlace1', semis=9, cut=.05), 84, -15, -.1, -6))
    whoosh(89.6, .28, -4, -8, 0, tail=.03); put('drum', (P('BDrumNewhit_v7_rr2_Sum', cut=1.1, fade=.5), 90, 4, 0, -5), (S(KICK, semis=-4, cut=.5), 90, 2, 0, -9), (V('Cajon/Cajon_hit1_fff_rr1', semis=-9, cut=.4), 90, 2, 0, -8)); timp(90, 'D', 3, .9); put('chair', (K('cloth2', semis=-8), 90, 6, 0, -8), (K('bookPlace1', semis=-9), 90, 4, 0, -8)); play('cb.sus', 'D1', 90, 20, -8, .9, -8, rel=.6); rain(90, 28, 170, -9, 1.7)
    # ------------------------------------------------ 120 two: sixty pipes, one chord
    word(120, 'E2'); roll(124, 139, -24, -13, 1.25); [put('chair', (K('metalPot%d' % (1+i % 3), semis=-9+i*.5, cut=.12), 125+i*.95, -13+.3*i, .7*(-1)**i, -8)) for i in range(16)]; run(125, .95, ('D3', 'E3', 'F#3', 'A3', 'B3', 'D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5'), -11, None, .3); cymb(139.8, -10, .7)
    timp(140, 'D', 0, .8); kick(140, -2); chord(139, 40, ('D1', 'D2', 'A2', 'F#3', 'A3', 'D4', 'A4'), -5, .12, .25); [play(w, m, 140, 38, g, .75, -4, 'brass', .3, .06) for w, m, g in (('tbn.sus', 'D3', -5), ('hn.sus', 'A3', -5), ('hn.sus', 'F#4', -7), ('tpt.sus', 'A4', -10), ('tpt.sus', 'D5', -11))]
    [play('glock', m, 140+1.3*i, 6, -13, .8, -4, 'tone', .5, pan=-.6+.07*i) for i, m in enumerate(('D5', 'F#5', 'A5', 'D6', 'F#6', 'A6', 'D7')*2)]
    # ------------------------------------------------ 180 check: the dhol
    stop(178, 179.6, [(0, 0), (178, 0), (181, -30), (185, -60)]); word(180, 'F#2'); whoosh(193, .4, -7, -4, -.5, tail=.25); put('rattle', (K('clothBelt', semis=-5, cut=.5, fade=.2), 190, -9, -.3, -9), (K('creak1', semis=-4, cut=.4, fade=.2), 195, -16, -.3, -9))
    dhol(200, 4); timp(200, 'D', 1, .6); rain(201, 26, 240, -8, 1.2); swoosh(202, 0, .1, -8, .3, .8); dhol(220, 1); [mput('tabla', T(b, cut=.3, fade=.1), f, g, 0, -10) for f, b, g in ((210, 'na', -4), (215, 'ghe2', -2), (217.5, 'te1', -5), (225, 'na', -5), (230, 'ghe4', -1), (232.5, 'na', -3), (235, 'ghe6', 0), (237.5, 'na_s', -2))]; rain(221, 16, 70, -13)
    # ------------------------------------------------ 240 check, check: forty lamps
    word(240, 'G2'); chord(242, 58, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -14, 1.2, .3); put('air', (S('ambi_dark_woosh', semis=-3, cut=2., fade=1.), 241, -13, 0, -9))
    for i in range(8): f = 242+1.25*i; put('click', (K('ui/switch%d' % (4+i % 6), semis=-4, cut=.08), f, -5, .7*(-1)**i, -7), (K('metalClick', semis=-6, cut=.10), f, -9, .7*(-1)**i, -7)); harp(f, ('D4', 'G4', 'B4', 'D5', 'G5', 'B5', 'D6', 'G6')[i], -8, -.6+.17*i)
    [by(f, -13, -4+i, .6*(-1)**i) for i, f in enumerate((253, 259, 265))]; band.groove(250, 8, -5, (0, 6), (4,), tab=False, ghosts=False); bass(250, ((0, 'G1', 4), (4, 'B1', 3)), -4)
    word(270, 'A2'); whoosh(277, .2, -10, -2, 0, tail=.05); put('chair', (K('cloth1', semis=-6), 278, 6, 0, -8), (K('dropLeather', semis=-3), 278, 4, 0, -8)); kick(278, -3); [put('rattle', (K('cloth%d' % (1+i % 4), semis=2, cut=.3, fade=.15), 285+7*i, -15-3*i, .3*(-1)**i, -9)) for i in range(2)]; band.groove(280, 8, -4, (0, 3, 6), (4,), tab=True, ghosts=False); bass(280, ((0, 'A1', 3), (3, 'A1', 2), (6, 'C#2', 2)), -2); fill(295, 2, -10, 3)
    # ------------------------------------------------ 300 a shot every two beats
    H = ((300, D, 'D2'), (320, BM, 'B1'), (340, G_, 'G1'), (360, A7, 'A1'), (380, D, 'D2'), (400, G_, 'G1'), (420, A7, 'A1'))
    for i, (a, N_, b) in enumerate(H):
        g = -2.5+.6*i; hitall(a, b, midi(N_[-1])+(12 if i > 3 else 0), g-1, i > 3); band.groove(a, 8, g-1, (0, 3, 6), (4,), tab=True, lo=1.); bass(a, ((0, b, 3), (3, b, 2), (5, midi(b)+7, 2), (7, midi(b)+12, 1)), g); stabs(a, N_, (2, 3, 6) if i % 2 == 0 else (2, 5, 6), g-5.5); i > 1 and arp(a, [midi(m)+12 for m in N_], 8, g-9, 'vln.spic'); i > 3 and chord(a, 20, (midi(b)-0, midi(b)+12, midi(N_[0]), N_[1], N_[2], midi(N_[1])+12, midi(N_[2])+12), -11+i*.6, .05, .1)
    [brass(a, d, m, g) for a, d, m, g in ((340, 10, 'D4', -9), (350, 10, 'G4', -8), (360, 10, 'A4', -8), (370, 5, 'B4', -8), (375, 5, 'C#5', -7), (380, 15, 'D5', -6), (395, 5, 'A4', -7), (400, 10, 'B4', -6), (410, 5, 'D5', -6), (415, 5, 'G5', -5), (420, 10, 'F#5', -5), (430, 9, 'A5', -4))]
    [chime(302+3*i, m, -10, .5*(-1)**i, .8) for i, m in enumerate(('A5', 'D6', 'F#5', 'B5', 'E6'))]                                    # bubbles
    put('rattle', (K('cloth3', semis=-7), 322, 6, -.4, -7), (K('cloth4', semis=-8), 324, 6, .4, -7)); whoosh(330, .5, -5, -8, 0, tail=.3); run(326, 1.25, ('B4', 'D5', 'F#5', 'B5', 'D6', 'F#6'), -7, harp)              # velvet
    whoosh(346, .25, -9, 4, -.3, tail=.05); [play('glock', m, 347+1.4*i, 5, -9, .8, -4, 'tone', .4, pan=rnd(.8)) for i, m in enumerate(('G6', 'D7', 'B6', 'G7', 'D6', 'B6', 'G6', 'D7', 'B6'))]               # the ball
    for i in range(34): f = 361+14*(i/34)**.9; put('chair', (K('metalClick', semis=-6+rnd(3), cut=.08), f, -9+rnd(2), rnd(.9), -9), (V('Slapstick/slapstick_rr%d' % (1+i % 2), semis=-3+rnd(2), cut=.07), f+.8, -8+rnd(2), rnd(.9), -9))          # chairs
    put('rattle', (K('cloth2', semis=-10), 381, 3, 0, -9), (K('cloth1', semis=-9), 388, 3, 0, -9)); whoosh(396, .6, -7, -9, 0, tail=.05); slap(398, 1, -6); kick(398, -2)          # the carpet
    put('air', (S(SPLASH, cut=1.2, fade=.7), 400, 0, -.5, -9), (S(SPLASH, semis=2, cut=1.2, fade=.7), 400.4, 0, .5, -9)); cymb(400, -6, .3); riffle([(400+u*39, .8*(-1)**i, 60.) for i, u in enumerate(r.random(170))], -14, 3., 60., 'rattle', -12)             # sparks
    whoosh(427.4, .3, -4, -5, 0, tail=.03); put('chair', (K('cloth3', semis=-9), 428, 7, 0, -7), (K('clothBelt', semis=-7), 428, 6, 0, -7)); crash(420, 1); toms(425, -5, 2.5)
    # ------------------------------------------------ 440 nothing
    stop(439.4, 440.4, [(0, 0), (439.4, 0), (441.4, -24), (446, -50), (452, -70)])
    put('rattle', (K('doorOpen_1', semis=-7, cut=1.2, fade=.5), 445.5, -7, .2, -4), (K('creak2', semis=-6, cut=1., fade=.4), 448, -15, .2, -4))
    for f, d, m, g in ((446, 4, 'A4', -6), (451, 9, 'F#4', -7), (470, 4, 'D4', -7), (475, 4, 'E4', -7), (481, 6, 'G4', -5), (488, 10, 'B4', -4)): play('hn.sus', m, f, d, g, .45, -6, 'brass', .12, .03)          # a question
    # ------------------------------------------------ 500 it turns round
    put('rattle', (K('creak1', semis=3, cut=.4, fade=.2), 506, -5, -.1, -8), (K('creak3', semis=2, cut=.5, fade=.2), 517, -9, -.1, -8), (K('creak2', semis=5, cut=.5, fade=.2), 530, -10, -.1, -8)); put('click', (K('metalClick', semis=-3, cut=.06), 540, -12, -.1, -8)); [put('rattle', (K('cardSlide%d' % (1+i % 4), semis=14, cut=.05, fade=.03, hp=2500), 513+6*i, -27, .3, -9)) for i in range(7)]
    [word(f, m, g) for f, m, g in ((517, 'D2', 0), (522, 'F#2', -1), (527, 'E2', -3), (532, 'G2', 0), (536, 'E2', -2), (541, 'D2', 1))]
    # ------------------------------------------------ 560 the other hall
    play('vln.trem', 'A5', 560, 9, -22, .3, -4, rel=.05, att=.2); whoosh(569.6, .15, -12, 2, .4, tail=.02); dhol(570, 5); timp(570, 'D', 2, .6); crash(570, 0); rain(571, 26, 160, -11, 1.2); cymb(599.8, -7, 1.); hitall(580, 'D2', 'A5', -2, True); band.groove(580, 8, -1, (0, 3, 6), (4,)); bass(580, ((0, 'D2', 3), (3, 'D2', 2), (6, 'A1', 2)), -1); stabs(580, D, (2, 3, 6), -8); fill(595, 2, -6, 2)
    # ------------------------------------------------ 600 through the walls
    for i, (a, N_, b) in enumerate(((600, D, 'D2'), (620, G_, 'G1'), (640, A7, 'A1'))): hitall(a, b, midi(N_[-1])+12, 0, True); band.groove(a, 8 if i < 2 else 9, .5, (0, 3, 6), (4,)); bass(a, ((0, b, 3), (3, b, 2), (5, midi(b)+7, 2), (7, midi(b)+12, 1)), 1); stabs(a, N_, (2, 3, 6), -7); arp(a, [midi(m)+12 for m in N_], 8, -8, 'vln.spic'); brass(a, 19, midi(N_[-1])+(0 if i else 0), -7)
    [(whoosh(f, .16, -6, 2-i, .7*(-1)**i, tail=.12), by(f, -7, -5, -.5*(-1)**i)) for i, f in enumerate((607.5, 618.5, 629, 639.5, 652))]; play('glock', 'D6', 612, 5, -10, .8, -5, 'tone', .4)
    # 664 the last one: the mark
    timp(664, 'D', 0, .9); crash(664, -3); kick(664, 0); chord(662, 106, ('D1', 'D2', 'A2', 'F#3', 'A3', 'D4', 'F#4'), -9, .15, .9); [play(w, m, 664, 70, g, .6, -4, 'brass', .8, .08) for w, m, g in (('hn.sus', 'A3', -10), ('hn.sus', 'D4', -10), ('tbn.sus', 'D3', -11))]; [dot(f, k, 0) for f, k in ((670, 'D'), (675, 'A'), (680, 'F'))]; [harp(f, m, -9, p) for f, m, p in ((686, 'A4', -.3), (689, 'D5', -.1), (694, 'B4', .1), (698, 'F#5', .3))]; pop(704, 7, -7); mar(704, 'D5', -9)
    put('click', (K('ui/switch7', cut=.08), 720, -3, 0, -10), (K('metalClick', semis=7, cut=.06), 720, -12, .1, -10)); chime(722, 'A5', -8, -.15, .9); chime(725, 'D6', -6, .15, 1.2)
    whoosh(782, .7, -7, -4, .3, tail=.25); put('air', (S('ambi_dark_woosh', semis=-7, cut=1.2, fade=.7), 785, -24, 0, -10))
RIDE = ((0, 0), (59, 0), (60, 0), (89, 0), (90, 4.5), (118, 1.5), (120, 0), (179, 0), (199, 0), (200, 2), (238, 1), (240, 0), (299, 0), (300, 0), (400, 2), (439, 3), (440, 0), (441.5, -34), (444.5, -34), (446, 1), (500, 0), (560, 0), (570, 2.5), (600, 2), (655, 2), (664, 0), (780, -1), (800, 0))
if __name__ == '__main__':
    from ten.miccheck.edit import END; import subprocess; write(film, END, RIDE); o = sys.argv[1]; t = o+'.l.wav'          # room for the encoder: no peak above -2.4 dB
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-af', 'aresample=192000,alimiter=limit=0.74:attack=1:release=60:level=disabled:latency=1,aresample=48000', '-c:a', 'pcm_s24le', t], check=True); os.replace(t, o)
