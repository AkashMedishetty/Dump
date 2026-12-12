"""Score for "Five rooms, one crew" (Audios 7). 120 BPM throughout, one shift per room.
Boundaries match timing.ts (frame / 30). Run with any python that has numpy, e.g.
  /Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13 score.py <out.wav>
"""
import sys
import wave

import numpy as np

SR = 48000
BEAT = 0.5
DUR = 44.0
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(7)
INTRO, CONF, CORP, LIVE, SOC, ACT, CREW, LOGO, END = 0, 3, 9, 15, 21, 27, 33, 39, 44


def tt(n):
    return np.arange(n) / SR


def add(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= N or i < 0:
        return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(s)] += s * np.sqrt(0.5 * (1 + pan))


def env(n, a=0.005, d=0.2):
    t = tt(n)
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def kick(hard=1.0):
    n = int(0.45 * SR)
    t = tt(n)
    f = 46 + 120 * np.exp(-t / 0.03) * hard
    return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.17))


def noise(n, hp=True):
    x = rng.standard_normal(n)
    return np.diff(x, prepend=0) if hp else x


def hat(open_=False):
    n = int((0.3 if open_ else 0.06) * SR)
    return noise(n) * env(n, 0.001, 0.08 if open_ else 0.016) * 0.3


def clap():
    n = int(0.3 * SR)
    e = np.zeros(n)
    for o in (0, 0.012, 0.024):
        i = int(o * SR)
        e[i:] += np.exp(-tt(n - i) / 0.025)
    e += 0.7 * np.exp(-tt(n) / 0.11)
    return noise(n) * e * 0.22


def tone(m, d, kind="sine", a=0.005, dec=0.3):
    n = int(d * SR)
    t = tt(n)
    f = mtof(m)
    if kind == "saw":
        x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 14) if f * k < 15000)
    elif kind == "pluck":
        x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * k * 7) / k for k in range(1, 9))
    elif kind == "bell":
        x = np.sin(2 * np.pi * f * t + 1.7 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t / 0.7))
    else:
        x = np.sin(2 * np.pi * f * t)
    return x * env(n, a, dec)


def pad(ms, start, end, gain=0.07, attack=1.0, release=0.8):
    n = int((end - start) * SR)
    t = tt(n)
    x = np.zeros(n)
    for m in ms:
        for dt in (-0.0035, 0.0035):
            x += np.sin(2 * np.pi * mtof(m) * (1 + dt) * t + 0.4 * np.sin(2 * np.pi * 0.25 * t))
    e = np.minimum(1, t / attack) * np.clip((end - start - t) / release, 0, 1)
    add(x * e / len(ms), start, 0, gain)


def riser(start, end, gain=0.25):
    n = int((end - start) * SR)
    t = tt(n)
    p = t / (end - start)
    x = noise(n) * p ** 2.2
    sw = np.sin(2 * np.pi * np.cumsum(200 + 1800 * p ** 2) / SR) * p ** 2
    add(x * 0.6 + sw * 0.4, start, 0, gain)


def membrane(m, at, gain=0.35, pan=0.0, dec=0.14):
    n = int(0.4 * SR)
    t = tt(n)
    f = mtof(m) * (1 + 0.45 * np.exp(-t / 0.018))
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec), at, pan, gain)


def beats(a, b, step=BEAT, off=0.0):
    return np.arange(a + off, b - 1e-6, step)


# Intro: low drone swells into the first room, truss-line tick at 2.0 s.
pad([33, 40, 45], INTRO, CONF + 0.5, gain=0.12, attack=2.2, release=0.6)
riser(1.2, CONF, 0.18)
add(tone(93, 0.4, "bell", dec=0.5), 2.0, 0.2, 0.08)

