"""Code-generated score for a PhE reel (same idea as brand/motion-hero/mix.py: every visual cue is hit on its frame),
synthesised in pure numpy so it runs anywhere (no sample library needed).

    python3 score.py events.json out.wav

events.json = {"dur": s, "ev": [{t, type, ...}], "spec": {..., "music": {...}}} (written by render.mjs from the page).
Music bed: spec.music = {bpm, start, prog: [chord per bar], layers: [{kind, from, to, ...}], loop: bool, room: 0..1}.
Loudness is mastered afterwards by render.mjs (ffmpeg two-pass loudnorm, -14 LUFS, TP -1.2 dB).
"""
import sys, json, wave, re
import numpy as np

SR = 48000
R = np.random.default_rng(11)

# ------------------------------------------------------------------ pitch
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(p):
    if isinstance(p, (int, float)): return float(p)
    m = re.match(r'([A-G])([#b]?)(-?\d)', p); n = NOTE[m.group(1)] + {'#': 1, 'b': -1, '': 0}[m.group(2)]
    return 12 * (int(m.group(3)) + 1) + n
hz = lambda p: 440.0 * 2 ** ((midi(p) - 69) / 12)
QUAL = {'': [0, 4, 7], 'm': [0, 3, 7], '7': [0, 4, 7, 10], 'maj7': [0, 4, 7, 11], 'm7': [0, 3, 7, 10], 'sus2': [0, 2, 7],
        'sus4': [0, 5, 7], 'add9': [0, 4, 7, 14], 'm9': [0, 3, 7, 10, 14], 'maj9': [0, 4, 7, 11, 14], '6': [0, 4, 7, 9], '5': [0, 7]}
def chord(name, octave=4):
    m = re.match(r'([A-G][#b]?)(.*)', name); root = midi(m.group(1) + str(octave))
    return [root + i for i in QUAL[m.group(2)]]

# ------------------------------------------------------------------ dsp helpers
t_ = lambda d: np.arange(int(max(d, 1e-3) * SR)) / SR
def env(n, a=0.003, d=None, tau=0.3):
    tt = np.arange(n) / SR; e = np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / tau)
    return e
def fft_filter(x, lo=0, hi=None, soft=0.15):
    """static band filter via FFT with soft edges (lo/hi in Hz)"""
    n = len(x); X = np.fft.rfft(x, n); f = np.fft.rfftfreq(n, 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, n).astype(np.float32)
def sweep(x, lo0, lo1, hi0, hi1, frame=1024, hop=256):
    """time-varying band-pass by STFT overlap-add (lo/hi move geometrically from 0 to 1 over the clip)"""
    n = len(x); win = np.hanning(frame).astype(np.float32); out = np.zeros(n + frame, np.float32); norm = np.zeros(n + frame, np.float32)
    f = np.fft.rfftfreq(frame, 1 / SR); xp = np.pad(x, (0, frame))
    for s in range(0, n, hop):
        u = s / max(1, n - 1); lo = lo0 * (lo1 / lo0) ** u; hi = hi0 * (hi1 / hi0) ** u
        m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
        out[s:s + frame] += np.fft.irfft(np.fft.rfft(xp[s:s + frame] * win) * m, frame) * win; norm[s:s + frame] += win * win
    return (out[:n] / np.maximum(norm[:n], 1e-3)).astype(np.float32)
noise = lambda d: R.standard_normal(int(d * SR)).astype(np.float32)

# ------------------------------------------------------------------ instruments (mono, peak ~1)
def modal(f, d, parts, vel=0.7, click=0.0, bright=1.0):
    tt = t_(d); x = np.zeros_like(tt)
    for r, a, tau in parts:
        if f * r > 16000: continue
        x += a * (bright if r > 1.5 else 1) * np.sin(2 * np.pi * f * r * tt + R.uniform(0, 0.3)) * np.exp(-tt / tau)
    x *= np.minimum(1, tt / 0.0015)
    if click: x[:int(0.004 * SR)] += click * fft_filter(noise(0.004), 1500, 7000) * np.linspace(1, 0, int(0.004 * SR))
    return (x * vel).astype(np.float32)
