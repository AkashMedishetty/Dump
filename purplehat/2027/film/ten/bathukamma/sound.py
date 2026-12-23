"""The sound of "Flower by flower.": 120 bpm, 3 frames to a sixteenth, G major. A round dance: every flower is a note, every ring a new voice, and the whole courtyard claps. On the water only the harp and the strings are left.
python ten/bathukamma/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
Q = 3.
def flower(f, m, g=-6., pan=0., i=0): play('marimba', m, f, 5, g, .8, -8, 'tone', .4, pan=pan); put('cards', (K('cardPlace%d' % (1+i % 4), semis=5+rnd(2), cut=.05, hp=700), f, g-6, pan, -13)); put('rattle', (K('cloth%d' % (1+i % 4), semis=7, cut=.07, fade=.04, hp=900), f-.4, g-13, pan, -13))
def leaves(f, g=-12.): put('rattle', (K('cloth3', semis=3, cut=.25, fade=.15, hp=500), f, g, 0, -11))
def claps(f, g=0., n=3, w=.5): [put('drum', (V('Claps/Clap_rr%d' % (1+(i*2+int(f)) % 6), semis=rnd(1.5)), f+(rnd(.25) if i else 0), -7+g-2.2*i, w*((-1)**i)*(.3+.3*i), -8)) for i in range(n)]
def frame_drum(f, g=0., hi=False): put('drum', (T('na' if hi else 'ghe4', cut=.3, fade=.12), f, -7+g, .1, -12), (V('Cajon/Cajon_hit%d_f_rr1' % (2 if hi else 1), semis=-3, cut=.2, fade=.1), f, -8+g, -.05, -12))
def dance(a, bars, g=0., clap_=(4, 12), full=True, tab=True):
    """The step of the round dance: long, short short, long; clap on two and four, and a turn clap at the end of every second bar."""
    for b in range(bars):
        f = a+48*b
        for i, x in ((0, 0), (3, -4), (6, -2), (8, -1), (11, -5), (14, -3)): frame_drum(f+Q*i, g+x, i in (3, 11, 14))
        for i in clap_: claps(f+Q*i, g, 4 if full else 2)
        if full and b % 2: claps(f+Q*14, g-3, 3)
        if full: [kick(f+Q*i, g-3) for i in (0, 8)]
        [mput('hat', pick(SHAKE)(), f+Q*i+rnd(.1), -19+g+(3 if i % 4 == 2 else 0), -.3, -20) for i in range(16)]
        if tab: [mput('tabla', T(t, cut=.30, fade=.12), f+Q*o+hum(.06), -10+g+x, -.2 if t[:3] == 'ghe' else .2, -12) for o, t, x in TAB]
MEL = ('G4', 'A4', 'B4', 'D5', 'B4', 'A4', 'B4', 'G4', 'E4', 'G4', 'A4', 'B4', 'A4', 'G4', 'E4', 'D4')          # a tune that goes round: its end leads into its beginning
def film():
    band.tempo(Q)
    # ------------------------------------------------ 0 the first ring: two flowers on every sixteenth
    for i in range(16): flower(Q*i, MEL[i], -5+.1*i, .6*math.sin(2*math.pi*i/16), i); i % 4 == 0 and flower(Q*i, midi(MEL[i])-12, -9, -.6*math.sin(2*math.pi*i/16), i+1)
    chime(0, 'G5', -9, .1); [claps(f, -7, 1) for f in (12, 36)]; frame_drum(0, -6); frame_drum(24, -5); pad(0, 47, (('vc.sus', 'G2'), ('vla.sus', 'D4')), -21, .4, .3); leaves(24, -13); whoosh(47, .3, -11, 5, 0, tail=.1)
    # ------------------------------------------------ 48 ring by ring: on every beat a new voice goes on top
    V_ = [('vc.pizz', 'G2', 'B2', 'D3', 'G3'), ('vla.spic', 'D4', 'G4', 'B4', 'D5'), ('marimba', 'G4', 'B4', 'D5', 'G5'), ('vla.spic', 'E4', 'G4', 'B4', 'E5'), ('harp', 'G5', 'B5', 'D6', 'G6'), ('vln.spic', 'B4', 'D5', 'G5', 'B5'), ('glock', 'D6', 'G6', 'B6', 'D7'), ('vln.spic', 'G5', 'A5', 'B5', 'D6')]
    for r, (w, *N_) in enumerate(V_):
        for b in range(r, 8):
            for i, m in enumerate(N_): f = 48+12*b+Q*i; (harp(f, m, -9-(b > r)*3) if w == 'harp' else play(w, m, f, 2.2, -7-(b > r)*4.5-(3 if w == 'glock' else 0), .75, -10, 'tone' if w in ('marimba', 'glock') else 'str', pan=.45*math.sin(r*2.1)))
        [put('cards', (K('cardPlace%d' % (1+i % 4), semis=2+r*.6, cut=.06, hp=600), 48+12*r+Q*i, -11+.3*r, .5*math.cos(i*1.57), -13)) for i in range(4)]; leaves(48+12*r-3, -15)
    dance(48, 1, -4, full=False, tab=False); dance(96, 1, -1.5, full=False); bass(48, ((0, 'G1', 4), (4, 'G1', 3), (8, 'E2', 4), (12, 'E2', 3), (16, 'C2', 4), (20, 'C2', 3), (24, 'D2', 4), (28, 'D2', 2), (30, 'F#2', 2)), -2); roll(123, 144, -24, -11); swoosh(144, 2, .9, -8, 0, .2)
    # 144 the blossom; the lens tips, and it is a tower
    hitall(144, 'G1', 'G5', 0, True); crash(144, 0); chime(144, 'D6', -4); chord(144, 46, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -10, .1, .5); brass(147, 20, 'D5', -10); brass(168, 20, 'G5', -10); whoosh(156, .5, -8, -2, .3, tail=.4); run(146, 1.5, ('G3', 'B3', 'D4', 'G4', 'A4', 'B4', 'D5', 'G5', 'A5', 'B5', 'D6', 'G6'), -8, harp, .2)
    bass(144, ((0, 'G1', 5), (6, 'D2', 2), (8, 'C2', 4), (12, 'D2', 3)), 0); [claps(f, -2, 3) for f in (156, 180)]; put('rattle', (K('cloth2', semis=2, cut=.5, fade=.25), 184, -9, 0, -10)); whoosh(191, .35, -8, 1, 0, tail=.12); fill(180, 4, -14, 2.2)
    # ------------------------------------------------ 192 the round dance
    dance(192, 2, 1.5); hitall(192, 'G1', 'B4', -3); CH = ((192, ('G3', 'B3', 'D4', 'G4'), 'G1'), (216, ('E3', 'B3', 'E4', 'G4'), 'E2'), (240, ('C3', 'C4', 'E4', 'G4'), 'C2'), (264, ('D3', 'A3', 'D4', 'F#4'), 'D2'))
    for f, N_, b in CH: stabs(f, N_[1:], (3, 6), -9); chord(f, 23, (midi(b), midi(b)+12, *N_[1:]), -17, .15, .3); bass(f, ((0, b, 3), (3, midi(b)+7, 2), (4, midi(b)+12, 2), (6, midi(b)+7, 2)), 0)
    for i, m in enumerate(MEL*2): f = 192+Q*i; marh(f, m, -5-(0 if i % 4 == 0 else 1.5), 4) if i % 2 == 0 or i % 8 in (3, 7) else None; i % 4 == 0 and [play('vln.sus', midi(m)+12, f, 11, -13, .7, -8, att=.05), play('vla.sus', m, f, 11, -14, .7, -8, att=.05)]
    [put('cups', (tone('glock', midi('G6')+k, .10, .8, .06), 192+6*i+rnd(.2), -17, .6*math.sin(i), -9)) for i, k in enumerate((0, 4, 7, 4)*4)]          # anklets
    people(198, 86, 26, -21); swoosh(287, -4, .8, -9, 0, .5); roll(276, 287, -24, -15); [frame_drum(f, -1) for f in (282, 285)]
    # ------------------------------------------------ 288 it is let go: water, and nothing in a hurry
    put('air', (hit(OCEAN, cut=5.4, fade=2.2), 286, -21, 0, -10)) if OCEAN else None
    [mput('air', S('perc_swoosh', semis=-9), f, -20, p, -8) for f, p in ((292, -.4), (330, .3), (360, 0))]; put('drum', (V('Cajon/Cajon_hit1_f_rr1', semis=-7, cut=.5, fade=.3), 288, -5, 0, -6)); chime(288, 'G5', -7)
    for f, d, N_ in ((288, 50, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4')), (336, 50, ('C2', 'C3', 'G3', 'B3', 'E4', 'G4', 'D5'))): chord(f, d, N_, -11, .9, .9)
    for i, m in enumerate(('G4', 'D5', 'B5', 'A5', 'G5', 'D5', 'B4', 'D5', 'G4', 'E5', 'C6', 'B5', 'G5', 'E5', 'D5', 'B4')): harp(290+6*i, m, -7-(0 if i % 4 == 0 else 2), .5*math.sin(i*.8)); i % 4 == 2 and chime(290+6*i, 'D6', -15, -.3)
    [play('vln.sus', m, f, d, -12, .5, -5, att=.35, rel=.5) for f, d, m in ((300, 22, 'D5'), (324, 11, 'B4'), (336, 26, 'G5'), (364, 18, 'E5'))]
    # ------------------------------------------------ 384 the lights find their places
    chord(382, 68, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -15, .5, .3) if False else chord(384, 21, ('C2', 'C3', 'G3', 'C4', 'E4', 'G4', 'D5'), -13, .3, .3); run(386, 1.05, ('G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5', 'D6', 'E6', 'G6', 'A6', 'B6', 'D7', 'G6', 'D7', 'B6'), -12, harp, .25); cymb(404, -12, 1.0)
    [dot(f, k, g) for f, k, g in ((399, 'D', -1), (402, 'A', -2), (405, 'D', -1))]; chord(405, 48, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -10, .15, .6); keys(405, ('G2', 'D3', 'B3', 'D4', 'G4'), 40, -7, .6, -7); bass(405, ((0, 'G1', 14),), -2); frame_drum(405, -3); [frame_drum(f, g) for f, g in ((432, -9), (441, -10))]; [claps(f, -9, 2) for f in (420, 444)]
    for i, m in enumerate(('B4', 'D5', 'G5', 'A5', 'B5', 'A5', 'G5', 'D5')): marh(411+4.5*i, m, -10, 6)
    # 430 the question, very quiet; 446 the button; 468 it is pressed, and the message goes
    chord(446, 52, ('C2', 'C3', 'G3', 'E4', 'G4', 'B4', 'D5'), -14, .6, .5); keys(446, ('C3', 'G3', 'E4'), 40, -14, .5, -7); [harp(430+f, m, -8, p) for f, m, p in ((0, 'D5', -.3), (3, 'G5', -.1), (8, 'A5', .1), (11, 'B5', .3))]; pop(446, 7, -7); mar(446, 'G5', -9)
    put('click', (K('ui/switch7', cut=.08), 468, -2, 0, -10), (K('metalClick', semis=7, cut=.06), 468, -12, .1, -10)); chime(470, 'D6', -8, -.15, .9); chime(473, 'G6', -7, .15, 1.2)
    # 498 the lens falls into the last flower, and it opens
    whoosh(512, .7, -5, 1, 0, tail=.15); chord(498, 15, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -14, .5, .2); run(498, 1.5, ('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6', 'F#6', 'A6', 'D7'), -10, marh, .45); put('rattle', (K('cloth1', semis=-2, cut=.5, fade=.25), 513, -3, 0, -9), (K('cloth4', semis=3, cut=.4, fade=.2), 516, -6, .2, -9)); swoosh(518, 6, .15, -10, 0, .4); [frame_drum(f, g) for f, g in ((513, -3), (519, -7), (522, -5), (525, -4))]; bass(513, ((0, 'D2', 3), (4, 'F#1', 1)), -3)
import glob as _g
_o = sorted(_g.glob('/opt/phe/samples/vcsl/Membranophones/Other Membranophones/Ocean Drum/*.wav')); OCEAN = _o[0] if _o else None
RIDE = ((0, 0), (47, 0), (48, 0), (120, 1), (144, 2.5), (180, 1.5), (192, 4.), (284, 4.), (290, -1.5), (380, -1.5), (404, 0), (440, -1), (500, -1), (512, 1), (528, 0))          # frame, dB
if __name__ == '__main__': from ten.bathukamma.edit import END; write(film, END, RIDE)
