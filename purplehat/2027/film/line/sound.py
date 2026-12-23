"""The sound of "Drop us a line.": 144 bpm, 10 frames to a beat, one word to a bar, 760 frames, circular. Drum kit, double bass, upright piano, harp, marimba, tabla, strings and brass, and the noise of every thing in the picture.
At "deadline" the whole band stops like a tape under a thumb; when the doors open it comes back with everybody in it.
python sound.py <out.wav>          recorded instruments and objects only (CC0), no synthesiser"""
import os, sys, functools; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..', H+'/../remember/sound']
from reels import sound as R
from reels.sound import *
from orch import load
_midi = midi
def midi(n): return _midi(n) if isinstance(n, str) else n
N = 760; Q = 2.5                                                                                  # frames to a sixteenth
KICK, SNARE, HATC, HATO, SPLASH = 'drum_heavy_kick', 'drum_snare_hard', 'drum_cymbal_closed', 'drum_cymbal_open', 'drum_splash_hard'
PIANO = '/opt/phe/samples/vsco/Keys/Upright Piano/Player_dyn%d_rr1_%03d.wav'                      # file 000 = the lowest A, two half tones a file
@functools.lru_cache(2000)
def piano(m, dur, hard=.8, rel=.12):
    """One key of the upright piano, at -20 dB."""
    i = min(range(0, 45, 2), key=lambda i: abs((108 if i == 44 else 21+2*i)-m)); k = 108 if i == 44 else 21+2*i; from_ = load(PIANO % (1+min(2, int(hard*3)), i), m-k); n = int((dur+rel)*SR); x = from_[:n].copy(); r = min(len(x), int(rel*SR)); x[-r:] *= (np.linspace(1, 0, r)**1.5)[:, None]; return (x*db(-20-loud(x, .06))).astype(np.float32), attack(x)
