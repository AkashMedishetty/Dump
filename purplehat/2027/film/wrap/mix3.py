"""The sound of the 90-second wrap-up: the score of notes3.py (played by the model's orchestra and by recorded players), drums, a sound for every transformation, and the real sound of the events while they live.
python wrap/mix3.py <film.json> <folder with the model's parts, or -> <out.wav> [folder with <room>.wav]          env NOISE, LIVE, HELD, STEMS as in mix.py"""
import os, sys, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..']
from wrap.score import *
import ten.small.music as MU; from wrap import notes3 as NO
END = NO.END; N = int(END/24*SR); MU.SC, MU.END, MU.N, MU.PLAYERS = NO, END, N, '/opt/phe/work/wrap/players'
DYN = ((0, 1), (30, -1.), (47, -3), (96, -2), (138, -.5), (144, 1.), (232, 1.), (240, -2), (432, -1.5), (572, -1), (624, -1.2), (816, -.6), (956, 0), (960, 1.), (1003, 1.), (1008, -.5), (1152, -.6), (1290, .2), (1296, -.6), (1440, 0), (1536, 1.2), (1626, 1.6), (1632, 2.4), (1672, 1.6), (1682, -3.5), (1740, -2.5), (1775, -.5), (1776, 2.2), (1868, 2.6), (1875, -5), (1896, -4), (1919, .5), (1920, 3), (1964, 1.6), (1968, 3.4), (2014, 1), (END, -1))
PART = dict(pno=(-3., 1.4, -7), str=(-6., .9, -5), ost=(-9., .8, -8), brs=(-2.5, .8, -5), cho=(-4., .9, -3), mag=(-10., .9, -4), tut=(0., 1., -5)); REAL = dict(ost=(-4., -6), brs=(-7., -4), str=(0., -4), mag=(-11., -5)); PNO_ = -4.
air = lambda sec, f, g, at, v, q=.6, pan=None: (lambda x: arrow(x if pan is None else (lambda m, c: np.stack([m*np.cos(c*1.57), m*np.sin(c*1.57)], 1))(x.mean(1), pan(np.linspace(0, 1, len(x)))), at, v))(swept(int(sec*SR), f, g, q))
def low_(f, g=-8., hz=60, d=.9): boom(f, g, hz, d, -16)
def grains(a, b, n, lo, hi, g, up=0., seed=0):
    """Many tiny high tones, like glitter."""
    r = np.random.default_rng(seed); L = int((b-a)/24*SR)+SR//3; o = np.zeros((L, 2))
    for i in range(n): u = r.random()**(.75 if up > 0 else 1.); d = 10**r.uniform(-2.1, -1.2); m = int(d*7*SR); t = np.arange(m)/SR; q = 10**(r.uniform(math.log10(lo), math.log10(hi))+up*(u-.5)); w = np.sin(2*np.pi*q*t)*np.exp(-t/d)*np.minimum(1, t/.001)*r.uniform(.2, 1)**2; k = int(u*(b-a)/24*SR); c = r.random(); w = w[:L-k]; o[k:k+len(w)] += np.stack([w*math.cos(c*1.57), w*math.sin(c*1.57)], 1)
    arrow(o/np.abs(o).max(), a, g, 0, -7)
