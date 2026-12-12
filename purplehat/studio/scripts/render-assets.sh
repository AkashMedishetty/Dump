#!/usr/bin/env bash
#
# Renders the non-film assets. Each class needs a different container, which is the
# whole reason this is separate from render-campaign.sh.
#
#   scripts/render-assets.sh cards     PNG stills, three shapes each
#   scripts/render-assets.sh loops     GIF + WebM-with-alpha, seamless
#   scripts/render-assets.sh stingers  h264 + WebM-with-alpha
#   scripts/render-assets.sh eventday  h264; lower thirds get alpha WebM
#   scripts/render-assets.sh sample    one of each, for verification
#
# ## Formats, and why
#
# GIF for the loaders, because an email signature and a WhatsApp preview will play
# nothing else inline. NOT via `--codec=gif`: remotion.config.ts sets a global CRF
# for the films, the gif codec rejects CRF outright, and there is no CLI flag to
# unset it. So GIFs are made from an mp4 with ffmpeg's two-pass palettegen, which
# also produces a visibly better GIF than any single-pass encoder - a gold arc on a
# dark ground is exactly the case where a generic 256-colour quantiser bands.
#
# WebM with `--pixel-format=yuva420p` for anything that must sit on an unknown
# background: the website loaders over whatever colour the page is, and the lower
# thirds keyed over a live camera feed. h264 cannot carry alpha at all, so this is
# not a preference.
#
# Alpha also requires `--image-format=png`. The config sets jpeg globally for the
# films, jpeg has no alpha channel, and Remotion refuses the combination rather than
# silently flattening it.
#
# PNG for the cards. They are posts, not video.
#
# `--gl=angle` throughout: every plate carries WebGL effects, and under the software
# path they render black *and the render still succeeds*.
set -uo pipefail
cd "$(dirname "$0")/.."

OUT=out/assets
BIN=./node_modules/.bin/remotion
failed=()

note() { echo "=== $*"; }

# Alpha webm. `--image-format=png` is mandatory: the global jpeg image format has
# no alpha channel and Remotion rejects the pairing.
alpha_webm() {
  local comp="$1" out="$2"; shift 2
  fail_check $BIN render "$comp" "$out" \
    --codec=vp8 --pixel-format=yuva420p --image-format=png \
    --gl=angle --log=error "$@"
}

# High-quality GIF from an mp4, two-pass palette.
gif_from() {
  local src="$1" out="$2"
  ffmpeg -nostdin -v error -y -i "$src" \
    -filter_complex "fps=15,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle" \
    "$out"
}

fail_check() { if ! "$@"; then failed+=("$*"); echo "!! FAILED: $*"; fi; }

# --- ids, kept in step with src/tgasicon/social/registry.tsx -----------------
CARDS=(
  Card-Oration1 Card-Oration2 Card-Oration3 Card-Oration4 Card-Oration5
  Card-SaveTheDate Card-Theme Card-Orations Card-Workshop Card-Abstracts
  Card-Venue Card-City Card-Chairman Card-Day1 Card-Day2 Card-Day3
)
LOOPS=(Loader-Arc Loader-Pulse Loader-Bar)
STINGERS=(Stinger-Date Stinger-Logo)
LOWER_THIRDS=(
  LowerThird-Oration1 LowerThird-Oration2 LowerThird-Oration3
  LowerThird-Oration4 LowerThird-Oration5 LowerThird-Generic
)
SLATES=(
  Slate-Welcome Slate-Workshop Slate-Inauguration Slate-Orations Slate-Break
  Slate-Lunch Slate-Quiz Slate-Banquet Slate-Valedictory Slate-ThankYou
)

render_cards() {
  mkdir -p "$OUT/cards"
  for c in "${CARDS[@]}"; do
    for s in Landscape Portrait Square; do
      note "$c-$s"
      fail_check $BIN still "$c-$s" "$OUT/cards/$c-$s.png" --frame=0 --gl=angle --log=error
    done
  done
}

