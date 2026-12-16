# Paper cut: "We compose experiences."

A PhE film in layered cardstock. A planner's pencil drawing of an empty hall is built over, card by card, on held frames: back wall, screen, stage, a truss flown in on threads, four rows of seats. Then the people (paper dots) pop up row by row, each one a note. A torn sheet wipes to showtime with a closer camera and tracing-paper light. The stage screen receives the PhE mark: its strokes are laid on as cut strips, the P and h dots drop in, and the one blue person in the audience hops up to become the E's dot. The camera pushes into the screen until its white sheet is the end card: the mark, "We compose experiences." and the URL.

| File | What |
|---|---|
| `film-9x16.mp4` | 1080x1920, 30 fps, 18.13 s, H.264 + AAC, -14.1 LUFS integrated, 13.7 MB |
| `film-9x16-silent.mp4` | the same picture with no audio track |
| `film-16x9.mp4` | 1920x1080 recomposition (hall on the right, type on the left, side-by-side end card), with sound, 13.6 MB |
| `cover.png` | frame 360 (12.0 s): showtime, with the mark on the screen |
| `sheet.jpg` | 12 stills of the 9:16 cut, with timecodes |

Source: `purplehat/studio/src/purplehat/mediums/paper-cut/`. That's `paper.ts` (the paper engine), `scene.ts` (both layouts, camera and story), `timeline.json` (every event frame, shared by picture and sound), `PaperCutFilm.tsx`, `score.py` and `entry.ts`.

## Technique

