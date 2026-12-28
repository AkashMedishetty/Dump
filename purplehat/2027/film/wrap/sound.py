"""The sound of the style test (14 s): the orchestra of "It starts small." (its layers, 120 beats a minute), cut on the beat, and two noises made here: time stops, and the camera goes through a letter.
python wrap/sound.py <layers folder> <balance.json> <out.wav>"""
import sys, json, glob, os, numpy as np, soundfile as sf, pyloudnorm; from scipy import signal
SR = 48000; F = SR//24; END = 336; STOP, PASS = (12, 72, 132, 186, 240), (60, 120, 168, 228, 306); db = lambda v: 10**(v/20)
def music(L, G):
    y = 0
    for p in glob.glob(L+'/*.wav'):
        k = os.path.basename(p)[:-4]
        if k != 'film': y = y+sf.read(p, dtype='float32')[0]*db(G.get(k, 0.))
    n = END*F; o = np.zeros((n+SR*3, 2), np.float32); a = y[360*F:(360+252)*F].copy(); q = int(.9*SR); c = 240*F; e = np.ones(len(a)); e[c-int(.03*SR):] = np.linspace(1, .0, len(a)-c+int(.03*SR))**2; o[:len(a)] += a*e[:, None]; b = y[972*F-int(.02*SR):(972+108)*F].copy(); b[:int(.02*SR)] *= np.linspace(0, 1, int(.02*SR))[:, None]; t = np.ones(len(b)); r = int(1.6*SR); t[-r:] = np.cos(np.linspace(0, np.pi/2, r))**2; o[c-int(.02*SR):c-int(.02*SR)+len(b)] += b*t[:, None]
    i = 10*F; o[:i] *= (np.linspace(0, 1, i)**1.5)[:, None]; return o[:n]
def band(x, lo, hi): return signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)
def swept(n, f, g, q=.7):
    """Noise through a band whose middle moves: f and g are lists of (0..1, value)."""
    x = g_.normal(size=(n, 2)).astype(np.float32); o = np.zeros_like(x); H = 1024; w = np.hanning(2*H)[:, None]
    for i in range(0, n-2*H, H): u = i/n; c = np.interp(u, *zip(*f)); s = np.fft.rfft(x[i:i+2*H]*w, axis=0); fr = np.fft.rfftfreq(2*H, 1/SR); s *= np.exp(-(np.log(np.maximum(fr, 20)/c)/q)**2)[:, None]; o[i:i+2*H] += np.fft.irfft(s, axis=0)*np.interp(u, *zip(*g))
    return o/np.abs(o).max()
g_ = np.random.default_rng(4)
def stop():
    n = int(1.5*SR); t = np.arange(n)/SR; f = 34+62*np.exp(-t/.10); low = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.42)*np.minimum(1, t/.003); x = np.stack([low, low], 1)*.95; x += swept(n, [(0, 500), (.12, 2600), (1, 7000)], [(0, 0), (.01, 1), (.2, .45), (1, 0)])*.30; k = np.exp(-t/.012)[:, None]*band(g_.normal(size=(n, 2)), 900, 9000)*.22; return x+k
def go(): n = int(.95*SR); return swept(n, [(0, 260), (.62, 1900), (1, 420)], [(0, 0), (.45, .25), (.64, 1), (.72, .5), (1, 0)], .8)
def main(L, bal, out):
    o = music(L, json.load(open(bal))); m = pyloudnorm.Meter(SR); o *= db(-15.5-m.integrated_loudness(o.astype(np.float64)))
    def put(x, at, g): i = int(at); a = max(0, -i); x = x[a:]; i += a; k = min(len(x), len(o)-i); o[i:i+k] += x[:k]*db(g)
    for f in STOP: put(stop(), f*F, -8.5 if f != 240 else -7)
    for f in PASS: put(go(), f*F-int(.62*.95*SR), -13)
    e = int(.5*SR); o[-e:] *= np.linspace(1, 0, e)[:, None]; g = 0.
    for _ in range(6): z = db(-1.6)*np.tanh(o*db(g)/db(-1.6)); g += float(np.clip(-14-m.integrated_loudness(z.astype(np.float64)), -9, 9))
    sf.write(out, z, SR, subtype='PCM_24'); print('%.1f LUFS, %.2f s, peak %.1f dB' % (m.integrated_loudness(z.astype(np.float64)), len(z)/SR, 20*np.log10(np.abs(z).max()))); print(' '.join('%.0f' % (20*np.log10(np.sqrt((z[i*F:(i+12)*F]**2).mean())+1e-9)) for i in range(0, END, 12)))
main(*sys.argv[1:4])
