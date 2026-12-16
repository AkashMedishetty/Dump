# PhE business card: Core

A cotton triplex with an Electric Blue core. The PhE strokes are bitten in violet letterpress, and the three dots are holes punched through the face ply into the blue. The same blue shows as a hairline on every edge.

```bash
npm install && node src/build.mjs
```

That one command writes:
- `print/*.pdf`: vector plates, 89 × 51 mm with r 1.10 corners, 3 mm bleed and crop marks.
- `mockups/*.png`: three.js renders (progressive accumulation of soft light, sky occlusion and depth of field) in headless Chromium. Takes about 40 min on 4 CPU cores (software WebGL). Shots: `core-hero`, `core-flatlay`, `core-macro` (one dot well), `core-edge` (the blue seam), `core-fan-1..3` (pick-up / fan sequence).

Partial builds:
- `node src/build.mjs plates` builds the plates only.
- `node src/build.mjs mockups hero,macro --draft` renders the named mockups at 40 % size with 12 frames.

| Path | |
|---|---|
| `SPEC.md` | Vendor print specification: stock, order of operations, plates, tolerances, INR cost, vendors |
| `src/design.mjs` | All geometry, in mm. The mark comes from `guidelines/src/lib.mjs` (master `logo-geom.js`, read-only, never retraced). Type is outlined with opentype.js |
| `src/plates.mjs` | PDF plates (Playwright `page.pdf`, `preferCSSPageSize`, DM Sans via `@font-face`) |
| `src/scene/scene.js` | Renderer. Real 3-ply geometry with punched wells. Letterpress is a height field from the plate artwork, with bump and self-shadow march. Procedural cotton, limestone and paper sweep. Soft window light, sky occlusion, depth of field and anti-aliasing come from jittered accumulation |
| `src/shots.mjs` | Camera, light and card layout for each mockup |

The contact details are placeholders.
