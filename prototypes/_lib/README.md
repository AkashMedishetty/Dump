# Shared libraries for prototypes

Vendored so every prototype runs offline from a static server (`python3 -m http.server` in `prototypes/`).

| File | Package | Version | License |
|---|---|---|---|
| `three.module.min.js`, `three-addons/` | three | 0.170.0 | MIT |
| `p5.min.js` | p5 | 1.11.13 | LGPL-2.1 (unmodified, loaded as a separate file) |
| `Tone.js` | tone | 15.1.22 | MIT |
| `mediapipe/vision_bundle.mjs`, `mediapipe/wasm/` | @mediapipe/tasks-vision | 0.10.18 | Apache-2.0 |

three.js import map (from `prototypes/<id>/index.html`):

```html
<script type="importmap">{"imports":{"three":"../_lib/three.module.min.js","three/addons/":"../_lib/three-addons/"}}</script>
```

MediaPipe: `import { FilesetResolver, HandLandmarker } from '../_lib/mediapipe/vision_bundle.mjs'`,
`FilesetResolver.forVisionTasks('../_lib/mediapipe/wasm')`. Model `.task` files load from
`https://storage.googleapis.com/mediapipe-models/...` at runtime.
