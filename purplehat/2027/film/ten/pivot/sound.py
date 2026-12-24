"""The sound of "Pivot.": 120 bpm. Feet on stairs, a plucked bass that works hard, wood and springs when the sofa meets the wall. Then a phone, silence, one word; and the whole house turns, with everything a band has.
python ten/pivot/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.pivot.edit import END, THUDS, TURN
def thud(f, k=1., st=0):
    """Two hundred pounds of sofa against plaster."""
    g = 20*np.log10(max(k, .1)); put('drum', (P('BDrumNewhit_v4_rr1_Sum', semis=-3+st, cut=.40, fade=.15), f, 0+g, 0, -13), (V('Cajon/Cajon_hit2_f_rr1', semis=-5+st, cut=.22), f, -2+g, 0, -12)); put('chair', (K('doorClose_1', semis=-6+st, cut=.35, fade=.12), f, -3+g, .1, -10), (K('dropLeather', semis=-2+st, cut=.25, fade=.1), f+.5, -5+g, -.1, -12)); [put('rattle', (K('chipsCollide%d' % (1+i % 4), semis=7+i, cut=.10, hp=1800), f+1.4+1.7*i, -17+g-2*i, .3, -14)) for i in range(3)]
def scrape(f, g=-10, st=0): put('chair', (K('creak3', semis=-5+st, cut=.40, fade=.15), f, g, 0, -12), (K('beltHandle2', semis=-6+st, cut=.35, fade=.12), f+1, g-4, .1, -12))
def film():
    band.tempo(3.)
    # 0 on the stairs: heave
    LIFT = ('D2', 'F2', 'G2', 'G#2', 'A2'); [play('cb.pizz', m, f, 4, -2, .95, -14) for f, m in ((0, 'D2'), (6, 'D2'), (12, 'F2'), (24, 'G2'), (30, 'G2'), (36, 'G#2'), (48, 'A2'), (54, 'A2'))]; [play('vc.pizz', midi(m)+12, f, 3, -6, .9, -12) for f, m in ((0, 'D2'), (6, 'D2'), (12, 'F2'), (24, 'G2'), (30, 'G2'), (36, 'G#2'), (48, 'A2'), (54, 'A2'))]; [snap(f, -8, i) for i, f in enumerate((12, 36, 48))]
    for f, s, k in THUDS: scrape(f-5, -11+3*k, 2*s); thud(f, k, s)
    # the word: brass that gets louder
    for a, d, g, N_ in ((14, 5, -9, 'A3'), (68, 5, -5, 'C4'), (100, 6, -1, 'D#4')): brass(a, d, N_, g); stabs(a, ((N_, midi(N_)+4 if False else N_)), (0,), -8) if False else None; keys(a, (midi(N_)-24, midi(N_)-12, N_), 3, -8+(g+9)*.5, .9); kick(a, -6)
    [play('vla.spic', m, 60+1.5*i, 1.4, -11+.25*i, .75, -11) for i, m in enumerate(('D4', 'F4', 'A4', 'F4')*6)]; [play('cb.pizz', m, 60+6*i, 4, -2, .95, -14) for i, m in enumerate(('D2', 'D2', 'F2', 'F2', 'G2', 'G2', 'G#2', 'G#2', 'A2', 'A2', 'A2'))]; [snap(f, -7, i) for i, f in enumerate((60, 72, 84, 96, 108))]; roll(112, 123.5, -20, -6)
    # 124 the last bump, and the cushion that gives up: down the stairs, a step at a time
    R.M.choke(125.5, 127, [(0, 0), (126, 0), (131, -16), (142, -60)]); [(put('chair', (K('dropLeather', semis=1-i, cut=.22, fade=.1), f, -5-1.2*i, -.1, -10), (K('cloth3', semis=-3-i, cut=.25, fade=.1), f+.4, -8-i, -.1, -11)), play('vc.pizz', m, f, 3, -7, .8, -11)) for i, (f, m) in enumerate(((133, 'A3'), (140, 'F3'), (148, 'D3')))]
    # 144 the phone
    for a in (148, 164): [put('rattle', (K('dieShuffle%d' % (1+i % 3), semis=-7, cut=.05, fade=.02), a+.8*i, -9, -.1, -13)) for i in range(13)]; play('cb.trem', 'D2', a, 9, -17, .5, -14, rel=.05)
    chime(152, 'D6', -8, -.1, .8); chime(155, 'A5', -9, .1, 1.0); chord(172, 40, ('D2', 'A2', 'D3', 'F3', 'A3', 'C4'), -19, .5, .5); [harp(f, m, -12, .1) for f, m in ((176, 'A4'), (182, 'F4'), (188, 'E4'))]
    # 206 the word, quietly
    play('cb.pizz', 'D2', 206, 6, -6, .7, -12); play('hn.sus', 'A3', 207, 9, -17, .6, -7, 'brass', .3, .1); thud(212, .35)
    # 218 the house turns
    T0, T1 = TURN; put('chair', (K('metalLatch', semis=-7, cut=.5, fade=.2), T0-1, -2, -.2, -9), (K('doorOpen_1', semis=-7, cut=.8, fade=.3), T0, -5, .2, -9)); swoosh(T0+17, -5, 1.0, -2, 0, .7); whoosh(T0+15, .5, -5, -5, -.5, tail=.35); whoosh(T0+24, .4, -6, -2, .5, tail=.3); roll(T0+4, T1, -22, -5, 1.2); cymb(T1+1.5, -5, 1.4); run(T0+4, 1.6, ('D3', 'E3', 'F#3', 'A3', 'B3', 'D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6'), -9, harp, .25); [play('vln.trem', m, T0+6, T1-T0-6, -15, .7, -8, rel=.05, att=.7) for m in ('A4', 'D5', 'F#5')]; play('cb.trem', 'A1', T0+2, T1-T0-3, -11, .6, -12, rel=.04, att=.5)
    # 256 it stands
    L_ = T1+2; hitall(L_, 'D2', 'F#4', 2); timp(L_, 'D', 2); put('chair', (K('bookPlace2', semis=-7, cut=.3, fade=.1), L_, -2, 0, -9)); brass(L_, 14, 'F#4', -6); groove(L_+8, 14, -2, (0, 3, 8), (4, 12)); bass(L_+8, ((0, 'D2', 3), (3, 'D2', 2), (6, 'F#2', 2), (8, 'G2', 3), (12, 'A2', 3)), -1); pop(L_+8, 0, -4); marh(L_+8, 'A4', -5); chime(L_+3, 'D6', -7, 0, 1.4); stabs(L_+8, ('F#4', 'A4', 'D5'), (3, 10), -8)
    chord(264, 60, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'), -15, .2, .5); [harp(f, m, -8, p) for f, m, p in ((278, 'A4', -.3), (281, 'D5', -.1), (284, 'F#5', .1), (287, 'A5', .3))]; bass(306, ((0, 'G2', 3), (3, 'A2', 2)), -3); [snap(f, -7, i) for i, f in enumerate((288, 312))]
    # 324 and on the stairs again
    R.M.choke(323.2, 324.4, [(0, 0), (323.4, 0), (328, -20), (338, -60)]); play('cb.pizz', 'D2', 326, 4, -3, .9, -14); play('cb.pizz', 'D2', 332, 4, -4, .9, -14); scrape(336, -7, 3); play('tbn.sus', 'F3', 336, 3, -9, .75, -8, 'brass', .1, .03); play('tbn.sus', 'E3', 339.5, 14, -9, .75, -8, 'brass', .1, .03); thud(342, .9, 5); put('rattle', (K('metalPot1', semis=5, cut=.3, fade=.15), 344, -12, .3, -9)); [snap(f, -8, i) for i, f in enumerate((354,))]; keys(360, ('A1', 'E2', 'C#4', 'G4'), 3, -8, .8)
    # 372 the wall turns
    O = 372; whoosh(O+6, .45, -4, -2, -.4, tail=.3); put('chair', (K('doorClose_3', semis=-3, cut=.4, fade=.15), O+13, -3, 0, -9)); hitall(O+13, 'D2', 'F#4', 0); timp(O+13, 'D', 1); [marh(O+13+f, m, -5) for f, m in ((0, 'D5'), (3, 'F#5'), (6, 'A5'))]; [dot(O+13+f, k, -1) for f, k in ((9, 'A'), (11, 'D'), (13, 'F'))]; chord(O+13, 54, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'), -14, .10, .7); chord(O+62, 46, ('G1', 'G2', 'D3', 'B3', 'D4', 'F#4'), -15, .5, .5); bass(O+14, ((0, 'D2', 4), (6, 'A1', 2), (8, 'B1', 4), (14, 'A1', 2), (16, 'G1', 6), (24, 'A1', 5)), -4); [snap(O+f, -9, i) for i, f in enumerate((26, 50, 74))]
    harp(O+26, 'A4', -8, -.3); harp(O+29, 'D5', -9, -.1); harp(O+34, 'B4', -9, .1); harp(O+38, 'F#5', -10, .3); pop(O+42, 7, -6); mar(O+42, 'D5', -8); put('click', (K('ui/switch7', cut=.08), O+52, -2, 0, -10), (K('metalClick', semis=7, cut=.06), O+52, -12, .1, -10)); chime(O+54, 'A5', -7, -.15, .9); chime(O+57, 'D6', -5, .15, 1.2); harp(O+78, 'F#4', -11, -.2); harp(O+84, 'A4', -11, 0); harp(O+90, 'E5', -12, .2); [play('cb.pizz', m, O+96+6*i, 3, -7+2*i, .8, -14) for i, m in enumerate(('A1', 'C#2'))]
RIDE = ((0, 1), (60, 1), (126, 1.5), (132, 1), (146, 2), (204, 2), (216, 0), (256, 0), (322, 0), (325, 2), (370, 2), (384, -1), (470, -1), (480, 1))
if __name__ == '__main__': write(film, END, RIDE)
