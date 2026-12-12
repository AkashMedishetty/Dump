#!/usr/bin/env bash
# Downloads free Pexels stock footage and transcodes it into lean landscape +
# portrait proxies for the TGASICON 2026 Remotion project.
#
# Source: Pexels (https://www.pexels.com) - free to use, no attribution required.
# Every clip below is registered in src/tgasicon/assets.ts by its SLOT name, so
# swapping in licensed footage later means dropping a file with the same name.
#
# Usage: bash scripts/fetch-footage.sh
set -uo pipefail

UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
OUT="public/footage"
RAW=".footage-cache"
LOG="$OUT/SOURCES.txt"
CLIP_SECONDS=12

mkdir -p "$OUT" "$RAW"

# slot|pexels_id|description
CLIPS=$(cat <<'EOF'
hyd-charminar-aerial|29719766|Stunning aerial view of Charminar, Hyderabad
hyd-charminar-golden|29719765|Aerial view of Charminar in Hyderabad, India
hyd-charminar-night|20031164|Charminar night street, Hyderabad
hyd-charminar-close|14590277|Charminar mosque, India
hyd-buddha-lake|32964644|Buddha statue overlooking Hussain Sagar lake
hyd-buddha-statue|32693549|Buddha statue at Hussain Sagar, Hyderabad
hyd-street-life|35758005|Bustling street scene in Hyderabad, India
hyd-metro|18468851|Metro train
hyd-city-aerial|31627578|Aerial view of urban cityscape with dense housing
hyd-skyline-modern|30704433|Aerial urban cityscape with distant skyscrapers
hyd-secretariat|28721410|Aerial - Ambedkar statue fronting the new Telangana Secretariat, Tank Bund
hyd-secretariat-tight|28721413|Aerial - tight on statue torso; Secretariat dome clearest of the two
hyd-secretariat-orbit|28721412|Aerial - Ambedkar statue orbit, Secretariat behind
hyd-secretariat-hero|28721411|Majestic Ambedkar statue drone view, Hyderabad
hyd-tankbund-dusk|28524639|Hyderabad lakefront, city skyline seen across the water
hyd-tankbund-walkway|28524647|Lit lakeside walkway at dusk, Hyderabad
hyd-tankbund-bridge|28524638|Hyderabad lake with bridge and lakeside building
hyd-findistrict-towers|36000576|Aerial - dense cluster of glass towers
hyd-findistrict-skyline|31627579|Aerial - skyline of high-rise towers
hyd-findistrict-modern|37655190|Aerial - modern Indian cityscape, mid-rise to high-rise
hyd-gachibowli-skyline|37655056|Aerial - modern urban Indian skyline
hyd-techpark|17504770|Aerial - IT building in a tech park
hyd-night-skyline|30508009|Aerial night - city traffic and lit skyline
surg-or-team|7584601|People doing surgery in operating room
surg-team-wide|29671801|Surgical team in operating room scene
surg-theatre|35107836|Professional surgical team in operation theatre
surg-instruments|7585005|Medical tools in operating room
surg-hands-needle|16284706|Person in blue surgical clothes holding a needle
surg-equipment|7584469|A surgeon holding medical equipment
EOF
)

printf 'TGASICON 2026 promo - stock footage sources\n' > "$LOG"
printf 'All clips from Pexels (https://www.pexels.com) - free to use, no attribution required.\n' >> "$LOG"
printf 'Fetched: %s\n\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" >> "$LOG"

ok=0
fail=0

while IFS='|' read -r slot id desc; do
  [ -z "${slot:-}" ] && continue

  land="$OUT/$slot.mp4"
  port="$OUT/$slot-p.mp4"

  if [ -s "$land" ] && [ -s "$port" ]; then
    echo "[skip] $slot already built"
    ok=$((ok + 1))
    printf '%-24s https://www.pexels.com/video/%s/  %s\n' "$slot" "$id" "$desc" >> "$LOG"
    continue
  fi

  master="$RAW/$id.mp4"
  if [ ! -s "$master" ]; then
    echo "[get ] $slot (pexels $id)"
    if ! curl -sL --fail --max-time 900 -A "$UA" \
      "https://www.pexels.com/download/video/$id/" -o "$master"; then
      echo "[FAIL] download $slot ($id)"
      rm -f "$master"
      fail=$((fail + 1))
      continue
    fi
  else
    echo "[cache] $slot master present"
  fi

  # Landscape 1920x1080 proxy: scale to cover, centre-crop, drop audio.
  if ! ffmpeg -nostdin -v error -y -i "$master" -t "$CLIP_SECONDS" \
    -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30" \
    -an -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -movflags +faststart \
    "$land"; then
    echo "[FAIL] landscape transcode $slot"
    fail=$((fail + 1))
    continue
  fi

  # Portrait 1080x1920 proxy: centre-crop from the same master.
  if ! ffmpeg -nostdin -v error -y -i "$master" -t "$CLIP_SECONDS" \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
    -an -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -movflags +faststart \
    "$port"; then
    echo "[FAIL] portrait transcode $slot"
    fail=$((fail + 1))
    continue
  fi

  rm -f "$master"
  echo "[done] $slot -> $(du -h "$land" | cut -f1) / $(du -h "$port" | cut -f1)"
  printf '%-24s https://www.pexels.com/video/%s/  %s\n' "$slot" "$id" "$desc" >> "$LOG"
  ok=$((ok + 1))
done <<< "$CLIPS"

rmdir "$RAW" 2>/dev/null

echo
echo "=========================================="
echo "built: $ok   failed: $fail"
echo "=========================================="
ls -la "$OUT"
