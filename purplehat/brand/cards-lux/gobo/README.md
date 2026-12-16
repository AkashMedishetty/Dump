# PhE business card: Gobo

A 0.6 mm black PVD stainless steel card with PhE cut through it, like the steel gobo in a stage light. The three dots are filled flush with translucent Electric Blue resin. With a phone torch behind the card, PhE appears on the wall at about 4×: white strokes of light and three blue points.

```bash
npm install && node src/build.mjs
```

That one command:
1. Validates the geometry: type inside the safe zone, column gutters, steel webs ≥ 1× thickness, and the clearance between cut and type. It refuses to write files if a check fails.
2. Writes `print/*.pdf`: vector plates at CR80 trim with 3 mm bleed and crop marks. There is one plate per operation (CUT, RESIN, LASER, OUTLINE), plus composites and a 2:1 production drawing. It also writes `print/cnc/*.dxf|svg` for the etch or laser shop and `print/preview/*.png`.
3. Renders `mockups/*.png`: photoreal three.js scenes, accumulated in headless Chromium (WebGL, SwiftShader), at 3000 × 2000 (the sequence frames are 2400 × 1600). On CPU-only WebGL this takes about 45–60 min.

Partial builds:
- `node src/build.mjs --print` builds the print and CNC files only (seconds).
- `node src/build.mjs --preview` builds print files plus low-resolution mockups in `mockups/preview/`.
- `node src/mockups.mjs --shots hero,macro [--preview] [--out dir]` renders the named mockups.

| Path | |
|---|---|
| `SPEC.md` | Vendor specification: material, order of operations, plates, tolerances, INR cost, vendors, rationale |
| `src/geom.mjs` | Single source of production geometry, in mm. The mark comes from `guidelines/src/lib.mjs` (master `logo-geom.js`, read-only, never retraced). Type is outlined DM Sans 500 via opentype.js |
| `src/print.mjs` | PDF plates (Playwright `page.pdf`, `preferCSSPageSize`, DM Sans via `@font-face`), DXF/SVG exports |
| `src/mockups.mjs` | Shot list and headless renderer driver |
| `src/mockup/scene.js` | three.js scenes. The card is extruded with real through-cuts. It has brushed-steel PVD and laser-ablated type maps, glassy resin dots, and a torch spot light whose light map tints the beam blue only through the resin apertures. Plaster, basalt and limestone are procedural. Area-light soft shadows, depth of field and anti-aliasing come from jittered accumulation |

| Mockup | |
|---|---|
| `mockups/GOBO-01-hero-projection.png` | Hero: the card standing in a hairline slot in a basalt plinth, a torch out of frame behind the camera, and PhE projected about 4× on a charcoal plaster wall. The beam is flagged to the card's outline (as a framed profile spot would be), so the wall shows only the gobo image. The camera focuses on the card, so the projection is slightly soft, as it would be in a real photograph |
| `mockups/GOBO-02-flatlay-front-back.png` | Front and back flat-lay on limestone under a low 30° key, so the 0.6 mm slot walls cast a visible shadow line. The back reads mirrored, as it should |
| `mockups/GOBO-03-detail-basalt.png` | Three-quarter view at about 30° on honed basalt. A raking strip from the left and a strip softbox in the mirror direction bring out the brushed grain, the laser type and the blue resin |
| `mockups/GOBO-04-macro-edge.png` | Macro: the 0.6 mm edge, the slot walls and a resin dot |
| `mockups/GOBO-05a/b/c-*.png` | Sequence with a bare torch lying on the plinth (no flag): torch off → torch on → card turned 50°, which squeezes and skews the projection |

The contact details are placeholders (see `guidelines/src/print.mjs` → `PERSON`).