def film(D):
    M, r = R.M, R.r; rnd = lambda a: float(r.uniform(-a, a))
    # ------------------------------------------------ the kit
    def kick(f, g=0.): put('drum', (S(KICK, cut=.28, fade=.08), f, -1+g, 0, -20), (P('BDrumNewhit_v5_rr1_Sum', cut=.26), f, -5+g, 0, -18))
    def snare(f, g=0., k=0): put('drum', (S(SNARE, cut=.22, fade=.08), f, -4+g, .05, -12), (V('Claps/Clap_rr%d' % (1+k % 6)), f+rnd(.08), -7+g, -.1, -9))
    def hat(f, g=0., o=False): M.put('hat', S(HATO if o else HATC, cut=.16 if o else .06), f+rnd(.05), g, .22, -18)
    def tom(f, k, g=0.): M.put('drum', S('drum_tom_%s_hard' % k, cut=.35), f, -3+g, dict(hi=.3, mid=0, lo=-.3)[k], -12)
    def crash(f, g=0.): M.put('air', S(SPLASH, cut=1.4, fade=.8), f, -7+g, .2, -8)
    def groove(a, n=16, g=0., K_=(0, 3, 6, 10), C=(4, 12), hats_=True, tab=True, ghosts=True):
        """One bar of sixteenths from frame a."""
        for i in range(n):
            f = a+Q*i
            if i in K_: kick(f, g+(0 if i == 0 else -1.5))
            if i in C: snare(f, g, i)
            if hats_: (i % 2 == 0) and hat(f, -11+g+(3 if i % 4 == 2 else 0), i % 16 == 14); M.put('hat', pick(SHAKE)(), f+rnd(.1), -17+g+(2 if i % 4 == 2 else 0), -.3, -20)
            if ghosts and i in (7, 9, 15): M.put('drum', S('drum_snare_soft', cut=.10), f, -17+g, .05, -14)
        if tab: [M.put('tabla', T(b, cut=.30, fade=.12), a+Q*o+hum(.06), -9+g+x, -.2 if b[:3] == 'ghe' else .2, -12) for o, b, x in ((0, 'ghe4', 0), (2, 'te1', -3), (3, 'na', -1), (5, 'te2', -4), (6, 'ghe8', 0), (6, 'na_s', -3), (8, 'na', -1), (10, 'ghe2', 0), (11, 'te1', -3), (13, 'na', -2), (14, 'tas1', -2), (15, 'te2', -4)) if o < n]
    # ------------------------------------------------ the band
    def bass(a, L, g=0.): [(play('cb.pizz', m, a+Q*i, d, g, .9, -16), play('vc.pizz', midi(m)+12, a+Q*i, d*.8, g-3, .8, -14)) for i, m, d in L]
    def keys(f, N_, d=2.2, g=-6.5, hard=.75, send=-10): [M.put('tone', piano(midi(m) if isinstance(m, str) else m, round(d/24, 4), hard), f+hum(.05), g-(0 if i else 1), -.15+.1*i, send) for i, m in enumerate(N_)]
    def stabs(a, N_, at_=(3, 6, 10, 14), g=-6.5): [(keys(a+Q*i, N_, 2., g-(0 if i in (3, 10) else 2)), [play('vla.spic' if j < 2 else 'vln.spic', m, a+Q*i, 1.6, g-4.5, .75, -10) for j, m in enumerate(N_)]) for i in at_]
    def mar(f, m, g=-4., d=5, h=0): play('marimba', m, f, d, g, .85, -8, 'tone', .4, pan=rnd(.35)); h and play('glock', midi(m)+12, f, d, g-9, .8, -6, 'tone', .5, pan=.2)
    def harp(f, m, g=-5., pan=-.3): M.put('tone', tone('harp', midi(m), .9, .8, .5), f+hum(.05), g, pan, -7)
    def run(a, step, L, g=-6., w=mar, up=0.): [w(a+step*i, m, g+up*i) for i, m in enumerate(L)]
    def hitall(f, lo, hi, g=0., long=False): stroke(f, lo, hi, g, long); kick(f, g+1); snare(f, g-2); keys(f, (midi(lo), midi(lo)+12, midi(hi)-12, hi), 5, -5+g, .95)
    arp = lambda a, L, n, g, who='vla.spic', st=Q: [play(who, L[i % len(L)], a+st*i, 1.5, g-(0 if i % 4 == 0 else 2.5), .65, -11) for i in range(n)]
    key = lambda f, g=-6., i=0: put('click', (K('ui/click%d' % (1+i % 5), semis=-3+rnd(1.2), cut=.05), f, g, .1, -14), (K('chipLay%d' % (1+i % 3), semis=2+rnd(1), cut=.04, hp=500), f, g-5, .1, -14))
    pop = lambda f, st=0, g=-6., pan=0.: put('click', (K('chipLay2', semis=st, cut=.06), f, g, pan, -12), (V('Woodblock/wood_click_mp', semis=st-5, cut=.08), f, g-6, pan, -12))
    # ------------------------------------------------ 0 the message. Only the cursor
    [key(f, g, i) for i, (f, g) in enumerate(((0, -17), (10, -22), (14, -17)))]
    # 20 the line lets go and runs; everything else hangs, falls, bounces off it
    whoosh(23, .3, -10, 4, .2, tail=.2); run(20, Q, ('D6', 'B5', 'A5', 'F#5', 'E5', 'D5', 'B4', 'A4', 'F#4', 'E4', 'D4'), -5); [harp(20+Q*i, m, -11) for i, m in enumerate(('F#6', 'D6', 'B5', 'A5', 'F#5', 'E5', 'D5'))]; [hat(20+5*i, -13+i*.6) for i in range(8)]; bass(20, ((0, 'D2', 4), (6, 'A1', 2), (8, 'B1', 4), (14, 'A1', 2)), -4); [kick(f, -5) for f in (20, 40)]; put('rattle', (K('cloth2', semis=5, cut=.4, fade=.2, hp=900), 27, -15, -.3, -12), (K('cloth3', semis=6, cut=.4, fade=.2, hp=900), 36, -15, .3, -12))
    for i, (f, st, p) in enumerate(((36.8, 7, .1), (37.6, 4, .25), (38.6, 9, .4), (39.6, 2, .3))): put('chair', (V('Slit Drum/LogDrumHi_MedM_v2_rr1_Sum', semis=st-5, cut=.18), f, -6, p, -10), (V('Woodblock/wood_click_f_rr1', semis=st-9, cut=.08), f, -9, p, -12))
    [tom(45+Q*i, k, -4+i*.8) for i, k in enumerate(('hi', 'hi', 'mid', 'mid', 'lo', 'lo'))]; [snare(50+Q*i, -9+2*i, i) for i in range(4)]; whoosh(58, .35, -7, 2, tail=.1); crash(60, 0)
    # ------------------------------------------------ 60 out: paper stands up
    groove(60); bass(60, ((0, 'D2', 4), (3, 'D2', 2), (6, 'F#2', 3), (10, 'A2', 3), (12, 'D2', 2), (14, 'C#2', 2))); stabs(60, ('A3', 'D4', 'F#4')); GA = [K('cardPlace%d' % k, semis=s, cut=.05, fade=.03, hp=300) for k in (1, 2, 4) for s in (0, 2)]
    for i in range(5): f = 71+2.5*i; put('cards', (K('cardPlace%d' % (1+i % 4), semis=-7+1.6*i, cut=.12), f, -3, .5*(-1)**i, -9), (K('cardPlace%d' % (1+(i+2) % 4), semis=-2+1.6*i, cut=.07), f+.15, -8, -.4*(-1)**i, -11), (K('cardSlide%d' % (1+i), semis=-2+i, cut=.16), f-2.4, -9, .5*(-1)**i, -11), (K('bookClose', semis=3+i, cut=.10), f, -9, 0, -9))          # five gates snap upright
    run(80, 5, ('A4', 'D5', 'F#5'), -2, lambda f, m, g: mar(f, m, g, h=1)); [by(f, -11.5, 1.5+i, .5*(-1)**i) for i, f in enumerate((79, 84, 88, 93, 97))]
    # ------------------------------------------------ 100 head: ink under a blade
    groove(100); bass(100, ((0, 'B1', 4), (3, 'B1', 2), (6, 'D2', 3), (10, 'F#2', 3), (12, 'B1', 2), (14, 'A1', 2))); stabs(100, ('F#3', 'B3', 'D4', 'F#4')); put('rattle', (K('cloth4', semis=-6, cut=.75, fade=.25), 101, -5, -.2, -12), (K('cardSlide5', semis=-9, cut=.6, fade=.2), 103, -6, .2, -12), (K('cardSlide1', semis=-7, cut=.5, fade=.2), 110, -8, .3, -12))
    timp(108, 'D', -1); slap(108, 0, -2); play('tbn.stac', 'B2', 108, 3, -6, .95, -9, 'brass'); play('hn.stac', 'F#4', 108, 3, -8, .95, -9, 'brass'); by(119, -9, -2, .3); run(120, 5, ('B4', 'D5', 'F#5'), -3, lambda f, m, g: mar(f, m, g, h=1)); whoosh(139.5, .5, -8, 0, tail=.15)
    # ------------------------------------------------ 140 on: a phone comes apart
    groove(140, 20, -1, (0, 6, 10, 16), (4, 12)); bass(140, ((0, 'G1', 4), (3, 'G1', 2), (6, 'B1', 3), (10, 'D2', 3), (12, 'G1', 3), (16, 'A1', 2), (18, 'C#2', 2)), -1); stabs(140, ('G3', 'B3', 'D4', 'F#4'), (3, 6, 10, 14, 18), -7); pop(149, 0, -5, -.3); [key(154+1.6*i, -3, i) for i in range(4)]; put('click', (K('ui/switch7', cut=.08), 154.5, 1, 0, -10), (K('metalLatch', semis=7, cut=.05), 154.5, -7, 0, -12)); pop(152, 3, -7, .2); pop(157, -3, -7, -.5); pop(165, 5, -6, .5); put('click', (K('ui/switch2', semis=-3, cut=.08), 162, 0, .1, -10)); whoosh(168, .3, -9, 5, .4, tail=.25); put('cards', (K('cardFan1', semis=3, cut=.4, fade=.15), 164, -8, .3, -11), (K('cardPlace1', cut=.1), 173, -5, .3, -10)); run(160, 5, ('D5', 'G5', 'B5'), -4, lambda f, m, g: mar(f, m, g, h=1)); run(180, Q, ('A4', 'C#5', 'E5', 'A5'), -5, harp, 1); whoosh(188, .45, -7, 6, .5, tail=.12)
    # ------------------------------------------------ 190 air: the drums stay on the ground
    pad(190, 38, (('cb.sus', 'E2'), ('vc.sus', 'E3'), ('vc.sus', 'B3'), ('vla.sus', 'D4'), ('vla.sus', 'G4'), ('vln.sus', 'B4'), ('vln.sus', 'F#5')), -13, .25, .5); swoosh = lambda f, st, l, g, p, tl: M.put('air', swell(PI+'ambi_dark_woosh.flac', l, tl, st), f, g, p, -12); swoosh(196, 5, .5, -9, -.3, 1.1); put('tone', (pitched(VC+'Hand Chimes/sus_F#5_r01_main.wav', 1481.7, 'F#5', cut=1.0, fade=.6), 200, -4, .2, -4), (pitched(VC+'Hand Chimes/sus_D5_r01_main.wav', 1173., 'D5', cut=1.2, fade=.7), 210, -4, .2, -4)); [harp(190+Q*i, m, -9+(0 if i % 4 == 0 else -3), -.3+.04*i) for i, m in enumerate(('E3', 'B3', 'D4', 'G4', 'B4', 'D5', 'F#5', 'B5', 'G5', 'D5', 'B4', 'G4', 'D4', 'G4', 'B4', 'D5'))]; [hat(190+5*i, -17) for i in range(8)]; [M.put('drum', S('drum_bass_soft', cut=.3), f, -7, 0, -14) for f in (190, 210)]; by(222, -9, -3, .4); play('vln.trem', 'E5', 215, 15, -17, .5, -6, rel=.1, att=.4)
    # ------------------------------------------------ 230 power: the cable races, the plug finds its socket
    for i in range(9): f = 230+Q*i; kick(f, -8+.5*i) if i % 2 == 0 else None; M.put('drum', S('drum_snare_soft', cut=.10), f, -16+1.0*i, .05, -14); hat(f, -14+.6*i); play('cb.spic', 'A1', f, 1.8, -5+.4*i, .85, -14); play('vc.spic', 'A2', f, 1.6, -7+.4*i, .8, -13); i % 2 or keys(f, ('A2', 'E3', 'G3', 'D4'), 1.8, -13+.6*i)
    put('chair', (V('Guiro/Guiro_Slow_rr2_Mid', semis=-3, cut=.8, fade=.2), 231, -12, 0, -14)); arp(230, ('A4', 'D5', 'E5', 'G5'), 9, -11, 'vln.spic'); whoosh(252, .5, -9, 3, .2, tail=.02); M.choke(252.6, 253.6, [(0, 0), (253, 0), (256, -20), (262, -60)])
    clack(254, 0, 2); put('chair', (V('Anvil/Anvil_Hit1_v2_rr1_Mid', cut=.35, fade=.2), 254, -6, 0, -8), (K('metalLatch', semis=-4), 254, 2, .1, -9), (K('doorClose_2', semis=-5, cut=.3), 254, -3, 0, -8)); [put('click', (K('ui/switch%d' % k, cut=.06), f, -3, p, -10)) for f, k, p in ((255.5, 4, -.4), (256.6, 9, .4))]
    hitall(257.5, 'D2', 'A4', 0); timp(257.5, 'D', 1); crash(257.5, 0); [snare(260+Q*i, -8+1.8*i, i) for i in range(4)]; bass(257.5, ((0, 'D2', 3), (3, 'F#2', 2), (4, 'A2', 2)), 0); run(260, Q, ('D5', 'F#5', 'A5', 'D6'), -4, lambda f, m, g: mar(f, m, g, h=1))
    # ------------------------------------------------ 270 sky: every tube is a note
    pad(270, 40, (('cb.sus', 'B1'), ('vc.sus', 'B2'), ('vc.sus', 'F#3'), ('vla.sus', 'A3'), ('vla.sus', 'D4'), ('vln.sus', 'F#4')), -13, .5, .3); SKY = ('B3', 'D4', 'F#4', 'A4', 'B4', 'D5', 'F#5', 'A5', 'B5', 'D6', 'F#6')
    for i, m in enumerate(SKY): f = 270+Q*i; mar(f, m, -5+.2*i, 6, 1); harp(f, midi(m)-12, -8, .5*(-1)**i); put('click', (K('ui/switch%d' % (4+i), semis=2, cut=.05), f, -9, .6*(-1)**i, -10), (V('Finger Cymbals/Fing_Cymb', semis=-2+i % 3, cut=.5, fade=.3), f, -17, .6*(-1)**i, -5))
    [kick(f, -2) for f in (270, 280, 290, 300)]; [snare(f, -3, i) for i, f in enumerate((280, 300))]; [hat(270+5*i, -12) for i in range(8)]; bass(270, ((0, 'B1', 6), (6, 'B1', 2), (8, 'A1', 6), (12, 'F#1', 4)), -2); arp(290, ('F#5', 'D5', 'B4', 'A4'), 6, -12, 'vln.spic'); roll(297.5, 310, -20, -7, 1.25); whoosh(308.6, .7, -5, -3, 0, tail=.05); [tom(302.5+Q*i, k, -2) for i, k in enumerate(('hi', 'mid', 'lo'))]
    # ------------------------------------------------ 310 bass: nothing but the bass line, and it is loud
    M.choke(309.2, 310, [(0, 0), (309.8, 0), (313, -20), (320, -60)])
    for i, (o, m, d) in enumerate(((0, 'E1', 5), (3, 'E2', 2), (4, 'E1', 4), (6, 'G1', 2), (8, 'A1', 4), (10, 'B1', 3), (12, 'D2', 3), (13, 'B1', 1.5), (14, 'E2', 3))):
        f = 310+Q*o; play('cb.pizz', midi(m)+(12 if midi(m) < 28 else 0), f, d, 4, .98, -15); play('cb.spic', midi(m)+(12 if midi(m) < 28 else 0), f, d, 1, .95, -15); play('vc.pizz', midi(m)+12, f, d, 0, .9, -14); play('tba.stac', midi(m)+12, f, 2.4, -3, .9, -13, 'brass'); keys(f, (midi(m)+(12 if midi(m) < 28 else 0), midi(m)+12), d, -4, .95, -16)
    for f, g in ((310, 2), (320, 1), (330, 2), (335, 0), (340, 2)): kick(f, g); put('drum', (S('drum_tom_lo_hard', semis=-5, cut=.4, fade=.2), f, -1+g, 0, -14), (S('drum_bass_hard', cut=.4, fade=.2), f, -2+g, 0, -14)); riffle([(f+1.5+5*u, rnd(.9), 90.) for u in r.random(26)], -15, 3., 90., 'hat', -12, SAND)
    [snare(f, 1, i) for i, f in enumerate((320, 340))]; [hat(310+Q*i, -12+(3 if i % 4 == 2 else 0)) for i in range(16)]; [snare(345+1.25*i, -10+2*i, i) for i in range(4)]; crash(310, 1)
    # ------------------------------------------------ 350 life: one thin line, then a heart
    M.choke(349.4, 350.4, [(0, 0), (350, 0), (356, -16), (368, -60)]); play('vln.sus', 'D6', 350, 11, -17, .4, -4, rel=.2, att=.2); M.put('tone', pitched(GL+'glass4_D5_Slow_2_Main.wav', 1177.9, 'D6', cut=.5, fade=.2), 351, -16, 0, -4); play('vc.pizz', 'D3', 355, 3, -10, .6, -8)
    for f, g in ((360, 0), (367, -4), (380, 1), (387, -3)): put('drum', (P('BDrumNewhit_v3_rr1_Sum', semis=-2, cut=.45, fade=.2), f, 1+g, 0, -9), (S('drum_bass_soft', semis=-3, cut=.35, fade=.15), f, -2+g, 0, -10))
    pad(360, 41, (('cb.sus', 'G1'), ('vc.sus', 'G2'), ('vc.sus', 'D3'), ('vla.sus', 'B3'), ('vla.sus', 'F#4'), ('vln.sus', 'A4')), -10, .7, .6); pad(380, 21, (('vln.sus', 'D5'), ('vla.sus', 'E4')), -14, .5, .6); play('hn.sus', 'D4', 370, 28, -14, .5, -6, 'brass', .4, .5)
    [harp(367+Q*.8*i, m, -8-.2*i, -.5+.07*i) for i, m in enumerate(('G3', 'B3', 'D4', 'F#4', 'A4', 'B4', 'D5', 'F#5', 'A5', 'B5', 'D6', 'F#6'))]; [mar(f, m, -11) for f, m in ((380, 'A4'), (385, 'D5'), (390, 'F#5'))]
    # ------------------------------------------------ 400 up: one after another they lift their heads
    kick(400, -1); [kick(f, -4+i) for i, f in enumerate((410, 420, 430))]; bass(400, ((0, 'E2', 5), (4, 'E2', 3), (8, 'A1', 4), (11, 'A1', 2)), -1); pad(400, 33, (('vc.trem', 'E3'), ('vla.trem', 'B3'), ('vln.trem', 'G4')), -16, .5, .1)
    for i in range(12): f = 402.5+Q*.85*i; put('chair', (K('metalClick', semis=-2+i*.8, cut=.06), f, -5+.2*i, .7*(-1)**i, -10), (K('beltHandle%d' % (1+i % 2), semis=3, cut=.10), f, -11, .7*(-1)**i, -11)); play('vln.spic' if i > 5 else 'vla.spic', ('E4', 'G4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5', 'C#6', 'D6', 'E6', 'G6')[i], f, 1.6, -7+.3*i, .75, -9); mar(f, ('E4', 'G4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5', 'C#6', 'D6', 'E6', 'G6')[i], -8+.2*i)
    roll(410, 429, -20, -6, 1.25); whoosh(431, .3, -6, 1, tail=.12); stroke(434, 'A1', 'C#5', 0); kick(434, 1); snare(434, 0); keys(434, ('A1', 'A2', 'G3', 'C#4', 'E4'), 5, -5, .95); put('chair', (K('metalLatch', semis=3), 434, 0, 0, -8)); play('vln.trem', 'G5', 434, 8, -9, .8, -8); play('vla.trem', 'C#5', 434, 8, -10, .8, -8); play('cb.trem', 'A1', 434, 8, -6, .8, -12); cymb(440, -5, .7); [M.put('hat', S(HATC, cut=.06), 435+1.25*i, -12+i, .2, -16) for i in range(5)]
    # ------------------------------------------------ 440 dead: (a second desk, untouched by the tape) the room holds its breath
    M, R.M = D, D
    glass_ = lambda m, f, d, g: M.put('tone', pitched(GL+'glass4_D5_Slow_2_Main.wav', 1177.9, m, cut=d/24, fade=1.), f, g, 0, -3)
    glass_('A5', 447, 44, -18); play('vln.sus', 'E6', 450, 52, -25, .3, -2, rel=.3, att=1.); play('cb.trem', 'A1', 455, 54, -19, .35, -8, rel=.05, att=1.4)
    [put('drum', (K('doorClose_3', semis=-8, cut=.20, fade=.08), f, -9+2.5*i, 0, -5)) for i, f in enumerate((480, 490, 500))]; put('chair', (K('bookClose', semis=-5, cut=.25), 340, -1, 0, -8)); by(232, -13, -6, 0)          # the frame shuts a step; the press; the frame narrows
    for i, f in enumerate((480, 490, 500)): put('chair', (V('Woodblock/wood_click_f_rr2', semis=-3-(i % 2), cut=.10), f, 0+i, 0, -3), (V('Claves/Claves1_Hit_v2_rr1_Mid', semis=-7, cut=.08), f, -8+i, 0, -3), (K('ui/switch%d' % (12+i), cut=.05), f, -4+i, .1, -6)); put('drum', (P('BDrumNewhit_v2_rr1_Sum', cut=.4), f, -7+2.*i, 0, -6))
    swl = swell(VC+'Suspended Cymbal 1/susCymb1_cresc_1.5s.wav', .38, .01); M.put('air', swl, 509.6, -7, 0, -10); M.choke(509, 509.8, [(0, 0), (509.4, 0), (511, -20), (516, -60)])
    # 510 everything lands, in order
    put('drum', (P('BDrumNewhit_v7_rr1_Sum', cut=.8, fade=.4), 510, 4, 0, -7), (S('drum_bass_hard', semis=-3, cut=.6, fade=.3), 510, 1, 0, -8), (V('Cajon/Cajon_hit1_fff_rr1', cut=.25), 510, 1, 0, -8)); timp(510, 'D', 2, .9); [slap(510+u, -3-i, rnd(4), p) for i, (u, p) in enumerate(((0, 0), (.35, -.5), (.7, .5), (1.2, -.2)))]; [clack(510+abs(rnd(1.1)), -8, rnd(3), rnd(.9), -6, False, -9) for _ in range(9)]; [cup(i % 5, 510.3+.5*i, -9-i) for i in range(4)]; put('cards', (K('bookPlace2', semis=-3), 510.2, -3, -.3, -8), (K('cardFan2', cut=.5, fade=.2), 511, -9, .4, -9), (K('handleCoins2', cut=.5, fade=.3), 512, -13, .5, -9)); put('chair', (K('metalPot2', semis=5, cut=.9, fade=.6), 511.5, -13, .5, -7))
    # ------------------------------------------------ 520 finish: the doors
    put('drum', (K('doorOpen_1', semis=-5, cut=.8, fade=.3), 517, -5, 0, -6)); whoosh(520, .35, -4, -2, 0, tail=.5); crash(520, 3); hitall(520, 'D2', 'F#4', 2, True); timp(520, 'D', 3)
    CH = ((520, 'D2', ('F#3', 'A3', 'D4', 'F#4'), DMAJ), (560, 'B1', ('F#3', 'B3', 'D4', 'F#4'), (('cb.sus', 'B1'), ('vc.sus', 'B2'), ('vc.sus', 'F#3'), ('vla.sus', 'B3'), ('vla.sus', 'D4'), ('vln.sus', 'F#4'))), (580, 'G1', ('G3', 'B3', 'D4', 'G4'), (('cb.sus', 'G1'), ('vc.sus', 'G2'), ('vc.sus', 'D3'), ('vla.sus', 'B3'), ('vla.sus', 'D4'), ('vln.sus', 'G4'))), (600, 'A1', ('G3', 'A3', 'C#4', 'E4'), (('cb.sus', 'A1'), ('vc.sus', 'A2'), ('vc.sus', 'E3'), ('vla.sus', 'A3'), ('vla.sus', 'C#4'), ('vln.sus', 'E4'))))
    for (a, lo, st, ch), n in zip(CH, (16, 8, 8, 8)): groove(a, n, 1.5, (0, 3, 6, 10)); kick(a+20, 1) if n == 16 else None; bass(a, ((0, lo, 4), (3, lo, 2), (6, midi(lo)+7, 3))+(((8, lo, 3), (10, midi(lo)+7, 3), (12, midi(lo)+12, 2), (14, midi(lo)+7, 2)) if n == 16 else ()), 1); stabs(a, st, (3, 6, 10, 14)[:n//4], -8); pad(a, n*Q-1, ch, -11, .05, .15); arp(a, [midi(m)+12 for m in st], n, -9, 'vln.spic'); timp(a, dict(D='D', B='D', G='G', A='A')[lo[0]], 1)
    for a, d, m in ((520, 9, 'F#4'), (530, 4, 'E4'), (535, 4, 'F#4'), (540, 9, 'A4'), (550, 9, 'D5'), (560, 9, 'F#5'), (570, 4, 'E5'), (575, 4, 'D5'), (580, 14, 'B4'), (595, 4, 'D5'), (600, 9, 'E5'), (610, 9, 'C#5')): [play(w, midi(m)+o, a, d-.4, g, .85, -7, 'brass', .1, .03) for w, o, g in (('tpt.sus', 0, -8), ('hn.sus', -12, -8), ('tbn.sus', -12, -10))]; mar(a, midi(m)+12, -6, 5, 1)
    CLAPS = [V('Claps/Clap_rr%d' % k, semis=s, cut=.10, fade=.05, lp=6500) for k in range(1, 7) for s in (-3, 0, 3)]
    for f0, g0 in ((561, 0), (575, -4)):                                                    # the streamers: two shots from the sides, then paper in the air
        [pop(f0+d, -7+i, 1+g0, p_) for i, (d, p_) in enumerate(((0, -.65), (.7, .65)))]; put('drum', (K('cloth4', semis=-7, cut=.25), f0, 1+g0, 0, -8), (V('Slapstick/slapstick_quiet_rr1', semis=-10, cut=.14, fade=.06), f0, -5+g0, -.5, -8), (V('Slapstick/slapstick_quiet_rr1', semis=-12, cut=.14, fade=.06), f0+.7, -6+g0, .5, -8)); whoosh(f0+2.5, .12, -8+g0, 8, 0, tail=.5)
    riffle([(566+54*u**.8, rnd(.9), 30.) for u in r.random(70)], -13, 2., 24.)
    riffle([(523+88*u, rnd(1.), 20.) for u in r.random(620)], -16, 3., 20., 'crowd', -5, CLAPS); whoosh(566, .3, -6, 7, .7, tail=.2); [key(560+2.2*i, -7, i) for i in range(6)]; [put('click', (K('ui/switch%d' % (20+i), cut=.05), 534+2*i, -9, rnd(.7), -10)) for i in range(8)]; [snare(610+Q*i, -7+2.2*i, i) for i in range(4)]; roll(600, 619, -20, -7, 1.25); cymb(619.5, -6, .9)
    # ------------------------------------------------ 620 the picture folds into a line, the line writes the mark
    M.choke(620.8, 622, [(0, 0), (621, 0), (628, -14), (640, -30), (652, -70)]); hitall(620, 'D2', 'F#4', 1); timp(620, 'D', 2); M.put('air', hit(PI+'perc_swoosh.flac', semis=7, back=True), 625, -6, 0, -10); put('chair', (K('knifeSlice', semis=8, cut=.2), 624.5, -8, 0, -10))
    [harp(f, m, -5+.3*i, -.4+.2*i) for i, (f, m) in enumerate(((626, 'D4'), (629, 'E4'), (632, 'F#4'), (635.5, 'A4'), (639, 'B4'), (641.5, 'D5'), (645, 'E5')))]; [put('cards', (K('cardSlide%d' % (2+i), semis=4, cut=c, fade=.08), f, -13, -.4+.2*i, -12)) for i, (f, c) in enumerate(((626.5, .3), (632.5, .16), (635.5, .2), (639.5, .16), (642, .25)))]
    [dot(f, k, 1) for f, k in ((650, 'A'), (652.5, 'D'), (655, 'F'))]; pad(650, 66, DMAJ, -15, .3, 1.4); keys(655, ('D2', 'A2', 'F#3', 'D4'), 22, -10, .6, -7); kick(655, -5); [key(660+1/1.7*i, -17, i) for i in range(0, 16, 2)]; [key(670+1/1.7*i, -17, i) for i in range(0, 23, 2)]
    [harp(f, m, -11, p) for f, m, p in ((680, 'B4', -.3), (685, 'D5', 0), (690, 'A5', .3), (700, 'G4', -.3), (705, 'B4', 0), (710, 'F#5', .3))]; pad(690, 34, (('vc.sus', 'G2'), ('vla.sus', 'D4'), ('vln.sus', 'B4')), -19, .8, .8); [hat(f, -19) for f in (690, 700, 710)]
    whoosh(730, .5, -11, 6, -.4, tail=.05); pop(732, 5, -3, -.5); harp(732, 'D6', -8, -.4); [key(735+i/1.12, -4 if i not in (4, 7, 9) else -8, i) for i in range(14)]; run(725, 5, ('A4', 'B4', 'C#5'), -13, harp); mar(747, 'A5', -12)
def brake(M, a=433.5, b=441.5):
    """A thumb on the tape: everything slows down to nothing between frames a and b."""
    n0, n1 = int(a/24*SR), int(b/24*SR); u = np.arange(n1-n0)/(n1-n0); p = n0+np.cumsum((1-u)**1.35); i = p.astype(int); w = (p-i)[:, None].astype(np.float32); e = (1-u**6)[:, None].astype(np.float32)
    for k, x in M.t.items(): y = (x[i]*(1-w)+x[i+1]*w)*e; x[n0:n1] = y; x[n1:] = 0
RIDE = ((0, 0), (59, 0), (60, 2.5), (139, 2.5), (140, 3), (177, 3), (181, -3.5), (229, -4), (231, -.5), (253, .5), (269, 0), (271, -1.5), (309, -1), (310, 1.5), (349, 1.5), (351, -2), (361, -5), (399, -5), (401, 0), (440, 0), (519, 0), (520, 1.5), (621, 1), (626, -2), (640, -4.5), (690, -4), (725, -2), (760, 0))      # frame, dB: the groove drives, air and life breathe, the doors are the loudest
def make():
    global SAND
    sec = N/24.; SAND = [K('dieShuffle%d' % i, semis=5+i, cut=.12, fade=.08, hp=1500) for i in (1, 2, 3)]+[V('Cabasa/Cabasa1_Hit_rr%d_Mid' % i, cut=.12, fade=.06) for i in (1, 2)]; A = R.M = Mix(sec); D = Mix(sec); R.r = np.random.default_rng(31); film(D); brake(A); n = int(round(sec*SR)); G_ = dict(GAIN, tone=0, brass=0, str=-3, rattle=3, click=-1, cards=3, crowd=-1, tabla=-1)
    print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in {**A.t, **{'2'+k: v for k, v in D.t.items()}}.items()}, flush=True); bus = lambda M, w, q: sum(M.t[k]*db(G_.get(k, 0)) for k in M.t if k[:4] != 'hall')+M.halls(rt=q, bright=.6, pre=.02)*db(w); x = bus(A, -2., 1.4)+bus(D, -1., 2.2); y = x[:n].copy(); e = x[n:]; y[:len(e)] += e[:n]; y *= db(np.interp(np.arange(n)/SR*24, *zip(*RIDE))).astype(np.float32)[:, None]
    y = shelf(y, 120, -1.5, False); y = shelf(y, 1900, 3.5); y = shelf(y, 7000, 2.); y = comp(y, -13, 2., .012, .12, 0.); return master(y, sec, -14., -1.8, 32)
if __name__ == '__main__': sf.write(sys.argv[1], make(), SR, subtype='PCM_24'); print('done')
