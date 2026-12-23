"""The sound of "In good company.": 110.8 bpm, a beat is 13 frames, B flat major, light swing. A trio (brushes, double bass, piano) that becomes a big band; and glasses that clink in tune: B flat, D, F.
python ten/company/sound.py <out.wav>"""
import os, sys, glob; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
FC = sorted(os.path.basename(p)[:-4] for p in glob.glob(VC+'Finger Cymbals/*.wav'))
def clink(f, m, g=-4., pan=0., ring=1.):
    """Two glasses touch: a hard bright tick, a clear note, and the bowl that goes on singing."""
    put('click', (V('Finger Cymbals/'+FC[int(abs(f)) % len(FC)], semis=3+rnd(1), cut=.16, fade=.12, hp=2400), f, g-5, pan, -7)); mput('tone', tone('glock', midi(m)+12, .10+.35*ring, .9, .3*ring+.05), f, g-4, pan, -4); mput('tone', tone('glock', midi(m)+24, .10, .8, .06), f+.1, g-12, pan, -5)
    if ring > .6: chime(f, m, g-5, pan, 1.6)
def timpani(f, m, g=0.): mput('drum', pitched(VP+'Timpani/Timpani2_Hit_v4_rr1_Sum.wav', 180.5, m, cut=.45, fade=.2), f, -4+g, -.1, -10)
def swing(a, n, g=0., big=False):
    """n beats of brushes: ride on every beat and on the late third, a soft sweep on two and four."""
    for i in range(n):
        f = a+13*i; hat(f, -10+g-(0 if i % 2 else 2)); mput('hat', pick(SHAKE)(), f, -14+g, -.3, -16)
        if i % 2: hat(f+8.67, -13+g); snap(f, -6+g, i); mput('drum', S('drum_snare_soft', cut=.16, fade=.1), f, -9+g, .05, -12)
        mput('hat', pick(SHAKE)(), f+8.67, -17+g, -.3, -16)
        if big: kick(f, -4+g+(0 if i % 2 == 0 else -5)); i % 2 and snare(f, -3+g, i)
        elif i % 2 == 0: kick(f, -8+g)
