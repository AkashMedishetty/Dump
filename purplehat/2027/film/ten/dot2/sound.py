"""The sound of "Orbit": 120 bpm, D major. Every ball is a voice of rubbed glass that climbs one step of the scale with each turn it makes, so it hurries by itself; at each turn a chime. Three balls on three heights are a chord that never stops climbing. Under it the harmony turns every eight beats (D, B minor, G to A). The fall: silence, holes rushing past, and the next rim.
python ten/dot2/sound.py <out.wav>"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.band import *
from ten import band
END_, TH_ = 288, 264; N_ = int(END_/24*SR)
import json
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'turns.json')))                    # frames after the rim at which a turn is complete, and the angle at every frame (from things.py)
PENTA = [m+12*o for o in range(5) for m in (50, 52, 54, 57, 59)]                                             # D E F# A B
RING = None
def voice(k, g, st=0):
    """The ball's own tone, laid round the loop."""
    n = int(TH_/24*SR); t = np.arange(n)/SR*24; T = np.array(W['turn']); i = np.searchsorted(T, t); note = np.array(PENTA, float)[np.clip(i+4, 0, len(PENTA)-1)]+st; w = int(.05*SR); note = np.convolve(np.pad(note, (w, w), 'edge'), np.ones(2*w+1)/(2*w+1), 'valid')
    x, sr = sf.read(GLASS[0], dtype='float32', always_2d=True); x = x.mean(1); x = x[int(.8*sr):int(.8*sr)+int(sr*1.9)]; L = len(x); c = int(.35*sr); u = np.linspace(0, 1, c, dtype=np.float32); y = x[:L-c].copy(); y[:c] = y[:c]*np.sqrt(u)+x[L-c:]*np.sqrt(1-u); L = len(y); ph = np.cumsum(440*2**((note-69)/12)/GLASS[1])*sr/SR % (L-1); j = ph.astype(int); q = y[j]*(1-(ph-j))+y[j+1]*(ph-j)
    q /= np.sqrt((q**2).mean()); a = np.interp(t, W['f'], W['a']); lv = np.interp(t, (0, 10, 150, 235, 258, 264), (0, .45, .6, 1., .8, 0)); pan = .55*np.cos(a)*np.interp(t, (0, 264), (1, .25)); s = np.stack([q*lv*np.sqrt((1-pan)/2), q*lv*np.sqrt((1+pan)/2)], 1)*db(g-24); at = (np.arange(n)+int(k*96/24*SR)) % N_; np.add.at(RING, at, s.astype(np.float32))
def film():
    global RING; band.tempo(3.); RING = np.zeros((N_, 2), np.float32); [voice(k, (0, -4, -4)[k]) for k in range(3)]; mput('glass', (RING, 0), 0, 0, 0, -7)
    for k in range(3):                                                                                     # a chime for every turn; the lens is with ball 0
        for i, t in enumerate(W['turn'][:-1]):
            f = (96*k+t) % END_; m = PENTA[min(i+9, len(PENTA)-1)]; g = -9+.25*i-(0 if k == 0 else 4); pan = .4*(1-i/15)
            play('glock' if m > 78 else 'marimba', m, f, 6, g-(3 if m > 78 else 0), .85, -6, 'tone', .6, pan=pan); i > 8 and k == 0 and put('click', (K('metalClick', semis=-4+.5*i, cut=.05), f, -17+.5*i, pan, -12))
        F = 96*k+TH_; put('click', (V('Woodblock/wood_click_mp', semis=-9, cut=.08), (F+1) % END_, -8 if k else -3, 0, -8), (K('metalPot2', semis=-3, cut=.25, fade=.15), (F+1.5) % END_, -12 if k else -7, 0, -7))
        for i in range(11): put('rattle', (K('metalClick', semis=9-1.1*i, cut=.05), (F+3+1.35*i) % END_, (-17 if k else -10)-.3*i, .3*math.sin(i), -9))          # the holes of the pipe
        L_ = (96*k) % END_; put('click', (K('metalClick', semis=-5, cut=.12), (L_-2) % END_, -10 if k else -5, .3, -8), (V('Anvil/Anvil_Hit1_v1_rr1_Mid', semis=5, cut=.5, fade=.4), L_, -17 if k else -11, .3, -5)); chime(L_, ('D5', 'F#5', 'E5')[k], -9 if k else -5, .3, 1.6); chime(L_, ('A5', 'B5', 'C#6')[k], -13 if k else -10, -.2, 1.4)
    ROOT = (((0, 'D2', 5), (6, 'D2', 2), (10, 'A1', 3), (14, 'C#2', 2)), ((0, 'B1', 5), (6, 'B1', 2), (10, 'F#2', 3), (14, 'A1', 2)), ((0, 'G1', 5), (6, 'G1', 2), (10, 'D2', 3), (14, 'G1', 2)))
    R2 = (((0, 'D2', 4), (6, 'F#2', 2), (8, 'A2', 3), (12, 'C#2', 3)), ((0, 'B1', 4), (6, 'D2', 2), (8, 'F#2', 3), (12, 'A1', 3)), ((0, 'A1', 4), (4, 'C#2', 2), (6, 'E2', 2)))
    PADS = (('D3', 'A3', 'F#4'), ('D3', 'B3', 'F#4'), ('D3', 'B3', 'G4'))
    for t in range(3):
        a = 96*t; bass(a, ROOT[t], -1); bass(a+48, R2[t], -1)
        for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), PADS[t]): play(w, q, a, 46 if t == 2 else 92, -20, .45, -5, rel=.5, att=.5)
        if t == 2: [play(w, q, a+48, 30, -20, .45, -5, rel=.4, att=.3) for w, q in zip(('vc.sus', 'vla.sus', 'vln.sus'), ('E3', 'A3', 'C#4'))]
        for h in (0, 48):
            if a+h == 240: kick(240, -2); kick(249, -5); snap(252, -8, 1); snap(258, -10, 2); continue
            [kick(a+h+q, -2 if q == 0 else -5) for q in (0, 18, 24)]; [snap(a+h+q, -8, q//12) for q in (12, 36)]
    for i in range(88): mput('hat', pick(SHAKE)(), 3*i, -17+(4 if i % 4 == 2 else 0)+rnd(.7), -.3, -18)
    whoosh(262, .9, -9, -2, 0, tail=.1); whoosh(281, .3, -8, 5, .3, tail=.35); [harp(282+1.1*i, m, -9, -.3+.1*i) for i, m in enumerate(('A5', 'B5', 'D6', 'E6', 'F#6'))]
if __name__ == '__main__':
    import glob
    from ten.dot2.edit import END; GLASS = (sorted(glob.glob('/opt/phe/samples/vcsl/Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow/*.wav'))[2], None)
    x, sr = sf.read(GLASS[0], dtype='float32', always_2d=True); x = x.mean(1)[int(.8*sr):int(2.7*sr)]; p = np.abs(np.fft.rfft(x*np.hanning(len(x)), 4*len(x))); GLASS = (GLASS[0], float(np.argmax(p)/(4*len(x)/sr))); print(GLASS); write(film, END, gains=dict(tone=1, glass=-3))
