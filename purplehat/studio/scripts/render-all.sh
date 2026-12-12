#!/usr/bin/env bash
#
# Renders every deliverable, ordered so that the output is watchable as early as
# possible rather than in a logical grouping.
#
# The order is the whole point of this script. A full pass is ~3 hours, so it will
# be reviewed while it is still running:
#
#   1. loops      seconds each. Animations on disk within a minute.
#   2. stingers   seconds each.
#   3. cards      48 PNG stills, fast.
#   4. slates     10s each.
#   5. films      the bulk: 45 compositions, ~56k frames, around two hours.
#   6. countdowns LAST, and deliberately. A real-time 5:00 countdown is 9,000
#                 frames and the 10:00 one is 18,000 - together they are longer to
#                 render than half the film set, and nobody needs to review a
#                 clock. They are correct by construction, so they go at the end.
#
# `--gl=angle` throughout: every plate carries WebGL effects and every shader
# transition is HTML-in-canvas. Under the software path they render black *and the
# render still succeeds*, so there is no error to notice.
set -uo pipefail
cd "$(dirname "$0")/.."

BIN=./node_modules/.bin/remotion
OUT=out
failed=()

run() { if ! "$@"; then failed+=("$*"); echo "!! FAILED: $*"; fi; }

# Alpha needs PNG frames: the global jpeg image format has no alpha channel and
# Remotion refuses the pairing rather than silently flattening it.
alpha_webm() {
  local comp="$1" out="$2"; shift 2
  run $BIN render "$comp" "$out" --codec=vp8 --pixel-format=yuva420p \
    --image-format=png --gl=angle --log=error "$@"
}

# GIF via ffmpeg, not --codec=gif: remotion.config.ts sets a global CRF for the
# films and the gif codec rejects CRF outright. Two-pass palettegen also produces a
# visibly better GIF - a gold gradient on a dark ground is exactly where a
# single-pass 256-colour quantiser bands.
gif_from() {
  ffmpeg -nostdin -v error -y -i "$1" \
    -filter_complex "fps=15,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle" \
    "$2"
}

FILMS=(
  SaveDate Celebrate Orations Consultants LiveSurgery Ethics Included
  Innovation Venue Invitation Residents Precision Programme Workshop Hyderabad
)
CARDS=(
  Card-Oration1 Card-Oration2 Card-Oration3 Card-Oration4 Card-Oration5
  Card-SaveTheDate Card-Theme Card-Orations Card-Workshop Card-Abstracts
  Card-Venue Card-City Card-Chairman Card-Day1 Card-Day2 Card-Day3
)
SLATES=(
  Slate-Welcome Slate-Workshop Slate-Inauguration Slate-Orations Slate-Break
  Slate-Lunch Slate-Quiz Slate-Banquet Slate-Valedictory Slate-ThankYou
)
LOWER_THIRDS=(
  LowerThird-Oration1 LowerThird-Oration2 LowerThird-Oration3
  LowerThird-Oration4 LowerThird-Oration5 LowerThird-Generic
)

# --- 1. loops ---------------------------------------------------------------
phase_loops() {
  mkdir -p "$OUT/assets/loops"
  for c in Loader-Arc Loader-Pulse Loader-Bar; do
    for s in Square Landscape; do
      grep -q "^$c-$s$" /tmp/comps.list || continue
      echo "=== $c-$s"
      run $BIN render "$c-$s" "$OUT/assets/loops/$c-$s.mp4" --gl=angle --log=error
      [ -s "$OUT/assets/loops/$c-$s.mp4" ] && gif_from "$OUT/assets/loops/$c-$s.mp4" "$OUT/assets/loops/$c-$s.gif"
      alpha_webm "$c-$s" "$OUT/assets/loops/$c-$s-alpha.webm" --props='{"transparent":true}'
    done
  done
}

# --- 2. stingers ------------------------------------------------------------
phase_stingers() {
  mkdir -p "$OUT/assets/stingers"
  for c in Stinger-Date Stinger-Logo; do
    for s in Landscape Portrait Square; do
      echo "=== $c-$s"
      run $BIN render "$c-$s" "$OUT/assets/stingers/$c-$s.mp4" --gl=angle --log=error
    done
  done
  for s in Landscape Portrait Square; do
    echo "=== Stinger-Logo-$s alpha"
    alpha_webm "Stinger-Logo-$s" "$OUT/assets/stingers/Stinger-Logo-$s-alpha.webm" \
      --props='{"transparent":true}'
  done
}

# --- 3. cards ---------------------------------------------------------------
phase_cards() {
  mkdir -p "$OUT/assets/cards"
  for c in "${CARDS[@]}"; do
    for s in Landscape Portrait Square; do
      echo "=== $c-$s"
      run $BIN still "$c-$s" "$OUT/assets/cards/$c-$s.png" --frame=0 --gl=angle --log=error
    done
  done
}

# --- 4. event day (except countdowns) ---------------------------------------
phase_eventday() {
  mkdir -p "$OUT/assets/eventday"
  for c in "${LOWER_THIRDS[@]}"; do
    echo "=== $c alpha"
    alpha_webm "$c-Landscape" "$OUT/assets/eventday/$c.webm"
  done
  for c in "${SLATES[@]}"; do
    for s in Landscape Square; do
      echo "=== $c-$s"
      run $BIN render "$c-$s" "$OUT/assets/eventday/$c-$s.mp4" --gl=angle --log=error
    done
  done
  for s in Landscape Square; do
    echo "=== Hall-Idle-$s"
    run $BIN render "Hall-Idle-$s" "$OUT/assets/eventday/Hall-Idle-$s.mp4" --gl=angle --log=error
  done
}

# --- 5. films ---------------------------------------------------------------
phase_films() {
  mkdir -p "$OUT/campaign"
  for f in "${FILMS[@]}"; do
    echo "=== FILM $f"
    run $BIN render "$f-Portrait" "$OUT/campaign/$f-portrait-1080x1920.mp4" --gl=angle --log=error
    run $BIN render "$f-Landscape" "$OUT/campaign/$f-landscape-1920x1080.mp4" --gl=angle --log=error
    run $BIN render "$f-Square" "$OUT/campaign/$f-square-1080x1080.mp4" --gl=angle --log=error
  done
}

# --- 6. countdowns ----------------------------------------------------------
phase_countdowns() {
  mkdir -p "$OUT/assets/eventday"
  for c in Countdown-5min Countdown-10min; do
    for s in Landscape Square; do
      grep -q "^$c-$s$" /tmp/comps.list || continue
      echo "=== $c-$s"
      run $BIN render "$c-$s" "$OUT/assets/eventday/$c-$s.mp4" --gl=angle --log=error
    done
  done
}

$BIN compositions 2>/dev/null | awk '{print $1}' > /tmp/comps.list

case "${1:-all}" in
  loops) phase_loops ;;
  stingers) phase_stingers ;;
  cards) phase_cards ;;
  eventday) phase_eventday ;;
  films) phase_films ;;
  countdowns) phase_countdowns ;;
  quick) phase_loops; phase_stingers; phase_cards ;;
  all)
    phase_loops; phase_stingers; phase_cards; phase_eventday
    phase_films; phase_countdowns ;;
  *) echo "unknown phase: $1" >&2; exit 2 ;;
esac

echo
if [ ${#failed[@]} -eq 0 ]; then
  echo "ALL RENDERS SUCCEEDED"
else
  echo "FAILED (${#failed[@]}):"; printf '  %s\n' "${failed[@]}"; exit 1
fi
