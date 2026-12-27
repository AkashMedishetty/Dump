"""The sound of "The next room.": 120 beats a minute. Seven loud keys in a silent room; Send; then everything rises without a pause until the largest firework ever, and there time stands still: one bar of nothing but a piano. With midnight the drums run round the world. The music ends in the hiss of a gas flame. From there to the door there is no music at all, only what one hears in a flat at night. At the door one warm chord.
Recorded instruments and objects only (CC0); the hiss of the gas is the one thing that is made (filtered noise).
python ten/nextroom/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from scipy import signal as sg
from ten.nextroom.edit import END
from ten.nextroom.ui import STROKES, HERS, PING, SENT
def boom(f, g=0., st=0., long=True): put('drum', (P('BDrumNewhit_v7_rr1_Sum', semis=-4+st, cut=1.5 if long else .4, fade=.9 if long else .2), f, g+1, 0, -6), (S('drum_tom_lo_hard', semis=-6+st, cut=.9 if long else .3, fade=.5 if long else .15), f, g-1, 0, -7)); timp(f, 'D', g-3)
def skin(f, g=0., st=0., pan=0.): put('drum', (S('drum_tom_lo_hard', semis=-1+st, cut=.30, fade=.15), f, g, pan, -9), (V('Cajon/Cajon_hit1_fff_rr1', semis=-5+st, cut=.12), f, g-6, pan, -10))
def rim(f, g=-10., st=0., pan=.15): put('drum', (P('Claves1_Hit_v2_rr1_Sum', semis=-9+st, cut=.07), f, g, pan, -11))
CR = lambda: [K('chop', semis=14+s, cut=.02, fade=.015, hp=2600) for s in (0, 3, 7, 12)]
def crackle(a, d, n, g, shape=1.6, climb=1.): riffle([(a+d*x**shape, rnd(.9), 50.+120*float(R.r.random())) for x in R.r.random(n)], g, climb, 50., 'rattle', -9, CR())
def far(f, g=-12., pan=0.): put('drum', (P('BDrumNewhit_v5_rr1_Sum', semis=-6, cut=.7, fade=.5, lp=380), f, g, pan, -3)); crackle(f+2, 9, 40, g-9)
def flap(f, g=-8., st=0., pan=0., cut=.16): mput('air', K('cloth%d' % (1+int(R.r.integers(4))), semis=st, cut=cut, fade=cut*.5), f, g, pan, -11)
def sent_(f, g=0.): put('click', (K('ui/switch7', cut=.08), f, -2+g, 0, -10), (K('metalClick', semis=7, cut=.06), f, -12+g, .1, -10)); chime(f+1, 'A5', -8+g, -.15, .9); chime(f+4, 'D6', -7+g, .15, 1.3)
def tick(f, g=-20., i=0): put('click', (K('ui/click%d' % (1+i % 2), semis=5, cut=.04, hp=900), f, g, -.4, -6))
def gas(a, b, g0, g1, tr='air'):
    """The hiss of a burner: noise with a little body, that breathes."""
    n = int((b-a)/24*SR); x = R.r.normal(0, 1, (n, 2)).astype(np.float32); x = sg.sosfilt(sg.butter(2, (900, 6800), 'band', fs=SR, output='sos'), x, axis=0)*.30+sg.sosfilt(sg.butter(2, (160, 520), 'band', fs=SR, output='sos'), x, axis=0)*.55; u = np.linspace(0, 1, n); e = 10**((g0+(g1-g0)*np.minimum(u*3, 1))/20)*(1+.10*np.sin(u*(b-a)/24*2*np.pi*2.3)+.06*np.sin(u*(b-a)/24*2*np.pi*7.1)); k = np.minimum(np.minimum(np.arange(n)/(SR*.05), 1), np.minimum((n-np.arange(n))/(SR*.35), 1)); mput(tr, ((x*(e*k)[:, None]*.35).astype(np.float32), 0), a, 0, 0, -14)
def note(f, m, g=-6., d=2.2, hard=.5, pan=.1): mput('tone', piano(midi(m), d, hard), f+hum(.05), g, pan, -3)
OST = dict(Dm=('D4', 'A3', 'D4', 'F4', 'D4', 'A3', 'E4', 'A3'), Bb=('D4', 'Bb3', 'D4', 'F4', 'D4', 'Bb3', 'G4', 'Bb3'), F=('C4', 'A3', 'C4', 'F4', 'C4', 'A3', 'G4', 'A3'), C=('C4', 'G3', 'C4', 'E4', 'C4', 'G3', 'G4', 'G3'), D=('D4', 'A3', 'F#4', 'A4', 'D4', 'A3', 'E4', 'A3'), A=('C#4', 'A3', 'E4', 'A4', 'C#4', 'A3', 'E4', 'A3'), Bm=('D4', 'B3', 'F#4', 'B4', 'D4', 'B3', 'E4', 'B3'), G=('D4', 'B3', 'G4', 'B4', 'D4', 'B3', 'G4', 'B3'))
LO = dict(Dm='D2', Bb='Bb1', F='F1', C='C2', D='D2', A='A1', Bm='B1', G='G1')
def drive(a, b, ch, g=0., hi=False, low=True):
    """The motor: low strings in sixteenths, the root in the basses on every eighth."""
    ost(a, b, OST[ch], -10+g); hi and ost(a, b, tuple(midi(m)+12 for m in OST[ch]), -12+g, 'vln.spic')
    if low: [(play('cb.spic', LO[ch], f, 2.4, -7+g-(0 if i % 4 == 0 else 3), .85, -12), play('vc.spic', midi(LO[ch])+12, f, 2., -9+g-(0 if i % 4 == 0 else 3), .8, -12)) for i, f in enumerate(np.arange(a, b, 6))]
GREET = ('A4', 'D5', 'F5', 'E5', 'D5', 'F5', 'A5', 'G5', 'F5', 'D5', 'F5', 'Bb5', 'A5', 'F5', 'G5', 'A5', 'C6', 'A5', 'F5', 'A5', 'C6', 'D6', 'C6', 'A5', 'D6')
def film():
    band.tempo(3.)
    # 0 a room at night, and seven keys
    [tick(f, -21, i) for i, f in enumerate((0, 12))]
    for i, (f, c) in enumerate(STROKES): put('click', (K('ui/click%d' % (1+i % 5), semis=-1+rnd(1.), cut=.06), f, 1.5, .05, -9), (K('chipLay%d' % (1+i % 3), semis=3+rnd(1), cut=.04, hp=400), f, -3, .05, -10), (V('Cajon/Cajon_hit3_mp_rr1', semis=7, cut=.05), f, -11, 0, -12))
    far(24, -9, -.5); far(28, -13, -.3); by(17, -17, -3)
    # 30 Send. 33 the room goes
    sent_(30, 2); swoosh(53.4, 2, .82, -3, 0, .05); swoosh(47, -5, .55, -8, .3, .05); [flap(33.5+20*u**1.15, -13+11*u, -4+9*u, .7*(-1)**i*(1-u), .20-.09*u) for i, u in enumerate(np.linspace(0, 1, 15))]; [play(w, m, 34, 19.4, g, .7, -8, rel=.03, att=.7) for w, m, g in (('cb.trem', 'D2', -9), ('vc.trem', 'A2', -10), ('vla.trem', 'F4', -13), ('vln.trem', 'D5', -14))]; roll(38, 53.4, -25, -9, 1.5); [far(f, -15, -.6) for f in (33, 38, 42, 45)]
    stop(53, 53.8, [(0, 0), (53, 0), (54, -60), (54.2, 0)])
    # 54 through the glass
    boom(54, -1); put('click', (K('ui/switch7', semis=-5, cut=.2), 54, -5, 0, -8)); riffle([(54+30*x**.75, rnd(.9), 40+200*float(R.r.random())) for x in R.r.random(320)], -14, 7., 90., 'cards', -12); play('cb.sus', 'D2', 54, 30, -11, .7, -8, rel=.1, att=.02); play('vln.trem', 'A5', 56, 27, -19, .5, -6, rel=.03, att=.7); [play('vc.pizz', m, f, 3, -7, .8, -8) for f, m in ((60, 'D3'), (66, 'A3'), (72, 'D3'), (75, 'F3'), (78, 'A3'), (81, 'C4'))]; whoosh(72, .3, -7, -4, 0, tail=.3); swoosh(83.6, 3, .45, -5, 0, .04); [skin(f, -9+i, i) for i, f in enumerate((78, 79.5, 81, 82.5))]
    # 84 the city, the tunnel, twenty-five greetings: every one is a note
    boom(84, 1); drive(84, 132, 'Dm', -2); drive(132, 168, 'Bb', 0, True)
    for i, f in enumerate(range(84, 168, 12)): skin(f, -3+.4*i); skin(f+6, -9+.5*i, 3, .2); [rim(f+3*j, -17+.6*i+(2 if j == 2 else 0), 2*(j % 2)) for j in range(4)]
    hats(108, 168, -13)
    for i, m in enumerate(GREET): f = round((100+2.55*i)/1.5)*1.5; p = .75*(-1)**i; by(f-1, -17+.15*i, 4+i % 5, p); mar(f, m, -9+.12*i); play('glock', midi(m)+12, f, 3, -19+.15*i, .7, -5, 'tone', .4, pan=p*.6)
    play('hn.sus', 'D3', 84, 46, -13, .7, -7, 'brass', .1, .2); play('tbn.sus', 'D3', 108, 23, -13, .8, -7, 'brass', .1, .1); play('hn.sus', 'F3', 132, 34, -11, .8, -7, 'brass', .1, .1); play('tbn.sus', 'Bb2', 132, 34, -11, .85, -7, 'brass', .1, .1); roll(150, 167, -24, -10); swoosh(167.6, 3, .5, -6, 0, .04)
    # 168 five places: on every beat the world turns over
    LOCAL = ((lambda f: (play('tpt.stac', 'F4', f+1.5, 1.6, -13, .8, -10, 'brass', .05), play('tpt.stac', 'F4', f+4.5, 1.6, -13, .8, -10, 'brass', .05))), (lambda f: [play('glock', 'D7', f+2+4.5*j, 2, -13, .6, -8, 'tone', .1) for j in range(2)]), (lambda f: [put('cups', (P('Triangle6-HitFM_v2_rr1_Sum', semis=2+3*j, cut=.10), f+2+1.7*j, -11, .3*(-1)**j, -9)) for j in range(4)]), (lambda f: [play(w, m, f+1, 9, -10, .9, -8, 'brass', .1, .02) for w, m in (('tbn.sus', 'F2'), ('tbn.sus', 'C3'))]), (lambda f: [clack(f+1.5+q, -9, -6, .2*(-1)**j, 0, False) for j, q in enumerate((0, 2.2, 6, 8.2))]))
    for i, ch in enumerate(('F', 'F', 'C', 'C', 'Dm')):
        f = 168+12*i; boom(f, 0, 0, False); drive(f, f+12, ch, .5+.3*i, True); LOCAL[i](f); snare(f+6, -7+i, i); [rim(f+3*j, -14+i) for j in range(4)]
        if i: whoosh(f, .16, -7, 4+i, .3*(-1)**i, tail=.06)
    hats(168, 228, -11); play('hn.sus', 'A3', 168, 23, -11, .8, -7, 'brass', .1, .06); play('hn.sus', 'C4', 192, 23, -10, .85, -7, 'brass', .1, .06); play('hn.sus', 'D4', 216, 11, -9, .9, -7, 'brass', .1, .06); roll(216, 227.4, -20, -8); swoosh(227.6, -3, .4, -5, 0, .04)
    # 228 under water: everything dull and slow, a heart
    stop(227.2, 228, [(0, 0), (227.2, 0), (228, -40), (228.3, 0)]); put('air', (S('ambi_dark_woosh', semis=-9, cut=1.4, fade=.9, lp=900), 228, -5, 0, -8)); put('drum', (P('BDrumNewhit_v7_rr1_Sum', semis=-7, cut=1., fade=.7, lp=260), 228, 2, 0, -7)); [put('drum', (P('BDrumNewhit_v4_rr1_Sum', semis=-5, cut=.5, fade=.35, lp=210), f, -2, 0, -7), (P('BDrumNewhit_v4_rr2_Sum', semis=-6, cut=.4, fade=.3, lp=190), f+3.4, -6, 0, -7)) for f in (240, 252)]; play('cb.sus', 'D2', 229, 46, -12, .5, -5, rel=.1, att=.6); play('vc.sus', 'A2', 233, 42, -14, .5, -5, rel=.1, att=.8); [harp(f, m, -11, p) for f, m, p in ((229.5, 'D5', -.4), (233, 'A5', .3), (240, 'F5', -.2), (244, 'C6', .4), (252, 'A5', 0))]
    # 253 the light jumps over, and it climbs: water, air, 290
    put('click', (K('ui/switch7', semis=-9, cut=.2), 253, -8, 0, -7)); chime(253.4, 'D6', -7, 0, 1.4); play('vln.trem', 'D5', 254, 35, -13, .7, -6, rel=.02, att=.9); play('vln.trem', 'A5', 262, 27, -13, .7, -6, rel=.02, att=.7); play('vla.trem', 'F4', 254, 35, -13, .7, -6, rel=.02, att=.9); [play('vln.spic', midi('D5')+j, 262+j*1.12, 1.2, -13+.2*j, .8, -9) for j in range(25)]; roll(262, 289.2, -26, -5, 1.5); swoosh(276, 5, .45, -6, 0, .5); swoosh(289.6, 7, .55, -4, 0, .02); [skin(264+3*i, -14+1.1*i, i*.5) for i in range(9)]
    # 290 the largest firework ever, and time stands still
    stop(289, 289.8, [(0, 0), (289, 0), (289.9, -60), (290.0, 0)]); boom(290, 4, -3); put('drum', (V('Gong 1/gong_f', semis=-7, cut=3.4, fade=2.6), 290, -9, 0, -5), (P('BDrumNewhit_v7_rr1_Sum', semis=-9, cut=2., fade=1.4), 290, 3, 0, -4)); crackle(291, 44, 420, -13, 2.2, -3.); [play(w, m, 290, 5, g, 1., -4, 'brass', .3) for w, m, g in (('tbn.stac', 'D3', -6), ('hn.stac', 'A3', -7), ('tpt.stac', 'D4', -9))]
    [note(f, m, g, 2.6) for f, m, g in ((302, 'A5', -8), (308, 'D5', -11), (314, 'F#5', -8), (320, 'A4', -11), (326, 'E5', -8), (332, 'D5', -10), (338, 'D4', -9), (338, 'F#5', -8), (344, 'A5', -8), (350, 'B5', -8), (356, 'A5', -8), (362, 'D6', -7), (366, 'E6', -7))]
    # 322 every spark finds its town
    riffle([(322+48*x, rnd(.9), 60+140*float(R.r.random())) for x in R.r.random(300)], -19, 9., 90., 'rattle', -8, [tone('glock', midi(m), .05, .5, .05) for m in ('D6', 'F#6', 'A6', 'D7', 'E7')]); pad(326, 46, DMAJ, -15, 1.4, .1); play('vln.sus', 'F#5', 344, 28, -14, .5, -5, rel=.1, att=.8); roll(352, 371.4, -28, -10); swoosh(371.6, 3, .7, -5, 0, .03)
    # 372 once around the world, with midnight
    boom(372, 2)
    for a, b, ch in ((372, 396, 'D'), (396, 420, 'A'), (420, 444, 'Bm'), (444, 456, 'G')): drive(a, b, ch, 2.5, True); [play(w, m, a, b-a-.6, g, .9, -7, 'brass', .1, .04) for w, m, g in (('tbn.sus', midi(LO[ch])+12, -9), ('hn.sus', midi(LO[ch])+19 if ch != 'A' else 'E3', -10))]
    for i, f in enumerate(range(372, 456, 12)): boom(f, 0, 0, False); snare(f+6, -4, i); [skin(f+x, -8, 4, p) for x, p in ((3, -.3), (4.5, .3), (9, -.2), (10.5, .2))]; [rim(f+1.5*j, -15) for j in range(8)]
    hats(372, 456, -9); [play('tpt.sus', m, f, d, -9, .9, -6, 'brass', .15, .03) for f, m, d in ((372, 'A4', 11), (384, 'D5', 11), (396, 'E5', 17), (414, 'C#5', 5), (420, 'D5', 11), (432, 'F#5', 11), (444, 'G5', 11))]; [play('vln.sus', midi(m)+12 if midi(m) < 76 else m, f, d, -13, .8, -6, rel=.15, att=.05) for f, m, d in ((372, 'A4', 11), (384, 'D5', 11), (396, 'E5', 17), (414, 'C#5', 5), (420, 'D5', 11), (432, 'F#5', 11), (444, 'G5', 11))]
    for f in (384, 390, 396, 408, 414, 420, 432, 438, 442): far(f, -7, rnd(.7)); crackle(f, 14, 70, -15)
    [whoosh(f, .3, -8, 3, p, tail=.1) for f, p in ((384, -.4), (408, .4), (432, -.4))]
    # 456 round. The last note does not stop: it is the gas
    boom(456, 3); stroke(456, 'D2', 'F#4', 0, True); crash(456, 0); play('vln.sus', 'D6', 456, 34, -15, .5, -5, rel=.8, att=.02); play('vln.sus', 'A5', 456, 30, -16, .5, -5, rel=.8, att=.02); pad(456, 20, DMAJ, -15, .02, 1.2); gas(462, 700, -36, -15); put('air', (K('cloth2', semis=-8, cut=.3, fade=.2, lp=1500), 475, -8, 0, -9)); [flap(f, g, -9, 0, .3) for f, g in ((484, -16), (492, -14))]
    # 528 a flat at night. The telephone walks on the stone
    for f0 in (PING, PING+10): [put('rattle', (K('chipsStack2', semis=-12+(i % 2), cut=.03, fade=.02, lp=2600), f0+.45*i, -8, .1, -10), (V('Guiro/Guiro_Fast_rr1_Mid', semis=-14, off=.05*(i % 4), cut=.03, fade=.02, lp=900), f0+.45*i, -6, .1, -10)) for i in range(15)]
    chime(PING+1, 'A5', -10, .1, 1.1); chime(PING+4, 'D6', -10, .1, 1.3)
    for i, (f, c) in enumerate(HERS): put('click', (K('ui/click%d' % (1+i % 5), semis=-6+rnd(.8), cut=.08), f, -2, .15, -8), (K('chipLay%d' % (1+i % 3), semis=-3+rnd(1), cut=.05), f, -7, .15, -9))
    sent_(SENT, -1); [tick(f, -21, i) for i, f in enumerate(range(540, 648, 12))]; put('chair', (K('metalPot3', semis=2, cut=.25, fade=.15), 562, -17, -.5, -6))
    # 654 straight up; the number falls
    swoosh(692, -4, 1.35, -9, 0, .25); [put('click', (K('ui/switch%d' % (4+i % 4), semis=6-.45*i, cut=.05), f, -8, 0, -9)) for i, f in enumerate(np.arange(681, 694, 1.))]; put('drum', (P('BDrumNewhit_v6_rr1_Sum', semis=-5, cut=.9, fade=.6), 694, 0, 0, -6)); note(694, 'A4', -7, 2.6, .5); note(694, 'D3', -11, 2.6, .5); far(660, -20, -.4); far(676, -19, .2)
    # 708 five steps
    for i, f in enumerate(range(708, 768, 12)): put('chair', (K('footstep0%d' % (i % 5), semis=-2, cut=.2), f, -4, .12*(-1)**i, -9), (K('cloth%d' % (1+i % 4), semis=3, cut=.12, fade=.06), f+3, -15, .12*(-1)**i, -10)); tick(f+6, -21, i); note(f, ('D4', 'E4', 'F#4', 'A4', 'B4')[i], -9+.5*i, 1.6, .45)
    far(720, -21, -.6); far(748, -21, -.6); gas(700, 772, -24, -20)
    # 768 the door
    put('chair', (K('metalLatch', semis=-3, cut=.25), 770, -3, 0, -7), (K('doorOpen_1', semis=-2, cut=.9, fade=.3), 772, -4, 0, -7), (K('creak2', semis=2, cut=.7, fade=.3), 776, -13, .1, -7)); gas(772, 905, -19, -13); O = 780
    for w, m in (('cb.sus', 'D2'), ('vc.sus', 'D3'), ('vc.sus', 'A3'), ('vla.sus', 'F#4'), ('vln.sus', 'A4'), ('vln.sus', 'D5')): play(w, m, O, 118, -14, .55, -4, rel=1.2, att=.9)
    [harp(O+3*i, m, -10, -.3+.1*i) for i, m in enumerate(('D3', 'A3', 'D4', 'F#4', 'A4', 'D5'))]; [note(f, m, -7, 2.4, .5) for f, m in ((792, 'F#5'), (798, 'E5'), (804, 'D5'), (816, 'A4'), (816, 'D4'), (828, 'B4'), (840, 'D5'), (846, 'E5'), (852, 'F#5'), (864, 'A5'), (888, 'D5'))]; [dot(830+f, k, -5) for f, k in ((24, 'A'), (26.5, 'D'), (29, 'F'))]; pop(861, 7, -7); sent_(888, 1)
RIDE = ((0, 1.), (30, 1.), (54, 0), (168, 0), (228, 1), (276, .5), (290, 1), (300, 4), (338, 3), (372, 0), (456, 0), (470, 2), (528, 5), (600, 6), (648, 5), (694, 4), (768, 4), (780, 1), (912, 1))
if __name__ == '__main__': write(film, END, RIDE, loud=-14.)
