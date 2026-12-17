"""
Score for PheWeek-01 "2027. Standby... GO." — the call, then the press, then the year.

120 bpm, D major. Everything is synthesised here (numpy + scipy filters), no samples. Cues come from timeline.json,
the same file the picture reads, so every hit lands on its frame.
  standby  room tone, a sub pulse on the beat, two cue-light ticks, the roller under the first drum passes
  count    a sheet a beat: paper slide + ka-chunk, a rising mallet (A, B, C#)
  GO       the cue tone, kick, a D major stab and the flood's low "fwump"; the groove starts
  year     four stamps (D F# A D) with kick and a paper thud; vibraphone chords D | Bm7 | Gmaj7 | Asus4,
           marimba 8ths, plucked bass, shaker; the roller under each line; a small pop for the full stop
  poster   the drums spin up into register and latch; three pitched pops (with the brand's two soft rebounds)
           for the P, h and E dots; a Dmaj9 vibraphone chord and a bell under the tagline; tail
Peak-limited, then mastered to -14 LUFS integrated, true peak under -1 dBTP (ffmpeg loudnorm, two-pass, linear).

usage: python3 score.py [out.wav]
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS, BPM, FRAMES = TL["fps"], TL["bpm"], TL["frames"]
SH = {k: v[0] for k, v in TL["sheets"].items()}
CUE = TL["cues"]
SR = 48000
DUR = FRAMES / FPS
N = int(DUR * SR)
BEAT = 60 / BPM
rng = np.random.default_rng(101)
L = np.zeros(N)
R = np.zeros(N)


def sec(f):
    return f / FPS


def add(sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: N - i]
    L[i : i + len(sig)] += sig * gain * np.cos((pan + 1) * np.pi / 4)
    R[i : i + len(sig)] += sig * gain * np.sin((pan + 1) * np.pi / 4)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(d, a, dec):
    t = tt(d)
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / dec)


def noise(d):
    return rng.standard_normal(int(d * SR))


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="high", fs=SR, output="sos"), x)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ instruments
def mallet(t, m, g=0.3, pan=0.0, d=0.9):
    """marimba: fundamental + the bar's 3.93x and 9.2x modes (fast), a felt knock"""
    f = hz(m)
    x = tt(d)
    s = np.sin(2 * np.pi * f * x) * np.exp(-x / (0.42 * d))
    s += 0.28 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x / 0.06)
    s += 0.08 * np.sin(2 * np.pi * f * 9.2 * x) * np.exp(-x / 0.02)
    s *= np.minimum(1, x / 0.0015)
    knock = lp(noise(0.03), 1800) * np.exp(-tt(0.03) / 0.006) * 0.4
    s[: len(knock)] += knock
    add(s, t, g, pan)


def vibes(t, notes, d=2.4, g=0.1, pan=0.0, spread=0.012):
    for j, m in enumerate(notes):
        f = hz(m)
        x = tt(d)
        trem = 1 + 0.18 * np.sin(2 * np.pi * 5.2 * x + j)
        s = (np.sin(2 * np.pi * f * x) + 0.18 * np.sin(2 * np.pi * f * 4 * x) * np.exp(-x / 0.25)) * np.exp(-x / (d * 0.45)) * trem
        s *= np.minimum(1, x / 0.004)
        add(s, t + j * spread, g, pan + (j / max(1, len(notes) - 1) - 0.5) * 0.5)


def bell(t, m, g=0.12, d=3.0):
    f = hz(m)
    x = tt(d)
    s = np.zeros_like(x)
    for r, a, dc in [(1, 1, 1.4), (2.0, 0.5, 0.9), (2.76, 0.35, 0.6), (5.4, 0.18, 0.25), (8.9, 0.08, 0.12)]:
        s += a * np.sin(2 * np.pi * f * r * x) * np.exp(-x / dc)
    s *= np.minimum(1, x / 0.002)
    add(s, t, g, 0.1)


def cue_tone(t, g=0.2):
    """the stage manager's GO: a clean tone, a touch of second harmonic"""
    x = tt(0.55)
    e = np.minimum(1, x / 0.006) * np.where(x < 0.32, 1, np.exp(-(x - 0.32) / 0.07))
    s = (np.sin(2 * np.pi * hz(86) * x) + 0.12 * np.sin(2 * np.pi * hz(98) * x)) * e
    add(s, t, g, 0)


def tick(t, g=0.18, pan=0.25):
    x = tt(0.04)
    s = np.sin(2 * np.pi * 2600 * x) * np.exp(-x / 0.008) + hp(noise(0.04), 3000) * np.exp(-x / 0.002) * 0.5
    add(s, t, g, pan)


