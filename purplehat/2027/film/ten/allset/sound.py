"""The sound of "All set.": 120 bpm, 3 frames to a sixteenth, B flat major, four on the floor: kick, brass, piano stabs, claps, strings that climb with every lamp. Every arrival has its noise: letters, cases, pins, chains, headsets, tiles, lamps, chairs.
python ten/allset/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
BB, GM, EB, F7 = ('A#3', 'D4', 'F4', 'A4'), ('A#3', 'D4', 'F4', 'G4'), ('A#3', 'D4', 'D#4', 'G4'), ('A3', 'C4', 'D#4', 'F4')
FOUR = (0, 4, 8, 12)
def boom(f, g=0., n='A#2'): put('drum', (P('BDrumNewhit_v5_rr1_Sum', semis=-4, cut=.5, fade=.25), f, g, 0, -8), (V('Cajon/Cajon_hit1_fff_rr1', semis=-7, cut=.3), f, g-3, 0, -8), (pitched(VP+'Timpani/Timpani2_Hit_v4_rr2_Sum.wav', 180.2, n, cut=.6, fade=.3), f, g-4, 0, -6))
def steel(f, g=0., st=0., pan=0., ring=.3): put('chair', (V('Anvil/Anvil_Hit1_v2_rr1_Mid', semis=st, cut=ring, fade=ring*.6), f, g-6, pan, -7), (K('metalLatch', semis=st-2), f, g, pan, -9), (K('metalClick', semis=st-5), f, g-2, pan, -9))
def wood(f, g=0., st=0., pan=0.): put('chair', (V('Cajon/Cajon_hit1_fff_rr1', semis=st, cut=.14), f, g-2, pan, -9), (K('bookPlace1', semis=st, cut=.14), f, g-3, pan, -10), (K('chop', semis=st+2, cut=.06), f, g-7, pan, -11))
def film():
    band.tempo(3.); r = R.r; CH = [K('chipLay1', semis=s, cut=.03, fade=.02) for s in (-9, -7, -5)]+[K('metalClick', semis=s, cut=.03, fade=.02, hp=900) for s in (3, 6)]
    # ------------------------------------------------ 0 an empty hall in the morning: a harp, a drop of piano, a lot of room
    [harp(f, m, g, p) for f, m, g, p in ((0, 'F4', -9, -.3), (3, 'A#4', -9, -.1), (6, 'D5', -9, .1), (12, 'F5', -10, .2), (18, 'A5', -11, .3))]; keys(0, ('A#2', 'F3', 'D4'), 20, -10, .5, -5)
    boom(24, 0); [wood(28.6+.5*i, -10+rnd(1), 3+i, -.4+.16*i) for i in range(6)]; harp(27, 'A#5', -13, .3)
    boom(36, 3); crash(36, -3); hitall(36, 'A#1', 'F5', -2); [pop(37+1.1*i, 2+3*i, -10, -.3+.3*i) for i in range(3)]; whoosh(39, .22, -9, 6, 0, tail=.3)
    for i, a in enumerate((43.5, 45.2, 46.9)): by(a-3, -9, -2+i, (-.6, .6, .7)[i]); put('rattle', (K('cardSlide3', semis=-9, cut=.3, fade=.1), a-1, -9, (-.5, .3, .5)[i], -9)); steel(a, -7, -4+i, (-.4, .1, .4)[i], .12)
    for i, a in enumerate((49., 50.6, 52.2)): wood(a, -4, -6+3*i, (-.4, .1, .4)[i])
    for i, a in enumerate((53., 55., 57.)): clack(a, -4+i, -3+2*i, (-.4, .1, .4)[i], full=False)
    kick(48, -2); kick(60, -2); fill(66, 4, -11, 2.4, 1.5); [put('rattle', (K('chipsHandle%d' % (1+i), semis=-10, cut=.5, fade=.3, lp=2500), 57+3*i, -10, (-.4, 0, .4)[i], -10)) for i in range(3)]; whoosh(70.5, .4, -5, -2, 0, tail=.15)
    bass(48, ((0, 'A#1', 3), (4, 'F2', 3), (6, 'A2', 1.6)), -2)
    # ------------------------------------------------ 72 up: truss, pins, chains
    hitall(72, 'A#1', 'A#4', -1); groove(72, 8, 0, (0, 4), (4,), tab=False); bass(72, ((0, 'A#1', 3), (3, 'A#1', 1.5), (6, 'D2', 2)), 0); stabs(72, BB, (3, 6), -8)
    for i, a in enumerate((82, 81, 82.5, 84, 82.9, 84.3, 84.9)): steel(a, -8, -7+2*(i % 4), rnd(.7), .2)
    [by(f, -9, -4+i, .6*(-1)**i) for i, f in enumerate((75, 78, 81))]; whoosh(88, .3, -11, 4, 0, tail=.2)
    kick(96, -1); bass(96, ((0, 'G1', 2), (2, 'G2', 2)), 0)
    for f, st in ((96, 4), (102, 9)): put('click', (K('metalClick', semis=st-2, cut=.10), f-.8, -4, 0, -10)); steel(f, 3, st, 0, .5); slap(f, -3, 5)
    chime(96.3, 'D5', -13, -.1, .7); chime(102.3, 'F#5', -60, .1, .1); play('glock', 'F6', 102.3, 4, -13, .8, -5, 'tone', .4)
    [put('click', (K('metalLatch', semis=5+(i % 2), cut=.04, fade=.02), 105+1.05*i, -11+.1*i, -.5 if i % 2 else .5, -11)) for i in range(28)]; run(105, 3, ('D4', 'F4', 'A#4', 'C5', 'D5', 'F5', 'A5', 'A#5', 'D6'), -8); [kick(f, -2) for f in (108, 120, 132)]; snare(120, -3)
    pad(105, 30, (('vla.trem', 'F4'), ('vln.trem', 'A#4'), ('vln.trem', 'D5')), -16, .6, .15); bass(108, ((0, 'D#2', 3), (4, 'F2', 3), (8, 'A#1', 4)), 0)
    for sy in (0, 1):
        for i in range(5): f = 119+1.7*i+3*sy; steel(f, -9, 2+i, -.6+.3*i, .1); play('vln.spic', midi('A#4')+(0, 2, 4, 7, 9)[i]+(0, 3)[sy], f, 1.4, -11, .7, -9)
    boom(134, -1); steel(134, 0, -5, 0, .6); brass(134, 9, 'A#4', -8); fill(138, 4, -10, 2.2, 1.5); whoosh(143.6, .3, -8, 5, 0, tail=.05)
    # ------------------------------------------------ 144 head: hooks
    groove(144, 16, .5, FOUR, (4, 12), off=0); bass(144, ((0, 'G1', 3), (3, 'G2', 1.5), (6, 'F2', 2), (8, 'D#2', 3), (11, 'D#2', 1.5), (14, 'F2', 2)), 1); stabs(144, GM, (6, 10, 14), -8); wood(144, -2, 6)
    put('chair', (K('metalClick', semis=0, cut=.15), 156, 2, 0, -9), (K('clothBelt', semis=2, cut=.2), 156, -5, 0, -12)); wood(156, -4, 7); put('click', (K('beltHandle1', semis=6, cut=.12), 163, -7, .2, -10)); marh(168, 'A#5', -5); marh(171, 'F6', -7)
    ev = [];  [ev.append((17+3.7*math.hypot(c-4, (q-2)*1.1)+1.4*r.random(), (c-4)/4., 60.)) for c in range(9) for q in range(5) if (c, q) != (4, 2)]; riffle([(144+a, b, c) for a, b, c in ev], -5, 7., 60., 'cards', -12, CH)
    [mar(144+f, m, -8) for f, m in ((18, 'D5'), (21, 'F5'), (24, 'G5'), (27, 'A#5'), (30, 'C6'), (33, 'D6'), (36, 'F6'))]
    groove(192, 4, 0, (0,), ()); bass(192, ((0, 'F2', 4),), 0); whoosh(203, .4, -7, 3, 0, tail=.05); run(195, 1.5, ('F5', 'A5', 'C6', 'D#6', 'F6'), -10, harp)
    # ------------------------------------------------ 204 sun: tiles
    put('click', (K('ui/switch7', cut=.08), 204, -2, 0, -8)); put('click', (K('ui/switch5', cut=.06), 206, -6, 0, -8)); kick(204, -2); bass(204, ((0, 'D#2', 4), (4, 'D#2', 2), (6, 'G2', 2), (8, 'A#2', 3), (12, 'F2', 4)), 0); [kick(f, -1) for f in (216, 228, 240)]; [snare(f, -3) for f in (216, 240)]; [hat(204+3*i, -13+.3*i) for i in range(16)]
    ev = [(204+5+34.*(math.hypot(i-9, (j-8)*1.05)/12.6)**.85+2.2*r.random(), (i-9)/9., 55.) for i in range(18) for j in range(16)]; riffle(ev, -8, 9., 55., 'cards', -13); riffle(ev[::5], -10, 6., 55., 'rattle', -13, CH)
    for i in range(12): f = 209+3.2*i; play('vla.trem' if i < 5 else 'vln.trem', midi('A#3')+(0, 4, 5, 9, 12, 14, 16, 17, 19, 21, 24, 26)[i], f, 45-3.2*i, -17+.35*i, .6, -8, att=.1)
    [brass(a, d, m, -9+i) for i, (a, d, m) in enumerate(((228, 6, 'D#4'), (234, 6, 'F4'), (240, 6, 'G4'), (246, 6, 'A4')))]; cymb(251.5, -6, 1.2); fill(246, 4, -9, 2, 1.5)
    hitall(252, 'A#1', 'D5', 1, True); boom(252, 0); crash(252, 0); chord(252, 36, ('A#1', 'A#2', 'F3', 'D4', 'F4', 'A#4', 'D5'), -11, .05, .5); brass(252, 18, 'A#4', -7); brass(270, 12, 'C5', -9); groove(252, 12, 0, FOUR, (4,), off=0); bass(252, ((0, 'A#1', 4), (4, 'A#1', 2), (6, 'D2', 2), (8, 'F2', 2), (10, 'A2', 2)), 1); arp(252, ('A#4', 'D5', 'F5', 'D5'), 12, -11, 'vln.spic'); swoosh(286, 3, .5, -8, 0, .4)
    # ------------------------------------------------ 288 alight: lamp by lamp, the strings climb
    [kick(f, -1) for f in (288, 300, 312, 324, 336)]; [snare(f, -3) for f in (300, 324)]; [hat(288+3*i, -12+.15*i, i % 4 == 2) for i in range(17)]; bass(288, ((0, 'G1', 3), (3, 'G1', 1.5), (6, 'A#1', 2), (8, 'C2', 3), (11, 'C2', 1.5), (14, 'D2', 2), (16, 'D#2', 3), (18, 'F2', 2)), 1)
    SC = ('A#3', 'D4', 'F4', 'G4', 'A#4', 'D5', 'F5', 'G5', 'A#5')
    for i in range(9): f = 294+3.1*i; khat(f, -7, -2+i, .6*(-1)**i); play('vln.spic' if i > 3 else 'vla.spic', SC[i], f, 2, -5+.3*i, .85, -8); marh(f, SC[i], -9+.3*i); whoosh(f+1, .12, -15, 8+i % 3, .7*(-1)**i, tail=.2)
    for i in range(6): put('click', (K('ui/switch%d' % (2+i), semis=2, cut=.06), 297+3.2*i, -8, -.3+.12*i, -10))
    stabs(288, GM, (3, 6, 10), -9); pad(312, 34, (('vc.trem', 'F3'), ('vla.trem', 'C4'), ('vln.trem', 'D#4'), ('vln.trem', 'A4')), -14, 1.0, .1); put('rattle', (K('doorOpen_2', semis=9, cut=.5, fade=.2, hp=500), 322, -13, 0, -9)); roll(324, 347, -22, -8, 1.5); cymb(347.4, -4, 1.1); whoosh(347.4, .6, -7, 2, 0, tail=.05)
    # ------------------------------------------------ 348 re: thump. thump. thump
    hitall(348, 'A#1', 'F5', 1, True); boom(348, 0); crash(348, 1); people(349, 12, 60, -22); brass(348, 11, 'D5', -7); bass(348, ((0, 'A#1', 3), (2, 'A#1', 1.5)), 1); hat(354, -10, True)
    put('air', (S('perc_swoosh', semis=-5, back=True), 366, -4, -.3, -10), (S('perc_swoosh', semis=0, back=True), 369, -5, .3, -10)); boom(360, 3); [wood(361+.5*i, -10, 5-i % 5, rnd(.8)) for i in range(12)]; [play('vln.spic', m, 362+1.2*i, 1.1, -11, .7, -10) for i, m in enumerate(('A#5', 'A5', 'F5', 'D5', 'C5', 'A#4', 'F4'))]
    boom(372, 3); hitall(372, 'D#2', 'G4', 0); groove(372, 8, .5, (0, 4), (4,), off=0); bass(372, ((0, 'D#2', 3), (3, 'D#2', 1.5), (4, 'G2', 2), (6, 'F2', 2)), 1); stabs(372, EB, (3, 6), -8); [slap(371.6+.5*i, -5, -4+i, rnd(.6)) for i in range(3)]; [cup(i, 374+.7*i, -9) for i in range(7)]; riffle([(373+4*r.random(), rnd(.9), 55.) for _ in range(80)], -9, 3., 55., 'cards', -13)
    boom(395, 0); put('air', (S('perc_swoosh', semis=-2, back=True), 401, -5, .3, -10)); fill(399, 6, -13, 1.6, 1.5); whoosh(407.3, .3, -9, 5, 0, tail=.03)
    boom(408, 4); hitall(408, 'F1', 'A4', 1); crash(408, 0); groove(408, 8, 1, (0, 4), (4,), off=0); bass(408, ((0, 'F1', 3), (3, 'F2', 1.5), (4, 'A1', 2), (6, 'C2', 2)), 1); stabs(408, F7, (3, 6), -7); riffle([(406+1.55*k+2*abs(c)/13.+.4*r.random(), c/13., 50.) for k in range(11) for c in range(-13, 14)], -6, 6., 50., 'cards', -13); [wood(406+1.55*k, -9+.3*k, -6+k, 0) for k in range(11)]; [brass(a, 6, m, -9) for a, m in ((420, 'C5'), (426, 'D#5'))]
    # ------------------------------------------------ 432 all: the full band runs down the aisle
    for a, st, bs in ((432, BB, ((0, 'A#1', 3), (3, 'A#1', 1.5), (6, 'D2', 2), (8, 'G1', 3), (11, 'G2', 1.5), (14, 'F2', 2))), (480, EB, ((0, 'D#2', 3), (3, 'D#2', 1.5), (6, 'G2', 2), (8, 'F2', 4)))): groove(a, 16 if a < 480 else 12, 1.5, FOUR, (4, 12), off=0); bass(a, bs, 1); stabs(a, st, (3, 6, 10, 14) if a < 480 else (3, 6, 10), -7); arp(a, (st[3], st[1], st[2], st[1]), 16 if a < 480 else 12, -10, 'vln.spic')
    hitall(432, 'A#1', 'D5', 1, True); crash(432, 2); [by(f, -9, i-2, .7*(-1)**i) for i, f in enumerate((441, 445, 449, 453, 457))]; [brass(a, d, m, -8) for a, d, m in ((432, 12, 'D5'), (444, 6, 'C5'), (450, 6, 'D5'), (456, 18, 'F5'), (480, 12, 'G5'), (492, 6, 'F5'), (498, 6, 'D#5'), (504, 9, 'F5'))]; [wood(432+h, -4, -3+2*i, 0) for i, h in enumerate((12, 18, 24))]; [khat(f, -9, 2+i, .5*(-1)**i) for i, f in enumerate((445, 452, 459, 466))]
    chord(432, 78, ('A#1', 'A#2', 'F3', 'D4', 'F4', 'A#4', 'D5'), -14, .1, .3)
    # one chair is late
    stop(510, 511.4, [(0, 0), (510.4, 0), (513, -18), (520, -55)]); put('rattle', (K('cardSlide2', semis=-12, cut=.8, fade=.2, lp=5000), 505, -4, .5, -8), (K('creak1', semis=2, cut=.3, fade=.1, hp=300), 510, -13, .3, -8)); clack(516, 3, 0, .05); steel(516, -7, 4, 0, .2)
    H = 528; whoosh(526, .3, -13, 8, 0, tail=.02); boom(H, 2); slap(H, 4, 2); hitall(H, 'A#1', 'A#5', 2, True); crash(H, 3); brass(H, 12, 'A#5', -6); timp(H, 'D', -4); people(H, 60, 420, -17, lambda x: x**1.5)
    # ------------------------------------------------ 540 the sun becomes a dot; the mark
    swoosh(546, 0, .3, -8, 0, .8); chord(546, 60, ('G1', 'G2', 'D3', 'A#3', 'D4', 'F4', 'A#4'), -13, .4, .6); marh(557, 'F6', -3); put('click', (K('chipLay2', semis=5, cut=.06), 557, -3, .1, -8)); [khat(544+5*i, -11, -2-i, .4*(-1)**i) for i in range(4)]; kick(564, -8); [harp(555+3.1*i, m, -8, -.4+.1*i) for i, m in enumerate(('A#4', 'D5', 'F5', 'A5', 'A#5', 'D6', 'F6', 'A6'))]
    [play('glock', m, f, 6, -9+i, .9, -5, 'tone', .4) for i, (f, m) in enumerate(((573, 'F6'), (576, 'A#6')))]; [chime(f, 'D5', -5, p, 1.3) for f, p in ((573, -.1),)]; keys(580, ('A#1', 'F2', 'D3', 'A3', 'C4', 'F4'), 40, -7, .6, -6); bass(580, ((0, 'A#1', 10),), -1); chord(600, 72, ('D#2', 'A#2', 'G3', 'D4', 'F4', 'G4', 'A#4'), -14, .6, .8); [harp(f, m, -10, p) for f, m, p in ((600, 'F5', -.3), (634, 'G5', -.2), (640, 'A#5', .1), (646, 'C6', .3), (658, 'F5', -.1))]; keys(628, ('D#2', 'A#2', 'G3', 'D4', 'F4'), 40, -9, .5, -6); [snap(f, -11, i) for i, f in enumerate((624, 648))]
    # ------------------------------------------------ 616 a question; a button, pressed once: sent
    harp(616, 'F5', -8, -.1); marh(616, 'C6', -11); pop(640, 9, -6, .1); put('click', (K('ui/click3', cut=.05), 660, -1, .05, -9), (K('ui/switch4', semis=3, cut=.05), 660, -5, .05, -10)); [play('glock', m, f, 5, -7+i, .85, -6, 'tone', .4, pan=.1) for i, (f, m) in enumerate(((662, 'F6'), (665, 'A#6')))]; [marh(f, m, -9) for f, m in ((662, 'F5'), (665, 'A#5'))]; chord(668, 50, ('A#1', 'A#2', 'F3', 'D4', 'F4', 'A4', 'C5'), -15, .5, .8); keys(672, ('A#1', 'F2', 'D3', 'A3', 'C4'), 36, -10, .5, -6); harp(690, 'D5', -12, -.2); harp(702, 'F5', -12, .2)
    # ------------------------------------------------ 720 the wall lets go, and it is morning again
    whoosh(722, .3, -8, 2, 0, tail=.1); ev = [(722+1.35*math.hypot(i-9, (j-9)*.9)+r.random(), (i-9)/6., 45.) for i in range(3, 15) for j in range(16)]; riffle(ev, -6, 6., 45., 'cards', -11); [by(f, -7, -3+2*i, .8*(-1)**i) for i, f in enumerate((727, 730, 733, 736))]; swoosh(732, 2, .3, -7, 0, .8); chord(732, 34, ('A#1', 'A#2', 'F3', 'D4', 'F4', 'A4'), -16, .4, .9); [harp(f, m, -10, p) for f, m, p in ((744, 'D5', -.2), (750, 'F5', .1), (756, 'C5', .3), (762, 'A4', 0))]
RIDE = ((0, -1), (23, -1), (24, 0), (71, 0), (72, 1), (143, 1), (144, 1.5), (203, 1), (204, 0), (251, 1.5), (252, 2), (287, 1.5), (288, 1), (347, 2), (348, 2), (431, 2), (432, 2.5), (509, 2.5), (512, -1), (527, -1), (528, 3), (540, 1.5), (560, -1), (658, -1), (661, 0), (714, -2), (724, 1.5), (738, 0), (752, -2), (768, -1))          # frame, dB
if __name__ == '__main__': write(film, 768, RIDE, loud=-13.7)                      # 48 frames longer than the rendered film: question.py
