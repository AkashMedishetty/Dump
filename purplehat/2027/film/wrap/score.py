"""The music of the wrap-up, 120 beats a minute (a beat is 12 pictures). One idea: time stops, so the band stops too. Everybody hits once, together, and the chord hangs in the air while the picture is frozen; then low brass and guitar hammer the way to the next event.
Two times three notes hold it together: up, F G B flat ("You were there"), and down, D C B flat ("So were we").
python wrap/score.py <rooms.json> <out.wav> [folder with the real sound of the clips]"""
import os, sys, json, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..']; os.environ['FILM'] = 'small'
from ten.small.gear import *
from ten.small.music import *
H = os.path.dirname(os.path.abspath(__file__)); F_ = SR//24
CH = dict(Gm=('G1 G2 D3', 'G3 Bb3 D4 G4', 'G4 Bb4 D5 G5'), Eb=('Eb1 Eb2 Bb2', 'G3 Bb3 Eb4 G4', 'G4 Bb4 Eb5 G5'), Bb=('Bb1 Bb2 F3', 'F3 Bb3 D4 F4', 'F4 Bb4 D5 F5'), F=('F1 F2 C3', 'F3 A3 C4 F4', 'A4 C5 F5 A5'), Cm=('C2 C3 G3', 'G3 C4 Eb4 G4', 'G4 C5 Eb5 G5'), D=('D2 D3 A3', 'F#3 A3 D4 F#4', 'F#4 A4 D5 F#5'))
CH = {k: tuple(x.replace('Eb', 'D#').replace('Bb', 'A#').split() for x in v) for k, v in CH.items()}; fl = lambda s: s.replace('Bb', 'A#').replace('Eb', 'D#').replace('Ab', 'G#')
def line_(w, L, g, tr='str', hard=.9, rel=.25, up=0, n=3):
    """'F4@588+12 G4@600+12': note, picture, length."""
    for q in fl(L).split():
        m, r_ = q.split('@'); f, d = map(int, r_.split('+')); m = midi(m)+up
        if w in ('vln', 'vla', 'vc'): lush(w+'.sus', m, f-1, d+1, g, tr, hard, rel, .05, n)
        else: d < 7 and play(w+'.stac', m, f, d, g, hard, -8, tr, .12) or d >= 7 and (play(w+'.stac', m, f, 4, g-2, hard, -8, tr, .12), play(w+'.sus', m, f-.4, d, g, hard, -7, tr, .22, .03))
def slam(f, ch, g=0., d=3., huge=0):
    """Time stops: everybody, once."""
    lo, mid, hi = CH[ch]; big(f, g, huge); boom(f, g-6, 46, 1.4, -16)
    [play('tbn.stac', m, f, d+1, -5+g, .98, -6, 'brass', .15) for m in lo[1:]]; [play('hn.stac', m, f, d+1, -6+g, .98, -6, 'brass', .15) for m in mid[:3]]; [play('tpt.stac', m, f, d, -8+g, .98, -6, 'brass', .12) for m in hi[:3]]; [lush('vla.spic' if i < 2 else 'vln.spic', midi(m), f, 2.4, -9+g, 'str', .95, .2, .004, 3) for i, m in enumerate(mid[1:3]+hi[1:])]; [play('cb.spic', m, f, 3, -6+g, .95, -10, 'str') for m in lo[:1]]
    guitar(f, lo[1], d+2, -9+g, 0., -10); [bari(f, m, 3, -8+g) for m in lo[1:2]]; snare(f, -5+g)
def drive(a, notes, g=0., step=6, last=None, gt=True):
    """Low brass, baritone sax, bass and guitar, all on the same few notes: the way to the next stop."""
    for i, n in enumerate(fl(notes).split()):
        f = a+step*i if last is None or i < last else a+step*last+3*(i-last)
        if n == '-': continue
        u = g-3.+.6*i; tromb(f, n, 3.4, u-3, .3, -10, .35); bari(f, n, 3.2, u-4); play('tbn.stac', n, f, 3.4, u-4, .95, -9, 'brass', .10); play('cb.spic', midi(n)-12 if midi(n) > 42 else midi(n), f, 2.6, u-4, .9, -14, 'str'); play('vc.spic', n, f, 2.4, u-4, .95, -12, 'str'); gt and guitar(f, n, 2.6, u-8, .5, -16)