def kick(t, g=0.6):
    x = tt(0.4)
    f = 45 + 85 * np.exp(-x / 0.035)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.16)
    s[:200] += np.linspace(0.6, 0, 200) * rng.standard_normal(200) * 0.3
    add(s, t, g)


def sub(t, g=0.3):
    x = tt(0.45)
    add(np.sin(2 * np.pi * 47 * x) * np.minimum(1, x / 0.01) * np.exp(-x / 0.14), t, g)


def kachunk(t, g=0.5):
    """the sheet lands: a low thump, the paper slap, then the latch"""
    x = tt(0.18)
    thump = np.sin(2 * np.pi * (70 + 40 * np.exp(-x / 0.02)) * x) * np.exp(-x / 0.05)
    slap = bp(noise(0.18), 900, 4500) * np.exp(-x / 0.012)
    add(thump * 0.9 + slap * 0.5, t, g)
    y = tt(0.08)
    latch = bp(noise(0.08), 2500, 7000) * np.exp(-y / 0.006) + 0.3 * np.sin(2 * np.pi * 3400 * y) * np.exp(-y / 0.01)
    add(latch, t + 0.055, g * 0.35, 0.2)


def slide(t0, t1, g=0.12):
    """paper sliding over paper"""
    d = t1 - t0
    x = tt(d)
    e = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 1.5
    add(bp(noise(d), 1500, 6000) * e, t0, g, -0.2)


def roller(t, g=0.16, d=0.2, pan=0.0):
    x = tt(d)
    e = np.sin(np.pi * x / d) ** 2
    s = bp(noise(d), 400, 2400) * e * (1 + 0.5 * np.sin(2 * np.pi * 38 * x))
    add(s, t, g, pan)


def stamp(t, g=0.45):
    x = tt(0.22)
    s = np.sin(2 * np.pi * (95 + 60 * np.exp(-x / 0.015)) * x) * np.exp(-x / 0.045)
    s += bp(noise(0.22), 300, 1800) * np.exp(-x / 0.02) * 0.7
    add(s, t, g, 0)


def shaker(t, g=0.05, pan=0.3):
    x = tt(0.07)
    add(hp(noise(0.07), 5000) * np.minimum(1, x / 0.01) * np.exp(-x / 0.02), t, g, pan)


def bass(t, m, d=0.45, g=0.3):
    f = hz(m)
    x = tt(d)
    s = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * 2 * f * x) * np.exp(-x / 0.08)) * np.minimum(1, x / 0.005) * np.exp(-x / (d * 0.6))
    add(s, t, g)


def pad(t, notes, d, g=0.05):
    x = tt(d)
    e = np.minimum(1, x / 0.6) * np.minimum(1, (d - x) / 0.5).clip(0)
    s = np.zeros_like(x)
    for m in notes:
        for det in (-0.08, 0.08):
            f = hz(m + det)
            s += np.sin(2 * np.pi * f * x) + 0.2 * np.sin(2 * np.pi * 2 * f * x)
    add(lp(s, 1600) * e / len(notes), t, g)


def pop(t, m, g=0.25):
    x = tt(0.14)
    f = hz(m) * (1 + 0.5 * np.exp(-x / 0.008))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.045) * np.minimum(1, x / 0.001)
    add(s, t, g)


def fwump(t, g=0.35):
    x = tt(0.6)
    s = lp(noise(0.6), 260) * np.sin(np.pi * np.clip(x / 0.6, 0, 1)) ** 0.6 * 3
    s += np.sin(2 * np.pi * 38 * x) * np.exp(-x / 0.25)
    add(s, t, g)


def spinup(t0, t1, g=0.12):
    d = t1 - t0
    x = tt(d)
    f = 120 + 900 * (x / d) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(noise(d), 600, 3000) * 0.6
    s *= (x / d) ** 1.5 * (1 + 0.6 * np.sin(2 * np.pi * np.cumsum(f / 8) / SR))
    add(s, t0, g)


# ------------------------------------------------------------------ the call (standby)
room = lp(noise(DUR), 500) * 0.02
add(room, 0, 1.0)
for b in range(5):
    sub(b * BEAT, 0.12)
for f in CUE["blink"]:
    tick(sec(f), 0.22)
roller(sec(2), 0.14, 0.18, -0.2)
roller(sec(6), 0.14, 0.18, 0.2)

