#!/usr/bin/env bash
#
# Renders the campaign: fifteen films, two orientations each, thirty files.
#
#   scripts/render-campaign.sh check   every frame at 1/5 scale, to prove nothing throws
#   scripts/render-campaign.sh         full resolution into out/campaign/
#   scripts/render-campaign.sh <Film>  one film, both orientations, full resolution
#
# The long film (`Promo-*`) is deliberately not in this list. It is finished and
# delivered as out/FINAL-*.mp4.
#
# ## Why there is a check phase
#
# Remotion validates effect parameters at draw time, so a value out of range
# throws on the frames where it is actually out of range and nowhere else. The
# `shine` progress bug survived seven sampled stills per film and failed on the
# eighth; the `dreamyZoom` scale bug never threw at all and simply blew four
# frames to pure white. Only a pass that touches every frame finds the first
# class, and only measuring the output finds the second.
#
# At 1/5 scale that pass costs about a sixth of a full render, which is cheap
# insurance against discovering a fault ninety minutes into the real one.
#
# ## Why --gl=angle
#
# Every film here is WebGL: the transitions are HTML-in-canvas shader
# presentations and every plate carries GPU effects. Under the software path those
# render black *and the render still succeeds*, so there is no error to notice.
# It is set in remotion.config.ts too; passed here as well so the script is
# correct on its own.
set -uo pipefail

cd "$(dirname "$0")/.."

# Shortest first, deliberately.
#
# The full set is around twenty thousand frames and takes well over an hour, so
# the render is going to be watched while it is still running. Ascending duration
# puts the most finished files on disk soonest - ten of the fifteen are done
# before the two longest have started - which makes a partial render genuinely
# reviewable instead of being three files and a wait.
#
# The posting order is a different thing and lives in films/registry.ts.
FILMS=(
  SaveDate Celebrate Orations Consultants LiveSurgery Ethics Included
  Innovation Venue Invitation Residents Precision Programme Workshop Hyderabad
)

mode="${1:-full}"
failed=()

run() {
  local comp="$1"; shift
  if ! ./node_modules/.bin/remotion render "$comp" "$@" --gl=angle --log=error; then
    failed+=("$comp")
    echo "!! FAILED: $comp"
  fi
}

if [ "$mode" = "check" ]; then
  mkdir -p out/check
  for film in "${FILMS[@]}"; do
    for o in Landscape Portrait; do
      echo "=== check $film-$o"
      run "$film-$o" "out/check/$film-$o.mp4" --scale=0.2
    done
  done
else
  output_dir="${OUT_DIR:-out/campaign}"
  mkdir -p "$output_dir"
  # A single film name renders just that one.
  if [ "$mode" != "full" ]; then FILMS=("$mode"); fi
  for film in "${FILMS[@]}"; do
    echo "=== $film"
    run "$film-Landscape" "$output_dir/$film-landscape-1920x1080.mp4"
    run "$film-Portrait" "$output_dir/$film-portrait-1080x1920.mp4"
  done
fi

echo
if [ ${#failed[@]} -eq 0 ]; then
  echo "all renders succeeded"
else
  echo "FAILED (${#failed[@]}): ${failed[*]}"
  exit 1
fi
