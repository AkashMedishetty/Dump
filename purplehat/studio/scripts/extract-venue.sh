#!/usr/bin/env bash
#
# Cuts the venue plates out of ESCI's own Centenary Convention Centre promo.
#
# This source matters more than the others: it is the venue's own material, so
# permission runs through the organisers rather than through an unrelated
# uploader. It also closes the one honest gap in the film - the venue scene
# previously named the building over a Gachibowli district plate, because no
# footage of the actual building existed in anything supplied.
#
# Caption handling. The source burns in specification text that types itself on
# progressively, one line at a time, so the caption is short early in a section
# and four lines deep by the end of it:
#
#   22.0 - 26.5s   no caption at all
#   28  - 35s      one line,   top edge about y=863
#   36  - 47s      three lines, top edge about y=880
#   48  - 58s      four lines,  top edge about y=740
#   69  - 71.5s    no caption at all
#
# So the auditorium is taken from the 31-47s band and cropped to y < 870, which
# clears every caption in that range at a 1.24x enlargement. Pushing further into
# the four-line section would have cost a 1.48x enlargement for no extra content.
#
# Usage: bash scripts/extract-venue.sh

set -eu

HERE="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$HERE/../CCC Short Video Full HD - ESCI Centenary Convention Center (1080p, h264).mp4"
OUT="$HERE/public/footage"
mkdir -p "$OUT"

if [ ! -f "$SRC" ]; then
  echo "[FAIL] venue source not found at: $SRC"
  exit 1
fi

chain() { # $1 = w, $2 = h
  printf 'hqdn3d=1.1:1.1:4:4,scale=%s:%s:force_original_aspect_ratio=increase:flags=lanczos,crop=%s:%s,unsharp=5:5:0.42:5:5:0.0,fps=30,format=yuv420p' "$1" "$2" "$1" "$2"
}

# slot | start | dur | de-overlay crop | note
SHOTS="
hyd-venue-front|11.2|4.0|1264:711:328:0|The building with its CENTENARY CONVENTION CENTRE signage - the shot that identifies the venue, so it leads the sequence. The source is a slow pan across the sign and no single frame holds the whole name, so this is cut long and played at natural speed to let the pan read it. Caption starts at y=720, hence the crop above it.
hyd-venue-auditorium|31.0|4.6|1547:870:186:0|The 800-seat auditorium - stage, then the seat rake. Drifts to a blank projection screen past 4.6s, so the cut stops there.
hyd-venue-entrance|22.2|3.8|-|Garlanded auditorium entrance. Caption-free.
hyd-venue-exterior|69.2|2.6|-|Grounds and canopy with the Gachibowli towers behind. Caption-free.
"

printf '%s\n' "$SHOTS" | while IFS='|' read -r slot start dur crop note; do
  [ -n "${slot:-}" ] || continue

  pre=""
  [ "$crop" != "-" ] && pre="crop=$crop,"

  echo "[cut ] $slot  @ ${start}s +${dur}s  crop=${crop}"
  echo "       $note"

  ffmpeg -v error -y -ss "$start" -t "$dur" -i "$SRC" \
    -vf "${pre}$(chain 1920 1080)" \
    -an -c:v libx264 -preset slow -crf 18 -movflags +faststart \
    "$OUT/$slot.mp4" </dev/null

  ffmpeg -v error -y -ss "$start" -t "$dur" -i "$SRC" \
    -vf "${pre}$(chain 1080 1920)" \
    -an -c:v libx264 -preset slow -crf 18 -movflags +faststart \
    "$OUT/$slot-p.mp4" </dev/null

  echo "[done] $slot  L=$(du -h "$OUT/$slot.mp4" | cut -f1)  P=$(du -h "$OUT/$slot-p.mp4" | cut -f1)"
done

echo
echo "slots on disk: $(ls "$OUT"/*.mp4 | grep -vc -- '-p.mp4')"
