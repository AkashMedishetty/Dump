"""
Score for PheMedium-riso: the press is the drum kit.

120 bpm (a sheet a beat). Everything is synthesised here with numpy, no samples:
  - the press: a feed "ka-chunk" (low thump + paper slap + latch click) on 1 and 3, paper flicks on the eighths,
    a roller "shhk" for every drum pass that prints type;
  - a warm FM electric piano on a syncopated figure, a plucked (Karplus-Strong) bass, chords D Bm G A | D/F# G Em A | D;
  - foley on the picture's cues (scene.ts): the badge's lanyard catch, the full-stop pop, a marimba note per badge
    in the cascade, curtain swish, the follow-spot's clunk, row stamps, the drums spinning up into register,
    three pitched pops for the PhE dots, and a soft chime under the tagline.
Mastered to -14 LUFS integrated, true peak under -1 dBTP (ffmpeg loudnorm, two-pass, linear).

usage: python3 score.py out.wav
"""
import json, os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS, BPM, FRAMES = TL["fps"], TL["bpm"], TL["frames"]
S = {k: v[0] for k, v in TL["shots"].items()}
SR = 48000
DUR = FRAMES / FPS + 0.0
N = int(DUR * SR)
BEAT = 60 / BPM
rng = np.random.default_rng(2027)

L = np.zeros(N)
R = np.zeros(N)


def sec(frame):
    return frame / FPS


def add(sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]
        i = 0
    sig = sig[: N - i]
    gl = gain * np.cos((pan + 1) * np.pi / 4)
    gr = gain * np.sin((pan + 1) * np.pi / 4)
    L[i : i + len(sig)] += sig * gl
    R[i : i + len(sig)] += sig * gr


def env(n, a, d, shape=1.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))
    return e ** shape


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def noise(dur):
    return rng.standard_normal(int(dur * SR))


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    acc = 0.0
    # vectorised via lfilter-like recursion is not in numpy; chunked python loop is fine for short sounds
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo * 0.7) / (lo * 0.3 + 1e-9), 0, 1) * np.clip((hi * 1.4 - f) / (hi * 0.4), 0, 1)
    return np.fft.irfft(X * m, len(x))


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


# ------------------------------------------------------------------ instruments
def kachunk(t, g=1.0, heavy=False):
    """the feed: drum thump, paper slap, latch click"""
    d = 0.32
    x = tt(d)
    f = 62 * np.exp(-x / 0.08) + 44
    ph = 2 * np.pi * np.cumsum(f) / SR
    thump = np.sin(ph) * env(len(x), 0.002, 0.09 if not heavy else 0.13)
    slap = bandpass(noise(d), 900, 4200) * env(len(x), 0.001, 0.028)
    click = np.sin(2 * np.pi * 3100 * x) * env(len(x), 0.0005, 0.006)
    s = 0.95 * thump + 0.5 * slap + 0.22 * click
    add(s, t, g)
    # the latch: a second, smaller click 70 ms later (the "-chunk")
    s2 = bandpass(noise(0.08), 1500, 6000) * env(int(0.08 * SR), 0.001, 0.012)
    add(s2, t + 0.07, g * 0.28, pan=0.15)


def flick(t, g=0.12, pan=0.0):
    s = bandpass(noise(0.05), 5000, 12000) * env(int(0.05 * SR), 0.0005, 0.008)
    add(s, t, g, pan)


def roller(t, g=0.32, dur=0.2):
    """a drum pass: shhk, brightening as the roller crosses"""
    n = noise(dur)
    x = tt(dur)
    lo = bandpass(n, 300, 1400)
    hi = bandpass(n, 1800, 7000)
    u = x / dur
    s = (lo * (1 - u) + hi * u) * np.sin(np.pi * u) ** 0.7
    add(s, t, g, pan=0.1)


def epiano(t, note, dur=1.0, g=0.16, pan=0.0):
    x = tt(dur + 0.6)
    f = midi(note)
    idx = 1.6 * np.exp(-x / 0.25)
    mod = np.sin(2 * np.pi * f * x) * idx
    car = np.sin(2 * np.pi * f * x + mod)
    bell = np.sin(2 * np.pi * f * 4 * x) * 0.08 * np.exp(-x / 0.08)
    e = env(len(x), 0.004, 0.9) * np.clip((dur + 0.6 - x) / 0.6, 0, 1)
    add((car + bell) * e, t, g, pan)