def walk(a, L, g=0.): [play('cb.pizz', m, a+13*i, 11, g, .9, -15) or play('vc.pizz', midi(m)+12, a+13*i, 7, g-6, .7, -14) for i, m in enumerate(L)]
def comp(a, n, C, g=-9.): [keys(a+13*i+o, C[i//2 % len(C)], 3, g+(0 if o else -1), .6, -8) for i in range(0, n, 2) for o in (8.67, 13)]
def lead(a, L, g=-6., who=marh): [who(a+13*b, m, g) for b, m in L]
def drop(f, g=-10., st=0.): pop(f, 9+st, g, rnd(.6))
BB, GM, CM_, F7, EB = ('A3', 'C4', 'D4', 'F4'), ('F3', 'Bb3', 'D4', 'G4'), ('G3', 'Bb3', 'C4', 'Eb4'), ('A3', 'C4', 'Eb4', 'G4'), ('G3', 'Bb3', 'D4', 'F4')
N = lambda L: tuple(m.replace('Bb', 'A#').replace('Eb', 'D#').replace('Ab', 'G#') for m in L); BB, GM, CM_, F7, EB = map(N, (BB, GM, CM_, F7, EB)); b = lambda m: N((m,))[0]
def film():
    band.tempo(3.25)
    # ------------------------------------------------ 0 morning, a table for two
    [harp(f, b(m), -9, p) for f, m, p in ((0, 'Bb4', -.3), (6.5, 'D5', -.1), (13, 'F5', .1), (19.5, 'A5', .3))]; keys(0, N(('Bb2', 'F3', 'D4', 'A4')), 26, -10, .5, -6); play('cb.pizz', b('Bb1'), 0, 20, -5, .8, -12); [snap(f, -9, i) for i, f in enumerate((13, 26))]; mput('hat', pick(SHAKE)(), 21.7, -18, -.3, -16)
    riffle([(30+u*11, .6-.8*u, 50.) for u in np.linspace(0, 1, 26)], -14, 2., 50., 'rattle', -14, [K('cardSlide%d' % k, semis=-4, cut=.12, fade=.08, hp=700) for k in (1, 3, 5)]); put('rattle', (K('cloth2', semis=2, cut=.5, fade=.3, hp=600), 30, -10, .5, -12)); whoosh(38, .35, -12, 2, .4, tail=.1); clink(41, 'D5', -9, .2, .4); mput('drum', K('bookPlace1', semis=4, cut=.10), 41, -12, .2, -10)
    walk(39, N(('F2', 'D2', 'C2')), -4); [snap(f, -7, i) for i, f in enumerate((52,))]; keys(52, BB, 4, -11, .55); run(65, 3.25, N(('F5', 'A5', 'C6', 'D6')), -10, harp, .8); whoosh(78, .4, -11, 3, 0, tail=.1)
    # ------------------------------------------------ 78 two: clink
    pad(80, 11, (('vla.trem', 'F4'), ('vln.trem', 'C5')), -17, .3, .02); stop(89.6, 90.6, [(0, 0), (90, 0), (92, -12), (97, -34)])
    clink(91, b('Bb5'), 3, 0, 1); clink(91.4, 'D6', 0, .25, 1); clink(92, 'F5', -3, -.25, 1); kick(91, -4); [play('glock', b(m), 91+1.6*i, 8, -11-.7*i, .8, -4, 'tone', .5, pan=.5*(-1)**i) for i, m in enumerate(N(('F6', 'Bb6', 'D7', 'F7')))]
    chord(91, 58, N(('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'A4', 'D5')), -16, .4, .4); swoosh(98, 4, .3, -14, 0, 1.); [harp(94+2.6*i, m, -10-.2*i, .6*(-1)**i) for i, m in enumerate(N(('D5', 'F5', 'A5', 'C6', 'D6', 'F6', 'A6')))]
    for i in range(34): f = 95+50*(i/34)**.9+rnd(.6); drop(f, -15+3*math.sin(i*2.1)-.08*i, rnd(5))
    swing(104, 3, -4); walk(104, N(('G2', 'F2', 'Eb2')), -5); keys(117, GM, 4, -11, .5); riffle([(141+u*8, 0, 50.) for u in np.linspace(0, 1, 14)], -13, 3., 50., 'rattle', -14); by(146, -8, -4, 0)
    # ------------------------------------------------ 150 the secret
    slap(150, -6, -5); kick(150, -4); pad(150, 26, (('cb.sus', 'C2'), ('vc.sus', 'G3'), ('vla.trem', b('Bb3')), ('vln.trem', b('Eb4'))), -14, .5, .1); [play('cb.pizz', m, f, 6, -5, .8, -12) for f, m in ((150, 'C2'), (163, 'C2'), (169.5, 'D2'))]; [harp(f, b(m), -10, 0) for f, m in ((156.5, 'G5'), (163, 'Eb5'), (169.5, 'D5'))]; [snap(f, -9, i) for i, f in enumerate((163,))]; roll(163, 176, -26, -14, 1.6)
    put('rattle', (K('cloth3', semis=-3, cut=.9, fade=.4), 176, 0, 0, -9), (K('cloth1', semis=-5, cut=.9, fade=.4), 180, -2, .3, -9), (K('cloth4', semis=-2, cut=.8, fade=.4), 186, -3, .4, -9)); whoosh(184, .5, -4, -3, .3, tail=.4); swoosh(190, -2, .7, -5, .2, 1.); run(177, 1.3, N(('Eb4', 'G4', 'Bb4', 'C5', 'Eb5', 'G5', 'Bb5', 'C6', 'Eb6', 'G6')), -9, harp, .4)
    hitall(189, 'F1', 'C5', -3, True); crash(189, -2); timpani(189, 'F2', -2); chord(189, 44, N(('F1', 'F2', 'C3', 'A3', 'Eb4', 'G4', 'C5')), -11, .08, .3); swing(195, 3, -3); walk(195, N(('F2', 'A2', 'C3')), -2); [clink(f, m, -12, p, .5) for f, m, p in ((202, 'C6', -.4), (208.5, b('Eb6'), .2), (215, 'G6', .4))]; roll(221, 234, -20, -8, 1.6); cymb(233.6, -8, .9)
    # ------------------------------------------------ 234 lunch: plates on the beat
    hitall(234, b('Bb1'), 'D5', -1); crash(234, -3); swing(234, 6, 0, True); walk(234, N(('Bb1', 'D2', 'F2', 'G2', 'C2', 'F2')), 1); comp(234, 6, (BB, GM, F7), -9)
    for i in range(12):
        f = 234+6.5*i; put('chair', (K('chipsCollide%d' % (1+i % 4), semis=2, cut=.14, fade=.08, hp=500), f, -7-.2*i, .6*(-1)**i, -10)); clink(f+1.5, ('F5', b('Bb5'), 'D6', 'F6')[i % 4], -16, .5*(-1)**i, .2); put('rattle', (K('drawKnife%d' % (1+i % 3), semis=5, cut=.16, fade=.1, hp=1500), f+2.5, -15, -.5*(-1)**i, -12)); i % 2 == 0 and by(f+4, -14, i % 5, .7*(-1)**(i//2))
    lead(234, ((0, 'D6'), (.67, 'F6'), (1, 'D6'), (2, b('Bb5')), (2.67, 'C6'), (3, 'D6'), (4, 'G6'), (4.67, 'F6'), (5, b('Eb6'))), -7); [brass(a, d, m, -14) for a, d, m in ((260, 6, 'D5'), (273, 6, 'F5'), (294.7, 8, 'G5'))]
    for i in range(44): f = 268+30*i/44; pop(f, -4+11*i/44+rnd(3), -17+2*math.sin(i), rnd(.3))                       # the jug: water that rises in a glass
    whoosh(299, .4, -7, 2, 0, tail=.2); by(304, -9, -3, .4)
    # ------------------------------------------------ 312 retreat: wind
    crash(312, -8); mput('air', S('ambi_dark_woosh', semis=5), 312, -15, -.3, -8); put('rattle', (K('cloth1', semis=-6, cut=.8, fade=.4), 318, -8, -.3, -10), (K('cloth3', semis=0, cut=.8, fade=.4), 330, -5, 0, -9), (K('cloth4', semis=2, cut=.8, fade=.4), 344, -7, .4, -9), (K('cloth2', semis=-2, cut=.8, fade=.4), 360, -10, .6, -8)); swoosh(340, 1, .8, -12, .4, 1.2)
    swing(312, 6, -4); walk(312, N(('G2', 'F2', 'Eb2', 'D2', 'C2', 'F2')), -1); chord(312, 76, N(('Eb2', 'G2', 'D3', 'Bb3', 'D4', 'F4', 'Bb4')), -13, .5, .5); [play('vln.sus', b(m), 312+13*q, 13*d, -9, .6, -6, rel=.3, att=.12) for q, d, m in ((0, 1.6, 'Bb4'), (1.67, 1.3, 'D5'), (3, 1.6, 'F5'), (4.67, 1.3, 'Eb5'))]; [harp(312+6.5*i, m, -13, .5*math.sin(i)) for i, m in enumerate(N(('Bb4', 'D5', 'G5', 'F5', 'D5', 'Bb4', 'C5', 'Eb5', 'G5', 'F5', 'Eb5', 'C5')))]
    [(slap(312+h, -9, -6-i), marh(312+h, m, -9)) for i, (h, m) in enumerate(((19, 'F5'), (25.5, 'D5'), (32, b('Bb4'))))]; roll(379, 390, -24, -14, 1.6)
    # ------------------------------------------------ 390 gold: a light runs along the row
    kick(390, -3); pad(390, 50, (('cb.sus', 'C2'), ('vc.sus', 'C3'), ('vla.sus', 'G3'), ('vla.trem', b('Eb4')), ('vln.trem', b('Bb4'))), -14, .3, .1); walk(390, N(('C2', 'D2', 'Eb2')), -3); swing(390, 3, -5)
    for i, m in enumerate(N(('C5', 'Eb5', 'G5', 'Bb5', 'D6', 'G6'))): f = 395+7*i; chime(f, m, -6+.4*i, -.5+.2*i, 1.4); [play('glock', midi(m)+12+q, f+.8*j, 4, -13-j, .8, -4, 'tone', .4, pan=-.5+.2*i) for j, q in enumerate((0, 7, 12))]; mput('air', S('perc_swoosh', semis=3+i), f-3, -17, -.5+.2*i, -14)
    roll(428, 441.5, -20, -7, 1.6); put('rattle', (K('cardSlide2', semis=-6, cut=.5, fade=.2), 428, -12, .5, -12)); cymb(441.6, -8, .9); stop(438.5, 439.6, [(0, 0), (439, 0), (441, -14), (446, -40)])
    clink(442, 'F6', 0, .1, 1); mput('drum', K('bookPlace1', semis=2, cut=.14), 442, -3, 0, -9); hitall(442, 'F1', 'A5', 0, True); timpani(442, 'F2', 0); crash(442, 0); [brass(a, d, m, -9) for a, d, m in ((442, 13, 'C5'), (455, 6, 'A4'), (461.5, 6, 'C5'))]; chord(442, 26, N(('F1', 'F2', 'C3', 'A3', 'Eb4', 'G4', 'C5')), -12, .05, .1); run(443, 1.6, N(('A5', 'C6', 'Eb6', 'G6', 'A6', 'C7')), -9, harp); people(443, 26, 260, -20, lambda x: x**1.3); swing(455, 1, 0, True); toms(458, -7, 1.6)
    # ------------------------------------------------ 468 good company: everybody
    hitall(468, b('Bb1'), 'D5', 1, True); timpani(468, b('Bb2'), 1); crash(468, 1); swing(468, 8, 1.5, True); walk(468, N(('Bb1', 'D2', 'Eb2', 'E2', 'F2', 'D2', 'C2', 'F2')), 1.5); comp(468, 8, (BB, EB, GM, F7), -9)
    [brass(468+13*q, 13*d, b(m), -9) for q, d, m in ((0, .9, 'D5'), (1, .6, 'F5'), (1.67, .8, 'G5'), (3, .9, 'Bb5'), (4, .6, 'A5'), (4.67, .9, 'G5'), (6, .6, 'F5'), (6.67, 1.2, 'C5'))]; chord(468, 104, N(('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'Bb4', 'D5')), -13, .1, .2)
    L = N(('Bb5', 'D6', 'F6', 'Bb6', 'D6', 'F5', 'A5', 'C6'))
    for i in range(96): u = i/96; clink(506+58*u**.62+rnd(.5), L[int(R.r.integers(len(L)))], -13+4*math.sin(math.pi*u)-2*u, rnd(.9), .15)
    clink(508, b('Bb5'), -4, 0, 1); roll(554, 571, -20, -6, 1.6); cymb(571.8, -5, 1.)
    # ------------------------------------------------ 572 from above: the mark
    hitall(572, b('Bb1'), 'F5', 1, True); timpani(572, b('Bb2'), 2); crash(572, 2); brass(572, 26, b('Bb5'), -9); people(572, 80, 700, -17, lambda x: x**1.6); chord(572, 78, N(('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'A4', 'D5')), -13, .1, .8); keys(598, N(('Bb2', 'F3', 'C4', 'D4', 'A4')), 26, -8, .6, -6); [clink(f, m, -5, p, 1) for f, m, p in ((622, b('Bb5'), -.3), (625, 'D6', 0), (628, 'F6', .3))]
    [harp(f, b(m), -10, p) for f, m, p in ((604.5, 'D5', -.3), (611, 'F5', -.1), (617.5, 'A5', .1), (637, 'C6', .3), (643.5, 'A5', .1), (650, 'F5', -.1), (656.5, 'D5', -.3))]; walk(624, N(('Bb1', 'F2', 'Eb2', 'F2')), -5); [snap(f, -9, i) for i, f in enumerate((637,))]; chord(650, 88, N(('Eb2', 'Eb3', 'Bb3', 'D4', 'F4', 'G4', 'Bb4')), -16, .5, .5); keys(650, N(('Eb2', 'Bb2', 'G3', 'D4', 'F4')), 24, -10, .55, -6)
    # ------------------------------------------------ 663 who plans your annual day? one soft note; a pop; pressed: a click and two notes that go up
    harp(663, 'F5', -6, 0); play('vla.sus', 'A#3', 663, 52, -17, .5, -5, rel=.6, att=.5); pop(676, 5, -8, 0); put('click', (K('ui/click3', cut=.05), 702, -1, 0, -12)); [(marh(f, m, -5), chime(f, m, -8, .1, 1.)) for f, m in ((702.6, 'A#5'), (706, 'F6'))]
    # ------------------------------------------------ 732 the lens falls, and it is morning again
    whoosh(749, .6, -5, -1, 0, tail=.3); swoosh(752, 3, .8, -9, 0, .4); run(736, 1.7, N(('F6', 'D6', 'C6', 'A5', 'F5', 'D5', 'C5', 'A4', 'F4')), -11, harp, .2); clink(758, 'F5', -10, .2, .4); keys(754, N(('F2', 'C3', 'A3', 'Eb4', 'G4')), 22, -10, .5, -6); walk(754, N(('F2', 'A2')), -5); [snap(f, -9, i) for i, f in enumerate((767,))]
RIDE = ((0, -2), (38, -2), (78, -2), (90, -2), (91, 1), (104, -1), (149, -1), (150, -2), (175, -2), (189, 1), (234, 1.5), (311, 1.5), (314, 0), (389, 0), (390, -.5), (439, -.5), (442, 2), (468, 2.5), (571, 2.5), (572, 3), (598, 1), (612, -.5), (732, -1.5), (780, -2))
if __name__ == '__main__': from ten.company.edit import END; write(film, END, RIDE)
