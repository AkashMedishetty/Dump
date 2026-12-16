# Plotter: "We compose experiences."

A pen plotter draws a conference hall on warm paper: one person in the audience first, in real time, then the
lectern and the LED wall, then the rig, the beams and the truss. The camera pulls back as the plot speeds up. The last
rows of the audience and the dark of the house go in at the very end, and the page turns out to have been drawn around
the PhE mark: the mark is the paper the pen never touched. A Violet marker then inks the mark along its master centre
lines, in the brand's stroke order. A blue pen dabs the three dots on the beat. The film cuts to the clean signature:
the primary lockup, with "We compose experiences." plotted glyph by glyph.

| File | What |
|---|---|
| `film-9x16.mp4` | 1080x1920, 30 fps, 18.4 s, H.264 + AAC, sound at -14 LUFS |
| `film-9x16-silent.mp4` | the same picture with no audio track |
| `film-16x9.mp4` | 1920x1080, a recomposition rather than a crop: its own wide hall camera, plate, mark placement, and an end card with the lockup on the left and the tagline on the right |
| `cover.png` | the reveal: the finished drawing with the mark in negative space (frame 309) |
| `sheet.jpg` | 12 stills across the film |

Compositions: `PheMedium-plotter` and `PheMedium-plotter-16x9`, registered in `studio/src/phe/PheRoot.tsx`. Remotion
IDs can't contain `_`, so these replace the requested name `PheMedium_plotter`. Source is in
`studio/src/purplehat/mediums/plotter/`.

## Technique

- **Scene as plotter paths** (`scene.ts`). A small pinhole camera projects a simple 3D hall: proscenium, LED wall with
  its tile grid, drapes, a box truss with six fixtures and their beams, a lectern with a speaker, and curved rows of
  seats with people seen from behind. Every element produces polylines only. Contours use a "0.5" fine-liner
  (1.75 px at 1x) and hatching uses a "0.2" (0.95 px). Tone comes only from hatch spacing and cross-hatching. People
  get a rim of untouched paper where the stage light catches their heads and shoulders.
- **Hidden-line removal, ln-style.** Elements are emitted from near to far. Each line is chopped into 0.6 px samples
  and tested against an occupancy mask of everything nearer, and the visible runs are refined by bisection. This is the
  idea from fogleman/ln (chop the path, test each piece, keep the visible runs), written again here for a 2D mask.
- **The mark is reserved before anything is drawn.** Every line stops 3.5 logo units short of the master stroke
  centre lines (stroke 24, round caps) and the dot discs. The geometry comes from `phe-logo.js` with uniform scale
  only, never retraced. That is why the finished drawing leaves PhE as negative space, and why the later marker
  stroke sits in a clean channel with a hair of paper around it.
- **Plot order and plot clock, vpype-style.** Strokes are grouped into layers that follow the story, and each layer is
  sorted with a greedy nearest-neighbour linesort, allowing reversed strokes. Within a row, the pen goes seat by seat
  from left to right, drawing the head, then the shoulders, then the seat back. Each stroke is costed as ink length,
  plus pen-up travel and a servo lift. The film maps frames to this plot clock: real time in the first shot, then an
  exponential time-lapse. The plate edge is drawn last in one sweep.
- **Ink and paper** (`PlotterFilm.tsx`, canvas 2D, deterministic per frame). Night Ink fine-liner lines are
  multiplied onto Warm White. A small ink blot marks where the pen lands, visible in close-up. Paper grain and fibres
  are attached to the paper, so they zoom with the camera, and paper-tooth specks lift the ink. There is no glow,
  blur, gradient or bloom. The pen is drawn top-down as flat shapes (needle tip, cone, cap ring in its ink colour,
  Night Ink barrel), with a flat cast shadow that meets the tip when the pen is down and separates when it lifts.
- **The resolve.** The marker inks the master `Path2D` strokes at stroke 24 with round caps, in the order P, h-stem,
  h-arch, E-top, E-bowl. Each blue dot is a spiral fill that ends as the exact master disc. After the cut the
  wordmark (master outlines) rises through its clip band, as in the kit's draw-drop. The tagline is DM Sans 500 at
  104 px with -0.03 em tracking, hatch-filled glyph by glyph as a plotter fills text. The dots breathe once the card
  has settled.
