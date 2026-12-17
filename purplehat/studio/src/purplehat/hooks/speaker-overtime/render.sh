#!/bin/bash
# Render PheHook-speaker-overtime: score (numpy) + silent video (Remotion) -> muxed reel, cover, sheet.
# usage: bash src/purplehat/hooks/speaker-overtime/render.sh   (from purplehat/studio)
set -euo pipefail
cd "$(dirname "$0")/../../../.."
H=src/purplehat/hooks/speaker-overtime
OUT=${OUT:-../videos-2027/hooks/speaker-overtime}
BX=${BX:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
TMP=$(mktemp -d)
mkdir -p "$OUT"
python3 $H/score.py $H/score.wav
npx remotion render src/phe/entry.ts PheHook-speaker-overtime $TMP/raw.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --muted --log=error
ffmpeg -loglevel error -y -i $TMP/raw.mp4 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -movflags +faststart -an "$OUT/reel-silent.mp4"
ffmpeg -loglevel error -y -i "$OUT/reel-silent.mp4" -i $H/score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/reel.mp4"
# cover: the hook frame (the timer has just gone negative on the alarm-blue ground)
npx remotion still src/phe/entry.ts PheHook-speaker-overtime "$OUT/cover.png" --frame=${COVER:-22} --props='{"muted":true}' --browser-executable=$BX --log=error
# sheet: 12 stills across the beats
D=$TMP/sheet; mkdir -p $D; i=0
for fr in 0 22 64 96 166 186 205 252 286 356 400 500; do
  ffmpeg -loglevel error -y -i "$OUT/reel-silent.mp4" -vf "select=eq(n\,$fr),scale=360:640" -frames:v 1 $D/$(printf %02d $i).png; i=$((i+1))
done
ffmpeg -loglevel error -y -framerate 1 -i $D/%02d.png -vf "tile=6x2:padding=8:color=0xE8E2D7" -frames:v 1 -q:v 3 "$OUT/sheet.jpg"
ffmpeg -hide_banner -nostats -i "$OUT/reel.mp4" -filter_complex ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" || true
ls -la "$OUT"
rm -rf $TMP