- **Renderer:** one Canvas 2D per frame inside Remotion, deterministic. Every random value is seeded (mulberry32 and hash noise), so all render tabs draw the same frames. Nothing is 3D: depth comes from layering, shadows and parallax only.
- **Cut edges:** each card is a polygon subdivided every 4–6 px and pushed along its normal by two noise octaves. A slow drift (the hand) plus a fine tooth (the blade) taper to zero at the corners, so cards keep crisp corners and wobble along their edges. The truss is one card with Warren-girder triangle windows cut out (even-odd fill). The seat rows are strips with rounded seat backs along the top. The wipe sheet has a torn, deckled edge.
- **Card thickness:** a 1 px lighter cut face on the upper-left edges, drawn inside the card's own clip.
- **Contact shadows:** two Night Ink shadows per card. A tight one shows where the card touches the board, and a soft one shows its height. A card being placed is lifted: its shadow grows and softens, then snaps tight on the frame it lands. That is the "set down by hand" beat.
- **Paper grain:** a seeded 512 px tile of pulp mottling plus about 900 fibres, light and dark. It is filled as a pattern that travels and rotates with each sheet, with its own offset per sheet. Its scale is held near 1 px, so the 6x push into the screen doesn't blow the fibres up. All texture comes from the paper itself: there are no overlays, gradients, glows or blur effects.
- **Stop-motion timing:** cards, people, dots and the mark move on twos (15 fps steps), with an eased approach, a one-step overshoot and a sub-pixel boil per held step. Two things move on ones: the camera (a slow creep through the build, then the push) and the wipe (a hand pulling a sheet through).
- **Camera:** each layer has a depth exponent e, and a world point maps to `(p - F) * z^e + A`. The screen plane is e = 1, the front seat rows run up to e = 1.9 and the board is 0.8. This gives real diorama parallax on the build creep, the showtime reframing and the push. The push is solved so that the screen's opening exactly covers the frame at the end card.
- **Logo:** drawn with `drawCanvas` from `src/phe/brand/phe-logo.js` (the master geometry), on a scratch canvas, then laid as one die-cut card. The shadow comes from its silhouette only, so overlapping strokes never shadow each other. Only uniform scale and translate are applied. Stroke draw-on uses the master centre lines. The three dots are drawn at their exact master positions and radius, as paper discs; they drop with the brand's own `drop()` physics, squash off, because paper doesn't squash. On screen the mark is about 300 px wide at showtime (above the 120 px minimum) and 600 px at the end card (`endCardLayout` placement: left 90, top 560). Twotone: Violet strokes, Electric Blue dots.
- **Palette:** the paper stocks are Warm White (the board), sand (the wall), white (the screen sheet and the end-card ground), the violet tint ladder for depth (v100, v200, v400, Violet: back rows light, front rows dark) and Night Ink for a few heads and the can lights. There is one blue sheet: everything blue is cut from it, which means the hero person, who becomes the E dot, and the P and h dots. There is no violet ground: violet appears only as cards (stage, truss, frame, front rows).
- **Type:** DM Sans 500 (the kit's stand-in for Satoshi), set flat and laid as a cut card with the same tight shadow. "Places" lands on the first beat and "+ people" when the people arrive. The tagline comes in word by word on 8th notes, and the URL is printed flat with no shadow. All text sits inside the 9:16 safe zones: nothing in the top 220 or bottom 420 px, and 90 px side margins.
- **Sound (`score.py`, numpy only):** 112.5 bpm in D major, written for a "paper theatre" chamber set:
  - **Upright bass:** a plucked note on every card landing, forming a walking bass line.
  - **Felt piano:** chords on the bars.
  - **Kalimba:** the people, one tine per head, a rising pentatonic run per row, with a single high note for the blue one.
  - **Paper foley:** placed on the picture's own frames from `timeline.json`. Slides that crackle into each landing, card toks, a ratchet tick per held step as the truss is flown, can clips, the torn-sheet swoosh panned right to left, light-switch clacks for the beams, brushed strips for the mark, and pitched paper-disc pops for the dots (A, D, F#).
  - **Structure:** a breath under the wipe, the showtime downbeat, a soft groove, air rising under the push, and a resolve on the tagline.
  - **Mastering:** a 35 Hz high-pass and band-limited reverbs, mastered to -14 LUFS with true peak under -1 dBTP. It reuses the loudness and buffer helpers from `scripts/phe_score.py`.

## References (studied for grammar; no code copied)

- Library `entries/paper-cut-animation.md`: the ingredient list (cut edges, thickness, contact shadows, grain, stop-motion on twos, paper wipe, paper foley).
- Library `entries/cardstock-diorama-myth.md`: a strict palette, a small figure in a big symmetrical set, and paper wipes. The repo has no licence, and only the entry and README were read.
- Library `entries/vox-editorial.md`: the narration-as-clock idea became "the timeline is the clock" for picture and sound. No licence; only the README was read.
- Library `entries/lemo-opuscar.md` (MIT): read `styles/paper-popup/STYLE.md` and `styles/papercut-red/STYLE.md` for grammar:
  - pieces rise back to front;
  - depth shown by paper tones one step apart, not shading;
  - pieces on 12 fps steps with one-step overshoots;
  - transitions are paper actions, never dissolves.

  No code was used from it.

## What's original

All the code (the paper engine, the cut-edge algorithm, the grain tile, the layered camera, the story and its timing) and all the sound were written for this film. The logo geometry, dot physics and DM Sans come from the PhE kit. No photos, samples, stock or generated imagery are used.

## Instagram caption

> Every room starts as a drawing. Walls, a screen, a stage, the truss, row after row of seats. Then the part that matters: people.
> We compose experiences.
>
> A paper-cut film made frame by frame in code, with an original score.

#PurpleHatEvents #WeComposeExperiences #PaperCut #EventDesign #HyderabadEvents

## Open items

- **Composition ids:** `PheMedium-paper-cut` and `PheMedium-paper-cut-16x9`. Remotion rejects underscores, so the requested `PheMedium_paper_cut` is not a legal id. Both are registered in `src/phe/PheRoot.tsx`.
- **Render entry:** both compositions now list correctly through `src/phe/entry.ts`. At render time that entry was briefly broken (another medium had registered an id with an underscore), so this film was rendered through its own entry, `src/purplehat/mediums/paper-cut/entry.ts`:
  - `npx remotion render src/purplehat/mediums/paper-cut/entry.ts PheMedium-paper-cut out.mp4 --browser-executable=<chrome-headless-shell> --concurrency=2`
  - then `python3 src/purplehat/mediums/paper-cut/score.py score.wav`, and mux with `-map 0:v -map 1:a`.
- **URL:** `purplehatevents.in` is shown as in the kit, still **to confirm** with the client.
- **No invented content:** no event names, clients or numbers appear in the film.
