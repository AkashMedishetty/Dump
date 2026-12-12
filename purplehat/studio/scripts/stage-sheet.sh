#!/usr/bin/env bash
#
# Builds contact sheets from rendered stage loops, four to a sheet.
#
# Usage: scripts/stage-sheet.sh [dir] [at]
#          dir  folder of mp4s          (default out/stagekit)
#          at   fraction into the clip  (default 0.5)
#
# ## Why sample the video rather than render stills
#
# The loops are the deliverable, so the frame worth judging is a frame the wall will
# actually show - after the breathe has moved, the light has swelled and the ticker has
# travelled. A still rendered at frame 0 is the one moment of every loop where nothing
# has happened yet, which flatters some directions and unfairly punishes others.
#
# ## Why JPEG at q4, capped at 1500px
#
# These sheets get looked at inside a chat window, and the limits are practical: PNG
# grids of four full-resolution frames run past 5MB and get rejected outright, and
# anything much above 2000px a side is refused once several are already in play. 750px a
# cell is enough to judge composition, type size and contrast - which is all a contact
# sheet is for. Anything finer needs the mp4.
set -uo pipefail
cd "$(dirname "$0")/.."

dir="${1:-out/stagekit}"
at="${2:-0.5}"
out="$dir/sheets"
mkdir -p "$out"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# One frame per clip, taken the same fraction into each so the comparison is fair.
frames=()
for f in "$dir"/*.mp4; do
  [ -e "$f" ] || continue
  name=$(basename "$f" .mp4)
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0:nk=1 "$f" | tr -d ',\n')
  ts=$(awk "BEGIN{printf \"%.2f\", ${dur:-1} * $at}")

  # Label burnt in, because a grid of eight unlabelled dark frames is unreviewable -
  # you can see which one you prefer and not which one it is.
  ffmpeg -nostdin -v error -y -ss "$ts" -i "$f" -vframes 1 \
    -vf "scale=1400:-2,drawtext=text='$name':fontcolor=white@0.92:fontsize=30:x=28:y=h-52:box=1:boxcolor=0x0D1826@0.78:boxborderw=12" \
    "$tmp/$name.png" 2>/dev/null || continue
  frames+=("$tmp/$name.png")
done

[ ${#frames[@]} -gt 0 ] || { echo "no clips found in $dir" >&2; exit 1; }

# Pad to a multiple of four with the floor colour so xstack always gets four inputs.
pad=$(( (4 - ${#frames[@]} % 4) % 4 ))
if [ "$pad" -gt 0 ]; then
  ref="${frames[0]}"
  w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0:nk=1 "$ref" | tr -d ',\n')
  h=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0:nk=1 "$ref" | tr -d ',\n')
  for i in $(seq 1 "$pad"); do
    ffmpeg -nostdin -v error -y -f lavfi -i "color=c=0x0D1826:s=${w}x${h}" -vframes 1 "$tmp/zz-pad-$i.png"
    frames+=("$tmp/zz-pad-$i.png")
  done
fi

n=0
sheet=1
batch=()
flush() {
  [ ${#batch[@]} -eq 4 ] || return 0
  local target="$out/sheet-$(printf '%02d' "$sheet").jpg"
  ffmpeg -nostdin -v error -y \
    -i "${batch[0]}" -i "${batch[1]}" -i "${batch[2]}" -i "${batch[3]}" \
    -filter_complex "[0][1][2][3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0,scale=1500:-2" \
    -q:v 4 "$target"
  echo "$target"
  sheet=$((sheet + 1))
  batch=()
}

for f in "${frames[@]}"; do
  batch+=("$f")
  n=$((n + 1))
  if [ ${#batch[@]} -eq 4 ]; then flush; fi
done
flush

echo
echo "$((n)) frames -> $((sheet - 1)) sheet(s) in $out"
