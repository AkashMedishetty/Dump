#!/usr/bin/env bash
#
# Renders the stage kit as video, from the isolated `src/explore.ts` entry.
#
#   scripts/render-stagekit.sh          everything, cheapest first
#   scripts/render-stagekit.sh dirs     the eight directions only
#   scripts/render-stagekit.sh live     reveal / standby / ticker / custom only
#
# ## Why a separate entry
#
# `render-campaign.sh` bundles `src/index.ts` once per film. Naming `src/explore.ts`
# here means the two never share a bundle, so this can be edited and re-run while a
# campaign render is in flight without touching it.
#
# ## Why --concurrency=2
#
# Remotion opens as many browser tabs as there are cores. Left alone, two concurrent
# renders fight for every core and both slow down; worse, on a 16GB machine the pair
# can hit memory pressure and a tab gets killed mid-render. Two tabs is enough to keep
# this useful and leaves the campaign render - which is the actual deliverable - with
# the majority of the machine.
#
# ## Why --gl=angle
#
# Every direction carries WebGL-backed effects and SVG filters. Under the software path
# they render black *and the render still succeeds*, so there is no error to notice.
set -uo pipefail
cd "$(dirname "$0")/.."

BIN=./node_modules/.bin/remotion
ENTRY=src/explore.ts
OUT=out/stagekit
CONC=2
failed=()

mkdir -p "$OUT"

run() {
  local comp="$1" out="$2"; shift 2
  echo "=== $(basename "$out")"
  if ! $BIN render "$ENTRY" "$comp" "$out" --gl=angle --concurrency=$CONC --log=error "$@"; then
    failed+=("$out")
    echo "!! FAILED: $out"
  fi
}

DIRECTIONS=(band panel diptych bleed duotone spotlight grid stack)

# The eight treatments, same copy in each, so the comparison is honest.
phase_dirs() {
  for d in "${DIRECTIONS[@]}"; do
    run Explore-Screen "$OUT/dir-$d-theme-screen.mp4" \
      --props="{\"direction\":\"$d\",\"content\":\"theme\"}"
  done
}

# One direction across all four content shapes, to prove a treatment survives real copy
# rather than only the one line it was designed against.
phase_contents() {
  for c in ambient theme speaker card; do
    run Explore-Screen "$OUT/content-$c-grid-screen.mp4" \
      --props="{\"direction\":\"grid\",\"content\":\"$c\"}"
  done
}

# The operable kit.
phase_live() {
  run Reveal-Screen "$OUT/reveal-screen.mp4"
  run Reveal-Tower "$OUT/reveal-tower.mp4"
  run Standby-Screen "$OUT/standby-grid-screen.mp4"
  run Standby-Screen "$OUT/standby-spotlight-screen.mp4" \
    --props='{"direction":"spotlight","headline":"Starting shortly"}'
  run Ticker-Screen "$OUT/ticker-screen.mp4"
  run Custom-Screen "$OUT/custom-hallchange-screen.mp4" \
    --props='{"direction":"band","kicker":"Session moved","headline":"Hall B","sub":"Live operative sessions continue after the break"}'
  run Custom-Screen "$OUT/custom-thanks-screen.mp4" \
    --props='{"direction":"duotone","kicker":"With thanks","headline":"Faculty & Committee"}'
}

# The wide wall, only for the shapes worth seeing at 32:9. Four times the pixels of the
# screen cut, so these are deliberately last and few.
phase_wall() {
  run Reveal-Wall "$OUT/reveal-wall.mp4"
  for d in band panel diptych stack; do
    run Explore-Wall "$OUT/dir-$d-theme-wall.mp4" \
      --props="{\"direction\":\"$d\",\"content\":\"theme\"}"
  done
  run Standby-Wall "$OUT/standby-wall.mp4"
  run Ticker-Wall "$OUT/ticker-wall.mp4"
}

case "${1:-all}" in
  dirs) phase_dirs ;;
  contents) phase_contents ;;
  live) phase_live ;;
  wall) phase_wall ;;
  all) phase_live; phase_dirs; phase_contents; phase_wall ;;
  *) echo "unknown phase: $1" >&2; exit 2 ;;
esac

echo
if [ ${#failed[@]} -eq 0 ]; then
  echo "ALL STAGEKIT RENDERS SUCCEEDED"
else
  echo "FAILED (${#failed[@]}):"; printf '  %s\n' "${failed[@]}"; exit 1
fi
