# Film agents — shared contract ("It starts with a dot.")

Project root: `/Users/akash/CTX/Websites/TEMP-SCRAP/tgasicon2026-video`. Film code: `src/purplehat/film/`. Remotion composition
`PurpleHatDot45`: 1080×1920, 60 fps, 45 s (frame = seconds × 60). Real 3D: a raymarched SDF scene (`shaders.ts`) plus GPU
particles (`particles.ts`). Each frame accumulates 8 samples (lens DOF, motion blur, AA, glass dispersion), then bloom → AgX → vignette → grain.
The timeline (`timeline.ts`) is pure functions of time.

The bar: an Apple-keynote / studio product-launch film. Silky, one continuous camera, rich layered light, never washed out, never cheap.

## Acts (stage = uStage)
- 0–4 dot · 4–11 mark → phone (stage 0–1). DONE.
- 11–25 plaza (stage 2): the dome with projection mapping and crowd, then the stage (LED wall, truss) with the crowd. The show is 18–25.
- 25–32 **stage 3** Delegates: Conferences & PCO, then MICE. File `acts/s3-delegates.ts`.
- 32–39 **stage 4** Occasion: Corporate, then Weddings. File `acts/s4-occasion.ts`.
- 39–45 **stage 5** Home: everything swirls back into the dot; the v6 mark; "PurpleHat Events." wordmark; URL. File `acts/s5-home.ts`.

## Act module interface (`acts/types.ts`)
Each `acts/sN-*.ts` exports an `ActModule`. You only edit YOUR module. The core calls it.

GLSL `map` chunk (inserted before `map()`) must define:
- `vec2 mapSN(vec3 p)` → (distance, material)
- `vec3 floorSN(vec3 p)` → extra floor light (glow pools)
- `vec3 lightSN(vec3 p, vec3 n)` → extra light on surfaces

Helpers available in the `map` chunk: `hash, hash2, rot, sdRoundBox, rbox, opU, smin, sdRoundCone, sdCapsule, sdGlass, sdStage, sdTruss, sdCrowd, personAt, sdDome, domePlanes`. Constants: `DOTC, KEY, RIM, VRIM, PHONE_C, PLAZA_C, DOME_R`, and colours `LILAC, VIOLET, WARM, COOL`.

GLSL `shade` chunk (inserted before `shadeHit()`) must define:
- `vec3 shadeSN(vec3 p, vec3 rd, float m)`, called for material ids in your range: S3 20–29, S4 30–39, S5 40–49.

You may instead return core ids and get core shading:
- `M_CERAMIC 2`, `M_GOLD 3`, `M_PAPER 4`, `M_EMIT 5`, `M_ACCENT 6` (lilac), `M_VIOLET 7`, `M_INK 8`, `M_CROWD 11` (rim-lit silhouettes), `M_LED 12`, `M_BLACK 13`, `M_TRUSS 14`.

Available in the `shade` chunk: everything, including `calcNormal, softShadow, calcAO, env(ro, rd, lights), reflLookup, light(p, n, wrap), skyAmb, shadeSurface(p, rd, m), mark2D, ledWall, shadeStage, shadeCrowd, projection, screenUI`.

GLSL `particles` chunk must define `bool particlesSN(vec4 s, float t, out vec3 P, out vec3 col, out float amp, out float wsize)`:
- 60k particles, each with a random `s`.
- Return false (or amp 0) for unused ones.
- `wsize` is world size (0.007–0.03 typical). Keep amp modest: particles were twice "snow".

JS side:
- `cam: CamKey[]`: camera keys inside your time range (C1 Catmull-Rom).
- `titles: Cue[]`
- `params(t, a, b)`: fills your two vec4 uniforms. S3 → `uA3a/uA3b`, S4 → `uA4a/uA4b`, S5 → `uA5a/uA5b`. Declared in both shaders.
- `bound(t)`: `[x, y, z, r]`, the bounding sphere for marching.
- `focus(t)`: optional `[x, y, z]` focus point.

## Handoff states: be continuous across the boundary
- **25.0 (show → S3)**
  - The frame: the stage with the LED wall showing the v6 mark, the truss at y 5.3, and the crowd in front (5 rows, ±1.15 rad).
  - Camera: pos (0, 2.2, 8.4), aim (0, 2.4, 0), fov 34, aperture 0.04.
  - S3 starts by rendering `sdStage` / `sdTruss` / `sdCrowd` with the same uniforms (uShow.x = 1, uShow.y = 1, uPlaza.z = 1), then transforms them.
- **32.0 (S3 → S4)**
  - The frame: a globe of lilac points, radius 1.6, centre (0, 2.2, 0), slowly turning, a flight arc glowing, dark stage around.
  - Camera: pos (0, 2.4, 7.5), aim (0, 2.1, 0), fov 34, aperture 0.04.
- **39.0 (S4 → S5)**
  - The frame: a lit mandap of light centred at (0, 0, 0) with marigold garlands and diyas.
  - Camera: pos (0, 2.0, 8.0), aim (0, 1.6, 0), fov 34, aperture 0.04.
- **45.0 end**: the "PurpleHat Events." lockup, violet ground (v6 look, like `../launch/Home.tsx`).

## Style
- **Palette** (linear): VIOLET (0.102, 0.026, 0.791), LILAC (0.658, 0.571, 1.0), paper, gold, marigold only for weddings. Deep blacks.
- **Brightness:** emissive values roughly 0.5–2.5. Big bright areas wash out under bloom. Every frame needs contrast.
- **Titles:** `titles` go in the lower third, rendered by `Film.tsx`. Do not overlap your hero object with the title area (frame y > ~1230 px); aim the camera below the subject.
- **Pacing:** calm, ~3.5 s per service. Camera speed ≤ ~3 m/s.

## Verify (every change)
- Typecheck: `npx tsc --noEmit -p tsconfig.json`. GLSL errors do NOT show in tsc: always render stills.
- Stills (a global lock serialises GPU jobs across agents; waits are normal):
  `PUBLIC_DIR=public-film COMP=PurpleHatDot45 node /Users/akash/CTX/Websites/Purplehat/tools/directions/run-locked.mjs stillsD --min-mem=1000 --wait=900 --max=700 -- node scripts/purplehat-showreel/stills.mjs <frames>`
  Output: `out/purplehat/showreel/stills-PurpleHatDot45/fNNN.png`. A shader compile error shows in the log as a render failure: read `/tmp` logs.
- Sheet: `python3 /Users/akash/CTX/Websites/Purplehat/tools/directions/contact.py <out.jpg> <cols> 280 <pngs…>`
  - Check size with `sips -g pixelWidth -g pixelHeight` before reading; keep it < 2000 px.
  - Judge it honestly and fix the weakest thing.
- Do NOT render MP4s (the orchestrator does). Never use the default `public/` (1 GB copied per bundle filled the disk).

## Rules
- Edit only the files your brief names. No git. No sub-agents. No dev servers.
- Write files with the write tool; keep single writes under ~200 lines.
- Within your first 6 tool calls create `out/purplehat/film/agents/<your-name>.md` (plan + status). Update it every ~8 calls.
- At ~25 min stop building, make sure tsc is clean and stills render, and write the handoff.
- Final reply (≤ 12 lines): what you built, frame numbers checked, honest weaknesses, sheet path.
