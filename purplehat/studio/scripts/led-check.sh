#!/usr/bin/env bash
#
# Measures stage frames against the LED constraints in stage/bed.tsx.
#
# Two of those constraints are numeric, so they can be checked rather than
# eyeballed:
#
#   floor   nothing may sit at or near 0 IRE. An LED panel driven to black reads
#           as *off*, which shows the seams between panels and any patchiness in
#           the array. YMIN must clear 18.
#   range   the frame must actually use its contrast. A defocused photograph that
#           has been bloomed comes out as a grey wash - the first pass measured
#           YAVG 110 with YHIGH only 134, which is a flat midtone with no
#           highlights. A good stage frame is dark on average with bright
#           accents: YAVG under ~95 and YMAX above ~200.
#
# Saturation is reported too, because a frame built from a white silhouette on
# flat navy comes out near zero and one built from full-colour artwork does not.
set -uo pipefail
cd "$(dirname "$0")/.."

dir="${1:-out/stage2}"
bad=0

printf "%-26s %5s %5s %5s %5s %5s  %s\n" SCREEN MIN LOW AVG HIGH MAX VERDICT
for f in "$dir"/*.png; do
  [ -e "$f" ] || continue
  read -r mn lo av hi mx sat < <(
    ffprobe -v error -f lavfi "movie=$f,signalstats" -show_entries \
      "frame_tags=lavfi.signalstats.YMIN,lavfi.signalstats.YLOW,lavfi.signalstats.YAVG,lavfi.signalstats.YHIGH,lavfi.signalstats.YMAX,lavfi.signalstats.SATAVG" \
      -of csv=p=0:nk=1 2>/dev/null | head -1 | tr ',' ' '
  )

  verdict=ok
  awk "BEGIN{exit !($mn < 18)}"  && verdict="FLOOR ${mn} (<18, panels read as off)"
  awk "BEGIN{exit !($mx < 200)}" && verdict="NO HIGHLIGHTS (max ${mx})"
  awk "BEGIN{exit !($av > 100)}" && verdict="WASHED (avg ${av})"
  [ "$verdict" = ok ] || bad=$((bad + 1))

  printf "%-26s %5.0f %5.0f %5.0f %5.0f %5.0f  %s\n" \
    "$(basename "$f" .png)" "$mn" "$lo" "$av" "$hi" "$mx" "$verdict"
done

echo
if [ "$bad" -eq 0 ]; then echo "all screens within LED constraints"; else
  echo "$bad screen(s) outside constraints"; exit 1; fi
