"""The sound of "Same room, 15 minutes later.": 144 bpm, 10 frames to a beat, B flat major, swing. A walking bass and a ride; every thing that changes in the hall plays along on its beat; then nothing at all, and one fork.
python ten/changeover/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
_m = band.master; band.master = lambda y, sec, loud, tp, *a: _m(y, sec, loud+.2, -3.2, *a)
SW = 6.67                                                                                     # where the second eighth falls
def film():
    band.tempo(2.5); r = R.r
    thud = lambda f, g=0., st=-6, p=0.: put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=st, cut=.4, fade=.2), f, g, p, -8), (P('BDrumNewhit_v5_rr1_Sum', semis=-3, cut=.4), f, g-3, p, -10))
    clat = lambda f, g=0., st=0., p=0.: put('chair', (K('chop', semis=-3+st, cut=.07), f, g, p, -11), (K('metalClick', semis=-6+st, cut=.06), f, g-2, p, -11), (V('Slapstick/slapstick_quiet_rr1', semis=st-2, cut=.07), f, g-3, p, -11))
    clink = lambda f, st=0., g=-8., p=0.: put('cups', (P('Triangle6-HitFM_v2_rr%d_Sum' % (1+int(f) % 2), semis=st, cut=.22, fade=.15), f, g-9, p, -8), (K('chipLay%d' % (1+int(f) % 3), semis=7+st, cut=.05), f, g-1, p, -10), (V('Woodblock/wood_click_mp', semis=st+7, cut=.05), f, g-7, p, -12))
    def ride(a, n, g=0., back_=True):
        for i in range(n):
            f = a+10*i; mput('hat', S(HATC, cut=.07), f, -9+g, .25, -15); mput('hat', pick(SHAKE)(), f+rnd(.1), -13+g, -.25, -16)
            if i % 2: mput('hat', S(HATC, cut=.05), f+SW, -13+g, .25, -15)
            if back_ and i % 2: snap(f, -5+g, i)
    def walk(a, N_, g=0.): bass(a, [(4*i, m, 3.2) for i, m in enumerate(N_)], g)
    comp_ = lambda a, N_, g=0.: [keys(a+o, N_, 2.6, -9+g-x, .7) for o, x in ((SW, 0), (30, 1.5))]
    BB, GM, CM, F7, EB, DM = ('D3', 'F3', 'A3', 'C4'), ('Bb2', 'F3', 'A3', 'D4'), ('Bb2', 'Eb3', 'G3', 'D4'), ('A2', 'Eb3', 'G3', 'D4'), ('G3', 'Bb3', 'D4', 'F4'), ('F3', 'A3', 'C4', 'E4')
    # ------------------------------------------------ 0 coffee break: bass, a ride, the last people go out
    ride(0, 6, -2); walk(0, ('Bb1', 'D2', 'F2', 'G2', 'Bb2', 'F2'), -1); comp_(0, BB, -1); people(0, 30, 60, -30, lambda x: x**1.5)
    put('rattle', (K('creak1', semis=-3, cut=1., fade=.4), 14, -15, .5, -6)); put('drum', (K('doorClose_4', semis=-5, cut=.9, fade=.6), 40, 1, .4, -4)); put('chair', (K('metalLatch', semis=-4), 41, -1, .45, -6)); thud(40, -7, -8, .3)
    # ------------------------------------------------ 60 the big band of furniture
    P_ = ((60, BB, ('Bb1', 'D2', 'F2', 'F#2')), (100, GM, ('G2', 'F2', 'D2', 'B1')), (140, CM, ('C2', 'Eb2', 'G2', 'E2')), (180, F7, ('F2', 'Eb2', 'C2', 'A1')), (220, BB, ('Bb1', 'D2', 'Eb2', 'E2')), (260, F7, ('F2', 'G2', 'A2', 'C3')), (300, F7, ('F2', 'F#2')))
    for j, (a, N_, w) in enumerate(P_): n = len(w); ride(a, n, -.5+.35*j); walk(a, w, .3*j); comp_(a, N_, .3*j) if n > 2 else keys(a+SW, N_, 2.4, -7, .8)
    kick(60, -2); [kick(a, -6) for a in (100, 140, 180, 220, 240, 260, 270, 280, 290, 300, 310)]
    for i in range(21): f = 60+39*(i/20.)**.62; q = i/20.; p = mix_(-.1, .7, q); [clat(f+4+rnd(.5), -6+2.5*q-1.5*k, -4+5*q+k, p+rnd(.2)) for k in range(2)]; put('chair', (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=-12+10*q, cut=.08), f+7, -9+2*q, p, -10))          # dominoes
    whoosh(106, .35, -2, -3, .4, tail=.5); [put('rattle', (K('chipsHandle%d' % (1+i % 6), semis=-9, cut=.25, fade=.12), 99+3*i, -8-.5*i, .5-.08*i, -9)) for i in range(9)]; put('rattle', (K('cardShuffle', semis=-9, cut=.7, fade=.4), 101, -6, .3, -8))
    CL = ((135, -2, .1, 0), (145, -8, -.3, 3), (150, -9, .5, 2), (160, 0, -.2, -2), (163, -9, .3, 4), (166, -5, 0, 2), (170, 0, .3, -3), (176, -5, .4, 1))
    for f, g, p, st in CL:                                                                    # a coin of wood: it rolls, it rattles faster and faster, it lies
        for i in range(12): u = i/11.; put('rattle', (P('BDrumNewhit_v4_rr1_Sum', semis=2+st+3*u, cut=.12, fade=.08), f-30+18*u, g-15+5*u, p*(1-u)+.5*(1-u), -12))
        for i in range(11): u = 1-(1-i/11.)**1.7; put('chair', (V('Woodblock/wood_click_mp', semis=-14+st+4*u, cut=.05), f-12+12*u, g-11+4*u, p, -10), (K('metalClick', semis=-10+st, cut=.05), f-12+12*u, g-13+3*u, p, -10))
        thud(f, g-2, -4+st, p); clat(f+.4, g-4, -7+st, p); put('click', (K('handleCoins2', semis=-3+st, cut=.18, fade=.1), f, g-10, p, -8))
    for f, g, p in ((174, -4, 0), (176, -8, .2), (180, 0, .1), (185, -4, .4), (189, -6, .3), (192, -1, 0)):          # cloths come down
        put('air', (K('cloth%d' % (1+int(f) % 4), semis=-6, cut=.5, fade=.3), f, g-2, p, -7), (K('cloth2', semis=-11, cut=.5, fade=.3), f+1.5, g-4, p, -7)); whoosh(f, .6, g-13, -5, p, tail=.1); put('drum', (P('BDrumNewhit_v4_rr1_Sum', semis=-5, cut=.25), f+.6, g-9, p, -9))
    for i in range(8): clat(196+1.5*i, -13, 3+i*.7, -.5+.12*i)
    sc = ('Bb4', 'D5', 'F5', 'G5', 'Bb5', 'D6', 'F6', 'G6')
    for t0, p0 in ((200, -.4), (209, .3)):                                                    # plates, silver, glasses: a scale of china
        for i in range(8): f = t0+1.7*i; clink(f, i*1.2, 1, p0+.08*i); play('glock', sc[i], f+3.5, 4, -11, .7, -6, 'tone', .4, pan=p0+.08*i)
    for f, st in ((206, 0), (211, 3)): put('click', (K('drawKnife%d' % (1+st//3), semis=6+st, cut=.3, fade=.2), f-7, -13, -.3+st*.2, -8), (K('metalClick', semis=5+st, cut=.08), f, -3, -.3+st*.2, -9)); clink(f, 9, -9, -.3+st*.2)
    [put('rattle', (P('Ratchet1-Crank_v1_rr%d_Sum' % (1+k % 2), semis=-7+.25*k, cut=.05), 226+1.0*k, -18+.3*k, 0, -10)) for k in range(20)]; thud(246, 1, -7); put('chair', (K('metalLatch', semis=-7), 246.6, 0, 0, -6)); whoosh(252, .35, -6, 4, .2, tail=.2)          # the stage
    for i, (t, m, m2) in enumerate(((252, 'F5', 'Bb4'), (262, 'G5', 'C5'), (270, 'A5', 'D5'), (274, 'Bb5', 'Eb5'), (278, 'C6', 'F5'), (280, 'D6', 'Bb5'))): chime(t, m, -7, -.4+.16*i, .9); chime(t, m2, -10, .4-.16*i, .9); [put('cups', (P('Triangle6-HitFM_v2_rr%d_Sum' % (1+k % 2), semis=9+k+i*.5, cut=.3, fade=.2), t+1.2*k, -21-k, rnd(.5), -6)) for k in range(4)]; put('rattle', (K('handleCoins2', semis=2, cut=.4, fade=.3), t-14, -18, 0, -8))
    # brass from the third bar on, then everybody up the stairs
    for a, L, g in ((100, ((SW, 'D5'), (20, 'F5'), (20+SW, 'D5')), -13), (140, ((SW, 'Eb5'), (20, 'G5'), (30+SW, 'F5')), -12), (180, ((SW, 'A4'), (20, 'C5'), (20+SW, 'Eb5')), -12), (220, ((SW, 'F5'), (20, 'D5'), (26, 'F5')), -10), (260, ((0, 'Eb5'), (SW, 'F5'), (20, 'G5'), (20+SW, 'A5')), -8)): [play(w, midi(m)+d, a+o, 3.2, g+x, .9, -9, 'brass', .12) for o, m in L for w, d, x in (('tpt.stac', 0, 0), ('hn.stac', -12, 0), ('tbn.stac', -12, -1))]
    run(280, 2.5, ('F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'Eb5', 'F5', 'G5', 'A5', 'Bb5', 'C6', 'D6', 'Eb6', 'F6', 'A6'), -9, marh, .25); arp(280, ('F4', 'A4', 'C5', 'Eb5', 'F5', 'Eb5', 'C5', 'A4'), 15, -9, 'vln.spic'); fill(300, 8, -12, 1.2); whoosh(318, 1.1, -2, -2, 0, tail=.05); cymb(318, -7, 1.3)
    hitall(320, 'Bb1', 'Bb4', 1.5); timp(320, 'G', -3); stop(323, 324.5, [(0, 0), (323, 0), (326, -14), (330, -34), (336, -60)])
    # ------------------------------------------------ 320 nothing
    [put('click', (K('chipLay%d' % (1+i % 3), semis=9, cut=.03), 345+1.45*i, -17+1.*i, -.35, -9)) for i in range(6)]; put('click', (K('metalClick', semis=7, cut=.08), 359, 8, -.35, -5)); clink(359, 12, 7, -.35); play('glock', 'Bb6', 359, 10, -8, .7, -4, 'tone', .8, pan=-.3)
    put('rattle', (K('doorOpen_1', semis=-3, cut=.6, fade=.3), 371, -5, .5, -5), (K('creak2', semis=-2, cut=.9, fade=.5), 374, -14, .5, -5)); chord(372, 50, ('Bb2', 'F3', 'D4', 'F4', 'A4'), -17, .8, .8); people(378, 60, 130, -27, lambda x: x**.7)
    # ------------------------------------------------ 400 a hand, a question, an answer
    put('air', (K('cloth1', semis=3, cut=.3, fade=.2, hp=500), 400, -15, .5, -9)); clink(411, 2, -5, .3); put('cups', (K('chipLay1', semis=3, cut=.06), 412, -4, .2, -8))
    [play('tpt.sus', m, f, d, -8, .55, -8, 'tone', .08, .03, pan=.2) for f, m, d in ((416, 'Bb4', 3.6), (420, 'C5', 3), (423.4, 'Bb4', 3), (427, 'D5', 3.6), (431, 'G5', 9))]
    for i in range(14): harp(420+1.9*i, ('Bb3', 'C4', 'D4', 'F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'F5', 'G5', 'A5', 'Bb5', 'D6')[i], -14, -.3+.04*i)
    put('air', (K('cardSlide3', semis=-8, cut=.6, fade=.4), 422, -14, 0, -7)); [pop(t+1, 7+2*i, -8, .1*i) for i, t in enumerate((445, 448, 451))]
    play('tbn.sus', 'F3', 449, 3, -6, .6, -8, 'tone', .06, .03, pan=-.1); play('tbn.sus', 'Bb2', 451.5, 11, -5, .6, -8, 'tone', .15, .03, pan=-.1)
    chord(458, 86, ('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'A4', 'C5'), -13, .5, .8); keys(458, ('Bb1', 'F2', 'D3', 'A3', 'C4', 'F4'), 40, -8, .5, -5); chime(458, 'D5', -9, 0, 1.8); [mput('tone', piano(midi(m), 1., .5), f, -11, .1, -5) for f, m in ((470, 'F4'), (476.7, 'G4'), (482, 'Bb4'), (490, 'D5'))]
    pop(500, 5, -5); put('click', (K('ui/switch7', cut=.08), 520, -2, 0, -9)); mar(521, 'F5', -5, 4, 1); mar(524.5, 'Bb5', -4, 5, 1)
    # ------------------------------------------------ 552 wiped, and the next cup
    put('rattle', (V('Cabasa/'+CAB, semis=-8, cut=.5, fade=.3) if CAB else K('cloth3', cut=.5), 554, -9, -.4, -7), (K('cloth3', semis=-4, cut=.7, fade=.4), 552, -4, -.2, -7), (K('cardSlide5', semis=-7, cut=.6, fade=.3), 558, -7, .3, -7), (K('knifeSlice', semis=3, cut=.4, fade=.3), 560, -13, .5, -7)); clink(580, 0, -3, .1); thud(580, -10, 0); put('air', (K('cloth2', semis=3, cut=.3, fade=.2, hp=500), 584, -16, .5, -9))
    ride(580, 2, -3); walk(580, ('F2', 'A1'), -2); keys(590+SW, F7, 2.4, -10, .6); people(566, 34, 70, -27)
def mix_(a, b, u): return a+(b-a)*u
import glob as _g
CAB = next((os.path.basename(p)[:-4] for p in sorted(_g.glob('/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/Cabasa/*.wav'))), None)
RIDE = ((0, -1), (58, -1), (60, 0), (196, .5), (203, 3.5), (236, 3), (246, 1), (290, 2), (322, 3), (330, 3), (398, 2), (410, 1), (440, 1), (456, -1), (462, -3), (540, -2.5), (554, 4), (574, 4), (584, 0), (600, -1))
if __name__ == '__main__': from ten.changeover.edit import END; write(film, END, RIDE)
