#!/bin/bash
# Audios 7 "Cue 7" drafts: 9:16 (Audios7Cue7, 720x1280) then 16:9 (Audios7Cue7Wide, 1280x720), 900 frames at 30 fps.
# Every chunk goes through the shared render lock (<= 5 min each), skips chunks already on disk, and the whole script
# refuses to run twice. Start detached from the Remotion project root, e.g.
#   python3 -c "import subprocess; subprocess.Popen(['bash','scripts/audios7-promo/render_drafts.sh'], cwd='/Users/akash/CTX/Websites/TEMP-SCRAP/tgasicon2026-video', stdin=subprocess.DEVNULL, stdout=open('/Users/akash/CTX/Websites/Audios7/.work/films/promo/drafts.log','a'), stderr=subprocess.STDOUT, start_new_session=True)"
set -u
cd /Users/akash/CTX/Websites/TEMP-SCRAP/tgasicon2026-video || exit 1
LOCKDIR=/tmp/a7-promo-drafts.lock
mkdir "$LOCKDIR" 2>/dev/null || { echo "already running ($LOCKDIR)"; exit 0; }
trap 'rmdir "$LOCKDIR"' EXIT
OUT=out/audios7/promo
WORK=/Users/akash/CTX/Websites/Audios7/.work/films/promo
LOCKRUN=/Users/akash/CTX/Websites/Audios7/tools/run-locked.mjs
JANK=/Users/akash/CTX/Websites/Audios7/render/logo/jankscan.py
BPY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
CH=300  # r1 used 60; at 0.12 s a frame a 300-frame chunk is well under the 5 min lock cap, and there are fewer joins
mkdir -p "$OUT/chunks" "$WORK"
for pair in "Audios7Cue7:9x16" "Audios7Cue7Wide:16x9"; do
  ID=${pair%%:*}
  TAG=${pair##*:}
  FINAL="$OUT/Audios7_Cue7_30s_${TAG}.mp4"
  [ -s "$FINAL" ] && { echo "skip $FINAL"; continue; }
  INS=(); FC=""; k=0
  for ((a = 0; a < 900; a += CH)); do
    b=$((a + CH - 1))
    C="$OUT/chunks/${TAG}_$(printf %03d $a)-$(printf %03d $b).mp4"
    if [ ! -s "$C" ]; then
      while :; do
        FREE=$(df -m / | awk 'NR==2{print $4}')
        [ "$FREE" -ge 2800 ] && break
        echo "$(date +%T) disk ${FREE} MB < 2800, waiting"
        sleep 60
      done
      node "$LOCKRUN" promo-$TAG-$a --lock=render --min-mem=1800 --min-disk=2800 --wait=2700 --max=300 -- \
        node src/audios7/promo/render.mjs video "$ID" "$a-$b" "$C" 0.6667 || { echo "chunk $a-$b failed"; exit 1; }
    fi
    n=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$C")
    [ "$n" = "$CH" ] || { echo "chunk $a-$b has $n frames, not $CH: deleted, run again"; rm -f "$C"; exit 1; }
    INS+=(-i "$C"); FC="$FC[$k:v]"; k=$((k + 1))
  done
  # Join by decoding every chunk. r1 joined with the concat demuxer and -c copy, which dropped 1-2 frames at every join
  # (877 of 900 frames; jankscan saw them as held frames every 2 s). setpts renumbers the frames so none is dropped.
  ffmpeg -y -loglevel error "${INS[@]}" -filter_complex "${FC}concat=n=$k:v=1:a=0,setpts=N/30/TB[v]" -map "[v]" \
    -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -r 30 "$OUT/${TAG}_v.mp4" || exit 1
  n=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$OUT/${TAG}_v.mp4")
  [ "$n" = 900 ] || { echo "joined $TAG has $n frames, not 900: chunks kept"; exit 1; }
  ffmpeg -y -loglevel error -i "$OUT/${TAG}_v.mp4" -i public/audios7/promo/score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$FINAL" || exit 1
  rm -f "$OUT/${TAG}_v.mp4" "$OUT/chunks/${TAG}"_*.mp4
  "$BPY" "$JANK" "$FINAL" | tail -5
  ffmpeg -y -loglevel error -i "$FINAL" -vf "fps=2,scale=160:-1,tile=10x6" -frames:v 1 -q:v 3 "$WORK/Audios7_Cue7_${TAG}_2fps_sheet.jpg"
  ffmpeg -i "$FINAL" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
  cp "$FINAL" "$WORK/"
  echo "DONE $FINAL"
done
