"""The sound of "The first sip.": 90 bpm, 4 frames to a sixteenth, D minor, and D major from the first lamp on. A low harp plucked like an oud, a frame drum, low strings; every glass that fills is a note. Half a second of nothing, one drum, and the light runs up the scale.
python ten/ramzan/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
Q = 4.
def oud(f, m, g=-4., pan=-.1): harp(f, m, g, pan); play('vc.pizz', midi(m) if midi(m) < 60 else midi(m)-12, f, 3, g-7, .7, -12, pan=pan)
VMS = '/opt/phe/samples/vcsl/Membranophones/Struck Membranophones/Frame Drum/HDrum%s_rr%d_Sum.wav'
def frame_drum(f, g=0., hi=False):
    """A real frame drum: low open strokes, high muted ones."""
    k = 1+int(f/4) % 2; put('drum', (hit(VMS % (('S_HitMuted_v2', k) if hi else ('L_Hit_v2', k)), cut=.3 if hi else .9, fade=.2 if hi else .6), f, -8+g, .15 if hi else 0, -9))
def glass(f, m, g=-14., pan=0.): put('cups', (tone('glock', midi(m), .5, .55, .4), f, g, pan, -5))
def water_(a, b, g=-22., pan=0.):
    """Water into glasses: soft rain of the ocean drum, brightened."""
    if OCEAN: put('air', (hit(OCEAN, semis=7, cut=(b-a)/24., fade=.6, hp=500), a, g, pan, -9))
def cloth(f, g=-12., i=1): put('rattle', (K('cloth%d' % i, semis=2, cut=.35, fade=.2, hp=300), f, g, 0, -10))
def step(a, bars, g=0.):
    """The slow step: low, high high, low, high."""
    for b in range(bars):
        for i, x, h in ((0, 0, 0), (3, -5, 1), (6, -3, 1), (8, -2, 0), (11, -6, 1), (12, -3, 1), (14, -7, 1)): frame_drum(a+64*b+Q*i, g+x, bool(h))
        [mput('hat', pick(SHAKE)(), a+64*b+Q*i+rnd(.1), -25+g+(3 if i % 4 == 2 else 0), -.3, -16) for i in range(0, 16, 2)]
def film():
    band.tempo(Q)
    # ---- 0 the date: the oud alone over one low note
    pad(0, 66, (('cb.sus', 'D2'), ('vc.sus', 'A2'), ('vla.sus', 'F3')), -16, .35, .5); [oud(Q*i, m, g) for i, m, g in ((0, 'D3', -2), (2, 'A3', -5), (4, 'D4', -3), (6, 'E4', -5), (7, 'F4', -4), (8, 'E4', -3), (11, 'C4', -5), (12, 'D4', -3), (14, 'A3', -6), (15, 'C4', -5))]
    glass(0, 'A6', -13, .2); glass(20, 'D7', -17, -.3); glass(36, 'F6', -17, .3); frame_drum(0, -5); frame_drum(32, -7); swoosh(64, 0, .7, -11, 0, .4)
    # ---- 64 the table: the lens runs, the glasses fill up the scale
    step(64, 2, -1); water_(66, 126, -17); bass(64, ((0, 'D2', 5), (6, 'A2', 2), (8, 'D2', 4), (12, 'C2', 3)), -2); bass(128, ((0, 'Bb1', 5), (6, 'F2', 2), (8, 'C2', 4), (12, 'E2', 3)), -2)
    SC = ('D5', 'E5', 'F5', 'G5', 'A5', 'Bb5', 'C6', 'D6', 'E6', 'F6', 'G6', 'A6', 'Bb6', 'C7', 'D7'); [glass(66+2.8*i, m, -10+.1*i, .6*math.sin(i*.9)) for i, m in enumerate(SC)]
    for i, m in enumerate(('D4', 'F4', 'A4', 'D5', 'C5', 'A4', 'F4', 'E4', 'D4', 'F4', 'A4', 'C5', 'Bb4', 'A4', 'G4', 'E4')): oud(64+Q*i, m, -5-(0 if i % 4 == 0 else 2), -.2); oud(128+Q*i, ('D4', 'F4', 'Bb4', 'D5', 'C5', 'Bb4', 'F4', 'D4', 'E4', 'G4', 'C5', 'E5', 'D5', 'C5', 'G4', 'E4')[i], -4.5-(0 if i % 4 == 0 else 2), -.2)
    pad(64, 63, (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vla.sus', 'A3'), ('vla.sus', 'F4')), -16, .3, .5); pad(128, 31, (('cb.sus', 'Bb1'), ('vc.sus', 'Bb2'), ('vla.sus', 'F3'), ('vln.sus', 'D4')), -14.5, .3, .4); pad(160, 32, (('cb.sus', 'C2'), ('vc.sus', 'C3'), ('vla.sus', 'G3'), ('vln.sus', 'E4')), -13.5, .3, .4)
    [put('cards', (K('cardSlide%d' % (1+i % 4), semis=-3+rnd(2), cut=.16, fade=.08), 88+4*i, -13+.3*i, .5*(-1)**i, -12), (K('chipLay%d' % (1+i % 3), semis=6+rnd(1), cut=.05, hp=900), 92+4*i, -15, .5*(-1)**i, -10)) for i in range(9)]          # plates into line
    [put('cards', (K('cardPlace%d' % (1+i % 4), semis=-5+rnd(2), cut=.08), 122+2.67*i, -14, .3*math.sin(i), -11)) for i in range(12)]                    # dates, in threes
    for i, m in enumerate(('A5', 'D6', 'F6', 'A6')): f = 144+8*i; chime(f+9, m, -14+i, (-.4, .3, -.2, .2)[i], .9); put('click', (K('metalClick', semis=-2+i, cut=.10), f+9, -14, 0, -9))          # lamps come to a stop
    swoosh(176, -3, .9, -13, 0, .5)
    # ---- 192 everybody waits: the band leaves, one voice after the other
    pad(192, 46, (('vc.sus', 'D3'), ('vla.sus', 'A3')), -15, .3, .25); play('vln.sus', 'E5', 192, 44, -17, .5, -5, att=.5, rel=.25); frame_drum(192, -2); frame_drum(208, -8); frame_drum(224, -12); [oud(f, m, g) for f, m, g in ((192, 'D4', -4), (200, 'A3', -7), (208, 'E4', -6), (224, 'D4', -9))]; glass(214, 'A6', -20, .3); glass(236, 'D6', -21, -.2)
    R.M.choke(241, 246, [(0, 0), (240, 0), (244, -30), (247, -90)])
    # ---- 256 now
    put('drum', (hit(VMS % ('L_Hit_v3', 1), -3, cut=2., fade=1.4), 256, 1, 0, -3), (T('ghe8', st=-5, cut=1.2, fade=.6), 256, 0, 0, -4), (P('BDrumNewhit_v5_rr1_Sum', cut=.5), 256, -6, 0, -6)); [play(w, m, 256, 3, -5, .9, -5) for w, m in (('cb.pizz', 'D2'), ('vc.pizz', 'D3'))]
    chord(258, 62, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -12, .9, .5); LAMPS = ('D4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6', 'B6', 'D7')
    [harp(259+2.6*i, m, -7+.1*i, .6*math.sin(i*.8)) for i, m in enumerate(LAMPS)]; [chime(259+7*i, m, -11, (-.3, .3)[i % 2], 1.) for i, m in enumerate(('D5', 'F#5', 'A5', 'D6', 'E6', 'F#6'))]
    [frame_drum(f, g) for f, g in ((272, -7), (288, -4), (300, -9), (304, -5), (312, -8))]; cloth(287, -12, 2); cloth(299, -14, 1); put('cups', (tone('glock', midi('A6'), .12, .7, .08), 294, -12, .2, -6)); glass(298, 'E6', -16, .2); bass(288, ((0, 'G1', 4), (4, 'A1', 4)), -3); whoosh(319, .5, -9, 0, 0, tail=.3)
    # ---- 320 the lens climbs, the tables are written in light
    chord(320, 32, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -10, .2, .4); chord(352, 14, ('A1', 'A2', 'E3', 'A3', 'C#4', 'E4', 'A4'), -10, .1, .4); [frame_drum(320+Q*i, -2+x, bool(h)) for i, x, h in ((0, 0, 0), (3, -5, 1), (6, -3, 1), (8, -1, 0), (10, -3, 1))]
    [harp(321+1.5*i, m, -8, .6*math.sin(i*.6)) for i, m in enumerate(('D4', 'G4', 'A4', 'B4', 'D5', 'G5', 'A5', 'B5', 'D6', 'G5', 'A5', 'B5', 'D6', 'E6', 'G6', 'A5', 'C#6', 'E6', 'G6', 'A6', 'B6', 'C#7', 'E6', 'A6', 'C#7'))]
    [dot(f, k, g) for f, k, g in ((358, 'D', -3), (361, 'A', -4), (364, 'F', -3))]; chord(368, 74, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -11, .12, .9); keys(368, ('D3', 'A3', 'F#4', 'D4', 'A4'), 40, -9, .6, -6); bass(368, ((0, 'D2', 14),), -2); frame_drum(368, -2); [oud(f, m, -8) for f, m in ((376, 'F#4'), (384, 'A4'), (392, 'E4'), (396, 'D4'))]; frame_drum(400, -9)
    # ---- 404 the question; 420 the button; 448 it is pressed, and the message goes
    [harp(404+f, m, -9, p) for f, m, p in ((0, 'A4', -.3), (4, 'D5', -.1), (10, 'E5', .1), (14, 'F#5', .3))]; pop(420, 7, -9); chord(432, 58, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4', 'A4'), -13, .5, .6); [oud(f, m, -10) for f, m in ((432, 'B3'), (440, 'D4'), (456, 'F#4'), (464, 'E4'), (472, 'D4'))]; frame_drum(432, -10); frame_drum(464, -10)
    put('click', (K('ui/switch7', cut=.08), 448, -4, 0, -10), (K('metalClick', semis=7, cut=.06), 448, -13, .1, -10)); chime(450, 'D6', -10, -.15, .9); chime(453, 'A6', -9, .15, 1.2)
    # ---- 483 the fall into the lamp, and the minute begins again
    whoosh(499, .6, -8, -2, 0, tail=.25); chord(484, 26, ('A1', 'A2', 'E3', 'A3', 'C4', 'E4', 'A4'), -13, .4, .3); [harp(484+1.8*i, m, -10, .4) for i, m in enumerate(('A6', 'E6', 'C6', 'A5', 'E5', 'C5', 'A4', 'E4'))]; glass(500, 'E7', -13, 0); [oud(f, m, -6) for f, m in ((504, 'E3'), (508, 'C3'))]; frame_drum(508, -10)
import glob as _g
_o = sorted(_g.glob('/opt/phe/samples/vcsl/Membranophones/Other Membranophones/Ocean Drum/*.wav')) or sorted(_g.glob('/opt/phe/samples/**/*[Oo]cean*.wav', recursive=True)); OCEAN = _o[0] if _o else None
if not OCEAN: print('no water sound')
RIDE = ((0, -2), (64, -2.5), (128, -1.5), (188, -1), (200, -3), (236, -6), (243, -60), (243.5, -90), (255.0, -90), (255.4, 3.5), (275, 2), (300, 1), (330, 1.5), (368, 2), (404, 0), (440, -.5), (484, 0), (500, -1), (512, -2))          # frame, dB
if __name__ == '__main__': from ten.ramzan.edit import END; write(film, END, RIDE)
