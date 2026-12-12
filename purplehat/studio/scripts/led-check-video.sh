#!/usr/bin/env bash
#
# LED constraint check for rendered stage *loops*, as opposed to stills.
#
# Usage: scripts/led-check-video.sh [dir]     (default out/stagekit)
#
# ## Why this is not led-check.sh
#
# `led-check.sh` measures a PNG and fails a frame whose darkest pixel falls under 18.
# That is the right test for a render. It is the wrong test for an encode, and applying
# it to mp4s produced a flat contradiction: the same frame measured YMIN 22 rendered
# directly as a still and YMIN 0 after h264, with its mean luminance unchanged at 72.
#
# The cause is ringing. Remotion writes `yuvj420p` at full range, so the lossy transform
# is free to undershoot toward 0 around very high contrast edges - and a stage screen is
# nothing but high contrast edges, being white type on a deep navy ground. A handful of
# single pixels at a letterform boundary hit zero.
#
# That is not the failure the floor constraint exists to catch. "An LED panel driven at
# black reads as off, showing the seams between panels" is a property of *areas*, not of
# isolated pixels at a glyph edge, which are invisible at any viewing distance and get
# re-compressed again by the media server anyway.
#
# So the floor is judged on YLOW, signalstats' 10th percentile, which describes what a
# panel actually does. YMIN is still reported, because a YMIN of 0 with a YLOW also near
# zero is a genuinely black frame and not ringing - the distinction this script exists to
# draw.
#
# ## The comma
#
# ffprobe's csv writer emits a trailing comma per record, so a row arrives as
# `0,22,72.49,255,`. Stripping commas with `tr -d` concatenates that into the single
# token `02272.49255`, every awk field test fails, and the whole sweep reports zeros -
# which reads exactly like "every file is black" rather than like a parsing fault. It has
# to be `tr ',' ' '`. verify-render.sh carries the same warning for the same reason.
set -uo pipefail
cd "$(dirname "$0")/.."

dir="${1:-out/stagekit}"
bad=0

printf "%-40s %5s %5s %5s %5s  %s\n" FILE MIN P10 AVG PEAK VERDICT
for f in "$dir"/*.mp4; do
  [ -e "$f" ] || continue

  stats=$(
    ffprobe -v error -f lavfi "movie=$f,fps=2,signalstats" -show_entries \
      "frame_tags=lavfi.signalstats.YMIN,lavfi.signalstats.YLOW,lavfi.signalstats.YAVG,lavfi.signalstats.YMAX" \
      -of csv=p=0:nk=1 2>/dev/null \
    | tr ',' ' ' \
    | awk 'NF>=4{
        v1=$1+0; v2=$2+0; v3=$3+0; v4=$4+0;
        if(n++==0){mn=v1; lo=v2; av=v3; mx=v4}
        if(v1<mn)mn=v1; if(v2<lo)lo=v2; if(v3>av)av=v3; if(v4>mx)mx=v4
      } END{if(n)printf "%d %d %d %d", mn, lo, av, mx; else printf "0 0 0 0"}'
  )

  mn=$(echo "$stats" | cut -d' ' -f1)
  lo=$(echo "$stats" | cut -d' ' -f2)
  av=$(echo "$stats" | cut -d' ' -f3)
  mx=$(echo "$stats" | cut -d' ' -f4)

  verdict=ok
  [ "$lo" -lt 18 ] && { verdict="FLOOR p10=$lo (panels read as off)"; }
  [ "$av" -gt 100 ] && { verdict="WASHED avg=$av"; }
  [ "$mx" -lt 200 ] && { verdict="NO HIGHLIGHTS max=$mx"; }
  [ "$verdict" = ok ] || bad=$((bad + 1))

  printf "%-40s %5s %5s %5s %5s  %s\n" "$(basename "$f" .mp4)" "$mn" "$lo" "$av" "$mx" "$verdict"
done

echo
if [ "$bad" -eq 0 ]; then echo "all loops within LED constraints"; else
  echo "$bad loop(s) outside constraints"; exit 1; fi
