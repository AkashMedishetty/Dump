#!/bin/sh
# REEL-RIG: render the four macro shots, one bounded locked job per shot, so other lanes can
# interleave on the render lock between shots. Each job renders JPEG frames, encodes an MP4 into
# the lane's public dir, then deletes its frames (disk discipline).
#   sh render_shots.sh [shots...]   (default: sound light led stage)
# Run from anywhere; logs go to .work/reel/rig/logs/.
A7=/Users/akash/CTX/Websites/Audios7
RV=/Users/akash/CTX/Websites/TEMP-SCRAP/tgasicon2026-video
FR=$A7/.work/reel/rig/frames
PUB=$RV/public/audios7/rig/shots
RES=${RES:-1920}
SAMPLES=${SAMPLES:-20}
mkdir -p "$FR" "$PUB" "$A7/.work/reel/rig/logs"
SHOTS=${*:-"sound light led stage"}
for s in $SHOTS; do
  if [ -f "$PUB/$s.mp4" ] && [ -z "$FORCE" ]; then echo "skip $s (exists)"; continue; fi
  node "$A7/tools/run-locked.mjs" render --lock=render --min-mem=2500 --min-disk=3000 --wait=3600 --max=2400 -- \
    sh -c "blender -b -P '$RV/src/audios7/rig/blender/macro.py' -- --shots $s --out '$FR' --res $RES --samples $SAMPLES \
      && ffmpeg -hide_banner -loglevel error -y -framerate 25 -i '$FR/$s/${s}_%04d.jpg' -c:v libx264 -preset slow -crf 14 \
         -pix_fmt yuv420p -movflags +faststart '$PUB/$s.mp4' \
      && find '$FR/$s' -name '*.jpg' -delete" \
    > "$A7/.work/reel/rig/logs/shot-$s.log" 2>&1
  echo "$s exit $?"
done
