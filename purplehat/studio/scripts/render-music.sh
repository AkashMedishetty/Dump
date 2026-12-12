#!/usr/bin/env bash
#
# Renders every film and the Promo against the new music, landscape + portrait.
#
# Idempotent by design: anything already present and non-empty is skipped, so an
# interrupted run resumes rather than restarting. Nothing is ever deleted here -
# to force a re-render, remove the specific file by hand.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

R=./node_modules/.bin/remotion
OUT=out/music-v2
mkdir -p "$OUT"

FILMS="Precision SaveDate Workshop Hyderabad Residents Venue LiveSurgery Consultants Celebrate Orations Innovation Included Ethics Programme Invitation"

render () {
  local id="$1" dest="$OUT/$1.mp4"
  if [ -s "$dest" ]; then echo "skip   $id"; return; fi
  echo "render $id"
  if $R render "$id" "$dest" --log=error; then
    echo "  ok   $id"
  else
    echo "  FAIL $id"
    rm -f "$dest"
  fi
}

# Portrait first: it is the cut that actually gets watched.
for f in $FILMS; do render "$f-Portrait"; done
for f in $FILMS; do render "$f-Landscape"; done
render "Promo-Landscape"
render "Promo-Portrait"

echo
echo "done. $(find "$OUT" -name '*.mp4' | wc -l | tr -d ' ') files"
du -sh "$OUT"