def marimba(f, d=0.8, vel=0.7): return modal(f, d, [(1, 1, 0.38 * (440 / f) ** 0.35), (3.93, 0.32, 0.09), (9.24, 0.08, 0.03)], vel, 0.25)
def xylo(f, d=0.5, vel=0.7): return modal(f, d, [(1, 1, 0.18), (3.0, 0.4, 0.06), (6.1, 0.12, 0.02)], vel, 0.35)
def vibes(f, d=2.5, vel=0.6, trem=True):
    x = modal(f, d, [(1, 1, 1.6), (4.0, 0.22, 0.35), (10.0, 0.05, 0.08)], vel)
    if trem: x *= 1 - 0.18 * (0.5 + 0.5 * np.sin(2 * np.pi * 5.2 * t_(d)[:len(x)]))
    return x
def glock(f, d=1.4, vel=0.5): return modal(f, d, [(1, 1, 0.9), (2.76, 0.42, 0.35), (5.4, 0.2, 0.15), (8.93, 0.1, 0.07)], vel, 0.1)
def bell(f, d=3.0, vel=0.5): return modal(f, d, [(0.5, 0.35, 2.2), (1, 1, 1.8), (1.19, 0.5, 1.2), (1.56, 0.4, 0.9), (2.0, 0.35, 0.7), (2.51, 0.2, 0.4), (3.0, 0.15, 0.3)], vel)
def chime(f, d=2.0, vel=0.4): return modal(f, d, [(1, 1, 1.3), (2.0, 0.25, 0.6), (3.01, 0.12, 0.3)], vel)
def piano(f, d=2.5, vel=0.6):
    tt = t_(d); x = np.zeros_like(tt); B = 0.0004
    for k in range(1, 10):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 12000: break
        x += (0.8 / k ** 1.3) * np.sin(2 * np.pi * fk * tt) * np.exp(-tt / (1.6 / k ** 0.6))
    x *= np.minimum(1, tt / 0.004)
    x = fft_filter(x, 0, 2500 + 2500 * vel)  # felt
    return (x * vel).astype(np.float32)
def pluck(f, d=1.2, vel=0.6, damp=0.996):
    """Karplus-Strong, vectorised per period"""
    n = int(d * SR); P = max(2, int(SR / f)); y = np.zeros(n + P, np.float32); y[:P] = R.uniform(-1, 1, P) * vel
    y[:P] = fft_filter(y[:P], 0, 5000) if P > 64 else y[:P]
    for s in range(P, n + P, P):
        e = min(s + P, n + P); prev = y[s - P:e - P]; prev2 = np.concatenate(([y[s - P - 1] if s - P - 1 >= 0 else 0], prev[:-1]))
        y[s:e] = damp * 0.5 * (prev + prev2)
    return y[P:P + n]
def glass(f, d=1.2, vel=0.5):
    """FM bell-pluck: clean, glassy (Lab triggers)"""
    tt = t_(d); I = 2.2 * np.exp(-tt / 0.12)
    x = np.sin(2 * np.pi * f * tt + I * np.sin(2 * np.pi * f * 3.5 * tt)) * np.exp(-tt / 0.5) * np.minimum(1, tt / 0.002)
    return (x * vel).astype(np.float32)
def saw_pad(freqs, d, vel=0.25, a=0.6, r=1.2, bright=2500):
    tt = t_(d); x = np.zeros_like(tt)
    for f in freqs:
        for det in (-0.07, 0, 0.07):
            ff = f * 2 ** (det / 12); kmax = int(min(bright, 9000) / ff)
            for k in range(1, max(2, kmax)):
                x += np.sin(2 * np.pi * ff * k * tt + k * det * 9) / k * (1 / (1 + (ff * k / bright) ** 2))
    e = np.minimum(1, tt / a) * np.minimum(1, np.maximum(0, (d - tt) / r))
    x = x * e; x /= max(1e-6, np.abs(x).max())
    return (x * vel).astype(np.float32)
def sub(f, d, vel=0.5):
    tt = t_(d); return (np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.01) * np.exp(-tt / (d * 0.6)) * vel).astype(np.float32)

