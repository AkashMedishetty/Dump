"""The band for the ten films: drum kit, double bass, upright piano, marimba, harp, strings, brass, and the noises. Recorded instruments and objects only (CC0), no synthesiser.
A film's sound.py says what is played:   from ten.band import *;  def film(): ...;  if __name__ == '__main__': write(film, END, RIDE)
Everything is counted in frames (24 a second). tempo(q): frames to a sixteenth. The end runs over into the beginning, so the film can loop."""
import os, sys, functools; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..', H+'/../remember/sound']
from reels import sound as R
from reels.sound import *
from line.sound import midi, piano, KICK, SNARE, HATC, HATO, SPLASH
Q = 3.
def tempo(q): global Q; Q = q
def rnd(a): return float(R.r.uniform(-a, a))
def mput(*a, **k): R.M.put(*a, **k)
# ------------------------------------------------ the kit
def kick(f, g=0.): put('drum', (S(KICK, cut=.28, fade=.08), f, -1+g, 0, -20), (P('BDrumNewhit_v5_rr1_Sum', cut=.26), f, -5+g, 0, -18))
def snare(f, g=0., k=0): put('drum', (S(SNARE, cut=.22, fade=.08), f, -4+g, .05, -12), (V('Claps/Clap_rr%d' % (1+k % 6)), f+rnd(.08), -7+g, -.1, -9))
def snap(f, g=0., k=0): put('drum', (V('Claps/Clap_rr%d' % (1+k % 6), semis=6, cut=.07, fade=.04, hp=900), f+rnd(.05), -5+g, .1, -8), (V('Slapstick/slapstick_quiet_rr%d' % (1+k % 2), semis=5, cut=.06, fade=.03), f, -11+g, -.1, -9))          # fingers
def hat(f, g=0., o=False): mput('hat', S(HATO if o else HATC, cut=.16 if o else .06), f+rnd(.05), g, .22, -18)
def tom(f, k, g=0.): mput('drum', S('drum_tom_%s_hard' % k, cut=.35), f, -3+g, dict(hi=.3, mid=0, lo=-.3)[k], -12)
def crash(f, g=0.): mput('air', S(SPLASH, cut=1.4, fade=.8), f, -7+g, .2, -8)
TAB = ((0, 'ghe4', 0), (2, 'te1', -3), (3, 'na', -1), (5, 'te2', -4), (6, 'ghe8', 0), (6, 'na_s', -3), (8, 'na', -1), (10, 'ghe2', 0), (11, 'te1', -3), (13, 'na', -2), (14, 'tas1', -2), (15, 'te2', -4))
def groove(a, n=16, g=0., K_=(0, 3, 6, 10), C=(4, 12), hats_=True, tab=True, ghosts=True, back=snare, off=-1.5, lo=1.):
    """One bar of sixteenths from frame a."""
    for i in range(n):
        f = a+Q*i
        if i in K_: kick(f, g+(0 if i == 0 else off))
        if i in C: back(f, g, i)
        if hats_: (i % 2 == 0) and hat(f, -11+g+(3 if i % 4 == 2 else 0), i % 16 == 14); mput('hat', pick(SHAKE)(), f+rnd(.1), -17+g+(2 if i % 4 == 2 else 0), -.3, -20)
        if ghosts and i in (7, 9, 15): mput('drum', S('drum_snare_soft', cut=.10), f, -17+g, .05, -14)
    if tab: [mput('tabla', T(b, cut=.30, fade=.12), a+Q*o+hum(.06), -9+g+x, -.2 if b[:3] == 'ghe' else .2, -12) for o, b, x in TAB if o < n]
