"""The sound of "Handed back.": 96 bpm, 3.75 frames to a sixteenth, E flat major. A late trio: brushes, bass, piano. The brushes pack up first, then the bass, and in the bare room there is one piano. Every part that leaves has its own noise, on its beat.
python ten/strike/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
_m = band.master; band.master = lambda y, sec, loud, tp, *a: _m(y, sec, loud+.2, -3.2, *a)
QT = (105., 135., 165., 210., 240.); BARS = (120., 165., 210., 255.); OFF = (345., 360., 375., 390.); SNAPS = (120., 150., 180., 225., 255., 277.5)
def film():
    band.tempo(3.75); Q = 3.75; r = R.r; ES, CM, FM, BB = ('Eb3', 'G3', 'Bb3', 'D4'), ('Eb3', 'G3', 'Bb3', 'C4'), ('Eb3', 'Ab3', 'C4', 'G4'), ('Ab3', 'C4', 'D4', 'F4')
    thud = lambda f, g=0., st=-6, p=0.: put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=st, cut=.4, fade=.2), f, g, p, -8), (P('BDrumNewhit_v5_rr1_Sum', semis=-3, cut=.4), f, g-3, p, -10))
    snap_ = lambda f, g=0., p=0.: put('chair', (K('metalLatch', semis=-4, cut=.2), f, g+2, p, -8), (K('bookClose', semis=-7, cut=.25), f, g+1, p, -8), (V('Cajon/Cajon_hit1_fff_rr1', semis=-3, cut=.16), f, g-2, p, -9))
    wheels = lambda a, d, g=-14., p=0., st=-5: [put('rattle', (K('cardSlide%d' % (1+i % 6), semis=st+float(r.uniform(-1, 1)), cut=.16, fade=.08), a+d*i/int(d/1.6), g-6*abs(i/int(d/1.6)-.55)+float(r.uniform(-1.5, 1.5)), p*(1-.4*i/int(d/1.6)), -12)) for i in range(int(d/1.6))]
    def brushes(a, n, g=0.):
        for i in range(n):
            f = a+Q*2*i; mput('hat', pick(SHAKE)(), f+rnd(.15), -13+g+(3 if i % 2 else 0), -.25, -14); i % 4 == 2 and put('drum', (S('drum_snare_soft', cut=.16), f, -13+g, .1, -11)); i % 8 in (0, 5) and kick(f, -11+g)
    # ------------------------------------------------ 0 the last minute of the party
    [mput('tone', piano(midi(m), 1.1, .5), f, g, -.15, -7) for f, m, g in ((0, 'Eb2', -9), (0, 'G3', -11), (0, 'D4', -10), (7.5, 'F4', -12), (15, 'Bb3', -12), (15, 'G4', -10), (22.5, 'Bb4', -12), (30, 'Ab4', -11), (30, 'C3', -12))]; bass(0, ((0, 'Eb2', 6), (4, 'Bb1', 4)), -6); brushes(0, 5, -2); people(0, 38, 120, -27, lambda x: x**1.8); put('click', (P('Triangle6-HitFM_v2_rr1_Sum', semis=5, cut=.4), 9, -22, .3, -6), (P('Triangle6-HitFM_v2_rr2_Sum', semis=7, cut=.4), 12, -24, -.3, -6))
    put('rattle', (K('cloth1', semis=5, cut=.5, fade=.3, hp=600), 12, -17, 0, -8)); put('chair', (K('cloth3', semis=-2, cut=.3, fade=.2), 39.5, -9, 0, -6)); stop(41, 43, [(0, 0), (42, 0), (47, -26), (58, -60)])
    # ------------------------------------------------ 60 all at once, calmly
    for i in range(8): f = 60+3.75*i; khat(f, -5-.35*i, -4+i % 3, .5*(-1)**i); put('click', (K('ui/switch%d' % (4+i % 4), semis=-6, cut=.09), f, -5, .4*(-1)**i, -6))
    thud(60, -2, -8); play('cb.pizz', 'Eb1', 60, 9, -1, .8, -10)
    for i in range(14): f = 93+37*(i/13.)**.9; put('chair', (K('metalClick', semis=-9+.5*i, cut=.07), f, -11, rnd(.5), -10), (K('cardPlace%d' % (1+i % 4), semis=-7+.3*i, cut=.06), f, -8, rnd(.5), -10))
    prog = ((60, ES, 'Eb2', 'Bb1'), (120, CM, 'C2', 'G1'), (180, FM, 'F2', 'C2'), (240, BB, 'Bb1', 'F1'))
    for j, (a, N_, b0, b1) in enumerate(prog):
        a < 240 and brushes(a, 8, 1); [keys(a+Q*i, N_, 3.2, -9-(0 if i in (0, 6) else 2), .6) for i in ((3, 6, 11, 14) if j < 3 else (3, 6, 11))]; bass(a, ((0, b0, 3), (4, b1, 2.5), (6, b0, 1.5), (8, b0, 3), (11, b1, 1.5), (12, 'G1' if j == 0 else 'E2' if j == 1 else 'A1' if j == 2 else 'Bb1', 3)), 0 if j < 3 else -3)
    TUNE = ((90, 'G4'), (94, 'Bb4'), (97.5, 'D5'), (105, 'C5'), (120, 'Bb4'), (127.5, 'G4'), (135, 'Eb5'), (142.5, 'D5'), (150, 'C5'), (165, 'Bb4'), (180, 'Ab4'), (187.5, 'C5'), (195, 'G5'), (202.5, 'F5'), (210, 'Eb5'), (225, 'C5'), (240, 'D5'), (247.5, 'F5'), (255, 'Bb4'), (270, 'Ab4'), (285, 'F4'))
    [mput('tone', piano(midi(m), .8, .62), f+rnd(.1), -7.5, .1, -8) for f, m in TUNE]
    for r_, q in enumerate(QT):                                                               # cloth, tops, eight chairs to a tower
        whoosh(q+4, .18, -9, 3, -.4, tail=.15); put('air', (K('cloth4', semis=-3, cut=.35, fade=.2), q, -5, -.3, -9), (K('cloth2', semis=-2, cut=.35, fade=.2), q+1, -6, .3, -9)); [put('cups', (K('chipLay%d' % (1+i % 3), semis=6+i, cut=.05), q-9+1.1*i, -15, rnd(.5), -10)) for i in range(5)]
        for k in range(8): f = q+3+1.875*k; p = .45*(-1)**k; put('chair', (K('chop', semis=-3+.8*k, cut=.07), f, -7+.3*k, p, -10), (K('metalClick', semis=-6+.7*k, cut=.06), f, -9+.3*k, p, -10), (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=-9+k, cut=.08), f, -13, p, -11))
        thud(q+15, -6, -2, -.3); wheels(q+20, 26, -15, .6*(-1)**r_)
    for i, t in enumerate(BARS): [put('rattle', (P('Ratchet1-Crank_v1_rr%d_Sum' % (1+k % 2), semis=-9+.12*k, cut=.05), t-32+1.25*k, -19+.12*k, .2, -11)) for k in range(25)]; thud(t, -1, -9); put('chair', (V('Anvil/Anvil_Hit1_v2_rr1_Mid', semis=-3, cut=.4, fade=.3), t, -14, .1, -6)); wheels(t+24, 30, -14, -.5)
    for i, t in enumerate(SNAPS): wheels(t-46, 26, -16, .6, -7); snap_(t, 0, -.4); snap_(t+(7.5 if t != 277.5 else 7.5), -1, .4)
    [put('rattle', (K('handleCoins2', semis=3+.05*i, cut=.05), 165+1.5*i, -20+.1*i, .3, -11), (K('ui/click3', semis=-5, cut=.04), 165+1.5*i, -17, .3, -11)) for i in range(40)]; [put('air', (K('cloth%d' % (1+i % 4), semis=-9, cut=.3, fade=.2), 80+7.5*i, -20+.25*i, 0, -12)) for i in range(26)]; swoosh(296, -4, .7, -11, 0, .7)
    # ------------------------------------------------ 300 the bare room: a broom, four switches
    for i, a in enumerate((302, 310, 317.5, 325, 332.5, 340)): put('rattle', (V('Cabasa/'+CAB, semis=-6, cut=.28, fade=.16) if CAB else K('cardShuffle', semis=-6, cut=.25, fade=.15), a, -12, -.6+.24*i, -5), (K('cardSlide%d' % (1+i % 5), semis=-8, cut=.3, fade=.2, hp=500), a+1, -12, -.6+.24*i, -5))
    [mput('tone', piano(midi(m), 1.6, .45), f, g, -.1, -4) for f, m, g in ((300, 'Eb3', -11), (300, 'Bb3', -13), (315, 'G4', -11), (330, 'F4', -12), (337.5, 'G4', -13), (360, 'C4', -12), (375, 'Bb3', -12), (390, 'Eb4', -12))]
    for i, t in enumerate(OFF): khat(t, -1, -5-i, 0); put('chair', (K('ui/switch7', semis=-7, cut=.12), t, 1, 0, -3)); thud(t, -12, -4)
    # ------------------------------------------------ 400 one is left
    put('click', (K('cardOpenPackage1', semis=6, cut=.3, fade=.1), 407, -9, 0, -7)); pop(418, 9, -5); [put('click', (K('chipLay%d' % (1+i % 3), semis=4+.35*i, cut=.04), 418+22*math.sqrt(i/16.), -10+.2*i, .5-1.*i/16, -8), (V('Woodblock/wood_click_mp', semis=2+.4*i, cut=.05), 418+22*math.sqrt(i/16.), -15, .5-1.*i/16, -8)) for i in range(17)]; pop(440, 5, -5, -.5)
    [mput('tone', piano(midi(m), .5, .5), f, -12, .1, -5) for f, m in ((412, 'Bb4'), (420, 'C5'), (427.5, 'D5'), (435, 'F5'))]; [put('rattle', (K('cardSlide%d' % (1+i % 6), semis=-12, cut=.2, fade=.1), 443+1.1*i, -8+.35*i, -.4+.05*i, -8)) for i in range(15)]; whoosh(459, .5, -8, -7, .2, tail=.05); stop(458.6, 459.6, [(0, 0), (459.2, 0), (460, 0)])
    put('drum', (K('doorClose_4', semis=-9, cut=1., fade=.6), 460, 6, 0, -4)); thud(460, 4, -10); put('chair', (K('metalLatch', semis=-6), 461.4, 3, .3, -5)); timp(460, 'G', 0)
    # ------------------------------------------------ 460 the moon draws the mark
    pop(472, 10, -4, .4); [chime(f, m, g, p, 1.8) for f, m, g, p in ((465, 'G4', -8, -.2), (472, 'Eb5', -6, .3))]; chord(464, 100, ('Eb1', 'Eb2', 'Bb2', 'G3', 'Bb3', 'D4', 'F4'), -15, .8, .7); keys(465, ('Eb2', 'Bb2', 'G3', 'D4', 'F4'), 34, -8, .5, -5); [harp(f, m, -11, p) for f, m, p in ((480, 'Bb4', -.3), (487.5, 'D5', 0), (495, 'F5', .3))]
    keys(505, ('C2', 'G2', 'Eb3', 'Bb3', 'D4'), 30, -9, .5, -5); mput('tone', piano(midi('G4'), 1.2, .5), 505, -9, .1, -5); mput('tone', piano(midi('Bb4'), 1.2, .5), 508.75, -10, .1, -5); pop(523, 5, -6); khat(540, -6, 5); put('click', (K('ui/switch7', cut=.08), 540, -3, .1, -9)); mar(541, 'Bb5', -5, 4, 1); mar(544, 'Eb6', -4, 5, 1)
    # ------------------------------------------------ 561 the door opens, and there they all are again
    [put('rattle', (K('cardSlide%d' % (1+i % 6), semis=-11, cut=.2, fade=.1), 561+1.1*i, -9, -.2-.04*i, -8)) for i in range(12)]; whoosh(584, 1.0, -4, 0, 0, tail=.35); cymb(588, -9, 1.0); people(566, 34, 460, -17, lambda x: x**.7); brushes(585, 2, 0); chord(566, 32, ('Eb2', 'Bb2', 'Eb3', 'G3', 'Bb3', 'D4', 'G4'), -14, .7, .15); bass(570, ((0, 'Bb1', 3), (4, 'Bb1', 2), (6, 'D2', 1.8)), -3); run(585, 1.875, ('Bb4', 'D5', 'F5', 'G5', 'Bb5', 'D6', 'F6'), -9, harp, .3)
import glob as _g
CAB = next((os.path.basename(p)[:-4] for p in sorted(_g.glob('/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/Cabasa/*.wav'))), None)
RIDE = ((0, -1), (40, -1), (42, -2), (59, -2), (60, 1), (180, 1.5), (285, 1), (300, -1), (344, -1.5), (400, -1), (440, 0), (459, 1), (460, 1), (480, -2), (555, -2), (566, 0), (592, 0), (600, -1))
if __name__ == '__main__': from ten.strike.edit import END; write(film, END, RIDE)