def go(kind, a, b, A, g=0.):
    """One transformation from a to b."""
    m = (a+b)/2; d = (b-a)/24
    if kind == 'marble': air(d*1.05, [(0, 5200), (.46, 300), (.54, 300), (1, 4200)], [(0, 0), (.40, 1), (.5, .25), (.62, 1), (1, 0)], a, -11+g); low_(m-.5, -9+g, 70, .5); fx(K('ui/switch4', semis=9, cut=.08), m-.3, -14+g, 0, -8); grains(m-1, m+7, 14, 2500, 7000, -22+g, 0, 3)
    elif kind == 'globe': air(d*1.1, [(0, 260), (.5, 1700), (1, 300)], [(0, 0), (.3, .7), (.5, 1), (.72, .7), (1, 0)], a-1, -9+g, .7, lambda t: .5+.42*np.sin(2*np.pi*1.4*t-1.2)); low_(m-3, -11+g, 44, 1.3)
    elif kind == 'galaxy': air(d*1.05, [(0, 700), (.5, 4200), (1, 800)], [(0, 0), (.45, .8), (.6, 1), (1, 0)], a, -14+g, .8, lambda t: .5+.45*np.sin(2*np.pi*2.2*t)); grains(a+2, b-2, 150, 1800, 8500, -15+g, .25, 5); low_(m-1, -11+g, 48, 1.2)
    elif kind == 'burst': low_(a+2, -5+g, 78, 1.1); air(d*.8, [(0, 7000), (.12, 2600), (1, 500)], [(0, 0), (.05, 1), (.35, .4), (1, 0)], a+2, -9+g, .9); grains(a+2, b-2, 170, 1500, 9000, -15+g, -.2, 7); fx(K('bookPlace1', semis=-12, cut=.2), a+2, -9+g, 0, -9); A.get('one') or fx(swell(PI+'ambi_dark_woosh.flac', .6, .2, 3), b-2, -11+g, 0, -14)
    elif kind == 'warp': air(d*.9, [(0, 300), (.62, 6500), (1, 900)], [(0, 0), (.35, .3), (.64, 1), (1, 0)], a, -8+g, .7); low_(a+(b-a)*.62, -7+g, 64, 1.0); grains(a+4, b, 50, 3000, 9000, -20+g, .3, 9)
    elif kind == 'tube': air(d*1.05, [(0, 320), (.55, 2400), (.7, 1500), (1, 260)], [(0, 0), (.3, .5), (.6, 1), (1, 0)], a, -8+g, .55, lambda t: .5+.4*np.sin(2*np.pi*3.*t)); low_(a+3, -11+g, 40, 1.6)
    elif kind == 'letters': grains(a, b, 200, 1600, 7500, -15+g, 0., 11); [fx(K('cardPlace%d' % (1+i % 4), semis=float(g_.uniform(2, 9)), cut=.05), a+3+(m-a-3)*(i/16)**.8, -18+g+.3*i, float(g_.uniform(-.8, .8)), -10) for i in range(16)]; lock(m-.5, -9+g); low_(m-.5, -8+g, 60, .8); air(d*.5, [(0, 5000), (1, 600)], [(0, 0), (.08, 1), (1, 0)], m+1, -12+g, .8)
    elif kind == 'roll': air(d, [(0, 500), (.6, 2200), (1, 700)], [(0, 0), (.5, 1), (1, 0)], a, -12+g, .7); fx(K('cardFan1', semis=-7, cut=.6, fade=.2), a+2, -8+g, 0, -10); low_(b-4, -12+g, 80, .3)
    elif kind == 'through': fx(K('ui/switch4', semis=5, cut=.05), a+1, -9+g, 0, -14); air(.32, [(0, 700), (1, 5000)], [(0, 0), (.8, 1), (1, 0)], a, -15+g, .5); air(d*.85, [(0, 240), (.74, 2600), (1, 700)], [(0, 0), (.4, .25), (.76, 1), (1, 0)], a+(b-a)*.2, -8+g, .7); low_(a+(b-a)*.82, -8+g, 58, .9)
    elif kind in ('match', 'circle'): air(d, [(0, 420), (.6, 2600), (1, 800)], [(0, 0), (.55, 1), (1, 0)], a, -10+g, .6, lambda t: .5+.35*np.sin(2*np.pi*t)); fx(S('perc_swoosh', semis=0), m-4, -11+g, 0, -14); low_(m, -10+g, 66, .6)
    elif kind == 'streak': [air(float(g_.uniform(.10, .26)), [(0, float(g_.uniform(1200, 4000))), (1, float(g_.uniform(3000, 9000)))], [(0, 0), (.1, 1), (1, 0)], a+(b-a-5)*(i/18), -17+g+4*math.sin(math.pi*i/18), .25, (lambda c: lambda t: c+(1-2*c)*t)(float(g_.uniform(0, 1)))) for i in range(18)]; air(d, [(0, 600), (.5, 3200), (1, 700)], [(0, 0), (.5, 1), (1, 0)], a, -12+g, .7)
    elif kind == 'whip': air(d*1.25, [(0, 500), (.52, 4200), (1, 600)], [(0, 0), (.3, .3), (.52, 1), (.7, .4), (1, 0)], a-1.5, -7+g, .6, lambda t: .1+.8*t); fx(S('perc_swoosh', semis=3), m-4, -10+g, 0, -16)
    else: out(kind, a, b, g)
