"""The sound of "In our colours.": 130.9 beats a minute, 2.75 frames to a sixteenth, E flat major. A dhol from recorded drums, claps, brass. Every handful has its thump and the soft rain after it.
python ten/holi/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
Eb, Ab, Bb7, Cm = ('G3', 'Bb3', 'Eb4', 'G4'), ('Ab3', 'C4', 'Eb4', 'Ab4'), ('Ab3', 'Bb3', 'D4', 'F4'), ('G3', 'C4', 'Eb4', 'G4')
def dhol(f, g=0., k=0):
    put('drum', (P('BDrumNewhit_v7_rr1_Sum', cut=.6, fade=.3), f, 0+g, 0, -7), (P('Tumba-HitN_v3_rr1_Sum', semis=-7, cut=.4), f, -1+g, -.1, -8), (P('Conga-HitN_v3_rr1_Sum', semis=-3+k, cut=.25), f+.1, -3+g, .1, -9)); mput('tabla', T('ghe4', cut=.45, fade=.2), f, 1+g, -.1, -9); mput('tabla', T('na', cut=.3, fade=.1), f, -3+g, .2, -9); slap(f, -5+g, 3)
def roll_(f, g=0., st=None):
    """The dhol's running stroke: DHA - na na DHA na."""
    for i, b, x in ((0, 'ghe4', 0), (2, 'na', -4), (3, 'te1', -5), (4, 'ghe2', -2), (6, 'na', -2), (7, 'na_s', -4)): mput('tabla', T(b, cut=.3, fade=.12), f+(st or 2.75)*i+rnd(.05), g+x, -.25 if b[:3] == 'ghe' else .25, -11)
def rain(a, d, n, g, p=1.6): riffle([(a+d*R.r.random()**p, rnd(.9), 45.) for _ in range(n)], g, 4., 45., 'cards', -13)
def powder(f, g=0., pan=0., side=-.6, lead=.2):
    """Thrown, hits, falls: air, a soft heavy thump of cloth and leather, fine rain."""
    whoosh(f, lead, -7+g, -3, side, tail=.12); put('chair', (K('cloth2', semis=-7), f, 4+g, pan, -9), (K('dropLeather', semis=-5), f, 3+g, pan, -9), (K('bookPlace1', semis=-9), f, 1+g, pan, -9)); put('air', (S('ambi_dark_woosh', semis=5, cut=.8, fade=.6), f, -9+g, pan, -8)); rain(f+1, 16, 90, -17+g)
