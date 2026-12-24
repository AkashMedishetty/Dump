"""The sound of "First, this.": 102.9 bpm, 3.5 frames to a sixteenth, C major. Hand drums, small bells, strings; flour that runs, brass that is set down, a wick, water.
python ten/ganesh/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
TAL = 'Finger Cymbals/Fing_Cymb'
def film():
    band.tempo(3.5); Q = 3.5; r = R.r; SAND = [K('cardSlide%d' % k, semis=19+s, cut=.07, fade=.04, hp=3800) for k in (1, 3, 5, 7) for s in (0, 2, 5)]; HISS = [K('cloth%d' % k, semis=14+s, cut=.20, fade=.12, hp=2600) for k in (1, 2, 3, 4) for s in (0, 3)]
    C9 = ('G3', 'C4', 'E4', 'D5'); F9 = ('A3', 'C4', 'F4', 'G4'); AM = ('A3', 'C4', 'E4', 'B4'); G4_ = ('G3', 'C4', 'D4', 'A4')
    bell = lambda f, m, g=-6., p=0.: (chime(f, m, g, p, 1.8), play('glock', midi(m)+12, f, 6, g-9, .7, -5, 'tone', .5, pan=p)); tal = lambda f, g=-9., p=.3: put('click', (V(TAL, cut=1.6, fade=1.2), f, g, p, -6))
    pour = lambda a, b, g, p0=0., p1=0., n=2.2: (riffle([(a+(b-a)*u, p0+(p1-p0)*u, 60.) for u in np.linspace(0, 1, int((b-a)*n))], g, 2., 60., 'rattle', -14, SAND), riffle([(a+(b-a)*u, p0+(p1-p0)*u, 50.) for u in np.linspace(0, 1, int((b-a)*.35)+2)], g-5, 3., 50., 'rattle', -12, HISS))
    hand = lambda a, n=16, g=0.: groove(a, n, g, (), (), hats_=False, tab=True, ghosts=False)
    # ------------------------------------------------ 0 the line
    pad(0, 80, (('cb.sus', 'C2'), ('vc.sus', 'G2'), ('vla.sus', 'E3')), -19, .8, 1.2); pour(0, 78, -8, .1, -.2); [harp(f, m, -8, p) for f, m, p in ((0, 'G4', -.2), (14, 'C5', 0), (28, 'D5', .2), (35, 'E5', .1), (42, 'G5', -.1), (49, 'E5', 0), (56, 'D5', .2), (63, 'C5', 0))]; bell(28, 'C5', -9, .2); tal(0, -14); bass(28, ((0, 'C2', 5), (8, 'G1', 4), (12, 'A1', 3)), -6); hand(28, 16, -4); whoosh(90, .5, -12, 5, -.3, tail=.3)
    # ------------------------------------------------ 84 the pattern
    hand(84); hand(140); bass(84, ((0, 'C2', 4), (3, 'E2', 2), (6, 'G2', 3), (8, 'A1', 4), (11, 'C2', 2), (14, 'G1', 2)), -1); bass(140, ((0, 'F1', 4), (3, 'A1', 2), (6, 'C2', 3), (8, 'G1', 4), (11, 'B1', 2), (14, 'D2', 2)), -1); arp(84, ('C5', 'G4', 'E5', 'G4', 'D5', 'G4'), 16, -10, 'vln.spic'); arp(140, ('C5', 'A4', 'F5', 'A4', 'D5', 'B4'), 16, -9, 'vln.spic'); stabs(84, C9, (3, 6, 11), -13); stabs(140, F9, (3, 6, 11), -13); pour(84, 200, -11, -.5, .4, 1.6)
    [kick(f, g) for f, g in ((98, -6), (112, -7), (126, -8))]; [put('click', (K('ui/switch%d' % (3+i), semis=1, cut=.05), 146+3*i, -10, .1*i-.3, -11)) for i in range(7)]; [mar(146+3.*i, m, -11) for i, m in enumerate(('G4', 'A4', 'C5', 'D5', 'E5', 'G5', 'A5'))]; tal(84, -10); tal(140, -11, -.3); [by(f, -14, 2, p) for f, p in ((128, -.6), (150, -.6))]
    # ------------------------------------------------ 196 gifts
    pad(196, 60, (('cb.sus', 'F1'), ('vc.sus', 'C3'), ('vla.sus', 'A3'), ('vln.sus', 'E4')), -16, .4, .8); hand(196, 12, -4); bass(196, ((0, 'F1', 5), (6, 'C2', 3), (8, 'G1', 5)), -4)
    for i, (f, m) in enumerate(((208, 'E5'), (212, 'G5'), (216, 'A5'), (220, 'C6'))): harp(f, m, -8, .4*(-1)**i); put('rattle', (K('dropLeather', semis=9, cut=.12, fade=.06, hp=300), f, -12, .5*(-1)**i, -9))
    put('rattle', (K('cloth2', semis=5, cut=.22, fade=.12), 224, -9, -.3, -9), (K('cloth1', semis=3, cut=.2, fade=.12), 227, -10, .3, -9)); put('chair', (K('bookPlace2', semis=2, cut=.16), 231, -8, 0, -9)); stop(233, 236, [(0, 0), (234, 0), (240, -10), (262, -26)])
    put('chair', (V('Brake Drum/BrakeDrum1_YarnM_v2_rr1_Mid', semis=5, cut=2.4, fade=1.8), 238, -8, 0, -5), (K('metalPot1', semis=-2, cut=.5, fade=.3), 238, -9, 0, -7), (K('bookPlace1', semis=-4, cut=.12), 238, -6, 0, -10)); bell(238, 'G4', -7)
    put('rattle', (K('cloth4', semis=12, cut=.35, fade=.25, hp=1800), 251, -10, 0, -7)); [bell(252+1.6*i, m, -8-i, .3*(-1)**i) for i, m in enumerate(('C5', 'E5', 'G5', 'A5', 'D6'))]; chord(252, 58, ('C2', 'G2', 'E3', 'C4', 'D4', 'G4', 'E5'), -12, .5, 1.); keys(252, ('C3', 'G3', 'E4', 'D5'), 26, -9, .45, -5); [harp(f, m, -10, p) for f, m, p in ((266, 'G5', .2), (280, 'E5', -.2), (287, 'D5', 0), (294, 'C5', .2))]; bass(280, ((0, 'A1', 4), (4, 'G1', 4)), -6)
    # ------------------------------------------------ 308 up: the whole of it
    swoosh(326, 0, .8, -10, 0, .8); hand(308, 16, -1); hand(364, 16, 0); hand(420, 11, -1); bass(308, ((0, 'F1', 4), (3, 'A1', 2), (6, 'C2', 3), (8, 'G1', 4), (11, 'B1', 2), (14, 'D2', 2)), 0); arp(308, ('F5', 'C5', 'A5', 'C5', 'G5', 'D5'), 15, -9, 'vln.spic'); pour(334, 366, -7, -.4, .4, 3.); [brass(a, d, m, -12) for a, d, m in ((336, 14, 'G4'), (350, 13, 'B4'))]
    hitall(364, 'C2', 'G5', -4, True); timp(364, 'G', -4); tal(364, -4); chord(364, 96, ('C2', 'G2', 'E3', 'C4', 'E4', 'G4', 'D5'), -11, .06, 1.2); bass(364, ((0, 'C2', 4), (3, 'E2', 2), (6, 'G2', 3), (8, 'A1', 4), (11, 'G1', 2), (14, 'E2', 2)), 0); [bell(f, m, -8, p) for f, m, p in ((364, 'C6', .2), (371, 'G5', -.2), (378, 'E5', .2))]; stabs(364, C9, (3, 6, 10), -13)
    # 406 the question, 420 the button, 448 pressed
    keys(406, ('A2', 'E3', 'C4', 'G4'), 14, -9, .5, -6); harp(406, 'E5', -7, -.2); harp(409.5, 'G5', -9, .1); pop(420, 4, -6); bass(420, ((0, 'F1', 5), (6, 'C2', 3), (8, 'G1', 4)), -2); keys(434, ('G2', 'D3', 'B3', 'F4'), 12, -11, .45, -6); put('click', (K('ui/click3', cut=.06), 448, 0, 0, -11), (K('ui/switch4', semis=3, cut=.05), 448, -5, 0, -11)); [(play('glock', m, f, 5, g, .9, -6, 'tone', .4, pan=.1), marh(f, m, g-3)) for m, f, g in (('G5', 449, -5), ('C6', 452, -4))]
    # ------------------------------------------------ 462 water, and the next floor
    put('air', (S('ambi_swoosh', semis=-7, cut=1.6, fade=.8), 459, -5, 0, -8)); put('rattle', (K('cloth4', semis=-5, cut=1.4, fade=.9), 461, -4, -.1, -7), (K('cloth3', semis=2, cut=1.2, fade=.8, hp=500), 466, -6, .2, -7), (K('cloth1', semis=7, cut=.9, fade=.6, hp=900), 474, -9, -.3, -7)); swoosh(478, 4, .5, -9, .2, .5); g = np.random.default_rng(5); [put('click', (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=int(s), cut=.08), f, -13, p, -6)) for f, s, p in zip(g.uniform(468, 500, 12), g.integers(5, 16, 12), g.uniform(-.6, .6, 12))]; pad(470, 36, (('cb.sus', 'G1'), ('vc.sus', 'D3'), ('vla.sus', 'B3'), ('vln.sus', 'F4')), -19, .5, .7); [pop(484+1.7*i, 6+i % 3, -15, .5*(-1)**i) for i in range(8)]; pour(494, 504, -9, .1, .1)
RIDE = ((0, 1), (84, 1), (232, 1), (240, 0), (300, 0), (310, 1), (362, 1.5), (366, 2), (404, 1), (458, 0), (504, 1))
def quiet_peaks(p, top=-3.2):
    """Holds the true peaks under a ceiling, so that the coded sound stays below -1 dB as well."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    from scipy.signal import resample_poly
    y, sr = sf.read(p); c = 10**(top/20); a = np.abs(resample_poly(np.vstack([y, y[:64]]), 4, 1, axis=0)).max(1)[:4*len(y)].reshape(-1, 4).max(1); g = np.minimum(1, c/np.maximum(a, 1e-9)); n = int(.004*sr); g = -maximum_filter1d(-g, 2*n+1, mode='wrap'); g = uniform_filter1d(g, 2*n+1, mode='wrap'); sf.write(p, y*g[:, None], sr, subtype='PCM_24')
if __name__ == '__main__': from ten.ganesh.edit import END; write(film, END, RIDE); quiet_peaks(sys.argv[1])
