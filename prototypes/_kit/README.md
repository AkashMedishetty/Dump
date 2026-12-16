# `_kit` — production runtime for installation prototypes

Plain ES modules with no build step and no CDN. Everything runs from a static server in `prototypes/`:

```bash
cd prototypes && python3 -m http.server        # open http://localhost:8000/<id>/
node _tools/check.mjs <id> 5000 demo=1          # no console errors, writes <id>/preview.png
node _tools/capture.mjs <id>                    # showcase.mp4 + poster.jpg + preview.png
```

Read `../PRODUCTION-STANDARD.md` first. `../_example/` (Gather) is the reference piece and uses every feature. `../_template/` is the starting point: `cp -r prototypes/_template prototypes/<id>`.

## Quick start

```js
import { createPiece, clamp, lerp, ease } from '../_kit/index.js';

createPiece({
  id: 'my-piece', title: 'My piece',
  output: '1080p',                 // '1080p' | '4k' | 'portrait' | 'floor' | 'WxH' (LED pixel map)
  renderer: '2d',                  // '2d' | 'webgl2' | 'three' (pass THREE) | 'none'
  inputs: ['pose', 'pointer'],     // 'pointer' 'hands' 'pose' 'segment' 'mic' 'phone'
  params: { speed: { label: 'Speed', value: 1, min: 0, max: 3 } },
  copy: { cta: 'Step in', payoff: 'People + places = experiences' },
  states: { idle: 20, payoffDur: 6 },
  payoff: (k) => k.input.people.length >= 2,
  capture: { dur: 16, poster: 11 },
  demo: { script: [[0, 0], [3, 1], [7, 2], [14, 0]] },
  setup(k) { k.cta = k.ui.prompt(k.theme.copy.cta); },
  update(dt, t, k) { k.cta.show(k.states.state === 'attract'); },
  draw(k, t) { const g = k.ctx; g.fillStyle = k.theme.colors.bg; g.fillRect(0, 0, k.W, k.H); },
});
```

### Rules every piece must follow

1. **Draw in output pixels.** Use `k.W × k.H`, not the window size. Use `k.u = min(W, H)` for sizes so that 1080p, 4K, portrait and LED maps all compose. In 2D the transform is already set to output px, including render scale.
2. **Time comes from the clock.** Use `t` and `dt`. Never use `Date.now()`, `performance.now()`, `setTimeout` or CSS transitions/animations for anything visible, or capture will not be deterministic.
3. **Randomness:** `Math.random` is seeded in capture mode. `k.rng()` is a seeded PRNG in every mode.
4. **Simulation goes in `update(dt)`. Rendering goes in `draw()`.** Capture calls `update` in fixed 1/60 s steps, then `draw` once per frame. In real time, `dt` is the frame time, clamped to 0.05.
5. **Scale cost with `k.quality`** (0..1, adaptive: particle counts, passes, line counts). In capture it is fixed at 1.
6. **Guest text** comes from `k.theme.copy.*`, with your defaults in `copy`, so a client theme can replace it. Use `k.ui`, never your own DOM text.
7. **No debug UI for guests.** Operator controls go in `params` (the panel, key **C**).
8. If the piece keeps state outside the kit, implement `reset(k)` so `render(t)` can rewind.

## `createPiece(def)` → `Promise<k>`

The function wires all of the modules together, registers the kit settings in the panel, and exposes the capture contract.

| def field | meaning |
|---|---|
| `id`, `title` | The id is the folder name and the localStorage namespace. The title appears in the panel header. |
| `output` | Default output preset. URL `?output=` and the panel override it. |
| `renderer`, `THREE`, `antialias`, `alpha`, `maxScale` | Stage context. `'three'` creates `k.renderer` (WebGLRenderer) on the stage canvas. |
| `inputs` | Requested sources. Camera models are lazy-loaded only if they are listed here and the input mode isn't demo or pointer. |
| `mic: true` | Show the mic gain slider even if `'mic'` is not in `inputs`. Turn the mic on later with `k.input.enable('mic')`. |
| `params` | `{ key: { label, value, min, max, step, options, type, section } }`. The type is inferred from `value`: a number gives a slider, a boolean a switch, `'#rrggbb'` a colour, and `options` a select. Read them live via `k.params.key`. |
| `copy` | Default guest strings. They are merged under the theme's `copy`. |
| `theme` | Default theme name: `'phe'`, `'phe-light'` or `'gallery'`. |
| `states` | Options for `createStates`: `idle`, `payoffHold`, `payoffDur`, `cooldown`, `resetDur`, `fade`, `engageAfter`. |
| `payoff(k)` → bool | The payoff condition. It must hold for `payoffHold` seconds. |
| `presence(k)` → bool | Overrides "someone is here". The default is `k.input.present`. |
| `demo` | `{ script: [[t, count], ...], period, seed }` for the synthetic people. |
| `capture` | `{ dur, poster }` sets `window.DUR` and `window.POSTER_T`. |
| `audio` | Set to `false` to skip audio entirely. |
| `setup(k)` (may be async), `update(dt,t,k)`, `draw(k,t)`, `onState(state,prev,k)`, `resize(w,h,k)`, `reset(k)` | Hooks. `resize` fires when the output preset or render scale changes. |

