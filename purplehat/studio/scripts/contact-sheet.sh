#!/usr/bin/env bash
#
# Builds a 2x2 contact sheet from four stills, for eyeballing a cut without
# opening the studio.
#
# Capped at 1500px on the long side and written as JPEG at q4 on purpose:
# full-resolution PNG grids of four 1920x1080 frames run past 5MB and get
# rejected, and anything much above 2000px a side is refused once several are
# already in play. 750px per cell is enough to judge type size, contrast and
# whether an overlay landed - which is all a contact sheet is for.
#
# Usage: scripts/contact-sheet.sh out/check/sheet-name.jpg a.png b.png c.png d.png
set -euo pipefail

out="$1"; shift
[ "$#" -eq 4 ] || { echo "need exactly four stills" >&2; exit 1; }

ffmpeg -y -v error -i "$1" -i "$2" -i "$3" -i "$4" \
  -filter_complex "[0][1][2][3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0,scale=1500:-2" \
  -q:v 4 "$out"

echo "$out"
