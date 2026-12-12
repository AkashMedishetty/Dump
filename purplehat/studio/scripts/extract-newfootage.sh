#!/usr/bin/env bash
#
# Extracts the best shots out of the client-supplied footage in ../newfootage
# and writes them into public/footage as swappable slots, landscape + portrait.
#
# Every source needed different handling, so the table below records the exact
# decisions rather than hiding them:
#
#   - Files 1 and 7 carry no watermark at all, so they need no de-overlay crop.
#   - File 5 has a persistent "eNVy" mark top-left and "DJI MINI 3 PRO"
#     top-right, plus location captions. The corner marks clear by y=110, the
#     captions by y=150, so the crop window starts below whichever applies.
#   - File 6 is a documentary with burned-in captions in varying positions;
#     crops are per-shot.
#   - Files 2/3/4 are native portrait drone exports. Their portrait variant is
#     native resolution; their landscape variant is a centre crop and is
#     therefore soft. Prefer those slots in the portrait cut.
#   - File 8 is discarded: vlog framing with the controller in shot, "rotate
#     your phone" cards, and the aerial itself is rotated 90 degrees.
#
# Crop windows are expressed at the source's native size and keep the target
# aspect, so the later scale is a clean enlargement rather than a squeeze.
#
# Written for bash 3.2 (macOS system bash) - no mapfile, no associative arrays.
#
# Usage: bash scripts/extract-newfootage.sh [slot ...]
#        No arguments builds every slot that is missing.

set -eu

HERE="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$(cd "$HERE/../newfootage" && pwd)"
OUT="$HERE/public/footage"
mkdir -p "$OUT"

WANT="$*"

# slot | file# | start(s) | dur(s) | de-overlay crop (w:h:x:y, or -) | note
read -r -d '' SHOTS <<'TABLE' || true
hyd-sec-day-hero|5|12.4|8.6|1636:920:142:160|Secretariat by day, dead-on symmetrical. Logo match-cut target.
hyd-sec-night-hero|1|7.0|9.0|-|Secretariat floodlit, dead-on, light beams off the dome.
hyd-sec-night-dome|1|61.0|8.0|-|Low-angle push into the central dome.
hyd-sec-night-orbit|1|30.0|10.0|-|Three-quarter orbit of the lit complex.
hyd-sec-night-wide|1|76.0|10.0|-|High orbit, full complex and lawns.
hyd-durgam-bridge|5|344.0|11.0|1689:950:115:130|Durgam Cheruvu cable bridge at night, violet cables.
hyd-cyber-towers|5|524.0|8.0|1636:920:142:160|Cyber Towers, HITEC City, night.
hyd-ramoji-sign|6|71.0|7.0|1920:940:0:0|Ramoji Film City hillside sign.
hyd-ramoji-gate|6|66.0|4.5|1920:940:0:0|Ramoji Film City entrance pillars.
hyd-charminar-bazaar|6|61.5|6.0|1920:940:0:0|Charminar from the air with the bazaar around it.
hyd-golconda|6|242.5|6.0|1575:886:172:0|Golconda Fort on its ridge. Caption cropped off the bottom.
hyd-gachibowli-bluehour|7|10.0|9.0|-|Gachibowli boulevard, blue hour, lit towers.
hyd-gachibowli-towers|7|46.0|9.0|-|Financial District glass towers over lit roads.
hyd-gachibowli-dawn|7|82.0|9.0|-|Gachibowli at dawn, clean plaza.
hyd-metro-dusk|3|2.6|9.0|-|Metro station and elevated line at blue hour. Portrait native.
hyd-tankbund-sunset|4|8.8|5.2|-|Buddha statue against the sunset, Hussain Sagar. Portrait native.
hyd-sec-dusk|4|1.8|4.2|-|Secretariat under a pink dusk sky. Portrait native.
hyd-hitec-dusk|2|2.8|5.2|1080:1800:0:120|HITEC City towers and cable bridge at dusk. Portrait native.
TABLE

# Denoise before the enlargement so h264 mosquito noise in the dark areas is
# not amplified, then a light unsharp after it.
chain() { # $1 = w, $2 = h
  printf 'hqdn3d=1.2:1.2:5:5,scale=%s:%s:force_original_aspect_ratio=increase:flags=lanczos,crop=%s:%s,unsharp=5:5:0.45:5:5:0.0,fps=30,format=yuv420p' "$1" "$2" "$1" "$2"
}

printf '%s\n' "$SHOTS" | while IFS='|' read -r slot idx start dur crop note; do
  [ -n "${slot:-}" ] || continue

  if [ -n "$WANT" ]; then
    case " $WANT " in
      *" $slot "*) ;;
      *) continue ;;
    esac
  fi

  if [ -f "$OUT/$slot.mp4" ] && [ -f "$OUT/$slot-p.mp4" ]; then
    echo "[skip] $slot"
    continue
  fi

  file="$(cd "$SRC" && ls *.mp4 | sed -n "${idx}p")"
  if [ -z "$file" ]; then
    echo "[FAIL] $slot - no source file at index $idx"
    continue
  fi

  pre=""
  [ "$crop" != "-" ] && pre="crop=$crop,"

  echo "[cut ] $slot  <- file $idx @ ${start}s +${dur}s  crop=${crop}"
  echo "       $note"

  ffmpeg -v error -y -ss "$start" -t "$dur" -i "$SRC/$file" \
    -vf "${pre}$(chain 1920 1080)" \
    -an -c:v libx264 -preset slow -crf 19 -movflags +faststart \
    "$OUT/$slot.mp4" </dev/null

  ffmpeg -v error -y -ss "$start" -t "$dur" -i "$SRC/$file" \
    -vf "${pre}$(chain 1080 1920)" \
    -an -c:v libx264 -preset slow -crf 19 -movflags +faststart \
    "$OUT/$slot-p.mp4" </dev/null

  echo "[done] $slot  L=$(du -h "$OUT/$slot.mp4" | cut -f1)  P=$(du -h "$OUT/$slot-p.mp4" | cut -f1)"
done

echo
echo "slots on disk: $(ls "$OUT"/*.mp4 | grep -vc -- '-p.mp4')"