**`k` (the context):** `W`, `H`, `u`, `t`, `quality`, `ctx` (2D), `gl`, `renderer`, `canvas`, `stage`, `clock`, `input`, `states`, `theme`, `ui`, `panel`, `params`, `audio`, `rng`, `capture`, `demo`, `seed`, `id`. It is also available as `window.KIT` for debugging.

**URL flags:** `?demo=1` (synthetic input), `?capture=1` (no loop: `render(t)` drives it), `?output=4k|portrait|floor|1920x1080|2304x384`, `?theme=phe|phe-light|gallery|path/to/client.json`, `?seed=N`, `?panel=1` (open the panel).

**Keys:** **C** toggles the panel (or triple-tap the top-left 120 px), **F** toggles fullscreen and **Esc** closes the panel. With corner pin on, drag the handles; arrow keys nudge by 1 px (10 px with Shift) and Tab moves to the next corner.

## Modules

### stage.js

`createStage({ output, renderer, THREE, antialias, alpha, capture, adaptive, maxScale })` → stage

- `stage.w`, `h`: output px. `stage.floor`: true for the floor preset. `stage.scale`: render scale (adaptive 1 → 0.6). `stage.pxW`, `pxH`: backing-store size.
- `stage.canvas`, `ctx`, `gl`, `renderer`, `overlay` (DOM layer in output px), `root`.
- `stage.setOutput('1080p' | '4k' | 'portrait' | 'floor' | 'WxH' | {w, h})` and `parseOutput(o)`. `PRESETS` lists the presets.
- `stage.begin2D()` resets the 2D transform to output px. createPiece calls it before `draw`.
- `stage.toOutput(clientX, clientY)` and `stage.toClient(x, y)` convert coordinates. They account for letterbox, rotation and corner pin.
- Warp: `stage.setRotation(deg)`, `setCorners([[x, y] ×4] | null)` (window-normalised 0..1, in the order TL, TR, BR, BL), `resetWarp()`, `editWarp(bool)`, `onWarp(fn)`.
- Quality: `stage.quality` (0..1), `stage.fps`, `stage.frameMs`, `setQuality(q, fixed)`, `onQuality(fn)`, `onResize(fn(w, h))`.
- Kiosk: `stage.fullscreen(on?)`, `stage.kiosk = { fullscreen, hideCursor }`, `showCursor(bool)`. The context menu, wheel scroll, overscroll, selection and tap highlight are always blocked.
- Raw WebGL2: call `gl.viewport(0, 0, stage.pxW, stage.pxH)` and re-read it in `resize`.
- Corner pin is a projective CSS `matrix3d` on the frame that holds both the canvas and the UI overlay. This means guest text is keystoned along with the picture, at zero GPU cost, and it works for 2D, WebGL and three.js alike.

### clock.js

`createClock({ capture, step = 1/60, maxDt = 1/20, seed })` → clock

- `clock.add({ update(dt, t), draw(t), order })` → `remove()`. `clock.onRewind(fn)`, `clock.start()`, `clock.stop()`.
- `clock.renderAt(t)` simulates fixed steps up to `t`, rewinding to 0 if `t` is earlier, then draws once.
- `clock.t`, `dt`, `frame`, `paused`, `speed`. `rng(seed)` returns a mulberry32 PRNG.

### input.js

`createInput({ stage, sources, mode: 'auto' | 'camera' | 'pointer' | 'demo', demo: { script, period, seed }, settings })` → input

