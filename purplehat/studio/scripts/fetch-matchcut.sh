#!/usr/bin/env bash
# Builds the opening match-cut plate.
#
# The film opens on the TG ASICON logo, whose illustration is the new Telangana
# Secretariat, and dissolves from the drawn building into the real one. For that
# cut to land, the real building has to sit roughly where the drawn one does -
# near the middle of frame.
#
# Every stock clip we have frames the Secretariat far to the left, behind the
# Ambedkar statue. Rather than upscale a 1080p proxy by 2x to reframe it (soft,
# and it shows on a title card), this pulls the 4K master back down and takes a
# 1600x900 window centred on the building, then scales that to 1920x1080 - a
# 1.2x upscale from native 4K pixels instead of a 2x upscale from 1080p.
#
# Usage: bash scripts/fetch-matchcut.sh
set -uo pipefail

UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
OUT="public/footage"
RAW=".footage-cache"
ID=28721413          # Ambedkar statue, tight - clearest view of the Secretariat
SLOT="hyd-secretariat-match"

mkdir -p "$OUT" "$RAW"
master="$RAW/$ID.mp4"

if [ ! -s "$master" ]; then
  echo "[get ] $SLOT (pexels $ID, 4K master)"
  curl -sL --fail --max-time 900 -A "$UA" \
    "https://www.pexels.com/download/video/$ID/" -o "$master" || {
      echo "[FAIL] download"; rm -f "$master"; exit 1; }
fi

echo "[crop] landscape - 1600x900 window over the Secretariat, upscaled to 1080p"
ffmpeg -nostdin -v error -y -i "$master" -t 12 \
  -vf "crop=1600:900:0:608,scale=1920:1080,fps=30" \
  -an -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart \
  "$OUT/$SLOT.mp4"

echo "[crop] portrait - 900x1600 window over the same point"
ffmpeg -nostdin -v error -y -i "$master" -t 12 \
  -vf "crop=1080:1920:120:240,scale=1080:1920,fps=30" \
  -an -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart \
  "$OUT/$SLOT-p.mp4"

rm -f "$master"
rmdir "$RAW" 2>/dev/null

printf '%-26s https://www.pexels.com/video/%s/  %s\n' "$SLOT" "$ID" \
  "Secretariat centre-framed from 4K master for the opening match-cut" >> "$OUT/SOURCES.txt"

echo "[done] $SLOT"
ls -la "$OUT/$SLOT.mp4" "$OUT/$SLOT-p.mp4"