def oct_(a, b, ch, g, st=3, bright=0):
    """The strings that never stop running, in sixteenths."""
    A = CH[ch][1]+CH[ch][2][1:3]; P_ = (0, 2, 1, 3, 2, 4, 3, 1); n = int(round((b-a)/st)); [lush('vla.spic' if midi(A[P_[i % 8]]) < 65 else 'vln.spic', midi(A[P_[i % 8]])+(12 if bright and i % 8 in (3, 5) else 0), a+st*i, 1.5, g-(0 if i % 4 == 0 else 2.5), 'ost', .7, .1, .004, 2) for i in range(n)]
def beat(a, n, g=0., K_=(0, 6, 10, 14), C=(4, 12), h=True):
    """n sixteenths of the drums."""
    for i in range(n): f = a+3*i; i % 16 in K_ and kick(f, g); i % 16 in C and snare(f, g-1, i); h and hat(f, g-9-(0 if i % 4 == 2 else 3), i % 8 == 6)
def three(L, g=-6., who=('piano', 'harp', 'glock')):
    """The three notes, in the silence."""
    for n, f in L:
        m = midi(fl(n)); 'piano' in who and [mput('tone', piano(q, .9, .55), f+hum(.05), g-(3 if j else 0), -.1, -6) for j, q in enumerate((m, m-12))]; 'harp' in who and mput('tone', tone('harp', m, .9, .7, .5), f, g-3, .2, -5); 'glock' in who and play('glock', m+12, f, 9, g-9, .55, -4, 'tone', .5)
def arrow(x, f, g, pan=0., send=-14): R.M.put('fx', (x.astype(np.float32), 0), f, g, pan, send)
g_ = np.random.default_rng(4)
def swept(n, f, g, q=.7):
    """Noise through a band whose middle moves: f and g are lists of (0..1, value)."""
    x = g_.normal(size=(n, 2)); o = np.zeros_like(x); W = 1024; w = np.hanning(2*W)[:, None]; fr = np.fft.rfftfreq(2*W, 1/SR)
    for i in range(0, n-2*W, W): u = i/n; c = np.interp(u, *zip(*f)); s = np.fft.rfft(x[i:i+2*W]*w, axis=0)*np.exp(-(np.log(np.maximum(fr, 20)/c)/q)**2)[:, None]; o[i:i+2*W] += np.fft.irfft(s, axis=0)*np.interp(u, *zip(*g))
    return o/np.abs(o).max()
def shut(f, g=0.):
    """The shutter of a camera, close: that is when time stops. And the wave that runs out from it."""
    fx(K('ui/switch4', semis=5, cut=.05), f-.2, -5+g, .05, -14); fx(K('metalLatch', semis=9, cut=.05, hp=900), f+.9, -9+g, -.05, -14); n = int(1.0*SR); arrow(swept(n, [(0, 700), (.18, 3200), (1, 8500)], [(0, 0), (.015, 1), (.22, .4), (1, 0)]), f, -15+g); t = np.arange(int(.9*SR))/SR; s = np.sin(2*np.pi*np.cumsum(32+58*np.exp(-t/.10))/SR)*np.exp(-t/.34)*np.minimum(1, t/.003); arrow(np.stack([s, s], 1), f, -6+g, 0, None)
def lock(f, g=-15.): fx(K('metalLatch', semis=-9, cut=.09), f, g, 0, -8); fx(V('Slapstick/slapstick_rr2', semis=-6, cut=.06), f, g-3, 0, -10)
def glass(f, g=-6., n=190, long=.95):
    """A pane breaks: the crack, a thump, then small pieces, each with a few high tones of its own; fewer and fewer."""
    L = int((long+.4)*SR); o = np.zeros((L, 2)); t = np.arange(int(.09*SR))/SR; x = g_.normal(size=(len(t), 2)); x = np.diff(np.concatenate([x[:1], x]), axis=0); o[:len(t)] += x*np.exp(-t/.011)[:, None]*.5
    for i in range(n):
        at = min(long, g_.exponential(.15)) if i > 9 else g_.uniform(0, .018); d = 10**g_.uniform(-2.0, -.95); m = int(min(.38, d*6)*SR); t = np.arange(m)/SR; q = 10**g_.uniform(3.28, 3.93); w = sum(np.sin(2*np.pi*min(q*r, 15000)*t+g_.uniform(0, 6.3))*np.exp(-t*r**.8/d)*v for r, v in ((1, 1.), (g_.uniform(1.4, 1.7), .6), (g_.uniform(2.1, 2.6), .35))); a = int(at*SR); w = w[:L-a]*g_.uniform(.15, 1.)**2*math.exp(-at/.33)*np.minimum(1, t[:L-a]/.0006); c = g_.uniform(0, 1); o[a:a+len(w)] += np.stack([w*math.cos(c*1.57), w*math.sin(c*1.57)], 1)*.55
    o = np.tanh(o/np.abs(o).max()*2.2); arrow(o/np.abs(o).max(), f, g, 0., -10); fx(K('metalLatch', semis=-12, cut=.10), f, g-6, 0, -10)
