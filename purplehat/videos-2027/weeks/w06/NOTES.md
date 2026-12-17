# Week 6 · Lab 01: The floor that answers (concept study)

This is week 6 of the PhE 2027 Instagram calendar (Fri 5 Feb 2027). The reel runs 19.2 s at 1080x1920, 30 fps, 120 bpm. The medium is **one take, no cuts**: it reuses `mediums/onetake`, with its world-plane camera, `bez` easing and the onetake instruments and room in the score.

## Caption

Lab 01: a floor that answers.

Every step is an input. A depth camera above the floor senses each visitor, tracking gives each one a position many times a second, and the floor answers under their feet with light, sound and projection.

A concept study from our Experiential Installations team.

Planning something for 2027? DM us "CUE" or write via the link in bio.

We compose experiences.

#PurpleHatEvents #HyderabadEvents #ExperientialDesign #InteractiveInstallation #EventTech

## The film: one camera, no cuts

Each beat carries straight into the next one.

- **0–0.5 s, hook:** blank paper, very close. A sneaker print stamps down, and the floor's first tile rises out of the paper under it and lights Electric Blue. The note it plays is the first note of the score.
- **0.5–3 s:** "Every step is an input." The camera walks with the first visitor. Each step lights the tile under it and wakes the tiles around it outward, so the floor only exists where people have walked. The line leaves at 2.5 s, as the camera starts to pull back, so the incoming tiles never touch the type.
- **3–4.8 s:** the camera pulls back as four more visitors come in. Their trails knit the floor together, and on the beat **the whole floor wakes** in one wave.
- **5–7 s · 01 Sense:** the depth camera appears. It sits on a nearer plane, so it parallaxes against the floor. Its frustum edges draw down to the floor's corners, and a detection ring locks onto each visitor.
- **7–9 s · 02 Think:** every ring gets a tracked point and a trail of the positions it reported, one point every two frames.
- **9–11 s · 03 Answer:** each step now also sends a projected ring across the tiles.
- **11–12.5 s:** the camera pushes in. Two people meet face to face, a line joins their points, and **every tile pulses once**, outward from them.
- **12.5–14 s:** three people walk to their marks and the camera settles to rest. Their feet lift, and their three tracked points swell, turn blue and become **the PhE dots** (P, h, E landing on the beat).
- **14–15 s:** the floor folds back into the paper in a wave outward from the three dots. Each letter grows out of its person: the P forward from its dot, and the h and E strokes back from theirs. They are the master centre lines, with nothing retraced.
- **15–19.2 s, signature:** "PurpleHat Events", then "We compose experiences." and the URL. The camera is dead still for the last ~2.9 s; only the three blue dots breathe very faintly (5%), the series idle.

## Craft

- **The medium:** one world plane where world units equal px of the final frame, so the signature is the identity camera.
  - The camera is a pure function of the frame, with zoom interpolated in log space.
  - It follows the first walker, smoothed over ±10 frames, then pulls back, rises for the sensor, drifts for tracking and pushes in for the meeting.
  - A hand-held float runs while it travels and dies to dead still on the signature.
- **Texture that comes from the material:**
  - The tiles are kraft card with flat offset shadows. They press down when stepped on and pop up when they wake.
  - Paper fibres are anchored in world space, so they never swim.
  - Footprints are rubber-stamp sneaker soles: tread grooves are knocked out with a mask, and the ink breaks up where the sole didn't quite touch (thresholded turbulence).
  - No gradients, glows, blur or 3D. The ground is always Warm White.
- **Colour:**
  - Violet is used for type, prints, rings and lines.
  - Electric Blue is only the light under a foot, with a pale-blue afterglow (no grey mid-tones), and then the three logo dots.
  - At most about 10 tiles are lit at once, out of 144.
- **Safe zones:**
  - The hook sits at y 317–520.
  - During the callouts the floor is framed above y 1250, and the callouts sit on clean paper at y 1266–1496 with 90 px margins.
  - The signature follows the series layout (`placeLogo` primary 600 px at 90/560, tagline baseline 1112, URL 1440).
- **Sound** (`weeks/w06/score.py`, all numpy):
  - The footsteps play the music. Each step on the floor is a glassy mallet note picked from the chord under it (Dmaj7 · Bm9 · Gmaj7 · Asus4, as in the spec), and each visitor has its own register, so the melody is composed by people walking.
  - Under it are a bowed pad, a soft bass, a felt pulse from the wake and off-beat shakers during tracking.
  - Foley is cut to the picture's own events: felt shoe taps, tiles waking (rising wooden pops), sensor pings, data ticks, the meeting's chord swell, the tiles folding away (a falling cascade), and dots landing on D, F# and A, followed by a sign chime and a slow arpeggio under the signature.
  - The mix measures −14.0 LUFS integrated with a true peak of −1.8 dBTP.

## Facts

There are no clients, venues, numbers or events here. It is labelled "Lab 01 · Concept study" throughout the callouts. The callout copy is from `reels-2027/specs/w06.json`. The calendar's ground was Electric Blue; under the 2027 direction (paper grounds, blue as the spark) Electric Blue appears only as the floor's light and the dots.

## To confirm before posting

- `purplehatevents.in` (the end-card URL) is still to be confirmed with the client.

## Files

- `reel.mp4` (with sound, 13.6 MB), `reel-silent.mp4`, `cover.png` (frame 45: the hook over the first lit tiles; the title sits inside the centre 1080x1440 grid crop), `sheet.jpg` (12 stills).
- Source is in `purplehat/studio/src/purplehat/weeks/w06/`:
  - `timeline.ts`: beat sheet, floor and visitors.
  - `walk.ts`: paths and footsteps on the beat.
  - `scene.ts`: tiles and camera.
  - `Week06.tsx`: the film.
  - `cues.mts`: the cue list.
  - `score.py`: the music and foley.
  - `entry.ts`, `stills.mjs` and `sheet.py`: QA.
- Audio is at `studio/public/phe/weeks/w06.wav`.
- The composition `PheWeek-06` is registered in `src/phe/PheRoot.tsx`.

Rebuild (from `purplehat/studio`):

```bash
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
node --no-warnings src/purplehat/weeks/w06/cues.mts > /tmp/w06.cues.json
python3 src/purplehat/weeks/w06/score.py /tmp/w06.cues.json public/phe/weeks/w06.wav
npx remotion render src/purplehat/weeks/w06/entry.ts PheWeek-06 /tmp/w06.mp4 --props='{"muted":true}' --muted --browser-executable=$BX --concurrency=2 --codec=h264 --crf=18
ffmpeg -i /tmp/w06.mp4 -c:v libx264 -preset slow -b:v 5500k -pass 1 -an -f null /dev/null
ffmpeg -i /tmp/w06.mp4 -i public/phe/weeks/w06.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 5500k -pass 2 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart reel.mp4
```
