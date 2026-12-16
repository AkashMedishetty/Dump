# Living swarm: an anti-slide opener (Bang Motion method)

An 18-second looping opener for our **Living Swarm** installation. It is built from scratch to test the rules of
[Bang Motion](https://github.com/bangtutorial/bang-motion) (MIT, by Bang Tutorial), an agent skill that pushes Claude Code, Codex, Gemini CLI and Cursor towards real motion graphics instead of slide decks.
This is **not** Bang Motion output, and no code from the repo is copied. The repo uses GSAP from a CDN. We wrote a
small deterministic timeline (`js/timeline.js`) and use only the vendored three.js, so it runs offline.

![preview](preview.png)

## Run

```bash
cd prototypes && python3 -m http.server 8000
# open http://localhost:8000/bang-motion/
```

| URL flag | Effect |
|---|---|
| *(none)* | autoplay + loop, no player chrome |
| `?debug=1` | scrub bar with chapter marks and a clock |
| `?ratio=9x16` | 1080×1920 vertical stage for reels |
| `?t=12.5` | freeze on one exact second (for review stills) |
| `?clean=1` | hold at frame 0; used by the exporter |
| `?demo=1` | start late in the film with no hint text (used for the preview) |

Keys: **Space** pause · **R** restart · **D** toggle the scrub bar · **←/→** step one frame · **F** or double-click for fullscreen.

Export to MP4, frame-exact (needs playwright + ffmpeg):

```bash
node prototypes/bang-motion/tools/export-frames.mjs fps=30 ratio=9x16 out=living-swarm-9x16.mp4
```

## Which Bang Motion rules this follows, and where

| Rule (from the repo's SKILL.md / references/architecture.md) | Here |
|---|---|
| Fixed 1920×1080 stage, scaled to fit, so layout never changes with window size | `#stage` + `--fit` in `css/app.css`, `fit()` in `main.js` |
| `#world` camera rig wraps the WebGL canvas **and** the type, so a zoom feels like a camera | `#world` transform in `tl.onSeek` |
| Light leak lives **outside** the world (it is light in front of the lens) | `.leak` sibling of `#world` |
| One master timeline, absolute seconds, the only place time is written | `main.js` "master timeline" block |
| WebGL is state-driven and has no clock: `render(t)` reads tweened numbers | `js/scene.js` `state` |
| Anything that streams is a tweened **distance** (`flow`), never `pos += v*dt`, so scrub/export are reproducible | `flow` 0→260 over the loop; particle positions are `f(seed, flow)` |
| No fading `<section>`s: scenes change because the camera or world moves | push-through (3.5 s), whip pan (7.3 s), shockwave (10.9 s), colour-block slam (11.35 s) |
| A persistent subject | the particle swarm: stream → ring → body → ring |
| At most two text levels per scene; sentence case | big line + one label |
| Colour changes need a visible trigger | the shockwave ring at 10.9 s fires the magenta→cyan palette swap |
| Background never sits still | layered grainy-gradient shapes + breathing drift on the rig |
| Hidden controls, autoplay, loop; `?debug=1` scrub; `?clean=1` for export | same flags |

## Ideas for us

- **Reels:** use this as a starting template for installation teasers. Swap the copy and palette, export 9:16 with `export-frames.mjs`, and every frame is reproducible.
- **Client pitches:** a 15–20 s opener per proposal (client name in the end title, their colours in `hueA/hueB`), sent as a single HTML file or MP4.
- **Installations:** the `flow`/`form` state model is the same one a live TouchDesigner or three.js piece would use. For example, Living Swarm's idle loop could run on this timeline and then hand over to live tracking.
- **Agent workflow:** install the real skill (`/plugin marketplace add bangtutorial/bang-motion`) and give it the same brief. Compare the result with this hand-built version and with `agentic-motion-graphics` (HyperFrames).

## Files

- `index.html`: stage, world, type layers
- `css/app.css`: tokens, type scale (`--u` unit for 9:16), leak/vignette
- `js/timeline.js`: our tween engine (`to`, `stagger`, `mark`, pure `seek(t)`), DOM `Layer` proxy, `splitChars`
- `js/scene.js`: three.js background shader (layered gradient shapes, shockwave, grain) + 9 000 GPU particles
- `js/main.js`: choreography, clock, debug scrub, keys, `window.__bm` export hook
- `tools/export-frames.mjs`: playwright frame-by-frame → ffmpeg

## Credits / license

Method: Bang Motion by Bang Tutorial, MIT, pinned at `c1aa65e921c970d858705fcb4a53a8294d1a4131`. Our code is original.
three.js is MIT (vendored in `prototypes/_lib`). Fonts: Inter / Inter Display, falling back to system sans if they are not installed.
