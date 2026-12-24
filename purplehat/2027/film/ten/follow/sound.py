"""The sound of "Follow your dot.": 120 bpm, 3 frames to a sixteenth, G major. A walking bass is the case, high chimes and a glass are the dot: it asks, it answers. Wheels tick over every joint of the stone, exactly where the case crosses one.
python ten/follow/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.follow import play as p
def wheels(a, b, g=-17., pan=.05):
    """Four twin wheels on polished stone: a soft hiss as strong as the speed, and two ticks for every joint."""
    SRC = [K('cardSlide%d' % k, semis=-7+s, cut=.09, fade=.05, hp=500) for k in (1, 3, 5) for s in (0, 2)]; q = 0.
    for f in np.arange(a, b, .8):
        v = p.at(p.SPEED, f)
        if v > 1.5: put('rattle', (SRC[int(R.r.integers(len(SRC)))], f+rnd(.2), g+6*math.log10(v/10)*1.6, pan+rnd(.1), -18))
    F = np.arange(a, b, .1); y = np.array([p.at(p.P, f)[1] for f in F])/118.
    for i in np.nonzero(np.floor(y[1:]) != np.floor(y[:-1]))[0]:
        f = F[i]; v = max(p.at(p.SPEED, f), 2.); [put('click', (V('Woodblock/wood_click_mp', semis=-9+rnd(1), cut=.04), f+d, g+4+e, pan, -14), (K('chipLay%d' % (1+int(i) % 3), semis=-10, cut=.04), f+d, g+3+e, pan, -14)) for d, e in ((0, 0), (min(15./v, 3.), -3))]
def voice(f, m, g=-5., pan=-.2, long=.9): chime(f, m, g, pan, long); play('glock', midi(m)+12, f, 3, g-7, .8, -5, 'tone', .4, pan=pan)
def hop(f, m, g=-6., pan=-.2): voice(f, m, g, pan, .6); pop(f-3, 9, g-8, pan)
def case(f, st=0, g=-8.): put('rattle', (K('metalLatch', semis=5+st, cut=.12), f, g, .15, -11), (K('metalClick', semis=1+st, cut=.08), f+.8, g-3, .15, -11))          # the handle
def film():
    band.tempo(3.); G7 = ('B3', 'D4', 'F#4', 'A4'); EM = ('B3', 'E4', 'G4', 'D5'); CM = ('C4', 'E4', 'G4', 'B4'); D7 = ('C4', 'F#4', 'A4', 'D5'); AM = ('C4', 'E4', 'A4', 'B4')
    wheels(0, 215, -16); wheels(298, 324, -16); wheels(362, 406, -21); wheels(590, 624, -16)
    # ------------------------------------------------ 0 lost: a large quiet hall, two small looks
    chord(0, 34, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4', 'A4'), -17, .6, .6); bass(0, ((0, 'G1', 3), (3, 'B1', 2)), -5); case(15, -4, -14)
    [play('vc.pizz', m, f, 2.4, g, .7, -9) for f, m, g in ((18, 'D3', -6), (21, 'E3', -7), (30, 'E3', -6), (33, 'D3', -7))]; [snap(f, -13, i) for i, f in enumerate((12, 24))]
    # 36 the dot
    voice(36, 'D5', -2, -.4, 1.3); put('air', swell_(35.4)); case(44, 2, -7); play('vc.pizz', 'G3', 46, 2, -5, .8, -9); hop(48, 'G5', -4, -.35); hop(54, 'B5', -4, -.2); harp(57, 'D6', -9, 0.)
    # ------------------------------------------------ 60 the run
    kick(60, -2); fill(57, 1, -14)
    groove(60, 12, -2, (0, 3, 6, 10), (4,), back=snap, tab=False); bass(60, ((0, 'G1', 3), (2, 'B1', 2), (4, 'D2', 2), (6, 'E2', 2), (8, 'F#2', 2), (10, 'D2', 2))); stabs(60, G7, (3, 6, 10), -10); [voice(f, m, -9, q, .5) for f, m, q in ((69, 'D5', 0), (75, 'G5', .2), (81, 'B5', .4))]; whoosh(88, .35, -7, 0, .1, tail=.2)
    groove(96, 16, -1, (0, 3, 6, 10), (4, 12), back=snap, tab=False); bass(96, ((0, 'C2', 2), (2, 'D2', 2), (4, 'E2', 2), (6, 'F#2', 2), (8, 'G2', 1.8), (9, 'A2', 1.8), (10, 'B2', 1.8), (11, 'C3', 1.8)), 0); stabs(96, CM, (2, 6), -10)
    [hop(f, m, -5, -.5) for f, m in ((100, 'B5'), (103, 'G5'), (106, 'D5'))]; [play('vln.trem', m, 108, 24, -20+4*i, .5, -9, rel=.1, att=.8) for i, m in enumerate(('A4', 'D5'))]; swoosh(126, 4, .7, -7, .1, .4); by(126, -6, 0, .3)
    # 130 the skid; silence; the dot has not moved
    put('rattle', (K('cardSlide4', semis=-2, cut=.45, fade=.25), 128, -1, .2, -9), (K('cloth4', semis=6, cut=.4, fade=.2, hp=900), 129, -5, .2, -9)); stop(133, 134, [(0, 0), (133.4, 0), (136, -12), (141, -46)]); case(138, -5, -6); play('vc.pizz', 'G2', 138, 3, -5, .8, -9); voice(144, 'D5', -9, -.4, .8); play('vc.pizz', 'E3', 147, 1.6, -9, .6, -9); hop(150, 'G5', -5, -.3); hop(155, 'B5', -5, -.1)
    # ------------------------------------------------ 156 everybody: the ballet
    bars = ((156, 12, EM, ((0, 'E2', 2), (2, 'G2', 2), (4, 'B2', 2), (6, 'A2', 2), (8, 'G2', 2), (10, 'E2', 2))), (192, 7, D7, ((0, 'D2', 2), (2, 'F#2', 2), (4, 'A2', 2), (6, 'C3', 1.6))))
    for a, n, st, bs in bars: groove(a, n, 1, (0, 3, 6, 10), (4, 12), tab=True); bass(a, bs, 1); stabs(a, st, tuple(i for i in (3, 6, 10) if i < n), -8)
    arp(156, ('E4', 'B4', 'G4', 'D5'), 12, -11, 'vln.pizz' if False else 'vln.spic'); arp(192, ('F#4', 'C5', 'A4', 'D5'), 7, -10, 'vln.spic')
    L = ('G5', 'A5', 'B5', 'D6', 'B5', 'G5', 'E5', 'F#5', 'A5', 'D6'); [voice(162+4.5*i, m, -8+(i % 2), .6*(-1)**i, .5) for i, m in enumerate(L)]; [by(f, -10, 2+i, .7*(-1)**i) for i, f in enumerate((160, 168, 177, 186, 195, 203))]; wh = [K('cardSlide%d' % k, semis=-5, cut=.12, fade=.06, hp=500) for k in (1, 2, 4)]; [put('rattle', (pick(wh), f, -17, rnd(.8), -14)) for f in np.arange(158, 212, 1.3)]
    # ------------------------------------------------ 214 coffee. Full stop
    stop(213, 214.4, [(0, 0), (213.4, 0), (216, -14), (222, -40)]); case(219, 0, -6); play('vc.pizz', 'G3', 220, 2, -5, .8, -9); play('vc.pizz', 'D4', 222, 2, -6, .8, -9); voice(226, 'A5', -8, -.5, .5); [run(228, 1.5, ('A5', 'G5', 'E5', 'D5'), -10, voice)]
    [put('air', (K('cloth%d' % (1+i), semis=7, cut=.5, fade=.3, hp=1800), f, -13, .4, -9)) for i, f in enumerate((216, 232, 246))]; [play('glock', m, f, 1.2, -19, .5, -7, 'tone', .15, pan=.5) for f, m in ((233, 'E6'), (241, 'A6'), (249, 'E6'))]          # steam, cups
    [snap(f, -10, i) for i, f in enumerate((228, 240, 252))]; [hop(f, m, -5+i*.6, -.3) for i, (f, m) in enumerate(((243, 'D5'), (247, 'E5'), (250, 'G5'), (253, 'A5')))]; [play('vc.pizz', m, f, 1.6, -9, .6, -9) for f, m in ((236, 'D3'), (245, 'E3'))]; voice(259, 'B5', -7, 0, .6)
    [put('rattle', (K('cardSlide%d' % (1+i % 5), semis=-9, cut=.14, fade=.08), 251+1.2*i, -11+.5*i, -.5+.05*i, -11)) for i in range(11)]; put('chair', (K('chipLay3', semis=-8, cut=.10), 264, -1, -.1, -9), (V('Woodblock/wood_click_mp', semis=-7, cut=.08), 264, -3, -.1, -9)); hitall(264, 'C2', 'G4', -7); voice(264, 'E6', -4, -.1, 1.4)
    groove(264, 12, -5, (0, 6), (4,), back=snap, tab=False); bass(264, ((0, 'C2', 3), (4, 'E2', 3), (8, 'G2', 3)), -1); stabs(264, CM, (3, 6, 10), -11); [put('rattle', (K('cardSlide2', semis=-6, cut=.2, fade=.1), f, -13, 0, -11)) for f in (278, 281, 284, 287)]; [mar(f, m, -7) for f, m in ((276, 'G4'), (279, 'A4'), (282, 'B4'), (285, 'D5'))]; put('chair', (K('chipLay3', semis=-3, cut=.08), 289, -5, .1, -9)); case(294, 3, -10); marh(294, 'G5', -5); marh(299, 'B5', -5); [voice(f, m, -7, -.2, .4) for f, m in ((291, 'D6'), (294, 'B5'), (297, 'G5'))]
    # ------------------------------------------------ 300 off, and up
    groove(300, 8, 0, (0, 3, 6), (4,), back=snap, tab=False); bass(300, ((0, 'A1', 2), (2, 'B1', 2), (4, 'C2', 2), (6, 'D2', 2))); stabs(300, AM, (3, 6), -9); whoosh(312, .4, -9, 2, 0, tail=.2)
    [put('chair', (K('metalClick', semis=-8, cut=.07), 322+4.706*i, -15, .1, -10), (V('Cajon/Cajon_hit3_mp_rr%d' % (1+i % 2), semis=-5, cut=.08), 322+4.706*i, -17, .1, -10)) for i in range(9)]; UPS = ('G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F#5', 'G5'); bass(324, tuple((2*i, m, 1.8) for i, m in enumerate(('G1', 'A1', 'B1', 'C2', 'D2', 'E2'))), 0); [mar(324+3*i, m, -8+.4*i) for i, m in enumerate(UPS)]; [hop(f, m, -5) for f, m in ((331, 'B5'), (346, 'D6'), (361, 'G6'))]; [snap(f, -7, i) for i, f in enumerate((324, 336, 348))]; [kick(f, -5) for f in (324, 336, 348)]; pad(324, 38, (('vla.trem', 'B3'), ('vln.trem', 'D4'), ('vln.trem', 'G4')), -18, .9, .2); swoosh(362, 0, .6, -9, 0, .5)
    # ------------------------------------------------ 364 the theatre: soft floor, warm
    groove(360, 14, -3, (0, 6, 10), (4, 12), back=snap, tab=False); bass(360, ((0, 'E2', 2), (2, 'D2', 2), (4, 'C2', 2), (6, 'B1', 2), (8, 'A1', 2), (10, 'B1', 2), (12, 'C2', 2), (14, 'D2', 1.6)), 0); chord(362, 44, ('E2', 'B2', 'G3', 'B3', 'D4', 'F#4'), -14, .4, .4); [voice(f, m, -9, -.1, .4) for f, m in ((372, 'G5'), (378, 'F#5'), (384, 'E5'), (390, 'D5'))]; fill(399, 3, -14, 2, 3.)
    put('chair', (K('bookPlace1', semis=-6, cut=.2), 402, -3, -.3, -9), (K('cloth2', semis=-3, cut=.3), 398, -8, -.3, -9))
    hitall(408, 'G1', 'D5', -4, True); [voice(f, m, -2, -.2, 1.6) for f, m in ((408, 'G5'), (411, 'B5'), (414, 'D6'))]; chord(408, 58, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4', 'A4'), -14, .1, .9); case(414, 2, -9); [play('vc.pizz', m, f, 2, -8, .7, -9) for f, m in ((420, 'D3'), (423, 'G3'))]; [harp(f, m, -11, q) for f, m, q in ((426, 'B4', -.2), (432, 'D5', 0), (438, 'F#5', .2))]
    [play('glock', 'D6', f, 1, -20, .5, -7, 'tone', .1) for f in (420, 432, 444, 456)]; case(447, -3, -11)                                                       # the clock has time
    [play('vc.pizz', m, f, 3, -9, .6, -7) for f, m in ((444, 'G3'), (450, 'E3'), (456, 'D3'))]; put('click', (K('ui/switch7', semis=-6, cut=.10), 440, -7, 0, -4)); swoosh(479, -2, .9, -6, 0, .5); [play('vln.trem', m, 462, 18, -19, .5, -7, rel=.05, att=.6) for m in ('D5', 'A5')]
    # ------------------------------------------------ 480 the ways are drawn
    kick(480, -3); bass(480, ((0, 'C2', 6),), -2); chord(480, 24, ('C2', 'C3', 'G3', 'B3', 'E4', 'G4'), -13, .3, .3); chord(504, 86, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4', 'A4'), -13, .5, 1.); run(486, 1.6, ('G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5', 'D6', 'E6', 'G6'), -8, harp, .3); [put('air', (K('cardSlide%d' % (1+i), semis=9, cut=.35, fade=.2, hp=1800), 486+4*i, -14, .5*(-1)**i, -8)) for i in range(5)]
    [voice(f, m, -2, q, 1.6) for f, m, q in ((510, 'D5', -.4), (513, 'G5', 0), (516, 'B5', .4))]; bass(516, ((0, 'G1', 9),), -2); kick(516, -4)
    harp(528, 'B4', -5, -.2); harp(528, 'D5', -7, .1); harp(535, 'G5', -8, .2); pop(544, 5, -5); marh(544, 'D5', -9); put('click', (K('ui/switch7', cut=.08), 564, -3, 0, -12), (K('ui/click3', cut=.05), 563.4, -6, 0, -12)); voice(565, 'D6', -7, -.1, .9); voice(568.5, 'G6', -6, .1, 1.4)
    # ------------------------------------------------ 584 it gets light
    roll(580, 600, -24, -13, 1.2); chord(588, 34, ('C2', 'C3', 'G3', 'C4', 'E4', 'G4', 'D5'), -13, .8, .4); run(588, 2.4, ('G4', 'B4', 'C5', 'E5', 'G5', 'B5', 'D6'), -10, harp, .3); whoosh(606, .8, -6, 0, 0, tail=.4); bass(600, ((0, 'C2', 3), (4, 'D2', 3)), -3); [snap(f, -12, i) for i, f in enumerate((600, 612))]
def tame(p, top=-2.4):
    """No peak above top dB, measured between the samples too: the level dips for a few milliseconds round a spike."""
    import soxr; from scipy.ndimage import minimum_filter1d, gaussian_filter1d
    y, sr = sf.read(p); z = np.abs(soxr.resample(y, sr, sr*4)).max(1); z = z[:len(y)*4]; z = np.pad(z, (0, len(y)*4-len(z))).reshape(-1, 4).max(1); g = np.minimum(1., db(top)/np.maximum(z, 1e-6)); g = gaussian_filter1d(minimum_filter1d(g, int(sr*.004)), sr*.0007); sf.write(p, y*g[:, None], sr, subtype='PCM_24')
def swell_(f): return swell(PI+'ambi_glass_rub.flac', .5, .7, 5), f, -14, -.4, -6
RIDE = ((0, 1), (58, 0), (60, 0), (130, 0), (140, 2), (155, 1), (156, 0), (212, 0), (220, 3), (262, 2), (264, 0), (300, 0), (440, 1), (480, 0), (560, 0), (600, 0), (624, 1))
if __name__ == '__main__': from ten.follow.edit import END; write(film, END, RIDE); tame(sys.argv[1], -4.6)