# ------------------------------------------------------------------ the count + GO
order = ["three", "two", "one", "go", "year", "poster"]
for k in order:
    tl = sec(SH[k])
    slide(tl - sec(TL["feed"]), tl, 0.1)
    kachunk(tl, 0.42 if k != "go" else 0.5)
for k, m in zip(["three", "two", "one"], [69, 71, 73]):
    mallet(sec(SH[k]), m, 0.32)
    sub(sec(SH[k]), 0.2)
go = sec(SH["go"])
cue_tone(go, 0.22)
kick(go, 0.7)
fwump(go, 0.4)
vibes(go, [50, 57, 62, 66, 69], 1.8, 0.1, spread=0.006)

# ------------------------------------------------------------------ the year: groove + stamps
CH = {  # bar start (s) -> chord tones, bass root
    4.0: ([62, 66, 69, 74], 38),
    6.0: ([59, 62, 66, 69], 35),
    8.0: ([55, 59, 62, 66], 31),
    10.0: ([57, 62, 64, 69], 33),
}
for t0, (notes, root) in CH.items():
    pad(t0, [n - 12 for n in notes[:3]], 2.1, 0.045)
    if t0 >= 6.0:
        vibes(t0, notes, 2.2, 0.07)
    for b in (0, 2):
        bass(t0 + b * BEAT, root, 0.5, 0.32)
    if t0 >= 6.0:
        arp = [notes[0], notes[1], notes[2], notes[3], notes[2] + 12, notes[3], notes[1] + 12, notes[2]]
        for i, m in enumerate(arp):
            mallet(t0 + i * BEAT / 2 + (0.01 if i % 2 else 0), m + 12, 0.1, 0.35 * (1 if i % 2 else -1), 0.5)
# kick on 1 and 3, shaker on the eighths, from GO to the poster feed
t = go + 2 * BEAT
while t < sec(SH["poster"]) - 0.01:
    kick(t, 0.5)
    t += 2 * BEAT
t = go + 2 * BEAT
while t < sec(SH["poster"]) - 0.01:
    shaker(t, 0.05 if (round(t / (BEAT / 2)) % 2) else 0.035)
    t += BEAT / 2
for f, m in zip(CUE["contacts"], [74, 78, 81, 86]):
    mallet(sec(f), m, 0.34, 0, 1.2)
    stamp(sec(f), 0.42)
for f in CUE["lines"]:
    roller(sec(f), 0.16, 0.2, 0.1)
pop(sec(CUE["stopLand"]), 90, 0.16)

# ------------------------------------------------------------------ the poster: register, dots, signature
p0 = sec(SH["poster"])
spinup(p0 + 0.05, sec(CUE["register"]), 0.13)
kachunk(sec(CUE["register"]), 0.18)
roller(sec(CUE["strokes0"]), 0.08, 0.7, 0)
for f, m in zip(CUE["dots"], [74, 78, 81]):
    tl = sec(f)
    pop(tl, m, 0.3)
    for dt, gg in [(0.283, 0.09), (0.385, 0.035)]:  # the brand's two soft rebounds
        pop(tl + dt, m, gg)
tag = sec(CUE["tag"])
vibes(tag, [50, 57, 64, 66, 69, 76], 3.6, 0.09, spread=0.03)
pad(tag, [50, 57, 64, 66], 3.8, 0.05)
bass(tag, 38, 2.5, 0.3)
bell(tag + 0.02, 86, 0.1, 3.2)
bell(sec(CUE["url"]), 93, 0.04, 2.0)

# ------------------------------------------------------------------ master
mix = np.stack([L, R], 1)
fo = int(0.6 * SR)
mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
mix /= np.max(np.abs(mix)) * 1.05
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "score.wav")
with tempfile.TemporaryDirectory() as td:
    raw = os.path.join(td, "raw.wav")
    import wave

    with wave.open(raw, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype("<i2").tobytes())
    # a gentle peak limiter first (the stamps and the GO stab are transient), then two-pass loudnorm
    lim = os.path.join(td, "lim.wav")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af", "volume=6dB,alimiter=limit=0.5:attack=3:release=60:level=false", lim], check=True)
    raw = lim
    a = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(a[a.rindex("{") : a.rindex("}") + 1])
    af = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    )
    ln = os.path.join(td, "ln.wav")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), ln], check=True)
    # loudnorm's linear mode lands ~0.5 LU hot by the EBU R128 meter: trim to exactly -14 LUFS integrated
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", ln, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    integ = float(e[e.rindex("I:") :].split()[1])
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", ln, "-af", f"volume={-14 - integ:.2f}dB", "-c:a", "pcm_s16le", out], check=True)
print("wrote", out)
