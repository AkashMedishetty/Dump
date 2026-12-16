# Other Worlds — TouchDesigner kit

Use this when the restyled picture has to live inside a TouchDesigner show (stage screens, a synesthetic-room projection, a mapped surface) rather than in the browser piece. The GPU work stays in the FluxRT bridge. TouchDesigner receives the picture and sends world changes.

## Signal flow

```
camera ──► bridge (--camera 0 --mirror) ──► FluxRT (FLUX.2-klein-4B) ──► Spout "OtherWorlds"  ──► TD: Syphon Spout In TOP
                    ▲                                                └─► virtual webcam (--vcam) ─► TD: Video Device In TOP
                    └──────────── ws://gpu-pc:8765  ◄── TD: WebSocket DAT (world changes, keepsakes, status)
```

If TouchDesigner owns the camera (for example, a ZED or Kinect feed already in the show), send it to the bridge as a Spout source instead. Patch FluxRT's `run_gui.py` Spout input or run the browser piece on the same machine. The browser path is the tested one.

Run the bridge on the GPU PC:

```bash
python bridge/phe_fluxrt_bridge.py --fluxrt C:/FluxRT --camera 0 --mirror --spout
```

## Operator network

| Operator | Type | Settings |
|---|---|---|
| `spout_in` | Syphon Spout In TOP | Sender Name `OtherWorlds`. Resolution follows the bridge config: 1280×640 with the flow upscaler, otherwise 640×320. |
| `fit` | Fit TOP | Output resolution = your stage output, Fit = Fill. Pre-multiply off. |
| `hold` | Cache TOP | Cache Size 1. Pulse `Replace` on a keepsake cue to freeze a still for the stage. |
| `out` | Null TOP → your composition | |
| `bridge_ws` | WebSocket DAT | Network Address `ws://<gpu-pc>:8765`, Active On, Callbacks DAT `bridge_ws_callbacks` |
| `bridge_ws_callbacks` | Text DAT | Contents: `otherworlds_ws_callbacks.py` |
| `worlds` | Table DAT | `id · name · style`. Copy the rows from `../worlds.json`, or leave it empty and the callbacks fill it on connect. |
| `status` | Table DAT | Written by the callbacks: engine, resolution, fps, latency, GPU memory, current world. |
| `world_index` | Constant CHOP | Channel `index`. Drive it from a keyboard, OSC, a timeline cue or a MediaPipe pinch (see below). |
| `chopexec_world` | CHOP Execute DAT | CHOPs `world_index`, Value Change On: `def onValueChange(channel, sampleIndex, val, prev): op('bridge_ws_callbacks').module.set_world(int(val))` |

## Parameters worth exposing on a show COMP

| Parameter | Maps to | Notes |
|---|---|---|
| World | `world_index` | Wraps around the world table. |
| Keepsake | `op('bridge_ws_callbacks').module.keepsake()` | Saves a 2×2 sheet and a guest print with a QR to the bridge's `keepsakes/` folder. |
| Free prompt | `op('bridge_ws_callbacks').module.set_prompt(text)` | For a live VJ moment. Keep it brand-safe and test it before doors open. |

## Pinch from TouchDesigner

With the MediaPipe TouchDesigner plugin (torinmb/mediapipe-touchdesigner, MIT), take the thumb-tip and index-tip landmarks, compute their distance divided by the hand span, and threshold at 0.25 with hysteresis (on below 0.25, off above 0.45). On the rising edge, add 1 to `world_index`. This is the same gesture the browser piece uses.

## Look rules (PhE theme)

The worlds in `worlds.json` are prompted in flat Night (#07060A), Warm White (#F4F1EB) and Violet (#2A0D6E). Don't add glow, bloom or feedback on top of the Spout feed under the PhE brand. If a client wants colour, write their palette into the prompts instead.
