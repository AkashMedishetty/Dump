---
id: parametric-facade
title: Parametric metallic facade — CNC-cut "flying" aluminium/ACP panels for storefronts, booths and stages
kind: technique
url: https://www.instagram.com/reel/DSXQhaXCu-F/
demo:
author: vogue.designstudio (interiors firm; caption tags Vogue Interiors / Hyderabad); generic parametric cladding technique
license: n/a
license_notes: Physical build technique. A specific studio's pattern design is their work — design our own pattern.
pin:
category: [stage-production, geometry-algorithms]
tags: [parametric, facade, cladding, acp, aluminium, cnc, grasshopper, booth-design, stage-design, fabrication, physical-build]
stack: [Rhino + Grasshopper (or Blender geometry nodes), CNC router / laser, ACP or 2–3 mm aluminium sheet, MS/aluminium substructure]
runs_in: [desktop]
fit: [event-stages, client-pitches]
aliases: [parametric facade, flying panels, kinetic facade, aluminium fin facade, ACP louvres, parametric cladding, mall-look elevation, booth cladding]
hook: Hundreds of slightly different CNC-cut metal panels stood off a plain wall on brackets — a cheap, flat building (or booth) instantly reads as "premium architecture", and the same method scales down to event sets.
source: vogue.designstudio (Instagram)
source_ref: https://www.instagram.com/reel/DSXQhaXCu-F/
image:
thumb:
added: 2026-12-16
status: inbox
related: [stage-truss-rigging-workflow, practical-stage-effects-references, laser-mapping-show, d3-delaunay-voronoi]
---

## What it is

A storefront/commercial facade covered with many lightweight metallic panels or fins whose angle, size or perforation changes gradually across the face, following a parametric rule (a wave, an attractor point, a gradient). The panels "fly" — they stand off the wall on brackets, so they cast changing shadows and look 3D. The reel is a Hyderabad interiors firm selling "mall-look" elevations to shop owners.

## How it works

**Design (parametric):**
- Rhino + Grasshopper (industry standard) or Blender geometry nodes: a grid of panels on the facade surface; each panel's rotation/offset/size is driven by distance to an attractor curve, an image's brightness (the brand logo hidden in the pattern), or a sine field.
- Constrain to buildable values: e.g. only 6–10 discrete angles so brackets can be standardised; unroll panels to flat cut sheets, nest them on 8×4 ft sheets, number each panel.

**Materials and fabrication (India):**
- **ACP** (aluminium composite panel, 3–4 mm; brands such as Aludecor, Alstrong, Viva) — cheap, light, CNC-routed and folded along V-grooves; fire-rated (FR core) required for most commercial buildings.
- **Solid aluminium sheet** 2–3 mm, laser/CNC-cut and powder-coated — crisper edges, perforation patterns, more expensive.
- **Substructure:** MS or aluminium box sections anchored to the wall; panels on angle brackets or spider fittings. Framing/fixings are often 30–60 % of installed cost.
- **Lighting:** linear LED (IP65) behind the fins for a night glow; RGB/DMX if it should animate.

**Cost range (India, 2025–26 published guides and IndiaMART listings, ex-GST):**
- Plain ACP cladding service: about ₹175–265/sq ft.
- Parametric CNC aluminium/composite facade case study: about ₹475/sq ft; aluminium louvres ₹300–1,200/sq ft as an add-on.
- Aluminium facade fabrication listings up to ~₹950/sq ft. Add access (scaffold/boom) ₹50–200/sq ft and lighting separately.
- So a 20×15 ft storefront ≈ 300 sq ft ≈ ₹1.5–3.5 lakh for the skin, more with lighting.

**Event-scale version (what we would actually build):**
- Same Grasshopper pattern, but panels in 3 mm ACP offcuts, 5 mm sunboard/foam PVC, or laser-cut 3 mm acrylic with mirror/brushed finish, zip-tied or bolted to a truss or a MDF back-frame. Cut list from the parametric file goes straight to a local CNC vendor.
- Flat-pack in numbered crates; assemble in 1 day; panel angles pre-set by printed brackets or slotted cleats.

## Ideas for us

- **Booth/stage backdrop (event-stages):** a 24×10 ft parametric fin wall behind the stage for a tech launch: white ACP fins angled by an attractor on the client's logo, so the logo appears only from the audience centre line; LED strips in the gaps on DMX.
- **Projection-mapping surface:** fins as a 3D canvas for laser-mapping-show style content — the projector reveals different images from different angles.
- **Living Swarm / Synesthetic Room shell:** an entrance tunnel of parametric panels that reacts to sound via addressable LEDs behind each fin.
- **Client pitches:** for retail or real-estate clients, render a Blender/Grasshopper parametric facade over a photo of their storefront as a "what if" concept image in the deck.

## Notes

- Status `inbox`: searched 2026-12-16. The reel firm ("Vogue Interiors", Hyderabad) could not be found in search results; cost figures come from search snippets of a studiomatrx.org facade cost guide, Construction World / Window & Facade Magazine case studies, Aludecor's ACP louvre page and IndiaMART listings — none could be opened directly (hosts blocked). Treat costs as rough and get itemised quotes.
- Real architectural reference in the same city: Urban Zen corporate office, Hyderabad (with ratLAB) — about 70 % static and 30 % kinetic panels for daylight control.
- Outdoor builds need wind-load checks and FR-grade ACP (post-2020 fire rules); event versions indoors avoid this but still need flame-retardant boards in venues.