def came(kind, f, n=2, q=0.):
    """The letters are there; every way in has its own sound."""
    if kind == 'ride': lock(f+6.5, -15+q); n > 1 and lock(f+8, -17+q)
    elif kind == 'drop': [(fx(K('bookPlace%d' % (1+i), semis=-7-i, cut=.16), f+7+1.4*i, -8-2*i+q, -.15+.3*i, -9), fx(V('Slapstick/slapstick_rr2', semis=-9, cut=.08), f+7+1.4*i, -15+q, 0, -10)) for i in range(n)]
    elif kind == 'rise': m = int(.36*SR); arrow(swept(m, [(0, 350), (.8, 2600), (1, 1800)], [(0, 0), (.75, 1), (1, 0)], .7), f+.5, -17+q); [lock(f+7.5+1.4*i, -16-2*i+q) for i in range(n)]
    elif kind == 'spin': fx(K('cardFan1', semis=3, cut=.42, fade=.1), f+.6, -9+q, -.1, -12); lock(f+8.2, -18+q)
    elif kind == 'fly': fx(S('perc_swoosh', semis=5), f+.5, -13+q, 0, -14); [fx(K('cardPlace%d' % (1+i % 4), semis=-3+i, cut=.09), f+5+.8*i, -13+q, -.4+.16*i, -10) for i in range(6)]
    elif kind == 'beam': m = int(.30*SR); arrow(swept(m, [(0, 180), (.8, 5200), (1, 2400)], [(0, 0), (.80, 1), (1, 0)], .5), f, -14+q); fx(K('bookPlace1', semis=-10, cut=.18), f+6, -8+q, 0, -9); m = int(.34*SR); arrow(swept(m, [(0, 3800), (1, 300)], [(0, 0), (.2, 1), (1, 0)], .6), f+6.4, -19+q); lock(f+15, -20+q)
    elif kind == 'slice': [fx(K('cardPlace%d' % (1+i % 4), semis=-4+1.5*i, cut=.07), f+1.2+.95*i, -11+q, (-.6, .6)[i % 2], -12) for i in range(7)]; lock(f+8.4, -14+q)
    elif kind == 'echo': [lock(f+6.5+2.1*i, -14-5*i+q) for i in range(4)]; m = int(.5*SR); arrow(swept(m, [(0, 2600), (1, 420)], [(0, 0), (.1, 1), (1, 0)], .7), f+6, -19+q)
    elif kind == 'ring': m = int(1.25*SR); x = swept(m, [(0, 500), (.3, 2600), (1, 900)], [(0, 0), (.18, 1), (1, 0)], .5); t = np.arange(m)/SR; c = .5+.45*np.sin(2*np.pi*2.1*t); x = x.mean(1); arrow(np.stack([x*np.cos(c*1.57), x*np.sin(c*1.57)], 1), f+.5, -12+q); lock(f+9, -19+q)
    elif kind == 'swing': fx(K('beltHandle1', semis=2, cut=.22, hp=500), f+1.2, -13+q, .1, -12); [lock(f+4+1.6*i, -17-i+q) for i in range(n)]
