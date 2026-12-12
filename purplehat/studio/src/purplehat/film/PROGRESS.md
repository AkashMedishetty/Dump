# PurpleHat — "It starts with a dot." · plan + progress

The book is the floor, not the concept. Goal: studio launch-film level. Many visual systems melting into each other; complex, beautiful, slower.

## How it is made (real 3D, frame-exact)
- Remotion composition `PurpleHatDot45` hosts a three.js WebGL2 canvas. Code lives in `src/purplehat/film/`.
  - `shaders.ts`: raymarch scene.
  - `renderer.ts`: 8-sample accumulation, post chain, `shot(t)`.
  - `Film.tsx`: the composition.
- Forms are raymarched signed-distance scenes, so shapes melt into each other with smooth unions: glass, glossy ceramic, gold, paper and emissive light.
- Hundreds of thousands of GPU particles, each position an analytic function of time, so every frame is deterministic.
- Volumetric light (beams, haze).
- 8 sub-frame samples per frame: real lens depth of field plus motion blur. Then bloom, AgX tone, grain, vignette (postprocessing 6.39.5).
- 1080×1920, 60 fps, 45 s (2700 frames). One continuous camera, never a cut.
- Palette: stage black #0B0816, violet #5A2DE6 light, lilac #D4C7FF, paper #F4F1EC, gold. Marigold only for weddings.
- Type: the v6 system (Avenir Next) as clean overlays, name + one line of real scope, arriving line by line.

## Acts
| s | act | the dot becomes |
|---|---|---|
| 0–4 | Hook | One lilac point of light swells into a liquid-glass dot, surface rippling, light bending through it. "It starts with a dot." |
| 4–11 | Identity | **Design & branding**: the dot cleaves into the v6 four-petal mark in glossy ceramic; brand cards orbit. It then shrinks to an app icon on a glass phone whose UI builds from light (**Websites, apps & software**). |
| 11–18 | Crowd | The glass shatters into particles that land as a crowd around a pavilion (**Brand activations**). The pavilion wall comes alive with projection-mapped light (**Experiential tech**). |
| 18–25 | Show | The wall rises into an LED wall on a stage, truss drops, beams cut haze (**Production**). A ribbon of light threads the cues and fires each light on its cue (**Event management**). |
| 25–32 | Delegates | The stage becomes a hall filling with delegates as badges fly (**Conferences & PCO**). Its lights lift off onto a globe, with flight arcs HYD → PNQ (**MICE**). |
| 32–39 | Occasion | The globe condenses into a gold award under a spotlight, with confetti (**Corporate**). The confetti turns to marigold petals that string into garlands on a mandap of light, diyas glowing (**Weddings**). |
| 39–45 | Home | Everything swirls back into the dot. The v6 mark blooms, then "PurpleHat Events." with the dot landing as the full stop, and the URL. |

## Steps (ONE per cycle: small, then tick + log)
- [x] 1 Renderer core: Remotion canvas + three.js, fullscreen raymarch, 8-sample accumulation (time + lens jitter), post chain. Test: a glass sphere on a stage. tsc + 2 stills.
- [x] 2 Materials + light: glass, ceramic, gold, paper, emissive; key/rim/area lights; soft shadows; AO; haze. Hook stills.
- [x] 2b Polish, from the step-2 frames:
  - Glass shows concentric rings: interior march hits its iteration cap. Use the analytic sphere exit for the dot.
  - The dot's floor reflection is a flat lilac disc. Make it see-through (env behind × absorption).
  - Softboxes are visible to the camera as white slabs. Show emitters only in reflections and refractions, not to primary rays.
  - The haze beam is invisible. Raise density to ~0.06 and widen the cone.
  - Gold reads brown. Add a large warm overhead softbox, reflections only.
  - Floor reflectance ×0.7.