# ------------------------------------------------------------------ percussion / foley
def kick(vel=0.8, f0=110, f1=42, tau=0.32):
    tt = t_(0.6); fr = f1 + (f0 - f1) * np.exp(-tt / 0.04); ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) * np.exp(-tt / tau); x[:200] += np.linspace(0.6, 0, 200) * R.uniform(-1, 1, 200)
    return (x * vel).astype(np.float32)
def thump(vel=0.6, f=80): return kick(vel, f * 1.6, f * 0.7, 0.18)
def tick(vel=0.4, f=2600):
    tt = t_(0.03); x = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.004) + 0.5 * fft_filter(noise(0.03), 3000, 9000) * np.exp(-tt / 0.003)
    return (x * vel).astype(np.float32)
def click(vel=0.4): return tick(vel, 1700)
def hat(vel=0.25, d=0.05): x = fft_filter(noise(d), 7000, 16000); return (x * np.exp(-t_(d) / (d / 4)) * vel / max(1e-6, np.abs(x).max())).astype(np.float32)
def shaker(vel=0.2):
    d = 0.11; tt = t_(d); x = fft_filter(noise(d), 5000, 12000); e = np.sin(np.pi * tt / d) ** 3
    return (x * e * vel / max(1e-6, np.abs(x).max())).astype(np.float32)
def clap(vel=0.4):
    x = np.zeros(int(0.25 * SR), np.float32)
    for k, o in enumerate((0, 0.009, 0.019)):
        b = fft_filter(noise(0.2), 900, 3500) * np.exp(-t_(0.2) / (0.012 if k < 2 else 0.06)); s = int(o * SR); x[s:s + len(b)] += b[:len(x) - s]
    return (x / max(1e-6, np.abs(x).max()) * vel).astype(np.float32)
def snap(vel=0.4): x = fft_filter(noise(0.08), 1800, 6000) * np.exp(-t_(0.08) / 0.01); return (x / np.abs(x).max() * vel).astype(np.float32)
def cue_tone(vel=0.25, f=1046.5, d=0.22):
    tt = t_(d); x = (np.sin(2 * np.pi * f * tt) + 0.15 * np.sin(4 * np.pi * f * tt)) * np.minimum(1, tt / 0.008) * np.minimum(1, (d - tt) / 0.04)
    return (x * vel).astype(np.float32)
def whoosh(d=0.6, vel=0.4, up=True):
    x = noise(d); x = sweep(x, 300, 2500, 1500, 9000) if up else sweep(x, 2500, 300, 9000, 1500)
    tt = t_(d)[:len(x)]; e = np.sin(np.pi * np.minimum(1, tt / d)) ** 2
    return (x * e / max(1e-6, np.abs(x).max()) * vel).astype(np.float32)
def riser(d=1.0, vel=0.3):
    x = sweep(noise(d), 200, 3000, 1200, 12000); tt = t_(d)[:len(x)]; e = (tt / d) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(220, 880, len(tt))) / SR) * 0.15
    return ((x / max(1e-6, np.abs(x).max()) + tone) * e * vel).astype(np.float32)
def printer(d=1.0, vel=0.3):
    tt = t_(d); x = fft_filter(noise(d), 600, 4000) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 38 * tt)))
    x += 0.4 * np.sin(2 * np.pi * 180 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * tt))
    e = np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.05)
    return (x / max(1e-6, np.abs(x).max()) * e * vel).astype(np.float32)
def pop(vel=0.35):
    tt = t_(0.08); fr = np.geomspace(900, 260, len(tt)); x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / 0.02)
    return (x * vel).astype(np.float32)
def string_twang(f=180, vel=0.3): return pluck(f, 0.9, vel, 0.993)

INST = {'marimba': marimba, 'xylophone': xylo, 'vibes': vibes, 'glock': glock, 'bell': bell, 'chime': chime, 'piano': piano,
        'pluck': pluck, 'glass': glass}