def noises3(F):
    S_ = F['shots']; E_ = F['end']; cl = []
    for i, x in enumerate(S_):
        a = x['a']; b = S_[i+1]['a'] if i+1 < len(S_) else E_; t1 = a+x.get('live', 0); q = 0.
        if x.get('in'): k, l, *o = x['in']; o = o[0] if o else {}; t0 = a-l*o.get('cut', .5); go(k, t0, t0+l, o)
        if x.get('birth'): L = x['birth'][1]*(1-x['birth'][3]); grains(0, L, 170, 1500, 8000, -15, .2, 2); air(L/24*1.1, [(0, 6000), (.9, 500), (1, 300)], [(0, .3), (.8, 1), (1, 0)], 0, -10, .8); low_(L-1, -7, 60, .9)
        if x.get('live') and x['name'] != 'cloth': shut(t1, -3.)
        if x.get('go') and not x.get('map'): f = a+x['go']; air(.5, [(0, 300), (.8, 3000), (1, 1600)], [(0, 0), (.85, 1), (1, 0)], f-11, -13); fx(K('ui/switch4', semis=-3, cut=.06), f, -11, 0, -12)
        n = len(x.get('words', [])); L = t1+x.get('say', 4.)-4
        if n: came(x.get('enter', 'beam') if isinstance(x.get('enter', 'beam'), str) else x['enter'][0], L+4, n, -2.); x.get('cap') and fx(K('cardPlace2', semis=2, cut=.08), t1+x.get('say', 4.)+5, -17, .2, -12)
        for c0, c1, st_ in x.get('cut', []): [(fx(K('ui/switch%d' % (3+j % 5), semis=3+(j % 3), cut=.045), c0+j*st_, -13+1.5*math.sin(j), (-.5, .5, 0)[j % 3], -12)) for j in range(int((c1-c0)/st_))]
        if x.get('kind') == 'circles':
            for j, c in enumerate(x['cuts'][1:]): f = a+c; fx(K('ui/switch4', semis=2+j % 4, cut=.05), f-.2, -9, (-.3, .3)[j % 2], -12); low_(f, -12, 88, .22); air(.34, [(0, 900), (.3, 3800), (1, 1200)], [(0, 0), (.2, 1), (1, 0)], f-1, -14, .5, (lambda s: lambda t: .5+s*.4*(t-.5)*2)((-1, 1)[j % 2]))
        if x.get('kind') == 'year':
            f = x.get('fly', 144); h = x.get('hold', 23); e = a+f+h-23; L = int(f/24*SR); arrow(swept(L, [(0, 180), (.6, 1500), (.97, 4200), (1, 2000)], [(0, 0), (.4, .35), (.93, 1), (1, 0)], .9), a, -13)
            for j in range(26): u = (j/25)**.72; at = a+14+(f-20)*u; m = int(.42*SR); y = swept(m, [(0, 500), (.5, 2400+900*g_.random()), (.62, 1700), (1, 420)], [(0, 0), (.5, 1), (1, 0)], .55).mean(1); p = np.linspace(.5, (.04, .96)[j % 2], m); arrow(np.stack([y*np.cos(p*1.57), y*np.sin(p*1.57)], 1), at-4, -19+7*u)
            grains(a+f-30, a+f+20, 160, 1800, 8000, -17, .2, 21)
            for i_ in range(120): u = g_.random()**.6; fx(K('cardPlace%d' % (1+int(g_.integers(4))) if i_ % 3 else 'bookFlip%d' % (1+int(g_.integers(3))), semis=float(g_.uniform(2, 9)), cut=.05, fade=.03, hp=700), e+21+26*u, -28+12*u, float(g_.uniform(-.9, .9)), -10)
            three([('F5', e+74), ('Bb5', e+80)], -9, ('glock',)); pop(e+91, 3, -6); key(e+114, -4); three([('D5', e+115), ('F5', e+118)], -9, ('glock',))
