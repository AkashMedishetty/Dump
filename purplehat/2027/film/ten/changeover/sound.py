"""The sound of "Same room, 15 minutes later.": 144 beats a minute, B flat major, a small swing band in a hurry. Every chair, table, cloth and plate is heard when it lands. Then nothing. One fork.
python ten/changeover/sound.py <out.wav>"""
import os, sys, math; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
_m = band.midi
def midi(m): return m if isinstance(m, (int, float)) else _m(m)
band.midi = band.R.midi = midi
SW = 6.7                                                                                   # the swung eighth
def az(x, y): return math.degrees(math.atan2(y, x)) % 360
def ride(a, n, g=-9.): [(hat(a+10*i, g+(2 if i % 2 else 0)), i % 2 and hat(a+10*i+SW, g-2)) for i in range(n)]
def walk(a, L, g=0.): [(play('cb.pizz', m, a+10*i, 8.5, g, .9, -16), play('vc.pizz', midi(m)+12, a+10*i, 6, g-3, .8, -14)) for i, m in enumerate(L)]
def comp_(a, N_, at_, g=-7.): [keys(a+f, N_, 2.6, g-(0 if i == 0 else 1.5)) for i, f in enumerate(at_)]
BB, EB, F7, GM = ('D4', 'F4', 'G4', 'C5'), ('D4', 'F4', 'G4', 'Bb4'), ('Eb4', 'G4', 'A4', 'D5'), ('Bb3', 'D4', 'F4', 'A4')
def clap_(f, g=0., st=0): put('chair', (K('bookPlace1', semis=-5+st), f, -1+g, rnd(.6), -8), (V('Cajon/Cajon_hit1_fff_rr1', semis=-6+st, cut=.2), f, -4+g, rnd(.5), -9), (V('Slapstick/slapstick_rr2', semis=-6+st, cut=.12), f, -7+g, rnd(.5), -8))
def ting(f, m, g=-14.): play('glock', m, f, 3, g, .7, -5, 'tone', .3, pan=rnd(.8)); put('rattle', (K('metalClick', semis=9+rnd(3), cut=.05), f, g-1, rnd(.8), -9))
def film():
    band.tempo(2.5); r = R.r
    # ------------------------------------------------ 0 the cup
    put('air', (S('ambi_dark_woosh', semis=2, cut=1.6, fade=.8), 0, -30, 0, -10)); keys(0, ('Bb2', 'F3', 'D4', 'G4'), 18, -9, .5, -6); [harp(f, m, -12, p) for f, m, p in ((20, 'F4', -.3), (26.7, 'G4', 0), (30, 'Bb4', .3))]; put('rattle', (K('doorClose_1', semis=-5), 36, 2, -.4, -5), (K('doorClose_3', semis=-7), 38.5, 3, .4, -5)); people(0, 34, 60, -30, lambda x: x)
    [snap(f, -8, i) for i, f in enumerate((40, 50))]; run(52, 2.2, ('F4', 'G4', 'A4', 'Bb4'), -8)
    # ------------------------------------------------ 60 off it goes
    B = ((60, ('Bb1', 'D2', 'F2', 'G2'), BB), (100, ('Eb2', 'G2', 'A2', 'F2'), EB), (140, ('Bb1', 'D2', 'Eb2', 'E2'), BB), (180, ('F2', 'A2', 'C3', 'A2'), F7), (220, ('G1', 'Bb1', 'D2', 'F2'), GM), (260, ('Eb2', 'E2', 'F2', 'F#2'), EB), (300, ('F2', 'A2'), F7))
    for i, (a, L, N_) in enumerate(B):
        g = -4+.8*i; n = len(L); walk(a, L, g+2); ride(a, n, -11+g); comp_(a, N_, ((SW, 26.7) if i % 2 == 0 else (0, 16.7))[:2 if n > 2 else 1], -5+g); [kick(a+10*k, -9+g) for k in range(0, n, 2)]; [snare(a+10*k, -10+g, k) for k in range(1, n, 2)]
        if i > 1: [play('vln.spic', m, a+f, 1.8, -10+g, .75, -9) for f, m in ((0, N_[2]), (SW, N_[3]), (10, N_[1]), (16.7, N_[3]))]
    [brass(a, d, m, g) for a, d, m, g in ((140, 6, 'F4', -9), (146.7, 9, 'Bb4', -9), (160, 6, 'D5', -9), (180, 6, 'C5', -8), (186.7, 12, 'A4', -8), (206.7, 10, 'F4', -9), (220, 6, 'G4', -7), (226.7, 6, 'Bb4', -7), (233, 6, 'D5', -7), (240, 17, 'F5', -7), (260, 6, 'G5', -6), (266.7, 6, 'F5', -6), (273, 6, 'Eb5', -6), (280, 6, 'D5', -6), (286.7, 12, 'Bb4', -6), (300, 6, 'C5', -5), (306.7, 6, 'D5', -5), (313, 5, 'Eb5', -4))]
    # chairs: a wave of clacks, then they slide; tables: rumble and clap; cloths; plates
    for i in range(76): f = 63+82*(i/76)**.95; put('chair', (K('metalClick', semis=-6+rnd(3), cut=.07), f, -11+rnd(2), rnd(.9), -9), (V('Slapstick/slapstick_rr%d' % (1+i % 2), semis=-2+rnd(3), cut=.06), f+.8, -10+rnd(2), rnd(.9), -9))
    [put('rattle', (K('cardSlide%d' % (1+i % 4), semis=-9, cut=.5, fade=.2), 70+9*i, -8, .6*(-1)**i, -9)) for i in range(9)]
    for i, f in enumerate((116, 121, 128, 134, 141, 147, 153, 160, 166, 172, 178, 184)): clap_(f, -3, i % 4); put('drum', (S('drum_roll', semis=-9, cut=.7, fade=.3), f-15, -15, rnd(.5), -12)) if i % 2 == 0 else None
    [(whoosh(f, .5, -13, -6, .6*(-1)**i, tail=.2), put('rattle', (K('cloth%d' % (1+i % 4), semis=-4, cut=.6, fade=.2), f, -3, .5*(-1)**i, -9))) for i, f in enumerate((184, 193, 202, 211, 220, 229, 238, 248, 257))]
    N = ('Bb5', 'D6', 'F6', 'G6', 'A6', 'C7'); [ting(246+74*u**.85, N[int(r.integers(6))], -17+4*u) for u in np.sort(r.random(120))]; riffle([(246+72*u, rnd(.9), 50.) for u in r.random(150)], -15, 4., 50., 'cards', -13)
    put('rattle', (K('doorOpen_2', semis=-9, cut=1.3, fade=.4), 279, -3, 0, -6)); [chime(262+9*i, m, -13, .5*(-1)**i, 1.) for i, m in enumerate(('F5', 'A5', 'Bb5', 'D6', 'F6', 'A6'))]; swoosh(312, 5, .5, -9, 0, .2); fill(310, 4, -8, 2., 2.4)
    # ------------------------------------------------ 320 everything stands
    hitall(320, 'Bb1', 'Bb5', 2, True); timp(320, 'D', -8); clap_(320, 2, -3); crash(320, -1); stop(322.5, 324, [(0, 0), (322, 0), (328, -12), (340, -24), (350, -30)])
    put('rattle', (K('metalClick', semis=4, cut=.2), 364, -11, 0, -6)); play('glock', 'F6', 370, 10, -8, .8, -3, 'tone', 1., pan=0); put('click', (K('metalClick', semis=9, cut=.08), 370, -3, 0, -7))
    put('rattle', (K('doorOpen_1', semis=-6, cut=1., fade=.4), 375, -6, -.4, -5), (K('doorOpen_2', semis=-5, cut=1., fade=.4), 377, -7, .4, -5)); chord(384, 48, ('Bb1', 'Bb2', 'F3', 'D4', 'G4', 'A4', 'D5'), -17, .8, .6); people(392, 36, 90, -28, lambda x: x)
    for f, d, m, g in ((400, 3.5, 'D4', -7), (404, 3.5, 'F4', -6), (408.5, 4, 'E4', -8), (413, 4, 'G4', -5), (418, 9, 'Bb4', -4)): play('vla.sus', m, f, d, g, .6, -7, 'tone', .15, .03)
    put('click', (K('cardPlace2', semis=6, cut=.08), 409, -6, 0, -8)); whoosh(424, .5, -14, 2, .4, tail=.2); keys(440, ('Bb1', 'Bb2'), 10, 0, .8, -12); play('cb.pizz', 'Bb1', 440, 9, 0, .9, -12)
    # ------------------------------------------------ 438 the ring runs on: the mark
    run(442, 2.1, ('Bb3', 'D4', 'F4', 'G4', 'A4', 'C5', 'D5', 'F5', 'G5', 'Bb5', 'D6'), -10, harp, .3); chord(450, 118, ('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'A4', 'C5'), -12, .8, .9); [dot(f, k, -1) for f, k in ((468, 'D'), (471, 'A'), (474, 'F'))]; keys(470, ('Bb1', 'F2', 'D3', 'A3', 'C4'), 30, -9, .6, -7); bass(470, ((0, 'Bb1', 9),), -3)
    [harp(f, m, -8, p) for f, m, p in ((490, 'F4', -.3), (493, 'Bb4', -.1), (498, 'G4', .1), (502, 'D5', .3))]; pop(508, 7, -7); mar(508, 'Bb4', -9); put('click', (K('ui/switch7', cut=.08), 530, -3, 0, -10), (K('metalClick', semis=7, cut=.06), 530, -12, .1, -10)); chime(532, 'F5', -8, -.15, .9); chime(535, 'Bb5', -6, .15, 1.2)
    # ------------------------------------------------ 568 wiped; a new cup
    put('rattle', (K('cloth2', semis=-2), 556, 0, .5, -9), (K('cloth3', semis=0), 565, 1, -.4, -9)); whoosh(568, .5, -10, 0, 0, tail=.3); put('click', (K('chipLay2', semis=3, cut=.12), 580, 3, 0, -8), (K('cardPlace1', semis=2, cut=.1), 580, 0, 0, -9)); play('glock', 'Bb5', 580, 4, -14, .7, -6, 'tone', .4, pan=0); people(576, 24, 50, -31, lambda x: x)
RIDE = ((0, -1), (59, -1), (60, 0), (140, 1), (260, 2), (321, 3), (326, 0), (345, -8), (362, -4), (396, 0), (600, -1))
if __name__ == '__main__':
    from ten.changeover.edit import END; import subprocess; write(film, END, RIDE); o = sys.argv[1]; t = o+'.l.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-af', 'aresample=192000,alimiter=limit=0.74:attack=1:release=60:level=disabled:latency=1,aresample=48000', '-c:a', 'pcm_s24le', t], check=True); os.replace(t, o)
