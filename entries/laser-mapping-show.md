---
id: laser-mapping-show
title: Laser mapping & laser-sync shows — tracing a stage or logo with beams
kind: technique
url: https://pangolin.com/blogs/news/3d-laser-mapping-with-beyond
demo: https://www.instagram.com/reel/DZy821hScaP/
author: Pangolin Laser Systems (BEYOND software); show vendors lasershowjakarta, lasershowmalaysia_my
license: n/a
license_notes: BEYOND / QuickShow are commercial (QuickShow is bundled with many projectors; BEYOND Essentials/Advanced are paid licences). Laser shows need local permits/variances in many countries (e.g. US FDA variance; in India check venue + local authority; aviation rules for outdoor beams).
pin:
category: [stage-production]
tags: [laser, laser-mapping, laser-sync, pangolin, beyond, quickshow, ilda, timecode, gala, brand-reveal, safety, physical-build]
stack: [Pangolin BEYOND, QuickShow, FB4 / ILDA DAC, RGB laser projectors, SMPTE/LTC timecode, DMX/Art-Net]
runs_in: [desktop]
fit: [event-stages, client-pitches, synesthetic-room, rhythm-battle, touchdesigner]
aliases: [laser mapping, laser sync, laser synchronize, laser projection mapping, beam show, graphics laser show]
hook: Lasers drawn onto the set or a building — logos, outlines and beams locked to music timecode — the gala-night "wow" that LED walls can't do because lasers draw pure, bright vector lines in haze and on surfaces.
source: lasershowjakarta, lasershowmalaysia_my, voxdaemon (Instagram)
source_ref: https://www.instagram.com/reel/Dg2DTEjhUUQ/ https://www.instagram.com/reel/DZy821hScaP/ https://www.instagram.com/reel/DZf6TEThOre/
image:
thumb:
added: 2026-12-16
status: inbox
related: [qlcplus, virtual-mapper, stage-truss-rigging-workflow, gdtf-mvr]
---

## What it is

Two vendor promo reels (Jakarta, Malaysia) of **laser mapping** for gala nights and brand highlights, plus a tiny EDM set with a single beam laser (voxdaemon). Laser mapping = vector graphics drawn by a scanning laser that trace the real geometry of a stage, building or product (outlines, logo, sweeping lines), synchronised to the soundtrack ("laser sync"). It reads as pure light on the surface, while beams in haze give the aerial effect.

## How it works

**Hardware**
- RGB laser projectors with fast galvos (≥30 kpps at ILDA 8°) — 3–10 W for ballroom gala mapping, 20–30 W+ for building facades. Typical choices: Kvant or other Pangolin-certified projectors for graphics; cheaper generic "animation lasers" only for simple beams.
- Control interface: Pangolin FB4 (DMX/Art-Net + ILDA over network) or a USB ILDA DAC.
- Haze machine for beam looks (not needed for surface mapping).

**Software and workflow (Pangolin BEYOND)**
1. Photograph/measure the surface from the projector position; or load a 3D model/mesh.
2. Trace the outlines with BEYOND's Advanced Frame Editor (mouse tracing over the reference image); use geometric correction (keystone, pin-cushion, per-zone warping) to align the trace exactly onto the object.
3. Build cues: draw-on outlines, chase the outline, fill zones with scans, reveal the logo, abstract beam looks.
4. Sync to music with BEYOND's timeline driven by SMPTE/LTC timecode, so lasers, lights (grandMA / QLC+ via Art-Net) and video (Resolume/TouchDesigner) all run from one clock.
5. Safety: set projection zones and Beam Attenuation Maps (BAM) so beams terminate on the wall/set and never sweep the audience above MPE; audience scanning only with certified hardware (Pangolin PASS) and a trained operator.

**Cost range (2026, indicative):** a gala laser-mapping package from a vendor (2–4 projectors, operator, programming) is typically quoted per show — in South-East Asia/India roughly US$1,500–6,000 for a ballroom, much more for a facade. Buying: a 3–5 W RGB graphics laser + FB4 + BEYOND Essentials runs roughly US$4,000–10,000.

## Ideas for us

- **Gala-night logo reveal (client-pitches, event-stages):** stage set outlined by lasers in white, chase builds to the client logo drawn in laser on the scrim, then the LED wall takes over. Easy, distinctive upsell for corporate galas.
- **Synesthetic Room / Rhythm Battle:** TouchDesigner sends OSC/Art-Net to BEYOND so player input or audio triggers laser cues — beams that "hit" on each successful note in Rhythm Battle.
- **Hybrid mapping:** trace physical installation edges (Living Floor tiles, Mural Wall frame) with laser outlines while projection fills the surface — line + fill reads very premium on camera.
- **Reels:** lasers in haze are among the most viral live visuals; shoot at 1/50 s, 25 fps to avoid scan flicker.

## Notes

- Status inbox: vendor reels have no technical detail. Workflow compiled from Pangolin's articles on laser mapping and safety (BEYOND tracing, geometric correction, BAM, PASS) via web search 2026-12-16; pages not opened directly in this session. Prices are rough market estimates, not quotes.
- Never improvise laser safety: get a licensed laser operator; check local permit rules and airport proximity for outdoor shows. Laser hitting camera sensors burns them — warn photographers.
- Correction: the reels say "laser mapping"; in vendor speak "laser sync" means programmed-to-timecode, not live-reactive.
