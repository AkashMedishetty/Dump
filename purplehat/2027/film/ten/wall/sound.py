"""The sound of "Off the wall.": 96 bpm in half-time, C minor that opens into E flat major. Timpani, low brass, big drums, cello; between the hits it is nearly quiet. Stone, fire, wood and knocks are recorded objects.
python ten/wall/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
def ti(f, m, g=0., cut=.7): mput('drum', pitched(VP+'Timpani/Timpani2_Hit_v4_rr1_Sum.wav', 180.5, m, cut=cut, fade=.4), f, -4+g, -.1, -8)
def boom(f, g=0., m='C3'): kick(f, 1+g); tom(f, 'lo', 1+g); ti(f, m, g); put('drum', (S('perc_impact1', semis=-3, cut=1.1, fade=.7), f, -5+g, 0, -6), (V('Cajon/Cajon_hit1_fff_rr1', semis=-5, cut=.3), f, -4+g, 0, -9))
def stone(f, st=0, g=-6., pan=0.): put('chair', (K('bookPlace1', semis=-5+st, cut=.16), f, g, pan, -10), (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=-9+st, cut=.10), f, g-5, pan, -11), (K('chipsCollide%d' % (1+int(abs(f)*7) % 4), semis=-9+st, cut=.14, fade=.08), f+.4, g-6, pan, -12))
def grit(a, d, n, g, st=-6, shape=lambda u: u**1.6): C = [K('chipsCollide%d' % k, semis=st+s, cut=.10, fade=.06, lp=5200) for k in (1, 2, 3, 4) for s in (-3, 0, 3)]; riffle([(a+d*shape(u), rnd(.9), 50.) for u in R.r.random(n)], g, 5., 50., 'rattle', -12, C)
def half(a, n=16, g=0.):
    """Half-time: the big drum on one, the snare on three, and air between them."""
    for i in range(n):
        f = a+Q*i
        if i in (0, 7, 10): kick(f, g+(1 if i == 0 else -3))
        if i == 0: tom(f, 'lo', g-2)
        if i == 8: snare(f, g+1); tom(f, 'mid', g-6)
        if i % 2 == 0: hat(f, -15+g+(2 if i % 4 == 2 else 0))
        if i in (3, 11, 14): mput('drum', S('drum_snare_soft', cut=.10), f, -17+g, .05, -14)
Q = 3.75
def low(a, L, g=0.): [(play('cb.spic', m, a+Q*i, d, g-2, .9, -13), play('vc.spic', midi(m)+12, a+Q*i, d, g-3, .9, -12), play('cb.pizz', m, a+Q*i, d+1, g-2, .9, -14)) for i, m, d in L]
def horns(a, d, m, g=-7.): play('tbn.sus', m, a, d, g, .9, -7, 'brass', .15, .03); play('hn.sus', midi(m)+7, a, d, g-3, .85, -7, 'brass', .15, .03); play('tbn.sus', midi(m)-12, a, d, g-1, .9, -8, 'brass', .15, .03)
def film():
    band.tempo(Q); r = R.r; CM = ('C4', 'D#4', 'G4', 'A#4'); AB = ('C4', 'D#4', 'G#4', 'A#4'); FM = ('C4', 'F4', 'G#4', 'D#5'); EB = ('A#3', 'D#4', 'G4', 'D5'); BB = ('A#3', 'D4', 'F4', 'C5')
    # ------------------------------------------------ 0 evening
    pad(0, 29, (('vc.sus', 'C3'), ('vla.sus', 'G3')), -19, .8, .15); keys(2, ('C4',), 10, -13, .5, -6); keys(15, ('G4',), 9, -14, .5, -6); keys(22.5, ('D#4',), 6, -13, .5, -6)
    # 30 the projector: a switch, a hit, and the light runs round
    stop(28.6, 29.6, [(0, 0), (29, 0), (30.5, -20), (36, -40)]); clack(30, 0, -4); put('chair', (K('metalLatch', semis=-5), 30, 2, .1, -7)); boom(30, 0); play('vc.spic', 'C2', 30, 3, -4, .95, -9); horns(30, 13, 'C3', -9); whoosh(45, .55, -8, -2, -.6, tail=.5); by(40, -10, -5, .5); [play('vla.spic', m, 33.75+Q*i, 1.5, -13+.8*i, .7, -10) for i, m in enumerate(('C4', 'D#4', 'G4', 'C5', 'D#5', 'G5'))]
    [(stone(51+1.2*i, -2-.6*i, -9+.2*i, -.4+.09*i), mar(60+i*1.1, ('G4', 'D#4', 'C4', 'A#3', 'G3', 'D#3', 'C3', 'A#2', 'G2', 'C2')[i], -9)) for i in range(10)]; ti(45, 'G2', -5); ti(60, 'C3', -4); fill(67.5, 4, -10, 2.6, 1.9); whoosh(74, .4, -7, 0, .3, tail=.1)
    # ------------------------------------------------ 75 bricks: a wave, then piano keys
    boom(75, 1); horns(75, 9, 'C3', -7); half(75); low(75, ((0, 'C2', 3), (3, 'C2', 2), (6, 'D#2', 2), (8, 'G1', 3), (11, 'A#1', 2), (14, 'B1', 2)), 0)
    for i in range(34): f = 76+22*(i/34)**.85+rnd(.3); stone(f, -4+8*hash_(i), -11+3*math.sin(i/34*math.pi), -.8+1.6*i/34)
    for f, N_ in ((90, CM), (105, AB), (120, FM), (135, ('D4', 'G4', 'B4', 'F5'))): keys(f, N_, 3.5, -3.5, .95); [stone(f+.5*j, -7+2*j, -4, (-.6, 0, .6)[j]) for j in range(3)]; put('drum', (V('Cajon/Cajon_hit1_fff_rr1', cut=.2), f, -5, 0, -10)); [mar(f+1.2*j, midi(m)+12, -8) for j, m in enumerate(N_)]; f > 90 and ti(f, dict([(105, 'G#2'), (120, 'F2'), (135, 'G2')])[f], -1); by(f+5, -13, -3, .5)
    grit(136, 12, 60, -15); [stone(142+1.0*i, -3-.5*i, -10+i*.5, .5*(-1)**i) for i in range(8)]
    # ------------------------------------------------ 150 fire: slow, low, from below
    boom(150, -1); put('air', (S('ambi_dark_woosh', semis=-7, cut=3.2, fade=1.2), 150, -7, 0, -10)); [put('rattle', (K('cloth%d' % (1+i % 4), semis=-7+rnd(2), cut=.5, fade=.3), 151+6.4*i+rnd(1), -9+.35*i, .5*(-1)**i, -12)) for i in range(10)]
    C_ = [K('chop', semis=12+s, cut=.035, fade=.02, hp=1500) for s in (0, 4, 8, 13)]; riffle([(152+61*u**.7, rnd(.9), 50.) for u in r.random(150)], -12, 5., 50., 'rattle', -13, C_)
    [horns(a, d, m, g) for a, d, m, g in ((150, 27, 'C3', -11), (180, 14, 'D#3', -8), (195, 18, 'F#3', -6))]; low(150, ((0, 'C2', 4), (6, 'C2', 2), (8, 'D#2', 4), (12, 'F#2', 3), (14, 'F#2', 2)), 1); [ti(f, m, g) for f, m, g in ((165, 'G2', -4), (180, 'C3', -1), (187.5, 'G2', -3), (195, 'F#2', 0))]; half(180, 9, -1); pad(172, 41, (('vla.trem', 'C4'), ('vln.trem', 'F#4'), ('vln.trem', 'A4')), -17, 1.2, .05); roll(200, 213, -22, -8, 1.2); swoosh(213, -4, .8, -5, 0, .05)
    # 214 blown out
    stop(213.4, 214, [(0, 0), (213.6, 0), (216, -24), (222, -60)]); boom(214, 1); put('air', (S('perc_swash', semis=-6, cut=.9, fade=.6), 214, -5, 0, -7)); whoosh(217, .15, -7, -5, .4, tail=.5); harp(219, 'G4', -10); harp(222, 'C5', -9)
    # ------------------------------------------------ 225 flowers: light, on the off-beats
    bass(225, ((0, 'G#1', 4), (6, 'G#1', 2), (8, 'D#2', 4), (12, 'A#1', 3)), -1); kick(225, -4); kick(255, -3); snare(255, -6); kick(285, -3); [hat(225+7.5*i, -15) for i in range(10)]; chord(225, 32, ('G#1', 'G#2', 'D#3', 'C4', 'G4'), -15, .5, .4); chord(255, 42, ('D#2', 'A#2', 'G3', 'D4', 'A#4'), -14, .4, .5)
    grit(225, 60, 40, -20, 2, lambda u: u); [put('rattle', (K('creak1', semis=5+2*i, cut=.5, fade=.3, hp=500), 227+13*i, -16, .4*(-1)**i, -9)) for i in range(4)]
    for k, (f, N_) in enumerate(((232.5, ('C5', 'D#5', 'G5')), (247.5, ('D#5', 'G5', 'C6')), (262.5, ('F5', 'A#5', 'D6')), (277.5, ('G5', 'A#5', 'D#6')))): [(marh(f+.9*j, m, -4), harp(f+.9*j, midi(m)-12, -6, -.4+.4*j)) for j, m in enumerate(N_)]; [pop(f+.45*j+rnd(.2), 3+j % 7, -11+rnd(2), rnd(.8)) for j in range(12+4*k)]; snap(f, -8, k)
    [harp(285+1.7*i, m, -9, -.5+.12*i) for i, m in enumerate(('D#4', 'G4', 'A#4', 'D5', 'D#5', 'G5', 'A#5', 'D6'))]
    # ------------------------------------------------ 300 three knocks
    stop(298.4, 299.6, [(0, 0), (299, 0), (301, -22), (308, -60)])
    for i, f in enumerate((300, 315)): put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-3, cut=.3), f, 2+i, 0, -5), (K('bookPlace2', semis=-7, cut=.3), f, 1+i, 0, -5)); kick(f, -4+2*i); ti(f, 'C3', -6+3*i); [put('rattle', (K('chop', semis=4+j, cut=.06, hp=600), f+.7+.8*j, -9+i*2-j*.8, -.7+.35*j, -8)) for j in range(5)]; grit(f+1, 10, 14+20*i, -16+3*i, -2)
    pad(303, 26, (('vla.trem', 'C4'), ('vln.trem', 'F#4')), -21, 1., .05)
    boom(330, 4); hitall(330, 'C2', 'G4', 2, True); horns(330, 26, 'C3', -4); crash(330, 3); put('drum', (S('perc_impact2', semis=-4, cut=1.2, fade=.8), 330, -2, 0, -5)); grit(330.4, 26, 190, -7, -7); [stone(331+rnd(.5)+i*1.3, -8+hash_(i)*9, -5-.35*i, rnd(.8)) for i in range(16)]; [by(f, -8, -6+2*i, p) for i, (f, p) in enumerate(((343, -.6), (350, .7), (357, -.4), (364, .5)))]
    people(334, 60, 620, -13, lambda x: x**.8); half(345, 12, 1); low(330, ((0, 'C2', 4), (4, 'C2', 2), (6, 'C2', 2), (8, 'D#2', 3), (12, 'F2', 2), (14, 'G2', 2)), 2); chord(332, 56, ('C2', 'C3', 'G3', 'D#4', 'G4', 'C5'), -12, .1, .2); [brass(a, d, m, -8) for a, d, m in ((345, 15, 'C5'), (360, 15, 'D#5'), (375, 14, 'G5'))]; roll(375, 389, -20, -9, 1.25); cymb(389.6, -5, .9)
    # ------------------------------------------------ 390 the room that breathes, folds, tips
    boom(390, 1); half(390, 16, .5); low(390, ((0, 'G#1', 4), (3, 'G#1', 2), (6, 'C2', 2), (8, 'F1', 4), (11, 'G#1', 2), (14, 'A#1', 2)), 1); arp(390, ('C5', 'G4', 'D#5', 'G4', 'G5', 'D#5'), 20, -11, 'vln.spic'); arp(390, ('D#4', 'C4', 'G4'), 20, -10); chord(390, 72, ('G#1', 'G#2', 'D#3', 'C4', 'G4', 'A#4'), -14, .4, .2); [swoosh(f, s, .5, -9, p, .5) for f, s, p in ((400, -3, -.6), (436, 0, .7), (455, 3, -.6))]
    [put('chair', (V('Woodblock/wood_click_mp', semis=-7+i, cut=.08), 414+1.05*i, -8, -.7+.1*i, -9), (K('chipLay2', semis=-5+i, cut=.05), 414+1.05*i, -8, -.7+.1*i, -10)) for i in range(14)]; [mar(405+Q*i, m, -7) for i, m in enumerate(('G5', 'F5', 'D#5', 'C5'))]; [keys(f, N_, 3, -8) for f, N_ in ((405, AB), (420, FM), (435, FM), (450, BB))]; play('tbn.sus', 'F2', 420, 14, -9, .8, -7, 'brass'); play('tbn.sus', 'A#2', 450, 13, -9, .8, -7, 'brass'); toms(453, -7, 2.); stop(463, 464.6, [(0, 0), (463.4, 0), (466, -18), (474, -50)])
    # ------------------------------------------------ 465 daylight, E flat: it comes off
    keys(465, ('D#2', 'A#2', 'G3', 'D4'), 26, -7, .6, -6); chord(466, 50, ('D#2', 'A#2', 'G3', 'A#3', 'D4', 'G4'), -14, .9, .7); [stone(469+7.2*i, -9+i*.4, -8, .6*(-1)**i) for i in range(7)]; [harp(480+7.5*i, m, -8, -.4+.1*i) for i, m in enumerate(('A#4', 'D5', 'G5', 'F5', 'D#5', 'A#4'))]; play('vc.sus', 'G3', 480, 28, -9, .7, -6, rel=.4, att=.2); play('vc.sus', 'A#3', 510, 28, -8, .75, -6, rel=.4, att=.2); play('vc.sus', 'C4', 540, 12, -7, .8, -6, rel=.2, att=.1)
    keys(510, ('C2', 'G2', 'D#3', 'A#3'), 26, -8, .6, -6); keys(540, ('G#1', 'D#2', 'C3', 'G3'), 10, -7, .7, -7); chord(516, 38, ('C2', 'G2', 'D#3', 'G3', 'A#3', 'D#4'), -13, .8, .3); [kick(f, -9) for f in (480, 510)]; swoosh(530, -9, 1.1, -5, -.2, .8); [by(f, -11, -7+i, .6*(-1)**i) for i, f in enumerate((496, 512, 544, 552))]
    roll(549, 569, -24, -8, 1.25); [stone(551+1.15*i, -6+i*.6, -9+.35*i, rnd(.7)) for i in range(16)]; cymb(569.6, -5, 1.1); stop(568.8, 569.6, [(0, 0), (569, 0), (571, -18), (576, -44)])
    # ------------------------------------------------ 570 the mark
    boom(570, 3, 'D#3'); hitall(570, 'D#2', 'A#4', 2, True); horns(570, 24, 'D#3', -5); brass(570, 26, 'G5', -8); crash(570, 2); [stone(570+.7*i, -9+i, -3-i, rnd(.5)) for i in range(5)]; grit(571, 16, 50, -16); chord(570, 98, ('D#2', 'A#2', 'G3', 'A#3', 'D4', 'G4', 'A#4'), -12, .1, .5)
    [(pop(590+.75*i, i, -13), harp(590+1.5*i, m, -9, -.4+.1*i)) for i, m in enumerate(('A#4', 'D5', 'D#5', 'G5', 'A#5', 'D6', 'D#6'))]; [pop(602+.75*i, 4+(i % 5), -16, .3) for i in range(18)]
    keys(600, ('G#1', 'D#2', 'C3', 'G3'), 28, -8, .6, -6); keys(630, ('D#2', 'A#2', 'G3', 'D4'), 40, -9, .55, -6); [harp(f, m, -10, p) for f, m, p in ((622.5, 'G5', -.3), (630, 'A#5', 0), (637.5, 'D6', .3), (652.5, 'D5', -.2), (660, 'G5', .2))]; ti(600, 'G#2', -6); ti(630, 'D#3', -7)
    # 630 the question, the button, and it is pressed
    chime(630, 'G5', -10, -.1, 1.2); harp(630, 'D#5', -11, .1); pop(646, 4, -7); put('click', (K('ui/click3', cut=.05), 675, 0, 0, -10), (K('ui/switch4', semis=3, cut=.05), 675, -3, .05, -10)); play('glock', 'A#5', 675.5, 4, -8, .8, -6, 'tone', .4); play('glock', 'D#6', 678.5, 6, -7, .8, -6, 'tone', .5)
    chord(664, 70, ('D#2', 'A#2', 'G3', 'A#3', 'D4', 'G4'), -14, 1., .8); keys(675, ('G#1', 'D#2', 'C3', 'G3'), 24, -11, .55, -6); keys(705, ('D#2', 'A#2', 'G3', 'D4'), 26, -12, .5, -6)
    # ------------------------------------------------ 735 a switch. It is the same wall
    stop(733.6, 734.6, [(0, 0), (734, 0), (736, -26), (744, -60)]); clack(735, 1, -5); put('chair', (K('metalLatch', semis=-7), 735, 3, .1, -7)); put('click', (K('ui/switch4', semis=-6, cut=.1), 735, 2, .1, -8)); pad(744, 33, (('vc.sus', 'C3'), ('vla.sus', 'G3')), -20, .9, .5); put('click', (K('ui/click3', cut=.05), 756, -11, -.5, -9)); keys(760, ('D#4',), 8, -15, .5, -6); keys(770, ('C4',), 8, -16, .45, -6)
def hash_(i): x = math.sin(i*127.1)*43758.5453; return x-math.floor(x)
RIDE = ((0, -1), (29, -1), (30, 1), (74, 0), (75, 1.5), (149, 1.5), (152, -1), (180, 1), (213, 2), (214, 2.5), (225, 0), (298, 1), (300, 1), (329, 0), (330, 3), (389, 2), (390, 2), (463, 2), (465, -1), (545, 0), (569, 2), (570, 3), (600, 0), (734, -1), (735, 1), (750, -2), (780, -1))          # frame, dB
if __name__ == '__main__': from ten.wall.edit import END; write(film, END, RIDE)
