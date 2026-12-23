"""The sound of "The lamp.": 103 beats a minute, D minor, a solo violin and the strings of a war film for a very small thing; the relief in D major. Matches, an air conditioner, chairs, a remote control, a glass, a lighter, a pen: each on its frame.
python ten/lamp/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
import glob, functools
SV = '/opt/phe/samples/vsco/Strings/Solo Violin/Arco Vib/LLVln_ArcoVib_%s_%s.wav'; FD = 'Frame Drum/HDrum%s_rr%d_Sum.wav'; VMS = '/opt/phe/samples/vcsl/Membranophones/Struck Membranophones/'; OD = '/opt/phe/samples/vcsl/Membranophones/Other Membranophones/Ocean Drum/OceanDrum_Sus_%d_Mid.wav'
@functools.lru_cache(64)
def tune(path, m):
    """The real pitch of a recorded note, in Hz."""
    x, sr = sf.read(path); x = x if x.ndim == 1 else x.mean(1); a = int(.5*sr); y = x[a:a+int(1.2*sr)]; Y = np.abs(np.fft.rfft(y*np.hanning(len(y)), 1 << 20)); fr = np.fft.rfftfreq(1 << 20, 1/sr); hz = 440*2**((m-69)/12); k = (fr > hz*.96) & (fr < hz*1.04); return float(fr[k][np.argmax(Y[k])])
KEYS_ = [n+str(o) for o in (3, 4, 5, 6) for n in ('C', 'E', 'G', 'A') if (n+str(o)) not in ('C3', 'E3')]
def solo(m, f, d, g=-6., loud='p', att=.10, rel=.35, pan=-.12, fall=0):
    """One bow of the solo violin: d frames long."""
    k = midi(m); s = min(KEYS_, key=lambda n: abs(midi(n)-k)); p = SV % (s, loud); n = d/24+rel; x, _ = hit(p, 12*np.log2(440*2**((k-69)/12)/tune(p, midi(s))), cut=n+.2, fade=.05); L_ = min(len(x), int(n*SR)); x = x[:L_].copy(); t = np.arange(L_)/SR; e = np.minimum(1, t/att)**1.3*np.clip((n-t)/rel, 0, 1)**1.2; x = x*e[:, None]; mput('solo', (x.astype(np.float32), 0), f, g, pan, -4)
def fdrum(f, g=0., big=True, k=0): put('drum', (hit(VMS+FD % ('L_Hit_v3' if big else 'S_Hit_v2', 1+k % 2), -2 if big else 0, cut=1.3, fade=.8), f, g, 0, -7)); big and put('drum', (P('BDrumNewhit_v5_rr1_Sum', cut=.7, fade=.4), f, g-3, 0, -9))
def air_(f, d, g, k=1, hp=0., lp=0., att=.3, rel=.4, pan=0., tr='air'):
    """Moving air: the grains of an ocean drum."""
    x, sr = sf.read(OD % k, always_2d=True); x = np.repeat(x, 2, 1)[:, :2] if x.shape[1] == 1 else x; a = int(sr*1.2); n = int(d/24*SR); import soxr; x = soxr.resample(x[a:a+int((d/24+.5)*sr)], sr, SR); x = x[:n]; from scipy import signal
    if hp: x = signal.sosfilt(signal.butter(2, hp, 'high', fs=SR, output='sos'), x, axis=0)
    if lp: x = signal.sosfilt(signal.butter(2, lp, 'low', fs=SR, output='sos'), x, axis=0)
    t = np.arange(len(x))/SR; e = np.minimum(1, t/att)*np.clip((d/24-t)/rel, 0, 1); x = x*e[:, None]; x = x/(np.sqrt((x**2).mean())+1e-9)*.1; mput(tr, (x.astype(np.float32), 0), f, g, pan, -12)
def strike(f, g=0., big=True):
    """A match: the scratch, the spit, the flare, the hiss."""
    put('match', (K('cardSlide1', semis=9, cut=.22, fade=.05, hp=1800), f-4.5, g-3, -.2, -14), (K('cardSlide5', semis=13, cut=.20, fade=.05, hp=2500), f-3, g-3, -.1, -14), (V('Guiro/'+GUI, semis=9, cut=.18, fade=.05, hp=1500), f-4, g-12, -.1, -14) if GUI else (K('cardSlide3', semis=7, cut=.2), f-4, g-6, 0, -14))
    air_(f-.3, 16 if big else 8, g-1, 2, hp=2200, att=.012, rel=.5 if big else .25, tr='match'); air_(f, 11, g-3, 3, lp=900, att=.03, rel=.35, tr='match'); put('match', (K('cloth3', semis=-5, cut=.35, fade=.2), f+.5, g-4, 0, -12))
GUI = next((os.path.basename(p)[:-4] for p in sorted(glob.glob(VC+'Guiro/*.wav'))), None)
def puff(f, g=0.): air_(f-1.5, 5, g-6, 1, hp=500, lp=4500, att=.03, rel=.13); 
def film():
    band.tempo(3.5); r = R.r
    # ------------------------------------------------ 0 match 1
    strike(4, 1); solo('D5', 12, 34, -7, 'p', .5, .3); play('vc.sus', 'D3', 10, 38, -19, .4, -5, att=.8, rel=.6); air_(14, 32, -22, 1, hp=1500, att=.3, rel=.3); puff(46, 1); solo('C#5', 48, 9, -11, 'p', .12, .5); play('vc.pizz', 'A2', 49, 5, -12, .6, -6)
    strike(62, 0, False); solo('F5', 64, 6, -9, 'p', .08, .06); puff(70, 2); play('vc.pizz', 'D3', 72, 5, -11, .6, -6); play('cb.pizz', 'D2', 72, 5, -11, .6, -6)
    # ------------------------------------------------ 84 the candle
    [solo(m, f, d, g, 'p', .12, .22) for m, f, d, g in (('A4', 84, 13, -8), ('D5', 98, 6, -7.5), ('E5', 105, 6, -7), ('F5', 112, 12, -6), ('E5', 126, 9, -7))]; pad(84, 28, (('vc.sus', 'D3'), ('vla.sus', 'F3')), -21, .6, .5); pad(112, 22, (('cb.sus', 'Bb1'), ('vc.sus', 'Bb2'), ('vla.trem', 'D4')), -19, .5, .3); put('rattle', (K('metalPot1', semis=5, cut=.10), 96, -21, 0, -12))
    [put('click', (K('ui/switch%d' % (3+k % 5), semis=-6, cut=.05), 112+1.5*k, -17, .1, -10)) for k in range(8)]; put('rattle', (K('doorOpen_1', semis=5, cut=.5, fade=.2, hp=300), 112, -14, .1, -10)); put('click', (tone('glock', midi('A5'), .12, .5, .1), 108, -13, .3, -8)); air_(112, 42, -11, 1, lp=700, att=.9, rel=.5); air_(118, 34, -17, 3, hp=1200, att=.5, rel=.4); whoosh(124, .4, -9, -3, .2, tail=.5); puff(136, 3); play('cb.pizz', 'A1', 137, 6, -7, .7, -6); play('vc.pizz', 'A2', 137, 6, -8, .7, -6)
    # ------------------------------------------------ 154 the great sorrow
    CH = ((154, ('D2', 'D3', 'A3', 'F4', 'A4', 'D5', 'F5')), (182, ('Bb1', 'Bb2', 'F3', 'D4', 'Bb4', 'D5', 'F5')), (210, ('G1', 'G2', 'D3', 'Bb3', 'G4', 'Bb4', 'D5')), (238, ('E1', 'E2', 'Bb2', 'G3', 'C#4', 'G4', 'E5')), (266, ('A1', 'A2', 'E3', 'C#4', 'G4', 'C#5', 'E5')))
    for i, (f, N_) in enumerate(CH):
        d = 28; chord(f, d, N_, -10+i*.8, .22, .5); fdrum(f, -2+i*.7, True, i); fdrum(f+14, -7+i*.7, True, i+1); fdrum(f+21, -11+i, False, i); play('cb.trem', N_[0], f, d, -15+i*1.1, .6, -7, att=.2, rel=.3); [play('hn.sus', m, f, d-1, -13+i*.9, .6, -5, 'brass', att=.25, rel=.4) for m in (N_[2], N_[3])]; timp(f, 'DGGAA'[i], -5+i, .9)
    [solo(m, f, d, g, 'f', .10, .30) for m, f, d, g in (('A5', 154, 20, -4), ('G5', 175, 6, -5), ('F5', 182, 20, -4), ('E5', 203, 6, -5), ('D5', 210, 13, -4), ('Bb5', 224, 13, -3), ('A5', 238, 20, -3), ('G5', 259, 6, -4), ('E5', 266, 13, -3), ('C#6', 280, 12, -2))]
    [play('vla.spic', m, 238+3.5*i, 1.8, -15+.5*i, .6, -10) for i, m in enumerate(('E4', 'G4', 'Bb4', 'G4')*2+('E4', 'A4', 'C#5', 'A4')*2) if 238+3.5*i < 292]
    put('chair', (K('creak1', semis=-9, cut=1.4, fade=.6), 160, -5, -.4, -5), (K('creak2', semis=-11, cut=1.5, fade=.6), 168, -5, .4, -5), (K('creak3', semis=-7, cut=1.2, fade=.5), 178, -7, .1, -5)); riffle([(158+38*u, rnd(.9), 40.) for u in r.random(90)], -16, 4., 40., 'chair', -7, [K('metalClick', semis=-9+s, cut=.12) for s in (0, 2, 5)])
    put('chair', (K('creak3', semis=-3, cut=1.3, fade=.5), 200, -6, .1, -6), (K('metalPot3', semis=-10, cut=.6, fade=.4), 213, -12, .1, -5)); put('drum', (P('BDrumNewhit_v4_rr1_Sum', cut=.5, fade=.3) if os.path.exists(VP+'BDrumNewhit_v4_rr1_Sum.wav') else P('BDrumNewhit_v5_rr1_Sum', cut=.5, fade=.3), 214, -9, .1, -8))
    [by(f, -10-i, -9+i, p) for i, (f, p) in enumerate(((217, -.6), (228, 0), (239, .5)))]; [put('click', (K('chipLay%d' % (1+i), semis=-7, cut=.2, fade=.1), f, -7, p, -6), (K('metalClick', semis=-6, cut=.25, fade=.15), f, -9, p, -5)) for i, (f, p) in enumerate(((224, -.1), (227, .1), (229, .3)))]
    for i, b in enumerate((98, 102, 112, 116, 126, 130)): put('drum', (P('BDrumNewhit_v5_rr1_Sum', semis=-3, cut=.35, fade=.2), 154+b, 1-(i % 2)*2, 0, -12)); i % 2 == 0 and mput('glass', tone('glock', midi('E6'), 1.0, .5, .8), 154+b, -17, .2, -3)
    cymb(292, -4, 1.6); stop(293.4, 294.4, [(0, 0), (293.6, 0), (295, -20), (303, -46), (312, -70)])
    # ------------------------------------------------ 294 nothing. flowers
    [put('rattle', (K('cloth%d' % k, semis=s, cut=.6, fade=.3, hp=350), f, g, p, -12)) for k, s, f, g, p in ((1, 0, 301, -10, -.2), (3, 2, 309, -13, .2), (2, 3, 320, -17, 0))]; put('rattle', (K('cloth4', semis=5, cut=.7, fade=.35, hp=600), 339, -8, .1, -11)); put('click', (K('metalClick', semis=5, cut=.35, fade=.2), 344, -12, .1, -5)); mput('tone', tone('harp', midi('A5'), 1.2, .5, .8), 346, -15, .1, -3)
    # ------------------------------------------------ 364 click
    put('click', (K('metalLatch', semis=7, cut=.2), 365.4, -3, .15, -8), (K('metalClick', semis=9, cut=.4, fade=.25), 367, -5, .2, -5), (V('Finger Cymbals/'+FC, cut=.5, fade=.3) if FC else K('metalClick', semis=12), 367, -17, .2, -5)); put('click', (K('ui/switch7', semis=5, cut=.06), 370, -3, -.1, -10), (V('Ratchet/'+RT, semis=8, cut=.05, fade=.02) if RT else K('chipLay1'), 370, -10, -.1, -10)); air_(371, 10, -9, 2, lp=1600, att=.02, rel=.3); chime(371.2, 'D5', -5, .05, 2.4)
    pad(371, 21, (('vln.sus', 'D5'), ('vla.sus', 'A4')), -22, .6, .4); [(chime(f, m, g, p, 1.8), air_(f, 8, -14, 2, lp=1800, att=.02, rel=.25), mput('tone', tone('glock', midi(m)+12, .8, .6, .6), f, -13, p, -4)) for f, m, g, p in ((392, 'D5', -5, 0), (396, 'F#5', -5, .3), (400, 'A5', -5, -.3), (403, 'D6', -5, .3), (406, 'F#6', -5, -.2))]; put('match', (K('cloth2', semis=8, cut=.15, hp=2000), 396, -12, 0, -10))
    pad(392, 18, (('cb.sus', 'A1'), ('vc.sus', 'A2'), ('vc.sus', 'E3'), ('vla.sus', 'G3'), ('vla.sus', 'C#4'), ('vln.sus', 'G4'), ('vln.sus', 'E5')), -11, .7, .1); cymb(409.8, -5, .7); fdrum(406, -6, False)
    # ------------------------------------------------ 410 applause: chairs and hands
    chord(410, 26, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5', 'F#5'), -8, .04, 1.2); [brass(410, 22, m, -9) for m in ('D5', 'F#4')]; timp(410, 'D', 2, 1.); fdrum(410, 2); crash(410, -2); chime(410, 'D5', -2, 0, 2.6); solo('F#5', 410, 13, -3, 'f'); solo('A5', 424, 16, -3, 'f', .1, .9)
    C_ = [K('metalLatch', semis=-9+s, cut=.13) for s in (0, 3)]+[V('Slapstick/slapstick_quiet_rr%d' % k, semis=-4, cut=.10) for k in (1, 2)]+[K('bookPlace1', semis=-2+s, cut=.12) for s in (0, 3)]; riffle([(411+27*u, rnd(.95), 40.) for u in r.random(200)], -9, 4., 40., 'chair', -7, C_); people(411, 44, 1300, -13, lambda x: x**.95)
    # ------------------------------------------------ 434 nobody saw that
    [play('cb.pizz', m, f, 6, -7, .7, -8) for m, f in (('D2', 434), ('A1', 448), ('B1', 462), ('F#2', 476), ('G1', 490), ('A1', 504))]; [play('vc.pizz', m, f, 5, -10, .6, -8) for m, f in (('F#3', 441), ('F#3', 455), ('D3', 469), ('A3', 483), ('B3', 497), ('C#4', 511))]; [solo(m, f, d, -9, 'p', .07, .15) for m, f, d in (('F#5', 440, 6), ('E5', 447, 3), ('D5', 451, 9), ('A4', 480, 5), ('B4', 486, 5), ('D5', 492, 14))]
    put('rattle', (K('cardSlide7', semis=8, cut=.10, fade=.03, hp=1200), 462.5, -4, -.1, -14), (K('cardSlide3', semis=11, cut=.16, fade=.05, hp=1200), 465.5, -3, 0, -14)); put('click', (K('ui/click2', cut=.05), 469, -13, .1, -12)); mput('tone', tone('glock', midi('D6'), .5, .6, .4), 469, -12, .1, -5)
    riffle([(474+30*u**.8, rnd(.5), 70.) for u in r.random(60)], -17, 6., 70., 'rattle', -14, [K('cardSlide%d' % k, semis=6, cut=.08, fade=.04, hp=1500) for k in (1, 2, 4, 6)]); put('rattle', (K('bookFlip2', semis=-2, cut=.7, fade=.3), 482, -8, 0, -11), (K('cloth4', semis=6, cut=.8, fade=.4, hp=900), 492, -13, 0, -11))
    # ------------------------------------------------ 518 it hops, and runs on
    [harp(520+1.15*i, m, -8+.2*i, -.3+.06*i) for i, m in enumerate(('A6', 'F#6', 'E6', 'D6', 'B5', 'A5', 'F#5', 'E5', 'D5', 'B4', 'A4'))]; air_(520, 16, -13, 2, lp=2200, att=.3, rel=.2); chime(534, 'D5', -3, -.4, 2.)
    PR = ((532, 28, ('D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5')), (560, 28, ('B1', 'B2', 'F#3', 'D4', 'F#4', 'B4', 'D5')), (588, 28, ('G1', 'G2', 'D3', 'B3', 'D4', 'G4', 'B4')), (616, 14, ('E1', 'E2', 'B2', 'G3', 'D4', 'G4', 'E5')), (630, 14, ('A1', 'A2', 'E3', 'C#4', 'E4', 'A4', 'C#5')))
    for i, (f, d, N_) in enumerate(PR): chord(f, d, N_, -17+1.9*i, .5, .5); play('cb.pizz', N_[0], f, 8, -7+i, .7, -8)
    SC = ('D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6', 'B6', 'D7'); n = 58
    for i in range(n): u = i/n; f = 535+101*u; j = int(np.clip(u*11+(0, 2, 1, 3, 2, 4)[i % 6], 0, 15)); harp(f, SC[j], -13+5*u, .7*math.sin(i*.9)); i % 2 == 0 and mput('tone', tone('glock', midi(SC[min(j+5, 15)]), .5, .5, .4), f+.8, -20+5*u, .7*math.sin(i*1.7), -5)
    riffle([(535+103*x, rnd(.9), 60.) for x in r.random(600)], -21, 4., 60., 'cards', -11, [K('cloth%d' % k, semis=12, cut=.05, fade=.03, hp=2500) for k in (1, 2, 3)]+[V('Woodblock/wood_click_mp', semis=9, cut=.04)]); [solo(m, f, d, g, 'f', .14, .4) for m, f, d, g in (('A4', 546, 13, -8), ('D5', 560, 13, -7), ('F#5', 574, 13, -6), ('B5', 588, 20, -5), ('A5', 609, 6, -5), ('G5', 616, 13, -4), ('E5', 630, 12, -4))]; [chime(f, m, -4, p, 2.) for f, m, p in ((588, 'D5', -.5), (612, 'A5', .1), (636, 'F#5', .5))]; [fdrum(f, -9+i, i % 2 == 0, i) for i, f in enumerate((588, 602, 616, 623, 630, 637))]; cymb(643.8, -3, 1.3)
    # 644 there it is
    chord(644, 60, ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5', 'F#5'), -7, .06, 1.6); play('cb.sus', 'D1', 644, 50, -10, .6, -8, att=.1, rel=1.); [brass(644, 40, m, -9) for m in ('A4', 'D5')]; timp(644, 'D', 3, 1.2); fdrum(644, 3); crash(644, 0); [chime(644+i*2, m, -2-i, p, 3.) for i, (m, p) in enumerate((('D5', 0), ('A5', .3), ('D6', -.3)))]; solo('F#5', 644, 26, -3, 'f', .08, .5); solo('A5', 672, 13, -5, 'p', .12, .4); solo('D6', 686, 40, -6, 'p', .3, 1.4)
    [harp(672+d, m, -7-i, p) for i, (d, m, p) in enumerate(((0, 'A4', -.3), (3, 'D5', -.1), (8, 'B4', .1), (11, 'F#5', .3)))]; pop(688, 7, -7); mar(688, 'D5', -9); put('click', (K('ui/switch7', cut=.08), 714, -3, 0, -10), (K('metalClick', semis=7, cut=.06), 714, -12, .1, -10)); chime(716, 'A5', -8, -.15, .9); chime(719, 'D6', -6, .15, 1.2)
    [harp(f, m, -10, p) for f, m, p in ((658, 'D5', -.3), (665, 'F#5', -.1), (700, 'A4', -.3), (707, 'D5', -.1), (714, 'F#5', .1), (721, 'A5', .3), (728, 'D6', 0))]; chord(704, 50, ('G1', 'G2', 'D3', 'B3', 'D4', 'A4', 'F#5'), -14, .8, 1.2); air_(650, 104, -25, 1, hp=1200, att=1., rel=1.)
    # ------------------------------------------------ 756 a draft
    whoosh(764, .7, -5, -5, -.3, tail=1.3); air_(754, 44, -12, 1, lp=1100, att=.6, rel=1.); riffle([(761+27*x, -.9+1.8*x, 60.) for x in r.random(260)], -15, 4., 60., 'cards', -9, [K('cloth%d' % k, semis=4, cut=.09, fade=.05, hp=700) for k in (1, 2, 3)]); [play(w, m, 758, 40, -20, .4, -4, att=.7, rel=1.2) for w, m in (('vln.sus', 'A5'), ('vla.sus', 'D4'), ('vc.sus', 'D3'))]; solo('A5', 768, 12, -11, 'p', .2, .3); solo('F5', 782, 26, -11, 'p', .2, 1.)
    put('match', (K('cardSlide2', semis=4, cut=.25, fade=.1, hp=1500), 833, -10, -.3, -12))
FC = next((os.path.basename(p)[:-4] for p in sorted(glob.glob(VC+'Finger Cymbals/*.wav'))), None); RT = next((os.path.basename(p)[:-4] for p in sorted(glob.glob(VC+'Ratchet/*.wav'))), None)
RIDE = ((0, 1), (60, 0), (84, 1), (150, 1), (154, -1), (238, 0), (292, 1), (296, 3), (360, 4), (366, 2), (392, 1), (410, 0), (430, 0), (436, 2), (516, 2), (530, -1.5), (600, -.5), (640, 1), (644, 2.5), (676, 1.5), (700, .5), (756, 1), (820, 1), (840, 1))
if __name__ == '__main__': from ten.lamp.edit import END; write(film, END, RIDE, gains=dict(solo=6, match=1, glass=0))
