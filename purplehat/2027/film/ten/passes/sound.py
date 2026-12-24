"""The sound of the year film: 120 bpm, 90 seconds, D major. Every pass on the rail is one bar: air, the clip of the lanyard, a small three-note greeting, and in through the window. Then the bars of the event, with an accent on every cut.
The band grows from tabla and hand claps (February) to everybody (December). Then it stops for the people who were there first, and comes back for the last picture.
python ten/passes/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
END = 2160; WAY = (48, 192, 288, 432, 528, 624, 768, 912, 1056, 1152, 1248, 1344, 1440, 1536); CREW, LAST, FIN = 1728, 1872, 1920
D, A_, BM, G_, EM = ('D4', 'F#4', 'A4', 'D5'), ('C#4', 'E4', 'A4', 'C#5'), ('D4', 'F#4', 'B4', 'D5'), ('D4', 'G4', 'B4', 'D5'), ('E4', 'G4', 'B4', 'E5')
ROOT = {id(D): 'D2', id(A_): 'A1', id(BM): 'B1', id(G_): 'G1', id(EM): 'E2'}
TUNE_ = {id(D): ('D5', 'F#5', 'A5', 'F#5', 'D6', 'A5'), id(G_): ('D5', 'G5', 'B5', 'G5', 'D6', 'B5'), id(A_): ('C#5', 'E5', 'A5', 'E5', 'C#6', 'A5'), id(BM): ('D5', 'F#5', 'B5', 'F#5', 'D6', 'B5'), id(EM): ('E5', 'G5', 'B5', 'G5', 'E6', 'B5')}
RH = (0, 3, 6, 8, 10, 13)
CH = (D, D, D, G_, BM, G_, D, A_, G_, BM, A_, G_, A_, D, BM, G_, D, A_, BM, G_, EM, A_, BM, G_, D, A_, BM, G_, EM, A_, G_, A_, A_, D, G_, A_, D, G_, BM, A_, G_, A_, D, G_, D)          # one chord a bar, 45 bars
def level(b): return min(1., (b-1)/31.)
def way(a, i):
    """The lens leaves one pass (0), the next one swings and hangs (15), can be read (18 to 36), and takes us in (36 to 48)."""
    b = a//48; c = CH[b]; p = -.35 if i % 2 else .35; T_ = TUNE_[id(c)]; v = level(b)
    whoosh(a+7, .42, -8+2*v, 3+i % 4, p, tail=.35); put('rattle', (K('cloth%d' % (1+i % 4), semis=4+i % 3, cut=.30, fade=.15, hp=500), a+3, -8, -p, -13), (K('beltHandle%d' % (1+i % 2), semis=5+i % 3, cut=.22, fade=.1), a+12, -8, p, -13))
    put('chair', (K('metalClick', semis=2+i % 4, cut=.12), a+15, -4, p, -10), (K('metalLatch', semis=5, cut=.16), a+15.6, -8, p, -11)); kick(a, -3); kick(a+15, -5); [snap(a+f, -5, k+i) for k, f in enumerate((24, 36))]
    [marh(a+18+3*j, m, -6) for j, m in enumerate((T_[0], T_[2], T_[4]))]; chime(a+24.3, T_[2], -11, p*.5, 1.); bass(a, ((0, ROOT[id(c)], 4), (6, ROOT[id(c)], 2), (8, midi(ROOT[id(c)])+7, 3)), -4+v)
    if b > 8: [play('vc.pizz' if j < 2 else 'vla.spic', m, a+3*q, 2.2, -12+2*v, .8, -11) for q in (8, 10, 12, 14) for j, m in enumerate(c[:3])]
    if b > 15: arp(a+24, (*c, c[2], c[1]), 8, -13+2*v, 'vln.spic')
    hats(a+24, a+48, -17+3*v); whoosh(a+47, .40, -9+2*v, 6, 0, tail=.08); put('air', swell and (S('perc_swash', cut=.5, fade=.3), a+38, -15, 0, -8)); put('tabla', (T('ghe4', st=2, cut=.3, fade=.12), a+42, -8, -.2, -12), (T('te1', cut=.2, fade=.08), a+45, -9, .2, -12))
def bar(a, k):
    """One bar of the event. k: which bar of this event it is."""
    b = a//48; c = CH[b]; v = level(b); r = ROOT[id(c)]; T_ = TUNE_[id(c)]
    groove(a, 16, -4+3.5*v, (0, 3, 6, 10) if b > 12 else (0, 6, 10), (4, 12), hats_=b > 4, tab=True, ghosts=b > 9, back=snare if b > 8 else snap)
    if b <= 8: [put('drum', (V('Claps/Clap_rr%d' % (1+j % 6)), a+f+rnd(.1), -6, -.25+.5*(j % 2), -9)) for j, f in enumerate((12, 36, 42))]
    bass(a, ((0, r, 3), (3, r, 2), (6, midi(r)+7, 2.5), (8, r, 3), (11, midi(r)+7, 2), (14, midi(r)+(2 if b % 2 else 4), 2)), -2.5+2*v)
    [(marh if b > 5 else mar)(a+3*i, m, -5.5+1.5*v+(1 if i == 0 else 0)) for i, m in zip(RH, T_)]
    if b > 4: [harp(a+3*i, midi(m)+12, -12+2*v, .3) for i, m in zip((2, 5, 7, 11, 15), (c[1], c[2], c[3], c[2], c[1]))]
    if b > 6: [put('drum', (V('Cajon/Cajon_hit2_f_rr%d' % (1+i % 2), cut=.16), a+3*i, -8, .15, -12)) for i in (4, 7, 12, 15)]
    if b > 9: [play('vc.pizz' if j < 2 else 'vla.spic', m, a+3*i, 2.2, -11.5+2*v-(i % 8 != 4)*1.5, .8, -11) for i in (2, 4, 6, 10, 12, 14) for j, m in enumerate(c[:3])]
    if b > 13: pad(a, 47, [(w, m) for w, m in zip(('vc.sus', 'vla.sus', 'vln.sus', 'vln.sus'), (midi(c[0])-12, *c[1:]))], -17+3*v, .10, .2); keys(a, c, 6, -11+2*v); keys(a+18, c, 3, -12+2*v)
    if b > 16: arp(a, (*c, c[2], c[1]), 16, -14+2.5*v, 'vln.spic')
    if b > 19: [brass(a+3*i, d, m, -14.5+3*v) for i, d, m in ((0, 9, T_[1]), (6, 6, T_[2]), (10, 12, T_[4]))]
    if b > 27: timp(a, dict(D='D', G='G', A='A', B='D', E='D')[r[0]], -6)
    if k == 0: crash(a, -9+6*v); slap(a, -8+3*v, -2, .2)
    for j in range(1, 4): put('click', (K('ui/switch%d' % (4+(b+j) % 5), semis=2+j, cut=.06), a+12*j, -10, .25*(-1)**j, -13), (K('cardSlide%d' % (1+(b+j) % 5), semis=6, cut=.09, fade=.04, hp=1500), a+12*j-1.4, -12, .3*(-1)**j, -13))                                # every cut has a small noise of its own
def film():
    band.tempo(3.); r = R.r
    # ------------------------------------------------ 0 a drummer in the evening light
    [put('drum', (P('BDrumNewhit_v5_rr1_Sum', cut=.55), f, g, 0, -9), (S('perc_impact2', cut=.5, fade=.3), f, g-7, 0, -9)) for f, g in ((0, 0), (2, -7), (24, 0), (36, -3))]; [tom(f, k, g) for f, k, g in ((0, 'lo', 1), (10, 'mid', -2), (15, 'hi', -1), (24, 'lo', 1), (30, 'mid', -4), (33, 'mid', -3), (36, 'lo', 0), (39, 'mid', -3), (42, 'hi', -3), (45, 'hi', -2))]
    [put('tabla', (T(n, cut=.30, fade=.12), f, -5+g, p, -11)) for f, n, g, p in ((0, 'ghe8', 0, -.2), (3, 'te1', -3, .2), (6, 'na', -1, .2), (9, 'te2', -3, .2), (12, 'ghe4', 0, -.2), (15, 'na', 0, .2), (18, 'te1', -4, .2), (21, 'te2', -4, .2), (24, 'ghe8', 0, -.2), (27, 'na', -2, .2), (30, 'ghe2', -1, -.2), (33, 'na_s', -2, .2), (36, 'ghe4', 0, -.2), (39, 'te1', -2, .2), (42, 'na', 0, .2), (45, 'tas1', 0, .2))]
    chord(0, 46, ('D1', 'D2', 'A2', 'D3', 'A3', 'D4', 'A4'), -17, .3, .4); [marh(f, m, -7) for f, m in ((2, 'D5'), (10, 'A5'), (15, 'D6'))]; people(0, 46, 220, -20)
    for i, a in enumerate(WAY): way(a, i)
    for i, a in enumerate(WAY):
        b1 = WAY[i+1] if i+1 < len(WAY) else CREW; [bar(f, k) for k, f in enumerate(range(a+48, b1, 48))]; n = (b1-a-48)//48
        if n > 1: fill(b1-12, 4, -10+4*level(a//48), 1.5)
        elif i % 2: toms(b1-9, -9+3*level(a//48), 1.5)
    # ------------------------------------------------ small noises that belong to one picture
    put('air', (swell(PI+'ambi_dark_woosh.flac', .9, 1.0, -9), 320, -7, 0, -10)); [put('rattle', (K('beltHandle1', semis=9, cut=.05, fade=.03, hp=300), 318+1.5*i, -15, .3, -14)) for i in range(26)]                                                     # a propeller over the city
    [put('chair', (K('footstep_concrete_00%d' % (i % 4), cut=.12) if False else K('chipLay%d' % (1+i % 3), semis=-9, cut=.08), 684+6*i, -7, -.4+.2*i, -11)) for i in range(4)]                                                                      # somebody walks in
    [put('cups', (P('Triangle6-HitFM_v2_rr1_Sum', semis=s, cut=.4), f, -9, p, -6)) for f, s, p in ((1200, 3, -.3), (1206, 5, .2), (1212, 3, -.2), (1218, 7, .3), (1236, 5, -.3), (1242, 7, .3))]                                                  # bells of the dancers
    put('rattle', (K('cloth2', semis=-3, cut=.7, fade=.3), 1492, -3, -.3, -9), (K('cloth4', semis=1, cut=.5, fade=.3), 1500, -4, .3, -9)); chime(1506, 'D5', -6, 0, 1.2); people(1506, 30, 120, -17)                                                    # a curtain opens
    [put('drum', (P('BDrumNewhit_v5_rr1_Sum', cut=.3, lp=500), f, 13, 0, -14)) for f in (1116.5, 1121)]                                                                # the dark theatre: a heartbeat
    run(1700, 1.5, ('D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6', 'B6'), -9, None, .3); people(1584, 140, 700, -17, lambda x: x**.8); roll(1692, 1727, -18, -5)
    # ------------------------------------------------ 1728 the people who were there first
    hitall(CREW, 'D2', 'D5', -1, True); stop(CREW+.6, CREW+1.2, [(0, 0), (CREW+.6, 0), (CREW+5, -14), (CREW+20, -26), (CREW+40, -60)]); a = CREW+1.3
    [keys(CREW+f, (m,), 9, -8, .42, -5) for f, m in ((14, 'A4'), (26, 'D5'), (32, 'F#5'), (48, 'E5'), (62, 'D5'), (72, 'B4'), (86, 'D5'), (96, 'A4'), (110, 'B4'), (120, 'C#5'), (132, 'E5'))]; [harp(CREW+f, m, -10, p) for f, m, p in ((14, 'D3', -.2), (48, 'G3', .2), (72, 'G2', -.2), (96, 'B2', .2), (120, 'A2', -.2))]
    chord(CREW+10, 60, ('D2', 'D3', 'A3', 'F#4', 'A4'), -20, 1., .8); chord(CREW+72, 24, ('G1', 'G2', 'D3', 'B3', 'D4'), -19, .4, .5); chord(CREW+96, 26, ('B1', 'B2', 'F#3', 'D4', 'F#4'), -18, .4, .5); chord(CREW+122, 26, ('A1', 'A2', 'E3', 'C#4', 'E4'), -17, .4, .5)
    [put('chair', (K('chipLay%d' % (1+i % 3), semis=-10+rnd(1.), cut=.09), CREW+8+11*i, -9, -.5+.08*i, -11), (K('cloth%d' % (1+i % 4), semis=-4, cut=.2, fade=.1), CREW+9+11*i, -15, -.5+.08*i, -12)) for i in range(12)]; put('chair', (K('creak2', semis=-4, cut=.5, fade=.2), CREW+40, -12, .2, -10), (K('bookClose', semis=-7, cut=.4, fade=.2), CREW+84, -9, -.3, -9), (K('creak1', semis=-5, cut=.5, fade=.2), CREW+100, -13, .3, -10), (K('cardSlide2', semis=-6, cut=.5, fade=.2), CREW+118, -9, 0, -10))
    # ------------------------------------------------ 1872 the last pass is empty
    way(LAST, 14); roll(LAST+30, FIN-1, -20, -10)
    # ------------------------------------------------ 1920 every picture of the year
    crash(FIN, -4); kick(FIN, 0); put('drum', (S('perc_impact2', cut=.9, fade=.5), FIN, -4, 0, -7)); riffle([(FIN-20+112*u, rnd(.95), 60.) for u in np.sort(r.random(620))**.9], -12, 7., 60., 'cards', -11)
    for k in range(2):
        a = FIN+48*k; c = CH[a//48]; arp(a, (*c, midi(c[1])+12, midi(c[2])+12), 16, -11+2*k, 'vln.spic'); arp(a, (*c, c[2], c[1]), 16, -12+2*k, 'vla.spic'); [marh(a+3*i, m, -6+k) for i, m in zip(RH, TUNE_[id(c)])]; pad(a, 48, [(w, m) for w, m in zip(('cb.sus', 'vc.sus', 'vla.sus', 'vln.sus', 'vln.sus'), (ROOT[id(c)], midi(ROOT[id(c)])+12, *c[1:]))], -14+3*k, .3, .3); brass(a, 44, c[2], -15+3*k); [kick(a+12*j, -2+k) for j in range(4)]; [tom(a+12*j+6, 'lo' if j % 2 else 'mid', -8+2*k) for j in range(4)]; bass(a, ((0, ROOT[id(c)], 4), (4, ROOT[id(c)], 3), (8, ROOT[id(c)], 3), (12, ROOT[id(c)], 3)), -2)
    [snare(FIN+48+f, -13+.18*f, j) for j, f in enumerate((24, 27, 30, 33, 36, 37.5, 39, 40.5, 42, 43.5, 45, 46.5))]; whoosh(FIN+95, .9, -3, 5, 0, tail=.05); roll(FIN+50, FIN+95, -18, -5)
    O = FIN+96; hitall(O, 'D2', 'F#5', 1, True); timp(O, 'D', 1); crash(O, 1); [dot(f, k, 0) for f, k in ((O, 'D'), (O+3, 'A'), (O+6, 'F'))]; chord(O, 92, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -11, .06, .9); brass(O, 30, 'D5', -9); keys(O, ('D2', 'A2', 'F#3', 'A3', 'D4'), 24, -6); people(O, 60, 520, -17, lambda x: x**1.6)
    [marh(O+12+3*i, m, -8) for i, m in zip(RH, TUNE_[id(D)])]; bass(O, ((0, 'D2', 6), (8, 'D2', 3), (12, 'A1', 3)), -3); [snap(O+f, -8, i) for i, f in enumerate((12, 36))]
    G = O+48; chord(G, 46, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4', 'A4'), -14, .5, .6); [marh(G+3*i, m, -8) for i, m in zip(RH, TUNE_[id(G_)])]; bass(G, ((0, 'G1', 6), (8, 'G1', 3), (12, 'A1', 3)), -3); [snap(G+f, -8, i) for i, f in enumerate((12, 36))]
    B_ = FIN+134; put('click', (K('ui/switch7', cut=.08), B_, -2, 0, -10), (K('metalClick', semis=7, cut=.06), B_, -12, .1, -10)); chime(B_+2, 'A4', -8, -.15, .9); chime(B_+5, 'D5', -6, .15, 1.2); marh(B_+5, 'D6', -7); [pop(f, 7, -10) for f in (FIN+156, FIN+192)]
    a = O+96; chord(a, 46, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'), -14, .2, .4); [marh(a+3*i, m, -8) for i, m in zip(RH, TUNE_[id(D)])]; bass(a, ((0, 'D2', 6), (8, 'D2', 3), (12, 'A1', 3)), -3); [snap(a+f, -7, i) for i, f in enumerate((12, 24, 36))]; [tom(a+f, k, g) for f, k, g in ((36, 'lo', -5), (39, 'mid', -4), (42, 'mid', -3), (45, 'hi', -2))]; whoosh(END-1, .4, -8, 5, 0, tail=.05)
RIDE = ((0, .5), (48, 0), (430, 0), (432, .3), (1115, 0), (1117, -12), (1126, -12), (1128, 0), (1535, 0), (1536, .5), (1727, .5), (1731, 2.5), (1870, 2.5), (1874, 0), (2016, 0), (2070, 0), (2160, 0))
if __name__ == '__main__': write(film, END, RIDE)
