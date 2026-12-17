# PheWeek-04 "Doors" (Show Call · 01), crowd-flow medium

**Week 4 of the PhE 2027 calendar** (Fri 22 Jan 2027, pillar Show Call). 1080x1920, 30 fps, 20.0 s, 120 bpm.

**Medium:** an auditorium plan drawn in violet technical pen on warm paper: hatched poché walls, a thrust stage, a fan of chairs, overhead downlights as luminaire symbols, PA, LED wall, a lectern and a FOH desk. The crowd is the shared ORCA simulation from `mediums/crowd/sim.ts`, imported as is and run on this film's own plan. Each walk leaves a graphite trace. The texture comes from the paper and the pen (grain, fibre, hatch). There are no gradients, glows or 3D.

## The film
| t | picture | sound |
|---|---|---|
| 0.0 | Hook: show clock **19:29:52**, a blue cue light blinking, **Q1 · Lighting / House to half / STANDBY**. The house is empty and the crowd is pressed against four shut doors. | Muffled murmur behind the doors, a clock tick each second, a low pulse, walk-in music on the PA |
| 0–8 s | The call, in real time. Each cue goes STANDBY (light on, a bubble and leader inked onto the plan) and then GO (light off, the bubble floods). Every 3 beats against the clock's 2-beat tick: **Q1** the downlights drain to half, **Q2** the PA's sound arcs stop, **Q3** the LED wall's cabinets light from the centre, **Q4** the mic pens its cardioid pickup pattern, **Q5 Doors**. | Standby pips, a GO tone, and an answer from each department: a dimmer sweep, the music cut dead, an LED shimmer, a mic thump, four latches |
| 8.0 s | **19:30:00.** The four doors swing open. | Hit, and the murmur opens up |
| 8–14 s | About 320 people pour in, step past the ushers' points and fill the fan front to back, centres first. Nobody collides. Their traces draw the room's flow. | Chords Bm9, Gmaj9, Dadd9, A. Footsteps follow the walkers. Every person who sits is a mallet note, pitched by seat position and quantised to 16ths |
| 13.4 s | **"You will never / hear the call."** The cue light comes on once more and hops into the line's full stop. | The room hushes to a held chord, one pip |
| 15.3 s | The drawing lifts off the paper from the stage end. The light hops into the E's dot. | |
| 16–20 s | End card: PhE primary lockup drawn from master geometry, "We compose experiences.", purplehatevents.in, held for 2.6 s. | Dots pop on D, F#, A, then a chime on the tagline |

Changes from `specs/w04.json` (re-scripted for the medium):
- The countdown is 8 s (19:29:52 to 19:30:00), not 10. The clock still runs in real time.
- Cues are called on a 3-beat grid.
- The calendar note says "Night Ink ground", but the ground here is paper (Warm White). This follows the client rule of paper grounds, which matches the spec's `ground: warm`.

## Caption (Instagram)
Eight seconds before doors, in real time. Five cues: house to half, walk-in music out, LED wall, presenter mic, doors. Somebody calls every one of them, so that you never hear them.

Show Call: how a show is run, one cue at a time. Follow for a new cue every Friday.

**Hashtags:** #PurpleHatEvents #ShowCaller #StageManagement #EventProduction #HyderabadEvents

## Facts and claims
- No clients, venues, events or numbers are claimed. The plan is a generic auditorium.
- The cue names are generic show-calling practice taken from the calendar spec.
- The "~320 people" figure is only the size of the simulation. It is not shown on screen or claimed anywhere.
- The URL purplehatevents.in is still **to confirm** with the client (kit `END_CARD_URL`).

## Technique
- `venue.ts` builds the plan in the shared simulation's `Venue` format (type-only import). The parts map like this:
  - **Entrances:** the four doors, shut until the GO.
  - **Gates:** one point per person, scattered inside the doors. Each block's points are interleaved across the width, so people step straight in and only then turn.
  - **Halls:** the three seat blocks.
  - **Doors:** every chair is its own entry point.
  - **Seats:** chairs on arcs about the stage, kept in a fan. The seat order is the fill order (front to back, centre out).
  - **Obstacles:** the walls and the FOH desk.

  The film's frame f reads simulation frame f + 200, so the crowd has already gathered.