render_loops() {
  mkdir -p "$OUT/loops"
  for c in "${LOOPS[@]}"; do
    # Loader-Bar is the only one registered in landscape as well as square.
    for s in Square Landscape; do
      $BIN compositions 2>/dev/null | grep -q "^$c-$s " || continue
      note "$c-$s gif"
      fail_check $BIN render "$c-$s" "$OUT/loops/$c-$s.mp4" --gl=angle --log=error
      gif_from "$OUT/loops/$c-$s.mp4" "$OUT/loops/$c-$s.gif"
      note "$c-$s webm alpha"
      alpha_webm "$c-$s" "$OUT/loops/$c-$s.webm" --props='{"transparent":true}'
    done
  done
}

render_stingers() {
  mkdir -p "$OUT/stingers"
  for c in "${STINGERS[@]}"; do
    for s in Landscape Portrait Square; do
      note "$c-$s"
      fail_check $BIN render "$c-$s" "$OUT/stingers/$c-$s.mp4" --gl=angle --log=error
    done
  done
  # The logo resolve is the one worth having with alpha, for overlaying on footage.
  for s in Landscape Portrait Square; do
    note "Stinger-Logo-$s webm alpha"
    alpha_webm "Stinger-Logo-$s" "$OUT/stingers/Stinger-Logo-$s.webm" \
      --props='{"transparent":true}'
  done
}

render_eventday() {
  mkdir -p "$OUT/eventday"
  # Lower thirds: alpha only. There is no use for one on a black background.
  for c in "${LOWER_THIRDS[@]}"; do
    note "$c webm alpha"
    alpha_webm "$c-Landscape" "$OUT/eventday/$c.webm"
  done
  for c in "${SLATES[@]}"; do
    for s in Landscape Square; do
      note "$c-$s"
      fail_check $BIN render "$c-$s" "$OUT/eventday/$c-$s.mp4" --gl=angle --log=error
    done
  done
  for c in Hall-Idle Countdown-5min; do
    for s in Landscape Square; do
      note "$c-$s"
      fail_check $BIN render "$c-$s" "$OUT/eventday/$c-$s.mp4" --gl=angle --log=error
    done
  done
  note "Countdown-10min-Landscape"
  fail_check $BIN render Countdown-10min-Landscape \
    "$OUT/eventday/Countdown-10min-Landscape.mp4" --gl=angle --log=error
}

# One of every class and format, to prove the pipeline before committing hours.
render_sample() {
  mkdir -p "$OUT/sample"
  note "card, three shapes"
  for s in Landscape Portrait Square; do
    fail_check $BIN still "Card-Oration1-$s" "$OUT/sample/Card-Oration1-$s.png" \
      --frame=0 --gl=angle --log=error
  done
  note "loop as gif"
  fail_check $BIN render Loader-Arc-Square "$OUT/sample/Loader-Arc.mp4" \
    --gl=angle --log=error
  gif_from "$OUT/sample/Loader-Arc.mp4" "$OUT/sample/Loader-Arc.gif"
  note "loop as webm alpha"
  alpha_webm Loader-Arc-Square "$OUT/sample/Loader-Arc.webm" \
    --props='{"transparent":true}'
  note "stinger"
  fail_check $BIN render Stinger-Logo-Square "$OUT/sample/Stinger-Logo.mp4" \
    --gl=angle --log=error
  note "lower third, alpha"
  alpha_webm LowerThird-Oration3-Landscape "$OUT/sample/LowerThird-Oration3.webm"
  note "slate"
  fail_check $BIN render Slate-Welcome-Square "$OUT/sample/Slate-Welcome.mp4" \
    --gl=angle --log=error
  note "square film still"
  fail_check $BIN still Orations-Square "$OUT/sample/Orations-Square-330.png" \
    --frame=330 --gl=angle --log=error
}

case "${1:-sample}" in
  cards) render_cards ;;
  loops) render_loops ;;
  stingers) render_stingers ;;
  eventday) render_eventday ;;
  sample) render_sample ;;
  all) render_cards; render_loops; render_stingers; render_eventday ;;
  *) echo "unknown target: $1" >&2; exit 2 ;;
esac

echo
if [ ${#failed[@]} -eq 0 ]; then
  echo "all renders succeeded"
else
  echo "FAILED (${#failed[@]}):"
  printf '  %s\n' "${failed[@]}"
  exit 1
fi
