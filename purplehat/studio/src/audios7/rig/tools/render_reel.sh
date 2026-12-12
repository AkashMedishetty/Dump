#!/bin/sh
# REEL-RIG final render. Run after render_shots.sh has produced public/audios7/rig/shots/*.mp4.
#   sh render_reel.sh            -> both aspects, scored + silent, stills sheet, jankscan report
#   ASPECTS=169 sh render_reel.sh -> landscape only
# Every Remotion render goes through the render lock with this lane's public dir only.
A7=/Users/akash/CTX/Websites/Audios7
RV=/Users/akash/CTX/Websites/TEMP-SCRAP/tgasicon2026-video
OUT=$A7/.work/reel/rig
LOG=$OUT/logs
mkdir -p "$OUT/review" "$LOG"
cd "$RV" || exit 1
for a in ${ASPECTS:-169 916}; do
  [ "$a" = 169 ] && tag=16x9 || tag=9x16
  node "$A7/tools/run-locked.mjs" render --lock=render --min-mem=2500 --min-disk=3000 --wait=3600 --max=3600 -- \
    npx remotion render src/audios7/rig/index.tsx "RigReel$a" "$OUT/Audios7_TheRig_$tag.mp4" \
      --public-dir=public/audios7/rig --codec=h264 --crf=16 --audio-codec=aac --audio-bitrate=320k --concurrency=2 \
    > "$LOG/reel-$tag.log" 2>&1 || { echo "render $tag failed (see $LOG/reel-$tag.log)"; continue; }
  ffmpeg -hide_banner -loglevel error -y -i "$OUT/Audios7_TheRig_$tag.mp4" -c:v copy -an "$OUT/Audios7_TheRig_${tag}_silent.mp4"
  /usr/bin/python3 "$RV/src/audios7/rig/tools/jankscan_lite.py" "$OUT/Audios7_TheRig_$tag.mp4" > "$LOG/jankscan-$tag.txt" 2>&1
  echo "$tag done"
done
cp "$RV/public/audios7/rig/rig_score.wav" "$OUT/Audios7_TheRig_Score.wav"
# Stills sheet from the DECODED landscape output: one frame per shot/scene (cold, 4 x [macro, film, fact], logo).
SRC="$OUT/Audios7_TheRig_16x9.mp4"
if [ -f "$SRC" ]; then
  sel="eq(n\,75)"
  for b in 8 24 40 56; do
    f=$((b * 15)); sel="$sel+eq(n\,$((f + 50)))+eq(n\,$((f + 120)))+eq(n\,$((f + 190)))"
  done
  sel="$sel+eq(n\,1150)+eq(n\,1215)"
  ffmpeg -hide_banner -loglevel error -y -i "$SRC" -vf "select='$sel',scale=480:-2,tile=3x5:padding=6:color=black" \
    -frames:v 1 -q:v 3 "$OUT/Audios7_TheRig_stills.jpg"
fi
ls -la "$OUT"
