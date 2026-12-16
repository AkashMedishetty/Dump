# PheMedium-crowd: "We compose experiences." as a movement score

**Medium:** an architect's top-down floor plan, drafted in fine violet technical-pen lines on warm paper, with a real crowd simulation walking through it. The pencil traces that people leave behind are the texture. This is not a 3D render and has no glow. Every mark comes from drafting conventions: hatched poché walls, dash-dot centre lines, door leaves with swing arcs, dashed overhead lines for the canopy and partition tracks, stanchion posts, and caps labels.

**Story (19.8 s at 100 bpm, cut on the beat):**
1. A venue plan drafts itself: grid lines, walls, columns, gates and a hex seat grid stamped into three halls. The crowd is already gathering outside the shut entrance.
2. Beat 1.5: the entrance doors swing open. About 340 delegates pour in, queue in rope lanes, pass 16 scan gates and split to Hall A, B or C. Nobody collides.
3. The camera finds the one blue dot, **you**. It walks with you through the gates as you follow the graphite traces of everyone who came before.
4. Beat 20: you hop into the last seat, which is the E's dot.
5. Beat 21, the doors-open moment: the operable partitions between the halls fold back like an accordion. Every trace rewinds into its person, and the seating density of the three halls reads as one figure: the PhE mark.
6. The camera pulls back and the drawing lifts off the paper. The master strokes ink over the crowd, the P and h delegates bloom into the logo's dots, and you become the E dot. The end card follows: primary lockup, "We compose experiences.", purplehatevents.in, with a 2.6 s hold.

## Technique
- **Simulation (`sim.ts`):** ORCA (Optimal Reciprocal Collision Avoidance), written here from the published construction. Each neighbour pair yields a half-plane of permitted velocities, and each agent takes half the responsibility. Each agent then solves a 2D linear program (lp1/lp2/lp3) for the closest permitted velocity to its preferred one. Neighbours come from a spatial hash and walls from projection. Routing goes by waypoints: entrance, lane mouth, queue slot, gate scan (2 frames), hall door, then seat. Queues re-sort by who is actually nearest the gate. Seats fill farthest-from-door first, and gates are shared between halls by walking load so all three halls finish together. The simulation is fully deterministic (a seeded PRNG, precomputed once per orientation, then read per frame), so Remotion can render frames in any order.
- **Seats = the mark:** a hex grid of seats covers each hall. A seat is "in the mark" when its distance to a master centre line of `GEOMETRY.strokes` is at most 9.6 units, with the three dot seats exactly at `GEOMETRY.dots`. The crowd therefore forms the mark only approximately. The final logo is `PheLogo` from the master geometry (uniform scale and translate only) and is never retraced.
- **Drawing (`CrowdFilm.tsx`):** one SVG. Pen widths stay constant on screen under the camera (`w / scale`), so close-ups look like pen, not zoomed pixels. Paper grain and fibre come from two static `feTurbulence` layers, which is texture from the medium. The graphite traces are each agent's real path, sampled every 2 frames.
- **16:9** is a recomposition: its own plan (a wide, shallow ballroom over a long foyer, 18 gates, two doors per hall), its own simulation and its own end-card block. It is not a crop.
- **Sound (`score.py`, numpy only):** the crowd plays the music. Each gate scan is a soft tick and each person sitting down is a mallet note, both quantised to 16ths. A seat's pitch comes from its position in the halls (F major pentatonic, left low and right high), so you hear the mark being written. Under that sit felt-piano chords (I to vi7 to IVmaj9 to ii9 to V7sus, then IVmaj9 to Imaj9 at the reveal), a soft root bass, and footsteps whose density follows the number of people walking. The crowd layer ducks while the camera walks with you. The rest is foley: door latches, hinge clacks as the partitions fold, pen hush, pitched pops (F, A, C) as the three dots bloom, and a chime on the tagline. Mastered to -14 LUFS with true peak under -1 dBTP, using helpers from `scripts/phe_score.py`.

## References (Idea Library)
- `entries/rvo2-orca.md`: RVO2 / ORCA (UNC, Apache-2.0). This was the algorithm reference. No code was copied: the solver here is a fresh TypeScript implementation of the paper's construction.
- `entries/generative-crowd-simulation.md` is still an unfilled template in the library (no source recorded), so nothing was taken from it.
- Visual lineage (practice, not assets): people-movement tracing studies by urbanists (the Gehl / Whyte tradition of mapping where people actually walk) and Lawrence Halprin's idea of a movement "score". That idea is why the film treats the plan as a score that a crowd performs.

## What's original
All of it: the venue plan, simulation, routing, seat-field logic, drawing system, camera and score are written for this film. There are no samples, stock footage or third-party art. The logo comes only from the master geometry. No facts, clients or numbers are claimed: the plan is a generic venue, and "Hall A/B/C", "Foyer", "Scan gates" and "Entrance" are drawing labels only.

## Files
- Code: `purplehat/studio/src/purplehat/mediums/crowd/` (`sim.ts`, `timeline.ts`, `CrowdFilm.tsx`, `index.tsx`, `entry.ts`, `cues.mts`, `score.py`).
- Compositions: `PheMedium-crowd` (1080x1920) and `PheMedium-crowd-16x9` (1920x1080). Remotion ids cannot contain `_`, so these are the hyphenated forms of `PheMedium_crowd`. They are registered in `src/phe/PheRoot.tsx` and also in the medium's own `entry.ts`.
- Rebuild:
  ```bash
  cd purplehat/studio
  BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
  npx remotion render src/phe/entry.ts PheMedium-crowd out-9x16.mp4 --browser-executable=$BX --concurrency=2 --crf=12
  node --experimental-strip-types --no-warnings src/purplehat/mediums/crowd/cues.mts v > cues-v.json
  python3 src/purplehat/mediums/crowd/score.py cues-v.json score-v.wav
  ffmpeg -i out-9x16.mp4 -i score-v.wav -c:v libx264 -b:v 5.2M -pass 1/2 ... -c:a aac -b:a 192k film-9x16.mp4
  ```
- The URL purplehatevents.in is still **to confirm** with the client.

## Instagram
**Caption:**
Hundreds of people. Every route, every queue and every seat on the plan, and nobody collides. One of them is you, arriving last to the seat that completes the picture.
People + places = experiences. We compose experiences.

**Hashtags:** #PurpleHatEvents #WeComposeExperiences #EventDesign #MotionDesign #HyderabadEvents
