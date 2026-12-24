"""The sound of "Which week is yours?": 120 bpm, 3 frames to a sixteenth, D major. A tune on the marimba and hand claps; every month brings one more player, in December the whole band is there. And every month has its own noise, on its frame.
python ten/year27/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
D, A_, BM, G_, EM, FM = ('D4', 'F#4', 'A4', 'D5'), ('C#4', 'E4', 'A4', 'C#5'), ('D4', 'F#4', 'B4', 'D5'), ('D4', 'G4', 'B4', 'D5'), ('E4', 'G4', 'B4', 'E5'), ('C#4', 'F#4', 'A4', 'C#5')
CH = (D, G_, A_, D, BM, G_, EM, A_, D, BM, G_, A_); RT = ('D2', 'G1', 'A1', 'D2', 'B1', 'G1', 'E2', 'A1', 'D2', 'B1', 'G1', 'A1')
MEL = {0: (0, 'D5'), 1: (0, 'D5')}
TUNE_ = {id(D): ('D5', 'F#5', 'A5', 'F#5', 'D6', 'A5'), id(G_): ('D5', 'G5', 'B5', 'G5', 'D6', 'B5'), id(A_): ('C#5', 'E5', 'A5', 'E5', 'C#6', 'A5'), id(BM): ('D5', 'F#5', 'B5', 'F#5', 'D6', 'B5'), id(EM): ('E5', 'G5', 'B5', 'G5', 'E6', 'B5')}
RH = (0, 3, 6, 8, 10, 13)
def month(n):
    a, c, r = 60+48*n, CH[n], RT[n]; r5 = midi(r)+7; T_ = TUNE_[id(c)]
    [(marh if n > 2 else mar)(a+3*i, m, -4+(1 if i == 0 else 0)) for i, m in zip(RH, T_)]                      # January: marimba and claps
    [snap(a+3*i, -2 if n < 6 else -7, k) for k, i in enumerate((4, 12))]; [put('drum', (V('Claps/Clap_rr%d' % (1+k % 6)), a+3*i+rnd(.08), -7+min(n, 6)*.4, -.2+.4*(k % 2), -9)) for k, i in enumerate((4, 12, 14) if n % 2 else (4, 12))]
    if n > 0: bass(a, ((0, r, 4), (3, r, 2), (6, r5, 2.5), (8, r, 3), (11, r5, 2), (14, midi(r)+(2 if n % 2 else 4), 2)), -2+min(n, 8)*.25)
    if n > 1: [kick(a+3*i, -5+min(n, 9)*.4) for i in ((0, 6, 8) if n < 6 else (0, 3, 6, 10))]
    if n > 2: hats(a, a+48, -13+min(n, 9)*.5)
    if n > 3: [harp(a+3*i, midi(m)+12, -10, .3) for i, m in zip((2, 5, 7, 11, 15), (c[1], c[2], c[3], c[2], c[1]))]
    if n > 4: [play('vc.pizz' if j < 2 else 'vla.spic', m, a+3*i, 2.2, -11-(i % 8 != 4)*1.5, .8, -11) for i in (2, 4, 6, 10, 12, 14) for j, m in enumerate(c[:3])]
    if n > 5: [put('drum', (V('Cajon/Cajon_hit2_f_rr%d' % (1+i % 2), cut=.16), a+3*i, -8, .15, -12)) for i in (4, 7, 12, 15)]
    if n > 6: snare(a+12, -4); snare(a+36, -3, 1); keys(a, c, 6, -10); keys(a+18, c, 3, -11)
    if n > 7: pad(a, 47, [(w, m) for w, m in zip(('vc.sus', 'vla.sus', 'vln.sus', 'vln.sus'), (midi(c[0])-12, *c[1:]))], -15+(n-8)*.6, .10, .2)
    if n > 8: [brass(a+3*i, d, m, -13+(n-9)*1.2) for i, d, m in ((0, 9, T_[1]), (6, 6, T_[2]), (10, 12, T_[4]))]
    if n > 9: arp(a, (*c, c[2], c[1]), 16, -12, 'vln.spic'); timp(a, dict(D='D', G='G', A='A', B='D')[RT[n][0]], -5)
    if n > 10: crash(a, -3); [play('glock', midi(T_[k])+12, a+3*i, 4, -10, .8, -6, 'tone', .4, pan=.3) for k, i in enumerate(RH)]
def film():
    band.tempo(3.); r = R.r; put_ = put
    # ------------------------------------------------ 0 four digits on a wall
    [marh(f, m, -6) for f, m in ((0, 'A5'), (6, 'D5'))]; [snap(f, -7, i) for i, f in enumerate((12,))]; put_('chair', (K('metalLatch', semis=4), 12, -1, .3, -9), (K('creak2', semis=5, cut=.45, fade=.2), 13.5, -9, .3, -12)); play('marimba', 'B4', 18, 4, -8, .8, -8, 'tone')
    put_('chair', (K('metalClick', semis=-2), 24, 1, .3, -8)); by(25, -7, -3, .3); mar(24, 'G4', -7); [mar(24+1.6*i, m, -9) for i, m in enumerate(('F#5', 'E5', 'D5', 'B4', 'A4'))]; whoosh(33, .3, -9, 3, .4)
    clack(36, 2, -2); slap(36, 2, -2, .25); hitall(36, 'D2', 'D5', -2); marh(36, 'D6', -3); chime(36.3, 'D5', -9, .2, 1.); [pop(37+1.4*i, 2+i, -12, -.3+.1*i) for i in range(7)]; put_('drum', (P('BDrumNewhit_v5_rr1_Sum', cut=.3), 45, -11, -.3, -9)); snap(48, -5, 1); [mar(f, m, -7) for f, m in ((48, 'A4'), (51, 'B4'), (54, 'C#5'), (57, 'E5'))]; whoosh(60, .4, -8, 5, 0)
    for n in range(12): month(n)
    for n in range(1, 12): by(60+48*n-1, -12, 2+n % 4, .5*(-1)**n)                                              # the lens swings through every cut
    # ------------------------------------------------ the noises of the months
    put_('rattle', *[(K('cloth%d' % (1+i % 4), semis=6+i % 3, cut=.12, fade=.06, hp=900), 60+2.6*i+rnd(.4), -8-(i % 3), .5*(-1)**i, -13) for i in range(18)])                 # tails in the wind
    riffle([(101+22*u, -.8+1.6*u, 60.) for u in np.linspace(0, 1, 90)], -5, 6., 60., 'cards', -13); slap(126, -5, 2)                                          # badges turn over
    put_('drum', (S('perc_impact2', cut=.8, fade=.5), 156, -5, 0, -7), (P('BDrumNewhit_v5_rr1_Sum', cut=.5), 156, -2, 0, -7)); put_('air', (S('perc_swash', cut=1.6, fade=1.2), 156, -5, 0, -8)); timp(156, 'A', 0)           # the burst
    put_('rattle', *[(V('Cabasa/'+CAB[i % len(CAB)], cut=.16), 204+f_, -10, .4*(-1)**i, -11) for i, f_ in enumerate((0, 3, 5, 24, 26, 29))] if CAB else [(K('cloth3', cut=.3), 204, -12, 0, -12)]); [pop(f, 9, -12, .4) for f in (222, 228, 246)]                        # leaves
    put_('rattle', *[(K('cloth%d' % k, semis=s, cut=.6, fade=.3), f, g, p, -10) for f, k, s, g, p in ((252, 1, -5, -4, -.3), (262, 3, -4, -7, .2), (276, 2, -5, -4, .3), (288, 4, -4, -7, -.1))]); whoosh(276, .5, -13, -2, 0, tail=.4)                                      # canvas
    riffle([(300+47*u, rnd(.9), 60.) for u in r.random(150)], -10, 3., 60., 'click', -12, [V('Woodblock/wood_click_mp', semis=s, cut=.05) for s in (6, 9, 12, 14)]); put_('rattle', (K('cardSlide3', semis=7, cut=.4, fade=.15, hp=900), 300, -7, .3, -12)); [play('glock', m, f, 2, -11, .7, -5, 'tone', .3, pan=p) for f, m, p in ((312, 'A6', -.4), (321, 'F#6', .4), (330, 'D7', 0), (339, 'B6', .3))]             # drops
    [put_('chair', (K('chipLay%d' % (1+i % 3), semis=-8+rnd(2), cut=.07), 351+13*u, -7+3*u, rnd(.8), -11), (V('Slapstick/slapstick_quiet_rr%d' % (1+i % 2), semis=rnd(3), cut=.05), 351+13*u, -13, rnd(.8), -12)) for i, u in enumerate(np.sort(r.random(46)))]; slap(361, 2, -3); [slap(f, -6, 1) for f in (372, 384)]                         # chairs stand up
    whoosh(403, .35, -5, 2, .3, tail=.35); put_('rattle', (K('cloth2', semis=-1, cut=.7, fade=.4), 401, -3, .2, -9), (K('cloth4', semis=3, cut=.5, fade=.3), 410, -5, .5, -9)); [chime(420+3*i, m, -7, .2*(-1)**i, 1.2) for i, m in enumerate(('A4', 'D5', 'F#5'))]; play('glock', 'A6', 429, 6, -8, .9, -4, 'tone', .5)      # silk, chrome
    whoosh(462, .7, -12, 7, 0, tail=.6); put_('rattle', *[(K('cardSlide%d' % (1+i % 5), semis=11, cut=.12, fade=.06, hp=2500), 452+3*i, -14, .6*(-1)**i, -12) for i in range(8)])                                                                                                                                                    # petals
    [put_('click', (K('ui/switch%d' % (4+i % 8), semis=5+rnd(2), cut=.05), 489+16*u, -11, -.8+1.6*u, -9)) for i, u in enumerate(np.linspace(0, 1, 26))]; [chime(492+4*i, m, -8, -.4+.2*i, 1.4) for i, m in enumerate(('D5', 'F#5', 'A5', 'D6'))] if False else [play('glock', m, 492+2.6*i, 5, -8, .8, -4, 'tone', .5, pan=-.5+.2*i) for i, m in enumerate(('D6', 'F#6', 'B6', 'D7', 'F#7'))]                         # flames
    [put_('chair', (K('metalClick', semis=-4+rnd(3), cut=.06), 541+6*u, -9, rnd(.8), -10)) for u in r.random(24)]; by(544, -6, -2, -.4); by(566, -8, 0, .4); [put_('drum', (V('Cajon/Cajon_hit1_fff_rr1', cut=.16), f, -5, 0, -9)) for f in (564, 576)]                                                                                 # microphones
    riffle([(588+47*u, rnd(.7), 60.) for u in r.random(120)], -15, 8., 60., 'click', -8, [tone('glock', midi(m)+12, .05, .5, .05) for m in ('D6', 'F#6', 'A6', 'B6')]); [put_('cups', (P('Triangle6-HitFM_v2_rr1_Sum', semis=s, cut=.5), f, -6, p, -6)) for f, s, p in ((590, 2, -.2), (614, 5, .2))]; roll(618, 635, -20, -9); cymb(635.6, -6, .8); people(600, 40, 300, -20, lambda x: x**.8)               # a toast
    # ------------------------------------------------ 636 a year of weeks
    hitall(636, 'D2', 'D5', -1); crash(636, -1); [put_('chair', (K('chipLay%d' % (1+i % 3), semis=-2+.22*i, cut=.06), 634+.40*i, -8+.05*i, -.7+1.4*(i % 8)/7, -11)) for i in range(52) if i != 29]; run(636, 1.5, ('D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6', 'B6', 'D7'), -8); bass(636, ((0, 'D2', 3), (3, 'D2', 2), (4, 'F#2', 2)), -1); [kick(f, -4) for f in (636, 645)]
    stop(653.5, 655, [(0, 0), (654, 0), (657, -18), (662, -50)]); [play('vln.trem', m, 652, 9.4, -20, .4, -6, rel=.05, att=.25) for m in ('A4', 'E5')]
    put_('click', (K('ui/click3', cut=.08), 662, -1, .1, -8), (K('chipLay2', semis=-5, cut=.1), 662, 1, .1, -8)); kick(662, 1); marh(662, 'A5', -1); chime(662.2, 'A4', -6, .1, 1.)
    [put_('chair', (K('chipLay%d' % (1+i % 3), semis=rnd(4), cut=.06), 664+9*u, -12, rnd(.8), -10)) for i, u in enumerate(np.sort(r.random(40)))]; whoosh(671, .35, -6, 4, 0, tail=.1); run(664, 1., ('A4', 'B4', 'C#5', 'E5', 'F#5', 'A5', 'B5', 'C#6'), -7, harp)
    hitall(676, 'D2', 'F#5', 0, True); timp(676, 'D', 1); crash(676, 0); slap(676, -2, -2); [dot(f, k, 0) for f, k in ((676, 'D'), (679, 'A'), (682, 'F'))]; chord(676, 52, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -12, .1, .8); brass(676, 24, 'D5', -10); keys(676, ('D2', 'A2', 'F#3', 'A3', 'D4'), 24, -7)
    [marh(684+3*i, m, -7) for i, m in zip(RH, ('D5', 'F#5', 'A5', 'F#5', 'D6', 'A5'))]; [snap(f, -7, i) for i, f in enumerate((696, 720))]; bass(684, ((0, 'D2', 6), (8, 'G1', 3), (12, 'A1', 4)), -3)
    # ------------------------------------------------ 704 the question, and one thing to do
    chord(726, 52, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4', 'A4'), -13, .8, .8); keys(728, ('G2', 'D3', 'B3', 'F#4'), 26, -11, .6, -7); [harp(704+3*i, m, -8, -.3+.2*i) for i, m in enumerate(('A4', 'D5', 'F#5'))]; pop(720, 7, -6); marh(720, 'A5', -8)
    put('click', (K('ui/switch7', cut=.08), 744, -3, 0, -10), (K('metalClick', semis=7, cut=.06), 744, -12, .1, -10)); chime(746, 'A4', -8, -.15, .9); marh(746, 'A5', -7); chime(749, 'D5', -6, .15, 1.2); marh(749, 'D6', -6); [snap(f, -9, k) for k, f in enumerate((732, 756))]; [harp(f, m, -10) for f, m in ((756, 'B5'), (762, 'A5'), (768, 'F#5'), (774, 'E5'))]
    # ------------------------------------------------ 780 the digits again; the 7 tips over, the 6 comes home
    clack(780, 0, -2); slap(780, 0, -2, .2); kick(780, -1); marh(780, 'D6', -5); by(786, -8, 0, .3); put_('chair', (K('metalClick', semis=-2), 784, -4, .3, -8)); whoosh(791, .22, -10, 4, .3, tail=.05); put_('chair', (K('metalLatch', semis=2), 791.6, -2, .3, -8))
import glob
CAB = [os.path.basename(p)[:-4] for p in sorted(glob.glob('/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/Cabasa/*.wav'))[:4]]
RIDE = ((0, -1), (24, -1), (36, 0), (59, 0), (60, -2), (204, -1.5), (348, -.5), (492, .5), (588, 1.5), (640, 1.5), (654, -1), (661, -1), (662, 2), (690, 1), (720, 0), (780, 0), (792, -1))          # frame, dB
if __name__ == '__main__': from ten.year27.edit import END; write(film, END, RIDE, loud=-14.4, gains=dict(click=-4, drum=1, chair=0))