| field | meaning |
|---|---|
| `input.people` | `[{ id, x, y, r, hands: [point], kind, presence 0..1, age, synthetic?, landmarks? }]`. One per body (pose), hand pair (hands only), pointer, phone or synthetic person. |
| `input.points` | `[{ id, x, y, vx, vy, down, kind, personId, age, pinch?, tip?, landmarks? }]`. `kind` is `touch`, `mouse`, `hand`, `wrist`, `phone` or `pen`. Synthetic points use the kind of the source they emulate and set `synthetic: true`. |
| `input.present`, `input.activity` | Someone is here (bool), and a smoothed 0..1 version of it. |
| `input.source` | What is driving right now: `camera`, `pointer`, `phone` or `demo`. |
| `input.mic` | `{ on, level, bands: Float32Array(16), beat }`. The values are synthetic in demo and capture. |
| `input.video`, `input.mask` | The camera `<video>` and the segmentation mask canvas (synthetic silhouettes in demo). |
| `input.drawVideo(ctx, alpha)`, `input.drawMask(ctx)` | Draw these mapped to output px, with the ROI and mirror applied. |
| `input.keys` | A Set of keys that are currently down. |
| `input.on(event, fn)` | Events: `enter` (person), `leave` (person), `tap` ({x, y}), `key`, `phone` (raw message), `camera` (status), `cameras` (device list). |
| `input.enable('mic' | 'phone' | 'hands' | …)` | Turn a source on lazily. |
| `input.setMode(m)`, `input.set(key, v)` | Runtime changes. createPiece's panel calls these. |
| `input.sendPhone(msg)`, `input.status`, `input.cameras` | Phone messages, camera and model status (`off`, `starting`, `live`, `lost`, `denied`), and the camera list. |
| `createSynthetic({ seed, script, period, floor })` | Returns `(t, W, H) → people`. It is a pure function of time. |

- **Fallback chain:** in `auto` mode, a camera that is denied, unplugged or stalled (3 s without frames) logs one warning. Pointer and touch keep working, and the piece falls back to attract via the idle timeout. The camera retries every 4 s and on `devicechange`. The panel setting "Auto demo after N s" runs synthetic people when no real input arrives (for pitch screens). `?demo=1` forces demo mode.
- **Camera mapping:** camera coordinates are mapped through the ROI (operator panel → Calibration, with a live preview) and the mirror setting, into output px.
- **MediaPipe** is loaded from `../_lib/mediapipe/` (local wasm). The models load from `storage.googleapis.com`, with the GPU delegate and a CPU fallback. Hands: palm centre as `x, y`, index tip as `tip`, and `pinch` 0..1 (`down` when pinching). Pose: torso centre and `r`, with wrists as points (`down` when raised).

### states.js

`createStates({ idle, payoffHold, payoffDur, cooldown, resetDur, fade, engageAfter })` → states

- `states.state` is `'attract' | 'engage' | 'payoff' | 'reset'`. `states.time` is the time spent in the current state.
- `states.progress` runs 0..1 through payoff and reset (and the idle countdown in engage). `states.idle` is the time since presence.
- `states.mix.attract`, `.engage`, `.payoff` and `.reset` are eased cross-fade weights. Animate on these.
- `states.on(fn(state, prev))`, `states.go(name)`, `states.trigger()` (force the payoff), `states.set(key, v)`.
- The flow: attract → (presence) → engage → (payoff condition held) → payoff → (after `payoffDur`) engage if anyone is present, otherwise reset → attract. Engage → reset after `idle` seconds with nobody present.

### theme.js

`createTheme(nameOrObjOrUrl, { copy })` → theme

- Built-in themes are `THEMES.phe` (Night Ink background, Warm White ink, Violet primary, Electric Blue accent), `'phe-light'` and `'gallery'` (neutral). `BRAND` holds the brand hex values.
- `theme.colors.{bg, ink, primary, accent, muted}`. Helpers: `theme.rgb(k)` → [r, g, b], `rgba(k, a)`, `mix(k1, k2, t)` and `fontCSS(px, weight)`.
- The CSS variables `--kit-bg`, `--kit-ink`, `--kit-primary`, `--kit-accent`, `--kit-muted` and `--kit-font` are set on `:root`. DM Sans is loaded from `_kit/fonts/DMSans.ttf` (variable weight).
- `theme.copy`: piece defaults merged with the client copy.
- `theme.logo`:
  - `kind`: `'phe'`, `'svg'` or `'none'`. `aspect` is h/w.
  - `draw(ctx, x, y, width, { color, dotColor, alpha, align: 'center' })`.
  - `html({ color, dotColor })` returns SVG or img markup.
  - `points(n, { seed })` returns n evenly spread points (`x` 0..1, `y` 0..aspect), with `accent` set on the PhE dots. It works for any client SVG.
  - The PhE mark is drawn from `brand/logo-geom.js`, the brand geometry copied verbatim, so it is never retraced.
