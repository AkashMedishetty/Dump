# Other Worlds: a live mirror that re-prints you

**Concept.** A large mirror shows the guest re-made as a print: a contour map, a linocut, a halftone, cut paper or a mosaic. When the guest pinches their fingers, the next world develops outward from their fingertips, the way a print comes up in the tray. After three worlds, a short countdown and a shutter freeze one moment. The guest then gets a contact strip of that moment in four worlds, with a QR code to take it home.

The production engine is **FluxRT**: FLUX.2-klein-4B running image-to-image on the live camera at 20–40 fps on an RTX 5090 (15–30 fps on an RTX 4090) through `bridge/phe_fluxrt_bridge.py`. The browser piece is the guest experience, the operator console and the fallback. If the GPU box is absent or stalls, the same five worlds are drawn by a WebGL2 print engine from the camera and selfie segmentation, and the show carries on.

> **What the showcase film shows:** the fallback print engine on a synthetic guest (`?demo=1`). The film renders in headless Chromium with no GPU, so it contains no diffusion frames. The real diffusion look comes from the same `worlds.json` prompts on the GPU box. Rehearse that path with `--mock`, and test it on the RTX machine before the show.

- **Target output:** 1920×1080 at 60 fps (LED wall or projector), landscape by default. 4K, portrait (1080×1920 kiosk) and custom LED maps all compose, because the layout is computed from `W`, `H` and `u`.
- **Venues:** *avatar-arcade* (the core use), *synesthetic-room* (a projected world on the walls, driven from TouchDesigner via `td/`), brand activations and expo booths (client-styled worlds through the client theme and prompts), and pitches.

### Experience loop

| | What happens |
|---|---|
| **Attract** | The empty gallery tours the worlds. Every 3 s the next print develops in from alternating sides with a dithered grain front. The band reads `World 02 / 05 · Linocut` and `Step into another world`. |
| **Engage** | The guest sees themselves in the current world immediately. A ring cursor follows each hand and fills as they pinch. On a pinch (or a tap, or arrow keys) the next world develops outward from the fingertips, with a soft swish and a note per world. The CTA counts down: `Pinch to change worlds` → `One more world`. |
| **Payoff** | After N worlds (default 3) the CTA changes to `Hold still` and a rule fills under the picture over 2.4 s with three ticks. Then a flat shutter blink. The live frame shrinks into the last slot of a 4-up **portrait contact strip**, the other three worlds develop in one after another, each labelled (`01 Linocut` …), and `Four worlds. One you.` appears with a QR code. With FluxRT, the bridge re-renders the frozen frame in each world, saves a print and a QR, and the QR becomes real. |
| **Reset** | After 9 s the strip collapses back into the live mirror. If nobody is present for 15 s, the piece returns to Attract. |

### Art direction

- **One idea:** print-making as the metaphor for diffusion. Every world is a technique a printmaker would recognise, and each transition is a develop, not a cross-fade.
- **Palette (PhE):** flat Night `#07060A` and Warm White `#F4F1EB` grounds, Violet `#2A0D6E` ink. The only blue is the CTA dot. No gradients, glows or vignettes: the plate's gradients are source data that every style quantises into lines, dots, layers or tiles. Client themes print in their own bg, ink and primary.
- **Type:** DM Sans. A caption band under the picture holds the world index, the world name (34 px at 1080p, cross-faded one after the other) and the CTA pill. The keepsake title is set at 80 px, left-aligned under the strip.
- **Motion:** develops use eased radial fronts with 15 fps animated grain. The strip assembles with ease-in-out-cubic and a staggered 0.22 s develop per cell. Nothing bounces.
- **Sound (Tone.js, after the first gesture):** a pluck note per world (D major pentatonic), a pink-noise swish per develop, three ticks in the countdown, a shutter burst, and a four-note bell arpeggio when the strip lands.

## Run

```bash
cd prototypes && python3 -m http.server            # http://localhost:8000/realtime-diffusion-video/
#   ?demo=1                      synthetic guest (pitch screens)
#   ?bridge=ws://gpu-pc:8765     use the FluxRT bridge
#   ?theme=phe-light | gallery | ../_kit/themes/example-client.json      ?output=portrait | 4k | 2304x384
node _tools/check.mjs realtime-diffusion-video 5000 demo=1
node _tools/capture.mjs realtime-diffusion-video   # showcase.mp4 + poster.jpg + preview.png
```

## Controls

- **Camera:** MediaPipe hands (pinch: thumb-to-index distance divided by hand span, with hysteresis) and selfie segmentation (the person matte the print styles light as a relief).
- **Touch or mouse:** a ring follows the pointer, and a tap inside the picture develops the next world from that point.
- **Keyboard (operator):** ← and → change worlds, K takes a keepsake now, C opens the panel, F toggles fullscreen.
- **Operator panel (C, or triple-tap top-left):**
  - Kit sections: output preset, rotation, corner pin, camera and ROI, mirror, theme, idle timeout, volume, and "trigger payoff".
  - **Piece:**
    - Engine: Auto, FluxRT only, or Print styles only.
    - Bridge URL. Leave it blank for none; it's never dialled in demo or capture.
    - Attract tour interval, engage auto-advance, keepsake after N worlds, countdown length, pinch threshold, hand cursors.
    - A live line of bridge status: state, engine, resolution, fps, latency, GPU memory, and what is on screen.

## The GPU box (FluxRT bridge)

**Hardware:**
- NVIDIA RTX 5090 (32 GB) recommended, or RTX 4090 (24 GB) with `--int8`.
- Ryzen 9 or Core i9 class CPU, 32 GB RAM, NVMe.
- Windows 11 (for Spout) or Linux.
- CUDA 12.8.
- Wired gigabit Ethernet to the show PC, or run both on the same machine.