- `DoorsFilm.tsx` draws everything as one SVG and is deterministic per frame.
  - The pressed crowd is smoothed with a 7-tap temporal filter, so solver jitter reads as weight shifting.
  - Traces start when a person crosses the door line.
  - The plan undraws from the stage end towards the doors. People leave front rows first.
  - The cue light uses the real convention: ON for standby, OFF for GO.
  - The end card is the kit's `EndCard`, with `heroFrom` set to the full-stop dot.
- `score.py` (numpy, helpers from `scripts/phe_score.py`) is generated from `cues.mts`, which exports the cue sheet plus the simulation's seat times and walker counts. Mastered to -14 LUFS with true peak under -1 dBTP.

## Library references
- `entries/rvo2-orca.md`: the ORCA algorithm behind the shared crowd simulation (written fresh in `mediums/crowd`, Apache-2.0 reference, no code copied).
- The medium film `videos-2027/crowd/` (PheMedium-crowd) uses the same pen, paper and trace language. This film reuses its simulation by import and draws its own plan.

## Files
- Code: `purplehat/studio/src/purplehat/weeks/w04/` (`venue.ts`, `timeline.ts`, `crowd04.ts`, `DoorsFilm.tsx`, `index.tsx`, `entry.ts` (stand-alone root), `cues.mts`, `score.py`, `stills.mjs` (QA stills)).
- Composition: `PheWeek-04`, registered in `src/phe/PheRoot.tsx`.
- Rebuild:
  ```bash
  cd purplehat/studio
  BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
  npx remotion render src/phe/entry.ts PheWeek-04 raw.mp4 --browser-executable=$BX --concurrency=2 --crf=14 --muted
  node --experimental-strip-types --no-warnings src/purplehat/weeks/w04/cues.mts > cues.json
  python3 src/purplehat/weeks/w04/score.py cues.json score.wav
  ffmpeg -i raw.mp4 -i score.wav -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest reel.mp4
  ```

## Deliverables
- `reel.mp4`: 1080x1920, 30 fps, 20.0 s, H.264 + AAC, 12.8 MB. Measured -14.1 LUFS integrated, true peak -1.7 dBTP (re-measured after the CD review fixes).
- `reel-silent.mp4`: the same picture with no audio.
- `cover.png`: frame 452, the full house under "You will never hear the call." The title sits inside the centre 1080x1440 grid crop.
- `sheet.jpg`: 12 stills, one per beat of the story.

## QA rounds
1. **Simulation.** The crowd jammed at shared queue gates. I changed to four doors, one entry point per person (interleaved across the width), and one entry door per chair. The house now fills 8.2 to 15 s, front to back.
2. **Stills.** Fixed four problems:
   - The downlights read as people, so they are now luminaire symbols with a level fill.
   - The lectern and cardioid collided with the LED wall, so I moved them.
   - The "Standby"/"Go" roll overlapped.
   - The line overlapped the exiting clock.

   I also added the FOH desk (an obstacle in the simulation) and started traces at the door line.
3. **Full render.** Fixed clock digits reappearing after the header exit, and tightened the digit-roll mask to the cap band.
4. **Creative-director review (fps=2 frames + full-res transition strips).**
   - The show clock kept ticking during its exit: at 13.0 s a fresh second (`:05`) rolled into the clipping band while the header was leaving. The clock now freezes on its last second (`19:30:04`) once `T.headerOut` is reached, so it leaves cleanly.
   - The line "You will never / hear the call." was still leaving when the PhE P-stroke began drawing just below it (~15.8 s). `T.lineOut` moved from B(31) to B(30.4) (frame 456), so the line is gone before the mark starts. Cover frame 452 is unaffected.
   - Re-rendered, re-scored (-14.1 LUFS, -1.7 dBTP), re-checked 12.6-16.2 s at 5 fps.
