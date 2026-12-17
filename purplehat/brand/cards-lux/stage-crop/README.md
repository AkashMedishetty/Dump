# PhE business card: Stage Crop

One letter, under the lights. The card is Night Ink soft-touch with the master **h** at 4.4× running off the top edge. Its strokes carry a 40 µm gloss that flashes when the card is tilted, and the one Electric Blue dot sits under a 180 µm clear dome, like a drop of light. The finish is digital (MGI JETvarnish 3D), so every team member can hold a different crop, and together the cards rebuild PhE. The CTO holds the h.

```bash
npm install && node src/build.mjs
```

That one command writes:
- `print/`: 49 vector PDFs, all at 89 × 51 mm trim with 3 mm bleed, crop marks and a slug.
  - **CTO card** (`h-dot/`): front composite, 3 ink separations, soft-touch LAM, JV-A stroke gloss and JV-B dot dome.
  - **Back** (`back/`): composite, violet and blue separations, trim/mount.
  - Two proofs with trim and safe guides.
  - **Team set** (`team/`): the same front plate set for the other five crops, plus an overview. There are six crops with exactly one dot each, in two rows of three, and each row laid edge to edge rebuilds PhE.
- `mockups/`: three.js renders in headless Chromium (SwiftShader WebGL), with progressive accumulation for soft light, depth of field and anti-aliasing.
  - `hero`, `flatlay`, `macro` and `system` (the six crops as two rows, each rebuilding PhE).
  - `tilt-1`, `tilt-2`, `tilt-3`: the gloss flash moving across the strokes as the viewing angle changes.

A full build takes about 8 minutes on 4 cores.

Partial builds:
- `node src/build.mjs plates` builds the PDFs only (about 15 s).
- `node src/build.mjs mockups hero,macro --draft` renders the named shots at 40 % size with 8 frames.
- `node src/build.mjs mockups hero --scale=0.5 --frames=16 --out=/tmp/x` sets the size, frame count and output folder.

| Path | |
|---|---|
| `SPEC.md` | Vendor print specification: stock, colour, order of operations, plate list, tolerances, INR cost, vendors, rationale |
| `src/design.mjs` | All geometry in mm. The six crops are the master `brand/logo-geom.js` at 0.400 mm/unit plus a per-crop offset (`CROPS`: L, T). The build checks that each crop has exactly one dot in the trim. Lines and arcs are parsed from the master centre-lines for the renderer. Imports `guidelines/src/lib.mjs` (read-only), so the mark is never retraced. |
| `src/plates.mjs` | Plate and proof PDFs via Playwright `page.pdf` with `preferCSSPageSize`. DM Sans is embedded via `@font-face` from `brand/fonts/DMSans.ttf`. |
| `src/scene/scene.js` | Renderer. The card front is an exact signed-distance evaluation of the master strokes (not a texture), so it stays sharp at macro. It has soft-touch sheen and micro-grain, a clearcoat varnish with a 40 µm shoulder, a lathe-modelled 180 µm lens dome, soft scrim reflections, a layered paper edge and a procedural honed basalt. |
| `src/shots.mjs` | Camera, light and card layout for each mockup. `HERO='{...}'` and `MACRO='{...}'` environment overrides are available for look development. |

The contact details are placeholders (`PERSON` in `src/design.mjs`, mirroring `guidelines/src/print.mjs`).
