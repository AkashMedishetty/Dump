#!/usr/bin/env bash
#
# Renders every brochure-styled stage card, on every canvas it is registered for.
#
# The two countdowns are deliberately excluded from this batch. Their whole point
# is that the composition's length IS the break length, so a true 15-minute tea
# card is 27,000 frames and a 45-minute lunch card is 81,000 - hours of render
# each, and nothing about them changes between minute two and minute forty. They
# get short previews here and a separate overnight job for the real thing:
#
#   ./node_modules/.bin/remotion render Card-Tea-Wall out/cards/Card-Tea-Wall.mp4
#
# Idempotent: anything already rendered is skipped, so an interrupted run picks
# up where it stopped rather than starting the whole batch again.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

R=./node_modules/.bin/remotion
OUT=out/cards
mkdir -p "$OUT"

HELD="Card-Welcome Card-Inauguration Card-HallChange Card-Thanks Card-Housekeeping Card-Privacy"
SPEAKERS="Card-Speaker1 Card-Speaker2 Card-Speaker3 Card-Speaker4 Card-Speaker5"
NOWNEXT="Card-NowNext1 Card-NowNext2 Card-NowNext3 Card-NowNext4"

render () {
  local id="$1" extra="${2:-}"
  local dest="$OUT/$id.mp4"
  if [ -s "$dest" ]; then
    echo "skip  $id"
    return
  fi
  echo "render $id"
  # shellcheck disable=SC2086
  if $R render "$id" "$dest" $extra --log=error; then
    echo "  ok  $id"
  else
    echo "  FAIL $id"
    rm -f "$dest"
  fi
}

# Wall and Screen carry everything; the held cards also have a Tower cut.
for c in Card-Programme $SPEAKERS $NOWNEXT $HELD; do
  render "$c-Wall"
  render "$c-Screen"
done

for c in $HELD; do
  render "$c-Tower"
done

# Countdown previews only - the first 30 seconds, so the treatment can be judged
# without waiting on the full clock.
for c in Card-Tea Card-Lunch; do
  render "$c-Wall" "--frames=0-899"
  render "$c-Screen" "--frames=0-899"
done

echo
echo "done. $(find "$OUT" -name '*.mp4' | wc -l | tr -d ' ') files in $OUT"
du -sh "$OUT"
