"""The sound of "Sorry we're late.": the orchestra of ten/small, cut on the beat where the harmony allows it (the seven notes on the piano before the storm; A major into D minor from the sea to the street; the music of the two chairs comes back at the door and climbs over C into D major at midnight), and the noises of the door and the ducks.
python ten/late/sound.py <layers of ten/small/music.py> <out.wav>"""
import os, sys, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../..']; os.environ['FILM'] = 'small'
from ten.small.music import *
H = os.path.dirname(os.path.abspath(__file__)); E_ = 1200; F_ = SR//24
SEG = ((0, 24, 96, 0), (96, 120, 180, 1), (276, 360, 588, 1), (864, 600, 60, 10), (924, 584, 12, 8), (936, 948, 24, 8), (960, 972, 156, 2))          # first frame here, first frame there, length, frames of crossfade before it
FILM_ = ((96, 120, 180), (276, 360, 552), (960, 972, 156))                                     # where the noises of the old scenes come along
def cut(y, seg):
    n = E_*F_; o = np.zeros((n+4*SR, 2), np.float32)
    for i, q in enumerate(seg):
        a, b, l = q[:3]; x = q[3] if len(q) > 3 else 1; nx = (seg[i+1][3] if len(seg[i+1]) > 3 else 1) if i+1 < len(seg) and seg[i+1][0] == a+l else 0; tail = 40 if i+1 == len(seg) else 0; s0 = max(0, (b-x)*F_); s1 = min(len(y), (b+l+tail)*F_); z = y[s0:s1].copy(); k = b*F_-s0
        if k > 0: z[:k] *= np.sin(np.linspace(0, np.pi/2, k))[:, None]
        if nx: m = nx*F_; e = len(z)-tail*F_; z[e-m:e] *= np.cos(np.linspace(0, np.pi/2, m))[:, None]
        elif not tail: m = min(int(.05*SR), len(z)); z[-m:] *= np.linspace(1, 0, m)[:, None]
        p = a*F_-k; z = z[max(0, -p):]; p = max(0, p); o[p:p+len(z)] += z
    return o[:n]
def knock(f, g=0.):
    n = int(.5*SR); t = np.arange(n)/SR; r = np.random.default_rng(int(f)); x = sum(a*np.sin(2*np.pi*h*t+p)*np.exp(-t/d) for h, a, d, p in ((118, 1., .055, 0), (186, .7, .045, .4), (322, .5, .030, 1.), (610, .28, .018, 2.), (1240, .12, .012, 0), (2630, .10, .060, 1.), (3910, .06, .050, 2.))); c = r.normal(size=n)*np.exp(-t/.0035)*.5; x = (x+c)*np.minimum(1, t/.0008); R.M.put('fx', ((np.stack([x, x], 1)/np.abs(x).max()).astype(np.float32), 0), f, g, .06, -9)
def squeak(f, g, up=1., d=.13, pan=0., back=True):
    """A rubber duck: a short breath through a small whistle, and the air goes back in, higher."""
    h = 1080*up; chirp(f, [(0, h*.72), (.18, h*1.28), (.6, h*1.16), (1, h*.86)], d, g, pan, -9, .012, int(f*7) % 97, 'fx', (1., .62, .34, .2, .1)); back and chirp(f+d*24+1.1, [(0, h*1.35), (.4, h*1.62), (1, h*1.22)], d*.8, g-9, pan, -9, .010, int(f*5) % 89, 'fx', (1., .4, .2))
def places():
    import re; s = open(H+'/l16_ducks.py', encoding='utf-8').read(); a = s.index('def places()'); b = s.index('def hop('); ns = {'np': np}; exec(s[a:b], ns); return ns['places']()
