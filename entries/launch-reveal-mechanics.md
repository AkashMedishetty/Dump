---
id: launch-reveal-mechanics
title: Product-reveal mechanics — parting/lifting LED wall, kabuki drop, power drop + mapping
kind: technique
url: https://www.instagram.com/reel/DbWEb9aJ8mH/
demo: https://www.instagram.com/reel/DcEfy2ITDsE/
author: Lifting-display vendor (nico.chan23); Ank Studio / Entertainment7 / Parth Raval (kabuki + mapping reel by vjajjay_)
license: n/a
license_notes: Kinetic LED systems (LG Kinetic LED, vendor lifting displays) are rental/purchase hardware; kabuki systems are rented from staging/drape suppliers (Rose Brand, Gerriets, local stagecraft vendors).
pin:
category: [stage-production]
tags: [product-launch, reveal, kinetic-led, lifting-led, kabuki-drop, power-drop, projection-mapping, hologram, automation, winch, show-control, physical-build]
stack: [LED modules, motorised lifts/winches, kabuki solenoid release, DMX, timecode, projection]
runs_in: [desktop]
fit: [event-stages, client-pitches, touchdesigner]
aliases: [lifting LED screen, parting LED wall, kinetic LED wall, kabuki drop, kabuki curtain, power drop, reveal curtain, LED split reveal]
hook: The two most reliable "ta-da" moments for a launch — an LED wall that splits and lifts away to reveal the product, and a projected curtain that drops in an instant (kabuki) — and how to spec both.
source: nico.chan23, vjajjay_ (Instagram)
source_ref: https://www.instagram.com/reel/DbWEb9aJ8mH/ https://www.instagram.com/reel/DcEfy2ITDsE/
image:
thumb:
added: 2026-12-16
status: inbox
related: [virtual-mapper, stage-truss-rigging-workflow, practical-stage-effects-references, experiential-agency-references, laser-mapping-show]
---

## What it is

**1. Parting / lifting LED wall** (nico.chan23 reel): a fine-pitch indoor LED wall built from vertical segments, each on its own lifting track; at the cue the segments rise (or split and travel) up to ~3 m, so the screen opens and the hero product is revealed behind it. The content on the wall can keep playing while it moves (the image "tears" open).

**2. Power drop + kabuki curtain with mapping and hologram** (vjajjay_ reel; SFX by Ank Studio, VJ Parth Raval): a fabric curtain is projection-mapped as a screen, then dropped instantly by an electronic release (kabuki) or pulled down (power drop) to reveal the product/stage, with a Pepper's-ghost or holo-gauze layer for the "hologram" moment.

## How it works

**Lifting / kinetic LED wall**
- Segments: columns of LED cabinets (e.g. 500×500 or 500×1000 mm, P1.9–P2.9 indoor) mounted on individual vertical tracks or hung from DMX-controlled winches.
- Motion: servo or stepper winches (LG's Kinetic LED lists 200 W AC servo drives per device; Kinetic Lights-style DMX winches in the concert world) controlled by an automation desk; each segment gets its own height, speed and acceleration profile.
- Video: the media server maps content to the moving segments (Disguise, Resolume, or TouchDesigner) — either static mapping (content parts with the screen) or position-tracked mapping from the winch encoder feedback.
- Safety: rated rigging points, secondary safeties on each segment, anti-pinch/e-stop, and an exclusion zone during travel; certified rigger signs off the load calc (see stage-truss-rigging-workflow).
- Cost (indicative 2026): kinetic LED is still a niche rental — budget it as LED rental + automation package + operator; typically several times a static LED wall of the same size. Cheaper alternative: 2–4 LED towers on motorised dollies sliding sideways ("split doors") on a track.

**Kabuki drop**
- A row of release units (solenoid or electronically triggered hooks) daisy-chained on a truss/pipe; the curtain hangs from them. On the cue (DMX, contact closure, or a hand pendant), all release at once and the fabric drops in under a second.
- Gerriets' system releases curtains up to 150 ft wide / 550 lb from one controller; Rose Brand "Kabuki in a Box" kits expand to 30 ft and have a manual pull-cord backup. Both rent.
- Fabric: lightweight white or silver projection fabric (or printed) so it can be mapped before it drops; crew catches/clears it afterward.
- **Power drop:** pulling the curtain down to the floor via a weighted line/motor instead of releasing it — slower but re-settable in seconds for rehearsals.
- Hologram layer: projection on holo-gauze or a Pepper's-ghost foil in front of the product, faded out as the light comes up on the real object.

**Show-control sequence (typical 30 s reveal):** blackout → mapped content on curtain/LED builds tension (countdown, brand story) → SFX hit (CO2, sparkular, pyro-free confetti) → kabuki drop / LED lift → follow-spots + beam lights on the product → laser outline (see laser-mapping-show). Everything triggered from one timecode track.

## Ideas for us

- **Car / phone launch package (client-pitches):** offer two tiers — Tier 1: kabuki drop of a mapped white curtain (low cost, very dramatic); Tier 2: LED split-and-lift wall with content tearing open, plus kabuki for the back-up reveal.
- **TouchDesigner integration:** TD as the media server driving the curtain mapping and sending the drop cue via DMX/Art-Net to the kabuki controller — single timeline we control.
- **Installations:** use a kabuki drop to open Memory Mosaic or Mural Wall at an event opening — guests' collective artwork revealed at once.
- **Previz:** model the curtain/LED segments in Blender/Virtual Mapper so the client sees the reveal before committing.

## Notes

- Status inbox: vendor reels only (the lifting-display reel's caption gives the spec — segmented modules on independent lifting tracks, ~3 m travel, indoor fine pitch). Kabuki details from Rose Brand / Gerriets / I. Weiss product descriptions and LG Kinetic LED specs via web search 2026-12-16; supplier pages not opened directly.
- Rehearse the drop with the real fabric at the real height; static and HVAC cause snags. Never stand anyone under a kinetic LED segment during travel.
