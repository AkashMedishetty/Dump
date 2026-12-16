---
id: event-opening-motion-intro
title: Event opening intro — choreographing a brand's core elements in 3D (Rocketpanda × Blender Conference)
kind: technique
url: https://www.behance.net/therocketpanda
demo: https://www.instagram.com/reel/DeecRYPz7Sx/
author: Rocketpanda Studio (Verona, Italy)
license: n/a (technique; the reference film is the studio's and Blender's work)
license_notes: The reel is a client piece for the Blender Conference. Do not reuse its footage or Blender's marks (Suzanne, logo). The method is free to copy.
pin:
category: [motion-video, stage-production]
tags: [opening-titles, brand-identity, 3d-motion, 2d-3d-hybrid, blender, show-opener, led-wall, interstitials, event-identity, kinetic-type]
stack: [Blender, Cinema 4D, After Effects]
runs_in: [desktop, gpu, after-effects]
fit: [event-stages, client-pitches, reels-content, touchdesigner]
aliases: [show opener, conference opener, event intro, stage opener, title sequence, bcon intro, Suzanne Awards intro, brand choreography]
hook: Take a brand's handful of core shapes and make them perform a 30–60 s 3D "dance" that opens the show, then reuse the same rig as stingers for every segment and award.
source: rocketpanda (Instagram)
source_ref: https://www.instagram.com/reel/DeecRYPz7Sx/
image:
thumb:
added: 2026-12-16
status: inbox
related: [blender-mcp, stage-truss-rigging-workflow, gbro-collage-broll, paper-cut-animation, code-rendered-motion-video]
---

## What it is

Rocketpanda is an animation studio in Verona, Italy. It works in motion graphics, illustration, traditional 2D and 3D, and has shown at the Blender Conference (talk: "How to blend 2D and 3D for commercials", 2024). The reel shows their opener for the Blender Conference: the conference brand's core elements (shapes, logo parts, the Suzanne monkey) become a **3D choreography**. One short intro opened the conference and was reused across key highlights and the **Suzanne Awards**, mixing flat 2D graphics with a lot of 3D.

The idea worth keeping is not "make a cool intro". It is **an event identity built as an animated system**: one asset kit, many outputs (opener, segment stingers, award reveals, lower thirds, socials).

## How it works

**1. Distil the brand into 4–7 "performers"**
- Pull the primitives out of the client's identity: logo mark split into parts, 2–3 key shapes, 1 hero colour plus 2 accents, and the typeface. Each becomes a rigged object with a personality (bouncy, heavy, sharp).
- Write a 60 s beat sheet against the music: intro tension (0–8 s), assembly (8–30 s), "drop" and logo resolve (30–45 s), event name and date (45–60 s).

**2. Build in 3D with 2D on top (the Rocketpanda look)**
- Blender (free; Geometry Nodes for clones and arrays, Grease Pencil for 2D lines inside 3D) or Cinema 4D (MoGraph). Toon or flat shading with clean bevels keeps it graphic, not "stock 3D".
- 2D accents (squash-and-stretch frames, hand-drawn smears, kinetic type) composited in After Effects, or drawn in Grease Pencil so they sit in 3D space.
- Camera: one continuous move, or match-cuts on shape. Each element "hands off" to the next; that is the choreography.

**3. Author for the screen it plays on, not 16:9**
- Get the LED wall pixel map first (e.g. a 7680×2160 main plus side IMAGs). Render at the **native processor canvas**, 50 or 60 fps, ProRes 422 HQ or HAP for media servers (Resolume, disguise, Watchout, TouchDesigner).
- Keep logo and key type inside the "safe" panels (not across seams or behind the lectern). Check the black level: on LED, pure black reads as "off".
- Mix audio to the venue: an impact hit on the logo resolve, sub-bass under the drop. Cue pyro, CO2 or a lighting bump on that frame via timecode (LTC) from the media server.

**4. Package the system (this is what makes it "solid")**
- Opener (60 s) → 5–8 s stingers per segment → award-reveal template (nominee slot + winner resolve) → lower thirds → 9:16 and 1:1 recuts for socials → a looping holding screen (doors open).
- Save the rig as a template file with named controls (colour, text, logo slot) so the next edition takes days, not weeks.

**Cost and time (indicative, India / remote studio rates, 2026):** a full 60 s 3D opener with a stinger pack is roughly 3–6 weeks of work. Expect ₹2.5–8 L in-house (2 artists + a sound designer), or €15–60k from a boutique studio like Rocketpanda. Render: a 60 s 8K-wide piece at 60 fps is ~3,600 frames; farm or 2–4 local GPUs over several nights.

## Ideas for us

- **event-stages:** sell every show we produce a "show identity pack": opener, stingers, award reveal and holding loop, built from the client's brand kit and rendered to our LED map. It is a premium line item next to stage design, and it reuses the previz from stage-truss-rigging-workflow (same pixel map).
- **touchdesigner:** run the stingers live. Pre-rendered HAP clips are triggered from TD with a real-time layer on top (names, live scores, audience-reactive particles) so the award reveal can show the real winner.
- **client-pitches:** a 15 s "your brand as performers" teaser using the client's own logo parts wins the pitch before the deck starts.
- **reels-content:** the 9:16 recut of the opener and a breakdown (wireframe → clay → final) is a strong PurpleHat portfolio reel.

## Notes

Searched 2026-12-16. Rocketpanda's site (therocketpanda.com) is blocked in this session, so its project page was not read. Confirmed via search results: Verona base, Behance description (motion graphics, illustration, traditional animation, 3D), Blender Conference 2024 talk on blending 2D and 3D, and a credit as a 2025 Blender Conference supporter. The reel caption says it is the opener for the conference and the Suzanne Awards; no independent credit page linking Rocketpanda to that specific opener was found, so status stays `inbox`. Prices above are our planning estimates, not quotes.