def drums3():
    for f, g, b in NO.HIT: big(f, g-1 if b else g-3.5, b)
    beat(48, 32, -9, (0, 4, 8, 12), (12,)); [toms(96+6*q, -15+.6*q, 1.5) for q in range(7)]; roll(120, 144, -8); cym(144, -9, .9, 1.8)
    beat(144, 32, -6, (0, 4, 8, 12), (), True); [snare(144+12*q+6, -16, q) for q in range(8)]; roll(222, 240, -8); cym(240, -7, .7, 2.)
    for i in range(8): s = 240+48*i; beat(s, 16, -6+.25*i, (0, 6, 10) if i % 2 == 0 else (0, 3, 6, 10), (4, 12)); (toms(s+39, -13+.4*i, 1.5) if i % 2 else fill(s+42, 4, -13+.3*i, 1.2, 1.5))
    for i in range(8): s = 624+48*i; beat(s, 16, -4.5+.2*i, (0, 3, 6, 10, 14) if i % 2 == 0 else (0, 3, 8, 11), (4, 12)); (toms(s+39, -11+.3*i, 1.5) if i % 2 else fill(s+42, 4, -12+.3*i, 1.2, 1.5))
    for i in range(3):                                                                   # the club
        s = 1008+48*i; [kick(s+12*q, 1.5) for q in range(4)]; [hat(s+12*q+6, -9, True) for q in range(4)]; [hat(s+3*q, -16, False) for q in range(16)]; [snare(s+12+24*q, -2.5, q) for q in range(2)]
    fill(1140, 8, -9, .8, 1.5); cym(1152, -7, .8, 2.)
    for i in range(4): s = 1152+36*i; beat(s, 12, -3.4+.3*i, (0, 4, 6, 10), (8,)); toms(s+30, -12+.5*i, 1.5)                # bars of three beats
    roll(1278, 1296, -7); cym(1296, -5, .8, 2.2)
    for i in range(7): s = 1296+48*i; beat(s, 16, -3.2+.25*i, (0, 3, 6, 8, 11, 14), (4, 12)); (toms(s+39, -9+.3*i, 1.5) if i % 2 else fill(s+36, 8, -12+.3*i, .8, 1.5))
    roll(1602, 1632, -5); cym(1632, -4, 1.0, 2.4); beat(1632, 15, -1.5, (0, 3, 6, 8, 11, 14), (4, 12)); fill(1668, 8, -8, .8, 1.5); boom(1632, -2, 40, 1.8, -10); boom(1680, -2, 34, 3.2, -8); [heart(1704+24*q, -10) for q in range(2)]
    roll(1750, 1776, -6); cym(1776, -4, 1.0, 2.4); boom(1776, -1, 38, 2.4, -10); [beat(1776+48*q, 16 if q == 0 else 15, -3, (0, 4, 8, 12), (4, 12)) for q in range(2)]; fill(1860, 8, -9, .8, 1.5); boom(1872, -3, 36, 2.2, -10); [snare(1896+1.5*q, -20+.8*q, q) for q in range(16)]; roll(1890, 1920, -5); cym(1920, -2, 1.0, 2.6); boom(1920, 0, 36, 2.6, -8); beat(1920, 14, -2, (0, 4, 8, 12), (4, 12)); roll(1950, 1968, -6); cym(1968, -2, .7, 3.); boom(1968, 0, 34, 3., -8)