def ks_pluck(t, note, dur=1.2, g=0.3, bright=0.5, pan=0.0):
    f = midi(note)
    P = int(SR / f)
    n = int(dur * SR)
    y = np.zeros(n + P)
    y[:P] = rng.uniform(-1, 1, P) * np.hanning(P) ** 0.3
    y[:P] = onepole_lp(y[:P], 400 + 4000 * bright)
    decay = 0.996
    i = P
    while i < n + P:
        j = min(i + P, n + P)
        seg = y[i - P : j - P]
        prev = y[i - P - 1 : j - P - 1] if i - P - 1 >= 0 else np.concatenate([[0], y[i - P : j - P - 1]])
        y[i:j] = decay * 0.5 * (seg + prev[: len(seg)])
        i = j
    s = y[P:] * env(n, 0.002, dur * 0.6)
    add(s, t, g, pan)


def marimba(t, note, g=0.22, pan=0.0):
    x = tt(0.9)
    f = midi(note)
    s = np.sin(2 * np.pi * f * x) * np.exp(-x / 0.32) + 0.35 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x / 0.05)
    s += 0.15 * bandpass(noise(0.9), 800, 3000) * np.exp(-x / 0.006)
    add(s * env(len(x), 0.001, 10), t, g, pan)


def pop(t, note, g=0.3, pan=0.0):
    """a brand dot landing: pitched blip + its rebounds (brand drop: two smaller bounces)"""
    for k, (dt, gg) in enumerate([(0, 1.0), (0.2, 0.32), (0.31, 0.12)]):
        x = tt(0.18)
        f = midi(note) * (1 + 0.6 * np.exp(-x / 0.008))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.045)
        s += 0.4 * np.sin(2 * np.pi * 70 * x) * np.exp(-x / 0.03)
        add(s, t + dt, g * gg, pan)


def chime(t, notes, g=0.12):
    for i, n in enumerate(notes):
        x = tt(3.2)
        f = midi(n)
        s = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x / 0.4)) * env(len(x), 0.003, 1.5)
        add(s, t + i * 0.045, g, pan=(i - 1) * 0.3)


def swish(t, dur, lo, hi, g=0.25, pan=0.0):
    n = noise(dur)
    x = tt(dur)
    u = x / dur
    a = bandpass(n, lo, lo * 2)
    b = bandpass(n, hi / 2, hi)
    s = (a * (1 - u) + b * u) * np.sin(np.pi * u) ** 1.5
    add(s, t, g, pan)


def clunk(t, g=0.5):
    x = tt(0.5)
    thud = np.sin(2 * np.pi * (90 * np.exp(-x / 0.05) + 50) * x) * np.exp(-x / 0.07)
    click = bandpass(noise(0.5), 2000, 7000) * np.exp(-x / 0.004)
    hum = np.sin(2 * np.pi * 100 * x) * 0.08 * env(len(x), 0.02, 0.25)
    add(thud * 0.8 + click * 0.5 + hum, t, g, pan=-0.3)


def spinup(t0, t1, g=0.2):
    dur = t1 - t0
    x = tt(dur)
    u = x / dur
    f = 40 + 160 * u ** 1.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) * 0.5 + 0.3 * np.sin(2 * ph)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(4 + 20 * u) / SR)
    air = bandpass(noise(dur), 600, 3000) * u
    s = (tone + 0.5 * air) * am * (u ** 1.2) * np.clip((1 - u) / 0.04, 0, 1)
    add(s, t0, g)


# ------------------------------------------------------------------ music
# chords per bar (D major): voicings in MIDI notes, bass root
CH = [
    ([62, 66, 69, 73], 38),  # Dmaj7
    ([59, 62, 66, 69], 35),  # Bm7
    ([59, 62, 67, 71], 43),  # Gmaj7
    ([61, 64, 69, 71], 45),  # A6/9-ish
    ([62, 66, 69, 73], 42),  # D/F#
    ([59, 62, 67, 71], 43),  # Gmaj7
    ([62, 64, 67, 71], 40),  # Em9
    ([62, 64, 69, 71], 45),  # Asus
    ([62, 66, 69, 73, 76], 38),  # Dmaj9 (the poster)
]
BAR = 4 * BEAT
nbars = int(np.ceil(DUR / BAR))
for b in range(nbars):
    tb = b * BAR
    chord, root = CH[min(b, len(CH) - 1)]
    last = b >= 8
    if last:
        # the resolve: one held chord, struck with the tagline
        continue
    # electric piano: syncopated stabs (1, 2-and, 4)
    for k, (beat, dur) in enumerate([(0, 0.7), (1.5, 0.45), (3.0, 0.55)]):
        for j, n in enumerate(chord):
            epiano(tb + beat * BEAT + j * 0.006, n, dur, g=0.085 * (1.0 if k == 0 else 0.75), pan=(j - 1.5) * 0.25)
    # bass: 1 and 3-and
    ks_pluck(tb, root, 0.9, g=0.42, bright=0.25)
    ks_pluck(tb + 2.5 * BEAT, root + (7 if b % 2 else 12), 0.6, g=0.3, bright=0.25)