def out(kind, go, b, g=0.):
    """The way to the next event, by its kind."""
    if kind in ('left', 'right', 'up', 'down'): n = int(.50*SR); arrow(swept(n, [(0, 500), (.6, 3600), (1, 900)], [(0, 0), (.35, .3), (.62, 1), (.78, .45), (1, 0)], .6), b-4-.62*12, -11+g); fx(S('perc_swoosh', semis=2), b-7, -10+g, 0, -16)
    elif kind == 'wave': n = int((b-go+3)/24*SR); arrow(swept(n, [(0, 8000), (.8, 1500), (1, 500)], [(0, 0), (.5, .22), (.90, 1), (1, 0)], .8), go, -11+g); fx(swell(PI+'ambi_dark_woosh.flac', .5, .2, 3), b-1, -12+g, 0, -14)
    elif kind == 'shatter': glass(go+.2, -12+g, 40, .25); glass(go+2.4, -7+g); n = int(.55*SR); arrow(swept(n, [(0, 900), (.45, 2600), (1, 600)], [(0, 0), (.3, 1), (.6, .4), (1, 0)], .8), go+2, -12+g)
    elif kind == 'badge': m = (go+b)/2; n = int(.42*SR); [arrow(swept(n, [(0, 600), (.5, 2600), (1, 700)], [(0, 0), (.5, 1), (1, 0)], .6), c-.21*24, v+g, p) for c, v, p in ((go+2.5, -14, -.2), (m, -10, .1), (b-3, -14, .2))]; fx(K('cardPlace3', semis=-5, cut=.14), go+.8, -9+g, 0, -10); fx(K('bookFlip2', semis=-3, cut=.30, fade=.08), m-3, -7+g, .1, -10); fx(K('metalLatch', semis=6, cut=.08, hp=900), m+1.5, -15+g, .2, -8)
    elif kind == 'tiles': n = int((b-go)/24*SR); arrow(swept(n, [(0, 500), (.55, 3000), (1, 900)], [(0, 0), (.45, 1), (1, 0)], .7), go, -15+g); [fx(K('cardPlace%d' % (1+i % 4), semis=float(g_.uniform(1, 7)), cut=.045, hp=500), go+1.2+(b-go-4)*(i/30)**.85, -20+g+5*math.sin(math.pi*i/30), float(g_.uniform(-.8, .8)), -10) for i in range(30)]
    elif kind in ('prism', 'beams'): m = 9 if kind == 'prism' else 13; [(fx(K('metalLatch', semis=-5+.4*i, cut=.075, hp=260), go+2.6+(b-go-7.5)*i/(m-1), -14+g, (-.7+1.4*i/(m-1)) if m == 9 else 0, -10), fx(K('bookPlace%d' % (1+i % 2), semis=-3, cut=.07), go+3.1+(b-go-7.5)*i/(m-1), -17+g, (-.7+1.4*i/(m-1)) if m == 9 else 0, -12)) for i in range(m)]; n = int((b-go)/24*SR); arrow(swept(n, [(0, 260), (.5, 900), (1, 320)], [(0, 0), (.5, 1), (1, 0)], .6), go, -14+g)
    elif kind == 'twist': [fx(K('metalLatch', semis=4-.9*i, cut=.05, hp=500), go+2+(b-go-6)*i/13, -18+g, .4*math.sin(i), -10) for i in range(14)]; n = int((b-go)/24*SR); x = swept(n, [(0, 320), (.5, 1900), (1, 420)], [(0, 0), (.5, 1), (1, 0)], .6); t = np.arange(n)/n; c = .5+.4*np.sin(2*np.pi*1.5*t); x = x.mean(1); arrow(np.stack([x*np.cos(c*1.57), x*np.sin(c*1.57)], 1), go, -11+g)
    elif kind == 'drum': u = np.linspace(0, 1, 400); e = (u*u*u*(u*(6*u-15)+10))*.72+u*u*(3-2*u)*.28; [fx(K('bookFlip%d' % (1+i % 3), semis=2, cut=.07, fade=.03), go+float(np.interp((i+.5)/5, e, u))*(b-go-.6), -10+g, 0, -12) for i in range(5)]; n = int((b-go)/24*SR); arrow(swept(n, [(0, 420), (.5, 3400), (1, 600)], [(0, 0), (.5, 1), (1, 0)], .6), go, -12+g)
    elif kind == 'liquid':
        for i in range(12): d = float(g_.uniform(.05, .13)); m = int((d+.05)*SR); t = np.arange(m)/SR; f0 = float(g_.uniform(260, 620)); w = np.sin(2*np.pi*np.cumsum(f0*(1+2.2*(t/d)**1.6))/SR)*np.minimum(1, t/.006)*np.exp(-(t/d)**2*2.4); c = float(g_.uniform(.2, .8)); arrow(np.stack([w*math.cos(c*1.57), w*math.sin(c*1.57)], 1), go+.8+(b-go-5)*(i/12)**1.1, -22+g+.4*i, 0., -9)
        n = int((b-go)/24*SR); arrow(swept(n, [(0, 240), (.75, 1200), (1, 500)], [(0, 0), (.7, 1), (1, 0)], .5), go, -12+g)
    elif kind == 'kaleido':
        n = int((b-go+4)/24*SR); t = np.arange(n)/SR; e = np.sin(np.pi*np.clip(t/t[-1], 0, 1))**1.6
        for i, m in enumerate((79, 82, 86, 87, 91, 94, 98, 99)): c = .5+.45*np.sin(2*np.pi*(1.1+.13*i)*t+i); w = np.sin(2*np.pi*440*2**((m-69)/12)*t+i)*e*(.6+.4*np.sin(2*np.pi*(5+.7*i)*t+i)); arrow(np.stack([w*np.cos(c*1.57), w*np.sin(c*1.57)], 1), go, -33+g, 0., -6)
        arrow(swept(n, [(0, 700), (.5, 5200), (1, 900)], [(0, 0), (.5, 1), (1, 0)], .7), go, -15+g)
    elif kind == 'gallery': n = int((b-go)/24*SR); arrow(swept(n, [(0, 500), (.5, 2400), (1, 500)], [(0, 0), (.22, .8), (.5, .55), (.8, 1), (1, 0)], .8), go, -11+g); [fx(K('ui/switch4', semis=float(g_.uniform(1, 9)), cut=.05), go+2+(b-go-5)*i/15, -17+g+3*math.sin(math.pi*i/15), -.8+1.6*((i*7) % 15)/14, -10) for i in range(16)]
    else: n = int(.95*SR); arrow(swept(n, [(0, 240), (.62, 1900), (1, 420)], [(0, 0), (.45, .25), (.64, 1), (.72, .5), (1, 0)], .8), b-.62*.95*24, -10+g); fx(S('perc_swoosh', semis=-5), b-6, -11+g, 0, -14)
