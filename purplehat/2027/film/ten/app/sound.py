"""The sound of "There's an app in applause.": 160 bpm, 2.25 frames to a sixteenth, C major. Hand claps in every size, from one pair to a full house; xylophone, plucked bass, finger snaps, glass.
python ten/app/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
SCALE = ('C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7', 'D7')
def clap1(f, g=0., k=0, room=-6): put('drum', (V('Claps/SoloClap_vl%d' % (1+k % 4)), f, g, 0, room), (V('Claps/Clap_rr%d' % (1+k % 6), semis=-1), f, g-5, .1, room))
def glassy(f, m, g=-6., pan=0.): play('glock', m, f, 5, g, .9, -7, 'tone', .4, pan=pan); chime(f, m, g-6, pan, .8)
def thud(f, g=0., st=0, pan=0.): put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=st, cut=.2), f, g-3, pan, -12), (K('bookPlace%d' % (1+int(f) % 3), semis=st-2, cut=.25), f, g-4, pan, -12))
def way(t): c = lambda a, b: min(1., max(0., (t-a)/(b-a))); s = lambda u: u*u*(3-2*u); return 46.-6.*(1-(1-c(0, 5))**5)-68.*(.62*c(6, 58)+.38*s(c(5, 58)))
def film():
    band.tempo(2.25); Q = 2.25; r = R.r; C9 = ('B3', 'E4', 'G4', 'D5'); F9 = ('A3', 'C4', 'E4', 'G4'); G7 = ('B3', 'D4', 'F4', 'A4'); AM = ('C4', 'E4', 'G4', 'B4')
    # ------------------------------------------------ 0 a line of tiles in the morning
    [mar(f, m, g) for f, m, g in ((0, 'C5', -8), (4.5, 'E5', -11), (9, 'G5', -8), (13.5, 'E5', -11))]; bass(0, ((0, 'C2', 3), (4, 'G1', 3)), -4); snap(9, -9)
    for i in range(24): put('cards', (K('chipLay%d' % (1+i % 3), semis=-4+.3*i, cut=.05), 19-1.5-(23-i)*.62, -17+.6*i, .5*(i % 2)-.25, -12))
    clap1(18, 3, 3); kick(18, 0); bass(18, ((0, 'C2', 5),), 0); crash(18, -6)
    for i in range(22): put('cards', (K('cardPlace%d' % (1+i % 4), semis=2+rnd(3), cut=.08), 24.5+i*.85, -7-.15*i, rnd(.7), -11)); i % 3 == 0 and mar(24.5+i*.85, SCALE[7-i//3], -9)
    for i in range(34): put('cards', (K('chipLay%d' % (1+i % 3), semis=1-.2*i, cut=.05), 34+i*.62, -13-.2*i, .4, -9))
    [(pop(27+1.2*i-4+4, 5+3*i, -3, -.4+.4*i), glassy(27+1.2*i, ('E6', 'G6', 'C7')[i], -7, -.4+.4*i)) for i in range(3)]; snap(36, -4); snap(54, -4, 1); bass(36, ((0, 'F1', 3), (3, 'A1', 2), (6, 'C2', 2), (8, 'G1', 3), (11, 'B1', 2), (14, 'D2', 2)), -1); hat(40.5, -12); hat(49.5, -12); hat(58.5, -11)
    glassy(47, 'G6', -2); glassy(47.6, 'C7', -5, .2); kick(47, -4); whoosh(58, .3, -11, 5, -.2, tail=.2); fill(63, 4, -12, 2.4); swoosh(71, 4, .4, -7, 0, .15); whoosh(71.5, .35, -5, 3, 0, tail=.12)
    # ------------------------------------------------ 72 apply: a field for every line
    thud(75, 3); put('click', (K('ui/switch4', semis=-4, cut=.08), 75, -2, 0, -10)); groove(72, back=snap, tab=False, ghosts=False); groove(108, tab=False); bass(72, ((0, 'C2', 4), (3, 'C2', 2), (6, 'E2', 2), (8, 'G2', 3), (11, 'A2', 2), (14, 'G2', 2))); bass(108, ((0, 'A1', 4), (3, 'A1', 2), (6, 'C2', 2), (8, 'F1', 3), (11, 'A1', 2), (14, 'G1', 2))); stabs(108, F9, (3, 6, 10), -10)
    put('rattle', (K('cardSlide3', semis=-9, cut=1.6, fade=.5), 78, -14, -.2, -12), (K('cardSlide5', semis=-10, cut=1.6, fade=.5), 104, -14, -.2, -12))
    vals = ('Zoya', 'Hyderabad', '12.03.27', 'Veg', 'B 14', 'Seven', 'Kiran', 'Pune')
    for i, v in enumerate(vals):
        h = next((t for t in np.arange(-5, 90, .25) if way(t) < 30-10.4*i-1.5), 99.)
        if h > 62: continue
        for k in range(len(v)): pop(72+h+.75*k, -2+k+i, -9, .1+.05*k); k % 3 == 0 and mar(72+h+.75*k, SCALE[(i+k//3) % 9], -8)
        put('click', (K('metalClick', semis=6+i*.5, cut=.07), 72+h+4, -8, .5, -10), (K('ui/switch%d' % (5+i), cut=.05), 72+h+4, -5, .5, -10))
    [key(f, -4) for f in (94, 100)]; whoosh(143, .3, -9, 5, .2, tail=.1); fill(139.5, 2, -10, 2.2)
    # ------------------------------------------------ 144 approve: shoved over, tick; then all of them
    groove(144, tab=True); groove(180, 8, 0, (0, 3, 6), (4,), tab=False); bass(144, ((0, 'F1', 4), (3, 'F1', 2), (6, 'A1', 2), (8, 'C2', 3), (11, 'D2', 2), (14, 'E2', 2)), 1); bass(180, ((0, 'G1', 3), (3, 'B1', 2), (5, 'D2', 2), (7, 'F2', 1)), 1); stabs(144, F9, (3, 6, 10, 14), -8)
    put('rattle', (K('cardSlide6', semis=-5, cut=.34, fade=.06), 153, -2, 0, -10)); whoosh(160, .28, -9, 6, .3, tail=.08); thud(161, 1, 3, .4); clack(161, -5, 4); glassy(162, 'E6', -3); glassy(164.2, 'G6', -2, .15)
    C_ = sorted((25+np.hypot(i*52., j*23.)/11.) for i in range(-2, 3) for j in range(-7, 8) if i or j)
    for i, c in enumerate(C_): c+8 < 56 and (put('click', (K('ui/switch%d' % (1+i % 20), semis=-3+.2*i, cut=.05), 144+c+7+rnd(.2), -10, rnd(.8), -9)), i % 4 == 0 and mar(144+c+7, SCALE[min(i//5, 11)], -8))
    whoosh(197, .4, -7, 3, 0, tail=.12)
    # ------------------------------------------------ 198 appear: a page stands up
    groove(198, tab=False); groove(234, tab=True); bass(198, ((0, 'C2', 4), (3, 'C2', 2), (6, 'G1', 2), (8, 'A1', 3), (11, 'C2', 2), (14, 'E2', 2)), 1); bass(234, ((0, 'F1', 4), (3, 'A1', 2), (6, 'C2', 2), (8, 'G1', 3), (11, 'B1', 2), (14, 'D2', 2)), 1); stabs(198, C9, (3, 6, 10, 14), -9); stabs(234, G7, (3, 6, 10), -9)
    [(whoosh(f-2, .22, -13, 4-i, p, tail=.06), thud(f, -1-.5*(i > 2), -5+2*i, p)) for i, (f, p) in enumerate(((205, 0), (210.5, -.3), (213, .1), (216, .3), (222, -.1), (229.5, -.4), (232, -.4)))]
    for k in range(18): pop(214+.8*k+(2 if k > 7 else 0), k*.6, -8, -.5+.06*k); mar(214+.8*k, SCALE[k*2//3], -9)
    [marh(f, m, -5) for f, m in ((243, 'E6'), (247.5, 'G6'), (252, 'C7'))]; swoosh(269, 2, .4, -9, 0, .1); whoosh(269.5, .4, -7, 4, 0, tail=.1)
    # ------------------------------------------------ 270 appetite: silence, and a bite
    put('click', (K('metalPot1', semis=9, cut=.5, fade=.3), 271, -13, .2, -8), (K('metalClick', semis=3, cut=.1), 274, -14, .4, -8)); [snap(f, -5, i) for i, f in enumerate((279,))]; bass(270, ((0, 'A1', 3), (3, 'C2', 2), (5, 'E2', 2)), -1); kick(270, -3); stop(284.6, 285.6, [(0, 0), (285, 0), (287, -22), (290, -60)])
    for b, (f, g) in enumerate(((288, 2), (297, 1))):
        put('drum', (K('chipsCollide%d' % (1+b), semis=-7, cut=.28, fade=.12), f, g+1, 0, -11), (K('chop', semis=-2, cut=.2), f, g, .1, -12), (K('diceThrow%d' % (1+b), semis=2, cut=.5, fade=.3), f+.4, g-4, .3, -9)); kick(f, -3)
        for i in range(26): u = float(r.random()); play('glock', midi(('E7', 'G7', 'A7', 'C8')[i % 4])-12*(i % 3 == 0), f+.6+16*u**1.3, 1.5, -21-6*u, .8, -8, 'tone', .2, pan=.5*u)
    groove(306, back=snare, tab=False); bass(306, ((0, 'F1', 4), (3, 'F1', 2), (6, 'A1', 2), (8, 'G1', 3), (11, 'B1', 2), (14, 'D2', 2)), 1); stabs(306, F9, (3, 6, 10, 14), -8)
    for i, t0 in enumerate((33, 39, 45)): [thud(270+t0+x, -9, 3+i, .6-.1*x) for x in (0, 2.4, 4.6, 6.6)]; slap(270+t0+12, -1, 2*i, (-.4, 0, .4)[i]); marh(270+t0+12, ('E5', 'G5', 'C6')[i], -3)
    whoosh(341.5, .45, -8, 2, 0, tail=.12)
    # ------------------------------------------------ 342 approach: ring after ring
    groove(342, tab=True); groove(378, 14, 1, (0, 3, 6, 10), (4, 12), tab=True); bass(342, ((0, 'A1', 3), (3, 'A1', 2), (6, 'C2', 2), (8, 'D2', 3), (11, 'E2', 2), (14, 'G2', 2)), 1); bass(378, ((0, 'F1', 3), (3, 'A1', 2), (6, 'C2', 2), (8, 'G1', 3), (11, 'B1', 2), (13, 'D2', 1)), 1); arp(360, ('C5', 'E5', 'G5', 'E5'), 22, -12, 'vln.spic')
    sm = lambda u: (lambda u: u*u*(3-2*u))(min(1., max(0., u))); t = np.arange(-4, 77, 1.); v = np.array([1.5+22.5*sm(x/16)-9.*sm((x-52)/18) for x in t]); s = np.cumsum(v); s = (s-s[4])*((700+640+640-480+np.pi*120-60.)/(s[-3]-s[4]))
    for i in range(1, 6): f = 342+float(np.interp(i*312.-260, s, t)); f < 398 and (glassy(f, ('E5', 'G5', 'C6', 'E6', 'G6')[i-1], -5, .4*(-1)**i), put('click', (K('ui/switch%d' % (3+i), semis=2, cut=.05), f, -6, .4*(-1)**i, -9)))
    run(344, 2.25, ('C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6'), -9); put('rattle', (K('cardSlide7', semis=-6, cut=1.4, fade=.6), 344, -14, 0, -12)); [whoosh(342+float(np.interp(d, s, t)), .35, -11, 6, p, tail=.3) for d, p in ((670, .4), (1230, -.4))]
    put('rattle', (K('doorOpen_1', semis=-4, cut=.7, fade=.3), 392, -2, -.1, -7), (K('cardSlide6', semis=-10, cut=.6, fade=.3), 393, -5, -.3, -8)); thud(407, -4, -5, -.5); [glassy(f, m, -6, 0) for f, m in ((398, 'G6'), (400.25, 'C7'))]; swoosh(412, 5, .5, -8, 0, .15); whoosh(413.5, .4, -5, 3, 0, tail=.1); fill(405, 4, -10, 2.4)
    # ------------------------------------------------ 414 happy: twelve steps, twelve bars
    kick(414, -2)
    for i in range(12): f = 418.5+4.5*i; marh(f, SCALE[i], -1+.12*i, 7); play('marimba', midi(SCALE[i])-12, f, 5, -7, .85, -8, 'tone', .4); put('click', (V('Woodblock/wood_click_mp', semis=-3+.6*i, cut=.08), f, -10, .3*(-1)**i, -10)); hat(f+2.25, -13)
    [kick(f, -5) for f in (423, 441, 459)]; [snap(f, -4, i) for i, f in enumerate((432, 450))]; bass(414, ((2, 'C2', 3), (6, 'E2', 3), (10, 'G2', 3), (14, 'A2', 2)), -1); bass(450, ((0, 'F2', 3), (4, 'G2', 3)), -1); clap1(468, -2, 1); kick(468, 0); keys(468, C9, 6, -6); bass(468, ((0, 'C2', 6),), 1); [put('click', (K('chipLay2', semis=-6, cut=.07), f, g, 0, -10)) for f, g in ((472.6, -9), (477, -12), (480.6, -16))]; [harp(477+2.25*i, m, -11) for i, m in enumerate(('G5', 'C6'))]; stop(482.5, 484, [(0, 0), (483, 0), (486, -26), (490, -60)])
    # ------------------------------------------------ 486 applause: one pair of hands. Then the house
    clap1(495, 2, 0, -9); clap1(504, 2, 1, -9); [clap1(f, 0, i, -8) for i, f in enumerate((508.5, 513, 517.5))]; [clap1(513+a, -3, i, -7) for i, a in enumerate((.5, 4.2, 9., 9.6, 13.5, 14.))]; kick(504, -3); bass(504, ((0, 'C2', 3), (4, 'C2', 3), (8, 'E2', 3), (12, 'G2', 3)), 0)
    groove(522, 16, 1, (0, 4, 8, 12), (4, 12), tab=True); groove(558, 16, 2, (0, 4, 8, 12), (4, 12), tab=True); bass(522, ((0, 'F1', 3), (3, 'A1', 2), (6, 'C2', 2), (8, 'G1', 3), (11, 'B1', 2), (14, 'D2', 2)), 1); bass(558, ((0, 'C2', 3), (3, 'E2', 2), (6, 'G2', 2), (8, 'F1', 3), (11, 'G1', 2), (14, 'B1', 2)), 1); stabs(522, F9, (3, 6, 10, 14), -8); stabs(558, C9, (3, 6, 10, 14), -7)
    people(518, 76, 2600, -11, lambda x: x**.62); people(545, 49, 1500, -10, lambda x: x**.9); [people(522+9*i, 1.6, 90, -12+.8*i) for i in range(8)]; [snare(526.5+9*i, -14, i) for i in range(7)]
    [brass(a, d, m, -8) for a, d, m in ((522, 9, 'A4'), (531, 9, 'C5'), (540, 9, 'B4'), (549, 9, 'D5'), (558, 18, 'E5'), (576, 9, 'F5'), (585, 9, 'G5'))]; crash(522, 0); crash(558, -1); arp(558, ('G5', 'E5', 'C5', 'E5'), 16, -10, 'vln.spic'); fill(585, 4, -8, 2.6)
    # ------------------------------------------------ 594 all at once: still. The mark
    hitall(594, 'C2', 'G5', 2); clap1(594, 4, 2, -5); stop(595.6, 597, [(0, 0), (596, 0), (599, -20), (606, -60)]); riffle([(597+16*u, rnd(.8), 50.) for u in r.random(90)], -12, 4., 50., 'cards', -9)
    chord(612, 146, ('C2', 'C3', 'G3', 'E4', 'G4', 'B4', 'D5'), -13, .5, .8); keys(616, ('C2', 'G2', 'E3', 'B3', 'D4'), 40, -7, .6, -7); bass(616, ((0, 'C2', 9),), -1); [glassy(f, m, g, p) for f, m, g, p in ((616, 'G6', -5, -.2), (620.5, 'C7', -5, 0), (625, 'E7', -6, .2))]; [mar(f, m, -9) for f, m in ((630, 'E5'), (634.5, 'G5'), (639, 'C6'))]
    # 648 the question, its answer, and a button: a soft note, a pop, a click and two notes that rise
    chime(648, 'G5', -6, 0, 1.8); mar(648, 'E5', -7); bass(648, ((0, 'F1', 9),), -4); pop(667, 5, -4); put('click', (K('chipLay2', semis=3, cut=.07), 667, -7, 0, -10)); [snap(f, -12, i) for i, f in enumerate((657, 675, 711, 729))]
    put('click', (K('ui/switch4', semis=2, cut=.06), 693, 0, 0, -11), (K('ui/click3', cut=.05), 693, -4, 0, -11)); glassy(695.25, 'E6', -3, -.1); glassy(699.75, 'G6', -2, .1); bass(684, ((0, 'C2', 9),), -5); [harp(f, m, -13, p) for f, m, p in ((711, 'E5', -.3), (720, 'G5', 0), (729, 'B5', .3))]; stop(751.5, 753, [(0, 0), (752, 0), (755, -18), (758, -40)])
    # ------------------------------------------------ 756 one is late
    clap1(756, 4, 3, -5); riffle([(757.5+5*u, rnd(.8), 50.) for u in r.random(50)], -12, 4., 50., 'cards', -10); whoosh(762, .3, -9, 4, 0, tail=.2)
    for i in range(23): put('cards', (K('cardPlace%d' % (1+i % 4), semis=-2+.3*i, cut=.07), 765+i*.8, -8, rnd(.6), -11))
    run(765, 1.6, SCALE[:11], -9); bass(774, ((0, 'G1', 3), (4, 'B1', 3)), -3); snap(783, -8)
RIDE = ((0, -3), (17, -3), (18, 1), (71, 0), (72, 1), (144, 1.5), (269, 1.5), (285, 0), (288, 2), (306, 1.5), (413, 2), (414, 1), (467, 1.5), (484, 0), (495, 1), (522, 1.5), (593, 3), (596, 1), (612, -2), (755, -2), (756, 2), (762, -1), (792, -3))
if __name__ == '__main__': from ten.app.edit import END; write(film, END, RIDE)