# ------------------------------------------------------------------ mixer
class Bus:
    def __init__(s, n): s.x = np.zeros((n, 2), np.float32); s.n = n
    def add(s, sig, t, gain=1.0, pan=0.0):
        if sig is None or len(sig) == 0: return
        i = int(round(t * SR))
        if i < 0: sig = sig[-i:]; i = 0
        if i >= s.n: return
        sig = sig[:s.n - i] * gain; pl, pr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        s.x[i:i + len(sig), 0] += sig * pl * 1.414; s.x[i:i + len(sig), 1] += sig * pr * 1.414

def reverb(x, size=0.5, mix=0.2):
    d = 0.6 + 2.6 * size; n = int(d * SR); tt = np.arange(n) / SR
    out = np.zeros_like(x)
    for ch in range(2):
        ir = R.standard_normal(n).astype(np.float32) * np.exp(-tt / (d / 6.5)).astype(np.float32)
        ir = sweep(ir, 120, 200, 12000, 2200, 2048, 512); ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()) + 1e-9
        L = len(x[:, ch]) + n; NF = 1 << (L - 1).bit_length()
        out[:, ch] = np.fft.irfft(np.fft.rfft(x[:, ch], NF) * np.fft.rfft(ir, NF), NF)[:len(x)]
    return x + out * mix * 1.6

