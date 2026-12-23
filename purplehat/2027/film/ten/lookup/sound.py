"""The sound of "Everyone looks up.": 144 bpm, 2.5 frames to a sixteenth, D. Frame drums, tabla and claps as on the roofs in January, staccato strings that climb, the wind as a high whistle (a wine glass), the hiss of a spool. Then the cut: nothing but wind.
python ten/lookup/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
MB = 'Membranophones/Struck Membranophones/Frame Drum/'
def lo(f, g=0., k=0): VM_('HDrumL_Hit_v3_rr%d_Sum' % (1+k % 2), f, g, .5, -.1)
def mu(f, g=0., k=0): VM_('HDrumL_HitMuted_v3_rr%d_Sum' % (1+k % 2), f, g, .25, -.15)
def hi(f, g=0., k=0): VM_('HDrumS_Hit_v3_rr%d_Sum' % (1+k % 2), f, g, .25, .25)
def tk(f, g=0., k=0): VM_('HDrumS_HitMuted_v2_rr%d_Sum' % (1+k % 2), f, g, .10, .3)
def VM_(n, f, g, cut, pan): put('drum', (hit('/opt/phe/samples/vcsl/'+MB+n+'.wav', cut=cut, fade=cut*.4), f+hum(.05), -3+g, pan, -13))
def beat(a, n=16, g=0., claps=True, full=True):
    """One bar as the street bands play it: three and three and two, the small drum chattering."""
    for i in range(n):
        f = a+2.5*i
        if i in (0, 6, 10): lo(f, g+(0 if i == 0 else -2), i)
        elif i in (3, 14): mu(f, g-2, i)
        if full and i % 2 == 0 or i in (7, 13, 15): (hi if i in (4, 12) else tk)(f, g-(2 if i in (4, 12) else 7), i)
        if claps and i in (4, 12): snap(f, g-1, i); put('drum', (V('Claps/Clap_rr%d' % (1+i % 6)), f+rnd(.08), -5+g, -.15, -8), (V('Claps/Clap_rr%d' % (1+(i+2) % 6), semis=2), f+.25+rnd(.1), -8+g, .3, -6))
    [mput('tabla', T(b, cut=.30, fade=.12), a+2.5*o+hum(.06), -7+g+x, -.2 if b[:3] == 'ghe' else .2, -12) for o, b, x in TAB if o < n]
def whistle(a, b, m, g=-16., pan=.2):
    """The wind over the edge of the roof: a rubbed glass, very high, that swells and goes."""
    x, u = hit('/opt/phe/samples/sp/etc/samples/ambi_glass_rub.flac', semis=m, cut=(b-a)/24., fade=.25, hp=900); n = len(x); e = np.sin(np.linspace(0, math.pi, n))**.8; mput('air', (x*(e if x.ndim == 1 else e[:, None]).astype(np.float32), 0), a, g, pan, -5)
def film():
    band.tempo(2.5); q = 2.5; r = R.r; W = [K('cloth%d' % k, semis=8+s, cut=.05, fade=.03, hp=1800) for k in (1, 2, 3) for s in (0, 3)]
    # ------------------------------------------------ 0 wind up: the spool. It hisses, the chai glass sings
    for f in np.arange(0, 48, .9): put('rattle', (pick(W), f, -15+3*ramp_(f, 0, 46), rnd(.3), -16))
    for i, f in enumerate(np.arange(0, 48, 1.25)): put('click', (V('Woodblock/wood_click_mp', semis=6+.12*i, cut=.03), f, -17+.12*i, .15, -14))
    [play('glock', 'A6', f, 1.4, -21-(i % 3), .5, -8, 'tone', .1, pan=-.4) for i, f in enumerate(np.arange(1.2, 30, 2.5))]
    L = ('D3', 'D3', 'F3', 'D3', 'A3', 'D3', 'C4', 'A3'); [play('vc.spic', L[i % 8], q*i, 1.6, -9+.35*i-(0 if i % 4 == 0 else 3), .75, -12) for i in range(20)]; [play('vla.spic', midi(L[i % 8])+12, q*i, 1.5, -13+.45*i-(0 if i % 4 == 0 else 3), .7, -11) for i in range(8, 20)]
    [lo(f, -5+i*.8, i) for i, f in enumerate((0, 10, 20, 27.5, 30, 35, 40, 45))]; [tk(20+q*i, -13+i*.7, i) for i in range(12)]; [hi(f, -5, i) for i, f in enumerate((40, 42.5, 45, 47.5))]; put('click', (K('metalClick', semis=6, cut=.05), 19, -10, .1, -10)); whoosh(41, .5, -8, 6, 0, tail=.25); swoosh(49.5, 5, .7, -5, 0, .5); cymb(50, -9, 1.)
    # ------------------------------------------------ 50 straight up: the ride
    G_ = (('D2', 'D4', 'F4', 'A4'), ('Bb1', 'D4', 'F4', 'Bb4'), ('C2', 'E4', 'G4', 'C5'))
    hitall(50, 'D2', 'D5', -1); crash(50, -2); beat(50, 12, 0); beat(80, 16, .5); beat(120, 4, 1)
    bass(50, ((0, 'D2', 3), (3, 'D2', 2), (6, 'F2', 2), (8, 'G2', 2), (10, 'A2', 2)), 0); bass(80, ((0, 'Bb1', 3), (3, 'Bb1', 2), (6, 'D2', 2), (8, 'C2', 3), (11, 'C2', 2), (14, 'E2', 2)), 0); bass(120, ((0, 'D2', 2), (2, 'E2', 2)), 1)
    A1 = ('D4', 'A4', 'F4', 'A4', 'D5', 'A4', 'F4', 'A4'); A2 = ('D4', 'Bb4', 'F4', 'Bb4', 'D5', 'Bb4', 'F4', 'Bb4'); A3 = ('E4', 'C5', 'G4', 'C5', 'E5', 'C5', 'G4', 'C5')
    for a, n, S_ in ((50, 12, A1), (80, 8, A2), (100, 8, A3), (120, 4, A1)): arp(a, S_, n, -7+(a-50)/28., 'vln.spic'); arp(a, [midi(m)-12 for m in S_], n, -9+(a-50)/28., 'vla.spic')
    put('rattle', (K('clothBelt', semis=-2, cut=.3, fade=.1), 66.2, 3, 0, -10), (K('cloth3', semis=-3, cut=.5, fade=.2), 66, 4, .1, -9)); slap(66.4, -5, -2); whoosh(67, .25, -5, 0, 0, tail=.2)                    # the washing
    [by(f, -7+g, s, p) for f, g, s, p in ((61, -3, 0, .4), (71, 0, -2, -.3), (77.5, 1, 3, .7), (81, -1, 5, -.6), (86, -2, 1, .3))]; riffle([(76+7*u, .5+rnd(.4), 40.) for u in r.random(46)], -13, 3., 40., 'rattle', -13, W)          # leaves
    for f, p, s in ((97, .3, 4), (106, -.3, 6), (119, .3, 7)): put('rattle', (K('cloth4', semis=6, cut=.45, fade=.2, hp=600), f-3, -3, p, -10), (K('cloth1', semis=9, cut=.3, fade=.15, hp=900), f, -4, -p, -10)); by(f, -8, s, p)
    whistle(56, 136, 12, -13); mar_ = ('D5', 'F5', 'A5', 'D6'); [marh(90+7.5*i, m, -7) for i, m in enumerate(mar_)]; brass(100, 10, 'G4', -9); brass(110, 10, 'A4', -8); brass(120, 10, 'C5', -7); fill(122.5, 3, -10, 2.2, 2.5); whoosh(129.5, .5, -6, 5, 0, tail=.15)
    # ------------------------------------------------ 130 caught up: the kite, the duel
    hitall(130, 'G1', 'D5', 0); crash(130, -2); [put('rattle', (K('cloth%d' % (1+i % 4), semis=5+i % 3, cut=.22, fade=.1, hp=900), f, -2-(i % 3), rnd(.5), -11)) for i, f in enumerate(np.arange(131, 171, 3.1))]
    beat(130, 12, -1, False); beat(160, 4, 0, False); bass(130, ((0, 'G1', 3), (4, 'G1', 2), (8, 'Bb1', 2), (10, 'C2', 2), (12, 'D2', 2), (14, 'F2', 2)), 0); B1 = ('G4', 'D5', 'Bb4', 'D5'); arp(130, B1, 16, -8, 'vla.spic'); [play('vln.spic', m, 135+5*i, 1.6, -6, .85, -10) for i, m in enumerate(('G5', 'F5', 'D5', 'Bb5', 'A5', 'F5', 'D6'))]          # two voices chase each other
    whoosh(142, .4, -5, 2, .8, tail=.35); [by(f, -8, 3+i, .8*(-1)**i) for i, f in enumerate((147, 152, 157, 162))]; [snap(f, -3, i) for i, f in enumerate((140, 150, 160))]; put('click', (K('metalClick', semis=9, cut=.05), 154, -8, 0, -9)); whoosh(171, .5, -6, 4, 0, tail=.1)
    # ------------------------------------------------ 172 the threads sing and saw
    [play('vln.trem', m, 170, 40, g, .6, -8, rel=.03, att=.4) for m, g in (('D6', -11), ('Eb6', -13), ('A5', -11))]; pad(170, 40, (('cb.sus', 'D2'), ('vc.sus', 'A2')), -8, .8, .03)
    for i, f in enumerate(np.arange(172, 210, 2.5)): play('vc.spic', ('D3', 'Eb3')[i % 2], f, 1.8, -3+.35*i, .9, -14); play('vla.spic', ('A3', 'Bb3')[i % 2], f, 1.6, -5+.4*i, .9, -13); mu(f, -7+.5*i, i); put('rattle', (K('cardSlide%d' % (1+i % 4), semis=10+.4*i, cut=.09, fade=.04, hp=1800), f, -9+.3*i, .3*(-1)**i, -13))
    for i, f in enumerate((178, 183, 188, 193, 198, 200.5, 203, 205.5, 208)): pop(f, 12+i, -4+.3*i, .4*(-1)**i); play('vln.pizz' if False else 'marimba', midi('D6')+i, f, 2, -9+.5*i, .9, -8, 'tone', .2, pan=.4*(-1)**i); snap(f, -7+.6*i, i)          # one fibre, and one more
    # ------------------------------------------------ 210 snap. Nothing. Wind
    stop(209.6, 210.2, [(0, 0), (209.7, 0), (210.4, -30), (214, -70)]); slap(210.4, 1, 7); put('chair', (V('Slapstick/slapstick_rr1', cut=.2), 210.4, 3, 0, -3), (K('metalClick', semis=12, cut=.05), 210.4, -2, 0, -6)); chime(210.6, 'D6' if False else 'D5', -13, .2, 1.4)
    swoosh(222, 9, 1., -17, -.4, 1.4); whistle(212, 262, 10, -15, -.2); put('rattle', (K('cloth1', semis=5, cut=.5, fade=.3, hp=700), 219, -13, -.3, -9), (K('cloth3', semis=7, cut=.5, fade=.3, hp=700), 231, -15, -.5, -8))
    # ------------------------------------------------ 240 it rocks down: harp and one violin; the hands come, and with them the drums
    ME = ((240, 'A5', 20), (260, 'F5', 10), (270, 'G5', 10), (280, 'E5', 20), (300, 'C5', 10), (310, 'D5', 10), (320, 'F5', 15), (335, 'G5', 7), (342, 'A5', 8)); [play('vln.sus', m, f, d-.3, -10, .6, -5, rel=.2, att=.08) for f, m, d in ME]
    for a, N_ in ((240, ('D3', 'A3', 'D4', 'F4', 'A4')), (260, ('Bb2', 'F3', 'D4', 'F4', 'Bb4')), (280, ('C3', 'G3', 'C4', 'E4', 'G4')), (300, ('A2', 'E3', 'C4', 'E4', 'A4')), (320, ('Bb2', 'F3', 'Bb3', 'D4', 'F4')), (335, ('C3', 'G3', 'C4', 'E4', 'G4'))): [harp(a+2.5*i, m, -8, -.4+.2*i) for i, m in enumerate(N_)]; bass(a, ((0, N_[0], 5),), -5)
    for i, f in enumerate((246, 269, 292, 315, 334)): put('rattle', (K('cloth%d' % (1+i % 4), semis=4, cut=.6, fade=.3, hp=500), f, -6, .5*(-1)**i, -8)); swoosh(f, 5, .5, -14, .5*(-1)**i, .6)
    [lo(f, -9+i*.6, i) for i, f in enumerate((280, 290, 295, 300, 310, 315, 320, 325, 330, 335, 337.5))]; [tk(300+2.5*i, -15+.7*i, i) for i in range(15)]; [snap(f, -8+i, i) for i, f in enumerate((290, 300, 310, 320, 330))]; people(286, 58, 330, -21, lambda x: x**.6); pad(310, 34, (('vla.trem', 'F4'), ('vln.trem', 'A4'), ('vln.trem', 'C5')), -17, 1.0, .1)
    [marh(270+2.2*i, m, -9) for i, m in enumerate(('D5', 'E5', 'F5', 'G5', 'A5', 'C6', 'D6', 'F6'))]; [mar(292+1.6*i, m, -9) for i, m in enumerate(('A4', 'C5', 'D5', 'E5', 'G5'))]
    stop(337.6, 338.6, [(0, 0), (338, 0), (341, -16), (347, -46)]); [harp(f, m, -10) for f, m in ((340, 'A5'),)]; swoosh(348, 3, .5, -4, 0, .8); whoosh(349, .5, -3, 0, 0, tail=.5); roll(340, 349.5, -20, -7, 1.25); cymb(350, -6, .8)
    # ------------------------------------------------ 350 up again: everybody
    hitall(350, 'G1', 'D5', 1, True); crash(350, 1); beat(350, 12, 1); arp(350, ('G4', 'D5', 'B4', 'D5'), 6, -7, 'vln.spic'); arp(365, ('A4', 'E5', 'C#5', 'E5'), 6, -6, 'vln.spic'); bass(350, ((0, 'G1', 3), (3, 'G1', 2), (6, 'A1', 3), (9, 'A1', 2)), 1); brass(350, 14, 'B4', -7); brass(365, 14, 'C#5', -6); whistle(352, 392, 14, -13)
    for i in range(26): f = 354+1.05*i; put('rattle', (K('cloth%d' % (1+i % 4), semis=6+i % 5, cut=.12, fade=.06, hp=900), f, -7, rnd(.8), -11)); i % 2 == 0 and by(f, -15, 4+i % 6, rnd(.8))
    run(360, 1.25, ('D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6', 'B6'), -8, harp, .3); fill(380-7.5, 3, -9, 2.4, 2.5)
    hitall(380, 'D2', 'A5', 2, True); timp(380, 'D', 2); crash(380, 2); people(381, 62, 620, -18, lambda x: x**1.5); chord(380, 60, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -11, .05, .9); brass(380, 16, 'F#5', -7)
    [dot(f, k, 2) for f, k in ((380, 'D'), (385, 'A'), (390, 'F'))]
    # ------------------------------------------------ the greeting
    beat(400, 16, -5, True, False); bass(390, ((0, 'D2', 8),), -3); bass(410, ((0, 'G1', 4), (4, 'A1', 4), (8, 'B1', 4)), -3); [marh(f, m, -6) for f, m in ((400, 'F#5'), (405, 'A5'), (410, 'D6'), (420, 'B5'), (425, 'A5'), (430, 'F#5'))]; [harp(f, m, -9, p) for f, m, p in ((415, 'D5', -.3), (422.5, 'E5', 0), (435, 'A5', .3), (440, 'D5', -.2))]
    # ------------------------------------------------ 446 the question; 470 the button; 490 it is pressed. The chord rings on
    chord(440, 88, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), -15, 1.2, 1.2); harp(446, 'A4', -5, -.2); harp(446, 'D5', -7, .1); harp(456, 'F#5', -9, .2); pop(470, 5, -5); marh(470, 'D5', -9)
    put('click', (K('ui/switch7', cut=.08), 490, -3, 0, -12), (K('ui/click3', cut=.05), 489.4, -6, 0, -12)); chime(491, 'A5', -7, -.1, 1.2); chime(495, 'D6', -6, .1, 1.6)
    # ------------------------------------------------ 526 down the thread, into the blue, back to the spool
    swoosh(541, 2, .7, -3, 0, .3); whoosh(540, .6, -5, 7, 0, tail=.15); run(526, 1.25, ('D7', 'B6', 'A6', 'F#6', 'E6', 'D6', 'B5', 'A5', 'F#5', 'E5', 'D5', 'A4'), -9, harp, .2); slap(542, -5, 4); lo(542, -2); lo(550, -4)
    for i, f in enumerate(np.arange(542, 560, .9)): put('rattle', (pick(W), f, -14, rnd(.3), -16))
    for f in np.arange(542.5, 560, 1.25): put('click', (V('Woodblock/wood_click_mp', semis=6, cut=.03), f, -17, .15, -14))
    [play('glock', 'A6', f, 1.4, -21, .5, -8, 'tone', .1, pan=-.4) for f in np.arange(546, 560, 2.5)]; [play('vc.spic', ('D3', 'A2')[i % 2], 550+2.5*i, 1.6, -13+i, .7, -12) for i in range(4)]
def tame(p, top=-2.4):
    """No peak above top dB, measured between the samples too: the level dips for a few milliseconds round a spike."""
    import soxr; from scipy.ndimage import minimum_filter1d, gaussian_filter1d
    y, sr = sf.read(p); z = np.abs(soxr.resample(y, sr, sr*4)).max(1); z = z[:len(y)*4]; z = np.pad(z, (0, len(y)*4-len(z))).reshape(-1, 4).max(1); g = np.minimum(1., db(top)/np.maximum(z, 1e-6)); g = gaussian_filter1d(minimum_filter1d(g, int(sr*.004)), sr*.0007); sf.write(p, y*g[:, None], sr, subtype='PCM_24')
def ramp_(f, a, b): return min(1., max(0., (f-a)/(b-a)))
RIDE = ((0, -1), (40, 0), (50, 1), (129, 2), (130, 0), (171, 1), (172, 1.5), (209, 6), (210, 2), (214, 1), (240, -4), (300, 1), (337, 2), (349, 1), (350, 2), (379, 2), (380, 3), (400, 0), (445, -1), (525, -1), (542, 0), (560, -1))          # frame, dB
if __name__ == '__main__': from ten.lookup.edit import END; write(film, END, RIDE); tame(sys.argv[1])
