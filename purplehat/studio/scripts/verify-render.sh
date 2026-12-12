#!/usr/bin/env bash
#
# Sanity-checks finished renders without opening them.
#
# Three failure modes this catches, all of which render "successfully":
#
#   black frames      a WebGL shader fell back to the software path and drew
#                     nothing. Shows up as mean luma near zero.
#   blown frames      an effect parameter out of scale. The dreamyZoom scale bug
#                     pushed four frames to luma 255 and nothing errored.
#   silent audio      the score entered past the end of the usable track. The mp3
#                     reports 181.4s but carries digital silence from 177.9s and
#                     the decoder gives up earlier still.
#
# Usage: scripts/verify-render.sh [dir]   (default out/campaign)
set -uo pipefail
cd "$(dirname "$0")/.."

dir="${1:-out/campaign}"
bad=0

printf "%-44s %-11s %7s %7s %7s %s\n" FILE SIZE MINLUMA MAXLUMA AUDIO VERDICT
for f in "$dir"/*.mp4; do
  [ -e "$f" ] || continue

  # ffprobe's csv writer emits a trailing comma per record. Left in place it
  # turns every awk comparison below into a *string* comparison - which silently
  # reported a minimum of 106 above a maximum of 85 and passed everything as
  # "ok". Strip commas at every read.
  probe() { ffprobe -v error "$@" -of csv=p=0:nk=1 "$f" 2>/dev/null | tr -d ',\n'; }

  w=$(probe -select_streams v -show_entries stream=width)
  h=$(probe -select_streams v -show_entries stream=height)
  dim="${w}x${h}"
  vdur=$(probe -select_streams v -show_entries stream=duration)
  adur=$(probe -select_streams a -show_entries stream=duration)

  # Three samples a second is enough to catch a half-second blowout while
  # keeping a 30-file sweep to a couple of minutes.
  read -r lo hi < <(
    ffprobe -v error -f lavfi "movie=$f,fps=3,signalstats" \
      -show_entries frame_tags=lavfi.signalstats.YAVG -of csv=p=0:nk=1 2>/dev/null \
    | tr -d ',' \
    | awk 'NF{v=$1+0; if(n++==0){min=v;max=v} if(v<min)min=v; if(v>max)max=v}
           END{printf "%.0f %.0f", min, max}'
  )

  verdict=ok
  # Luma is studio-range Y: 16 is black, 235 is white.
  awk "BEGIN{exit !($lo < 20)}"  && { verdict="BLACK FRAMES"; }
  awk "BEGIN{exit !($hi > 245)}" && { verdict="BLOWN FRAMES"; }
  # Audio must cover the picture; a second of slack for container rounding.
  if [ -z "$adur" ]; then
    verdict="NO AUDIO"
  else
    awk "BEGIN{exit !($adur < $vdur - 1)}" && verdict="SHORT AUDIO"
  fi

  [ "$verdict" = ok ] || bad=$((bad + 1))
  printf "%-44s %-11s %7s %7s %7s %s\n" \
    "$(basename "$f")" "$dim" "$lo" "$hi" "${adur:0:5}" "$verdict"
done

echo
if [ "$bad" -eq 0 ]; then echo "all clear"; else echo "$bad file(s) need attention"; exit 1; fi