def flight(a, b, n, at, g=0.):
    """The tunnel: air that grows and falls with the speed, and every month that rushes past on one side."""
    L = int((b-a)/24*SR); arrow(swept(L, [(0, 220), (.5, 1500), (1, 260)], [(0, .15), (.5, 1), (.95, .2), (1, 0)], .9), a, -14+g)
    for k in range(n): m = int(.46*SR); x = swept(m, [(0, 420), (.5, 2900), (.6, 1900), (1, 380)], [(0, 0), (.5, 1), (1, 0)], .55).mean(1); p = np.linspace(.5, (.08, .92)[k % 2], m); arrow(np.stack([x*np.cos(p*1.57), x*np.sin(p*1.57)], 1), a+at+10*k-.25*24, -9+g)
def frozen(y, f, d, g=-9.):
    """The sound of the moment, held still: the colours of 170 thousandths of a second, without their time."""
    N_ = 8192; a = int((f+.35)*F_); s = y[a:a+N_]*np.hanning(N_)[:, None]; X = np.abs(np.fft.rfft(s, axis=0)); fr = np.fft.rfftfreq(N_, 1/SR); n = int(d*F_); o = np.zeros((n+N_, 2)); h = N_//4; w = np.hanning(N_)[:, None]
    for i in range(0, n, h): u = i/n; c = 5200*(1-u)**2+500; o[i:i+N_] += np.fft.irfft(X*np.exp(1j*g_.uniform(0, 2*np.pi, X.shape))/(1+(fr/c)**4)[:, None], axis=0)*w
    o = o[:n]; t = np.linspace(0, 1, n); o *= (np.minimum(1, t/.04)*(1-t)**.8)[:, None]; r = np.sqrt((s**2).mean())+1e-9; return (o/(np.sqrt((o[:n//2]**2).mean())+1e-9)*r*db(g)).astype(np.float32)
def compose(R_):
    S_ = [x['stop'] for x in R_ if 'stop' in x]; B_ = [x['b'] for x in R_ if 'stop' in x]; G_ = [x['go'] for x in R_ if 'stop' in x]; E = R_[-1]['a']; n = len(S_); crew, there = n-2, n-1; T = dict(hem=[i for i in range(1, crew) if S_[i+1]-S_[i] < 48], top=[i for i in range(1, crew) if S_[i] > max([S_[j] for j in range(1, crew) if S_[j+1]-S_[j] < 48] or [1e9])]); LOW = [i for i in range(1, crew) if i not in T['hem'] and i not in T['top']]
    three([('G4', 0), ('A#4', 6)], -7, ('piano',)); oct_(0, 12, 'Gm', -20); roll(3, 12, -14); slam(S_[0], 'Gm', 1., 4, 1); three([('F4', S_[0]+12), ('G4', S_[0]+18), ('Bb4', S_[0]+24)], -5); drive(S_[0]+30, 'G2 Bb2 C3', -3); oct_(S_[0], S_[1], 'Gm', -17); beat(S_[0]+36, 4, -4)
    WAY = dict(Gm=('Eb', 'G2 G2 Bb2 C3 D3'), Eb=('Bb', 'Eb2 Eb2 G2 Ab2 A2'), Bb=('F', 'Bb2 Bb2 A2 G2 G2'), F=('Gm', 'F2 F2 A2 F2 F#2')); c = 'Gm'; MEL = (('F4', 'G4', 'Bb4'), ('G4', 'Bb4', 'Eb5'), ('F4', 'Bb4', 'D5'), ('F4', 'A4', 'C5')); CO = ('D5 C5 Bb4 D5', 'G5 F5 Eb5 G5', 'F5 D5 C5 Bb4', 'A4 C5 F5 A5')
    for k, i in enumerate(LOW):
        s, e = S_[i], S_[i+1]; two = k >= 4; slam(s, c, .5+.2*k, 3, k % 4 == 0); three(list(zip(MEL[k % 4], (s+6, s+12, s+18))), -8, ('harp', 'glock') if two else ('piano', 'glock')); [tick(s+6*q, -19, q % 2) for q in range(1, 4)]; drive(s+24, WAY[c][1], -1.5+.25*k, 6, 3); oct_(s, e, c, -17+.4*k, 3, two); beat(s+24, 8, -3+.3*k, (0, 3, 6), (4,)); toms(s+39, -12+.4*k, 1.5) if k % 2 else fill(s+42, 4, -12, 1.5, 1.5)
        if two: line_('vln', ' '.join('%s@%d+%d' % (m, s+12*q, 11) for q, m in enumerate(CO[k % 4].split())), -9+.4*(k-4)); line_('vln', ' '.join('%s@%d+%d' % (m, s+12*q, 11) for q, m in enumerate(CO[k % 4].split())), -12, up=-12); [play('hn.sus', m, s+24, 22, -11, .85, -6, 'brass', .3, .08) for m in CH[WAY[c][0]][1][:2]]
        c = WAY[c][0]
    HE = (('Cm', 'C3 C3 D3 Eb3'), ('Eb', 'Eb3 Eb3 D3 Eb3'), ('F', 'F2 F2 G2 A2'), ('D', 'D3 D3 E3 F#3'))
    for k, i in enumerate(T['hem']):
        s, e = S_[i], S_[i+1]; ch, L = HE[k % 4]; slam(s, ch, 1.5+.3*k, 3, 0); drive(s+12, L, .5+.4*k, 6); oct_(s, e, ch, -13+.7*k, 3, 1); beat(s+12, 8, -1.5+.4*k, (0, 2, 4, 6), (4,)); lo = CH[ch][2]; line_('vln', '%s@%d+16 %s@%d+17' % (lo[1], s, lo[2], s+18), -6+.5*k); line_('tpt', '%s@%d+5 %s@%d+5 %s@%d+10' % (lo[0], s+12, lo[1], s+18, lo[2], s+24), -11+.6*k, 'brass')
    if T['top']:
        a, z = S_[T['top'][0]], S_[crew]; M_ = (('Eb', 'F5@0+12 G5@12+12 Bb5@24+23'), ('F', 'D6@0+12 C6@12+12 A5@24+17'))
        for k, i in enumerate(T['top']):
            s = S_[i]; ch, L = M_[k % 2]; L = ' '.join('%s@%d+%s' % (q.split('@')[0], int(q.split('@')[1].split('+')[0])+s, q.split('+')[1]) for q in L.split()); slam(s, ch, 2.5, 4, 1); line_('vln', L, -3); line_('vln', L, -5, up=-12); line_('tpt', L, -8, 'brass', up=-12); line_('hn', L, -7, 'brass', up=-12); line_('tbn', L, -9, 'brass', up=-24); oct_(s, s+48, ch, -10, 3, 1); beat(s, 16, 1., (0, 3, 6, 8, 11, 14), (4, 12)); [guitar(s+6*q, CH[ch][0][1], 5, -12, .0 if q % 4 == 0 else .7) for q in range(8 if k == 0 else 7)]; [play('cb.sus', CH[ch][0][0], s, 46, -9, .9, -10), play('tbn.sus', CH[ch][0][1], s, 46, -10, .9, -8, 'brass', .2, .02)]; [big(s+q, -4) for q in (12, 24, 36)]; pad(s, 46, [('vla.sus', m) for m in CH[ch][1]], -15, .06)
        fill(z-12, 8, -9, 1., 1.5)
    s, e = S_[crew], S_[there]; [mput('tone', piano(midi(fl(q)), 2.4, .5), s+j*.12, -5, -.1, -5) for j, q in enumerate(('Bb1', 'F2', 'Bb2', 'D3', 'Bb4'))]; boom(s, -9, 40, 1.6, -14); [tick(s+6*q, -20, q % 2) for q in range(2, 12)]; three([('F4', s+24), ('G4', s+36), ('Bb4', s+48)], -4, ('piano',)); [mput('tone', piano(midi(fl(q)), 1.6, .42), s+24+6*j, -10, -.2, -6) for j, q in enumerate(('Bb2', 'F3', 'D4', 'F3', 'Eb2', 'Bb2', 'G3', 'Bb3'))]
    pad(s+12, 58, [('vc.sus', fl('Bb2')), ('vla.sus', 'F3'), ('vla.sus', 'D4')], -17, .8, .8); pad(s+66, e-s-66, [('vc.trem', fl('Eb3')), ('vla.trem', 'G3'), ('vla.trem', fl('Bb3')), ('vln.trem', fl('Eb4'))], -13, .5, .1); roll(e-30, e, -7); cym(e, -7, 1.2, 2.)
    s, e = S_[there], E; m = s+(e-s)//2; slam(s, 'Eb', 3., 5, 1); L = 'F5@%d+23 G5@%d+23 Bb5@%d+23 D6@%d+22' % (s, s+24, m, m+24); [line_('vln', L, -3, up=u) for u in (0, -12)]; line_('hn', L, -5, 'brass', up=-12); line_('tpt', L, -8, 'brass', up=-12); line_('tbn', L, -8, 'brass', up=-24)
    for a, z, ch in ((s, m, 'Eb'), (m, e, 'F')): oct_(a, z, ch, -10, 3, 1); [play('cb.sus', CH[ch][0][0], a, z-a-1, -7, .95, -8), play('tba.sus', CH[ch][0][1], a, z-a-1, -7, .95, -7, 'brass', .2, .03), play('tbn.sus', CH[ch][0][2], a, z-a-1, -8, .95, -7, 'brass', .2, .03)]; pad(a, z-a-1, [('vla.sus', q) for q in CH[ch][1]]+[('vc.sus', CH[ch][0][1])], -11, .08); [big(a+12*q, -3+.5*q, 0) for q in range(1, 4)]; [snare(a+12*q+9, -9, q) for q in range(4)]
    beat(m, 16, -1, (0, 4, 8, 12), (4, 12)); roll(e-24, e, -4); fill(e-12, 8, -7, .8, 1.5); swoosh(e, 0, 1.0, -6)
    # the end: the dark, "So were we.", everybody flies together, the mark
    boom(E, -3, 36, 2.2, -10); [(slam(E+f, ch, -2.+i, 3), line_('hn', '%s@%d+6' % (q, E+f), -3, 'brass', up=-12), three([(q, E+f)], -3, ('piano',))) for i, (f, q, ch) in enumerate(((6, 'D5', 'Gm'), (12, 'C5', 'F'), (18, 'Bb4', 'Eb')))]
    U = fl('Bb3 C4 D4 Eb4 F4 G4 A4 Bb4 C5 D5 Eb5 F5 G5 A5 Bb5 C6').split(); [lush('vln.spic' if midi(q) > 62 else 'vla.spic', midi(q), E+26+1.35*i, 1.6, -13+.55*i, 'str', .8, .12, .004, 3) for i, q in enumerate(U)]; [mput('tone', tone('harp', midi(q), .5, .8, .4), E+26+1.35*i, -12+.3*i, -.4+.05*i, -6) for i, q in enumerate(U)]; pad(E+24, 23, [('vla.trem', 'F3'), ('vla.trem', 'A3'), ('vln.trem', 'C4'), ('vln.trem', 'F4')], -11, .5, .05); roll(E+24, E+48, -5); cym(E+48, -4, 1.0, 2.6)
    for i in range(130): u = g_.random()**.6; fx(K('cardPlace%d' % (1+int(g_.integers(4))) if i % 3 else 'bookFlip%d' % (1+int(g_.integers(3))), semis=float(g_.uniform(2, 9)), cut=.05, fade=.03, hp=700), E+2+45*u, -31+13*u, float(g_.uniform(-.9, .9)), -10)
    f = E+48; lo, mid, hi = CH['Bb']; big(f, 3., 1); boom(f, 0, 38, 2.4, -10); [play('tba.sus', lo[1], f, 40, -5, .98, -6, 'brass', .9, .01), play('cb.sus', lo[0], f, 60, -6, .95, -8, 'str', 1., .01)]; [play('tbn.sus', q, f, 38, -6, .98, -6, 'brass', .9, .01) for q in (lo[1], lo[2], mid[1])]; [play('hn.sus', q, f, 38, -6, .98, -6, 'brass', .9, .01) for q in mid[1:]]; [play('tpt.sus', q, f, 36, -9, .95, -6, 'brass', .9, .01) for q in hi[:3]]; [lush('vln.sus' if midi(q) > 62 else 'vla.sus', midi(q), f, 54, -7, 'str', .95, 1.1, .02, 4) for q in mid+hi]; [mput('tone', piano(midi(q), 3., .9), f, -5, 0, -6) for q in lo+mid]; guitar(f, lo[1], 26, -11, 0., -9)
    three([('F5', E+74), ('Bb5', E+80)], -6, ('piano', 'harp', 'glock')); pop(E+91, 3, -6); key(E+114, -4); three([('D5', E+115), ('F5', E+118)], -9, ('glock', 'harp')); [mput('tone', piano(midi(fl(q)), 2.4, .5), E+126, -9, 0, -5) for q in ('Bb1', 'Bb2', 'F3', 'D4', 'Bb4')]
    for i, x in enumerate(R_):
        if 'stop' not in x: continue
        shut(x['stop'], -1. if i else 1.); lock(x['stop']+6.5); len(x['words']) > 1 and lock(x['stop']+8, -17); out(x.get('exit', 'letter'), x['go'], x['b'], 0. if i not in (crew,) else -4)
def main(rooms, out_, real_=None):
    R_ = json.load(open(rooms)); E = R_[-1]['b']; R.M = M = Mix(E/24.); R.r = np.random.default_rng(31); compose(R_); n = int(E/24*SR); t = np.arange(M.n)/F_; S_ = [x for x in R_ if 'stop' in x]; crew = len(S_)-2
    P_ = [(0, 9000)]; [P_.extend([(x['stop']-.5, 12000), (x['stop']+1.5, 520), (min(x['stop']+22, x['go']), 700), (x['b'], 12000)]) for x in S_[:crew]]; P_ += [(E+99, 16000)]; M.t['ost'] = lp_sweep(M.t['ost'], P_)
    W = dict(brass=0, str=-1., ost=-1., drum=0, hat=-3, air=-3, tone=-1, guitar=-3, synth=-6, fx=-1, click=-2, crowd=-4, sub=-2); print({k: round(float(20*np.log10(np.abs(v).max()+1e-9)), 1) for k, v in M.t.items()}, flush=True); mus = sum([M.t[k]*db(W.get(k, 0)) for k in M.t if k[:4] != 'hall' and k not in ('fx',)], np.zeros((M.n, 2), np.float32)); hal = M.halls(rt=2.3, bright=.55, pre=.024)*db(-4); x = mus+hal; add = np.zeros_like(x)
    for i, q in enumerate(S_[:crew+1]): z = frozen(x, q['stop'], max(14, q['go']-q['stop']+2), -8.); a = int((q['stop']+1.5)*F_); add[a:a+len(z)] += z[:len(add)-a]
    x = x+add+M.t.get('fx', 0)*db(W['fx'])
    if real_:                                                                                  # the real sound of the event, while the picture lives
        for i, q in enumerate(S_):
            p = real_+'/%s.wav' % q['name']
            if not os.path.exists(p): continue
            y, sr = sf.read(p, dtype='float32', always_2d=True); y = y if y.shape[1] == 2 else np.repeat(y[:, :1], 2, 1); d = q['stop']-q['a']; L = int((d+4)*F_); y = y[-L:] if len(y) > L else y; r_ = np.sqrt((y**2).mean())+1e-9; e = np.ones(len(y)); k = int(4*F_); e[:k] = np.linspace(0, 1, k)**1.5; e[-int(.012*SR):] = np.linspace(1, 0, int(.012*SR)); y = y/r_*db(-20.)*e[:, None]; a = q['stop']*F_-len(y); o = max(0, -a); x[a+o:a+len(y)] += y[o:]
    x = x[:n]; x = filt(x, 'high', 30, 2); x = shelf(x, 130, -1., False); x = shelf(x, 2600, 2.); x = shelf(x, 7500, 2.5); x = comp(x, -14, 1.8, .015, .14, 0.); f = int(.25*SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; m = __import__('pyloudnorm').Meter(SR); g = 0.
    for _ in range(6): z = db(-1.6)*np.tanh(x*db(g)/db(-1.6)); g += float(np.clip(-14-m.integrated_loudness(z.astype(np.float64)), -9, 9))
    sf.write(out_, z, SR, subtype='PCM_24'); print('%.1f LUFS, %.2f s, peak %.1f dB' % (m.integrated_loudness(z.astype(np.float64)), len(z)/SR, 20*np.log10(np.abs(z).max()))); print(' '.join('%.0f' % (20*np.log10(np.sqrt((z[i*F_:(i+12)*F_]**2).mean())+1e-9)) for i in range(0, E, 12)))
if __name__ == '__main__': main(*sys.argv[1:])
