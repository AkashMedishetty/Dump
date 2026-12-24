"""The sound of "Six tastes, one year.": 120 bpm, 3 frames to a sixteenth, G major. Marimba, harp and plucked strings, tabla and frame drum, no drum kit until the stir. Every taste has its own voice: chimes, a falling drop, grains of salt, a slow low phrase, a snap, a plucked string.
python ten/ugadi/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
G7, EM, CM, D7, AM = ('B3', 'D4', 'F#4', 'A4'), ('B3', 'E4', 'G4', 'D5'), ('C4', 'E4', 'G4', 'B4'), ('C4', 'F#4', 'A4', 'D5'), ('A3', 'C4', 'E4', 'G4')
def drop(f, st=0, g=-6., pan=0.):
    """Something small falls into liquid: a hollow tock that slides up, and a bright skin over it."""
    [put('click', (V('Woodblock/wood_click_mp', semis=st-9+4*i, cut=.05, fade=.03), f+.55*i, g-1.5*i, pan, -7)) for i in range(3)]; put('click', (K('chipLay2', semis=st+7, cut=.05), f+1.2, g-5, pan, -7))
def plop(f, st=0, g=-3., pan=0.): put('drum', (V('Cajon/Cajon_hit3_mp_rr1', semis=st-5, cut=.16), f, g, pan, -9)); drop(f+.5, st-5, g-2, pan); put('rattle', (K('cloth2', semis=9, cut=.22, fade=.15, hp=1200), f+.6, g-8, pan, -9))
def hand(a, g=0., n=16):
    """A bar of hand drums and pizzicato underneath it."""
    [mput('tabla', T(b, cut=.30, fade=.12), a+Q_*o+hum(.06), -5+g+x, -.2 if b[:3] == 'ghe' else .2, -10) for o, b, x in band.TAB if o < n]; [mput('hat', pick(SHAKE)(), a+Q_*i+rnd(.1), -14+g+(3 if i % 4 == 2 else 0), .3, -16) for i in range(n)]; [put('drum', (V('Claps/Clap_rr%d' % (1+i % 6), semis=2, cut=.09, fade=.05), a+Q_*i, -9+g, .1, -8)) for i in (4, 12) if i < n]; [kick(a+Q_*i, -5+g) for i in (0, 6, 10) if i < n]
Q_ = 3.
def taste(a, bs, ch, g=0.): hand(a, g); bass(a, bs, g); stabs(a, ch, (3, 6, 10), -10+g)
def film():
    band.tempo(3.); r = R.r
    # ------------------------------------------------ 0 sweet: the pieces hang in the air, honey, and then they fall
    [harp(f, m, -6-i*.4, -.4+.1*i) for i, (f, m) in enumerate(((0, 'G5'), (3, 'B5'), (6, 'D6'), (9, 'G6'), (12, 'B6')))]; chord(0, 24, ('G2', 'D3', 'B3', 'D4', 'G4'), -16, .1, .4); riffle([(u*14, rnd(.8), 50.) for u in r.random(26)], -17, 4., 50., 'cards', -10)
    hand(12, -2, 12); bass(12, ((0, 'G1', 3), (3, 'D2', 2), (6, 'E2', 2), (9, 'D2', 2))); [marh(12+6*i, m, -4) for i, m in enumerate(('D5', 'G5', 'B5', 'A5'))]; whoosh(33, .3, -11, 1, 0, tail=.2)
    for i, (f, g) in enumerate(((36.5, -5), (37.7, -7), (38.8, -4), (40.2, -5), (41.6, -7), (43., -4), (45., -6))): plop(f, (0, 3, -2, 5, 1, -4, 4)[i], g, .5*(-1)**i)
    whoosh(47, .35, -9, 4, 0, tail=.1)
    # ------------------------------------------------ 48 sour: pressed, a drop, a crown
    taste(48, ((0, 'E2', 4), (3, 'E2', 2), (6, 'G2', 3), (10, 'B2', 2), (12, 'D2', 3)), EM); put('rattle', (K('cloth4', semis=-5, cut=.5, fade=.25), 48, -5, -.2, -10), (K('creak1', semis=3, cut=.35, fade=.2), 49, -11, .2, -10)); mar(48, 'B4', -4); mar(54, 'Bb4', -5); drop(60, 4, -6); [mar(60+1.5*i, m, -8-i*.4) for i, m in enumerate(('B5', 'A#5', 'A5', 'G5', 'F#5', 'E5', 'D5'))]
    plop(72, -3, 2); timp(72, 'G', -6); [chime(72.3+1.2*i, m, -8, .3*(-1)**i, .9) for i, m in enumerate(('E5', 'G5', 'B5'))]; [drop(75+f, 3+2*i, -10-i*.5, .6*(-1)**i) for i, f in enumerate((0, 3.2, 5., 8.5, 11, 14))]; run(84, 3, ('E5', 'G5', 'F#5', 'D5'), -6)
    # ------------------------------------------------ 96 salt: it rains on glass
    taste(96, ((0, 'C2', 4), (3, 'C2', 2), (6, 'E2', 3), (10, 'G2', 2), (12, 'A2', 3)), CM); ev = np.sort(np.r_[98+34*r.random(70)**1.1, 106+rnd(1)+np.abs(r.normal(0, 3, 22))])
    for i, f in enumerate(ev): put('click', (K('chipLay%d' % (1+i % 3), semis=9+float(r.uniform(-3, 5)), cut=.05, hp=1800), f, -13+float(r.normal(0, 2)), rnd(.8), -9)); i % 6 == 0 and play('glock', ('G6', 'B6', 'E6', 'D7', 'C7')[i//6 % 5], f, 2, -15, .7, -5, 'tone', .3, pan=rnd(.6))
    [marh(f, m, -5) for f, m in ((108, 'E5'), (114, 'G5'), (120, 'B5'), (126, 'G5'))]; put('rattle', (V('Shaker, Large/'+LS, cut=.6, fade=.3) if LS else K('chipsHandle3', cut=.4), 132, -9, 0, -10)); riffle([(132+11*u, rnd(.8), 60.) for u in r.random(70)], -14, 3., 60., 'cards', -11)
    # ------------------------------------------------ 144 bitter: everything slows down
    chord(144, 47, ('A1', 'A2', 'E3', 'C4', 'E4', 'G4', 'B4'), -11, .4, .5); [mput('tabla', T(b, cut=.4, fade=.2), 144+f, -8, p, -7) for f, b, p in ((0, 'ghe4', -.2), (12, 'na', .2), (24, 'ghe2', -.2), (36, 'na', .2))]; bass(144, ((0, 'A1', 7), (8, 'E2', 5)), -2); [play('vc.sus', m, 144+f, d, -11, .6, -6, rel=.3, att=.12) for f, m, d in ((0, 'E4', 11), (12, 'D4', 11), (24, 'C4', 22))]
    [harp(146+4.1*i+rnd(.6), m, -10, .6*(-1)**i) for i, m in enumerate(('B5', 'G5', 'E5', 'C6', 'A5', 'E5', 'G5', 'D5', 'C5'))]; [drop(149+5.3*i, 6-i % 4, -17, .6*(-1)**i) for i in range(7)]; slap(173, -5, -5); put('chair', (K('bookPlace1', semis=-8, cut=.2), 173, -4, 0, -10)); whoosh(191, .5, -8, 3, 0, tail=.1)
    # ------------------------------------------------ 192 heat: it bends, and breaks
    [play('vla.trem', m, 192, 7.6, -13, .5, -9, rel=.03, att=.1) for m in ('F#4', 'C5')]; put('rattle', (K('creak2', semis=6, cut=.30, fade=.05), 193, -5, 0, -12)); stop(199, 199.9, [(0, 0), (199.2, 0), (202, -26), (208, -60)])
    put('chair', (V('Slapstick/slapstick_rr2', semis=3, cut=.12), 200, 2, 0, -9), (K('chop', semis=3, cut=.12), 200, 1, 0, -10), (V('Claves/Claves1_Hit_v3_rr1_Sum', cut=.1), 200, -6, 0, -10)) if False else put('chair', (V('Slapstick/slapstick_rr2', semis=3, cut=.12), 200, 2, 0, -9), (K('chop', semis=4, cut=.12), 200, 1, 0, -10)); kick(200, 0); crash(200, -7); riffle([(200.6+16*u**1.6, rnd(.9), 60.) for u in r.random(46)], -11, 3., 60., 'cards', -10)
    hand(204, 1.5, 12); bass(204, ((0, 'D2', 3), (3, 'D2', 2), (6, 'F#2', 2), (9, 'A2', 3)), 1); stabs(204, D7, (2, 5, 8), -8); arp(204, ('D5', 'F#5', 'A5', 'C6'), 12, -8, 'vln.spic'); [mar(204+1.5*i, ('D5', 'D#5')[i % 2], -9+.12*i) for i in range(22)]; whoosh(239, .35, -9, 5, 0, tail=.1)
    # ------------------------------------------------ 240 tang: a blade, and a string that will not stop
    taste(240, ((0, 'G1', 4), (3, 'G1', 2), (6, 'B1', 3), (10, 'D2', 3), (12, 'C2', 3)), G7, 1.); put('air', (K('knifeSlice', semis=2), 251.4, 1, 0, -10), (K('drawKnife2', semis=4, cut=.4, fade=.2), 246, -8, -.3, -9)); slap(252, -4, 4); [(play('vc.pizz', m, 252+d, 8, g, 1., -6), play('vla.pizz' if False else 'vc.pizz', midi(m)+12, 252+d, 6, g-4, .9, -6)) for m, d, g in (('G2', 0, 1), ('D3', .3, -1), ('G3', .6, -2))]
    [put('cards', (K('cardPlace%d' % (1+i % 4), semis=2+i, cut=.07), 254+1.4*i, -4, -.6+.2*i, -10)) for i in range(7)]; run(254, 1.4, ('G4', 'B4', 'D5', 'F#5', 'G5', 'B5', 'D6'), -5, marh); [harp(264+3*i, m, -7) for i, m in enumerate(('B5', 'A5', 'G5', 'D5', 'B5', 'D6', 'G6'))]; [plop(276+2.4*i, 3-i, -8, .5*(-1)**i) for i in range(4)]; fill(282, 4, -12, 2.2, 1.5)
    # ------------------------------------------------ 288 stir: everybody, once round
    hitall(288, 'C2', 'G5', -1); [groove(a, 16, -1., (0, 6, 10), (4, 12)) for a in (288,)]; groove(336, 5, -2); bass(288, ((0, 'C2', 4), (3, 'C2', 2), (6, 'E2', 3), (10, 'G2', 3), (12, 'D2', 4), (16, 'E2', 3), (19, 'D2', 2))); stabs(288, CM, (3, 6, 10), -8); stabs(324, D7, (2, 4), -9); chord(288, 60, ('C2', 'C3', 'G3', 'E4', 'G4', 'B4', 'D5'), -13, .2, .4)
    SC = ('G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5', 'D6', 'E6'); [mar(288+1.5*i, SC[int(4.5-4.4*math.cos(i*.42))], -7) for i in range(38)]; [put('chair', (K('metalPot%d' % (1+i % 3), semis=2+i, cut=.5, fade=.3), f, -9, .5*(-1)**i, -7)) for i, f in enumerate((290, 303, 316, 329))]; swoosh(318, 2, 1.2, -8, .4, .5); by(300, -10, -2, -.5); by(326, -9, 1, .5); [riff_ for riff_ in ()]; whoosh(349, .6, -7, -2, 0, tail=.5)
    # ------------------------------------------------ 352 the surface comes to rest: the mark. The wish
    timp(352, 'G', -5); chord(352, 126, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -12, .7, 1.2); [harp(354+2.2*i, m, -6-.2*i, -.5+.1*i) for i, m in enumerate(('B6', 'G6', 'D6', 'B5', 'A5', 'G5', 'D5', 'B4', 'G4'))]; [dot(f, k, -1) for f, k in ((374, 'D'), (377, 'A'), (380, 'F'))]; [marh(f, m, -7) for f, m in ((378, 'D5'), (384, 'G5'), (387, 'B5'))]; put('rattle', (K('cloth1', semis=4, cut=.6, fade=.3, hp=700), 368, -13, .2, -10))
    [harp(f, m, -10, p) for f, m, p in ((396, 'B5', -.3), (402, 'D6', 0), (408, 'G5', .3), (420, 'A5', -.2), (426, 'B5', .2))]; bass(384, ((0, 'G1', 8),), -4); bass(420, ((0, 'D2', 5),), -6); [mput('tabla', T(b, cut=.4, fade=.2), f, -15, .2, -8) for f, b in ((384, 'ghe4'), (396, 'na'), (408, 'ghe2'), (420, 'na'))]
    # 436 the question, 452 the button, 480 it is pressed
    marh(436, 'D5', -7); harp(438, 'G5', -10); pop(452, 5, -6); [(put('click', (K('ui/click3', cut=.05), f, -2+g, 0, -12))) for f, g in ((480, 0),)]; mar(481, 'B5', -5); marh(484, 'D6', -5)
    # 494 and round again: the block falls, strikes the rim and breaks
    whoosh(514, .8, -7, -1, -.2, tail=.05); [play('vln.trem', m, 496, 19, -20, .4, -6, rel=.05, att=.5) for m in ('D5', 'A5')]; H = 516; put('chair', (V('Gong 2/'+GG, semis=12, cut=2.2, fade=1.5) if GG else K('metalPot1', cut=1.), H, -6, -.2, -5), (K('metalPot2', semis=-2, cut=.9, fade=.5), H, 1, -.2, -7), (K('bookPlace1', semis=-2), H, 0, 0, -9)); chime(H, 'G5', -4, -.2, 2.2); chime(H+.2, 'D5', -6, .2, 2.); kick(H, -2); clack(H, -4, 5); riffle([(H+.5+11*u**1.5, rnd(.9), 60.) for u in r.random(60)], -11, 3., 60., 'cards', -10); [harp(H+3+2*i, m, -10) for i, m in enumerate(('D5', 'G5', 'B5', 'D6'))]
import glob, math
_f = lambda p: next((os.path.basename(q)[:-4] for q in sorted(glob.glob('/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/%s/*.wav' % p))), None); GG, LS = _f('Gong 2'), _f('Shaker, Large')
RIDE = ((0, 0), (12, 0), (143, 1), (146, -2), (190, -2), (200, 2), (287, 1.5), (288, 2.5), (345, 1.5), (356, -1), (436, -2), (492, -2), (512, -1), (516, 1), (528, 0))
if __name__ == '__main__': from ten.ugadi.edit import END; write(film, END, RIDE)
