#!/usr/bin/env bash
#
# Brings every rendered film to a common loudness without re-rendering.
#
# The films came out between -13 and -24 dB mean because each new track has its
# own level and the shell's ceiling is a multiplier, not a target. Left alone, a
# viewer scrolling from one reel to the next gets audible volume jumps.
#
# -16 LUFS is the social target in the production brief. The video stream is
# copied, not re-encoded, so this is an audio pass over an existing render
# rather than an hour of Remotion.
#
# Reads out/music, writes out/music-normalised. Never modifies or deletes the
# source renders.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

SRC=out/music-v2
DST=out/music-v2-normalised
mkdir -p "$DST"

for f in "$SRC"/*.mp4; do
  n=$(basename "$f")
  [ -s "$DST/$n" ] && { echo "skip   $n"; continue; }
  if ffmpeg -y -v error -i "$f" \
      -c:v copy \
      -af "loudnorm=I=-16:TP=-1.5:LRA=11" \
      -c:a aac -b:a 192k -ar 48000 \
      "$DST/$n"; then
    echo "ok     $n"
  else
    echo "FAIL   $n"; rm -f "$DST/$n"
  fi
done

echo
echo "done. $(find "$DST" -name '*.mp4' | wc -l | tr -d ' ') files"
