---
id: realtime-diffusion-video
title: FluxRT — real-time FLUX.2 image editing on a live camera
kind: repo
url: https://github.com/tensorforger/FluxRT
demo: prototypes/realtime-diffusion-video/index.html
author: tensorforger
license: Unlicense
license_notes: The FluxRT code is public domain (Unlicense). The model it runs, FLUX.2-klein-4B, is Apache-2.0, but the 9B klein variants are non-commercial, so stay on 4B for paid events. Check the separate cards for the TAEF2 tiny VAE, the flow upscaler and RIFE before a client job. The pinch-gesture CKLive setup from the second reel is not public, so it was not used.
pin: 32206e8255b085b9075e05d389781bcbc728d513
category: [ai-video-generation, computer-vision]
tags: [real-time-diffusion, flux2, flux2-klein, img2img, instruct-editing, live-camera, spout, virtual-camera, kv-cache, rife, hand-tracking, pinch-gesture, keepsake, qr-takeaway, websocket-bridge]
stack: [Python, PyTorch, TorchInductor, JavaScript, WebGL2, TouchDesigner]
runs_in: [python, gpu, browser, touchdesigner]
fit: [avatar-arcade, synesthetic-room, touchdesigner, merch-takeaway, client-pitches, reels-content]
aliases: [Flux RT, FLUX.2 realtime, realtime Flux img2img, CKLive, Other Worlds]
hook: FLUX.2-klein-4B restyling a live camera at 20–40 fps on one RTX 5090. We built "Other Worlds", a pinch-to-change-worlds mirror with a four-world keepsake strip and QR, on a FluxRT bridge with a WebGL fallback.
source: Instagram reels by githubsignals (FluxRT) and _cklive_ (CKLive hand-tracking demo)
source_ref: https://www.instagram.com/reel/DYdHx_LtzFl/
image:
thumb: assets/thumbs/realtime-diffusion-video.jpg
added: 2026-12-16
status: verified
related: [comfyui, liveportrait]
---

## What it is

A Python pipeline that makes Black Forest Labs' FLUX.2-klein-4B (an instruct image-editing model) fast enough to edit a live camera stream in real time on one consumer GPU. The README claims 20–40 fps on an RTX 5090 and 15–30 fps on an RTX 4090 at 512², with about 0.2–0.3 s of latency. It ships a desktop GUI with prompt, seed and steps controls, Spout output and a virtual camera, and a Daydream Scope plugin. There are also OpenCV, Gradio and paint-style demos, a reference-image mode, and an optional LivePortrait face-reenactment mode. The minimum is an RTX 4090 with int8 quantisation (about 20 GB of VRAM); an RTX 5090 (32 GB) is recommended.

## How it works

- **Spatial KV cache:** attention keys and values for parts of the frame that barely change are reused between frames, so each frame does far less work than a full edit.
- **1–2 denoising steps** on the instruct model ("Turn this into a linocut, keep the pose"), plus the TAEF2 tiny VAE and an optional flow upscaler (for example 640×320 in, 1280×640 out).
- **RIFE frame interpolation** (`interpolation_exp`) fills in frames between diffusion outputs, so the display rate is higher than the model rate.
- **Multiprocessing with shared memory:** capture, diffusion and output run in separate processes. The API is `StreamProcessor(config)`, `get_input_tensor().copy_from(frame)`, `get_output_tensor().to_numpy()`, `set_prompt / set_seed / set_steps / set_reference_image`, `get_last_processing_time()`. Frames are BGR.
- **TorchInductor compile** with optional int8 quantisation for 24 GB cards.

## Ideas for us

- **avatar-arcade, built as "Other Worlds"** (`prototypes/realtime-diffusion-video/`):
  - A mirror that re-prints the guest as contour map, linocut, halftone, cut paper or mosaic.
  - A pinch develops the next world outward from the fingertip.
  - After three worlds, a countdown and shutter freeze one moment, and it develops into a four-world contact strip with a QR keepsake.
  - The GPU box runs `bridge/phe_fluxrt_bridge.py`, which takes the browser's camera frames over WebSocket and returns FluxRT frames. It also serves a keepsake page, print JPEG and QR, and can send to Spout or a virtual camera.
  - Without the GPU box, a WebGL2 print engine draws the same five worlds from the camera plus selfie segmentation.
- **synesthetic-room / TouchDesigner:** Spout `OtherWorlds` into TD, with world and prompt control from a WebSocket DAT (`td/otherworlds_ws_callbacks.py`). Pinch comes from the MediaPipe TD plugin (torinmb/mediapipe-touchdesigner, MIT). Audio-reactive prompts could drive the walls.
- **merch-takeaway:** the keepsake sheet is already print-sized, so a dye-sub photo printer at the exit is an easy add-on.
- **Client pitches and reels:** client-branded worlds are just prompts in `worlds.json` plus a client theme. Record the Spout feed for a reel.

## Notes

- **Verified:** read the README and source at the pinned SHA (`src/fluxrt/stream_processor/stream_processor.py`, `scripts/run_gui.py`, `configs/`). It was last pushed on 2026-06-13 ("flow upscaler and taef2"). Star count was not checked because the GitHub API was blocked in this session.
- **CKLive** (the second reel: continuous hand tracking, pinch mapped to Flux actions, RTX 5090) is not public, and no repo or tool could be found. Our pinch layer is our own (kit hand tracking in the browser, MediaPipe in TD).
- **What we built differs from the reels:**
  - The reels show raw diffusion on a webcam. We built a full venue loop: attract tour, pinch-driven worlds, payoff strip, QR keepsake, operator panel, PhE and client themes, sound, and a TD hand-off.
  - The prompts are deliberately limited to flat, two- or three-colour print techniques in brand colours, so the AI output stays on-brand and close to the fallback.
- **The showcase film shows the fallback engine, not diffusion.** It was rendered headless with no GPU. The bridge protocol was tested end to end with `--mock` (OpenCV styles, simulated latency), with `bridge/selftest.py` passing. It has not yet been run on a real RTX card.
- **Latency:** at about 0.25 s, the piece delays each develop by the measured latency so the wipe lands on the new world, not the old one.
- **Privacy:** camera frames stay on the local network and keepsakes are saved on the GPU box. `--upload-cmd` is opt-in. Put a consent line on signage before switching on QR take-home.
