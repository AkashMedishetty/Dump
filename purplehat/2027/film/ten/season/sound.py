"""The sound of "Lanyards on holiday.": 110.8 bpm, F major, a small tune of its own on marimba, harp and glockenspiel, pizzicato and brushes; and the clips, which sound like sleigh bells when there are hundreds of them.
python ten/season/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
F_, DM, BB, C7, AM, GM = ('F4', 'A4', 'C5', 'F5'), ('F4', 'A4', 'D5', 'F5'), ('F4', 'A#4', 'D5', 'F5'), ('E4', 'A#4', 'C5', 'E5'), ('E4', 'A4', 'C5', 'E5'), ('G4', 'A#4', 'D5', 'G5')
def clink(f, g=-10., pan=0., st=0.): put('click', (K('metalClick', semis=8+st, cut=.06, hp=1800), f, g, pan, -9), (V('Finger Cymbals/'+FC[int(abs(st)*3) % len(FC)], semis=st*.5, cut=.16, fade=.1, hp=2500), f, g-7, pan, -8))
def bells(a, b, n, g, pan=.8):
    """Many clips at once: a shimmer that comes and goes."""
    u = np.sort(R.r.beta(2, 2, n)); [clink(a+(b-a)*x, g+4*math.sin(math.pi*x)+rnd(2), rnd(pan), rnd(4)) for x in u]
def bar(a, c, r, n, tune, mel_g=-5):
    """One bar: tune, plucked bass, brushes; n players."""
    q = band.Q; r5 = midi(r)+7; [mar(a+q*i, m, mel_g) for i, m in tune]; [play('glock', midi(m)+12, a+q*i, 4, mel_g-8, .7, -6, 'tone', .4, pan=.25) for i, m in tune] if n > 1 else None
    bass(a, ((0, r, 4), (4, r5, 3), (8, r, 3), (12, r5, 2), (14, midi(r)+4, 2)), -3)
    if n > 0: [put('drum', (S('drum_snare_soft', cut=.09, hp=600), a+q*i+rnd(.08), -13+(3 if i in (4, 12) else 0), .1, -12)) for i in (2, 4, 6, 10, 12, 14, 15)]; [kick(a+q*i, -7) for i in (0, 8)]
    if n > 1: [play('vla.pizz' if 0 else 'vln.pizz', m, a+q*i, 2, -11, .7, -9) for i in (2, 6, 10, 14) for m in c[1:3]]
    if n > 2: [harp(a+q*i, midi(m)+12, -10, .4) for i, m in zip((1, 3, 5, 7, 9, 11, 13), (c[0], c[1], c[2], c[3], c[2], c[1], c[2]))]; pad(a, 51, [(w, m) for w, m in zip(('vc.sus', 'vla.sus', 'vln.sus'), (midi(c[0])-12, c[1], c[2]))], -15, .25, .4)
    if n > 3: [snap(a+q*i, -9, k) for k, i in enumerate((4, 12))]; [clink(a+q*i, -13, .5*(-1)**i, i % 4) for i in range(0, 16, 2)]
def film():
    band.tempo(3.25); r = R.r
    # ------------------------------------------------ 0 a box
    [play('vln.pizz', m, f, 3, g, .6, -8) for f, m, g in ((0, 'C5', -8), (3.25, 'C5', -10), (13, 'F4', -9))]; put('chair', (K('creak1', semis=4, cut=.35, fade=.2), 1, -9, -.1, -10), (K('bookPlace1', semis=1, cut=.2), 13, -1, 0, -8)); kick(13, -10)
    put('chair', (K('creak3', semis=3, cut=.4, fade=.2), 18, -8, 0, -10)); [mar(19+2.2*i, m, -9) for i, m in enumerate(('F4', 'A4', 'C5', 'E5'))]; clink(27, -4, .1, 2); [(clink(f, -5, p, s), play('vln.pizz', m, f, 2, -7, .7, -8)) for f, p, s, m in ((31, -.4, 3, 'A5'), (36.5, .5, 1, 'C5'))]
    clink(43, -5, 0, 4); put('chair', (K('bookPlace2', semis=0, cut=.2), 48, 0, 0, -8)); [put('chair', (K('cardPlace%d' % (1+i), semis=-6, cut=.05), 45.5+1.5*i, -9, .2*(-1)**i, -12)) for i in range(4)]; whoosh(57, .3, -8, -3, 0, tail=.1)
    # ------------------------------------------------ 58 out
    put('drum', (V('Cajon/Cajon_hit1_fff_rr1', cut=.3), TIP, -1, 0, -8), (K('bookPlace3', semis=-7, cut=.3), TIP, -1, 0, -8)); kick(TIP, 1); hitall(TIP, 'F1', 'C5', -3); swoosh(64, -2, .3, -9, 0, 1.6)
    riffle([(58+120*u**.8, rnd(.9), 60.) for u in r.random(420)], -14, 7., 60., 'cards', -13); bells(58, 182, 170, -15); [put('rattle', (K('cloth%d' % (1+i % 4), semis=5+rnd(3), cut=.5, fade=.3, hp=700), 58+9*i, -9, .7*math.sin(i), -11)) for i in range(13)]
    T1, T2, T3 = ((0, 'C5'), (3, 'F5'), (4, 'G5'), (6, 'A5'), (10, 'C6'), (12, 'A5'), (14, 'G5')), ((0, 'F5'), (3, 'D5'), (4, 'F5'), (6, 'A#5'), (10, 'D6'), (12, 'C6'), (14, 'A#5')), ((0, 'A5'), (3, 'G5'), (4, 'E5'), (6, 'C5'), (10, 'E5'), (12, 'G5'), (14, 'A#5'))
    bar(65, F_, 'F1', 1, T1, -7); bar(117, BB, 'A#1', 2, T2, -6); [harp(169+1.1*i, m, -9+.2*i, -.5+.09*i) for i, m in enumerate(('C5', 'E5', 'G5', 'A#5', 'C6', 'E6', 'G6', 'A#6', 'C7'))]; roll(162, 180, -24, -13); cymb(181.6, -9, 1.)
    # ------------------------------------------------ 182 the tree
    hitall(182, 'F1', 'F5', -3, True); crash(182, -6); bar(182, F_, 'F1', 3, T1); chime(182, 'A4', -8, .1, 1.4); [clink(190+7*i, -12, .6*(-1)**i, i % 5) for i in range(6)]
    # 234 one hangs the wrong way round: everything holds its breath
    stop(232, 234, [(0, 0), (233, 0), (236, -16), (246, -40)]); [play('vln.trem', m, 233, 17, -21, .4, -6, rel=.1, att=.2) for m in ('G5', 'A#5')]; [clink(f, -7, .1, 2+i) for i, f in enumerate((229, 235))]; whoosh(240, .2, -11, 6, .2, tail=.2); [clink(f, g, .1, 5-i) for i, (f, g) in enumerate(((242, -3), (246, -7), (249.5, -11)))]; marh(246, 'C6', -5)
    # 250 the lights go up the tree
    N_ = ('F4', 'A4', 'C5', 'D5', 'F5', 'G5', 'A5', 'C6', 'D6', 'F6', 'G6', 'A6', 'C7'); [(play('glock', m, ON+2.6*i, 5, -9+.3*i, .7, -5, 'tone', .5, pan=-.5+.08*i), harp(ON+2.6*i, m, -9, .5-.08*i)) for i, m in enumerate(N_)]; [put('click', (K('ui/switch%d' % (4+i % 8), semis=5, cut=.04), ON+33*i/40, -13, rnd(.7), -9)) for i in range(40)]
    chord(250, 40, ('F2', 'F3', 'C4', 'F4', 'A4', 'C5', 'F5'), -13, 1.2, .5); brass(273, 13, 'C5', -13); bass(250, ((0, 'A#1', 6), (8, 'C2', 5)), -4)
    # ------------------------------------------------ 286 a dot
    stop(287, 289, [(0, 0), (288, 0), (292, -22), (300, -50)]); [put('rattle', (K('cardSlide3', semis=-9, cut=.4, fade=.2, lp=900), 286+7*i, -9-2*i, .6-.25*i, -10)) for i in range(4)]; [play('cb.pizz', m, f, 3, -5-i, .7, -10) for i, (f, m) in enumerate(((286, 'F2'), (292.5, 'E2'), (299, 'D2'), (305.5, 'C2')))]; pop(312, -9, -8); [play('vln.pizz', m, f, 2, -10, .5, -8) for f, m in ((315, 'A4'), (320, 'G4'))]
    H_ = ('F4', 'A4', 'C5', 'E5', 'G5', 'A5'); [(marh(GO+13/3*i, m, -4+.4*i), pop(GO+13/3*i, -4+2*i, -5), play('vc.pizz', midi(m)-12, GO+13/3*i, 2, -6, .8, -10), clink(GO+13/3*i+.4, -8, .2*(-1)**i, i)) for i, m in enumerate(H_)]
    hitall(351, 'F1', 'C6', -1, True); chime(351, 'A4', -4, 0, 1.6); marh(351, 'F6', -2); crash(351, -4); pop(351, 9, -3); bells(351, 372, 40, -12); chord(351, 128, ('F2', 'F3', 'C4', 'F4', 'A4', 'C5', 'F5'), -12, .1, 1.); brass(351, 13, 'C5', -11)
    # ------------------------------------------------ 364 the mark, in light
    whoosh(370, .4, -11, 2, 0, tail=.3); [play('glock', m, 368+1.5*i, 5, -9, .7, -5, 'tone', .5, pan=-.6+.12*i) for i, m in enumerate(('C5', 'F5', 'A5', 'C6', 'D6', 'F6', 'G6', 'A6', 'C7', 'F7'))]; [dot_(f, m) for f, m in ((384, 'C5'), (387, 'F5'), (390, 'A5'))]; bar(377, F_, 'F1', 2, ((2, 'A5'), (4, 'G5'), (6, 'F5'), (10, 'C5'), (12, 'D5'), (14, 'F5')), -7); bass(390, ((8, 'A#1', 3), (12, 'C2', 3)), -4)
    # 416 the question, and one thing to do
    chord(426, 54, ('A#1', 'A#2', 'F3', 'D4', 'F4', 'A4', 'C5'), -14, .8, .8); keys(429, ('A#2', 'F3', 'D4', 'A4'), 30, -12, .6, -7); [harp(416+3.25*i, m, -8, -.3+.2*i) for i, m in enumerate(('C5', 'F5', 'A5'))]; pop(429, 7, -6); marh(429, 'C6', -8)
    put('click', (K('ui/switch7', cut=.08), 442, -3, 0, -10), (K('metalClick', semis=7, cut=.06), 442, -12, .1, -10)); marh(444, 'C6', -6); marh(447.3, 'F6', -5); [harp(f, m, -10) for f, m in ((455, 'D6'), (461.5, 'C6'), (468, 'A5'), (474.5, 'G5'))]
    # 480 into the dark, and out of the box again
    whoosh(493, .5, -6, -4, 0, tail=.15); bells(480, 494, 26, -12); stop(494, 496, [(0, 0), (495, 0), (498, -20), (504, -44)]); put('chair', (K('creak2', semis=2, cut=.5, fade=.25), 498, -5, 0, -9)); whoosh(508, .3, -9, 3, 0, tail=.25); [mar(506+3.25*i, m, -9) for i, m in enumerate(('C5', 'A#4', 'G4', 'E4'))]
def dot_(f, m): play('marimba', m, f, 5, -4, .85, -6, 'tone', .5); play('glock', midi(m)+12, f, 6, -9, .8, -5, 'tone', .5)
import glob
from ten.season.edit import TIP, ON, GO
FC = [os.path.basename(p)[:-4] for p in sorted(glob.glob('/opt/phe/samples/vcsl/Idiophones/Struck Idiophones/Finger Cymbals/*.wav'))[:5]]
RIDE = ((0, 1), (50, 1), (58, 1), (182, 0), (232, 0), (236, 2), (286, 0), (300, 3), (324, 3), (326, 1), (351, 1), (400, -.5), (416, 0), (492, 0), (520, 1))          # frame, dB
if __name__ == '__main__': from ten.season.edit import END; write(film, END, RIDE, loud=-14.3, gains=dict(click=-3))