# the press: ka-chunk on 1 and 3, flicks on eighths (from the first sheet to the poster's landing)
for i in range(int(sec(S["poster"] + 45) / (BEAT / 2))):
    t = i * BEAT / 2
    if i % 4 == 0:
        kachunk(t, 0.55)
    elif i % 4 == 2:
        kachunk(t, 0.32)
    flick(t + (0.012 if i % 2 else 0), 0.09 if i % 2 else 0.05, pan=0.25 if i % 2 else -0.2)

# sheet feeds (paper sliding in over the last print)
for k in ["people", "places", "programme", "poster"]:
    swish(sec(S[k] - 7), 0.26, 500, 5000, g=0.22, pan=0.2)

# ------------------------------------------------------------------ foley on the picture's cues
f0 = S["badge"]
kachunk(sec(15), 0.6, heavy=True)  # badge lands on its lanyard
ks_pluck(sec(15), 33, 0.8, g=0.35, bright=0.15)  # the strap's elastic catch
roller(sec(45))
roller(sec(60))
pop(sec(90), 81, 0.32)  # the full stop

f0 = S["people"]
roller(sec(f0), 0.36, 0.24)
for i, n in enumerate([74, 76, 78, 81, 83, 86, 81, 74]):
    land = f0 + 10 + round(i * 4.5)
    marimba(sec(land), n, 0.2 + 0.03 * (i >= 6), pan=-0.5 + i / 7)

f0 = S["places"]
roller(sec(f0), 0.3, 0.24)
swish(sec(f0 + 6), 0.8, 150, 1800, g=0.3, pan=0.0)  # curtains part
clunk(sec(f0 + 33), 0.55)  # follow-spot on
swish(sec(f0 + 33), sec(15), 200, 2500, g=0.12, pan=-0.2)
chime(sec(f0 + 48), [81], 0.1)  # it finds the speaker
for k in range(3):
    kachunk(sec(f0 + 60 + 15 * k), 0.12)

f0 = S["programme"]
roller(sec(f0), 0.22, 0.14)
for i, n in enumerate([74, 78, 81, 86]):
    kachunk(sec(f0 + 15 + 15 * i), 0.4)
    roller(sec(f0 + 15 + 15 * i + 2), 0.18, 0.16)
    marimba(sec(f0 + 15 + 15 * i), n, 0.14, pan=0.2)

f0 = S["poster"]
spinup(sec(f0 - 2), sec(f0 + 33), 0.22)
# into register: the latch
add(bandpass(noise(0.06), 1200, 6000) * env(int(0.06 * SR), 0.0005, 0.01), sec(f0 + 34), 0.5)
kachunk(sec(f0 + 34), 0.3)
for i, n in enumerate([74, 78, 81]):  # P, h, E dots land
    pop(sec(f0 + 30 + 15 * i), n, 0.34, pan=-0.3 + 0.3 * i)
# the resolve
tres = sec(f0 + 70)
for j, n in enumerate(CH[8][0]):
    epiano(tres + j * 0.012, n, 3.2, g=0.095, pan=(j - 2) * 0.2)
ks_pluck(tres, 38, 3.0, g=0.4, bright=0.2)
ks_pluck(tres, 26, 3.0, g=0.25, bright=0.1)
chime(tres + 0.02, [86, 90, 93], 0.075)
roller(sec(f0 + 70), 0.2, 0.18)
flick(sec(f0 + 80), 0.12)

# ------------------------------------------------------------------ master
mix = np.stack([L, R], 1)
# gentle fade at the very end
fo = int(0.5 * SR)
mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.7
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "score.wav")
with tempfile.TemporaryDirectory() as td:
    raw = os.path.join(td, "raw.wav")
    pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
    import wave

    with wave.open(raw, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex("{") : m.rindex("}") + 1])
    af = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
        f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000"
    )
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
print("wrote", out)
