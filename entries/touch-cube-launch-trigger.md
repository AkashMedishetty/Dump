---
id: touch-cube-launch-trigger
title: Touch / palm-activated cube launch trigger — LED chase to the screen, countdown, reveal
kind: technique
url: https://www.instagram.com/reel/DdZFRbOzUlq/
demo: prototypes/touch-cube-launch-trigger/index.html
author: Experiential Box (theexpbox) · The Big G (thebigg_my)
license: n/a
license_notes: Vendor gimmick seen in two reels; no code or design published. Our build in prototypes/touch-cube-launch-trigger/ is original. Its firmware uses FastLED (MIT); Tone.js (MIT) is vendored; DM Sans is SIL OFL.
pin:
category: [stage-production, physical-builds]
tags: [product-launch, reveal, launch-gimmick, touch-interaction, capacitive-touch, sensors, led-strip, countdown, show-control, osc, art-net, dmx, physical-build, interactive]
stack: [ESP32, MPR121, WS2815, FastLED, OSC, Art-Net, Web Serial, JavaScript, Node.js, TouchDesigner]
runs_in: [physical, browser, node, touchdesigner]
fit: [event-stages, client-pitches, touchdesigner, collective-heartbeat]
aliases: [touch cube, palm cube, interactive launch cube, launch button, palm-activated LED cube, launch gimmick, inauguration trigger, VIP hand-print launch, ceremonial launch device]
hook: VIPs put their palms on a glowing cube, light runs from their hands across the floor into the LED wall, a 3·2·1 count fires lights and lasers, and the reveal opens. We built it as a rentable kit with firmware, wiring, a show bridge, a simulator and the screen show.
source: theexpbox, thebigg_my (Instagram)
source_ref: https://www.instagram.com/reel/DdZFRbOzUlq/ https://www.instagram.com/reel/DeyEtCrxfOH/
image:
thumb: assets/thumbs/touch-cube-launch-trigger.jpg
added: 2026-12-16
status: inbox
related: [launch-reveal-mechanics, laser-mapping-show, chataigne, practical-stage-effects-references, event-opening-motion-intro, blender-dmx]
---

## What it is

A ceremonial launch trigger, a modern take on cutting a ribbon. It is a lit cube on a plinth. Guests of honour place their palms on it, and running LED lights travel from the cube to the big screen and start the brand content.
- **Experiential Box (theexpbox):** sells it as an "Interactive Touch Cube": *every touch triggers dynamic running LED lights that connect with the big screen and activate the brand content*.
- **The Big G (thebigg_my, Kota Kinabalu):** delivered a "palm-activated LED cube launch gimmick" with a laser countdown and synchronised stage lighting and sound for the Kota Kinabalu International Mayors' Dialogue (KKIMD) 2026.

## How it works

The general pattern, as built by event-tech vendors:
1. **Sense:** capacitive pads behind an acrylic top detect a palm. An MPR121 or the ESP32's native touch pins can do this; IR proximity sensors are the alternative. One pad per VIP, and the trigger needs *all* pads held for about 1 s, so it cannot fire by accident and photographers get their shot.
2. **Light the object:** addressable LED strips (WS2812/WS2815) in the cube's edges and rings around the pads. A microcontroller runs local patterns so the response is instant.
3. **Connect to the screen:** an LED run on the floor from the cube to the foot of the LED wall. Its chase is timed to match an on-screen continuation, so the light seems to travel from the hands into the screen.
4. **Cue the show:** the controller tells the show computer (USB serial or OSC over Ethernet). The show computer runs the countdown on screen and fires the lighting desk (OSC/MIDI/DMX), the laser (Pangolin) and the media server (QLab/Resolume/Disguise/TD) on each beat and at GO.
5. **Fail-safe:** an operator backup GO, and ideally the cube can fire on its own if the show PC dies.

## Ideas for us

- **Rental launch kit (event-stages, client-pitches):** one cube and firmware re-skinned per client with a theme JSON. Sell it with the countdown and reveal show for product launches, inaugurations, award openers and keynotes. Pair it with a kabuki drop or a lifting LED wall from *launch-reveal-mechanics* for the physical reveal, and *laser-mapping-show* for the count.
- **TouchDesigner shows:** our TD kit (`td/`) makes the cube a native OSC device in TD shows, where TD drives the wall.
- **Collective Heartbeat:** the same "everyone's hands together starts it" trigger opens the installation at an event's start.
- **Pitch asset:** `showcase.mp4` plus the browser simulator (`sim.html`) let a client try the whole moment on a laptop.

## Notes

- **What we built** (`prototypes/touch-cube-launch-trigger/`), called "Open":
  - **Show screen:** a drawn twin of the cube on a floor of LED pixels. Palms light its pads, and light runs down its edges and out across the floor. A 3·2·1 count steps the cube back and fires floor pulses. At GO the cube **unfolds into its flat net** as the camera rises to top-down, the net opens away, and the client mark (or their film) is revealed. It supports PhE, light, gallery and client themes, and any LED pixel map.
  - **Firmware:** ESP32 + LAN8720 + MPR121 + FastLED, over USB serial and OSC. It has a standalone fallback that counts down and closes a dry GO contact if the PC dies, behind an ARM key.
  - **Show bridge:** a zero-dependency Node bridge that sends OSC to the desk, laser and media server, Art-Net DMX pulses, and accepts remote `/show/go`.
  - **Hardware docs:** wiring SVG and BOM (about €690 in parts).
  - **Cube simulator:** shares its LED/brain code with the firmware.
  - **TD kit:** extension, callbacks, GLSL and network spec.
- **How it differs from the reels:**
  - The reels show a cube and generic brand video. We designed the on-screen half so the cube *is* the reveal (the box opening).
  - We require every VIP's palm with a hold, rather than any single touch.
  - We added arming, a backup GO, the standalone fallback and a cue sheet.
- **Verification:** both reel URLs resolve, and we read their captions on 2026-12-16 (status inbox). We could not watch the video frames, and the vendors' sites (thebigg.com.my, an unofficial pages.dev mirror) were not reachable from this session. The vendor hardware specs are unknown: our BOM is our own design.
- **Not tested here:** the firmware is syntax-checked against stub headers only (no ESP32 compile or flash), and the TD files are untested in TouchDesigner. The web screen, the simulator ↔ screen link and the bridge (OSC in/out, Art-Net, WebSocket) were tested in this session.
- **Safety:** the GO contact only *requests* SFX. Confetti, CO₂ and pyro stay on their licensed operator's system with its own interlock.
