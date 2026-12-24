"""The sound of "Ask the room.": 110.8 bpm, 3.25 frames to a sixteenth, C major. Four hundred balls into two tubes, each one on its own frame; plucked strings, a snare roll, a silence, a big brass answer.
python ten/ask/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.ask import balls as BA
def pz(f, m, g=-6., who='vla.pizz', d=2.): play(who, m, f, d, g, .85, -10)
def pizz(a, L, g=-6.): [(play('vc.pizz', midi(m)-12, a+3.25*i, 2, g-1, .85, -12), mar(a+3.25*i, m, g-4)) for i, m in L]
def film():
    band.tempo(3.25); r = R.r; D = BA.load(); tin, side = D['tin'][:400], D['side'][:400]; CM = ('C4', 'E4', 'G4', 'D5'); F6 = ('C4', 'F4', 'A4', 'D5'); G7 = ('B3', 'F4', 'G4', 'D5')
    # ------------------------------------------------ 0 the question
    pizz(0, ((0, 'C5'), (4, 'E5'), (6, 'G5'), (8, 'A5'), (10, 'G5'), (12, 'E5'), (14, 'D5')), -4); bass(0, ((0, 'C2', 4), (4, 'G1', 3), (8, 'A1', 4), (12, 'G1', 3)), -2); [snap(f, -7, i) for i, f in enumerate((13, 39))]; [hat(f, -15) for f in (6.5, 19.5, 32.5, 45.5)]; harp(26, 'C6', -10, .2)
    # ------------------------------------------------ 52 click. A ball in a seat
    put('click', (K('metalClick', semis=-2, cut=.12), 52, -2, 0, -9), (K('ui/switch7', cut=.08), 52, -3, 0, -10)); pizz(52, ((0, 'C5'), (2, 'G4')), -8); roll(56, 66, -26, -14, 1.5)
    for i, t in enumerate(sorted(D['t0'][:400])): i % 9 == 0 and 53 < t < 160 and pop(t, 4*((i*7) % 5)-6, -17+min(i/40, 5), rnd(.8))
    pop(66.5, 9, 0); put('chair', (K('metalLatch', semis=5, cut=.2), 66.5, -5, 0, -10)); whoosh(70, .3, -5, 4, .1, tail=.4)
    # in the air: everybody
    groove(78, 8, -2, (0, 3, 6), (4,), tab=False); bass(78, ((0, 'F1', 3), (3, 'A1', 2), (6, 'C2', 2)), 0); stabs(78, F6, (3, 6), -9); arp(78, ('F5', 'A5', 'C6', 'A5'), 8, -11, 'vln.spic'); run(84.5, 1.62, ('C5', 'D5', 'F5', 'A5', 'C6', 'D6', 'F6'), -8, harp, .5)
    # ------------------------------------------------ 104 into the glass: every ball that lands rattles
    swoosh(108, -3, .4, -6, -.2, .4); kick(108.5, 1); chime(108.5, 'G5', -8, -.3, 1.2)
    H = [K('chipLay%d' % (1+k % 3), semis=s, cut=.06) for k in range(3) for s in (-5, -2, 1, 4)]+[V('Woodblock/wood_click_mp', semis=s, cut=.07) for s in (-9, -5, -2)]
    for i in np.argsort(tin): t, s = float(tin[i]), int(side[i]); n = int(((side == s) & (tin <= t)).sum()); put('cards', (H[i % len(H)], t+9.5-n*.030, -9+rnd(2.), .55*s+rnd(.1), -13)); i % 3 == 0 and put('cards', (H[(i*5) % len(H)], t+12.5-n*.030, -15, .55*s, -12))
    groove(117, 12, -3, (0, 6), (4,), tab=False, ghosts=False); groove(156, 16, -1, (0, 3, 6, 10), (4, 12), tab=True); bass(104, ((0, 'C2', 4), (4, 'C2', 2), (8, 'E2', 3), (12, 'G2', 3)), 0); bass(156, ((0, 'F1', 3), (3, 'A1', 2), (6, 'C2', 2), (8, 'G1', 3), (11, 'B1', 2), (14, 'D2', 2)), 1); stabs(104, CM, (6, 10, 14), -11); stabs(156, F6, (3, 6), -10); stabs(182, G7, (2, 6), -9)
    for i, m in enumerate(('C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C6', 'D6', 'E6', 'F6', 'G6')): play('vln.spic', m, 117+6.5*i, 2, -13+.4*i, .7, -9); mar(117+6.5*i, m, -11+.3*i)
    whoosh(200, .5, -9, 3, .2, tail=.2); hitall(204, 'G1', 'D5', -3); stop(206.5, 208, [(0, 0), (207, 0), (210, -26), (214, -60)])
    # ------------------------------------------------ 208 one is left
    pizz(208, ((0, 'C5'), (2, 'E5')), -8)
    for d, g in ((0, 2), (7, -4), (11.5, -10)): put('chair', (K('metalPot2', semis=9, cut=.3, fade=.2), BA.LAND+d, g-6, -.15, -8), (K('chipLay2', semis=-7, cut=.08), BA.LAND+d, g-2, -.15, -10)); glassy = play('glock', 'G6', BA.LAND+d, 3, g-10, .8, -7, 'tone', .4, pan=-.15)
    put('rattle', (K('cardSlide2', semis=-12, cut=.5, fade=.15), 235, -11, .2, -10), (K('cardSlide4', semis=-11, cut=.5, fade=.15), 243, -10, -.2, -10), (K('cardSlide6', semis=-13, cut=.4, fade=.15), 254, -13, .1, -10))
    for i, u in enumerate(np.linspace(0, 1, 78)): mput('drum', S('drum_snare_soft', cut=.09), 228+44*u+rnd(.12), -21+13*u**1.5+(1.5 if i % 2 else 0), .05, -10)
    timp(240, 'G', -12); timp(256, 'G', -9); stop(272.2, 273.2, [(0, 0), (272.6, 0), (275, -30), (280, -80)])
    # silence. The hall leans forward
    for i in range(34): u = float(r.random()); put('chair', (K('creak%d' % (1+i % 3), semis=-2+5*float(r.random()), cut=.35, fade=.2), 285+10*u, -25+rnd(3), rnd(.9), -8))
    put('rattle', (K('cloth1', semis=-3, cut=.6, fade=.4), 285, -17, 0, -7))
    # ------------------------------------------------ 312 the bow
    pad(314, 38, (('cb.sus', 'G1'), ('vc.sus', 'D3'), ('vla.sus', 'F3'), ('vln.sus', 'B3')), -13, 1.0, .1); [play('vc.sus', m, 316+6.5*i, 7, -9+.7*i, .6, -8) for i, m in enumerate(('G3', 'F3', 'E3', 'D3', 'C3'))]; put('chair', (K('creak1', semis=-9, cut=1.1, fade=.5), 318, -13, -.4, -8), (K('creak2', semis=-10, cut=1.1, fade=.5), 330, -13, .4, -8)); stop(349.6, 350.6, [(0, 0), (350, 0), (351, -10), (356, -30)])
    [chime(351+d, m, g, p, 2.2) for d, m, g, p in ((0, 'E5', -1, -.1), (.6, 'C6', -2, .1))]; play('glock', 'G6', 351, 8, -4, .9, -5, 'tone', .5); put('click', (K('chipLay2', semis=6, cut=.07), 351, -4, 0, -9)); pop(357.5, 7, -12)
    # ------------------------------------------------ 364 out at the top
    hitall(364, 'C2', 'G5', 2, True); timp(364, 'G', 3); crash(364, 2); groove(364, 12, 1, tab=True); bass(364, ((0, 'C2', 3), (3, 'E2', 2), (6, 'G2', 2), (8, 'F1', 3), (10, 'G1', 2)), 1); stabs(364, CM, (3, 6, 10), -8)
    [brass(a, d, m, -5) for a, d, m in ((364, 6.5, 'G4'), (370.5, 6.5, 'C5'), (377, 6.5, 'E5'), (383.5, 6.5, 'G5'), (390, 26, 'C6'))]; riffle([(364+18*u, rnd(.8), 60.) for u in r.random(150)], -9, 5., 50., 'cards', -11, H)
    for i in range(47): f = 391+9*float(r.random()); put('cards', (H[i % len(H)], f, -8, rnd(.5), -11), (H[(i*3) % len(H)], f+7, -14, rnd(.5), -11)); i % 5 == 0 and mar(f, ('C5', 'E5', 'G5', 'C6', 'E6')[i//5 % 5], -8)
    chord(390, 96, ('C2', 'C3', 'G3', 'E4', 'G4', 'C5', 'D5'), -11, .3, .8); keys(403, ('C2', 'G2', 'E3', 'C4', 'D4'), 30, -7, .7, -7); bass(403, ((0, 'C2', 9),), -1); [harp(f, m, -11, p) for f, m, p in ((409.5, 'E5', -.3), (416, 'G5', 0), (422.5, 'C6', .3))]
    # the question, and the button
    chime(428, 'G5', -6, 0, 1.8); mar(428, 'E5', -7); pop(445, 5, -4); [snap(f, -12, i) for i, f in enumerate((442, 455))]; put('click', (K('ui/switch4', semis=2, cut=.06), 468, 0, 0, -11), (K('ui/click3', cut=.05), 468, -4, 0, -11)); play('glock', 'E6', 470, 5, -3, .9, -7, 'tone', .4); play('glock', 'G6', 474.5, 6, -2, .9, -7, 'tone', .4)
    # ------------------------------------------------ 486 they roll away
    riffle([(487+10*u, rnd(.8), 50.) for u in r.random(60)], -11, 4., 50., 'cards', -10, H); put('rattle', (K('cardSlide5', semis=-12, cut=1.0, fade=.6), 488, -8, .1, -9)); whoosh(500, .5, -9, 2, 0, tail=.3); run(494, 3.25, ('G5', 'E5', 'D5', 'C5', 'B4', 'A4', 'G4'), -9); bass(494, ((0, 'G1', 3), (4, 'B1', 3)), -3)
RIDE = ((0, -1), (50, -1), (66, 1), (104, 1), (156, 1.5), (204, 1), (208, -1), (222, 0), (272, 1), (285, 0), (312, 0), (350, 1), (364, 3), (390, 2), (404, -1), (428, -2), (486, -1), (520, -1))
if __name__ == '__main__': from ten.ask.edit import END; write(film, END, RIDE)