def new():
    """Everything that is heard for the first time in this film."""
    for a, b, g in ((0, 97, -25), (828, 960, -23), (1112, 1200, -26)): bed(a, b, 160, 900, g, a % 13, [(0, .5), (.3, 1.), (.6, .6), (1, .9)], 'air', -14); bed(a, b, 1800, 5200, g-14, a % 11, [(0, .6), (.4, .4), (.7, 1.), (1, .6)], 'air', -14)
    [knock(f, -1.5+i*.8) for i, f in enumerate((6, 12, 18))]; [bed(h+8, h+27, 500, 4200, -11+i*1.5, 41+i, [(0, 0), (.35, .5), (.62, 1.), (1, 0)], 'fx', -16) for i, h in enumerate((6, 12, 18))]; [bed(h+15, h+20, 90, 420, -10+i*1.5, 51+i, [(0, 1.), (.3, .5), (1, 0)], 'fx', -14) for i, h in enumerate((6, 12, 18))]; fx(K('metalLatch', semis=-3, cut=.25), 25, -3, .1, -8); fx(K('doorOpen_1', semis=-2, cut=.9, fade=.4), 27, -5, .1, -8); fx(K('creak2', semis=1, cut=.7, fade=.3), 30, -23, .1, -8)
    fx(K('creak1', semis=-1, cut=.9, fade=.4), 926, -21, -.1, -8); fx(K('doorOpen_2', semis=-3, cut=.9, fade=.4), 928, -15, -.1, -8); swoosh(957, -2, .8, -13)
    for i, (x, y, k, a) in enumerate(places()):
        if i == 2: continue                                                                    # this one is late
        d = 1116+(10 if i == 0 else 20+7.*(-.33-y)+.7*(i % 3)); squeak(d+1, 9. if i == 0 else -8.-1.2*abs(y+.4), 1. if i == 0 else float(np.interp(k, (.118, .150), (1.75, 1.25))), .15 if i == 0 else .085, float(np.clip(x*1.6, -.7, .7)), i < 4)
    M_ = (74, 69, 74, 73, 74, 78, 76); [(harp_(1137+3*i, m, -3, 'tone'), play('glock', m+12, 1137+3*i, 8, -11, .6, .1, 'tone', .5)) for i, m in enumerate(M_)]; 
    A, S = 1116+36, 5; [(squeak(A+S*j+.6, -9.+j*.8, 1.75, .05, .75-.13*j, False), bed(A+S*j, A+S*j+4, 300, 3600, -9 if j < 3 else -15, 61+j, [(0, 1.), (.25, .6), (1, 0)], 'fx', -14)) for j in range(1, 5)]; squeak(A+S*5+.8, 7.5, 1.38, .13, .25)          # over the snow, on to the mat, there
    [harp_(1179, m, -1, 'tone') for m in (50, 62, 69, 74, 78)]; play('glock', 86, 1179, 14, -9, .6, .1, 'tone', .5)                                                       # the last chord has waited too
def main(L2, out):
    G = json.load(open(H+'/../small/look/balance.json')); y = 0
    for p in glob.glob(L2+'/*.wav'):
        k = os.path.basename(p)[:-4]
        if k != 'film': y = y+sf.read(p, dtype='float32')[0]*db(G.get(k, 0.))
    o = cut(y, SEG); fi = cut(sf.read(L2+'/film.wav', dtype='float32')[0]*db(G.get('film', 0.)), FILM_); R.M = M = Mix(E_/24.); R.r = np.random.default_rng(31); new(); n = len(o); q = sum([M.t[k][:n]*db(dict(air=-3, tone=-1).get(k, 0)) for k in M.t if k[:4] != 'hall'], np.zeros((n, 2), np.float32))+M.halls(rt=2.4, bright=.5, pre=.022)[:n]*db(-4); t = np.arange(n)/F_; dy = db(np.interp(t, *zip(*((0, 0), (90, 0), (96, 0), (826, 0), (830, 1.5), (864, 2.5), (930, 3.), (936, 0), (960, 0), (1112, 0), (1120, -9), (1132, -30), (1200, -40))))).astype(np.float32)[:, None]; o = o*dy
    q = q*db(3.); z = finish({'music': o, 'film': fi, 'new': q}, out, gains=dict(music=0., film=0., new=0., low=G.get('low', 0.))) if False else None
    x = o+fi+q; x = shelf(x, 130, G.get('low', 0.), False); x = shelf(x, 2600, 2.5); x = shelf(x, 7500, 4.); f = int(.12*SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; m = pyln.Meter(SR) if 'pyln' in globals() else __import__('pyloudnorm').Meter(SR); g = 0.
    for _ in range(6): z = db(-1.6)*np.tanh(x*db(g)/db(-1.6)); g += float(np.clip(-14-m.integrated_loudness(z.astype(np.float64)), -9, 9))
    sf.write(out, z, SR, subtype='PCM_24'); pk = 20*np.log10(np.abs(signal.resample_poly(z, 4, 1, axis=0)).max()+1e-9); print('%.1f LUFS, true peak %.2f dB, %.2f s' % (m.integrated_loudness(z.astype(np.float64)), pk, len(z)/SR)); print(' '.join('%.0f' % (20*np.log10(np.sqrt((z[i*F_:(i+24)*F_]**2).mean())+1e-9)) for i in range(0, E_, 24)))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