- **Sound** (`cues.ts` exports per-frame plot data, `score.py` synthesises everything with numpy and scipy, no
  samples). The plotter is the instrument: each pen landing steps the stepper-motor voice to the next note of the
  chord (D major, 90 bpm). Under the time-lapse, the arpeggiator locks to 8th, 16th and 32nd notes as the pen speeds
  up, over a building pulse. There is silence when the last line closes. The marker plays one note per stroke, the
  three dots pop on beat 18, its "and", and beat 19, and the cut on beat 20 lands on D major 9 with a chime. Foley:
  servo clicks, fine-liner scratch shaped by the ink being laid, felt-marker hush, and glyph taps under the tagline.
  The mix is mastered to -14 LUFS integrated with peaks around -2.7 dBFS.

Rebuild:
```bash
cd purplehat/studio/src/purplehat/mediums/plotter
../../../../node_modules/.bin/esbuild cues.ts --bundle --platform=node --format=esm --outfile=/tmp/cues.mjs
node /tmp/cues.mjs 9x16 > /tmp/cues-9x16.json && python3 score.py /tmp/cues-9x16.json /tmp/score-9x16.wav
cd ../../../.. && npx remotion render src/phe/entry.ts PheMedium-plotter out.mp4 --browser-executable=$BX --concurrency=2 --crf=12
# then mux: ffmpeg two-pass x264 at 5.6 Mb/s + AAC 192k (the fine hatching needs the bitrate; this keeps it under 15 MB)
```

## Cuts (30 fps, 90 bpm, 20 frames per beat)

| Frame | Beat | What |
|---|---|---|
| 0 | 0 | Macro. The pen lands at frame 8 and draws one person, in real time. |
| 80 | 4 | The lectern, the speaker, and the LED wall's grid. |
| 140 | 7 | The rig: fixture, beams, truss. Then one continuous pull-back while the plot accelerates. |
| 280–296 | | The plate edge is drawn in one sweep, and the drawing completes. |
| 296–322 | | The reveal holds while the pen leaves along its own axis. |
| 322–358 | | The marker inks the mark, then the camera glides to the end-card framing. |
| 360 / 370 / 380 | 18 / its "and" / 19 | The three blue dots. |
| 400 | 20 | Cut to the clean signature. The tagline is plotted from 408 to 450 and the URL appears at 454. The card settles at about 470 and holds to 552 (2.7 s). |

## References (Idea Library)

- `entries/ln-3d-vector-line-art.md`: fogleman/ln, MIT. 3D-to-vector line art with segment-chopping visibility.
- `entries/vpype.md`: abey79/vpype, MIT. Plotter pipelines: linesort, layers, pen-up travel.
- `entries/fishdraw.md`: LingDong-/fishdraw, MIT. Seeded procedural illustration built entirely from strokes,
  including the hatching.

I studied these through their Library entries (technique descriptions) and did not clone or copy them. All code here
is written for this film.

## What's original

All of it: the hall, its geometry and hatching, the hidden-line pass, the plot planner and clock, the pen, the paper,
the camera and the score. The brand assets used are the master PhE geometry and wordmark outlines from
`studio/src/phe/brand/phe-logo.js`, unmodified, and DM Sans (SIL OFL) from `public/phe/fonts`. There are no
photographs, no third-party footage and no samples. The film shows no real event, client or number. The hall is a
generic conference auditorium.

## Brand checks

- The ground is Warm White paper throughout, with no violet or purple ground. The drawing is Night Ink, the mark is
  Violet and the dots are Electric Blue.
- Texture comes only from the medium: line weight, hatching, paper grain and tooth, and ink blots. There are no glows,
  gradients, blur, bloom or 3D renders.
- The logo uses master geometry and uniform scale only, in the brand's stroke order, and holds for more than 2.5 s
  after settling.
- In 9:16, all text sits inside the safe area: the lockup starts at y 560, the tagline baselines are at 1168 and 1280,
  and the URL baseline is at 1432. The side margin is at least 180 px.
- **The URL `purplehatevents.in` still needs to be confirmed with the client.**

## Instagram caption

Every line on this page was drawn by a pen. A plotter sketched the hall one stroke at a time: the people, the stage,
the light, the dark between the seats. It left one shape untouched. That's how we work: hundreds of small,
deliberate lines that add up to one experience. PurpleHat Events. We compose experiences.

#PurpleHatEvents #WeComposeExperiences #PenPlotter #EventDesign #GenerativeArt
