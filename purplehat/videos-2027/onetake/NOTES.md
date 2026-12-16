# PheMedium · onetake: "We compose experiences." in one continuous take

18 s, 30 fps, 120 bpm. There is one camera and no cuts. At every boundary something on screen survives and becomes the next service:

| Beat | What carries across | Becomes |
|---|---|---|
| 0–2.5 s **Events & conferences** | A stage light throws a circle onto the backdrop. When the light goes out, the circle stays: it was a hole all along. | The punched hole of a delegate badge |
| 2.5 s | The light's hanging strap zips up out of frame. The fixture drops into the hole and turns into the clip. | A lanyard and clip |
| 3–4 s | The camera pulls back. The "backdrop" was a kraft delegate badge (**MBSE Summit 2025 · INCOSE India · PCCOE Pune**). | — |
| 4–5 s **MICE** | The clip lets go. The badge folds like paper, two corner folds and a squeeze, into a paper plane. | A paper plane |
| 5–8.5 s | The plane runs up the lanyard. Behind it the lanyard's printed bars widen until they cut the strap into dashes. The camera whips and banks after it round a kraft globe. | A dashed flight path ("MICE · travel & stays") |
| 8.5–10.5 s **Websites & apps** | A browser window draws around the globe and the URL types in. The plane folds into a white arrow cursor, and the flight path is now its trail. A press, and the page scrolls away. | A cursor and its trail |
| 10.5–14 s | The cursor's trail is set down as the PhE strokes, drawn along the master centre lines in the logo's stroke order. The camera leans in and follows. | The PhE mark |
| 14–14.5 s | The browser's three toolbar dots fill blue and drop onto the baseline, landing on the beat. | The P, h and E dots |
| 14.5–18 s | The wordmark rises, then "We compose experiences." and purplehatevents.in. The camera holds dead still (3 s). | Signature |

## Technique

- **The medium is the camera.** The whole film is a single world plane, with world units equal to px of the final 9:16 frame, so the end card is the identity camera.
  - The camera is a pure function of the frame: centre, zoom and roll. Zoom is interpolated in log space.
  - The beats come from it: a slow push into the light, a pull-back reveal, a push into the fold, a whip with a lead-the-subject chase cam that banks over the top of the orbit, a lean-in on the drawing hand, and a final settle.
  - A hand-held float runs only while things travel. There is one impact shake, on the clip landing, a small one on touch-down, and the rests are dead still. (These are the onetake rules, rebuilt in our own code.)
- **Motion blur from the shutter, not from a filter look.** For each frame we measure the world's screen velocity over a 180° shutter (half a frame) and apply a directional blur along that vector, and only when the camera actually moves (≥ 2.5 px). Still frames stay razor sharp.
  - We tried averaging DOM sub-frames first (the Remotion CameraMotionBlur approach). It drifted the flat ground by 1–2 levels in tiles, so we replaced it.
- **The paper fold is a real orthographic projection of folding:**
  - Each flap point moves toward its fold line by cos θ, flipping from kraft front to white back at 90°.
  - The folded pentagon then morphs vertex-to-vertex into the dart: nose to nose, fold corners to wingtips, bottom middle to tail notch.
- **The lanyard fray:** the strap's warm-white print bars sit exactly in the gaps of the flight path's dash rhythm (period 30). Behind the plane the strap narrows to the dash width while the bars widen to cut it, so the lanyard literally becomes the dashed path.
- **Logo:** drawn from the master geometry only (`PheLogo` with a pose; uniform scale and translate). The cursor tip follows `getPointAtLength` on the master stroke paths. The dots use the kit's `matchDot` brand physics.
- **Texture comes only from the objects:**
  - Kraft fibres (feTurbulence, sparse, in world space) on the badge.
  - Drape pleats on the stage backdrop.
  - Stitched lanyard edges.
  - A flat kraft shadow under the paper plane and cursor, and under the badge while it hangs.
  - No gradients, glows, bloom or 3D. The ground is always Warm White. Electric Blue appears only as the delegate stripe and the three dots.
- **Sound:** an original score made in numpy (`src/purplehat/mediums/onetake/score.py`).
  - Music: one unbroken mallet line that only takes a one-beat breath when the light goes out, a slowly opening bowed drone, a soft bass, and a 16th-note lift during the flight. The three dots land on F, A and C.
  - Foley placed from the film's own cue list (`timeline.ts`): light switch and buzz, the set falling, lanyard zip, clip snap, paper folds, plane air, key clicks for the URL, mouse, scroll wheel, pencil hush under every stroke, dot thuds and a sign chime.
  - Everything sits in one synthetic room and the music ducks under the foley. The mix measures −14.1 LUFS integrated with a true peak of −1.5 dBTP.

## Files

- Source: `purplehat/studio/src/purplehat/mediums/onetake/`
  - `timeline.ts`: beat sheet and cues.
  - `geom.ts`: world, camera, cursor and morph geometry.
  - `Onetake.tsx`: the film.
  - `score.py`: the music and foley.
- Audio: `studio/public/phe/mediums/onetake.wav` (+ `.cues.json`).
- Compositions (in `src/phe/PheRoot.tsx`): `PheMedium-onetake` (9:16) and `PheMedium-onetake-16x9` (1920×1080, recomposed, not cropped).
  - Remotion IDs can't contain `_`, so `PheMedium_onetake` is registered as `PheMedium-onetake`.
  - In the 16:9 version the stage shows the backdrop's edges and audience wings, and the browser is wide. The signature sets the tagline beside the mark.
- Render:
  ```
  npx remotion render src/phe/entry.ts PheMedium-onetake out.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac --crf=18
  ```
  Rebuild the sound with:
  ```
  node --no-warnings scripts/phe-cues.mjs src/purplehat/mediums/onetake/timeline.ts > cues.json
  python3 src/purplehat/mediums/onetake/score.py cues.json public/phe/mediums/onetake.wav
  ```

## References (studied, not copied)

- **Idea Library `onetake`** (feitangyuan/onetake, PolyForm Noncommercial): we took only the rules, not code. The boundary is the unit of design, something must carry across every cut, the camera leads the subject and holds still at the rests, and motion blur comes from the shutter. No code, cases or assets from that repo were used, because its licence rules out commercial use.
- **Idea Library `gsap`:** used for timeline thinking only (authored eases, seekable timelines). The film uses the PhE kit's eases and springs in Remotion, not GSAP.

## What's original

All of it was written for this film: the story chain, world layout, camera, fold projection, lanyard-fray rhythm, plane-to-cursor morph, score and foley. The PhE kit (logo geometry, type, dot physics, loudness helpers) is the house kit.

## Facts used

- **MBSE Summit 2025 (INCOSE India, PCCOE Pune):** a real event from the brief. The badge shows only its name, organiser, venue and "Delegate". No people, numbers or clients are invented.
- **purplehatevents.in:** still **to confirm** with the client before publishing.

## Safe zones

All 9:16 text sits between y 220 and y 1500, with 90 px side margins.
- The stage fascia text is at y ~1220.
- The MICE label is at y 1262.
- The "Websites & apps" label is at y 1408.
- The end card is the kit's layout: URL baseline 1440.

## Instagram caption

One take. No cuts.
A stage light's circle becomes a delegate's badge. The badge folds into a flight. The flight path becomes a cursor, and the cursor signs our name.
Events, conferences, MICE, websites: one continuous experience, because that's how we build them.
We compose experiences. ✦ PurpleHat Events, Hyderabad

#PurpleHatEvents #WeComposeExperiences #EventDesign #MotionDesign #OneTake
