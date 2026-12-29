"""The sound of the wrap-up: the score of notes.py, played by the model's orchestra (Magenta RealTime 2) and by recorded players, drums on every freeze, the noises of the pictures, and the real sound of the events while they live.
python wrap/mix.py <rooms.json> <folder with the model's parts, or -> <out.wav> [folder with <room>.wav]        parts: str-1.wav, str-2.wav, brs-1.wav ... as film.py of the model writes them (25 parts a second, seed after the dash)"""
import os, sys, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..']
from wrap.score import *
import ten.small.music as MU; from wrap import notes as NO
END = NO.END; N = int(END/24*SR); MU.SC, MU.END, MU.N, MU.PLAYERS = NO, END, N, '/opt/phe/work/wrap/players'
DYN = ((0, -5), (11, -2), (12, 1), (56, -1), (60, -2.5), (252, -2), (444, -1.), (560, 0), (588, 1.5), (680, 1.5), (686, -3), (740, -2), (779, 0), (780, 2), (874, 3), (879, -6), (900, -5), (923, 0), (924, 3), (970, 1), (END, -1))
PART = dict(pno=(-3., 1.4, -7), str=(-6., .9, -5), ost=(-9., .8, -8), brs=(-2.5, .8, -5), cho=(-4., .9, -3), mag=(-10., .9, -4), tut=(0., 1., -5)); REAL = dict(ost=(-4., -6), brs=(-7., -4), str=(0., -4), mag=(-11., -5)); PNO_ = -4.
def drums_(S_, G_, B_, crew):
    """Big drums where time stops, a kit that drives from the third beat on, rolls into the large places."""
    for f, g, b in NO.HIT: big(f, g-1 if b or f in S_ else g-3, b)
    for i, s in enumerate(S_[1:crew], 1):
        e = S_[i+1]; k = e-s
        if s in (588, 636): beat(s, 16 if s == 588 else 15, -3, (0, 3, 6, 8, 11, 14), (4, 12))
        elif k == 48: u = -7+.45*i; beat(s+24, 8, u, (0, 3, 6), (4,)); [tick(s+6*q, -20, q % 2) for q in range(1, 4)]; (toms(s+39, -14+.5*i, 1.5) if i % 2 else fill(s+42, 4, -14+.4*i, 1.2, 1.5))
        else: beat(s+12, 8, -4, (0, 2, 4, 6), (4,))
    beat(48, 4, -8); fill(676, 5, -11, 1., 1.5); [toms(684+24*q+k, -15+1.2*q, 1.5) for q in range(3) for k in (0, 9, 18)]; [boom(684+24*q, -10+q, 42, 1.4, -12) for q in range(3)]; [snare(756+1.5*q, -22+.8*q, q) for q in range(15)]; [tick(684+6*q, -24+.3*q, q % 2) for q in range(14)]; roll(744, 780, -8); cym(780, -6, 1.2, 2.2); beat(828, 16, -4, (0, 4, 8, 12), (4, 12)); roll(850, 876, -6); fill(864, 8, -9, .8, 1.5); roll(900, 924, -6); cym(924, -4, 1.0, 2.6); cym(588, -7, 1.0, 2.0); boom(924, -1, 38, 2.4, -10); boom(780, -4, 40, 1.8, -12); boom(876, -3, 36, 2.2, -10)