# ------------------------------------------------------------------ main
def main(evp, outp):
    D = json.load(open(evp)); dur = D['dur']; ev = D['ev']; spec = D['spec']; mu = spec.get('music', {})
    tail = 3.0; n = int((dur + tail) * SR)
    music, sfx = Bus(n), Bus(n)
    bpm = mu.get('bpm', 120); beat = 60 / bpm; t0 = mu.get('start', 0.0); prog = mu.get('prog', ['D', 'Bm', 'G', 'A']); bars = mu.get('bar', 4)
    key = mu.get('key', 'D')
    chord_at = lambda t: prog[int(max(0, t - t0) // (beat * bars)) % len(prog)]

    # ---- bed layers
    for Ly in mu.get('layers', []):
        k = Ly['kind']; a = Ly.get('from', 0); b = Ly.get('to', dur); g = Ly.get('gain', 1.0); v = Ly.get('vel', 0.5)
        def steps(step, off=0.0):
            s = t0 + off
            while s < a - 1e-6: s += step
            while s < b - 1e-6: yield s; s += step
        if k == 'arp':
            inst = INST[Ly.get('inst', 'marimba')]; st = Ly.get('step', 0.5) * beat; pat = Ly.get('pattern', [0, 1, 2, 1, 2, 3, 2, 1]); o = Ly.get('oct', 4)
            for j, s in enumerate(steps(st)):
                notes = chord(chord_at(s), o); m = notes[pat[j % len(pat)] % len(notes)] + 12 * (pat[j % len(pat)] // len(notes))
                music.add(inst(hz(m), st * 3, v * (1 if j % 2 == 0 else 0.78)), s, g, 0.35 * (1 if j % 2 else -1))
        elif k == 'pad':
            bl = beat * bars; s = t0 + (max(0, a - t0) // bl) * bl
            while s < b - 1e-6:
                cs = max(s, a); ce = min(s + bl, b); fr = [hz(m) for m in chord(chord_at(s + 1e-3), Ly.get('oct', 3))]
                music.add(saw_pad(fr, ce - cs + 1.0, v, a=Ly.get('attack', 0.5), r=1.0, bright=Ly.get('bright', 1800)), cs, g, 0)
                s += bl
        elif k == 'bass':
            for s in steps(beat * Ly.get('every', 2)):
                r = chord(chord_at(s), Ly.get('oct', 2))[0]; music.add(sub(hz(r), beat * 1.8, v), s, g, 0); music.add(pluck(hz(r), beat * 1.5, v * 0.6, 0.995), s, g * 0.3, 0)
        elif k == 'kick':
            for s in steps(beat * bars):
                for q in Ly.get('beats', [0, 2]): music.add(kick(v), s + q * beat, g, 0)
        elif k == 'clap':
            for s in steps(beat * bars):
                for q in Ly.get('beats', [1, 3]): music.add(clap(v), s + q * beat, g, 0.1)
        elif k == 'hats':
            for j, s in enumerate(steps(beat * Ly.get('step', 0.5), beat * Ly.get('off', 0))): music.add(hat(v * (1 if j % 2 else 0.6)), s, g, 0.3)
        elif k == 'shaker':
            for j, s in enumerate(steps(beat * Ly.get('step', 0.25))): music.add(shaker(v * (1 if j % 2 else 0.55)), s, g, -0.25)
        elif k == 'pulse':
            for s in steps(beat * Ly.get('step', 1)): music.add(sub(hz(chord(chord_at(s), 1)[0]), beat * 0.9, v), s, g, 0)
        elif k == 'tick':
            for j, s in enumerate(steps(Ly.get('every', 1.0) * (beat if Ly.get('beats') else 1.0), Ly.get('off', 0))): music.add(tick(v * (1 if j % 2 == 0 else 0.7), 3000 if j % 2 == 0 else 2400), s, g, 0.2)
        elif k == 'drone':
            fr = [hz(m) for m in chord(Ly.get('chord', key + '5'), Ly.get('oct', 2))]; music.add(saw_pad(fr, b - a + 1, v, a=1.5, r=1.5, bright=Ly.get('bright', 900)), a, g, 0)

    # ---- cues from the picture
    LAND = ['D5', 'F#5', 'A5']
    for e in ev:
        t = e['t']; ty = e['type']; v = e.get('v', 1.0); i = e.get('i', 0); pan = e.get('pan', 0.0)
        p = e.get('pitch')
        if ty == 'land':
            sfx.add(thump(0.45 * v), t, 1, 0); sfx.add(vibes(hz(p or LAND[i % 3]), 1.6, 0.6 * v), t, 0.8, (i - 1) * 0.35)
        elif ty == 'bounce': sfx.add(marimba(hz(p or 'A5'), 0.7, 0.65 * v), t, 1, pan); sfx.add(thump(0.15 * v, 140), t, 1, pan)
        elif ty == 'note': sfx.add(INST[e.get('inst', 'marimba')](hz(p), e.get('dur', 1.0), 0.6 * v), t, e.get('gain', 1), pan)
        elif ty == 'draw':
            d = e.get('dur', 0.75); [sfx.add(pluck(hz(m), 1.4, 0.35, 0.997), t + k * d / 5, 0.7, (k - 2) * 0.25) for k, m in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5'])]
        elif ty == 'word':
            for k, m in enumerate(['D4', 'A4', 'C#5', 'F#5']): sfx.add(vibes(hz(m), 3.0, 0.5), t + k * 0.025, 0.7, -0.4 + 0.27 * k)
            sfx.add(sub(hz('D2'), 2.0, 0.5), t, 1, 0)
        elif ty == 'tag': sfx.add(chime(hz('F#6'), 2.0, 0.3), t, 1, 0.3)
        elif ty == 'wipe': sfx.add(whoosh(e.get('dur', 0.6) + 0.2, 0.35 * v), t - 0.15, 1, 0)
        elif ty == 'whoosh': sfx.add(whoosh(e.get('dur', 0.6), 0.35 * v, e.get('up', True)), t, 1, pan)
        elif ty == 'riser': sfx.add(riser(e.get('dur', 1.0), 0.3 * v), t, 1, 0)
        elif ty == 'stamp':
            sfx.add(kick(0.7 * v, 130, 45, 0.25), t, 1, 0); sfx.add(marimba(hz(p or 'D4'), 1.0, 0.7 * v), t, 1, pan); sfx.add(click(0.3 * v), t, 1, pan)
        elif ty == 'hit':
            sfx.add(kick(0.8 * v), t, 1, 0)
            for k, m in enumerate(chord(e.get('chord', 'Dadd9'), 4)): sfx.add(vibes(hz(m), 2.5, 0.45 * v), t + k * 0.012, 0.8, -0.5 + k * 0.3)
        elif ty == 'go':
            sfx.add(kick(0.9 * v, 140, 40, 0.4), t, 1, 0); sfx.add(cue_tone(0.3 * v, 1318.5), t, 1, 0)
            for k, m in enumerate(chord(e.get('chord', 'Dmaj9'), 4)): sfx.add(vibes(hz(m), 3.5, 0.5 * v), t + k * 0.015, 0.8, -0.5 + k * 0.25)
            sfx.add(glock(hz('A6'), 1.5, 0.35 * v), t + 0.03, 1, 0.3)
        elif ty == 'cue': sfx.add(cue_tone(0.28 * v, hz(p) if p else 1046.5, e.get('dur', 0.2)), t, 1, pan)
        elif ty == 'tick': sfx.add(tick(0.35 * v, e.get('f', 2600)), t, 1, pan)
        elif ty == 'click': sfx.add(click(0.35 * v), t, 1, pan)
        elif ty == 'pop': sfx.add(pop(0.35 * v), t, 1, pan)
        elif ty == 'snap': sfx.add(snap(0.4 * v), t, 1, pan)
        elif ty == 'pluck': sfx.add(glass(hz(p or 'A5'), 1.2, 0.45 * v), t, 1, pan)
        elif ty == 'ripple':
            for k in range(3): sfx.add(glass(hz(p or 'A5'), 1.0, 0.3 * v * 0.55 ** k), t + k * beat * 0.75, 1, pan * (1 - k * 0.3) + (0.4 if k % 2 else -0.4) * (k > 0))
        elif ty == 'chord':
            inst = INST[e.get('inst', 'vibes')]
            for k, m in enumerate(chord(e.get('name', 'D'), e.get('oct', 4))): sfx.add(inst(hz(m), e.get('dur', 2.5), 0.45 * v), t + k * e.get('strum', 0.012), 0.8, -0.4 + k * 0.25)
        elif ty == 'print': sfx.add(printer(e.get('dur', 0.8), 0.28 * v), t, 1, pan)
        elif ty == 'lanyard': sfx.add(tick(0.25 * v, 1400), t, 1, pan); sfx.add(tick(0.18 * v, 1900), t + 0.05, 1, pan)
        elif ty == 'string': sfx.add(string_twang(e.get('f', 196), 0.35 * v), t, 1, pan)
        elif ty == 'wind': sfx.add(whoosh(e.get('dur', 2.0), 0.18 * v), t, 1, pan)
        elif ty == 'bell': sfx.add(bell(hz(p or 'D6'), 3.0, 0.35 * v), t, 1, pan)
        elif ty == 'sub': sfx.add(sub(hz(p or 'D1'), e.get('dur', 1.0), 0.6 * v), t, 1, 0)
        elif ty == 'duck': pass

    # duck the music under 'duck' cues (e.g. the freeze before GO)
    m = music.x
    for e in ev:
        if e['type'] == 'duck':
            a, d = int(e['t'] * SR), int(e.get('dur', 0.5) * SR); g = e.get('to', 0.0)
            ramp = int(0.03 * SR); m[a:a + d] *= g
            m[max(0, a - ramp):a] *= np.linspace(1, g, min(ramp, a))[:, None]
            m[a + d:a + d + ramp] *= np.linspace(g, 1, len(m[a + d:a + d + ramp]))[:, None]
    mix = reverb(m * mu.get('music_gain', 0.8) + sfx.x, mu.get('room', 0.45), mu.get('wet', 0.18))
    # room tone so nothing is ever digital zero (except where asked)
    rt = fft_filter(np.cumsum(R.standard_normal(n)).astype(np.float32), 20, 300); rt = rt / (np.abs(rt).max() + 1e-9) * 0.003
    mix[:, 0] += rt; mix[:, 1] += np.roll(rt, 900)
    N = int(round(dur * SR))
    if mu.get('loop') or spec.get('loop'):
        tl = mix[N:]; mix = mix[:N].copy(); mix[:len(tl)] += tl   # wrap the tail into the head: seamless loop
    else:
        mix = mix[:N]; f = int(mu.get('fade', 0.6) * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    pk = np.abs(mix).max(); mix = mix / (pk + 1e-9) * 0.9
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)
    pcm = (np.clip(mix, -1, 1) * 8388607).astype(np.int32)
    b = pcm.astype('<i4').tobytes(); b = b''.join([b[k:k + 3] for k in range(0, len(b), 4)]) if False else np.frombuffer(b, np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(outp, 'wb') as w: w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(b)
    print(f'score {outp}: {dur:.2f} s, {len(ev)} cues, {len(mu.get("layers", []))} layers')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
