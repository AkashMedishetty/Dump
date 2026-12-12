#!/usr/bin/env python3
"""
Measure a music track for cutting a film to it.

    python3 scripts/analyse-track.py public/mom/score.mp3

Prints duration, tempo, an energy profile, the largest section transitions and
the last audible moment - everything `music.ts` needs. Standard library only;
decodes through Remotion's bundled ffmpeg so nothing else has to be installed.

Running the bundled binary directly needs its dylibs on the library path, and
`npx remotion ffmpeg` fails silently when invoked outside the project - both
lessons from the first birthday film, handled here so they cannot recur.
"""

import array
import math
import os
import subprocess
import sys
import tempfile
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "node_modules", "@remotion", "compositor-darwin-arm64")
HOP = 0.02  # seconds per envelope sample


def decode(path: str) -> tuple[array.array, int]:
    out = os.path.join(tempfile.mkdtemp(), "track.wav")
    env = dict(os.environ, DYLD_LIBRARY_PATH=BIN)
    subprocess.run(
        [os.path.join(BIN, "ffmpeg"), "-y", "-v", "error", "-i", path,
         "-ac", "1", "-ar", "8000", "-f", "wav", out],
        check=True, env=env,
    )
    w = wave.open(out)
    samples = array.array("h")
    samples.frombytes(w.readframes(w.getnframes()))
    return samples, w.getframerate()


def smooth(x: list[float], k: int) -> list[float]:
    out = []
    for i in range(len(x)):
        a, b = max(0, i - k), min(len(x), i + k + 1)
        out.append(sum(x[a:b]) / (b - a))
    return out


def ts(t: float) -> str:
    return f"{int(t) // 60}:{t % 60:05.2f}"


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: analyse-track.py <audio file>")

    samples, sr = decode(sys.argv[1])
    hop = int(sr * HOP)
    env = [
        math.sqrt(sum(v * v for v in samples[i:i + hop]) / hop)
        for i in range(0, len(samples) - hop, hop)
    ]
    peak = max(env) or 1
    env = [e / peak for e in env]
    duration = len(samples) / sr
    print(f"duration  {ts(duration)}  ({duration:.2f}s, {round(duration * 30)} frames @30fps)")

    # Energy profile in 2s blocks - the section shape at a glance.
    print("\nenergy per 2s")
    blk = int(2 / HOP)
    for i in range(0, len(env), blk):
        b = env[i:i + blk]
        m = sum(b) / len(b)
        print(f"  {ts(i * HOP)[:-3]}  {m * 100:5.1f} {'#' * int(m * 60)}")

    # Section boundaries: the largest jumps in a half-second-smoothed envelope,
    # at least three seconds apart so one transition is not counted twice.
    sm = smooth(env, 25)
    jumps = sorted(((sm[i + 10] - sm[i], i) for i in range(len(sm) - 10)),
                   key=lambda t: -abs(t[0]))
    picked: list[tuple[float, float]] = []
    for delta, i in jumps:
        t = i * HOP
        if all(abs(t - p) > 3.0 for p, _ in picked):
            picked.append((t, delta))
        if len(picked) >= 10:
            break
    print("\nlargest transitions (chronological)")
    for t, delta in sorted(picked):
        print(f"  {ts(t)}  {'UP  ' if delta > 0 else 'DOWN'}  {delta:+.3f}  frame {round(t * 30)}")

    # Tempo by autocorrelation of onset strength, 40-200 BPM.
    flux = smooth([max(0.0, env[i] - env[i - 1]) for i in range(1, len(env))], 2)
    mean = sum(flux) / len(flux)
    flux = [v - mean for v in flux]
    candidates = []
    for lag in range(int(0.3 / HOP), int(1.5 / HOP)):
        ac = sum(flux[i] * flux[i + lag] for i in range(0, len(flux) - lag, 3))
        candidates.append((ac, lag))
    candidates.sort(key=lambda c: -c[0])
    print("\ntempo candidates")
    for _, lag in candidates[:4]:
        print(f"  {60 / (lag * HOP):6.1f} BPM  (beat {lag * HOP:.3f}s)")

    last = next((i * HOP for i in range(len(sm) - 1, 0, -1) if sm[i] > 0.02), duration)
    print(f"\nlast audible  {ts(last)}  frame {round(last * 30)}")


if __name__ == "__main__":
    main()
