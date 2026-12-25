"""The sound of "2 mm.": 120 bpm. The theatre of Japan for a very small matter: large drums, wooden clappers that get faster and faster, a gong, a zither, and long silences. When the foot touches the string, the string is the zither's.
python ten/twomm/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
from ten.twomm.edit import END, STOP, TOUCH, SHIFT
ZI = VC.split('Idiophones')[0]+'Chordophones/Zithers/Dan Tranh/'
HZ = {'B1': 123.9, 'C#2': 142.2, 'D#2': 159.9, 'F#2': 190.0, 'G#2': 212.8, 'C#3': 288.4, 'D#3': 314.2, 'F#3': 368.9, 'G#3': 413.9, 'B3': 488.9, 'C#4': 552.4, 'D#4': 622.3, 'F#4': 735.9, 'G#4': 828.8, 'B4': 979.4}
def koto(f, m, g=-4., pan=0., cut=1.8, h='ff', send=-6):
    """A plucked string of a long zither (recorded: a dan tranh), tuned to a note."""
    k = midi(m); n = min(HZ, key=lambda q: abs(69+12*np.log2(HZ[q]/440)-k)); mput('tone', hit(ZI+'Normal/%s_%s_1.wav' % (n, h), k-69-12*np.log2(HZ[n]/440), cut, cut*.6), f+hum(.04), g, pan, send)
def sweep(f, name, g=-9., cut=.8, pan=0.): mput('tone', hit(ZI+'Gliss/%s.wav' % name, 1., cut, cut*.5), f, g, pan, -7)
def taiko(f, g=0., st=0., long=True): put('drum', (P('BDrumNewhit_v7_rr1_Sum', semis=3+st, cut=1.1 if long else .3, fade=.7 if long else .15), f, g, 0, -7), (S('drum_tom_lo_hard', semis=-3+st, cut=.5, fade=.3), f, g-3.5, -.06, -8), (V('Cajon/Cajon_hit1_fff_rr1', semis=-7+st, cut=.12), f, g-9, .05, -9))
def rim(f, g=-8., st=0.): put('drum', (P('Claves1_Hit_v2_rr1_Sum', semis=-9+st, cut=.08), f, g, .15, -9), (V('Slapstick/slapstick_quiet_rr1', semis=-2, cut=.06), f, g-7, .15, -12))                   # the stick on the edge of the drum
def kon(f, g=-4., st=0., pan=0.): put('click', (V('Claves/Claves1_Hit_v3_rr1_Mid', semis=-4+st, cut=.30, fade=.2), f, g, pan, -3), (V('Woodblock/wood_click_ff', semis=1+st, cut=.10), f, g-7, pan, -5))              # the clappers of the theatre
def gong(f, g=-8., name='gong_f', cut=3.2, st=0.): mput('air', V('Gong 1/'+name, semis=st, cut=cut, fade=cut*.7), f, g, 0, -8)
def don(f, g=0.): taiko(f, g+1); taiko(f+.25, g-3, 4, False); gong(f, g-10, 'gong_mf', 2.4); koto(f, 'D2', g-3, 0, 2.4); koto(f+.4, 'D3', g-5, .2, 2.); timp(f, 'D', g-3)
def creak(i, f, g): put('chair', (K('creak%d' % (1+i % 3), semis=(4, 7, 2, 9, 5)[i % 5], cut=.22, fade=.12), f, g, .7*((i*7) % 11/5.-1), -9), (K('metalLatch', semis=-2+i % 5, cut=.06), f+4, g-5, .7*((i*5) % 11/5.-1), -11))
def film():
    band.tempo(3.)
    # 0 along the rows
    don(0, -2); [kon(f, -7+4*i/9., 0, -.5+i*.1) for i, f in enumerate((6, 13, 19, 24, 28, 31, 33.4, 35.2, 36.6))]; play('cb.trem', 'D2', 3, 35, -13, .7, -8, rel=.06, att=.6); play('vc.trem', 'A2', 12, 26, -16, .7, -8, rel=.06, att=.6); whoosh(30, .5, -6, -2, 0, tail=.1); [by(f, -15, 2+i, -.6+.3*i) for i, f in enumerate((4, 10, 17, 25))]
    don(38, 1); R.M.choke(50, 52, [(0, 0), (50, 0), (56, -14), (59, -40)]); koto(43, 'A4', -7, .25, 1.6); koto(46, 'D5', -6, .3, 1.8)
    # 60 along the string
    R.M.choke(59, 60, [(0, 0), (59, 0), (60, -60), (60.4, 0)]); sweep(60, 'Gliss_Up_Med_ff_1', -8, .95); [(put('click', (V('Woodblock/wood_click_f_rr%d' % (1+i % 2), semis=-3+2*i, cut=.07), f, -5, -.3+.2*i, -10)), koto(f, m, -9, -.3+.2*i, .5)) for i, (f, m) in enumerate(((63.4, 'D4'), (72.1, 'G4')))]; whoosh(80, .4, -7, 3, 0, tail=.05)
    R.M.choke(81.6, 82.4, [(0, 0), (81.6, 0), (82.6, -60), (STOP-.4, -60), (STOP-.1, 0)]); don(STOP, 3); kon(STOP+3, -5); kon(STOP+5, -8, -2); koto(96, 'D#3', -8, -.2, 1.6); koto(99, 'D3', -9, -.2, 1.6)
    # 108 three doors, three looks
    for i, (f, m, m2) in enumerate(((109, 'A4', 'A#4'), (121, 'G4', 'D#4'), (133, 'D4', 'D#4'))):
        put('chair', (K('drawKnife%d' % (1+i), semis=-9, cut=.18, fade=.08, lp=4200), f, -9, .4*(-1)**i, -10), (K('doorClose_%d' % (1+i), semis=3-i, cut=.16), f+5, -7, .4*(-1)**i, -9)); taiko(f+1, -4+i, 2-i, False); koto(f+5, m, -6, .3*(-1)**i, .7); koto(f+7.5, m2, -5, .3*(-1)**i, 1.2)
    taiko(145, 0); rim(147.5); rim(149, -10); [mput('hat', SHAKE[i % 4](), 142+1.5*i+hum(.2), -17+.5*i, .3*(-1)**i, -9) for i in range(15)]; play('vc.trem', 'D3', 140, 25, -15, .6, -7, rel=.05, att=.5); play('vla.trem', 'D#4', 143, 22, -17, .6, -7, rel=.05, att=.5); [rim(f, -12+i) for i, f in enumerate((154, 158, 161, 163.4, 165, 166.2))]
    # 168 in the dark
    R.M.choke(166.6, 167.4, [(0, 0), (166.6, 0), (168, -60), (168.2, 0)]); taiko(168, 1, -3); gong(168, -9, 'gong_p', 3.); play('cb.trem', 'D2', 168, 35, -11, .6, -8, rel=.05, att=.3); play('cb.sus', 'D#2', 178, 25, -15, .6, -8, rel=.05, att=.6); [taiko(f, g, -4, False) for f, g in ((180, -6), (183, -9), (192, -4), (195, -7))]; koto(176, 'D#4', -8, .3, 1.4); koto(187, 'D4', -8, .3, 1.6); koto(198, 'A3', -8, -.3, 1.2); roll(182, 203, -26, -13, 1.5)
    # 204 silence
    R.M.choke(203, 203.8, [(0, 0), (203, 0), (204, -50), (206, -60), (206.5, 0)]); kon(207, -9, -3); pop(226.5, 12, -9, .1); mput('tone', tone('glock', midi('D7'), .3, .6, .3), 226.5, -13, .1, -4)
    # 228 two millimetres
    play('vln.trem', 'A4', 230, 36, -19, .5, -6, rel=.04, att=.9); play('vla.trem', 'D#4', 242, 24, -18, .6, -6, rel=.04, att=.6); play('cb.trem', 'D2', 234, 32, -12, .8, -8, rel=.04, att=.7); taiko(230, -6, 0); [kon(f, -12+.75*i, -1+.12*i, .2) for i, f in enumerate((234, 240, 245, 249, 252.4, 255.2, 257.4, 259.2, 260.7, 262, 263.1, 264.1, 265))]; put('chair', (K('creak2', semis=3, cut=.5, fade=.3), 238, -13, 0, -9), (K('creak1', semis=6, cut=.4, fade=.3), 254, -14, 0, -9)); roll(250, 265.5, -22, -9, 1.)
    R.M.choke(265.6, 266.3, [(0, 0), (265.6, 0), (266.6, -60), (TOUCH-.6, -60), (TOUCH-.2, 0)]); koto(TOUCH, 'D4', 5, 0, 2.6, send=-3); koto(TOUCH+.15, 'D5', 0, .15, 2.4, send=-4); kon(TOUCH, -9, 5); chime(TOUCH+.2, 'D6', -9, .1, 1.8); koto(277, 'A4', -9, .25, 1.8, 'mf'); koto(282, 'D5', -10, .3, 1.8, 'mf')
    # 288 all of them
    R.M.choke(287, 287.8, [(0, 0), (287, 0), (288, -30), (288.2, 0)]); don(288, 1); [creak(i, 294+1.05*(i//2)+hum(.3), -13+.12*i) for i in range(40)]; play('cb.trem', 'D2', 290, 30, -14, .6, -8, rel=.3, att=.5); gong(323, -5, 'gong_f', 4.); taiko(323, 1, -2)
    for w, n in (('cb.sus', 'D2'), ('vc.sus', 'A2'), ('vc.sus', 'D3'), ('vla.sus', 'G3'), ('vla.sus', 'A3'), ('vln.sus', 'D4')): play(w, n, 312, 56, -15, .5, -4, rel=.5, att=.5)
    [koto(f, m, -5, .12*(-1)**i, 1.5) for i, (f, m) in enumerate(((313, 'A4'), (316, 'A#4'), (319, 'A4'), (324, 'G4'), (331, 'D#4'), (334, 'D4'), (337, 'D#4'), (340, 'D4')))]; koto(340, 'D3', -7, 0, 2.); [taiko(f, g, -4, False) for f, g in ((348, -5), (351, -8), (360, -5), (363, -8))]; kon(354, -9, -3)
    # 372 and another one
    R.M.choke(369, 371, [(0, 0), (369, 0), (372, -60), (372.2, 0)]); sweep(372, 'Gliss_Dwn_Med_ff_1', -8, .45); whoosh(380, .35, -7, 3, 0, tail=.05); [koto(f, m, -9, 0, .4) for f, m in ((373., 'A4'), (376., 'G4'))]; R.M.choke(380.6, 381.4, [(0, 0), (380.6, 0), (381.6, -60), (383.6, -60), (383.9, 0)]); don(384, 3); kon(386, -5, 2); R.M.choke(394.4, 395.2, [(0, 0), (394.4, 0), (396, -34), (396.2, 0)])
    # 396 the answer
    O = 396; taiko(O, -2); hitall(O+1, 'D2', 'A4', -5); [(koto(O+f, m, -5, -.2+.2*i, 1.2), mput('tone', tone('glock', midi(m)+12, .5, .8, .4), O+f, -12, 0, -5)) for i, (f, m) in enumerate(((9, 'A4'), (11, 'D5'), (13, 'A5')))]
    groove(O+24, 16, -2, (0, 3, 6, 10), (4, 12), ghosts=False); groove(O+72, 8, -2, (0, 3, 6), (4,), ghosts=False); bass(O+24, ((0, 'D2', 3), (3, 'D2', 2), (6, 'A2', 2), (8, 'G2', 3), (11, 'D#2', 2), (14, 'D2', 2), (16, 'D2', 3), (19, 'D2', 2), (22, 'A2', 2)), -1)
    [koto(O+24+3*i, m, -6-(0 if i % 4 == 0 else 1.5), .25*(-1)**i, .8) for i, m in enumerate(('D5', None, 'A4', 'A#4', 'A4', None, 'G4', 'D#4', None, 'D4', 'D#4', 'G4', 'A4', None, None, None, 'A4', 'A#4', 'D5', 'A#4', 'A4', None, 'D5', None)) if m]; pop(O+17, 7, -7)
    kon(SHIFT, -2, 3); rim(SHIFT-3, -9); chime(SHIFT+.3, 'D6', -8, .2, 1.4); put('click', (K('ui/switch7', cut=.08), O+60, -2, 0, -10), (K('metalClick', semis=7, cut=.06), O+60, -12, .1, -10)); chime(O+61, 'A5', -8, -.15, .9); koto(O+90, 'A4', -9, .2, .8); koto(O+93, 'D#4', -9, -.2, .8)
RIDE = ((0, 0), (56, 0), (60, 1.5), (82, 1.5), (84, 0), (108, 1), (166, 1), (168, 2), (203, 2), (206, 3), (228, 3), (264, 2), (270, 1), (288, 0), (324, 0), (330, 1.5), (370, 1.5), (384, 0), (396, 0), (492, 0))
if __name__ == '__main__': write(film, END, RIDE, loud=-14.3)