def fill(a, n=4, g0=-8., up=2., st=None): [snare(a+(st or Q)*i, g0+up*i, i) for i in range(n)]
def toms(a, g=-3., st=None): [tom(a+(st or Q)*i, k, g+i*.6) for i, k in enumerate(('hi', 'hi', 'mid', 'mid', 'lo', 'lo'))]
# ------------------------------------------------ the band
def bass(a, L, g=0.): [(play('cb.pizz', m, a+Q*i, d, g, .9, -16), play('vc.pizz', midi(m)+12, a+Q*i, d*.8, g-3, .8, -14)) for i, m, d in L]
def keys(f, N_, d=2.2, g=-6.5, hard=.75, send=-10): [mput('tone', piano(midi(m), round(d/24, 4), hard), f+hum(.05), g-(0 if i else 1), -.15+.1*i, send) for i, m in enumerate(N_)]
def stabs(a, N_, at_=(3, 6, 10, 14), g=-6.5): [(keys(a+Q*i, N_, 2., g-(0 if i in (3, 10) else 2)), [play('vla.spic' if j < 2 else 'vln.spic', m, a+Q*i, 1.6, g-4.5, .75, -10) for j, m in enumerate(N_)]) for i in at_]
def mar(f, m, g=-4., d=5, h=0): play('marimba', m, f, d, g, .85, -8, 'tone', .4, pan=rnd(.35)); h and play('glock', midi(m)+12, f, d, g-9, .8, -6, 'tone', .5, pan=.2)
def marh(f, m, g=-4., d=5): mar(f, m, g, d, 1)
def harp(f, m, g=-5., pan=-.3): mput('tone', tone('harp', midi(m), .9, .8, .5), f+hum(.05), g, pan, -7)
def run(a, step, L, g=-6., w=None, up=0.): [(w or mar)(a+step*i, m, g+up*i) for i, m in enumerate(L)]
def hitall(f, lo, hi, g=0., long=False): stroke(f, lo, hi, g, long); kick(f, g+1); snare(f, g-2); keys(f, (midi(lo), midi(lo)+12, midi(hi)-12, hi), 5, -5+g, .95)
def arp(a, L, n, g, who='vla.spic', st=None): [play(who, L[i % len(L)], a+(st or Q)*i, 1.5, g-(0 if i % 4 == 0 else 2.5), .65, -11) for i in range(n)]
def key(f, g=-6., i=0): put('click', (K('ui/click%d' % (1+i % 5), semis=-3+rnd(1.2), cut=.05), f, g, .1, -14), (K('chipLay%d' % (1+i % 3), semis=2+rnd(1), cut=.04, hp=500), f, g-5, .1, -14))
def pop(f, st=0, g=-6., pan=0.): put('click', (K('chipLay2', semis=st, cut=.06), f, g, pan, -12), (V('Woodblock/wood_click_mp', semis=st-5, cut=.08), f, g-6, pan, -12))
def chime(f, m, g=-4., pan=0., cut=1.2):
    """A hand chime, clear and round."""
    k = midi(m); src = min((('A4', 880.8), ('D5', 1173.), ('F#5', 1481.7)), key=lambda s: abs(midi(s[0])-k)); mput('tone', pitched(VC+'Hand Chimes/sus_%s_r01_main.wav' % src[0], src[1], m if isinstance(m, str) else k, cut=cut, fade=cut*.55), f, g, pan, -4)
def swoosh(f, st=0, lead=.5, g=-9., pan=0., tail=.6): mput('air', swell(PI+'ambi_dark_woosh.flac', lead, tail, st), f, g, pan, -12)
def brass(a, d, m, g=-8., who=(('tpt.sus', 0, 0), ('hn.sus', -12, 0), ('tbn.sus', -12, -2))): [play(w, midi(m)+o, a, d-.4, g+x, .85, -7, 'brass', .1, .03) for w, o, x in who]
def chord(f, d, N_, g=-11., att=.2, rel=.6): pad(f, d, [(w, m) for w, m in zip(('cb.sus', 'vc.sus', 'vc.sus', 'vla.sus', 'vla.sus', 'vln.sus', 'vln.sus'), N_)], g, att, rel)
def people(a, d, n, g=-16., shape=None):
    """Hands of a large room, from far away."""
    C = [V('Claps/Clap_rr%d' % k, semis=s, cut=.10, fade=.05, lp=6500) for k in range(1, 7) for s in (-3, 0, 3)]; u = R.r.random(n) if shape is None else np.array([shape(x) for x in R.r.random(n)]); riffle([(a+d*x, rnd(1.), 20.) for x in u], g, 3., 20., 'crowd', -5, C)
def stop(a, b, back=None): R.M.choke(a, b, back or [(0, 0), (a, 0), (a+3, -20), (a+9, -60)])
def write(film, end, ride=((0, 0),), out=None, seed=31, gains=None, loud=-14., room=(-2., 1.4), tape=None):
    """Plays film(), folds the end over the beginning, rides the level (frame, dB) and masters it."""
    from line.sound import brake
    sec = end/24.; R.M = M = Mix(sec); R.r = np.random.default_rng(seed); film(); tape and brake(M, *tape); n = int(round(sec*SR)); G_ = {**GAIN, **dict(tone=0, brass=0, str=-3, rattle=3, click=-1, cards=3, crowd=-1, tabla=-1), **(gains or {})}
    print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in M.t.items()}, flush=True); x = sum(M.t[k]*db(G_.get(k, 0)) for k in M.t if k[:4] != 'hall')+M.halls(rt=room[1], bright=.6, pre=.02)*db(room[0]); y = x[:n].copy(); e = x[n:]; y[:len(e)] += e[:n]; y *= db(np.interp(np.arange(n)/SR*24, *zip(*ride))).astype(np.float32)[:, None]
    y = shelf(y, 120, -1.5, False); y = shelf(y, 1900, 3.5); y = shelf(y, 7000, 2.); y = comp(y, -13, 2., .012, .12, 0.); y = master(y, sec, loud, -1.8, 32); out = out or sys.argv[1]; sf.write(out, y, SR, subtype='PCM_24'); print('done')
__all__ = [k for k in globals() if not k.startswith('__')]
