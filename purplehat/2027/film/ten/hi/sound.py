"""The sound of "Hi.": 111 beats a minute, 3.25 frames to a sixteenth, A major. Pizzicato, marimba, hand chimes; the drum kit is paper. Keys like presses, a badge in three pulls, a stage, a map in eight folds, a slurp.
python ten/hi/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
Q = 3.25; E8 = 6.5
def flap(f, g=0., st=0, pan=0., k=0): put('cards', (K('cardPlace%d' % (1+k % 4), semis=st, cut=.10), f, g, pan, -11), (K('bookFlip%d' % (1+k % 3), semis=4+st, cut=.16, fade=.08, hp=300), f-.5, g-5, pan, -13))
def slide(f, d, g=0., st=0, pan=0., k=0): put('cards', (K('cardSlide%d' % (1+k % 8), semis=st, cut=d/24, fade=.05), f, g, pan, -13))
def press_(f, g=0.):
    """A key comes down like a heavy machine."""
    put('drum', (V('Cajon/Cajon_hit1_fff_rr1', semis=-4, cut=.28), f, g, 0, -9), (P('BDrumNewhit_v6_rr1_Sum', cut=.35), f, g+1, 0, -11)); put('chair', (K('metalLatch', semis=-6), f, g-3, .1, -8), (K('bookPlace1', semis=-5), f, g-2, 0, -9), (K('metalPot3', semis=3, cut=.5, fade=.3), f+.8, g-15, -.4, -5)); put('click', (K('metalClick', semis=-3, cut=.08), f+3.4, g-12, .1, -10))
def ring_(f, m, g=-12.): play('glock', m, f+1.2, 8, g, .5, -4, 'tone', .6, pan=-.4)
def paper_kit(a, n=16, g=0.):
    """The drum kit, folded out of paper: a slap, a flick, a rustle."""
    for i in range(n):
        f = a+Q*i
        if i in (0, 6, 8, 11): put('cards', (K('bookPlace%d' % (1+i % 3), semis=-4, cut=.12), f, -6+g-(0 if i in (0, 8) else 2), 0, -15)); put('drum', (V('Cajon/Cajon_hit3_mp_rr1', semis=-3, cut=.12), f, -9+g, 0, -14))
        if i in (4, 12): put('cards', (K('cardPlace1', semis=-1, cut=.10), f, -3+g, .1, -10), (K('bookClose', semis=5, cut=.10), f, -8+g, -.1, -11)); snap(f, -8+g, i)
        mput('hat', K('cardPlace%d' % (2+i % 3), semis=9, cut=.03, hp=2500), f+rnd(.05), -13+g+(3 if i % 4 == 2 else 0), .3*(-1)**i, -16)
def pz(a, N_, g=-4., st=Q): [play('vla.pizz' if midi(m) < 67 else 'vln.pizz', m, a+st*i, 2.2, g, .8, -9) for i, m in enumerate(N_) if m]
def film():
    band.tempo(Q); r = R.r
    # 0 the table in the morning: two keys, a pause, send
    harp(0, 'E5', -11, -.2); put('rattle', (K('cloth1', semis=5, cut=.3, fade=.2, hp=900), 5, -20, .2, -12))
    press_(6, 0); ring_(6, 'A6'); press_(13, 0); ring_(13, 'C#7'); [play('cb.pizz', 'A1', f, 6, -3, .9, -14) for f in (6, 13)]
    [marh(f, m, -6) for f, m in ((18, 'A4'), (20.5, 'C#5'), (23, 'B4'), (26, 'E5'), (31, 'A5'))]; [snap(f, -12, i) for i, f in enumerate((26, 32.5))]; hat(35.7, -14)
    press_(39, 3); ring_(39, 'E7', -9); play('cb.pizz', 'A1', 39, 8, 0, 1., -12); put('air', (S('perc_swoosh', semis=6), 40, -8, .3, -12)); run(41, 1.6, ('A4', 'C#5', 'E5', 'A5', 'C#6', 'E6'), -8, harp, .5); bass(52, ((0, 'F#1', 3), (4, 'E1', 3)), -4); pz(58.5, ('A4', None, 'C#5', 'E5'), -8); snap(65, -10, 1); whoosh(75, .5, -9, 4, .2, tail=.3); fill(71.5, 2, -16, 2)
    # 78 the badge: brrt, brrt, brrt
    for k, f in enumerate((78, 91, 104)):
        [put('rattle', (V('Guiro/Guiro_Fast_rr1_Mid', semis=3+2*k, off=.05*(i % 4), cut=.03, fade=.02, hp=700), f+.42*i, -4-.15*abs(i-6), .1*(-1)**i, -14), (K('cardFan2', semis=2+2*k, off=.3+.05*(i % 5), cut=.025, fade=.02, hp=900), f+.42*i+.2, -7, 0, -14)) for i in range(13)]; put('click', (K('ui/switch7', semis=-2+k, cut=.08), f+5.6, -3, 0, -9)); play('cb.pizz', ('A1', 'C#2', 'E2')[k], f, 3, -2, .9, -14); mar(f+5.6, ('E5', 'A5', 'C#6')[k], -4); snap(f+6.5, -7, k)
    paper_kit(104, 16, -2); bass(104, ((0, 'A1', 3), (3, 'A1', 2), (6, 'C#2', 3), (8, 'D2', 3), (12, 'E2', 3)), -3); pz(110.5, ('C#5', None, 'E5', 'A5', None, 'E5', 'F#5', None, 'E5', None, 'C#5', 'B4'), -6); chime(112, 'A5', -8, -.2); chime(117, 'E5', -7, .2)
    put('rattle', (K('clothBelt2', semis=5, cut=.7, fade=.2), 115, -10, -.4, -12), (K('cloth3', semis=4, cut=.4, fade=.15), 128, -11, .4, -12)); slide(141, 12, -8, -4, 0, 2); whoosh(155, .5, -7, 1, 0, tail=.1)
    # 156 the stage gets up
    put('rattle', (K('cloth2', semis=-3, cut=.5, fade=.2), 156, -6, 0, -10)); put('drum', (V('Cajon/Cajon_hit3_mp_rr2', semis=-8, cut=.3), 156, -5, 0, -8)); pad(158, 23, (('vla.trem', 'E4'), ('vln.trem', 'A4'), ('vln.trem', 'C#5')), -17, .7, .05)
    slide(161, 14, -3, -6, -.2, 0); slide(166, 14, -3, -4, .2, 4); put('chair', (K('creak2', semis=6, cut=.5, fade=.2), 164, -12, -.3, -9)); run(163, 2.4, ('A3', 'C#4', 'E4', 'F#4', 'A4', 'B4', 'C#5'), -8, up=.5); slap(182, 1, -2); hitall(182, 'A1', 'C#5', -2); timp(182, 'A', 0); flap(185, -2, -2, 0, 1); whoosh(193, .4, -12, 6, 0, tail=.3)
    [(put('click', (K('ui/switch%d' % (3+i), semis=-2+i, cut=.07), f, -3, .4*(i-1), -9)), chime(f, m, -6, .4*(i-1), 1.)) for i, (f, m) in enumerate(((190, 'A5'), (193, 'C#6'), (196, 'E6')))]
    paper_kit(182, 16, 0); paper_kit(234, 6, -3); bass(182, ((0, 'A1', 4), (3, 'A1', 2), (6, 'E2', 3), (8, 'F#1', 4), (11, 'F#1', 2), (14, 'C#2', 2)), -1); bass(234, ((0, 'D2', 4), (3, 'D2', 2), (6, 'E2', 2)), -2)
    SC = ('A4', 'B4', 'C#5', 'E5', 'F#5', 'A5', 'B5', 'C#6', 'E6')                          # the chairs: one wave
    for rr in range(4):
        for c in range(8):
            if rr == 3 and c == 3: continue
            f = 156+34+7*rr+.55*abs(c-3.5)+3.6+.3*(c % 3); flap(f, -10+rr, -3+rr+c % 3, .12*(c-3.5), c); c % 2 == 0 and mar(f, SC[min(8, rr*2+c//2)], -9+rr)
    flap(225, 1, 5, 0, 2); chime(225, 'A5', -2, 0, 1.6); chime(226.5, 'C#6', -6, .2, 1.4); [marh(f, m, -6) for f, m in ((216, 'E5'), (221, 'A5'))]; whoosh(254, .5, -5, 3, 0, tail=.15); by(246, -10, 4, -.4); fill(253.5, 2, -14, 2)
    # 260 the map: eight folds on the eighths, and the walls
    paper_kit(260, 32, 0); bass(260, ((0, 'D2', 4), (3, 'D2', 2), (6, 'F#2', 3), (8, 'A1', 4), (11, 'C#2', 2), (14, 'E2', 2), (16, 'B1', 4), (19, 'D2', 2), (22, 'F#2', 2), (24, 'E2', 4), (27, 'E2', 2), (30, 'G#2', 2)), 0)
    for k in range(8): f = 263+E8*k; flap(f, 1, -2+k, .3*(-1)**k, k); slide(f-4, 5, -8, k, .3*(-1)**k, k); [flap(f+5+j*.8, -7, 5+k+j, .4*(-1)**j, j) for j in range(2)]; marh(f, ('D5', 'F#5', 'A5', 'B5', 'A5', 'C#6', 'D6', 'E6')[k], -5)
    for i in range(10): f = 289.25+E8*i+4; put('cards', (K('cardPlace%d' % (1+i % 4), semis=6, cut=.05), f, -4, .1*(-1)**i, -10)); play('vc.pizz', ('A3', 'C#4', 'E4', 'C#4', 'F#4', 'E4', 'D4', 'B3', 'C#4', 'A3')[i], f, 2, -4, .85, -11); i % 2 and snap(f, -9, i)
    pz(312, (None, 'A5', 'G#5', 'E5', None, 'F#5', 'E5', None, 'D5', None, 'E5', 'F#5'), -7); by(322, -14, 2, -.5); whoosh(317, .2, -14, 6, -.3, tail=.2)
    put('chair', (K('chop', semis=7, cut=.08), 341, -5, .2, -9)); chime(343, 'E6', -7, .2, 1.); slap(351, -5, 6); marh(351, 'A5', -3); harp(354, 'C#6', -7); harp(357, 'E6', -8)
    # 364 the dart
    [flap(364+2.2*i, -5+i, 1+2*i, .3*(-1)**i, i) for i in range(4)]; pad(366, 10, (('vln.trem', 'E5'), ('vln.trem', 'G#5')), -17, .2, .05); whoosh(377, .25, -3, 7, 0, tail=.6); put('air', (S('perc_swoosh', semis=4), 377, -4, .3, -10)); run(377, 1.3, ('A4', 'B4', 'C#5', 'E5', 'F#5', 'A5', 'B5', 'C#6', 'E6', 'A6'), -7, harp, .3)
    put('cards', (K('bookOpen', semis=2, cut=.4, fade=.15), 389, 0, 0, -8)); flap(390, 0, 0); chord(390, 48, ('A1', 'A2', 'E3', 'C#4', 'E4', 'A4', 'E5'), -13, .15, .5); [chime(f, m, g, p, 1.8) for f, m, g, p in ((390, 'A5', -2, -.2), (396.5, 'E5', -5, .2), (403, 'C#6', -5, 0))]; cymb(390, -14, .4)
    [(put('rattle', (K('cardSlide%d' % (3+i), semis=-5+i, cut=.34, fade=.16), f, -11, p, -9)), mar(f+3, m, -8)) for i, (f, p, m) in enumerate(((399, -.5, 'C#5'), (408, .5, 'B4'), (417, -.4, 'A4')))]; [harp(f, m, -10, p) for f, m, p in ((409.5, 'F#5', .2), (416, 'E5', -.2), (422.5, 'C#5', .1))]
    flap(427, 0, -4, .2, 1); put('click', (K('metalClick', semis=4, cut=.12), 428, -8, .3, -8)); play('cb.pizz', 'A1', 427, 8, -4, .8, -10); chime(427.3, 'A4', -8, .1, 2.)
    # 442 nothing. A glass goes up, a slurp, and it stands again
    put('click', (K('metalPot3', semis=9, cut=.12, fade=.08), 466, -15, -.4, -8)); put('rattle', (K('cloth1', semis=2, cut=.35, fade=.2, hp=500), 465, -19, -.4, -10))
    src = [K('cardSlide%d' % k, semis=10+s, off=.05*k, cut=.045, fade=.03, hp=1300) for k in (1, 3, 5, 7) for s in (0, 3)]; riffle([(478+10*u, -.35, 60.) for u in np.linspace(0, 1, 46)], -4, 9., 60., 'slurp', -14, src); put('air', (swell(PI+'ambi_swoosh.flac', .42, .03, 13, hp=1500), 488, -11, -.35, -14)); pop(488.6, 9, -10, -.35)
    for f, m in ((481, 'E4'), (485, 'A4'), (488, 'A4'), (490, 'G#4'), (496, 'C#5')): play('vln.pizz', m, f, 4, -7, .7, -8)
    put('chair', (K('metalPot3', semis=7, cut=.22, fade=.15), 506, -7, -.35, -7), (K('bookPlace1', semis=4, cut=.12), 506, -5, -.35, -10)); play('glock', 'A6', 506, 5, -15, .5, -5, 'tone', .5, pan=-.35)
    # 520 all of it, at once
    put('cards', (K('cardShuffle', semis=0, cut=.7, fade=.1), 520, 0, 0, -11), (K('cardFan1', semis=-3, cut=.5, fade=.1), 521, -2, -.4, -11), (K('cardFan2', semis=-1, cut=.5, fade=.1), 523, -2, .4, -11)); riffle([(520+12.5*u**.7, rnd(.9), 50.) for u in r.random(170)], -5, 7., 50., 'cards', -12); whoosh(532.6, .5, -3, 0, 0, tail=.05); roll(521, 533, -22, -11, 1.625); run(520, 1.2, ('A3', 'B3', 'C#4', 'E4', 'F#4', 'A4', 'B4', 'C#5', 'E5', 'F#5'), -8, up=.4)
    slap(533, 2, 0); hitall(533, 'A1', 'E5', 0); timp(533, 'A', 1); crash(533, -4); chord(533, 60, ('A1', 'A2', 'E3', 'C#4', 'E4', 'A4', 'C#5'), -12, .05, .8); [chime(f, m, g, p, 2.) for f, m, g, p in ((536, 'A5', -2, -.3), (539.25, 'C#6', -3, 0), (542.5, 'E6', -4, .3))]
    for f, m in ((542, 'E4'), (547, 'A4'), (550, 'G#4'), (553, 'A4')): play('vln.pizz', m, f, 4, -6, .75, -9)
    for a, L in ((559, ('A4', None, 'C#5', 'E5', None, 'F#5', 'E5', None)), (585, ('D5', None, 'F#5', 'A5', None, 'B5', 'A5', None)), (611, ('C#5', None, 'E5', 'A5', None, 'G#5', 'E5', None))): [mar(a+Q*i, m, -8) for i, m in enumerate(L) if m]
    bass(559, ((0, 'F#1', 6), (8, 'D2', 6), (16, 'A1', 6), (24, 'E2', 4)), -3); [snap(f, -9, i) for i, f in enumerate((565.5, 578.5, 591.5, 604.5, 617.5, 630.5))]; chord(594, 48, ('D2', 'D3', 'A3', 'F#4', 'A4', 'C#5', 'E5'), -15, .5, .5); [chime(f, m, -8, p, 1.6) for f, m, p in ((594, 'D5', -.2), (600.5, 'F#5', .1), (608, 'A5', .3))]
    # 620 who answers when they say hi? 650: the button is pressed, two notes go out
    chord(642, 54, ('A1', 'A2', 'E3', 'C#4', 'F#4', 'A4', 'C#5'), -15, .5, .8); [harp(620+d, m, -8, p) for d, m, p in ((0, 'E5', -.3), (3, 'A5', -.1), (8, 'F#5', .1), (11, 'C#5', .3))]; pop(638, 7, -6); mar(638, 'A5', -8); put('click', (K('ui/switch7', cut=.08), 650, -2, 0, -10), (K('metalClick', semis=7, cut=.06), 650, -12, .1, -10)); chime(652, 'E6', -7, -.15, .9); chime(655, 'A6', -5, .15, 1.2)
    [mar(663+Q*i, m, -10) for i, m in enumerate(('A4', None, 'C#5', 'E5', None, 'F#5', 'E5', None)) if m]; play('cb.pizz', 'D2', 663, 6, -5, .8, -12); play('cb.pizz', 'E2', 676, 6, -5, .8, -12); snap(669.5, -11, 1); snap(682.5, -11, 2)
    # 691 it lies down and goes home; the finger comes back
    S_ = 52; flap(646+S_, 0, -3); slide(648+S_, 13, -4, 0, 0, 5); put('click', (K('ui/switch7', semis=-4, cut=.08), 661+S_, -4, 0, -9)); [mar(f+S_, m, -8) for f, m in ((650, 'E5'), (653.25, 'C#5'), (656.5, 'B4'), (661, 'A4'))]; play('cb.pizz', 'E2', 650+S_, 5, -5, .8, -12); harp(669.5+S_, 'C#5', -13, .1); snap(663+S_, -13, 0)
RIDE = ((0, -1), (12, 0), (52, 1), (78, 1), (155, 1), (182, 2), (258, 1), (260, 1), (362, 1), (390, 1), (440, -2), (445, -5), (518, -4), (520, 2), (533, 2.5), (560, 0), (692, -2), (728, -1))
if __name__ == '__main__':
    from ten.hi.edit import END; write(film, END, RIDE, gains=dict(cards=2, rattle=2, slurp=3))
    import subprocess; o = sys.argv[1]          # a last soft ceiling, so that the encoded film also stays below -1 dB
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-af', 'aresample=192000,alimiter=limit=0.79:attack=2:release=40:level=false:latency=true,aresample=48000', '-c:a', 'pcm_s24le', o+'.wav'], check=True); os.replace(o+'.wav', o)
