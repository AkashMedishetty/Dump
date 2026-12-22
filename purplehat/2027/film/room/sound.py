"""The sound of "Give us an empty room.": 120 bpm, 3 frames to a sixteenth, beat one on frame 6, 720 frames, circular. An empty hall answers one clap. Then every service comes in with the noise of its own material and stays in the band, until all of it plays at once; a hand closes, and the hall is empty again.
python sound.py <out.wav>          recorded instruments and objects only (CC0), no synthesiser"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..', H+'/../remember/sound']
from reels import sound as R
from reels.sound import *
N = 720; FC = V('Finger Cymbals/Fing_Cymb', cut=1.6, fade=.8); PEN = ('Bb1', 'Bb1', 'C2', 'C2', 'D2')
def film(E):
    M, r = R.M, R.r; empty = lambda h, f, g=0., pan=0., send=3.: E.put('dry', h, f, g, pan, send); step = lambda i, f, g, pan=0.: (empty(K('footstep0%d' % (i % 10), semis=-1+.5*(i % 3), cut=.16), f, g, pan, 2.), empty(K('footstep0%d' % ((i+4) % 10), semis=3, cut=.08), f+2.1, g-9, pan, 2.))
    # 0 an empty hall: one clap, somebody walks in
    empty(V('Claps/Clap_rr2'), 6, 0, 0, 4.); empty(V('Slapstick/slapstick_rr2', cut=.1), 6, -6, 0, 4.); empty(P('BDrumNewhit_v5_rr1_Sum', cut=.5), 6, -13, 0, 0.); whoosh(5, .4, -15, 6); [step(i, 18+12*i, -13+1.5*i, -.5+.25*i) for i in range(4)]
    whoosh(65.6, .85, -7, 1, tail=.05); glass('glass4_D5_Slow_2_Main.wav', 1177.9, 'D6', 40, 30, -20, .2); play('vln.trem', 'A5', 44, 22, -23, .45, -5, rel=.04, att=.8)
    # 66 ink on paper
    put('cards', (K('bookPlace1', semis=6), 66, -6, 0, -9), (K('cardSlide3', semis=-4, cut=.62, fade=.15), 68, -3, -.4, -13), (K('cardSlide7', semis=2, cut=.55, fade=.15), 74, -5, .3, -13)); M.put('hair', V('Guiro/Guiro_Slow_rr2_Mid', semis=9, cut=.55, fade=.1, hp=2200), 67.5, -17, .1, -14)
    riffle([(66.5+18*u, 1.6*u-.8, 100.) for u in np.sort(r.random(120))], -17, 6., 100., 'cards', -13); tabla(66, -8); tabla(90, -7); riff(66, D1, -5); riff(90, D2, -4); [M.put('chair', K('metalLatch', semis=4+3*i, cut=.05), 86+1.6*i, -12-3*i, .3, -8) for i in range(2)]; hats(78, 114, -15); by(88, -11, 4, .5); by(113, -8, 1, -.5)
    # 114 aluminium: two lengths of truss, four pins
    whoosh(126, .4, -8, 0); cell(114, -4, False, upto=4); riff(114, ('D2', 'D2', 'F2', None, None), -3); clack(126, 1, -5); timp(126, 'D', 2); stroke(126, 'D2', 'D4', -4); put('chair', (V('Anvil/Anvil_Hit2_v3_rr1_Mid', cut=.7, fade=.3), 126, -7, 0, -4), (pitched(KN+'metalPot1.ogg', 799.7, 'D5', cut=1., fade=.5), 126, -6, .1, -5))
    for f, m, p, g in ((137, 'A5', -.25, 0), (138.5, 'D6', .25, -1.5), (149, 'F5', -.2, 0), (150.5, 'A5', .3, -1.5)): by(f-3, -16, 5, p); put('chair', (pitched(KN+'metalPot1.ogg', 799.7, m, cut=.5, fade=.2), f, -5+g, p, -6), (V('Anvil/Anvil_Hit1_v2_rr1_Mid', cut=.2, hp=700), f, -10+g, p, -8), (K('metalLatch', semis=-3), f, -3+g, p, -9), (V('Cajon/Cajon_hit2_f_rr1', cut=.12), f, -6+g, 0, -12))
    cell(126, 0, False, upto=4); riff(126, ('D2', 'D2', 'F2', None, None), 0); cell(138, .5); riff(138, D3, .5); tabla(138, -6); hats(126, 162, -12)
    # 162 the light goes out; a wire begins to glow
    M.choke(161.4, 162.4, [(0, 0), (161.8, 0), (168, -18), (180, -60)]); khat(162, 1, -2); khat(166, -7, 4, .1); glass('glass2_F#4_Slow_1_Main.wav', 735., 'F5', 163, 44, -13, -.2); play('cb.trem', 'D2', 163, 13, -13, .5, -10, rel=.05, att=.4); play('vln.trem', 'A5', 164, 12, -18, .5, -6, rel=.05, att=.4)
    pad(174, 34, (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vc.sus', 'A3'), ('vla.sus', 'F4'), ('vln.sus', 'A4')), -15, .06)
    for i, (f, m) in enumerate(((174, 'D5'), (180, 'F5'), (186, 'A5'), (192, 'D6'), (198, 'F6'))): khat(f, 2-1.5*i, 2*i, .3*(-1)**i); play('marimba', m, f, 5, -4, .9, -6, 'tone', .5, pan=.3*(-1)**i); play('glock', midi(m)+12, f, 5, -14, .8, -5, 'tone', .6, pan=.3*(-1)**i); play('vc.pizz', midi(m)-24, f, 3, -5, .85, -12)
    drum(174, 1); tabla(186, -8); hats(186, 210, -14); roll(198, 210, -22, -12)
    # 210 a loudspeaker full of sand, and the orchestra takes its A
    [play(w, m, 210, 46, g, .55, -5, rel=.2, att=.25) for w, m, g in (('vln.sus', 'A4', -14), ('vla.sus', 'D4', -16), ('vc.sus', 'A3', -16), ('vc.sus', 'D3', -16), ('vln.sus', 'E5', -20))]
    SAND = [K('dieShuffle%d' % i, semis=5+i, cut=.12, fade=.08, hp=1500) for i in (1, 2, 3)]+[V('Cabasa/Cabasa1_Hit_rr%d_Mid' % i, cut=.12, fade=.06) for i in (1, 2)]
    for i, (f, m) in enumerate(((210, 'D'), (222, 'D'), (234, 'G'), (246, 'A'))): put('drum', (P('BDrumNewhit_v7_rr1_Sum', cut=.55, fade=.2), f, 2, 0, -14), (V('Cajon/Cajon_hit1_fff_rr1', cut=.2), f, 0, 0, -14)); timp(f, m, 1); [play(w, dict(D='D2', G='G1', A='A1')[m] if w[:2] == 'cb' else dict(D='D3', G='G2', A='A2')[m], f, 4, 1, .95, -13) for w in LOW]; riffle([(f+(7+3*u if i == 0 else 2.7+2.0*u), float(r.uniform(-1, 1)), 90.) for u in r.random(38)], -9, 2., 90., 'hat', -13, SAND)
    tabla(210, -7); tabla(234, -6); hats(216, 258, -12); [tap(f, -1, i) for i, f in enumerate((219, 228, 231, 243, 252, 255))]; ost(234, 258, O1, -13, up=.2)
    # 258 two thousand discs turn over
    X, Z = np.meshgrid(np.arange(39)-19, 32-np.arange(65)); L = np.stack([X.ravel(), Z.ravel()], 1); L = L[r.permutation(len(L))[:420]]; r1, r2 = np.hypot(L[:, 0]+15, L[:, 1]-10), np.hypot(L[:, 0]-3, L[:, 1]-2); CL = [K('ui/switch4', semis=s, cut=.035, fade=.02, hp=250) for s in (-2, 1, 4)]+[K('metalClick', semis=s, cut=.03, fade=.02, hp=250) for s in (-3, 2)]+[K('cardPlace2', semis=s, cut=.03, fade=.02, hp=250) for s in (3, 6)]
    riffle([(256+a*.24+2.4*u, x/19., 100.) for a, u, (x, _) in zip(r1, r.random(420), L)], -15, 3., 100., 'click', -13, CL); riffle([(287+a*.17+1.6*u, x/19., 100.) for a, u, (x, _) in zip(r2, r.random(420), L)], -13, 7., 100., 'click', -13, CL)
    for c, D in ((258, D2), (282, D1)): cell(c, 1); riff(c, D, 1); tabla(c, -5)
    cell(306, 1.5, upto=4); riff(306, ('Bb1', 'Bb1', 'C2', None, None), 1.5); hats(258, 318, -11); ost(258, 318, O1, -12, up=.06); ost(282, 318, O2, -13, 'vln.spic', up=.1); [play('marimba', m, f, 3, -4, .9, -8, 'tone', .3) for f, m in ((306, 'A5'), (309, 'D6'))]; [play('glock', m, f, 4, -12, .9, -6, 'tone', .4) for f, m in ((306, 'A6'), (309, 'D7'))]
    # 318 the wall wakes up: the drums step back, the strings open
    M.choke(317.6, 318.4, [(0, 0), (318, 0), (326, -20), (336, -60)]); RODS = [K('chipsStack%d' % i, semis=3, cut=.04, fade=.02, hp=300) for i in (2, 5, 6)]+[K('chipLay%d' % i, semis=1, cut=.04, fade=.02, hp=300) for i in (1, 2, 3)]
    riffle([(318+12*u**.7, float(r.uniform(-1, 1)), 90.) for u in r.random(210)], -9, 8., 90., 'cards', -9, RODS); drum(330, 2); slap(330, 0, 1); pad(319, 58, (('cb.sus', 'G1'), ('vc.sus', 'G2'), ('vc.sus', 'D3'), ('vla.sus', 'B3'), ('vla.sus', 'F#4'), ('vln.sus', 'A4'), ('vln.sus', 'D5')), -14, .45)
    riffle([(342+9.5*u, float(r.uniform(-1, 1))*(.2+u), 90.) for u in r.random(260)], -10, 10., 90., 'cards', -9, RODS)
    for i, m in enumerate(('G4', 'D5', 'F#5', 'A5', 'D5', 'F#5', 'A5', 'B5', 'F#5', 'A5', 'B5', 'D6', 'A5', 'B5', 'D6', 'F#6')): play('marimba', m, 330+3*i, 4, -8+.25*i, .8, -6, 'tone', .5, pan=.4*math.sin(i)); i % 2 or play('harp.pluck' if False else 'vc.pizz', midi(m)-24, 330+3*i, 3, -8+.2*i, .8, -10)
    drum(342, 0); drum(354, 1); drum(366, 1); clap(366, -2); roll(354, 378, -24, -8); cymb(377.6, -7)
    # 378 satin: the breath, then the sheet goes
    M.choke(377.4, 378.2, [(0, 0), (377.8, 0), (384, -14), (396, -60)]); cell(378, 0, upto=4); riff(378, ('D2', 'D2', 'F2', None, None), 0, LOW); put('rattle', (K('cloth1', semis=-5, cut=.7, fade=.2), 380, -10, -.3, -10)); tabla(378, -7, 4)
    whoosh(395, .5, -1, 0, .3, tail=.25); whoosh(400, .4, -4, 4, .5, tail=.2); put('rattle', (K('cloth2', semis=-4, cut=.6, fade=.2), 391, -2, 0, -9), (K('cloth3', semis=-1, cut=.6, fade=.2), 395, -2, .4, -9), (K('cloth4', semis=2, cut=.5, fade=.2), 399, -5, .6, -9))
    stroke(402, 'D2', 'A4', -2); cell(402, 1); riff(402, D3, 1, LOW); tabla(402, -5); hats(390, 426, -11); ost(402, 426, O2, -11, 'vln.spic', up=.1); ost(402, 426, O1, -11, up=.1)
    # 426 the seats fall open like a drum fill
    for k in range(6):
        f = 423+3*k; clack(f, -4+.9*k, -2+.8*k, .25*(-1)**k, -4, k == 5); [clack(f+float(r.uniform(-.2, .9)), -11+.6*k, float(r.uniform(-3, 3)), float(r.uniform(-.9, .9)), -5, False, -10) for _ in range(6)]; play('marimba', ('D4', 'F4', 'G4', 'A4', 'C5', 'D5')[k], f, 3, -6+.4*k, .85, -9, 'tone', .2)
    stroke(438, 'D2', 'D5', 0); timp(438, 'D', 2); drum(426, 0); drum(432, 0); cell(438, 1.5); riff(438, D1, 1.5, LOW); tabla(438, -5); cell(462, 1.5, upto=4); riff(462, ('Bb1', 'Bb1', 'C2', None, None), 1.5, LOW); hats(438, 474, -10); ost(438, 474, O1, -10); ost(438, 474, O2, -11, 'vln.spic'); [play(w, m, 438, 32, g, .65, -7, 'brass', .1, .12) for w, m, g in (('hn.sus', 'D4', -13), ('hn.sus', 'A3', -13), ('tbn.sus', 'D3', -14))]
    # 474 silver and porcelain: almost nothing
    M.choke(473.4, 474.2, [(0, 0), (473.8, 0), (480, -16), (492, -60)]); riff(474, ('D2', None, 'F2', None, None), -7); tabla(474, -10, 4); [cup(i, f, g) for i, f, g in ((0, 474, -8), (3, 480, -13))]
    put('tone', (FC, 486, 0, .15, -4), (pitched(KN+'metalPot3.ogg', 799.7, 'A5', cut=1.2, fade=.6) if False else K('metalPot3', semis=2, cut=1.0, fade=.6), 486, -9, -.1, -5)); glass('glass4_D5_Slow_2_Main.wav', 1177.9, 'D6', 482, 34, -13, .1); whoosh(495, .35, -10, 6); [cup(i, f, g, n) for i, f, g, n in ((1, 498, -3, 'D6'), (2, 501, -7, 'F6'), (4, 504, -5, 'A6'))]; put('chair', (K('chop', semis=7, cut=.05), 498, -8, 0, -8))
    tabla(486, -8, 4); tabla(498, -7); riff(498, D2, -4); hats(498, 522, -14)
    # 522 the ribbon: everybody holds their breath
    roll(522, 546, -22, -7); play('cb.trem', 'A1', 522, 23.5, -10, .6, -12, rel=.04, att=.5); play('vc.trem', 'A2', 522, 23.5, -11, .6, -12, rel=.04, att=.5); play('vla.trem', 'E4', 526, 19.5, -14, .55, -9, rel=.04, att=.5); play('vln.trem', 'C#5', 530, 15.5, -14, .55, -8, rel=.04, att=.5); play('vln.trem', 'A5', 534, 11.5, -15, .55, -8, rel=.04, att=.4); [drum(f, -4+i, False, i) for i, f in enumerate((522, 528, 534, 537, 540, 543))]
    put('chair', (K('drawKnife2', semis=2, cut=.45, fade=.15), 526, -6, .4, -8), (K('drawKnife3', semis=4, cut=.3, fade=.1), 538, -8, .3, -9)); cymb(545.4, -6, 1.3); M.choke(544.9, 545.7, [(0, 0), (545.2, 0), (548, -16), (556, -60)])
    # 546 the snip, and everything there is
    put('chair', (K('knifeSlice', semis=3), 546, 2, .25, -7), (K('knifeSlice2', semis=6), 546.4, -3, .3, -7), (K('metalLatch', semis=2), 546, 2, .2, -8)); put('rattle', (K('cloth4', semis=3, cut=.4, fade=.15), 548, -5, -.4, -9), (K('cloth1', semis=2, cut=.5, fade=.15), 551, -7, .5, -9)); [khat(546+1.1*i, -5-.5*i, i, .5*(-1)**i) for i in range(8)]
    stroke(546, 'D2', 'F#4', 2, True); timp(546, 'D', 3); [dot(f, k, -3) for f, k in ((546, 'A'), (549, 'D'), (552, 'F'))]
    for c, D, u in ((546, Z1, 8), (570, Z2, 8), (594, Z3, 4)): cell(c, 2.5, upto=u); riff(c, D if u == 8 else (D[0], D[1], D[2], None, None), 2.5, LOW); tabla(c, -4, u)
    hats(546, 606, -9); ost(546, 606, OM, -9); ost(546, 606, OH, -10, 'vln.spic'); timp(558, 'D', 1); timp(570, 'G', 2); timp(594, 'D', 1); whoosh(566, .5, -8, 2, tail=.3)
    for a, b, ch in ((546, 23, DMAJ), (570, 23, (('cb.sus', 'G1'), ('vc.sus', 'G2'), ('vc.sus', 'D3'), ('vla.sus', 'B3'), ('vla.sus', 'D4'), ('vln.sus', 'G4'))), (594, 12, (('cb.sus', 'A1'), ('vc.sus', 'A2'), ('vc.sus', 'E3'), ('vla.sus', 'A3'), ('vla.sus', 'C#4'), ('vln.sus', 'E4')))): pad(a, b, ch, -13, .05, .15)
    for a, d, m in ((546, 9, 'D4'), (555, 3, 'E4'), (558, 9, 'F#4'), (567, 3, 'A4'), (570, 12, 'B4'), (582, 6, 'A4'), (588, 6, 'G4'), (594, 6, 'E4'), (600, 6, 'C#4')): [play(w, midi(m)+o, a, d-.4, g, .8, -7, 'brass', .1, .03) for w, o, g in (('hn.sus', 0, -8), ('tpt.sus', 0, -12), ('tbn.sus', -12, -11))]
    [play('marimba', m, 546+3*i, 3, -9, .85, -9, 'tone', .3, pan=.4*(-1)**i) for i, m in enumerate(('D5', 'F#5', 'A5', 'D6', 'A5', 'F#5', 'A5', 'E6')*2+('G5', 'B5', 'D6'))]; roll(594, 606, -20, -8)
    # 606 the hand closes: one last stroke, the lamps click off, the hall is empty
    stroke(606, 'D2', 'F#4', 2); timp(606, 'D', 3); M.choke(607.6, 609.2, [(0, 0), (607.6, 0), (613, -10), (624, -30), (642, -70)]); [khat(605.8+1.5*i, -4-2*i, 6-2*i, .4*(-1)**i) for i in range(5)]
    [step(i+4, 618+12*i, -13-2.*i, .1+.22*i) for i in range(3)]; empty(K('doorClose_1', semis=-4), 655, -7, .7, 3.); empty(P('BDrumNewhit_v4_rr1_Sum', cut=.5), 655, -15, .5, 1.); pad(622, 40, (('vc.sus', 'D3'), ('vla.sus', 'A3'), ('vln.sus', 'F#4'), ('vln.sus', 'A4')), -21, .9, 1.)
    # 666 the mark: three notes
    whoosh(676, .45, -13, 6); [dot(f, k, 0) for f, k in ((678, 'A'), (681, 'D'), (684, 'F'))]; pad(678, 30, DMAJ, -17, .25, 1.4); drum(678, -4)
def make():
    sec = N/24.; R.M = Mix(sec); E = Mix(sec); R.r = np.random.default_rng(29); film(E); M = R.M; n = int(round(sec*SR)); G_ = dict(GAIN, tone=-1, brass=0, str=-4, rattle=4, click=3, cards=4)
    x = sum(M.t[k]*db(G_[k]) for k in M.t if k in G_)+M.halls(rt=1.7, bright=.6, pre=.02)*db(-1.5)+E.t['dry']*db(3)+E.halls(rt=3.4, bright=.45, pre=.05)*db(2.5); y = x[:n].copy(); e = x[n:]; y[:len(e)] += e[:n]
    y = shelf(y, 130, -3., False); y = shelf(y, 1900, 4.); y = shelf(y, 7000, 1.5); y = comp(y, -13, 2., .015, .14, 0.); return master(y, sec, -14., -1.8, 32)
if __name__ == '__main__': sf.write(sys.argv[1], make(), SR, subtype='PCM_24'); print('done')