def main(film, folder, out_, real_=None):
    F = json.load(open(film)); X_ = [x for x in F['shots']]; h = hall(rt=2.7, bright=.55, pre=.026); L = {}; R.r = np.random.default_rng(31); R.M = M = Mix(END/24.); n = M.n; t = np.arange(n)/SR*24; dyn = db(np.interp(t, *zip(*DYN))).astype(np.float32)[:, None]; room = lambda x: signal.fftconvolve(x, h, axes=0)[:n].astype(np.float32)*db(-3.5)
    for part, (g, width, send) in PART.items():
        T = takes_(folder, part, ('1', '2', '3')) if folder != '-' else []
        if not T: continue
        gt = db(np.interp(t, *zip(*gate(part)))).astype(np.float32)[:, None]; y = np.zeros((n, 2), np.float32)
        for i, x in enumerate(T): x = x[:n]*gt[:len(x[:n])]; x = np.pad(x, ((0, n-len(x)), (0, 0))); x = x*db(-20-active(x, part)); m = x.mean(1, keepdims=True); s = x-m; q = 0. if len(T) == 1 else width*(-1 if i == 0 else 1); a = (q+1)*np.pi/4; y += (m*np.array([[np.cos(a), np.sin(a)]], np.float32)*1.4142+s*1.6)/math.sqrt(len(T))
        y = filt(y, 'high', dict(ost=180, mag=250, cho=110, pno=45, str=60).get(part, 32), 2)*db(g)*dyn; L['n_'+part] = y+room(y*db(send))
    for part, (g, send) in REAL.items(): R.M = Mix(END/24.); R.r = np.random.default_rng(3); real(part); y = R.M.t.get('real_'+part, np.zeros((n, 2), np.float32)); y = y*db(-20-active(y, part)+g)*dyn; L['p_'+part] = (y+room(y*db(send)))*db(-2)
    if 'n_pno' not in L: R.M = Mix(END/24.); [mput('tone', piano(m, round(min(d, 40)/24+.5, 2), .6), f, -8, -.1, None) for q, m, f, d in NO.NOTES if q == 'pno']; y = R.M.t['tone']; y = y*db(-20-active(y, 'pno')+PNO_); L['p_pno'] = y+room(y*db(-6))
    # three bars of club: an electronic bass and short chords under the orchestra
    R.M = Mix(END/24.); [key_(1008+48*i+6*q, NO.V[c][0][1], 4.4, -9, 700+500*(q % 2), 2.2, -30, 0., 5, .5) for i, c in enumerate(('Eb', 'Bb', 'F')) for q in range(8)]; [key_(1008+48*i+12*q+6, m, 2.6, -17, 3600, 3., -8, (-.4, .4)[q % 2], 5) for i, c in enumerate(('Eb', 'Bb', 'F')) for q in range(4) for m in NO.V[c][1]]; L['club'] = sum(R.M.t[k] for k in R.M.t if k[:4] != 'hall')[:n]*db(7)
    mus = sum(L.values()); add = np.zeros_like(mus); P_ = [(0, 15000)]
    # the club comes from behind a door and opens; in slow motion the world is dull; before the finale it opens again
    P_ += [(1002, 15000), (1007, 1400), (1012, 2200), (1034, 15000), (1676, 15000), (1684, 5200), (1760, 8000), (1775, 15000), (1870, 15000), (1876, 4200), (1912, 15000), (9999, 15000)]; mus = lp_sweep(mus, P_)
    R.M = M = Mix(END/24.); R.r = np.random.default_rng(31); drums3(); G_ = dict(drum=-2, hat=-5, air=-4, sub=-4, tone=-2, fx=-2, click=-4); dr = sum([M.t[k]*db(G_.get(k, -2)) for k in M.t if k[:4] != 'hall'])+M.halls(rt=2.5, bright=.55, pre=.024)*db(-4); R.M = M = Mix(END/24.); noises3(F); fi = sum([M.t[k]*db(dict(air=-4, sub=-4, tone=-2, fx=-1, click=-2).get(k, -2)) for k in M.t if k[:4] != 'hall'])+M.halls(rt=2.3, bright=.55, pre=.024)*db(-4); fi *= db(float(os.environ.get('NOISE', -9)))
    held = float(os.environ.get('HELD', -15))
    for x in X_:                                                                         # where time stops the sound of that moment stays in the air
        f = x['a']+x.get('live', 0)
        if x.get('kind') or f in (0,) or not (x.get('words') or x.get('live')): continue
        z = frozen(mus+dr, f, 30, held); a = int((f+1.5)*F_); add[a:a+len(z)] += z[:len(add)-a]
    if real_:
        for x in X_:
            p = '%s/%s.wav' % (real_, x['name'])
            if not os.path.exists(p): continue
            y, sr = sf.read(p, dtype='float32', always_2d=True); y = y if y.shape[1] == 2 else np.repeat(y[:, :1], 2, 1); lv = x.get('live', 0); v = float(os.environ.get('LIVE', -12))+x.get('loud', 0.)
            if x['name'] == 'cloth': continue
            if x.get('map'):                                                             # the drummer's own strokes, on our beat
                y2, sr = sf.read('%s/%s-go.wav' % (real_, x['name']), dtype='float32', always_2d=True); K_ = [(u, k) for u, k in x['map'] if u in x['strikes']]
                for u, k in K_: i0 = int(((k-1000)/60-.012)*SR); z = y2[i0:i0+int((.085 if k < 1018 else .26)*SR)].copy(); z = z/(np.abs(z).max()+1e-6); q = min(len(z)-1, int((.02 if k < 1018 else .15)*SR)); z[-q:] *= np.linspace(1, 0, q)[:, None]**1.5; z[:int(.002*SR)] *= np.linspace(0, 1, int(.002*SR))[:, None]; a = int((u/24-.012)*SR); fi[a:a+len(z)] += z*db(float(os.environ.get('LIVE', -12))+4)
                continue
            if lv: d = lv+8; k = int(d*F_); z = y[-k:]; r_ = np.sqrt((z**2).mean())+1e-9; e = np.ones(len(z)); q = min(len(z), int(6*F_)); e[:q] = np.linspace(0, 1, q)**1.5; q = int(.012*SR); e[-q:] = np.linspace(1, 0, q); z = z/r_*db(-19.+v)*e[:, None]; a = int((x['a']+lv)*F_)-len(z); o = max(0, -a); fi[a+o:a+len(z)] += z[o:].astype(np.float32)
            p2 = '%s/%s-go.wav' % (real_, x['name'])
            if x.get('go') and os.path.exists(p2): y, sr = sf.read(p2, dtype='float32', always_2d=True); y = y if y.shape[1] == 2 else np.repeat(y[:, :1], 2, 1); k = int(26*F_); z = y[:k]; r_ = np.sqrt((z**2).mean())+1e-9; e = np.ones(len(z)); q = int(.05*SR); e[:q] = np.linspace(0, 1, q); q = min(len(z)-1, int(10*F_)); e[-q:] = np.linspace(1, 0, q); z = z/r_*db(-19.+v)*e[:, None]; a = int((x['a']+x['go'])*F_); fi[a:a+len(z)] += z[:max(0, len(fi)-a)].astype(np.float32)
    if os.environ.get('STEMS'): np.savez(os.environ['STEMS'], add=add, dr=dr, fi=fi, **L)
    x = (mus+add+dr+fi)[:N]; print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in {**L, 'music': mus, 'drums': dr, 'noises': fi}.items()}, flush=True); x = filt(x, 'high', 30, 2); e_ = [float(q) for q in os.environ.get('TONE', '-1,2.5,3').split(',')]; x = shelf(x, 130, e_[0], False); x = shelf(x, 2600, e_[1]); x = shelf(x, 7500, e_[2]); f = int(.5*SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; m = __import__('pyloudnorm').Meter(SR); g = 0.
    for _ in range(6): z = db(-1.6)*np.tanh(x*db(g)/db(-1.6)); g += float(np.clip(-14-m.integrated_loudness(z.astype(np.float64)), -9, 9))
    sf.write(out_, z, SR, subtype='PCM_24'); print('%.1f LUFS, %.2f s, peak %.1f dB' % (m.integrated_loudness(z.astype(np.float64)), len(z)/SR, 20*np.log10(np.abs(z).max()))); print(' '.join('%.0f' % (20*np.log10(np.sqrt((z[i*F_:(i+48)*F_]**2).mean())+1e-9)) for i in range(0, END, 48)))
if __name__ == '__main__': main(*sys.argv[1:])
