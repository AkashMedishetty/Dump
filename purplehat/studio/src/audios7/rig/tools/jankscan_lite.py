#!/usr/bin/env python3
"""jankscan-lite: the jankscan method (MIT, stas4000/jankscan) re-implemented for this lane, stdlib + ffmpeg.

Decodes the actual MP4 to 64x36 grey, takes the mean absolute change between neighbouring frames, and
compares each change with the median of the 12 around it:
  held  change ~0 while the surroundings move   -> a repeated / dropped render frame
  jump  1.6x-2.8x the local median              -> a skipped frame
  cut   > 2.8x                                  -> a hard cut (expected on beats; listed for review)
Output is timestamps to inspect, not a verdict.  Usage: python3 jankscan_lite.py video.mp4 [--fps 25] [--beat 15]
"""
import statistics
import subprocess
import sys

W, H = 64, 36


def main():
    path = sys.argv[1]
    fps = float(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 25.0
    beat = int(sys.argv[sys.argv.index("--beat") + 1]) if "--beat" in sys.argv else 15
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
        check=True, capture_output=True).stdout
    n = len(raw) // (W * H)
    frames = [raw[i * W * H:(i + 1) * W * H] for i in range(n)]
    d = [sum(abs(a - b) for a, b in zip(frames[i], frames[i + 1])) / (W * H) for i in range(n - 1)]
    held, jumps, cuts = [], [], []
    for i, v in enumerate(d):
        ctx = d[max(0, i - 6):i] + d[i + 1:i + 7]
        if len(ctx) < 6:
            continue
        med = statistics.median(ctx)
        if med > 0.6 and v < 0.08 * med:
            held.append(i + 1)
        elif med > 0.6 and 1.6 * med <= v <= 2.8 * med:
            jumps.append(i + 1)
        elif v > 2.8 * max(med, 0.6):
            cuts.append(i + 1)
    off_beat_cuts = [c for c in cuts if c % beat not in (0, 1, beat - 1)]
    fmt = lambda xs: ", ".join(f"{x}({x / fps:.2f}s)" for x in xs[:40]) or "none"
    print(f"{path}: {n} frames")
    print(f"  held  {len(held)}: {fmt(held)}")
    print(f"  jump  {len(jumps)}: {fmt(jumps)}")
    print(f"  cuts  {len(cuts)} ({len(off_beat_cuts)} off the beat grid): {fmt(off_beat_cuts)}")
    sys.exit(1 if held else 0)


if __name__ == "__main__":
    main()