def film():
    band.tempo(2.75); Q = 2.75
    # ---- 0 the drum
    [dhol(f, 3+(1 if f == 28 else 0), k) for f, k in ((6, 0), (17, 2), (28, -2))]; dhol(39, 1, 3); [(rain(f, 14, 110, -14), put('air', (S('ambi_dark_woosh', semis=7, cut=.6, fade=.45), f, -10, 0, -8))) for f in (0, 6, 17, 28)]; [roll_(a, -2, 2.75) for a in (0, 22)]; [snap(f, -5, i) for i, f in enumerate((11.5, 33.5))]
    [brass(f, 4, m, -7) for f, m in ((6, 'Eb4'), (17, 'G4'), (28, 'Bb4'))]; fill(36, 3, -10, 2.5); whoosh(43, .4, -6, 0, -.4, tail=.2)
    # ---- 44 the kurta
    [put('rattle', (K('cloth%d' % (1+i % 4), semis=2, cut=.35, fade=.18, hp=500), f, -13, .2*(-1)**i, -10)) for i, f in enumerate((44, 49, 66, 76, 96, 108, 118))]
    whoosh(54, .45, -3, -4, 0, tail=.05); powder(55, 5); hitall(55, 'Eb2', 'Eb5', 1, True); crash(55, 0); dhol(55, 3)
    bass(55, ((0, 'Eb2', 3), (3, 'Eb2', 2), (6, 'G2', 2), (8, 'Bb2', 3)), 0); stabs(55, Eb, (3, 6, 10), -7); groove(55, 12, 0, tab=True); roll_(66, 0); [marh(66+Q*i, m, -5) for i, m in ((0, 'Bb5'), (2, 'G5'), (3, 'Bb5'), (6, 'Eb6'))]
    powder(88, 3, -.3, .5); dhol(88, 3, -2); groove(88, 4, 0, (0, 3), (), tab=True); keys(88, Ab, 3, -5); bass(88, ((0, 'Ab1', 4),), 0); brass(88, 8, 'C5', -8)
    powder(99, 4, .3, -.5); hitall(99, 'Bb1', 'F5', 0); dhol(99, 3); crash(99, -3); groove(99, 12, 1); bass(99, ((0, 'Bb1', 3), (3, 'Bb1', 2), (6, 'D2', 2), (8, 'F2', 3)), 1); stabs(99, Bb7, (3, 6, 10), -7); roll_(110, 0); run(118, Q/2, ('Bb4', 'C5', 'D5', 'F5', 'G5', 'Ab5', 'Bb5', 'D6'), -6, marh); fill(126, 2, -9, 2); whoosh(131, .35, -6, 3, .4, tail=.12)
    # ---- 132 six things, one a second
    TH = ((136, Eb, 'Eb2', 'Eb5'), (158, Cm, 'C2', 'G5'), (180, Ab, 'Ab1', 'C6'), (202, Bb7, 'Bb1', 'D6'), (224, Eb, 'Eb2', 'Eb6'), (246, Bb7, 'Bb1', 'F6'))
    for i, (h, N_, b, m) in enumerate(TH):
        a = h-4; powder(h, 3+.3*i, .2*(-1)**i, -.6*(-1)**i, .16); dhol(h, 2+.3*i, i-3); groove(a, 8, .4*i, (0, 3, 6), (4,), tab=True); bass(a, ((0, b, 3), (3, b, 2), (6, b, 2)), .5); stabs(a, N_, (2, 5, 6), -7+.3*i); brass(h, 8, m, -8+.3*i, (('tpt.sus', -12, 0), ('hn.sus', -12, 0), ('tbn.sus', -24, -2))); marh(h, m, -3); whoosh(a+21, .22, -8, 2+i, .5*(-1)**i, tail=.1)
    put('chair', (P('../VSCO 1 Percussion/drums/snare/drum1/snare1_rim_fff_1', cut=.1), 136, -6, .1, -10)); put('drum', (P('BDrumNewhit_v5_rr1_Sum', cut=.5), 136.4, -2, .1, -6)); clack(156, 0, -2); put('chair', (K('metalLatch', semis=-2), 160, 2, -.1, -8)); put('click', (K('metalClick', semis=9, cut=.2), 180.3, -4, .2, -6), (K('chipLay2', semis=9, cut=.06), 180, -2, .2, -8)); put('rattle', (K('handleCoins', semis=5, cut=.35, fade=.2, hp=900), 202, -5, -.1, -9))
    [play('glock', 'Bb6', f, 9, g, .95, -4, 'tone', .8, pan=.1) for f, g in ((224, 0), (229.5, -7))]; chime(224, 'Bb5', -2, .1, 1.6); put('chair', (K('dropLeather', semis=6, cut=.2), 246, 0, -.1, -9))
    # ---- 264 the avenue: a drum for every colour
    hitall(264, 'Eb2', 'G5', 1, True); crash(264, 1); chord(264, 40, ('Eb1', 'Eb2', 'Bb2', 'G3', 'Eb4', 'G4', 'Bb4'), -10, .1, .2)
    for i, t in enumerate((3, 6, 10, 13, 17, 20, 25, 28)): dhol(264+t, 1+.35*i, (0, 3, -2, 5, 1, 4, 6, -5)[i]); by(264+t+1, -7, -3+i, .7*(-1)**i); rain(264+t, 10, 45, -16); marh(264+t, ('Eb5', 'G5', 'Bb5', 'C6', 'Eb6', 'F6', 'G6', 'Bb6')[i], -5)
    groove(264, 11, 1, (0, 4, 8), (2, 6, 10), tab=False, off=0); bass(264, ((0, 'Eb2', 3), (4, 'C2', 3), (8, 'Ab1', 3)), 1); [brass(a, d, m, -7) for a, d, m in ((264, 11, 'G5'), (275, 11, 'Ab5'), (286, 14, 'Bb5'))]; whoosh(301, .6, -2, -4, 0, tail=.15); people(270, 36, 260, -17); stop(302, 307, [(0, 0), (301, 0), (306, -24), (312, -50)])
    # ---- 308 it sinks. Then something falls off the wall
    rain(308, 26, 60, -25, 1.); put('air', (S('ambi_dark_woosh', semis=-5, cut=1.8, fade=1.4), 308, -20, 0, -8))
    for i, (f, m) in enumerate(((330, 'Eb4'), (335, 'G4'), (341, 'Bb4'), (346, 'C5'), (349, 'Eb5'), (352, 'F5'), (354, 'G5'), (356, 'Bb5'))): put('click', (K('chipLay%d' % (1+i % 3), semis=-2, cut=.06), f, -5, -.4+.11*i, -9)); mar(f, m, -5, 7); put('chair', (K('bookPlace%d' % (1+i % 3), semis=2+i, cut=.18), f+11, -4-(i > 4)*3, -.4+.11*i, -7), (V('Slapstick/slapstick_quiet_rr%d' % (1+i % 2), semis=i, cut=.08), f+11, -9, -.4+.11*i, -8)); i < 5 and put('chair', (K('bookPlace2', semis=5+i, cut=.12), f+14.5, -11, -.4+.11*i, -8))
    chord(352, 104, ('Eb2', 'Eb3', 'Bb3', 'G4', 'Bb4', 'F5'), -11, .8, 1.); keys(352, ('Eb2', 'Bb2', 'G3', 'D4', 'F4'), 40, -6, .6, -6); dhol(352, -4); bass(352, ((0, 'Eb2', 9),), -1); [harp(352+1.4*i, m, -8, -.4+.1*i) for i, m in enumerate(('Eb4', 'G4', 'Bb4', 'D5', 'Eb5', 'G5', 'Bb5', 'D6'))]; [snap(f, -9, i) for i, f in enumerate((363, 374))]
    # the question, the button, the press
    harp(385, 'Bb4', -5, -.1); harp(385, 'F5', -8, .1); bass(385, ((0, 'Ab1', 8),), -3); [roll_(a, -9) for a in (385, 407)]; pop(401, 3, -5); put('click', (K('ui/click3', cut=.06), 418, -1, 0, -11), (K('chipLay2', semis=4, cut=.05), 418, -5, 0, -11)); [play('glock', m, 418.6+2.6*i, 6, -4, .8, -6, 'tone', .35) for i, m in enumerate(('Eb6', 'Bb6'))]; [snap(f, -9, i) for i, f in enumerate((407, 429))]
    # ---- 440 and up it comes again
    roll_(440, -3); roll_(451, 1, 1.375); toms(446, -6, 2.); dhol(444, 0, 0); dhol(457, 3, -3); put('air', (S('ambi_dark_woosh', semis=7, cut=.8, fade=.55), 446, -6, 0, -8)); rain(446, 26, 130, -14, .9); whoosh(461, .5, -5, -2, 0, tail=.2); [snap(f, -5, i) for i, f in enumerate((468, 479))]; roll_(462, -2); dhol(473, 4); dhol(475-2, 0, 4); brass(473, 5, 'Bb4', -7); rain(473, 14, 110, -14); fill(479, 2, -11, 2)
RIDE = ((0, 0), (43, 0), (54, -1), (55, 2), (131, 1), (132, 1.5), (263, 2), (264, 3), (300, 3), (308, 0), (352, -1), (385, -3), (438, -2.5), (457, 0), (484, 0))
if __name__ == '__main__': from ten.holi.edit import END; write(film, END, RIDE)
