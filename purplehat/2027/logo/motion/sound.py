"""The sound of the logo: five knocks and three notes. Every knock is a real thing from the hall, the notes are A, D and F sharp on hand chimes, and the last one lands with the chair.
python sound.py <out folder>      writes sting.wav (3 s) and sting-name.wav (4.5 s)"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/../../film/remember/sound')
from kit import *
K = lambda n, **k: hit(KN+n+'.ogg', **k)
V = lambda n, **k: hit(VC+n+'.wav', **k)
P = lambda n, **k: hit(VP+n+'.wav', **k)
def CH(n, hz, m, cut=1.5, fade=.9):
    """A hand chime tuned to m. The A chime has overtones a quarter tone off D and C sharp; they rub against the next note, so they are taken out."""
    x, a = pitched(VC+'Hand Chimes/sus_%s_r01_main.wav' % n, hz, m, cut=cut, fade=fade)
    if n == 'A4':
        for q in (572.4, 544.7, 458.4): b, c = signal.iirnotch(q*2**((midi(m)-69)/12), 9 if q > 500 else 24, SR); x = signal.lfilter(b, c, x, axis=0).astype(np.float32)
    return x, a
def sting(sec, name):
    r = np.random.default_rng(3); M = Mix(sec); f = lambda n: (.42+n*.125)*24; at = lambda n, L, tr='k': [M.put(tr, h, f(n)+d, g, p, s) for h, d, g, p, s in L]
    low = lambda n, m, g: [M.put('low', tone(w, midi(m)+(12 if w[:2] == 'vc' else 0), .16, .9, .12), f(n), g+a, 0, -15) for w, a in (('cb.pizz', 0), ('vc.pizz', -3), ('cb.spic', -5))]
    # P, a carpet roll is dropped; h, a cable slaps and a post is set down; E, a panel clicks in and a case closes
    at(0, [(K('bookPlace1', semis=-3), 0, -2, -.22, -9), (V('Cajon/Cajon_hit1_fff_rr1', cut=.2), 0, -2, -.2, -12), (P('BDrumNewhit_v6_rr1_Sum', cut=.3), 0, 0, 0, -16), (K('cloth1', semis=-3), .3, -10, -.3, -10)]); low(0, 'D2', -1)
    at(2, [(K('cardShove2', semis=-5, cut=.12), 0, -4, -.08, -10), (V('Cajon/Cajon_hit3_mp_rr1', cut=.12), 0, -4, -.08, -11), (V('Slapstick/slapstick_quiet_rr1'), 0, -11, -.1, -10)]); low(2, 'D2', -4)
    at(3, [(K('metalLatch', semis=-4), 0, -5, .06, -9), (V('Cajon/Cajon_hit3_mp_rr2', cut=.12), 0, -4, .06, -11), (V('Brake Drum/BrakeDrum1_Hammer_v3_rr1_Mid', cut=.12), 0, -14, .06, -10)]); low(3, 'F#2', -4)
    at(4, [(K('doorClose_4', semis=3, cut=.2), 0, -4, .2, -10), (V('Cajon/Cajon_hit2_f_rr1', cut=.14), 0, -4, .18, -11), (K('chop', semis=2), 0, -8, .2, -9)]); low(4, 'G2', -3)
    at(6, [(K('doorClose_2', semis=-3, cut=.25), 0, -2, .2, -9), (V('Cajon/Cajon_hit1_fff_rr1', cut=.2), 0, -2, .18, -12), (P('BDrumNewhit_v6_rr1_Sum', cut=.3), 0, 0, 0, -16)]); low(6, 'A2', -1)
    for n, c, up, p in ((8, ('A4', 880.8), 'A5', -.18), (9, ('D5', 1173.), 'D6', .08), (10, ('F#5', 1481.7), 'F#6', .22)):
        o = up[:-1]+str(int(up[-1])-1); M.put('note', CH(*c, o), f(n), 0, p, -4); M.put('note', CH(*c, up), f(n), -8, p, -4); M.put('note', tone('marimba', midi(o), .5, .9, .5), f(n), -4, p, -7); M.put('note', tone('glock', midi(up)+12, .5, .9, .5), f(n), -13, p, -6)
    # the chair
    at(10, [(K('metalLatch', semis=-2), -.9, -19, .1, -8), (K('chop'), 0, -5, .1, -8), (V('Cajon/Cajon_hit1_fff_rr1', cut=.16), 0, -5, .1, -10), (K('bookPlace3'), .12, -9, .1, -8), (pitched(KN+'metalPot1.ogg', 799.7, 'F#5', cut=.42), 0, -9, .1, -7), (P('BDrumNewhit_v4_rr1_Sum', cut=.3), 0, -3, 0, -16), (K('footstep03', semis=3), 3., -19, .15, -8)]); low(10, 'D2', 0)
    for w, m in (('cb.sus', 'D2'), ('vc.sus', 'A2'), ('vla.sus', 'D4'), ('vla.sus', 'F#4')): M.put('pad', tone(w, midi(m), 1.1, .5, .9, .05), f(10), -15, 0, -6)
    if name: at(13, [(K('bookPlace2', semis=2), 0, -7, 0, -9), (V('Cajon/Cajon_hit3_mp_rr1', cut=.12), 0, -9, 0, -11)]); at(15, [(K('cardPlace1', semis=1), 0, -9, 0, -8), (K('cardShove1', semis=2, cut=.1), 0, -13, .05, -9)]); low(13, 'D2', -9)
    x = sum(M.t[k] for k in ('k', 'low', 'note', 'pad'))+M.halls(rt=1.5, bright=.6, pre=.018)*db(-2.); x = shelf(x, 120, -1.5, False); x = shelf(x, 2400, 3.); x = comp(x, -12, 2., .012, .12, 0.)
    n = int(sec*SR); fade = np.ones(n); k = int(.45*SR); fade[-k:] = np.linspace(1, 0, k)**1.5; return master(x[:n]*fade[:, None], sec, -14., -1.8, 32)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n, s, k in (('sting', 3., False), ('sting-name', 4.5, True)): sf.write('%s/%s.wav' % (out, n), sting(s, k), SR, subtype='PCM_24')