- [x] 3 Particle layer: analytic morphing particles composited against raymarch depth, DOF-sized sprites.
- [x] 4 Act Identity + hook motion → render LOOK TEST 0–11 s → file_send to the user (split into 4a–4d)
  - [x] 4a Timeline (`timeline.ts`: C1 camera keys, sceneAt, TITLES), hook choreography, v6-style title overlay, fade-in, deeper blacks
  - [x] 4b Design & branding (4–7.5 s): the dot cleaves into the v6 four-petal mark (ceramic, one lilac petal); paper brand cards orbit. Title.
  - [x] 4c Websites & apps (7.5–11 s): the mark shrinks into an app icon on a glass phone; UI builds from light. Title.
  - [x] 4c2 Polish before the render, from the 4c frames:
    - Dust reads as snow in the close shots (the key beam sits between camera and phone). Make haze/dust per act (~0.015 from 7.5 s) and fade motes closer than ~3 m to the lens.
    - The image is milky. Deepen the far-floor horizon band and the phone body; lower haze in close shots.
    - UI is flat: truer black screen, less blown hero card, a subtle gradient + glass sheen, brighter scan line.
    - Framing: the phone's bottom sits under the title. Aim the camera lower (target y ~0.9–0.95) so the phone rides higher.
    - Cards flying out and the growing slab overlap the icon at ~8.0 s. Start the phone at 7.9 s, after the icon has shrunk.
  - [x] 4d Render 0–11 s (660 frames), pull frames from the MP4, fix, file_send the LOOK TEST
- [x] 5 Act Crowd (split into 5a–5c)
  - [x] 5a Plaza stage: faceted geodesic dome pavilion (4 rings of planes, hollow, arched door, seams) rises out of the floor; facet projection pattern; crane-reveal and orbit camera 11–18 s; two titles
  - [x] 5a2 Restyle, from the 5a frames:
    - The dome reads as a grey igloo and the projection blows out to a white blob. Make the dome dark satin (alb ~0.05, glossy) so the projection defines it.
    - Projection sequence: seams light first as lilac outline mapping, then facet colour waves (fill ~1.2–1.8), then one white sweep. High contrast, no wash.
    - The floor's warm door pool is milky: 60 → ~18, tighter.
    - The close cams fill the frame: 16.4 → (6.5, 2.6, 9.8) aim (0, 1.6, 0); 18.0 → (-4.2, 2.2, 9.0) aim (0, 1.5, 0).
  - [x] 5b The phone's glass shatters into light particles that fall and land as a crowd of light-people (clusters) around the dome; they cheer and flash phones; tinted by the projection. This fills the empty 11.2–12.2 s transition.
  - [x] 5b2 The crowd as SOLID people. Two passes proved point-cloud people never read at this distance; they turn into speckle noise under the titles.
  - [x] 5b3 Fixes from the solid-crowd frames (the silhouettes read, and 15.8 s already looks right):
    - The camera sits too close to the crowd: people 5 m away fill half the frame.
      - Rows: 5 at 3.8–7.0 m, not 7.
      - Crane higher so it looks down over the heads: 12.6 → (0.8, 6.2, 15.5); 14.6 → (8.5, 5.6, 12.5); 16.4 → (6.8, 3.4, 11.5); 18.0 → (-4.6, 3.0, 11.0). Aim y ~1.2.
    - Rim reads as outline rings round whole silhouettes. Make it normal-facing-the-dome only: `pow(1-cv,3) * smoothstep(-0.2, 0.6, dot(n, toDome))`.
    - Shards at 12.6 s are a snowstorm. In stage 2 only ~25% of particles fly (the rest are hidden, phone lights excepted), smaller.
    - Build the crowd in the raymarcher by domain repetition on the front arc (rows 3.8–8.6 m, ±2 rad, 0.7 m apart). Each cell is a capsule body + head sphere with per-cell height and sway, and arms up on the beat for ~⅓.
    - Material: black silhouettes rim-lit by the dome (projection colour) and the warm door. The crowd rises out of the floor as the shards land, so the particles finish their flight into people and fade on landing.
    - Also: the doorway interior still reads as a flat grey arch in the close shots. Darken it (0.08–0.25 WARM) with a warm pool low in the back.
  - [x] 5c Stills review + polish of the whole act
- [ ] 6 Act Show
- [ ] 7 Act Delegates
- [ ] 8 Act Occasion
- [ ] 9 Act Home (v6 in 3D + wordmark)
- [ ] 10 Type overlays + camera polish, pacing check
- [ ] 11 Score (slower, cinematic, synced; code-made)
- [ ] 12 Full render, review frames from the MP4, fix
- [ ] 13 Deliver MP4 + silent + cover, then autonudge_stop

