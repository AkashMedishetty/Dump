#!/usr/bin/env bash
# Audios 7 "One day, one rig" 45 s master: render both shapes through the render lock, make the silent copies,
# run the frame check, build the contact sheet, then clean the bundle. Resumable: a finished output is skipped.
# Run from anywhere:  nohup bash scripts/audios7-showreel/render45.sh > .work/a7log/render45.log 2>&1 &
set -euo pipefail
R=/Users/akash/CTX/Websites/TEMP-SCRAP/tgasicon2026-video
A7=/Users/akash/CTX/Websites/Audios7
OUT=$A7/.work/reel
LOCK="node $A7/tools/run-locked.mjs"
cd "$R"
mkdir -p "$OUT" .work/a7log

if [ ! -f .work/a7b45/index.html ]; then
  npx remotion bundle src/audios7/day/index.tsx --public-dir=public/audios7/day --out-dir=.work/a7b45
fi

for shape in 9x16 16x9; do
  id=Audios7Day45-916; [ "$shape" = 16x9 ] && id=Audios7Day45-169
  f=$OUT/Audios7_Showreel_45s_$shape.mp4
  if [ ! -f "$f" ]; then
    $LOCK render45-$shape --lock=render --wait=7200 --max=3600 -- \
      npx remotion render .work/a7b45 "$id" "$f.part.mp4" --codec=h264 --crf=17 --concurrency=2 --log=error
    mv "$f.part.mp4" "$f"
  fi
  ffmpeg -y -v error -i "$f" -c:v copy -an "$OUT/Audios7_Showreel_45s_${shape}_silent.mp4"
  echo "done $shape"
done

CHECK="--fps 30 --cut 4.5 --cut 5.0 --cut 5.5 --cut 6.0 --cut 30.0 --cut 38.0"
for c in 35.0 35.267 35.5 35.767 36.0 36.267 36.5 36.767 37.0; do CHECK="$CHECK --cut $c"; done
CHECK="$CHECK --win 3.55-4.45 --win 9.55-10.45 --win 15.55-16.45 --win 21.55-22.45 --win 27.3-28.1 --win 29.55-30.7 --win 37.0-38.1"
CHECK="$CHECK --still 0-0.55 --still 28.0-29.0 --still 40.4-45.0"
{
  for shape in 9x16 16x9; do
    python3.12 scripts/audios7-showreel/framecheck.py "$OUT/Audios7_Showreel_45s_$shape.mp4" $CHECK; echo
  done
} > "$OUT/Audios7_Showreel_45s_framecheck.txt" 2>&1 || true

# contact sheet: one frame from the middle of every act, from the encoded 9x16 file
mkdir -p .work/a7sheet
i=0
for t in 2.6 4.75 7.5 12.5 18.5 23.8 26.4 28.8 32.0 36.1 37.5 40.5; do
  ffmpeg -y -v error -ss "$t" -i "$OUT/Audios7_Showreel_45s_9x16.mp4" -frames:v 1 -vf scale=270:480 ".work/a7sheet/s$(printf %02d $i).png"
  i=$((i + 1))
done
python3.12 -c "
import glob
from PIL import Image
fs=sorted(glob.glob('.work/a7sheet/s*.png')); w,h,c=270,480,6
s=Image.new('RGB',(c*w+(c+1)*8,2*h+3*8),(24,24,24))
for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB'),(8+(i%c)*(w+8),8+(i//c)*(h+8)))
s.save('$OUT/Audios7_Showreel_45s_contact_sheet.jpg',quality=88)"

# lean disk: the bundle and scratch frames are not deliverables
find .work/a7b45 .work/a7sheet .work/a7s45 .work/a7stills -mindepth 1 -delete 2>/dev/null || true
echo "ALL_DONE"
