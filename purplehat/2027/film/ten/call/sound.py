"""The sound of "Give us a call.": 110.8 bpm, 3.25 frames to a sixteenth, B flat major. The bell of the telephone is the first instrument; every call has its own noise, and the number at the end is a tune: every digit is a note.
python ten/call/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
Q = 3.25
def bell(a, b, g=-6., pan=.1, st=0):
    """Two small bells and a hammer between them, twenty-five times a second."""
    f, i = a, 0
    while f < b: play('glock', midi(('A6', 'C#7')[i % 2])+st, f, 3., g+rnd(.7)-(1.5 if i % 2 else 0), .9, -10, 'tone', .30, pan=pan+.12*(-1)**i); i % 3 == 0 and put('click', (K('ui/switch3', semis=7, cut=.03), f, g-13, pan, -14)); f += .96; i += 1
def paper(f, g=-9., st=0, pan=0., long=False): put('cards', (K('cardSlide%d' % (1+int(f) % 8), semis=st, cut=.30 if long else .13, fade=.06, hp=500), f, g, pan, -12))
def film():
    band.tempo(Q); r = R.r; BB = ('D4', 'F4', 'A4', 'C5'); GM = ('D4', 'F4', 'A#4', 'D5'); EB = ('D#4', 'G4', 'A#4', 'D5'); F7 = ('D#4', 'A4', 'C5', 'F5'); CM = ('D#4', 'G4', 'A#4', 'C5')
    # ------------------------------------------------ 0 it rings, twice, and jumps off the hook
    bell(1, 9, -5); bell(13, 21, -4); [kick(f, -12) for f in (0, 13)]; put('rattle', (K('metalLatch', semis=-6), 1, -16, .1, -12), (K('metalLatch', semis=-6), 13, -15, .1, -12))
    clack(25, -1, 3); put('chair', (K('metalClick', semis=-2), 25, -2, .1, -8)); [pop(27+(12-i)*.75, 12-i, -10, .5*(-1)**i) for i in range(12)]; run(27, .9, ('A#4', 'C5', 'D5', 'F5', 'G5', 'A#5', 'C6', 'D6', 'F6', 'G6'), -8, harp, .3); [play('cb.pizz', midi('A#1')+k, 28+1.2*i, 2, -6-i, .9, -12) for i, k in enumerate((0, 5, 10, 12, 17))]
    whoosh(38, .4, -7, 1, .3, tail=.2); [snap(f, -7, i) for i, f in enumerate((39, 65))]; [kick(f, -5) for f in (26, 52)]; bass(26, ((0, 'A#1', 3), (4, 'F2', 2), (6, 'G2', 2)), -3); bass(52, ((0, 'C2', 3), (3, 'C2', 2), (4, 'D2', 2), (6, 'D#2', 2)), -2); swoosh(76, -1, .7, -7, 0, .15); fill(65, 4, -13, 2.4, Q/2)
    # ------------------------------------------------ 78 call for papers: they come flying
    groove(78, 24, back=snap, tab=False, ghosts=False); bass(78, ((0, 'A#1', 4), (3, 'D2', 2), (4, 'F2', 3), (8, 'G2', 3), (11, 'F2', 1.5), (12, 'D2', 3), (14, 'C2', 2), (16, 'A#1', 3), (20, 'F2', 2), (22, 'A2', 2))); stabs(78, BB, (3, 7, 10, 14), -9)
    for i in range(17): f = 79+2.5*i; paper(f, -9+rnd(2), int(3*rnd(1)), rnd(.8), i % 3 == 0); i % 2 and put('cards', (K('cardPlace%d' % (1+i % 4), semis=rnd(2), cut=.08), f+1.6, -8, rnd(.5), -12))
    run(98, 2.6, ('F4', 'G4', 'A4', 'A#4', 'C5', 'D5', 'F5', 'G5', 'A5'), -6, marh); by(111, -9, 2, -.4); stop(126.5, 128, [(0, 0), (127, 0), (129.4, -12), (131, -40)])
    slap(130, 3, -6); hitall(130, 'A#1', 'F5', 0); put('chair', (K('bookPlace1', semis=-9), 130, 2, 0, -8), (V('Cajon/Cajon_hit1_fff_rr1', cut=.25), 130, 1, 0, -10)); pop(134.5, 9, -3); [snap(f, -5, i) for i, f in enumerate((143, 149.5))]; bass(136.5, ((0, 'G1', 3), (2, 'A1', 2), (4, 'A#1', 2)), -1); paper(150, -7, 3, .3, True); whoosh(155.5, .35, -7, 3, -.3, tail=.12)
    # ------------------------------------------------ 156 roll call: every name a tick
    groove(156, 24, 0, back=snare); bass(156, ((0, 'G1', 4), (3, 'G1', 2), (6, 'A#1', 3), (10, 'D2', 2), (12, 'G1', 2), (14, 'F2', 2), (16, 'D#2', 4), (19, 'D#2', 2), (22, 'F2', 2)), 1); stabs(156, GM, (3, 6, 10), -9); stabs(208, EB, (3, 6), -9)
    [put('rattle', (P('BDrumNewhit_v%d_rr%d_Sum' % (4, 1+i % 2), semis=3, cut=.10), 157+1.7*i, -15-.1*i, -.4+.03*i, -12)) for i in range(24)]; put('cards', (K('cardShuffle', semis=-7, cut=1.6, fade=.6, hp=300), 158, -9, 0, -10), (K('cardFan1', semis=-5, cut=.7, fade=.3), 176, -9, .2, -10))
    MEL = ('A#4', 'D5', 'F5', 'G5', 'F5', 'D5', 'A#4', 'C5', 'D5', 'F5', 'G5', 'A#5', 'G5', 'F5', 'D#5', 'G5', 'A#5', 'C6', 'A#5', 'G5')
    for i, m in enumerate(MEL): f = 168+3.25*i; mar(f, m, -5, 5, i % 4 == 0); put('click', (K('ui/switch%d' % (4+i % 4), semis=4, cut=.05), f, -6, .35, -11), (K('cardSlide%d' % (1+i % 4), semis=12, cut=.05, fade=.03, hp=2000), f-.8, -13, .35, -14))
    swoosh(233, -3, .5, -8, 0, .3); stop(231, 232.6, [(0, 0), (232, 0), (235, -18), (240, -50)])
    # ------------------------------------------------ 234 one minute to seven
    [put('click', (V('Woodblock/wood_click_mp', semis=(-7, -10)[i % 2], cut=.06), 234+6.5*i, -8, -.2, -6), (K('ui/switch1', semis=-6, cut=.04), 234+6.5*i, -11, -.2, -8)) for i in range(4)]; pad(234, 26, (('cb.sus', 'D#2'), ('vla.sus', 'A#3'), ('vln.sus', 'F4')), -19, .5, .2); harp(240.5, 'A#5', -14, .3); harp(247, 'F5', -15, .1)
    [put('cards', (K('cardPlace2', semis=-5+3*i, cut=.10), f, 1, .1*i, -8), (K('metalLatch', semis=3, cut=.06), f, -6, .1*i, -8)) for i, f in enumerate((256.8, 258.0))]
    hitall(260, 'D#1', 'G5', 2, True); crash(260, 1); timp(260, 'E', -2) if 'E' in R.TIM else None; chord(260, 54, ('D#2', 'D#3', 'A#3', 'D4', 'G4', 'A#4', 'F5'), -11, .1, .4); run(261, 1.5, ('D#4', 'G4', 'A#4', 'D5', 'F5', 'G5', 'A#5', 'D6', 'F6', 'G6'), -7, harp, .3); put('rattle', (K('handleCoins', semis=7, cut=.7, fade=.4, hp=1500), 261, -8, .3, -10), (K('cloth3', semis=-3, cut=.7, fade=.3), 261, -4, .2, -9)); whoosh(264, .15, -7, 2, .5, tail=.5)
    groove(273, 12, 0, (0, 3, 6, 8), (4, 12)); bass(273, ((0, 'D#2', 3), (3, 'D#2', 2), (6, 'G2', 2), (8, 'A#2', 2), (10, 'F2', 2)), 0); [bell(a, b, -10, .45) for a, b in ((261, 272), (277, 288), (292, 304))]; [brass(a, d, m, -11) for a, d, m in ((273, 6, 'G4'), (279.5, 6, 'A#4'), (286, 13, 'D5'), (299, 12, 'F5'))]; whoosh(311, .35, -8, -1, 0, tail=.2)
    # ------------------------------------------------ 312 conference call: they lift their heads
    groove(312, 32, .5); bass(312, ((0, 'A#1', 4), (3, 'A#1', 2), (6, 'D2', 3), (10, 'F2', 2), (12, 'G2', 3), (16, 'D#2', 4), (19, 'D#2', 2), (22, 'G2', 3), (26, 'F2', 2), (28, 'F2', 2), (30, 'A2', 2)), 1); stabs(312, BB, (3, 6, 10), -9)
    for i in range(26): f = 315+1.35*i; put('chair', (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=-9+.7*i, cut=.10), f, -10+.12*i, .7*math.sin(i*1.9), -11), (K('metalClick', semis=6+rnd(2), cut=.05), f, -15, .7*math.sin(i*1.9), -12))
    [brass(a, d, m, -9) for a, d, m in ((325, 6, 'D4'), (331.5, 6, 'F4'), (338, 6, 'A#4'), (344.5, 6, 'D5'))]; hitall(351, 'A#1', 'F5', 1); crash(351, 0); chord(351, 62, ('D#2', 'D#3', 'A#3', 'D4', 'G4', 'A#4', 'F5'), -13, .05, .6); brass(351, 26, 'F5', -9); swoosh(353, 5, .08, -8, 0, .9); stabs(364, EB, (3, 6, 10), -9)
    for i in range(20): a = 2*math.pi*i/20*1.35; harp(358+2.6*i, ('F6', 'D6', 'A#5', 'G5', 'D6', 'A#5', 'G5', 'F5')[i % 8], -9, .85*math.sin(a)); i % 2 == 0 and put('click', (K('ui/switch%d' % (4+i % 5), semis=5, cut=.05), 358+2.6*i, -12, .85*math.sin(a), -10))
    whoosh(414, .4, -8, -2, 0, tail=.1); stop(413.5, 415, [(0, 0), (414, 0), (418, -20), (424, -50)])
    # ------------------------------------------------ 416 a quiet cup of tea
    keys(416, ('D#3', 'G3', 'D4', 'F4'), 9, -9, .55, -8); china = lambda f, g, st=0, pan=0.: put('cups', (tone('glock', midi('D7')+st, .08, .8, .05), f, g-4, pan, -12), (P('Triangle6-HitFM_v2_rr1_Sum', semis=-2+st, cut=.05), f, g-13, pan, -12), (K('chipLay1', semis=7+st, cut=.05), f, g-1, pan, -12)); [china(420+1.3*i, -13+1.2*i, (0, 3, 1, 4, 0)[i], -.1) for i in range(5)]
    [play('vc.pizz', midi('F3')-i*2, 428+1.3*i, 2, -7-i*.4, .8, -11, pan=-.1+.08*i) for i in range(8)]; whoosh(433, .2, -8, 4, .1, tail=.3); put('rattle', (K('cloth2', semis=2, cut=.4, fade=.2), 430, -10, .2, -10)); stop(438.8, 439.8, [(0, 0), (439.6, 0), (442, -20), (448, -56)])
    # 440 time stands still
    [play('vln.trem', m, 440, 27.5, -20, .4, -5, rel=.05, att=.5) for m in ('A5', 'D#6')]; play('cb.sus', 'F1', 440, 27, -14, .5, -10, att=.4, rel=.05); put('drum', (V('Cajon/Cajon_hit2_f_rr1', semis=-7, cut=.4, fade=.2), 440, -4, 0, -8))
    [put('click', (V('Woodblock/wood_click_mp', semis=(5, 2)[i % 2], cut=.05), 446.5+6.5*i, -10, .3, -5)) for i in range(3)]; [(put('drum', (P('BDrumNewhit_v3_rr1_Sum', semis=-3, cut=.25), 443+13*i, -5, 0, -14)), put('drum', (P('BDrumNewhit_v3_rr2_Sum', semis=-3, cut=.25), 446.4+13*i, -8, 0, -14))) for i in range(2)]; whoosh(467.4, .5, -7, 6, -.7, tail=.02)
    # 468 the cord has it
    slap(468, 3, 4, -.3); [play('cb.pizz', midi('F2')+k, 468+.9*i, 2.2, -2-1.5*i, 1., -10, pan=-.3) for i, k in enumerate((0, 7, 12, 19, 24))]; hitall(468, 'F1', 'C5', 0); whoosh(474, .3, -8, 7, 0, tail=.1); run(472, 1.6, ('F4', 'A4', 'C5', 'D#5', 'F5', 'A5', 'C6', 'D#6', 'F6'), -7, harp, .3); [china(f, g, st, .1) for f, g, st in ((488, 2, 0), (490.4, -5, 3), (492.2, -9, 1), (493.4, -13, 4))]; snare(481, -9); by(482, -7, 5, .8)
    keys(494, ('A#2', 'F3', 'D4', 'A4', 'C5'), 12, -6, .6, -8); bass(494, ((0, 'A#1', 4), (3, 'D2', 2), (4, 'F2', 2), (6, 'G2', 2)), -1); [snap(f, -5, i) for i, f in enumerate((500.5, 513.5))]; [kick(f, -5) for f in (494, 507)]; marh(497.2, 'F5', -6); marh(500.5, 'A#5', -6)
    # ------------------------------------------------ 520 the handset comes home
    [whoosh(f, .2, -8, st, p, tail=.2) for f, st, p in ((524, 2, .6), (532, 4, -.3), (540, 7, .2))]; roll(526, 545, -20, -8, 1.625); run(533, 1.45, ('F4', 'G4', 'A4', 'A#4', 'C5', 'D5', 'D#5', 'F5'), -8, marh, .5); [play('vln.trem', m, 527, 18.6, -17, .5, -7, rel=.05, att=.5) for m in ('C5', 'A5')]
    clack(546, 3, -3, ring=.0); put('chair', (K('bookPlace2', semis=-6), 546, 1, 0, -8), (K('metalPot1', semis=5, cut=.3, fade=.2), 546, -9, 0, -8)); hitall(546, 'A#1', 'A#5', 2, True); timp(546, 'G', -3) if False else None; crash(546, 2); [play('glock', m, 546+.96*i, 9, -7-3*i, .9, -6, 'tone', .7, pan=.1) for i, m in enumerate(('A6', 'C#7', 'A6'))]; brass(546, 16, 'D5', -7)
    groove(546, 8, 0, (0, 3, 6), (4,)); bass(546, ((0, 'A#1', 4), (3, 'A#1', 2), (6, 'C2', 2)), 1); stabs(546, BB, (3, 6), -8)
    # the dial: drawn round, and running back
    [put('click', (K('ui/switch%d' % (1+i % 3), semis=-4+.6*i, cut=.05), 550+1.25*i, -9+.2*i, .2, -10)) for i in range(11)]; put('chair', (K('metalLatch', semis=2, cut=.10), 564.5, -5, .3, -9)); [put('click', (K('ui/switch%d' % (1+i % 3), semis=1, cut=.04), 567+1.85*i, -9, .2-.02*i, -10), (K('metalClick', semis=-5, cut=.05), 567+1.85*i, -17, .2, -10)) for i in range(15)]; put('chair', (K('metalLatch', semis=-3, cut=.12), 594.4, -4, .1, -8)); by(566, -9, 0, 0)
    # 578 who it is
    chord(574, 66, ('D#2', 'D#3', 'A#3', 'D4', 'F4', 'A#4', 'D5'), -12, .5, .6); keys(576, ('D#2', 'A#2', 'G3', 'D4', 'F4'), 26, -8, .6, -7); bass(576, ((0, 'D#2', 9),), -1); [dot(f, k, -2) for f, k in ((578, 'D'), (582, 'A'))]; bass(612, ((0, 'F2', 8),), -2); keys(612, ('F2', 'C3', 'A3', 'D#4', 'G4'), 24, -9, .6, -7)
    TUNE_ = {'1': 'A#4', '3': 'D5', '4': 'F5', '5': 'G5', '8': 'C6', '9': 'D6'}
    for i, d in enumerate('919491335814'): f = 596+1.0*i; marh(f, TUNE_[d], -5, 6); put('click', (K('ui/click%d' % (1+i % 5), semis=2, cut=.05), f, -8, -.3+.05*i, -10))
    [harp(f, m, -10, p) for f, m, p in ((619, 'F5', -.3), (625.5, 'A5', 0), (632, 'C6', .3))]; [snap(f, -10, i) for i, f in enumerate((585, 611, 637))]; [kick(f, -9) for f in (598, 624)]
    # 641 back, and the cord writes the word again
    whoosh(650, .4, -8, 2, -.2, tail=.25); chord(642, 60, ('A#1', 'F2', 'D3', 'A3', 'C4', 'F4'), -15, .6, .6); bass(650, ((0, 'A#1', 4), (4, 'F2', 2), (6, 'G2', 2), (8, 'C2', 4), (12, 'D2', 2), (14, 'D#2', 2), (16, 'F2', 3)), -3); [snap(f, -8, i) for i, f in enumerate((663, 689))]; [kick(f, -7) for f in (650, 676)]
    for i in range(16): f = 659+1.65*i; play('vc.pizz', midi(('A#3', 'C4', 'D4', 'F4', 'G4', 'F4', 'D4', 'C4')[i % 8]), f, 1.6, -9, .8, -11, pan=-.5+.07*i); i % 2 or put('rattle', (K('handleCoins2', semis=9, cut=.08, hp=1800), f, -16, -.5+.07*i, -12))
    L2 = ('A#3', 'C4', 'D4', 'F4', 'G4', 'A#4', 'C5', 'D5', 'F5', 'G5', 'A#5', 'D6'); [(mar(688+1.75*i, m, -8), pop(688+1.75*i, i-3, -7, .5*(-1)**i)) for i, m in enumerate(L2)]; bass(708.5, ((0, 'F2', 3), (4, 'F1', 2)), -4)
RIDE = ((0, -1), (24, 0), (77, 0), (78, 1), (126, 1.5), (156, 1.5), (231, 1.5), (234, -4), (256, -4), (260, 2), (311, 1.5), (312, 1.5), (351, 2.5), (413, 2), (416, -3), (438, -2), (441, -5), (466, -4), (468, 2.5), (494, 0), (520, 0), (546, 3), (566, 1), (580, -1), (640, -2), (690, -2), (728, -1))          # frame, dB
if __name__ == '__main__': from ten.call.edit import END; write(film, END, RIDE)
