"""The sound of "The committee.": D minor, 120 bpm, played like a serial that takes itself very seriously. Tremolo strings, brass, timpani, thunder from bass drums. Every speaker is one recorded instrument, a note to a syllable:
Dr. Rao a trombone, Dr. Fatima a trumpet, Dr. Menon a solo violin, Dr. Kulkarni a cello; the tablet is a marimba.
python ten/committee/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from orch import Section
import glob
SOLO = {}
def say(who, L, g=-3., pan=0., hard=.85, send=-8):
    """A line on one instrument: (frame, note, length in frames[, dB more])."""
    F_ = dict(violin=('Strings/Solo Violin/Arco Vib', 0), trombone=('Brass/Tenor Trombone/vib', 1), mute=('Brass/Trumpet/straightM-sus', 1))
    for q in L:
        f, m, d = q[:3]; x = q[3] if len(q) > 3 else 0
        if who in F_:
            if who not in SOLO: SOLO[who] = Section(*F_[who])
            y = SOLO[who].note(midi(m), d/24, hard, .012, .16); a = attack(y) if d < 12 else 0; mput('solo', ((y*db(-20-loud(y, .06 if d < 12 else .3))).astype(np.float32), a), f, g+x, pan, send)
        else: play(who, m, f, d, g+x, hard, send, 'solo', .14, .008, pan)
def thunder(f, g=0., long=1.6, pan=0.):
    """Bass drums: a crack and a long roll behind it."""
    B = lambda n, **k: hit(VM+'Struck Membranophones/Bass Drum 2/'+n+'.wav', **k); put('thunder', (B('bassdrum_hit_ff', cut=1.6, fade=1.), f, g, pan, -4), (P('BDrumNewhit_v7_rr1_Sum', cut=.9, fade=.6), f+1, g-3, -pan, -5), (B('bassdrum_roll_ff', cut=long, fade=long*.7, semis=-3), f+4, g-6, -.3, -5), (B('bassdrum_roll_mf', cut=long*1.2, fade=long*.9, semis=-5), f+9, g-9, .4, -4)); mput('air', S('drum_cymbal_hard', semis=-7, cut=.5, fade=.45, hp=1500), f-.5, g-17, pan, -6)
def stab(f, N_=('D3', 'F3', 'A3', 'D4', 'F4'), g=-6., d=3.): [play(w, m, f, d, g-(1.5 if i else 0), .95, -7, 'brass', .12) for i, (w, m) in enumerate(zip(('tba.stac', 'tbn.stac', 'hn.stac', 'hn.stac', 'tpt.stac'), N_))]; timp(f, 'D', g+7); [play(w, m, f, 2.2, g-3, .95, -10) for w, m in (('cb.spic', 'D2'), ('vc.spic', 'D3'), ('vla.spic', 'A3'), ('vln.spic', 'D4'))]
def trem(a, b, N_, g=-15., att=.5): pad(a, b-a, [(w, m) for w, m in zip(('cb.trem', 'vc.trem', 'vla.trem', 'vln.trem', 'vln.trem'), N_)], g, att, .25)
def gasp(f, N_=('D4', 'Ab4', 'C5', 'F5'), g=-7.): [play(w, m, f, 9, g, .8, -5, 'brass', .3, .10) for w, m in zip(('tbn.sus', 'hn.sus', 'hn.sus', 'tpt.sus'), N_)]; cymb(f+1, g-6, .5)
def squeak(a, b, g=-10., st=0.):
    """A marker, or steel that lets go: short rubs that climb."""
    L = np.arange(a, b, 1.35); [mput('squeak', hit(PI+'ambi_glass_rub.flac', st+9+4.*i/len(L)+rnd(.7), cut=.05, fade=.03, off=.9+.07*(i % 6), hp=1300), f, g+rnd(1.2), .15, -13) for i, f in enumerate(L)]; [mput('squeak', K('creak%d' % (1+i % 3), semis=st+11+i*.8, cut=.07, fade=.04, hp=900), f+.5, g-3, .1, -14) for i, f in enumerate(L[::2])]
def coilup(f, g=-9., st=0., pan=0.): put('rattle', (V('Guiro/Guiro_Fast_rr1_Mid', semis=st+7, cut=.22, fade=.08, hp=700), f, g, pan, -12), (K('metalLatch', semis=st+3, cut=.12), f+1, g-4, pan, -11)); by(f, g-1, 2+st, pan)
def lamp(f, g=-9., st=0., pan=0.): put('click', (K('metalClick', semis=st, cut=.08), f, g, pan, -10), (K('ui/switch%d' % (4+int(abs(st)) % 4), semis=st, cut=.05), f, g+1, pan, -12))
def film():
    band.tempo(3.); r = R.r
    # ------------------------------------------------ 0 the board. the marker still rolls
    stab(0, g=-6); whoosh(4, .2, -8, 1, 0, tail=.2); stab(9, ('D3', 'F3', 'Bb3', 'D4', 'G4'), -5); trem(2, 72, ('D2', 'D3', 'A3', 'D4', 'F4'), -15, .3)
    for i in range(13): f = 1+i*1.55+i*i*.115; put('click', (K('chipLay%d' % (1+i % 3), semis=6-i*.15, cut=.05), f, -9-i*.75, .2+.02*i, -13), (K('dieThrow%d' % (1+i % 3), semis=9, cut=.05, hp=900), f+.4, -15-i*.7, .2, -13))
    thunder(24, 1, 1.4, -.4); whoosh(37, .32, -5, 2, -.2, tail=.18); stab(48, ('D3', 'A3', 'D4', 'F4', 'A4'), -7); thunder(49, -5, 1.0, .5); [timp(f, 'D', g) for f, g in ((60, -5), (63, -7), (66, -3), (69, -1))]; [play('cb.pizz', m, f, 4, -8, .9, -12) for f, m in ((54, 'D2'), (57, 'C#2'), (60, 'D2'))]
    # ------------------------------------------------ 72 Dr. Rao: veg
    whoosh(77, .3, -6, 4, -.2, tail=.15); coilup(78, -5, 0, -.1); lamp(80.5, -4, -2); stab(81, ('D3', 'F3', 'G#3', 'D4', 'F4'), -8); say('trombone', ((82, 'A2', 9),), 0, .1)
    slap(90, 6, -6); put('drum', (K('bookPlace1', semis=-7, cut=.4, fade=.2), 90, 3, 0, -8), (V('Cajon/Cajon_hit1_fff_rr1', semis=-5, cut=.35), 90, 1, 0, -9)); timp(90, 'D', 2); thunder(91, -4, 1.1, .3); put('drip', *[(K('ui/switch%d' % (1+i % 6), semis=8+rnd(3), cut=.04, hp=1500), 94+i*1.1+rnd(.4), -14-i*.5, rnd(.7), -8) for i in range(13)]); [mput('drip', V('Woodblock/wood_click_mp', semis=9+i*2 % 7, cut=.04), 95+i*2.1, -17-i*.6, rnd(.6), -7) for i in range(7)]
    say('trombone', ((106, 'D3', 6), (113.5, 'C3', 3.5, -1), (117, 'A2', 15, 1)), 0, .1); stab(114, ('D3', 'F3', 'A3', 'D4', 'A4'), -9); trem(92, 144, ('D2', 'D3', 'G#3', 'D4', 'F4'), -17, .4); [play('cb.pizz', m, f, 3, -8, .9, -12) for f, m in ((120, 'D2'), (126, 'D2'), (132, 'F2'), (138, 'E2'))]
    # ------------------------------------------------ 144 Dr. Fatima: then I resign
    whoosh(143.5, .35, -4, 4, .2, tail=.2); coilup(147, -5, 3, .2); lamp(152.5, -4, 1, .2); stab(153, ('Bb2', 'D3', 'F3', 'Bb3', 'D4'), -6); say('tpt.sus', ((156, 'D5', 4), (161.5, 'F5', 3), (165, 'E5', 4), (170, 'A5', 17, 1)), -2, .1)
    thunder(163, 3, 2.0, -.3); put('cards', (K('cardPlace2', semis=-4, cut=.12), 171, 2, -.3, -9), (K('bookPlace2', semis=5, cut=.12), 171, -2, -.3, -9)); stab(171, ('A2', 'C#3', 'E3', 'A3', 'C#4'), -7); trem(156, 216, ('Bb1', 'Bb2', 'F3', 'D4', 'Bb4'), -16, .4); [timp(f, 'A', g) for f, g in ((192, -5), (198, -8), (204, -5), (210, -9))]
    # ------------------------------------------------ 216 Dr. Menon: my mother was veg
    [harp(216+i*2.2, m, -8, .3-.1*i) for i, m in enumerate(('A5', 'F5', 'D5', 'A4', 'F4', 'D4'))]; pad(222, 88, (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vla.sus', 'A3'), ('vla.sus', 'F4')), -17, .9, .6)
    say('violin', ((232, 'A4', 6), (238, 'D5', 5), (242.5, 'C5', 3.5), (246, 'Bb4', 6), (252, 'A4', 26, 1), (283, 'G4', 5, -3), (288, 'F4', 20, -2)), -1, -.1, .5, -5); coilup(238, -17, -4); squeak(256, 262, -21, -8)
    [chime(f, m, g, -.2, .9) for f, m, g in ((266, 'D6', -15), (286, 'A5', -13))]; put('drip', (K('ui/switch3', semis=10, cut=.04), 300, -9, .3, -4), (V('Woodblock/wood_click_mp', semis=12, cut=.05), 300, -10, .3, -3)); [play('vc.pizz', m, f, 6, -11, .6, -8) for f, m in ((240, 'D3'), (264, 'A2'), (288, 'F2'))]
    # ------------------------------------------------ 312 Dr. Kulkarni turns round
    timp(312, 'D', -1); thunder(313, -7, 1.6); trem(312, 398, ('D2', 'D3', 'Ab3', 'Cb4', 'F4'), -16, 1.2); squeak(326, 338, -19, -10); lamp(330, -5, -3)
    say('vc.sus', ((323, 'D3', 4), (328, 'F3', 3), (332, 'Ab3', 7, 1), (340, 'G3', 4), (344.5, 'F3', 3.5), (348, 'Ab3', 11, 1)), 0, -.1); [timp(f, 'D', g) for f, g in ((336, -8), (348, -6), (360, -4))]
    say('vc.sus', ((366, 'A3', 3.5), (370, 'Bb3', 3), (373.5, 'A3', 4), (378, 'C4', 5, 1), (384, 'B3', 2.8), (387, 'D4', 9, 2)), 0, -.1); [play('cb.pizz', 'D2', f, 3, -7, .9, -11) for f in (372, 378, 384, 390)]
    gasp(397); [coilup(396+i*.8, -9, i*2, .5*(-1)**i) for i in range(4)]; whoosh(399, .25, -6, 3, 0, tail=.2); roll(399, 408, -18, -6, .75); [timp(f, 'A', g) for f, g in ((402, -4), (404, -3), (406, -1))]
    # ------------------------------------------------ 408 all at once
    hitall(408, 'D2', 'D5', 1, True); thunder(408, 1, 2.); crash(408, 1); U = ((408, ('D3', 'F3', 'A3', 'D4', 'F4')), (420, ('D3', 'F3', 'G#3', 'D4', 'F4')), (432, ('Bb2', 'D3', 'F3', 'Bb3', 'D4')), (444, ('Bb2', 'D3', 'E3', 'Bb3', 'E4')), (456, ('G2', 'Bb2', 'D3', 'G3', 'Bb3')), (468, ('G2', 'Bb2', 'E3', 'G3', 'C#4')), (480, ('A2', 'C#3', 'E3', 'A3', 'C#4')), (492, ('A2', 'C#3', 'G3', 'A3', 'E4')))
    [(stab(f, n, -6), stab(f+9, n, -9)) for f, n in U]; [arp(408+48*k, L, 16, -7+k, 'vln.spic') for k, L in enumerate((('D5', 'F5', 'A5', 'F5', 'E5', 'G#5', 'B5', 'G#5'), ('G5', 'Bb5', 'D6', 'Bb5', 'A5', 'C#6', 'E6', 'C#6')))]; [arp(408+48*k, L, 16, -9+k, 'vc.spic') for k, L in enumerate((('D3', 'D3', 'A3', 'D3'), ('G2', 'G2', 'A2', 'A2')))]; [toms(f, -5, 2.) for f in (423, 447, 471)]; [kick(f, 1) for f in range(408, 504, 12)]; [timp(f, 'D' if f < 456 else 'G' if f < 480 else 'A', 0) for f in range(408, 504, 6)]
    say('trombone', [(f, m, d) for f, m, d in ((409, 'A3', 3), (422, 'D3', 3), (434, 'F3', 5), (446, 'G#3', 3), (450, 'A3', 4), (462, 'Bb3', 6), (476, 'A3', 3), (482, 'C#4', 12))], -3, .5); say('tpt.sus', [(f, m, d) for f, m, d in ((413, 'F5', 3), (417, 'E5', 3), (427, 'D5', 3), (430, 'G#5', 5), (443, 'F5', 4), (455, 'D5', 4), (466, 'E5', 3), (470, 'A5', 7), (486, 'G5', 14))], -5, -.4)
    say('violin', [(f, m, d) for f, m, d in ((411, 'D6', 5), (425, 'C6', 5), (438, 'Bb5', 6), (452, 'A5', 8), (472, 'E6', 8), (484, 'A6', 16))], -4, -.6, .9); say('vc.sus', [(f, m, d) for f, m, d in ((415, 'D4', 4), (428, 'G#3', 4), (440, 'F3', 5), (458, 'E4', 5), (474, 'C#4', 5), (488, 'E4', 12))], -3, .35)
    [coilup(f, -8, rnd(5), rnd(.8)) for f in (410, 416, 424, 431, 437, 445, 451, 460, 467, 478, 487)]; riffle([(409+90*u, rnd(.9), 50.) for u in r.random(150)], -10, 4., 50., 'cards', -13); [thunder(f, -4, .9, rnd(.5)) for f in (432, 456, 480)]; [by(f, -9, rnd(5), rnd(.8)) for f in range(414, 500, 9)]; squeak(466, 500, -17, -2); roll(480, 503, -16, -3, .75); cymb(503, -5, 1.0); whoosh(502, .5, -5, 4, 0, tail=.05)
    # ------------------------------------------------ 504 the door. silence
    put('drum', (K('doorClose_4', semis=-6, cut=.5, fade=.3), 504, 3, 0, -4), (S('perc_door', semis=-3, cut=.6, fade=.4), 504, 0, 0, -4), (K('doorOpen_1', semis=-4, cut=.5, fade=.25), 505, -3, 0, -6)); slap(504, 2, -7); stop(505.5, 507, [(0, 0), (506, 0), (509, -26), (516, -70)])
    play('vln.sus', 'A6', 513, 40, -23, .3, -2, rel=.4, att=1.); play('vln.sus', 'E6', 516, 37, -25, .3, -2, rel=.4, att=1.); [mput('cards', K('cardSlide%d' % k, semis=5, cut=.10, fade=.06, hp=1200), f, g, p, -8) for k, f, g, p in ((2, 518, -14, -.4), (4, 527, -17, .5), (6, 537, -19, -.1))]; lamp(524, -20, 5, .3)
    # ------------------------------------------------ 552 the tablet comes down the table
    mput('slide', swell(PI+'ambi_swoosh.flac', .5, 1.6, -9), 554, -8, 0, -9); [mput('slide', K('cardSlide%d' % (1+i % 8), semis=-9+i*.12, cut=.16, fade=.10, hp=250), 549+i*2.1, -10-(i/24)*5, .25*math.sin(i*.6), -12) for i in range(23)]; [by(f, g, s, p) for f, g, s, p in ((571, -13, 0, -.4), (581, -13, 2, .4), (590, -14, 3, -.3))]; bass(552, ((0, 'D2', 4), (4, 'F2', 3), (8, 'A2', 3), (12, 'C3', 3)), -4)
    put('chair', (V('Hand Chimes/sus_A4_r01_main', semis=15, cut=.5, fade=.35), 598, -8, .2, -6), (K('ui/switch7', semis=5, cut=.06), 598, -2, .2, -10), (K('cardPlace1', semis=-2, cut=.12), 598, 0, 0, -10)); [put('drip', (V('Finger Cymbals/'+FC, semis=-2, cut=.3, fade=.2), 598, -14, .3, -7)) for FC in FCY[:1]]
    # it speaks: marimba, calm
    for L in (((574, 'D5'), (582, 'F5'), (585, 'A5')), ((602, 'C6'), (606, 'A5'), (609, 'G5'), (612, 'A5')), ((627, 'D5'), (629, 'F5'), (632, 'A5'), (635, 'G5'), (639, 'F5'), (642, 'A5'), (645, 'C6'), (648, 'D6'))): [marh(f, m, -2) for f, m in L]
    chord(600, 24, ('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'A4'), -15, .4, .5); chord(624, 26, ('C2', 'C3', 'G3', 'E4', 'G4', 'C5'), -15, .3, .5); bass(600, ((0, 'Bb1', 8), (8, 'C2', 8)), -3); [snap(f, -10, i) for i, f in enumerate((612, 636))]; [pop(f, 3, -13) for f in (606, 610, 614, 618)]
    # ------------------------------------------------ 648 the knot comes loose
    squeak(650, 672, -9, -4); [coilup(f, -11, s, p) for f, s, p in ((656, 4, -.3), (662, 1, .3), (668, -2, -.1), (674, -4, .2))]; put('slide', *[(K('cardShove%d' % (1+i), semis=-7, cut=.3, fade=.2), 678+i*4, -9, .5*(-1)**i, -11) for i in range(4)]); chord(650, 44, ('D2', 'D3', 'A3', 'F4', 'A4'), -20, .8, .5)
    say('mute', ((669, 'A4', 3.5), (673, 'C5', 3.5), (677, 'E5', 13)), -7, .1, .4, -6); say('trombone', ((677, 'E3', 12),), -13, .1, .4); [marh(f, m, -1) for f, m in ((694, 'A5'), (699, 'D6'), (702, 'F#6'), (705, 'A6'))]; put('tone', (pitched(VC+'Hand Chimes/sus_D5_r01_main.wav', 1173., 'D5', cut=1.2, fade=.7), 699, -7, 0, -4)); gasp(696, ('D3', 'F#3', 'A3', 'D4'), -15); chord(696, 26, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'), -15, .2, .6)
    # ------------------------------------------------ 720 they bow; out go the rings
    pad(720, 48, (('cb.sus', 'G1'), ('vc.sus', 'G2'), ('vc.sus', 'D3'), ('vla.sus', 'B3'), ('vln.sus', 'D4'), ('vln.sus', 'A4')), -14, .5, .5); [(coilup(f, -14, -5+i, .5*(-1)**i), harp(f, m, -7, .4*(-1)**i)) for i, (f, m) in enumerate(((724, 'B4'), (729, 'A4'), (734, 'F#4'), (739, 'D4')))]
    for f, m in ((722, 'D5'), (726, 'F#5'), (729, 'A5'), (736, 'B5'), (741, 'A5'), (744, 'D6')): marh(f, m, -3)
    [(lamp(f, -7, -i, .4*(-1)**i), put('cloth', (K('cloth%d' % (1+i), semis=3, cut=.2, fade=.12), f, -12, .4*(-1)**i, -9))) for i, f in enumerate((745, 750, 755, 760))]; whoosh(767, .5, -8, 1, 0, tail=.3)
    # ------------------------------------------------ 768 the mark, on blue. D major at last
    bass(768, ((0, 'D2', 4), (4, 'A2', 3), (8, 'D3', 3), (12, 'F#2', 3)), 0); groove(780, 9, -5, (0, 3, 6), (4,), tab=False, back=snap); arp(768, ('D5', 'A4', 'F#5', 'A4', 'E5', 'A4'), 14, -11, 'vla.spic'); [coilup(f, -8, s, p) for f, s, p in ((770, 0, -.5), (776, 3, 0), (780, 5, .5), (786, 7, .4))]; run(770, 3, ('A4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6'), -8, mar)
    [dot(f, k, 1) for f, k in ((802, 'D'), (804, 'A'), (812, 'F'))]; whoosh(811, .4, -8, 3, 0, tail=.2); hitall(812, 'D2', 'D5', 1, True); timp(812, 'D', 2); crash(812, 0); chord(812, 116, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5', 'F#5'), -10, .05, .8); [brass(a, d, m, -10) for a, d, m in ((812, 12, 'A4'), (824, 24, 'D5'))]; keys(812, ('D2', 'A2', 'F#3', 'A3', 'D4'), 40, -6, .6, -7)
    for i, m in enumerate(('A4', 'D5', 'F#5', 'A5', 'D6')): harp(836+6*i, m, -9, -.3+.15*i)
    bass(848, ((0, 'G2', 5), (4, 'A2', 5)), -4); [snap(f, -11, i) for i, f in enumerate((852, 900))]
        # the question, the button, the press: like a message that is sent
    marh(840, 'F#5', -8); harp(843, 'A5', -10); pop(856, 6, -5); put('click', (K('ui/switch7', cut=.06), 876, -1, 0, -10), (K('ui/click3', cut=.05), 876, -3, 0, -10)); chime(877, 'A5', -8, -.1, .5); chime(880, 'D6', -7, .1, .8); harp(894, 'A4', -13); harp(906, 'D5', -14)
    # ------------------------------------------------ 929 up they snap. The marker squeaks, and it all begins again
    [coilup(929+i*.5, -4, 5+i, .4*(-1)**i) for i in range(3)]; whoosh(937, .35, -4, 5, 0, tail=.1); squeak(943, 952, -3, 0); trem(938, 960, ('D2', 'D3', 'A3', 'D4', 'F4'), -15, .7); put('click', (K('chipLay2', semis=2, cut=.08), 959, -2, .2, -11), (K('dieThrow1', semis=5, cut=.1), 959, -4, .2, -11)); roll(948, 959, -22, -10, 1.); whoosh(959, .3, -9, 2, 0, tail=.1)

FCY = [os.path.basename(p)[:-4] for p in sorted(glob.glob(VC+'Finger Cymbals/*.wav'))]
RIDE = ((0, 1), (40, 0), (71, 0), (90, 1), (143, 0), (163, 1), (215, -1), (220, -3), (300, -3), (312, -1), (395, 0), (408, 2.5), (504, 3), (508, 2), (520, -2), (552, -1), (650, -1), (720, -1), (768, 0), (811, 1), (812, 2), (850, 0), (932, 0), (960, 1))          # frame, dB
if __name__ == '__main__': from ten.committee.edit import END; write(film, END, RIDE, gains=dict(solo=5.5, str=-5, thunder=3., drip=-1, squeak=-3, slide=0, cloth=0))
