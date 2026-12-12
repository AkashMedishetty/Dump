#!/usr/bin/env bash
#
# Measures whether a stage loop is actually seamless.
#
# Usage: scripts/loop-check.sh [dir]     (default out/stagekit)
#
# ## Why this needs measuring
#
# A stage loop plays for hours. If the last frame does not hand over cleanly to the
# first, the wall visibly hitches once per cycle - and it is the one defect nobody
# notices while reviewing a twenty-second file, because you have to watch the join. The
# whole motion system in `explore.tsx` is built to make this impossible: full-cosine
# breathes, translations by exactly one pattern period, sines for pulses. This is the
# check that the intent survived the implementation.
#
# ## Method
#
# Extract the first frame and the last frame, difference them, and take the mean
# luminance of the result. A perfect loop differences to near zero. The threshold is
# deliberately not zero: h264 is lossy, so even identical source frames come back a
# point or two apart after encoding.
#
#   under 2    seamless
#   2 to 6     a soft seam - likely a slow drift that does not quite close
#   over 6     a visible jump
#
# A second number is reported for context: the mean difference between the first frame
# and the *middle* frame. If the loop-join difference is low only because nothing moves
# at all, that figure will be low too, and the file is seamless but inert.
set -uo pipefail
cd "$(dirname "$0")/.."

dir="${1:-out/stagekit}"
bad=0
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# Mean luma of the absolute difference between two stills.
diff_mean() {
  ffmpeg -nostdin -v error -i "$1" -i "$2" \
    -filter_complex "[0][1]blend=all_mode=difference,signalstats,metadata=print:file=-" \
    -f null - 2>/dev/null \
    | awk -F= '/YAVG/{print $2; exit}'
}

printf "%-42s %6s %6s  %s\n" FILE JOIN MOTION VERDICT
for f in "$dir"/*.mp4; do
  [ -e "$f" ] || continue

  n=$(ffprobe -v error -select_streams v:0 -count_frames \
        -show_entries stream=nb_read_frames -of csv=p=0:nk=1 "$f" | tr -d ',\n')
  [ -n "$n" ] && [ "$n" -gt 2 ] || { echo "$(basename "$f")  unreadable"; continue; }

  last=$((n - 1))
  mid=$((n / 2))

  ffmpeg -nostdin -v error -y -i "$f" -vf "select=eq(n\,0)" -vframes 1 "$tmp/a.png"
  ffmpeg -nostdin -v error -y -i "$f" -vf "select=eq(n\,$last)" -vframes 1 "$tmp/b.png"
  ffmpeg -nostdin -v error -y -i "$f" -vf "select=eq(n\,$mid)" -vframes 1 "$tmp/c.png"

  join=$(diff_mean "$tmp/a.png" "$tmp/b.png")
  motion=$(diff_mean "$tmp/a.png" "$tmp/c.png")
  join=${join:-0}
  motion=${motion:-0}

  verdict=seamless
  awk "BEGIN{exit !($join > 2)}"  && verdict="soft seam"
  awk "BEGIN{exit !($join > 6)}"  && { verdict="VISIBLE JUMP"; bad=$((bad + 1)); }
  awk "BEGIN{exit !($motion < 1)}" && verdict="$verdict / INERT"

  printf "%-42s %6.2f %6.2f  %s\n" "$(basename "$f")" "$join" "$motion" "$verdict"
done

echo
if [ "$bad" -eq 0 ]; then echo "no visible loop jumps"; else
  echo "$bad file(s) jump at the loop point"; exit 1; fi
