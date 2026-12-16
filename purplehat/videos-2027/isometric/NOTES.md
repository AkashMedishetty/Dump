# The event, as a machine (hairline isometric)

PhE medium film · 19.6 s · 30 fps · 120 bpm · 9:16 (1080x1920) and 16:9 (1920x1080, recomposed rather than cropped)

## The idea

The whole event is drawn as one marble-run machine: fine violet hairlines on warm paper. One blue marble is the guest. It drops in at registration and passes a barrier. A badge printer stamps and slides out its badge. A corridor of columns rises in a wave around the guest. Doors open on the arch, and a catapult throws the guest onto the stage apron. The room stands, the truss is hoisted, the lamps find the guest and the screen scans on. Then the guest rolls round the house to its seat.

The camera pulls back to show the whole machine ticking together. Then every part sinks into the floor and the camera rises to the plan view. The machine's floor was engraved all along with grooves cut on the PhE mark's master centre lines, 24 units wide with round ends. Ink runs into the grooves, the P and h dots drop into their sockets, and the guest, already in the E socket, becomes the E dot. Last come "PurpleHat Events", "We compose experiences." and the URL.

Story beats (the figure read-out at the top of the frame): Fig. 1 Arrival · 2 Badges · 3 Corridor · 4 Doors · 5 Stage · 6 Lights · 7 Screen · 8 Your seat → the mark.

## Technique

- **Hairline isometric kernel** (`studio/src/purplehat/mediums/isometric/iso.ts`), written for this film:
  - An orthographic camera with azimuth and elevation. k = sin(elevation) is 0.5 for the 2:1 rest view. At az 0 and k 1 the camera looks straight down, and world x/y map 1:1 to the screen.
  - Each solid is the convex hull of two rounded rings (foot and lid), so no vertical corner line is ever drawn. Its only inner line is one dim crease, the camera-facing run of an inset lid ring.
  - Plates are filled with paper and painted back to front by view depth. Near parts hide far ones honestly, without hidden-line maths.
  - Every line can be "plotted": partial polylines, so the pen draws each station just before the guest reaches it.
- **Line hierarchy:** violet 2.1 px for silhouettes, 50% violet for creases and rails, and dash-dot centre lines in the grooves (drafting convention). Dashed construction lines show the catapult's throw and the lamp beams.
- **The one bright stroke:** as in Hairline's rule, highlighting is done with stroke colour only. Electric Blue goes to the one part the guest is using at that moment: the barrier, then the badge, the doors, the catapult, the lamp lenses and the screen frame. The marble is the only blue dot.
- **Motion:** brand easings from `src/phe/motion.ts`. The marble drops and bounces with the logo's own physics (`brand/phe-logo.js` `drop`, gravity 4200 units/s²). Parts stagger by distance from the guest (Hairline rule 02). The fold sweeps from the far end of the machine toward the guest's seat. Every event lands on the 120 bpm grid (`timeline.ts`).
- **The resolve is exact:** at the plan view the camera's scale and offset equal `placeLogo("primary")`, so the grooves sit exactly on the mark. The ink is `PheLogo` itself: master geometry, uniform scale only, strokes drawn along their centre lines. The logo is never retraced, and it never appears skewed. During the rise you only see the machine's channels at an angle; the mark appears only once the view is flat.
- **Paper:** Warm White ground and a faint static paper tooth (an SVG turbulence filter, multiplied at 20%, measured at about #F2EFE9 on screen). There are no gradients, glows or blur, and no violet ground.
- **Sound** (`score.py`, numpy only, no samples):
  - A music box that plays an original melody in D major over an 8th-note arpeggio, using a tine model (fundamental, a fast-dying 5.93x mode and a felt click).
  - A clock escapement that ticks on every beat while the machine runs and stops when it folds.
  - Foley placed on the animation's own events: wooden marble knocks with the brand bounce timing, a pen-plotter hush, a barrier clack, a printer thump, a paper slide, pitched column tocks, a catapult ratchet and throw, a seat ripple, a winch, lamp relays, a screen scan, a fold cascade and an ink swell.
  - A rolled Dmaj9 and a small bell when the mark signs.
  - Measured at −14.0 LUFS integrated, true peak −3.0 dBTP.

## References studied (Idea Library)

- `entries/hairline.md` — lucasmarkes/hairline (MIT). I read its kernel and `skills/hairline-create/rules.md`. The ten rules shaped the look: hull silhouettes with no vertical corners, one dim crease, plates filled with the ground, a designed rest pose, stagger by distance, the stroke as the only highlight, and no words inside the figure (names go to a read-out). No code was copied.
- `entries/anatomy.md` — wheresryan22/anatomy (MIT). I took its method, not its code: explain an idea by building it as a working machine whose working IS the idea, as a parts list, a planned scene and paint back to front.
- `entries/ln-3d-vector-line-art.md` — fogleman/ln (MIT). It pointed toward 3D scenes rendered as pure vector lines. Here, hidden lines are handled by painter's fill instead of ray-cast culling.

## What's original

All code: the kernel, the machine and its choreography, the camera, the plan-view resolve and the score. Also the machine design itself: the PhE grooves as a marble run, the catapult into the plenary, and the seats, truss, lamps, screen and FOH desk. The logo comes from the master geometry through the PhE kit (`src/phe/Logo.tsx`, `EndCard` layout conventions), and the type is DM Sans from the kit. The film shows no invented facts, clients, numbers or venues.

## Files

- `film-9x16.mp4` (with sound), `film-9x16-silent.mp4`, `film-16x9.mp4` (with sound), `cover.png` (frame 372: the whole machine), `sheet.jpg` (12 stills).
- Source is in `purplehat/studio/src/purplehat/mediums/isometric/`: `iso.ts`, `machine.ts`, `timeline.ts`, `PheMediumIsometric.tsx`, `IsoRoot.tsx`, `entry.ts`, `score.py`.
- The compositions are `PheMedium-isometric` and `PheMedium-isometric-16x9`. Remotion does not allow `_` in ids, so the requested name "PheMedium_isometric" became `PheMedium-isometric`. They are registered in `src/phe/PheRoot.tsx` through `<IsoCompositions />`.

Rebuild (from `purplehat/studio`):

```bash
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
node --no-warnings -e 'import("./src/purplehat/mediums/isometric/timeline.ts").then(m=>console.log(JSON.stringify(m.cues())))' > /tmp/iso-cues.json
python3 src/purplehat/mediums/isometric/score.py /tmp/iso-cues.json /tmp/iso-score.wav
npx remotion render src/phe/entry.ts PheMedium-isometric /tmp/v916.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --crf=20
npx remotion render src/phe/entry.ts PheMedium-isometric-16x9 /tmp/v169.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --crf=20
ffmpeg -i /tmp/v916.mp4 -i /tmp/iso-score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart film-9x16.mp4
```

The composition is silent; sound is muxed after the render, so no audio asset lives in `public/`.

## To confirm before posting

- `purplehatevents.in` (the end-card URL) is still to be confirmed with the client.

## Instagram caption

Every event is a machine. Arrival, badges, the corridor, the doors, the stage, the lights, the screen, your seat: hundreds of small parts, each one timed to the beat so that one guest moves through it without a hitch.

We draw it, we build it, we run it.

We compose experiences.

#PurpleHatEvents #EventDesign #ExperientialDesign #HyderabadEvents #MotionDesign
