"""The sound of "Plan B is a plan.": 102.9 beats a minute, 14 frames to a beat, G major. A light swing that never hurries: plucked strings, marimba, a soft piano, brushes. The furniture hops on the half beat. Then rain on glass.
python ten/planb/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
B = 14.
def ting(f, g=-4., st=0., pan=0.): play('glock', midi('D7')+st, f, 20, g, .9, -4, 'tone', .8, pan=pan); put('cups', (P('Triangle6-HitFM_v2_rr1_Sum', semis=-1+st, cut=.9, fade=.6), f, g-7, pan, -6))
def clink(f, g=-6., st=0., pan=0.): put('cups', (P('Triangle6-HitFM_v2_rr2_Sum', semis=3+st, cut=.16, fade=.12), f, g, pan, -10), (K('ui/switch7', semis=9+st, cut=.05), f, g-2, pan, -12))
def hop_(f, g=-9., k=0): put('chair', (V('Woodblock/wood_click_mp', semis=-9+(k % 3), cut=.09), f, g, .1*(-1)**k, -10), (K('footstep0%d' % (k % 5), semis=2, cut=.10), f, g-1, .1*(-1)**k, -12))
def swing(a, n, ch, g=-9., walk=None):
    """n beats: plucked bass on every beat, the chord short on the swung off-beat."""
    for i in range(n):
        f = a+B*i; c = ch[i % len(ch)]; play('cb.pizz', c[0], f, 8, g+5, .85, -14); play('vc.pizz', midi(c[0])+12, f, 6, g+1, .7, -14); [play('vla.pizz' if j < 2 else 'vln.pizz', m, f+B*.64, 3, g-1.5, .6, -10) for j, m in enumerate(c[1:])] if 0 else keys(f+B*.64, c[1:], 3, g+1, .45); mput('hat', pick(SHAKE)(), f, g-6, -.3, -18); mput('hat', pick(SHAKE)(), f+B*.64, g-3, -.3, -18); (i % 2 == 1) and snap(f, g-1, i)
def tune(L, g=-5., who=None): [(who or marh)(f, m, g+x) for f, m, x in L]
def wet(a, b, g, n, lp=5200, hp=600, st=0, tr='rattle', send=-14):
    """Rain: hundreds of recorded ticks, and a breath of steam under them."""
    C = [K('chipLay%d' % k, semis=s+st, cut=.035, fade=.025, hp=hp, lp=lp) for k in (1, 2, 3) for s in (-2, 3, 8)]+[K('cardPlace%d' % k, semis=6+st, cut=.03, fade=.02, hp=hp, lp=lp) for k in (1, 2, 3)]; r = R.r; riffle([(a+(b-a)*u, rnd(.95), 24.) for u in r.random(n)], g, 6., 24., tr, send, C); L = 26.
    for i in range(int((b-a)/L)+1): d = min(L*1.6, b-a-L*i); d > 3 and put('air', (hit(PI+'ambi_sauna.flac', semis=st*.5-2, cut=d/24, fade=min(.5, d/60), off=.4+.23*(i % 5), lp=lp, hp=hp*.6), a+L*i, g-3, .3*(-1)**i, -16))
def film():
    band.tempo(3.5); G_ = ('G1', 'B3', 'D4', 'F#4'); E_ = ('E1', 'G3', 'B3', 'D4'); A_ = ('A1', 'G3', 'C4', 'E4'); D_ = ('D2', 'F#3', 'C4', 'E4'); C_ = ('C2', 'G3', 'B3', 'E4')
    # 0 evening. A drop: ting. Everything stops
    [harp(f, m, -8, p) for f, m, p in ((0, 'G4', -.3), (4.6, 'B4', -.1), (9, 'D5', .1), (13.6, 'F#5', .3))]; play('cb.pizz', 'G1', 0, 10, -5, .8, -12); ting(20, -1, 0, .1); stop(20.6, 21.6, [(0, 0), (22, 0), (40, -8), (60, -22)]); put('chair', (K('creak1', semis=2, cut=.3, fade=.12), 40, -15, -.4, -8))
    [pno_(f, m, g) for f, m, g in ((42, 'D4', -8), (50, 'C#4', -9))]
    # 70 the cloud. Nobody says anything
    pad(70, 40, (('cb.sus', 'E1'), ('vc.sus', 'B2'), ('vla.trem', 'G3')), -13, .6, .4); put('air', (S('ambi_dark_woosh', semis=-5, cut=1.9, fade=.9, lp=700), 72, -7, -.2, -8)); timp(84, 'G', -9); hop = 0
    for i, f0 in enumerate((44, 47, 51, 53, 56, 60, 65)): [hop_(70+f0+13/3*(j+1), -9-j, i+j) for j in range(3)]
    tune(((126, 'D5', 0), (133, 'E5', -2), (140, 'F#5', 0), (147, 'A5', -2)), -8)
    # 154 the swing begins; hats, cutlery, cloth
    swing(154, 4, (G_, E_, A_, D_), -9); [clink(154+f, -4, s, p) for f, s, p in ((8, 0, .3), (15, 2, .1), (22, 4, -.1), (29, 7, -.3))]; [ting(154+f+.3, -15, s, 0) for f, s in ((8, -7), (15, -5), (22, -3), (29, 0))]; [put('click', (K('knifeSlice', semis=8, cut=.09, hp=2500), 154+f, -14, .4*(-1)**i, -12), (K('metalClick', semis=6, cut=.05), 154+f+.3, -11, .4*(-1)**i, -12)) for i, f in enumerate((30, 33, 36, 39, 42, 45))]; put('rattle', (K('clothBelt', semis=1, cut=.25, fade=.1), 199, -4, 0, -10), (K('cloth2', semis=5, cut=.2, fade=.1), 202, -8, 0, -11)); tune(((161, 'B5', 0), (168, 'D6', -1), (177, 'A5', -1), (184, 'B5', 0), (196, 'G5', -1)), -7)
    # 210 it lifts and goes; they hop in step
    swing(210, 11, (G_, E_, A_, D_, G_, C_, A_, D_, G_, E_, D_), -7); put('chair', (K('creak2', semis=-4, cut=.3, fade=.1), 224, -9, 0, -10)); swoosh(232, -2, .5, -15, 0, .7)
    for i, f in enumerate(range(212, 363, 7)): hop_(f+.2, -8 if i % 2 == 0 else -11, i)
    tune(((224, 'G5', 0), (233, 'A5', -2), (238, 'B5', 0), (252, 'D6', 0), (261, 'B5', -2), (266, 'G5', 0), (275, 'E5', -2), (280, 'G5', 0), (294, 'A5', 0), (303, 'C6', -2), (308, 'B5', 0), (322, 'D6', 0), (331, 'E6', -1), (336, 'D6', 0), (345, 'B5', -2), (350, 'G5', 0)), -5)
    chord(238, 60, ('G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -17, .8, .6); chord(300, 62, ('C2', 'G2', 'E3', 'G3', 'C4', 'E4', 'G4'), -16, .6, .5); whoosh(312, .4, -11, 2, -.3, tail=.3); put('cups', (P('Triangle6-HitFM_v2_rr1_Sum', semis=-4, cut=.4, fade=.3), 330, -20, .2, -9), (P('Triangle6-HitFM_v2_rr2_Sum', semis=-2, cut=.4, fade=.3), 337, -20, -.2, -9)); timp(300, 'G', -12)
    # 364 the last chair. The door. Click. Rain
    swing(364, 2, (C_, D_), -10); [hop_(f, -7, i) for i, f in enumerate((364, 371, 378, 385))]; put('chair', (K('doorOpen_2', semis=3, cut=.5, fade=.15), 381, -11, 0, -10)); clack(392, -1, 3); put('click', (K('metalLatch', semis=4, cut=.15), 392, 2, 0, -9)); stop(391, 391.8, [(0, 0), (391.5, 0), (394, -10), (400, -30)])
    wet(392.5, 434, -9, 900, 3400, 500, -3, "rain"); put('air', (S('ambi_dark_woosh', semis=-7, cut=1.4, fade=.9, lp=500), 392, -5, 0, -6)); timp(393, 'G', -3); [pno_(f, m, -8) for f, m in ((398, 'G3'), (400, 'B3'), (402, 'D4'), (406, 'A4'), (418, 'G4'))]; chord(398, 36, ('G1', 'D3', 'G3', 'B3', 'D4'), -18, .8, .6)
    # 434 outside: one chair
    wet(434, 506, -4, 2300, 9000, 700, 0, "rain"); play('vc.pizz', 'D3', 446, 8, -8, .6, -8); put('chair', (K('creak1', semis=4, cut=.25, fade=.1), 453, -10, .1, -10)); put('chair', (K('doorOpen_2', semis=5, cut=.25, fade=.1), 460, -7, 0, -10), (K('doorOpen_2', semis=2, cut=.4, fade=.15), 469, -8, 0, -10)); [hop_(f, -3, i) for i, f in enumerate((475, 482, 489))]; run(468, 7, ('D5', 'F#5', 'A5'), -6, marh); play('vc.pizz', 'G2', 489, 10, -4, .8, -10)
    put('rattle', (K('cloth3', semis=6, cut=.32, fade=.14, hp=600), 492.5, 0, 0, -9)); riffle([(493+7*u, rnd(.9), 60.) for u in R.r.random(60)], -5, 4., 60., 'rattle', -11, [K('chipLay%d' % k, semis=s, cut=.03, hp=900) for k in (1, 2, 3) for s in (5, 9)]); tune(((499, 'G5', 0), (501, 'B5', -2)), -8)
    # 504 the pane
    wet(505, 632, -13, 1300, 2600, 400, -4, "rain"); hitg(511); chord(511, 126, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4'), -11, .8, 1.); [harp(f, m, -7, p) for f, m, p in ((511, 'G4', -.3), (518, 'B4', -.1), (525, 'D5', .1), (532, 'G5', .3), (539, 'B5', .1), (546, 'D6', 0))]; [dot(f, k, -3) for f, k in ((546, 'D'), (549.5, 'A'), (553, 'F'))]; bass(546, ((0, 'G1', 9),), -4); [pno_(f, m, -8) for f, m in ((560, 'B4'), (567, 'A4'), (574, 'G4'))]
    harp(576, 'D5', -7, -.3); harp(579, 'G5', -8, -.1); harp(584, 'E5', -8, .1); harp(587, 'B5', -9, .3); pop(590, 7, -6); mar(590, 'G5', -8); put('click', (K('ui/switch7', cut=.08), 616, -1, 0, -10)); chime(618, 'D5', -9, -.15, .9); chime(621, 'G5', -8, .15, 1.2); [harp(f, m, -9, p) for f, m, p in ((637, 'B4', -.2), (644, 'D5', 0), (651, 'F#5', .2), (658, 'A5', -.2), (665, 'D5', .1))]; ting(640, -14, -7, .2)
def pno_(f, m, g=-7., d=26): mput('tone', piano(midi(m), round(d/24, 3), .4, .4), f+hum(.05), g, -.1, -8)
def hitg(f): keys(f, ('G2', 'D3', 'B3', 'F#4', 'A4'), 40, -6, .5, -7); kick(f, -8)
RIDE = ((0, 1), (20, 2), (69, 1), (70, 0), (153, 0), (154, 1), (363, 1.5), (391, 1), (393, 1), (434, 0), (470, 0), (504, 0), (511, 1), (640, 1), (672, 1))
if __name__ == '__main__': from ten.planb.edit import END; write(film, END, RIDE, gains=dict(rain=-6))