- `theme.set(nameOrObjOrUrl)` (Promise), `theme.onChange(fn)`, `theme.ready`.
- **Client theme JSON** (see `themes/example-client.json`). URLs inside it are resolved relative to the JSON file:

```json
{ "name": "acme", "label": "Acme", "colors": { "bg": "#0E1A17", "ink": "#EEF3EE", "primary": "#1F4D3F", "accent": "#E8B04A", "muted": "#8FA89C" },
  "font": { "family": "Acme Sans", "url": "fonts/acme.woff2" }, "logo": { "url": "acme-logo.svg" },
  "copy": { "cta": "Step in", "payoff": "Better together" } }
```

There are two ways to load one: from the panel (Experience → "Load client theme JSON…", which is stored in localStorage) or with `?theme=path.json`. Switching theme must not break the composition. Use `onChange` to rebuild cached sprites, gradients and logo points.

### panel.js

`createPanel({ id, title })` → panel. createPiece makes one per piece.

- `panel.add(key, spec)` → value. `spec.type` is `number`, `bool`, `select`, `color`, `text`, `button` or `hidden`. Other fields: `label`, `value`, `min`, `max`, `step`, `options`, `section`, `format`, `onChange`.
- `panel.get(k)`, `panel.set(k, v, { silent })`, `panel.on(k | '*', fn(v, k))`, `panel.setOptions(k, opts)`, `panel.show(k, bool)`, `panel.button(key, label, text, fn, section)`, `panel.mount(section, element)`, `panel.hint(section, text)`.
- `panel.open()`, `close()`, `toggle()`, `isOpen`, `onOpen(fn)`, `status(fn → html)`, `export()` → JSON, `import(obj)`, `resetDefaults()`.
- Values persist in `localStorage['kit:' + id]`. The footer has Export, Import and Defaults buttons.
- Kit sections are added automatically:
  - **Output:** preset, custom W/H, rotation, adaptive quality, kiosk fullscreen, hide cursor.
  - **Input:** source, camera device, mirror, sensitivity, auto-demo, phone relay, mic gain.
  - **Calibration:** corner pin, camera ROI, live camera preview.
  - **Experience:** theme, client theme loader, idle timeout, volume, trigger payoff.
  - **Piece:** your params.
- The status line shows fps, quality, resolution, state, input source, people and camera status.

### audio.js

`createAudio({ enabled, volume })` → audio. Tone.js is loaded lazily on the first pointer or key event, so autoplay is safe. Audio is a no-op in capture.

- `audio.voice(kind, opts?, { reverb, volume })` → `{ play(note, dur, vel, when), attack(note), release(note), set(opts), sendAmount(x), node }`. The kinds are `pluck`, `bell`, `pad`, `fm`, `membrane`, `noise` and `sampler` (`opts.urls`, `opts.baseUrl`). A voice can be created in `setup`; it stays silent until audio is unlocked.
- `audio.setVolume(0..1)`, `audio.reverb(x)`, `audio.ready` (Promise), `audio.unlocked`, `audio.Tone`.
- The chain is voice → dry + reverb send → limiter → master volume. The panel volume is wired in.

### ui.js

`createUI({ stage, theme })` → ui. The type is DOM-based, lives in `stage.overlay` (so it is corner-pinned with the picture), is sized in output px and is styled by the theme.

- Positions are `at: [fx, fy]`, fractions of the output. Sizes are px if ≥ 2, otherwise a fraction of `u`. Other options: `align: 'left' | 'center' | 'right'`, `valign`, `color` (a theme key or CSS colour), `weight`, `tracking`, `upper`, `maxWidth`, `rotate` (useful for floors) and `fade` (in seconds).
- `ui.title(text, o)`, `ui.text(text, o)`, `ui.caption(text, o)` (small uppercase), `ui.prompt(text, o)` (a CTA pill with a breathing accent dot), `ui.qr({ at, size, label })` (a placeholder) and `ui.logo({ at, width, color, dotColor })`.
- Item methods: `item.set(text)`, `show(on = true, { delay })`, `hide()`, `move([fx, fy])`, `remove()`, `el`, `opacity`.
- Fades and the prompt pulse run on the clock, so they are deterministic in capture. Call `show()` every frame from `update`; it is idempotent.