# Conferences: calm and precise. Soft Am9 pad, a metronome tick on every beat, a bell per bar.
pad([57, 60, 64, 67, 71], CONF, CORP + 0.3, gain=0.07, attack=0.8)
for i, b in enumerate(beats(CONF, CORP)):
    add(tone(100, 0.05, "sine", 0.001, 0.012), b, 0.35 if i % 2 else -0.35, 0.10)
    if i % 4 == 0:
        add(tone(33, 1.6, "sine", 0.02, 0.6), b, 0, 0.30)
        add(tone([76, 81, 79, 76][(i // 4) % 4], 1.5, "bell", dec=0.9), b, 0.15, 0.07)

# Corporate: sharp. Kick on the beat, 8th hats, 16th pluck arpeggio.
pad([45, 52, 57, 60], CORP, LIVE, gain=0.05, attack=0.3)
arp = [57, 64, 69, 72, 69, 64, 60, 64]
for i, b in enumerate(beats(CORP, LIVE)):
    add(kick(0.9), b, 0, 0.55)
for i, b in enumerate(beats(CORP, LIVE, BEAT / 2)):
    add(hat(), b, 0.3, 0.8 if i % 2 else 0.45)
for i, b in enumerate(beats(CORP, LIVE, BEAT / 4)):
    add(tone(arp[i % 8] + 12, 0.18, "pluck", 0.002, 0.09), b, -0.4 if i % 2 else 0.4, 0.10)

# Live: loud. Crash, four on the floor, claps on 2 and 4, open hats, saw bass, riser.
add(noise(int(2.5 * SR)) * env(int(2.5 * SR), 0.001, 0.7), LIVE, 0, 0.16)
bass = [33, 33, 29, 29, 36, 36, 31, 31]
for i, b in enumerate(beats(LIVE, SOC)):
    add(kick(1.3), b, 0, 0.75)
    if i % 2:
        add(clap(), b, 0.1, 1.0)
    add(hat(True), b + BEAT / 2, -0.25, 0.7)
for i, b in enumerate(beats(LIVE, SOC, BEAT / 2)):
    add(tone(bass[(i // 4) % 8], 0.24, "saw", 0.003, 0.12), b, 0, 0.16)
pad([57, 60, 64, 69], LIVE, SOC, gain=0.06, attack=0.2)
riser(SOC - 1.5, SOC, 0.22)

# Social: warm, half-time. Tanpura-like drone, membrane drums (dha/dhin), bell melody.
for b in beats(SOC, ACT, BEAT):
    add(tone([45, 52, 57, 52][int((b - SOC) / BEAT) % 4], 1.6, "pluck", 0.01, 0.9), b, -0.2, 0.09)
pad([53, 57, 60, 64], SOC, ACT + 0.4, gain=0.07, attack=0.9)
for bar in beats(SOC, ACT, 4 * BEAT):
    add(kick(0.6), bar, 0, 0.45)
    add(kick(0.6), bar + 2.5 * BEAT, 0, 0.30)
    for k, (m, g) in enumerate([(50, 0.4), (74, 0.2), (74, 0.15), (50, 0.3), (62, 0.25), (74, 0.2), (50, 0.35), (77, 0.2)]):
        membrane(m, bar + k * BEAT / 2, g, 0.25 if m > 60 else -0.1, 0.08 if m > 60 else 0.16)
mel = [69, 72, 74, 76, 74, 72, 69, 67]
for i, b in enumerate(beats(SOC + BEAT, ACT, 2 * BEAT)):
    add(tone(mel[i % 8] + 12, 1.4, "bell", dec=0.8), b, 0.3, 0.06)

# Activations: playful. Syncopated pentatonic plucks, off-beat claps, a pitch "boing" per bar.
pent = [72, 74, 76, 79, 81, 79, 76, 74]
pattern = [1, 0, 1, 1, 0, 1, 0, 1]
for i, b in enumerate(beats(ACT, CREW)):
    add(kick(0.8), b, 0, 0.5)
    add(clap(), b + BEAT * 0.75, 0.2, 0.5)
for i, b in enumerate(beats(ACT, CREW, BEAT / 2)):
    if pattern[i % 8]:
        add(tone(pent[(i * 3) % 8], 0.22, "pluck", 0.002, 0.11), b, -0.5 if i % 3 else 0.5, 0.13)
for bar in beats(ACT, CREW, 4 * BEAT):
    n = int(0.35 * SR)
    t = tt(n)
    f = 300 * 2 ** (np.sin(np.pi * t / 0.35) * 1.2)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 0.2), bar + 3.5 * BEAT, 0.4, 0.08)
pad([60, 64, 67, 72], ACT, CREW, gain=0.05, attack=0.3)

# Crew: every room's element joins one groove, building to the logo.
for i, b in enumerate(beats(CREW, LOGO)):
    add(kick(1.0), b, 0, 0.6)
    if i % 2:
        add(clap(), b, 0, 0.6)
for i, b in enumerate(beats(CREW, LOGO, BEAT / 2)):
    add(hat(), b, 0.3, 0.6)
    add(tone(bass[(i // 4) % 8], 0.22, "saw", 0.003, 0.1), b, 0, 0.12)
    if i % 2 == 0:
        add(tone(arp[i % 8] + 12, 0.18, "pluck", 0.002, 0.09), b, -0.3, 0.07)
pad([57, 60, 64, 67], CREW, LOGO, gain=0.07, attack=2.0)
riser(LOGO - 2.0, LOGO, 0.28)

# Logo: resolve to A major, long tail, shimmer.
add(kick(1.4), LOGO, 0, 0.9)
add(noise(int(3 * SR)) * env(int(3 * SR), 0.001, 0.9), LOGO, 0, 0.12)
for m in (45, 52, 57, 61, 64, 69):
    add(tone(m, 5.0, "saw", 0.01, 1.6), LOGO, 0, 0.05)
for k, m in enumerate((81, 85, 88, 93)):
    add(tone(m, 3.0, "bell", dec=1.4), LOGO + 0.5 + k * BEAT / 2, 0.3 if k % 2 else -0.3, 0.05)

# Room: shared hall reverb (exponential noise tail, decorrelated L/R), then master.
ir_n = int(2.4 * SR)
irt = tt(ir_n)
mix = []
for ch in (L, R):
    ir = rng.standard_normal(ir_n) * np.exp(-irt / 0.75)
    ir /= np.sqrt(np.sum(ir ** 2))
    size = 1 << int(np.ceil(np.log2(N + ir_n)))
    wet = np.fft.irfft(np.fft.rfft(ch, size) * np.fft.rfft(ir, size), size)[:N]
    mix.append(ch + 0.22 * wet)
out = np.stack(mix, axis=1)
out = np.tanh(out * 1.1)
out *= 0.89 / np.max(np.abs(out))
fade = int(0.4 * SR)
out[-fade:] *= np.linspace(1, 0, fade)[:, None]
path = sys.argv[1] if len(sys.argv) > 1 else "score.wav"
with wave.open(path, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", path, round(DUR, 2), "s")
