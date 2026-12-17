#!/bin/bash
# Render PheHook-run-of-show-vs-reality: silent video (Remotion) + score (numpy) -> muxed reel, cover, sheet.
# usage: bash src/purplehat/hooks/run-of-show-vs-reality/render.sh   (from purplehat/studio)
set -euo pipefail
cd "$(dirname "$0")/../../../.."
H=src/purplehat/hooks/run-of-show-vs-reality
OUT=${OUT:-../videos-2027/hooks/run-of-show-vs-reality}
BX=${BX:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
TMP=$(mktemp -d)
mkdir -p "$OUT"
node --no-warnings scripts/phe-cues.mjs $H/timeline.ts > $TMP/cues.json
python3 $H/score.py $TMP/cues.json $TMP/score.wav
npx remotion render src/phe/entry.ts PheHook-run-of-show-vs-reality $TMP/raw.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --muted
ffmpeg -loglevel error -y -i $TMP/raw.mp4 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -movflags +faststart -an "$OUT/reel-silent.mp4"
ffmpeg -loglevel error -y -i "$OUT/reel-silent.mp4" -i $TMP/score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/reel.mp4"
# cover: the hook frame (both sides on screen, the stamp settled)
npx remotion still src/phe/entry.ts PheHook-run-of-show-vs-reality "$OUT/cover.png" --frame=${COVER:-50} --browser-executable=$BX
# sheet: 12 stills across the beats
D=$TMP/sheet; mkdir -p $D; i=0
for fr in 0 8 50 100 150 215 268 300 319 350 400 520; do
  ffmpeg -loglevel error -y -i "$OUT/reel-silent.mp4" -vf "select=eq(n\,$fr),scale=360:640" -frames:v 1 $D/$(printf %02d $i).png; i=$((i+1))
done
ffmpeg -loglevel error -y -framerate 1 -i $D/%02d.png -vf "tile=6x2:padding=8:color=0xE8E2D7" -frames:v 1 -q:v 3 "$OUT/sheet.jpg"
ffmpeg -hide_banner -nostats -i "$OUT/reel.mp4" -filter_complex ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" || true
ls -la "$OUT"
rm -rf $TMP
