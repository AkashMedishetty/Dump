# Production standard for prototypes

These builds come from the saved-reels ideas. They are not demos: each one should be a finished, venue-ready piece that PurpleHat Events can run at a client event or show in a pitch. If it would look out of place next to work from a top experiential studio, it isn't finished.

## 1. A full experience, not an effect
Every interactive piece has a complete loop:
- **Attract:** a beautiful idle state that draws people in from across the room. It runs forever with no input.
- **Engage:** an instant, legible response to people: camera, touch, phone, mouse or sensor.
- **Payoff:** a moment worth filming, such as a reveal, a crescendo or a shareable output.
- **Reset:** a graceful return to Attract after an idle timeout.

Design the whole scene: composition, depth, lighting, typography, sound and transitions. A single effect on a black background is not enough.

## 2. Real output resolution
- Render at the **target output resolution**, not the browser window size. The presets in `_kit/stage.js` are 1920×1080, 3840×2160, 1080×1920, a floor at 1920×1080 seen from above, and custom (LED wall pixel maps).
- Text, UI and line weights must be sized in output pixels, so they hold up projected 5 m wide.
- Run at 60 fps on a mid-range laptop GPU at 1080p. Use adaptive quality (particle counts, render scale) to keep frame rate up, and show nothing to the audience when it does.

## 3. Taste
- Art direction must be restrained and premium. Avoid default rainbow particles, neon glow soup, stock gradients, Comic-style fonts, debug UI visible to guests, and anything that looks like a code tutorial.
- Pick one clear visual idea per piece and execute it precisely. Use a considered palette of 2–4 colours, good type (DM Sans from the brand kit unless the piece needs another open-licensed font, vendored locally), and easing that feels authored.
- **PhE brand rules (client feedback, non-negotiable):** under the PhE theme, use flat colour only: no gradients, glows, blooms, vignettes or light leaks, and **never a violet or purple background**. The ground is projection-safe black `#07060A` (night) or Warm White/white (light). Violet is for type and strokes. Allow at most one accent blue dot per composition besides the logo's own three. Use the logo from the master geometry only (`k.theme.logo`). Client themes may differ.
- Every piece supports **themes** through `_kit/theme.js`: PhE (the brand kit: Violet #2A0D6E, Electric Blue #2563EB, Warm White #F4F1EB, Night Ink #1A1033), plus a client theme from JSON (logo SVG, colours, font, copy). Switching theme must not break the composition.

## 4. Operator-ready
- **Hidden operator panel** (press `C`, or triple-tap the top-left corner) for:
  - output preset and resolution;
  - input source, camera choice and sensitivity;
  - corner-pin or keystone calibration for projection, and the camera region of interest;
  - theme, idle timeout and audio level.
  Settings persist (localStorage) and can be exported or imported as JSON.
- **Kiosk-safe:** fullscreen, no cursor, no context menu, no scrollbars, and it survives a camera unplug or permission denial by falling back to Attract.
- **Graceful input fallbacks:** camera → mouse/touch → automatic demo. `?demo=1` drives the piece with synthetic input.

## 5. Proof
- The piece exposes the capture contract from `_kit/clock.js`: `window.DUR`, a deterministic `window.render(t)` driven by synthetic input, and `window.READY`.
- `node prototypes/_tools/capture.mjs <id>` renders a **showcase film** at 1920×1080, 30 fps, 12–20 s, covering Attract → Engage → Payoff. It is saved as `showcase.mp4` (≤ 6 MB), `poster.jpg` (full resolution) and `preview.png`.
- `node prototypes/_tools/check.mjs <id> 5000 demo=1` must report no console errors.
- **Review your own stills and film frames** (Read the poster and two or three frames) and iterate until it is genuinely premium.

## 6. Docs
`README.md` in each prototype covers:
- what it is and the idea behind it;
- how to run it (`cd prototypes && python3 -m http.server`);
- controls and the operator panel;
- **venue setup**: hardware list (projector lumens and throw, camera or sensor placement, LED pixel pitch, PC spec), install steps and calibration;
- which PurpleHat installation it serves;
- credits to the original creator and any repo it builds on, with license notes.

Write original code: never copy from repos with no license or a non-permissive one.

## 7. TouchDesigner and hardware pieces
TouchDesigner can't run here. Deliver:
- a production web build of the same experience to this standard;
- a TD kit: an exact operator network spec, GLSL and Python files, and parameter tables;
- for hardware (sensors, kinetic pieces, LEDs): firmware or sketch code, wiring diagram (SVG), bill of materials, and a software simulator that runs to this standard.