def noises_(R_):
    n = len([x for x in R_ if 'stop' in x]); e = R_[-1]['a']; fly = [x for x in R_ if x.get('kind') == 'tunnel']; [flight(x['a'], x['b'], len(x.get('says', [])), 6.) for x in fly]
    for i, x in enumerate(R_):
        if 'stop' in x: q = -7. if i == n-2 and not fly else 0.; shut(x['stop'], q); came('ring' if x.get('ring') else x.get('enter', 'ride') if isinstance(x.get('enter', 'ride'), str) else x['enter'][0], x['stop'], len(x['words']), q); x.get('turn') and out('badge', x['stop']+x['turn']['at']-3, x['stop']+x['turn']['at']+11, -3); x.get('windows') and [(fx(K('ui/switch%d' % (3+k % 5), semis=2+k*.6, cut=.06), x['stop']+x['windows']+x.get('step', 2.4)*k, -15, -.6+1.2*(k % 5)/4, -8), three([(('Bb4', 'D5', 'F5', 'G5', 'Bb5', 'D6')[k % 6], x['stop']+x['windows']+x.get('step', 2.4)*k)], -19, ('glock',))) for k in range(sum(len(w[0].strip('.')) for w in x['words'])+1)]; out(x.get('exit', 'letter'), x['go'], x['b'], q*.5)
    for i in range(130): u = g_.random()**.6; fx(K('cardPlace%d' % (1+int(g_.integers(4))) if i % 3 else 'bookFlip%d' % (1+int(g_.integers(3))), semis=float(g_.uniform(2, 9)), cut=.05, fade=.03, hp=700), e+2+45*u, -29+13*u, float(g_.uniform(-.9, .9)), -10)
    three([('F5', e+74), ('Bb5', e+80)], -9, ('glock',)); pop(e+91, 3, -6); key(e+114, -4); three([('D5', e+115), ('F5', e+118)], -9, ('glock',))