## Rules for each cycle
- ≤ 8 tool calls. Verify: `npx tsc --noEmit -p tsconfig.json`.
- Stills: `PUBLIC_DIR=public-film COMP=PurpleHatDot45 node /Users/akash/CTX/Websites/Purplehat/tools/directions/run-locked.mjs stillsD --min-mem=1000 --wait=300 --max=700 -- node scripts/purplehat-showreel/stills.mjs <frames>`.
  Output goes to `out/purplehat/showreel/stills-PurpleHatDot45/fNNN.png`.
- Contact sheet: `python3 /Users/akash/CTX/Websites/Purplehat/tools/directions/contact.py`, kept < 2000 px (check with sips before reading).
- Write files with the write tool, show diff blocks, no git.

## Log
- 30 Sep: pivot from the book film. The user wants beyond the book in concept and execution.
- Step 1 done:
  - Real GPU raymarch works in Remotion: 3 stills including the bundle take 12 s.
  - DOF, refraction, caustic and tinted glass shadow all render.
  - tsc is clean after adding @types/three 0.185.4 (pinned) and deleting the unused `engine/` copy.
  - Next: step 2.
- Step 2 done:
  - Material system (glass with spectral dispersion, ceramic, gold, paper, emissive), dark mirror stage, out-of-focus far lamps (real depth), volumetric key beam, AO.
  - Lab composition `PurpleHatDotLab` for material tests. tsc clean; 4 stills in 19 s.
  - Next: 2b polish.
- 2b done:
  - Fixed: glass rings (exact exit), see-through floor reflection, light slabs hidden from the camera.
  - At 0.06 the haze greyed the blacks. The beam is now narrower, falls off with distance, and density is 0.04; step 3's stills must confirm the blacks are back.
  - Gold is still bronze, to be fixed with the Corporate spotlight.
  - Next: step 3.
- Step 3 done:
  - `particles.ts`: 60k GPU particles drawn per sample with the same thin-lens camera and linear depth (z/100) as the raymarch, so the glass and floor occlude them and they get DOF/blur.
  - Dust shows only in the key beam; about 1.8k lilac sparks orbit the dot. The first pass was too dense ("snow"), so they were cut down.
  - Blacks are back after the haze retune. The image is still a little violet-grey overall, so step 4 grades deeper blacks.
  - Next: step 4, Identity + hook motion + look test.
- 4a done:
  - Hook: the point of light fades in, then swells into the dot while the camera pushes in on C1 keys. "It starts with a dot." rises and leaves glyph by glyph. Blacks are deeper.
  - The title overlapped the dot's lower edge, so the camera now aims below the dot; confirm in 4b's stills.
  - Next: 4b.
- 4b done:
  - The v6 mark in real 3D. The glass dot cleaves into quarters that flatten into tiles and turn from glass to ceramic; outer corners round, the mark turns 45°, inner corners round into petals. Four palette cards orbit.
  - Fixed after the frames: the accent petal wasn't lilac, and the white ceramic blew out (albedo 0.78, accent more saturated).
  - Carry into 4c:
    - The floor reflection of the white mark is too bright under the title: drop reflectance to ~0.45 while the mark is up.
    - Add a soft dark scrim behind the lower-third titles.
    - Exits leave a stray "." fleck: make them faster (0.35 s, less stagger).
  - Next: 4c.
- 4c done:
  - The mark shrinks onto a black-glass phone as its app icon while the phone grows from a line of light. A light scan builds the UI (hero card, text, chips, a pulsing lilac button).
  - Also in: soft dark title scrim, faster title exits, softer floor mirror.
  - Frames showed snow-like dust, a milky image, flat UI, and the title over the phone's bottom. All listed in 4c2.
  - Next: 4c2.
- 4c2 done:
  - The phone rides above the title, the screen is calmer and truer black, the phone body is darker, and the far floor band is dimmer.
  - Dust now falls off with haze³, so it's gone in the close shots. Confirm in 4d.
  - Disk hit 0.5 GB free: every stills run copied the ~1 GB `public/` into a temp bundle (13 GB of old bundles, now deleted). `stills.mjs` now takes `PUBLIC_DIR` and deletes its bundle when done.
  - ALWAYS pass `PUBLIC_DIR=public-film` for stills and `--public-dir=public-film` for renders; `public-film/` holds only the score.
  - Next: 4d, render the look test.
