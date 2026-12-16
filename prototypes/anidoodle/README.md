# The Making Of: a drawing wall that draws your drawing back

**Concept.** A wall of numbered drawings, laid out like a specimen sheet: *No. 001, No. 002 …* Draw something on the wall with a finger, or on your phone, and lift the pen. The wall then draws it again, as a film of it being made, in the medium's own order. Ink & wash puts down the pencil construction, then washes that bloom out from where the brush touched, then the nib stroke by stroke at your own hand's pace. Risograph rolls two ink drums across the sheet. Pixel grid blocks in the masses, then the line, then the highlights. The drawing then files itself into the mural as the next numbered plate. Every few drawings, the whole wall wipes clean and replays itself in the order everything was drawn, ending on one line: *18 hands. One wall.*

The idea comes from [anidoodle](https://github.com/alexgreensh/anidoodle): a picture is a score of marks, and its making-of film replays those marks the way an artist in that medium works ("marks are made, never faded"). Here the score is the guest's own drawing, timing included.

| | |
|---|---|
| **Target output** | 1920×1080 projection or LED wall, landscape. Also composes at 4K, portrait 1080×1920 (totem or LED column) and custom LED maps. |
| **Venue** | A Digital Doodles Wall or Mural Wall at launches, brand activations, expo booths and conference lounges. |
| **Attract** | A full wall of drawings. Every 3 s one plate quietly redraws itself, so the wall is always being made. A CTA pill reads *Draw something. The wall draws it back.* |
| **Engage** | The guest's line appears instantly in ink, and the mural steps back. On pen-up (1.2 s), their drawing vanishes to bare paper and is redrawn in the chosen medium where they drew it, at least 0.4 × the wall height. Each nib stroke plays a soft pentatonic note. |
| **Payoff** | Two moments. The first is per guest: their drawing redrawn and filed as *No. 0xx*, flying into its plate, and exportable as a 9:16 reel. The second is collective, every N drawings: a ruled line wipes the sheet, all plates replay in order, accelerating, and a closing line with the count lands with a bell chord. |
| **Reset** | Back to Attract after the replay, or after 25 s idle. The wall persists: drawings are archived in the browser and survive reloads. |
| **Art direction** | Under PhE (light, the default), a Warm White paper ground with Violet ink, a flat pale-violet wash and muted pencil. Flat colour only: no gradients, glow or vignette. The only blue is the CTA's dot. DM Sans, an editorial layout (title and count header, medium caption, logo), and numbered plates. Under PhE night, Warm White ink on #07060A with grey washes. Client themes take their accent as the wash. |
| **Motion** | Pencil 0–24 % of the film, washes 18–50 % (radial bloom, ragged edge), nib 44–100 % using the guest's recorded timing (rests between strokes kept but bounded). Fly-in uses inOutCubic over 0.85 s. |
| **Sound** | A Tone.js pluck per stroke (pitch follows height on the sheet), a soft pad under the washes, a bell when a plate lands, and a rising run and chord in the wall replay. |

## Run

```bash
cd prototypes && python3 -m http.server       # http://localhost:8000/anidoodle/
# ?demo=1 two demo guests draw a fish and a rocket · ?theme=phe (night) · ?theme=gallery
# ?theme=../_kit/themes/example-client.json · ?output=portrait | 4k | 2304x384
node _tools/check.mjs anidoodle 5000 demo=1
node _tools/capture.mjs anidoodle             # showcase.mp4 (20 s), poster.jpg, preview.png
```

Files:
- `main.js`: the piece (layout, input to drafts, replays, wall replay, archive, operator tools).
- `doodles.js`: the drawing score. It holds 20 hand-drawn motifs for the sample wall and demo guests, and does the preparation (smoothing, resampling, nib ribbons with taper and speed, wash shapes, the pixel raster, and the film timeline).
- `media.js`: the three hands.
- `export.js`: the reel and archive exporters.

## Controls

- **Touch wall / mouse / pen:** draw anywhere. Strokes within 0.2 × the wall height of an open drawing join it. Lifting for *Finish after pen up* seconds finishes the drawing. Taps shorter than 4 % of the wall height are ignored. Up to 6 people can draw at once, and each gets their own drawing.
- **Phones:** run `node _kit/relay/server.mjs 8787`, open the printed URL on phones, then in the panel enable **Input → Phone controllers**. Each phone draws across the whole wall.
- **Operator panel: C** (or triple-tap top-left).
  - **Piece:**
    - Medium: Ink & wash, Risograph or Pixel grid. This is a whole-wall setting, so every plate is redrawn in the new hand.
    - Replay speed, finish delay, and wall replay every N drawings (default 8).
    - Idle redraw interval, mural dim while drawing, keep pencil construction.
    - Pixel grid cells, plate numbers, start from the sample wall.
  - **Archive:**
    - **Export reel (9:16, making-of)**: the latest guest drawing, or drawing No. N, as a 1080×1920 MP4 or WebM. It shows *Drawn live · event name*, the drawing being made, its number and medium, and the logo.
    - **Save wall as PNG.**
    - **Export / Import archive JSON**: every drawing with its stroke timing, so a wall can be replayed or reprinted later.
    - **Clear the wall** (the archive is kept) and **Load sample wall**.
  - **Kit:** output preset, corner pin, theme / client JSON, idle timeout, volume, and **Trigger payoff now**.
- **Copy** (overridable from a client theme's `copy`): `title`, `cta`, `count` (`{n} drawings`), `payoff` (`{n} hands. One wall.`), `numberPrefix`, `event` and `reelTop` (both used on reels).

## Venue setup

- **Touch wall (recommended):**
  - A 2×2 m to 4×2.25 m rear- or front-projected surface with an IR touch frame (e.g. a 4-point IR overlay sized to the screen, USB HID multi-touch), or a 75–86" multi-touch LED/LCD.
  - Projection: a 6,000+ lumen laser projector, short throw (0.5–0.8:1), mounted high to keep shadows off the drawing hand. For front projection, mount it as close to the wall as the throw allows, angled down.
  - Light ground: keep room light off the surface. The Warm White paper look holds up to about 300 lux ambient at 6,000 lumens on 3 m.
- **Phone mode (no touch hardware):** any screen plus the relay. A QR on a stand points to the relay URL on the venue Wi-Fi.
- **LED:** P2.5 or finer for the plate numbers. Plate text is 0.0155 × the wall height, which is 17 px at 1080. Use the night theme on LED.
- **PC:** a mid-range laptop (integrated GPU is fine: it is Canvas 2D with cached plates). Chrome in kiosk mode (`--kiosk --autoplay-policy=no-user-gesture-required`). Serve `prototypes/` locally, with no internet needed.
- **Install:**
  1. Open the piece and press C.
  2. Output preset → corner pin (drag the handles).
  3. Pick the medium and the theme (client JSON for a brand).
  4. Set the idle timeout and the wall replay interval.
  5. Turn on kiosk fullscreen.
  6. Export the settings JSON.
  7. At the end of each session, export the archive JSON.
- **Content ops:** a staffer exports reels for guests (AirDrop or a QR to a shared folder) and for the brand's socials. The poster-style PNG of the full wall is the event's closing image, and it can be printed (each plate is vector-clean at any size if re-rendered from the archive).

## Serves

- The PurpleHat installations **digital-doodles-wall** (the core loop) and **mural-wall** (the archive builds one mural over a whole event, and the wall replay is the closing moment).
- **Reels content**: guest making-of reels and wall timelapses.
- **Client pitches**: the client theme JSON swaps palette, logo and copy.
- The **merch-takeaway** path: prints of a guest's plate or of the full wall.

## Differences from the reel and the repo

The reel shows anidoodle, an agent skill (Claude Code, Codex and others) that writes illustrations and drawing films as code in 32 styles. This piece is not anidoodle and uses none of its code. It takes the core principle (a drawing is a timed score, and the film replays it in the medium's order with "a hand's pace") and applies it to live guest input, plus a wall-scale replay and an archive. For bespoke brand films, title cards or a drawn launch video, use anidoodle itself in Claude Code. See the library entry.

## Credits

- Original code, written for PurpleHat Events.
- Concept credit: **anidoodle** by Alex Greenshpun (github.com/alexgreensh/anidoodle, Apache-2.0, reviewed at commit 4c782c8). No code, assets or style recipes were copied.
- Kit: `_kit` (DM Sans under SIL OFL, Tone.js MIT, vendored).
- The demo motifs are original parametric drawings in `doodles.js`.
