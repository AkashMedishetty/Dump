"""The sound of "Carry the light.": 96 bpm, 3.75 frames to a sixteenth, A minor that turns to A major when the lights write the mark. Rain drips from the eaves, one bell; then steps, anklets, frame drums and tabla that come closer until the lane is full. Recorded instruments only.
python ten/bonalu/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
MB = '/opt/phe/samples/vcsl/Membranophones/Struck Membranophones/Frame Drum/'
def fd(n, f, g, cut, pan, send=-11): put('drum', (hit(MB+n+'.wav', cut=cut, fade=cut*.4), f+hum(.05), -3+g, pan, send))
def lo(f, g=0., k=0): fd('HDrumL_Hit_v3_rr%d_Sum' % (1+k % 2), f, g, .6, -.1)
def mu(f, g=0., k=0): fd('HDrumL_HitMuted_v3_rr%d_Sum' % (1+k % 2), f, g, .25, -.2)
def hi(f, g=0., k=0): fd('HDrumS_Hit_v3_rr%d_Sum' % (1+k % 2), f, g, .28, .25)
def tk(f, g=0., k=0): fd('HDrumS_HitMuted_v2_rr%d_Sum' % (1+k % 2), f, g, .10, .3)
def anklet(f, g=-14., n=5): [play('glock', midi('E7')+int(r_(0, 5)), f+.5*i+rnd(.2), 1., g-1.2*i+rnd(2.), .45, -7, 'tone', .08, pan=rnd(.5)) for i in range(n)]
def r_(a, b): return R.r.integers(a, b)
def bell(f, m, g=-6., pan=0., cut=2.2): chime(f, m, g, pan, cut); play('glock', midi(m)+12, f, 6, g-9, .6, -4, 'tone', .8, pan=pan)
def drip(f, st=0, g=-10., pan=0.): put('click', (V('Woodblock/wood_click_mp', semis=9+st, cut=.05), f, g, pan, -4)); play('marimba', midi('A5')+st, f, 2, g-3, .5, -4, 'tone', .3, pan=pan)
def beat(a, g=0., n=16, near=0.):
    """A bar as it is drummed in the lanes: low on one, the answer on the off-beats, the small drum running."""
    q = 3.75
    for i in range(n):
        f = a+q*i
        if i in (0, 3, 6, 8, 11): lo(f, g+(0 if i in (0, 8) else -4), i)
        if i in (4, 12): hi(f, g-1, i); near > .5 and snap(f, g-7, i)
        if i in (2, 5, 7, 10, 13, 14, 15): tk(f, g-6+(2 if i > 12 else 0), i)
        if near > .3 and i in (6, 14): mu(f, g-3, i)
    if near: [mput('tabla', T(b, cut=.32, fade=.12), a+q*o+hum(.06), -8+g+x, -.2 if b[:3] == 'ghe' else .2, -11) for o, b, x in TAB if o < n]
def film():
    band.tempo(3.75); W = R.r
    # ------------------------------------------------ 0 one light: drops, a bell, a low string
    pad(0, 78, (('cb.sus', 'A1'), ('vc.sus', 'A2'), ('vc.sus', 'E3')), -13, 1.2, .5); bell(0, 'A4', -7, 0); bell(45, 'E5', -11, .2)
    for i, f in enumerate((6, 15, 27, 33, 45, 54, 66)): drip(f, (0, -5, 3, 0, 7, -2, 3)[i], -11-(i % 2)*2, .5*(-1)**i)
    [harp(f, m, -9, p) for f, m, p in ((15, 'A3', -.3), (22.5, 'E4', -.1), (30, 'C5', .1), (37.5, 'B4', .3), (45, 'A4', -.2), (60, 'E4', 0), (67.5, 'G4', .2))]; put('rattle', (K('cloth1', semis=3, cut=.6, fade=.3, hp=500), 66, -14, 0, -9)); lo(60, -9); swoosh(75, 3, .7, -14, 0, .6)
    # ------------------------------------------------ 75 the steps: a foot on every beat, anklets
    for i, f in enumerate(range(75, 285, 15)):
        put('chair', (K('footstep0%d' % (i % 5), semis=-2, cut=.18, hp=120), f, -11+.25*i, .12*(-1)**i, -9)); anklet(f, -19+.35*i, 4+i//4)
        if i > 3: [put('chair', (K('footstep0%d' % ((i+j) % 10), semis=r_(-4, 4), cut=.15, hp=200), f+rnd(1.6), -19+.5*i, rnd(.9), -7)) for j in range(min(i-2, 7))]
    [lo(f, -7+.35*i, i) for i, f in enumerate(range(75, 120, 15))]; [tk(f, -12, i) for i, f in enumerate(np.arange(82.5, 120, 7.5))]; beat(120, -4, 16, .4); pad(75, 47, (('cb.sus', 'A1'), ('vc.sus', 'E3'), ('vla.sus', 'C4')), -14, .8, .4); pad(120, 62, (('cb.sus', 'F1'), ('vc.sus', 'C3'), ('vla.sus', 'A3'), ('vln.sus', 'F4')), -13.5, .8, .4)
    bass(120, ((0, 'F1', 5), (8, 'F1', 3), (12, 'G1', 3)), -3); [play('vln.sus', m, f, d-.4, -11, .55, -5, rel=.25, att=.12) for m, f, d in (('E5', 90, 15), ('C5', 105, 15), ('A4', 120, 22), ('B4', 142.5, 7.5), ('C5', 150, 15), ('D5', 165, 15))]
    for f, p in ((95, -.7), (115, .7), (127, -.6), (137, .6)): by(f, -15, -3, p); bell(f, ('A5' if p < 0 else 'C5'), -15, p, 1.)
    [harp(120+7.5*i, m, -10, .3*(-1)**i) for i, m in enumerate(('F4', 'A4', 'C5', 'F5', 'E5', 'C5', 'G4', 'B4'))]; roll(165, 179, -24, -13, 1.875); fill(172.5, 2, -11, 2., 3.75); cymb(180, -10, 1.1)
    # ------------------------------------------------ 180 the whole lane
    hitall(180, 'A1', 'E5', -1, True); beat(180, 0, 16, 1.); beat(240, 1, 12, 1.); timp(180, 'D', -4)
    for a, N_, bs in ((180, ('A2', 'E3', 'A3', 'C4', 'E4', 'A4'), 'A1'), (210, ('F2', 'C3', 'A3', 'C4', 'F4', 'A4'), 'F1'), (240, ('C2', 'G2', 'G3', 'C4', 'E4', 'G4'), 'C2'), (262.5, ('E2', 'B2', 'G#3', 'B3', 'E4', 'G#4'), 'E1')): d = 30 if a < 240 else 22.5; chord(a, d, N_, -12, .15, .3); bass(a, ((0, bs, 4), (4, bs, 2), (6, bs, 2)), 0)
    [play('vla.spic', m, 180+3.75*i, 1.9, -9-(0 if i % 4 == 0 else 3), .7, -11) for i, m in enumerate(('A3', 'E4', 'C4', 'E4')*4+('C4', 'G4', 'E4', 'G4')*2+('B3', 'E4', 'G#4', 'E4'))]
    [(brass(f, d, m, -10), play('vln.sus', midi(m)+12, f, d-.4, -10, .7, -6, rel=.2, att=.08)) for m, f, d in (('E4', 180, 15), ('A4', 195, 15), ('C5', 210, 22.5), ('B4', 232.5, 7.5), ('C5', 240, 15), ('G4', 255, 7.5), ('G#4', 262.5, 22.5))]; people(195, 80, 260, -24, lambda x: x)
    roll(262, 284, -22, -9, 1.5); fill(277.5, 2, -8, 2., 3.75); cymb(285, -7, 1.2); swoosh(284, 5, .7, -8, 0, .6)
    # ------------------------------------------------ 285 the light goes from one pot to the next
    hitall(285, 'A1', 'E5', 0, True); lo(285, 2); crash(285, -4); SC = ('A3', 'B3', 'C#4', 'E4', 'F#4', 'A4', 'B4', 'C#5', 'E5', 'F#5', 'A5', 'B5', 'C#6', 'E6', 'F#6', 'A6')
    for i in range(32): f = 286.5+1.3*i; harp(f, SC[min(i//2+(i % 2)*2, 15)], -9, rnd(.6)); play('glock', midi(SC[min(i//2, 15)])+12, f+.6, 2, -17, .5, -5, 'tone', .3, pan=rnd(.7))
    [lo(f, -4+i, i) for i, f in enumerate((300, 315))]; [hi(f, -6, i) for i, f in enumerate((292.5, 307.5, 318.75, 322.5, 326.25))]; chord(285, 45, ('D2', 'A2', 'F#3', 'A3', 'D4', 'F#4', 'A4'), -12, .3, .5); roll(318, 329, -20, -12, 1.875); cymb(330, -9, .9)
    hitall(330, 'A1', 'A5', 0, True); timp(330, 'D', -3); chord(330, 124, ('A1', 'A2', 'E3', 'C#4', 'E4', 'A4', 'C#5'), -11.5, .1, 1.4); [bell(f, m, -5, p) for f, m, p in ((325, 'A4', -.4), (327.5, 'E5', 0), (330, 'C#5', .4))]; people(331, 45, 260, -23, lambda x: x**1.5)
    [harp(f, m, -8, p) for f, m, p in ((337.5, 'A4', -.3), (345, 'C#5', -.1), (352.5, 'E5', .1), (360, 'A5', .3), (367.5, 'F#5', 0))]; [lo(f, -10, i) for i, f in enumerate((345, 360))]; anklet(345, -18, 6)
    # 375 the question, 390 the button, 420 pressed
    harp(375, 'E4', -6, -.2); harp(375, 'A4', -7, .1); pop(390, 2, -8); marh(390, 'E5', -10); put('click', (K('ui/switch7', cut=.08), 420, -6, 0, -12)); bell(421, 'A5', -11, -.1, 1.); bell(425, 'C#5', -11, .1, 1.4)
    # ------------------------------------------------ 437 down to the last flame, and it is the first one
    swoosh(456, 3, .9, -8, 0, .8); [harp(438+2.2*i, m, -11, .1*i-.4) for i, m in enumerate(('A5', 'F#5', 'E5', 'C#5', 'B4', 'A4', 'E4', 'C4', 'A3'))]; pad(458, 26, (('cb.sus', 'A1'), ('vc.sus', 'A2'), ('vc.sus', 'E3')), -14, .5, .2); drip(468, 0, -12, .4); drip(474, -5, -14, -.4)
def tame(p, top=-2.4):
    """No peak above top dB, measured between the samples too."""
    import soxr; from scipy.ndimage import minimum_filter1d, gaussian_filter1d
    y, sr = sf.read(p); z = np.abs(soxr.resample(y, sr, sr*4)).max(1); z = z[:len(y)*4]; z = np.pad(z, (0, len(y)*4-len(z))).reshape(-1, 4).max(1); g = np.minimum(1., db(top)/np.maximum(z, 1e-6)); g = gaussian_filter1d(minimum_filter1d(g, int(sr*.004)), sr*.0007); sf.write(p, y*g[:, None], sr, subtype='PCM_24')
RIDE = ((0, -4), (74, -3), (120, -1), (179, 0), (180, 2), (284, 2), (285, 1), (330, 2), (375, 0), (437, -1), (480, -4))          # frame, dB
if __name__ == '__main__': from ten.bonalu.edit import END; write(film, END, RIDE); tame(sys.argv[1])
