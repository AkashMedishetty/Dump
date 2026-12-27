"""check.py <folder> <seed> [parts]: every part against the score: is it on time (lag of the attacks), in tune (notes heard, cents off), loud where it should be; clicks; a picture of all parts."""
import sys, os, numpy as np, soundfile as sf, librosa, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; sys.path.insert(0, '/home/user/Dump/purplehat/2027/film'); from ten.small.score import NOTES, HIT; from ten.small.edit import CUTS
D, seed = sys.argv[1:3]; PARTS = (sys.argv[3] if len(sys.argv) > 3 else 'pno,str,ost,brs,cho,mag,all,drm').split(','); PARTS = [p for p in PARTS if os.path.exists('%s/%s-%s.wav' % (D, p, seed))]; fig, ax = plt.subplots(len(PARTS), 1, figsize=(22, 2.6*len(PARTS)), sharex=True, squeeze=False); sr = 24000; hop = 240
for i, p in enumerate(PARTS):
    x, s0 = sf.read('%s/%s-%s.wav' % (D, p, seed), always_2d=True); wid = np.std(x[:, 0]-x[:, 1])/2/(np.std(x.mean(1))+1e-9); m = librosa.resample(x.mean(1).astype(np.float32), orig_sr=s0, target_sr=sr); fl = librosa.onset.onset_strength(y=m, sr=sr, hop_length=hop); fl = fl/np.percentile(fl, 99)
    on = np.zeros(len(fl)); L = sorted({f for q, _, f, d in NOTES if q == p} | ({f for f, g, b in HIT} if p == 'drm' else set())); [on.__setitem__(min(len(on)-1, int(f/24*sr/hop)), 1.) for f in L]; c = [np.sum(on[max(0, -k):len(on)-max(0, k)]*np.roll(fl, 0)[max(0, k):len(fl)+min(0, k)][:len(on[max(0, -k):len(on)-max(0, k)])]) for k in range(-20, 31)]; lag = (int(np.argmax(c))-20)*10
    C = np.abs(librosa.cqt(m, sr=sr, hop_length=hop*2, fmin=librosa.midi_to_hz(24), n_bins=80*5, bins_per_octave=60)); Dm = librosa.amplitude_to_db(C, ref=np.max); ok = []; cents = []
    for q, n, f, d in NOTES:
        if q == p and 26 <= n < 102:
            a = int((f/24+.08)*sr/hop/2); b = max(a+2, int((f+d*.8)/24*sr/hop/2)); k = (n-24)*5; fr = C[max(0, k-12):k+13, a:b].mean(1); 
            if len(fr) < 25 or fr.max() < 1e-6: ok.append(0); continue
            j = int(np.argmax(fr[7:18]))+7; ok.append(abs(j-12) <= 1 and fr[j] >= fr.max()*.35); cents.append((j-12)*20)
    e = 20*np.log10(np.sqrt(np.convolve(m*m, np.ones(sr//10)/(sr//10), 'same'))[::sr//10]+1e-6); y = x.mean(1); d2 = np.abs(np.diff(y, 2)); w = 4800; loc = np.sqrt(np.convolve(d2**2, np.ones(w)/w, 'same'))+1e-7; clicks = int(np.sum((d2/loc > 28) & (d2 > .02)))
    print('%s  attacks %+d ms | in tune %3.0f %% of %d, middle %+.0f cent | width %.2f | loudest %.0f, middle %.0f dB | clicks %d' % (p, lag, 100*np.mean(ok) if ok else 0, len(ok), np.median(cents) if cents else 0, wid, e.max(), np.median(e), clicks))
    A = ax[i][0]; A.imshow(Dm[::-1], aspect='auto', extent=[0, len(m)/sr*24, 24, 104], vmin=-50, vmax=0, cmap='magma'); [A.axvline(c[1], color='#4F8BFF', lw=.7) for c in CUTS]; A.set_ylabel(p); A2 = A.twinx(); A2.plot(np.arange(len(e))*2.4, e, color='w', lw=.8); A2.set_ylim(-90, 0)
plt.tight_layout(); plt.savefig('%s/look-%s.png' % (D, seed), dpi=60); print('%s/look-%s.png' % (D, seed))