**Install:**

```bash
git clone https://github.com/tensorforger/FluxRT && cd FluxRT && scripts/install.bat   # or: sh scripts/install.sh
git clone https://huggingface.co/black-forest-labs/FLUX.2-klein-4B
git clone https://huggingface.co/TensorForger/RIFE-safetensors
git clone https://huggingface.co/madebyollin/taef2 && git clone https://huggingface.co/TensorForger/FlowUpscaler   # used by our config
conda activate fluxrt && pip install -r <this folder>/bridge/requirements.txt
python <this folder>/bridge/phe_fluxrt_bridge.py --fluxrt . --spout          # add --int8 on 24 GB cards
```

- **`bridge/fluxrt_config.json`:**
  - Resolution is 640×320, a 2:1 aspect that matches the picture frame. For portrait installs, use 352×608 and `?output=portrait`.
  - The spatial KV cache is on, and RIFE interpolation runs at ×4.
  - TAEF2 and the flow upscaler give 1280×640 out.
  - The first run compiles with TorchInductor, which takes minutes. Warm the box up before doors open.
- **Data flow:** the browser sends its camera plate (the same crop the picture shows) to the bridge at up to 30 fps, with at most one frame in flight. The bridge returns JPEG frames, and the piece shows them inside the frame with the same develop transitions. The swap is delayed by the measured latency, so the new world is already in the frames when it is revealed.
- **Outputs and extras:**
  - `--spout` sends Spout as `OtherWorlds`; `--vcam` sends to a virtual webcam (OBS, Zoom, Resolume, TouchDesigner).
  - `--camera N` lets the bridge own the camera. Use it when TouchDesigner is the front end (see `td/README.md`).
- **Keepsakes:**
  - Each keepsake is saved to `bridge/keepsakes/<id>/` as `sheet.jpg`, `print.jpg` (four worlds on Night with a caption) and `qr.png`.
  - They're served at `http://<gpu-pc>:8766/k/<id>`.
  - For guests on mobile data, set `--upload-cmd "rclone copy {dir} r2:bucket/{id}"` and `--public-base https://…`.
- **Rehearse without a GPU:** `python bridge/phe_fluxrt_bridge.py --mock` runs the same protocol with flat stand-in styles, and `python bridge/selftest.py` checks hello, live frames, a world switch and a keepsake (sheet, print, QR and page). Both passed here against `--mock`.
- **Prompts:** in `worlds.json`, edited once for both engines. They are FLUX.2 instruction edits ("Turn this into…, keep the pose and the face") that name the brand hex values so the AI stays on palette. For a client, copy the file and change the palette words.

## Venue setup

- **Display:** a 1920×1080 LED wall (2.5 mm pitch or finer for a 4–5 m viewing distance), a 75–98" 4K panel, or a 7,000+ lumen laser projector. The Night ground is projection-safe. Hang the image centre at about 1.6 m.
- **Camera:** a 1080p60 USB webcam (wide-angle, good low light) centred directly above or below the picture, mirror on. Guests stand 1.8–3 m away on a floor mark. Light the guest from the front at 45° with two soft LED panels (≈ 800 lux on the face). Both diffusion and segmentation need light, and a lit guest against a darker room reads best.
- **Show PC:** any recent laptop or mini-PC running Chrome in kiosk mode (`--kiosk --autoplay-policy=no-user-gesture-required`). The print engine is a single shader pass with adaptive render scale. With FluxRT, either the GPU box runs Chrome too, or the show PC connects over wired LAN.
- **Install and calibrate:**
  1. Serve `prototypes/` and open the piece.
  2. Press C. Set the output preset, the corner pin if projecting, and the camera ROI so the guest's mark fills the frame.
  3. Set the Bridge URL. Check the status line shows `FluxRT` at 20 fps or more.
  4. Test one pinch per hand and one keepsake. Scan the QR from a phone on the guest Wi-Fi.
  5. Turn on kiosk fullscreen and export the settings JSON.
- **Privacy:** keepsakes are guest images. Put up signage, delete `bridge/keepsakes/` after the event unless the client has a consent flow, and never commit them.

## Serves

- **avatar-arcade:** "become another character", with no avatar rig needed.
- **synesthetic-room:** project the restyled room on the walls through `td/`.
- **Launch reveals:** a client's product world as the fifth world.
- **Expo booths:** a photo-op with a branded take-home.
- **Pitches:** the demo mode runs forever on a laptop.

## Credits and licences

- **FluxRT** by tensorforger (github.com/tensorforger/FluxRT): the Unlicense (public domain), pinned at `32206e8`. We call its `StreamProcessor` API and copy no code. FluxRT itself downloads:
  - **FLUX.2-klein-4B** by Black Forest Labs: Apache-2.0. The 9B variants are non-commercial, so stay on 4B for client work.
  - RIFE: MIT, via TensorForger's safetensors conversion.
  - TAEF2 by madebyollin.
  - TensorForger's FlowUpscaler.

  Check each model card's licence before a paid job.
- **The reels:** one is a FluxRT repo spotlight; the other shows CKLive's hand-tracking-to-Flux demo (an RTX 5090, with pinch mapped to actions). CKLive's tool isn't public, and the pinch-to-develop interaction here is our own.
- **Our code:** the piece, the print shaders, the synthetic plate, the bridge, the self-test and the TouchDesigner kit are original code for PurpleHat Events.
- **Vendored:** MediaPipe Tasks (Apache-2.0), Tone.js (MIT), DM Sans (SIL OFL).
- **TouchDesigner pinch:** the optional MediaPipe TouchDesigner plugin, torinmb/mediapipe-touchdesigner (MIT).