def main(rooms, folder, out_, real_=None):
    R_ = json.load(open(rooms)); X_ = [x for x in R_ if 'stop' in x]; S_ = sorted([x['stop'] for x in X_]+[x['a'] for x in R_ if x.get('kind') == 'tunnel']); crew = len(S_)-2; h = hall(rt=2.7, bright=.55, pre=.026); L = {}; R.r = np.random.default_rng(31); R.M = M = Mix(END/24.); n = M.n; t = np.arange(n)/SR*24; dyn = db(np.interp(t, *zip(*DYN))).astype(np.float32)[:, None]; room = lambda x: signal.fftconvolve(x, h, axes=0)[:n].astype(np.float32)*db(-3.5)
    for part, (g, width, send) in PART.items():
        T = takes_(folder, part, ('1', '2', '3')) if folder != '-' else []
        if not T: continue
        gt = db(np.interp(t, *zip(*gate(part)))).astype(np.float32)[:, None]; y = np.zeros((n, 2), np.float32)
        for i, x in enumerate(T): x = x[:n]*gt[:len(x[:n])]; x = np.pad(x, ((0, n-len(x)), (0, 0))); x = x*db(-20-active(x, part)); m = x.mean(1, keepdims=True); s = x-m; q = 0. if len(T) == 1 else width*(-1 if i == 0 else 1); a = (q+1)*np.pi/4; y += (m*np.array([[np.cos(a), np.sin(a)]], np.float32)*1.4142+s*1.6)/math.sqrt(len(T))
        y = filt(y, 'high', dict(ost=180, mag=250, cho=110, pno=45, str=60).get(part, 32), 2)*db(g)*dyn; L['n_'+part] = y+room(y*db(send))
    for part, (g, send) in REAL.items(): R.M = Mix(END/24.); R.r = np.random.default_rng(3); real(part); y = R.M.t.get('real_'+part, np.zeros((n, 2), np.float32)); y = y*db(-20-active(y, part)+g)*dyn; L['p_'+part] = (y+room(y*db(send)))*db(-2)
    if 'n_pno' not in L: R.M = Mix(END/24.); [mput('tone', piano(m, round(min(d, 40)/24+.5, 2), .6), f, -8, -.1, None) for q, m, f, d in NO.NOTES if q == 'pno']; y = R.M.t['tone']; y = y*db(-20-active(y, 'pno')+PNO_); L['p_pno'] = y+room(y*db(-6))
    mus = sum(L.values()); P_ = [(0, 15000)]
    for x in [q for q in R_ if q.get('kind') == 'tunnel']:                                    # under the flight through the tunnel the eight beats before it come once more, from far away and dull to near and bright
        a, b = x['a'], S_[-1]; f0 = int(a*F_); m = int((b-a)*F_); k = int(.8*F_); q = mus[f0-m:f0+k].copy(); u = np.linspace(0, 1, len(q)); q = lp_sweep(q, [(0, 420), ((b-a)*.45, 1500), ((b-a)*.80, 6000), (b-a, 14000), (9999, 14000)]); q *= db(np.interp(u, (0, .5, 1), (-4.5, -2.5, .5)))[:, None].astype(np.float32); e = np.ones(len(q), np.float32); e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k); mus[f0+k:f0+m] *= db(-9); mus[f0:f0+len(q)] += q*e[:, None]
    for x in X_[1:crew]: P_ += [(x['stop']+2, 15000), (x['stop']+6, 1300), (x['go']-3, 1500), (x['b'], 15000)]
    w = lp_sweep(mus, P_+[(9999, 15000)]); q = float(os.environ.get('DRY', .85)); mus = q*mus+(1-q)*w; add = np.zeros_like(mus); dr = {}
    R.M = M = Mix(END/24.); R.r = np.random.default_rng(31); drums_(S_, None, None, crew); G_ = dict(drum=-2, hat=-5, air=-4, sub=-4, tone=-2, fx=-2, click=-4); dr = sum([M.t[k]*db(G_.get(k, -2)) for k in M.t if k[:4] != 'hall'])+M.halls(rt=2.5, bright=.55, pre=.024)*db(-4); R.M = M = Mix(END/24.); noises_(R_); fi = sum([M.t[k]*db(dict(air=-4, sub=-4, tone=-2, fx=-1, click=-2).get(k, -2)) for k in M.t if k[:4] != 'hall'])+M.halls(rt=2.3, bright=.55, pre=.024)*db(-4); fi *= db(float(os.environ.get('NOISE', -5)))
    for x in X_[:crew]: z = frozen(mus+dr, x['stop'], max(14, x['go']-x['stop']+2), float(os.environ.get('HELD', -15))); a = int((x['stop']+1.5)*F_); add[a:a+len(z)] += z[:len(add)-a]
    if real_:
        for x in X_:
            p = '%s/%s.wav' % (real_, x['name'])
            if not os.path.exists(p): continue
            y, sr = sf.read(p, dtype='float32', always_2d=True); y = y if y.shape[1] == 2 else np.repeat(y[:, :1], 2, 1); d = x['stop']-x['a']; k = int((d+4)*F_); y = y[-k:]; r_ = np.sqrt((y**2).mean())+1e-9; e = np.ones(len(y)); q = min(len(y), int(4*F_)); e[:q] = np.linspace(0, 1, q)**1.5; q = int(.012*SR); e[-q:] = np.linspace(1, 0, q); y = y/r_*db(-19.+x.get('loud', 0.)+float(os.environ.get('LIVE', -6)))*e[:, None]; a = x['stop']*F_-len(y); o = max(0, -a); fi[a+o:a+len(y)] += y[o:].astype(np.float32)
    if os.environ.get('STEMS'): np.savez(os.environ['STEMS'], add=add, dr=dr, fi=fi, w=np.float32([0]), **L)
    x = (mus+add+dr+fi)[:N]; print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in {**L, 'music': mus, 'drums': dr, 'noises': fi}.items()}, flush=True); x = filt(x, 'high', 30, 2); e_ = [float(q) for q in os.environ.get('TONE', '-1,2.5,3').split(',')]; x = shelf(x, 130, e_[0], False); x = shelf(x, 2600, e_[1]); x = shelf(x, 7500, e_[2]); f = int(.3*SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; m = __import__('pyloudnorm').Meter(SR); g = 0.
    for _ in range(6): z = db(-1.6)*np.tanh(x*db(g)/db(-1.6)); g += float(np.clip(-14-m.integrated_loudness(z.astype(np.float64)), -9, 9))
    sf.write(out_, z, SR, subtype='PCM_24'); print('%.1f LUFS, %.2f s, peak %.1f dB' % (m.integrated_loudness(z.astype(np.float64)), len(z)/SR, 20*np.log10(np.abs(z).max()))); print(' '.join('%.0f' % (20*np.log10(np.sqrt((z[i*F_:(i+12)*F_]**2).mean())+1e-9)) for i in range(0, END, 12)))
if __name__ == '__main__': main(*sys.argv[1:])