- 4d done:
  - Look test sent: `out/purplehat/film/PurpleHat_Dot_LookTest_0-11s_1080x1920_60fps.mp4`, 31 MB.
  - Render: 660 frames in ~240 s (0.36 s/frame at concurrency 2), so the full 2700 frames take about 16 min.
  - Encode: CRF 16 grain is incompressible (248 MB per 11 s). Deliver at `-b:v 24M -maxrate 30M -bufsize 60M -preset slow`.
  - Fixed after the first MP4: sparks lingered as snow around the mark and phone. They now burst out and fade on the cleave, and the far lamps are dimmer.
  - Waiting on the user's verdict on look and pacing. Meanwhile, next: step 5, Crowd.
- 5a done:
  - Stage 2 plaza: a geodesic dome of 30 plane facets with seams and an arched door rises from the floor; facet projection pattern; camera cranes up and orbits; titles for Brand activations and Experiential tech.
  - Frames: a grey-igloo look, a blown-out projection, and a milky floor pool. Restyle queued as 5a2.
  - The 11.2–12.2 s transition is empty until 5b's shatter-to-crowd particles.
  - No user feedback on the look test yet. Next: 5a2.
- 5a2 done:
  - Dark satin dome with a three-movement projection. The outline trace (14.9 s) and violet facets with lit seams (15.8 s) look right.
  - The fills and white sweep still washed out, and the doorway read as grey fog. Fills are now ~½, the sweep 1.4 and narrower, the shell darker with a less mirrored reflection, the doorway a warm gradient. Confirm in 5b's stills.
  - Next: 5b.
- 5b done, partly:
  - The shatter works: the phone's glass bursts into 60k points of light that arc up and fall round the rising dome.
  - The crowd doesn't work. Two tries (940 people × 64 points, then ~250 × 240 in rows) still read as speckle, not people. The projection frames confirm the 5a2 restyle, but 17.4 s still washes out through the grey doorway.
  - The crane is lowered to 4.8 m.
  - Next: 5b2, a solid SDF crowd plus a darker doorway.
- 5b2 done:
  - Solid crowd by domain repetition: ~250 round-cone people with heads and cheering arms, rising as the shards land, rim-lit by the dome. It reads as a concert crowd; the violet-lit dome over raised arms (15.8 s) is the best frame so far.
  - The doorway is darker. Stills take 21 s.
  - Next: 5b3 (camera distance, rim, shard count).
- 5b3 done:
  - Five rows, and the crane now looks down over the heads. The rim only catches dome-facing edges, so no outline rings. A quarter of the shards remain.
  - The act reads as a real event: a concert crowd, raised arms, a projection-mapped geodesic dome with lit seams, all reflected in the floor.
  - For 5c:
    - Bodies are thick pillars: slim the torso (r2 0.165 → 0.14), shoulders should read.
    - Before 14.6 s the dome's top facets go grey under the key: darken them a touch, or add a violet brand wash.
    - Then tick 5.
  - Next: 5c.
- 5c done, and step 5 is complete:
  - Slimmer bodies with shoulders; the shoulder bar was then blended in (smin 0.12, unrendered) so figures stop reading as crosses. The dome stays dark with violet base uplighting until the projection.
  - Open for step 10: the wide crowd frames are half empty sky at the top; tighten the fov or lower the aim.
  - Next: step 6, Show (18–25 s), starting from the dome and crowd at 18 s.

## 1 Oct — Claude Code: Dot + Book hybrid (supersedes steps 6–13 above)
The user's call after reviewing the 0–25 s WIP: keep the Dot hook and the identity beat (cleaned up), then play
the rest inside the website's Book world (`/directions/book`). No weddings.
- 0–11 s Dot, decluttered: no particles (the "snow"), no orbiting palette cards, a thinner haze and violet wash,
  softer bloom and floor mirror. 10.3–11 s: the camera pushes into the phone and its screen floods to lit paper.
- 10.85–11.1 crossfade onto the Book: macro on the cover label's blank margin, pull back, the cover opens,
  "We compose experiences." stands up. Then one day at the desk, one page turn per spread:
  Conferences & PCO (hall + pull-tab → Welcome) · MICE (paper globe, violet thread flights, Charminar skyline) ·
  Brand activations → Experiential tech (pavilion + crowd; dusk; a paper projector maps the v6 mark onto the fins) ·
  Production → Event management (truss, LED wall through cut cells, beams; the pencil circles GO on the cue sheet;
  the show fires) · Corporate (awards night: drapes, festoon, gold award, confetti).
- 39.3–41 the awards fold away; the pencil adds the full stop to "Close" on the running order; it glows lilac and
  floods violet; 41–45 the v6 lockup (`../launch/Home.tsx`) — "PurpleHat Events."
