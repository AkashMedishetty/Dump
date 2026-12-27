"""Puts a spoken voice over the music: python ten/small/voice.py <music.wav> <folder with 0016.wav, 0134.wav ... (the frame at which each line starts)> <out.wav>
The voice is close and dry with a little room; the music steps back while somebody speaks."""
import sys, os, glob, math, numpy as np, soundfile as sf, soxr; from scipy import signal as sg; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../../../audio', H+'/../../remember/sound']
from orch import SR, comp, shelf, limit, db, hall
def main(music, folder, out, up=0.):
    M, sr = sf.read(music, always_2d=True); n = len(M); V = np.zeros((n, 2)); key = np.zeros(n)
    for p in sorted(glob.glob(folder+'/*.wav')):
        x, r = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; x = soxr.resample(x, r, sr); x = sg.sosfilt(sg.butter(2, 78, 'high', fs=sr, output='sos'), x); e = np.sqrt(np.maximum(sg.fftconvolve(x*x, np.ones(int(.05*sr))/int(.05*sr), 'same'), 0)); x = x*(.10/np.percentile(e[e > .003], 85)); i = int(int(os.path.basename(p)[:4])/24*sr); k = min(len(x), n-i); V[i:i+k] += x[:k, None]; key[max(0, i-int(.10*sr)):min(n, i+k+int(.12*sr))] = 1.
    V = shelf(V, 220, -1.5, False); V = shelf(V, 3200, 3.0); V = comp(V, -20, 3.2, .004, .10, 5.); room = hall(rt=.55, bright=.5, pre=.012); W = np.stack([sg.fftconvolve(V[:, c], room[:, c])[:n] for c in (0, 1)], 1); V = V+W*db(-15); k = np.clip(sg.fftconvolve(key, np.hanning(int(.22*sr))/np.hanning(int(.22*sr)).sum(), 'same'), 0, 1)[:, None]
    lo = sg.sosfilt(sg.butter(1, [300, 4200], 'band', fs=sr, output='sos'), M, axis=0); Y = M-lo*k*(1-db(-6.5))-M*k*(1-db(-1.8)); Y = Y+V*db(3.5+up); Y = limit(Y.astype(np.float32), -1.5) if limit.__code__.co_argcount >= 2 else Y; sf.write(out, Y, sr, subtype='PCM_24')
    import pyloudnorm as p; m = p.Meter(sr); print('with voice %.1f LUFS, peak %.1f dB, voice alone %.1f' % (m.integrated_loudness(Y), 20*np.log10(np.abs(Y).max()), m.integrated_loudness(V[key > 0])))
if __name__ == '__main__': main(*sys.argv[1:4], *(float(q) for q in sys.argv[4:5]))
