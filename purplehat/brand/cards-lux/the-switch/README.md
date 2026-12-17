# PhE business card: The Switch

You hand it over OFF and they switch it ON. The card is a violet sleeve with one small capsule slot. Pull the Warm White insert 9 mm by the thumb notch and the Electric Blue circle (the person) slides along the capsule (the place) from a dark track to a lit one, with a click at each end.

```bash
npm install && node src/build.mjs
```

That one command writes:
- `print/*.pdf`: 13 vector plates, all generated from one geometry file.
  - Dies for the front ply, back ply, rails and insert.
  - The insert print as a composite and as two separations.
  - The letterpress back, a glue map, two front proofs (OFF and ON), and an A4 mechanism and assembly drawing.
  - 3 mm bleed and crop marks on every plate.
- `mockups/*.png`: three.js renders in headless Chromium using software WebGL, with progressive accumulation for soft light, sky occlusion, depth of field and anti-aliasing. The shots are `hero`, `flatlay`, `macro` and `seq-1-off`, `seq-2-half`, `seq-3-on`, plus `the-switch-sequence.png`, a board of the three pull frames side by side.
- `mockups/the-switch-loop.mp4`: a 3-second 4:5 reel previz. It needs ffmpeg.

The full build takes about 35 minutes on 4 CPU cores.

Partial builds:
- `node src/build.mjs plates` builds the plates only. It takes about 2 s.
- `node src/build.mjs mockups hero,macro --draft` renders the named shots at 40 % size with 10 frames.
- `node src/build.mjs mockups hero --scale=0.5 --frames=16 --out=/tmp/x` sets the size, frame count and output folder.
- `node src/build.mjs board` rebuilds the sequence board from the three seq frames.
- `node src/build.mjs loop [--draft]` builds the reel loop only.
- `OVR='{"key":{"el":20}}' node src/build.mjs mockups hero --draft` overrides any shot setting for look development.

| Path | |
|---|---|
| `SPEC.md` | Vendor print specification: parts and mechanism, stock, colour, order of operations, plate list, tolerances, INR cost, vendors, rationale |
| `src/design.mjs` | All geometry in mm: outlines as arc/line ops, emitted as exact SVG arcs for the plates and as sampled polygons for the renderer. The mark comes from `guidelines/src/lib.mjs` (`markInner`, master `logo-geom.js`, read-only, never retraced). Type is outlined with opentype.js. |
| `src/plates.mjs` | PDF plates via Playwright `page.pdf` with `preferCSSPageSize`. DM Sans is loaded via `@font-face` from `brand/fonts/DMSans.ttf`. |
| `src/scene/scene.js` | Renderer: the real 4-part sleeve (extruded plies with bevelled die-cut edges), a sliding insert, a letterpress height field with self-shadowing, a printed-ink insert, and procedural paper tooth and a dark honed-stone surface (Night Ink linen and walnut are also available: `surface` in `src/shots.mjs`) |
| `src/shots.mjs` | Camera, light and card layout for each mockup, plus the reel loop |

The contact details are placeholders.