- Code: `book/` (engine ported from the site: `world.ts`, `textures.ts`, `util.ts` copies; `filmBook.ts` the six-spread
  book; `popups.ts` + `layers.ts` the new pop-ups; `pages.ts` printed pages; `bookTime.ts` the clock;
  `bookRenderer.ts` composer + window/lamp light; `BookLayer.tsx`, `BookTitles.tsx`). Lab comp `PurpleHatBookLab`.
- Score: `scripts/purplehat-showreel/film_score.py public-film/film_score.wav 4.5` (≈ −14.3 LUFS).
- Debug: `REMOTION_BOOKDEBUG=stage,beams,…` hides parts in stills (stills.mjs now passes REMOTION_* env).
- Gotcha fixed: MSAA extrapolated varyings made `pow(negative)` NaN in the beam shader → the whole frame went black
  through bloom. Clamp before pow.
- v1 delivered: `out/purplehat/film/PurpleHat_Showreel_DRAFT-v1_45s_1080x1920.mp4` (team draft).
- v2 (user notes: brand weak in the book, circular logo missing at the end, whooshes too loud, refine):
  lilac-foil v6 mark on the cover + a 0.5 s camera ease over the closed book (`bookClock` in bookTime.ts: film time →
  book time); folios read "PURPLEHAT · …"; the Dot's titles now use the book's type (CUE 00–02) so the film reads as
  one piece; `EndCard.tsx` blooms the four-petal mark above "PurpleHat Events." and holds; film is now 47.5 s
  (2850 frames); every swoosh/riser/page turn roughly halved in the score, cues mapped through the same clock (R()).
- v2 delivered: `out/purplehat/film/PurpleHat_Showreel_v2_47s_1080x1920.mp4`.

## FINAL cut (1 Oct) — composition `PurpleHatFinal` (Film.tsx), 49.25 s
User: "I leave everything to you… blow my mind"; loved the audio from cue 07 on (beaty). Decisions:
- One world: the raymarched Dot is gone. 0–2.5 s the hook is a macro on the cover label — the pencil taps the full
  stop after "PurpleHat" on the downbeat, and the camera pulls all the way back (log-distance interpolation).
- 96 BPM grid: turns/pops on downbeats. New spreads: Design & branding (violet brand wall with the mark cut through,
  swatch fan, stationery, wayfinding; `popups2.ts`) and Websites, apps & software (paper laptop/tablet/phone, live
  canvas screens behind cut windows). Book = 8 spreads, 7 leaves (`filmBook.ts`, `pages2.ts`).
- Finale: the flip back (leaves home on the eighths, pop-ups flashing), the cover shuts, the camera locks onto the same
  full stop, it glows lilac → violet flood → `EndCard` (v6 lockup + the four-petal mark).
- Motion blur: `BookLayer` averages 4 renders across a 180° shutter (`REMOTION_SAMPLES` overrides).
- Score: `python3 scripts/purplehat-showreel/final_score.py public-film/film_score.wav 5.5` (≈ −14.2 LUFS) — cue-07
  language throughout (sub heartbeat, rolls, GO hit, four-on-the-floor + claps, stabs); whooshes low.
- `synth2.noise_band` now uses |sin| (fractional powers of a tiny negative sin were NaN).
- FINAL (v2 of the final) delivered: `PurpleHat_Showreel_FINAL_49s_1080x1920.mp4`.

## FINAL-v3 (1 Oct) — the Instagram pass, 51.75 s
- Cold open: film 0–1.25 s plays book 32.72–33.97 (the GO drop); 1.25–2.5 s the whole book rewinds at up to ~50×
  (`bookClock` in Film.tsx), BookLayer raises samples with book-time speed (up to 28) so it smears; lands on the tap.
- Impacts: fov punch + deterministic shake on the tap, cover land, GO, slam (`HITS` in bookTime.ts).
- Real photos clipped into pages (`clipPhoto` in pages.ts): MBSE stage (cue sheet, in shot beside GO), ANMPICON
  letters (activation plan), MBSE laminates (running order), OPAI QR scan (web notes), OPAI desk (run of show).
- Titles: a pencil stroke draws under each headline.
- Score: `final_score.py` now OFF = 2.5 s for the cold open (drop) + rewind (scratch, whirr, clatter), drive 5.7.
