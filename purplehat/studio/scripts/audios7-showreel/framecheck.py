#!/usr/bin/env python3
"""Held / jumped / frozen-frame check for an encoded MP4 (jankscan is not installed on this machine).

Decodes the video through ffmpeg at thumbnail size (grain averages out), then reports:
  * frame count, duration and PTS spacing (a duplicated or dropped timestamp shows as a delta that is not 1/fps)
  * HELD frames: runs of >= 4 consecutive frames whose mean absolute difference is below 0.12/255, outside the
    windows where the edit is meant to be still (given with --still a-b in seconds, repeatable)
  * JUMPS: the largest frame-to-frame changes, each labelled as an intended cut (--cut seconds, +-1 frame), a
    transition window (--win a-b) or UNEXPECTED
Usage: framecheck.py file.mp4 --fps 30 [--cut 4.5 ...] [--win 3.6-4.4 ...] [--still 0-0.5 ...]"""
import argparse, json, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("mp4"); ap.add_argument("--fps", type=float, default=30)
ap.add_argument("--cut", type=float, action="append", default=[])
ap.add_argument("--win", action="append", default=[])
ap.add_argument("--still", action="append", default=[])
a = ap.parse_args()
rng = lambda s: tuple(float(v) for v in s.split("-"))
wins, stills = [rng(w) for w in a.win], [rng(s) for s in a.still]

info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames,duration", "-of", "json", a.mp4]))["streams"][0]
W, H = int(info["width"]), int(info["height"])
tw, th = (96, int(96 * H / W)) if W < H else (int(96 * W / H), 96)
pts = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", a.mp4]).decode().split()
pts = np.sort(np.array([float(p) for p in pts if p and p != "N/A"]))
d_pts = np.diff(pts)
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", a.mp4, "-vf", f"scale={tw}:{th}:flags=area,format=gray", "-f", "rawvideo", "-"])
fr = np.frombuffer(raw, np.uint8).reshape(-1, th, tw).astype(np.float32)
diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))  # diff[k] = change from frame k to k+1
t_of = lambda k: (k + 1) / a.fps
inside = lambda t, ws: any(x - 1e-6 <= t <= y + 1e-6 for x, y in ws)

print(f"file      {a.mp4}")
print(f"frames    {len(fr)} decoded, {info.get('nb_frames')} in header, duration {info.get('duration')} s, {W}x{H}")
bad_pts = int((np.abs(d_pts - 1 / a.fps) > 0.002).sum())
print(f"pts       {len(pts)} packets, spacing min {d_pts.min():.5f} max {d_pts.max():.5f} s, off-grid deltas: {bad_pts}")

held, run = [], 0
for k, v in enumerate(diff):
    run = run + 1 if v < 0.12 else 0
    if run == 4:
        held.append(k - 3)
held_unexpected = [k for k in held if not inside(t_of(k), stills)]
print(f"held      {len(held)} runs of >=4 near-identical frames; outside intended stills: {len(held_unexpected)}"
      + (" at " + ", ".join(f"{t_of(k):.2f}s" for k in held_unexpected[:12]) if held_unexpected else ""))

order = np.argsort(diff)[::-1][:14]
print("jumps     largest frame-to-frame changes (mean abs diff /255):")
unexpected = 0
for k in sorted(order):
    t = t_of(k)
    tag = "cut" if any(abs(t - c) <= 1.01 / a.fps for c in a.cut) else "transition" if inside(t, wins) else "UNEXPECTED"
    unexpected += tag == "UNEXPECTED"
    print(f"          f{k + 1:5d}  {t:6.2f}s  {diff[k]:6.2f}  {tag}")
print(f"verdict   {'PASS' if not held_unexpected and not unexpected and bad_pts == 0 else 'REVIEW'}")