### Phone relay (optional, zero dependencies)

```bash
node prototypes/_kit/relay/server.mjs 8787    # prints http://<lan-ip>:8787/ for phones
```

Phones open that URL and get a touchpad. In the panel, enable Input → "Phone controllers" (set the relay URL if the relay runs on another machine). Each phone becomes a person with one `kind: 'phone'` point while it is touching, and for 3 s after. Custom messages arrive on `input.on('phone', fn)`. Send to phones with `input.sendPhone({ t: 'text', text: 'Hi' })` or `{ t: 'buzz', ms: 30 }`, adding `to: id` to target one phone. The WebSocket implementation is hand-written RFC 6455, so it has no npm dependencies.

## Capture contract

The piece's side (createPiece does this for you):

- `window.READY === true` once fonts, theme, logo and `setup()` are done.
- `window.DUR` is the film length in seconds (`def.capture.dur`, default 16). `window.POSTER_T` is the poster moment (`def.capture.poster`, default 0.66 × DUR). `window.KIT_OUTPUT` holds the output size.
- `window.render(t)` is deterministic: it steps the simulation in fixed 1/60 s steps up to `t` and draws once. With `?capture=1` there is no rAF loop, adaptive quality is fixed at 1, Math.random is seeded, audio is off, the camera and phones are never touched, and input is the synthetic script.
- `def.demo.script` must take the film through **Attract → Engage → Payoff**. The default is `[[0, 0], [0.2D, 1], [0.45D, 2], [0.88D, 0]]`. Put `capture.poster` at the payoff's best moment.

The tool's side:

```bash
node prototypes/_tools/capture.mjs <id> [--dur 15] [--w 1920 --h 1080] [--fps 30] [--poster 11] [--keep] [--crf 18] [--max-mb 6]
```

1. It serves `prototypes/` and opens `<id>/index.html?capture=1&demo=1` in headless Chromium (fake camera and mic, SwiftShader).
2. It waits for READY, then calls `render(i / fps)` for each frame and takes a JPEG screenshot. Frames go to the scratchpad `capture/<id>/`.
3. It writes these files into `prototypes/<id>/`:
   - `showcase.mp4`: H.264 High, yuv420p, faststart, at most 6 MB. A fast probe predicts the CRF, then the final encode uses `-preset slow`.
   - `poster.jpg`: a full-resolution PNG grab at POSTER_T.
   - `preview.png`: 1280×720, letterboxed.
4. It deletes the frames unless `--keep` is given.
5. The film size is the piece's output fitted inside 1920×1080 (landscape) or 1080×1920 (portrait), unless `--w`/`--h` are given. Those set `?output=WxH`, so compose relative to `W`, `H` and `u`.
6. Page errors abort the capture.

Slow frames are fine because there are no timeouts per frame. On SwiftShader, Gather runs at about 100 ms per frame, so the whole capture plus encode takes about 1.5 min.

Review it: open `poster.jpg` and use `--keep` to read 2–3 frames, then iterate.

## Notes and gotchas

- **Three.js:** you need the import map in `index.html` (see `_template/index.html`). With `renderer: 'three', THREE`, `k.renderer` is ready in `setup`, and the kit handles `setPixelRatio`/`setSize`. Update your camera aspect in `resize`. Call `k.renderer.render(scene, camera)` in `draw`. `preserveDrawingBuffer` is set in capture automatically.
- **p5:** p5 owns its own canvas and loop, so it does not fit the kit. Use `renderer: '2d'` (the Canvas 2D API) instead.
- **Floor preset:** `stage.floor` is true. Synthetic people then wander across the whole area. Avoid an "up" direction, and use `rotate` on UI items to face audiences.
- **LED maps:** use `output: '2304x384'` (or set Custom in the panel). Text and line weights stay in output px, so check legibility at the real pixel pitch.
- **Rotation 90/270:** for portrait screens driven by a landscape signal, set Panel → Rotation. It also corrects pointer mapping.
- **Background tabs:** the real-time `dt` is clamped to 0.05 s, so the simulation never explodes after a stall.
- **Console errors fail `check.mjs`.** The kit only `console.warn`s for expected failures (camera denied, model offline, relay down).
- **Assets:** `fonts/DMSans.ttf` (SIL OFL). `brand/logo-geom.js` and `brand/phe-mark-*.svg` are copied from `purplehat/brand/`; re-copy them if the brand changes. `themes/example-client.json` is a fictional client used for testing.
