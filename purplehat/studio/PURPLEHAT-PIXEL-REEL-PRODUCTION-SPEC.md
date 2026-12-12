# PurpleHat Events — Pixel Reel Production Spec (v0.1)

**Reference:** Third Wave Coffee “Collect coffees / Level Up / Unlock rewards” reel  
**Goal:** make one sellable, 9:16 pixel-art reel that positions **PurpleHat Events** as the team that turns an empty venue into a fully produced, memorable event.

---

## 0. Scope

### Deliverable #1

One finished 9:16 reel, approximately 28 seconds, for **PurpleHat Events**. It is both a social post and a piece of sales collateral for prospective conference, corporate and experiential-event clients.

### Scope guardrails

- Done means **one rendered reel**, not a reusable platform or a campaign of variations.
- Three worlds, three level-ups, one CTA. Do not add a fourth event phase.
- Generated art is limited to the mascot, three backgrounds and a compact prop sheet. All interface, type, counters and motion are made in Remotion.

### Delivery defaults

- Format: 1080 × 1920, 30fps, H.264 MP4, approximately 28 seconds.
- Style: high-craft 16-bit pixel art; cinematic, warm and intentional—not childish or game-stream aesthetic.
- Audio: original chiptune with restrained event-production foley; no licensed music.
- Type: Press Start 2P for game-system headlines; Inter/Manrope for supporting copy.
- Brand default: PurpleHat violet `#7C3AED`, electric lavender `#B69CFF`, event gold `#FFD166`, midnight `#151025`, and warm ivory `#FFF7EB`.

---

## 1. Core idea — “MAKE THE MOMENT”

PurpleHat is the unseen team behind a successful event. The reel makes that work visible as a game progression: **brief → build → showtime**.

The energy is satisfying rather than frantic. Every upgrade reveals a real production capability, making the reel useful to a decision-maker as well as entertaining in a feed.

### Script — 9:16 · approximately 28 seconds

| Time | Beat | Copy / action |
|---|---|---|
| 0–3s | Cold open — the brief | Pixel studio exterior at blue hour. Purple-hat producer arrives carrying a show file. `WORLD 1 · THE BRIEF` |
| 3–7s | World 1 — plan it | A production desk: floor plan, call sheet, laptop, venue card. A `VISION LOCKED` progress bar fills. |
| 7–11s | Level up 1 | Gold burst. `LEVEL UP · EVENT STRATEGY` — `Creative direction` · `Run of show` · `Venue planning`. Badge: `ONE CLEAR PLAN`. |
| 11–15s | World 2 — build it | Empty hall transforms: stage, lighting truss, LED wall, signage and tables snap into place. `BUILD PROGRESS` fills. |
| 15–19s | Level up 2 | `LEVEL UP · PRODUCTION` — `Stage + AV` · `Spatial design` · `Guest journey`. Badge: `SHOW READY`. |
| 19–23s | World 3 — showtime | Doors open to a glowing live event. Audience silhouettes, speaker on stage, cameras and light beams. Mascot gives a calm thumbs-up at control. `MOMENT: LIVE`. |
| 23–28s | CTA | PurpleHat wordmark / live type card. `MAKE THE MOMENT.` Supporting line: `Experiences made to be remembered.` CTA: `Let’s make yours →` + website or QR. Victory resolve. |

### Capability language

Keep these as modular claims; use only services PurpleHat actually offers:

- Event strategy and creative direction
- Conference and corporate-event production
- Stage, AV, light and screen design
- Registration, delegate experience and on-ground operations
- Content, brand moments and post-event wrap

Do not use unverified performance numbers, client logos or service claims.

---

## 2. Worlds

Backgrounds must be generated **without characters or readable text**, allowing the mascot and editable UI to be composited cleanly.

### W0 — The brief / production studio

A warm, after-hours event studio. Pinboard with abstract floor-plan shapes, a large monitor, sample badge, light coffee steam, rolled plans and a small purple hat on the desk. It needs depth for parallax: window/city light far layer, desk and boards mid layer, gear case/plant foreground.

### W1 — The build / empty hall transforming

A spacious convention or gala hall in side-on 2.5D. Start with an architectural shell, then leave clear zones for Remotion to reveal a modular stage, LED wall, spotlights, tables, signage and plants. Avoid identifiable venue branding.

### W2 — Showtime / live event floor

A finished premium conference or launch event. Purple-violet stage lighting, a broad LED screen with abstract gradients (no text), audience silhouettes, camera operator silhouette and a control desk. Make the centre and upper third visually quiet enough for type.

---

## 3. Art-direction prompts

### 3a. Style lock

Use exactly this block in every generation prompt:

```
Premium 16-bit pixel art, side-view 2.5D event-production world, cinematic warm lighting,
crisp deliberate pixel edges, clean rich shading, restrained detail, no noisy dithering.
Violet #7C3AED, lavender #B69CFF, gold #FFD166, midnight #151025 and warm ivory #FFF7EB.
Elegant conference-production atmosphere; polished, human and calm.
```

### 3b. Mascot sprite sheet

```
Character reference sprite sheet for a friendly, capable event producer mascot.
Warm brown skin, dark hair, small confident smile, lanyard with an unbranded badge.
Wears a flat PURPLE hat, dark navy overshirt, lavender tee, charcoal trousers and clean sneakers.
Full body, 3/4 side view facing RIGHT, consistent proportions and palette across all poses.
Transparent background; evenly spaced grid with: idle stance; three-frame walking cycle;
carrying a clipboard/show file; operating a production console; arms-up celebration;
head-and-shoulders close-up. Crisp pixel edges; no anti-alias halo.
<STYLE-LOCK>
Negative: text, letters, logos, watermark, signature, blur, jpeg artifacts, extra limbs,
inconsistent character, realistic rendering, 3D render, drop shadow.
```

Generate this once, preserve its seed, and reuse it. Do not regenerate the mascot per world.

### 3c. Background prompt

```
Wide vertical 9:16 pixel-art background, side-on 2.5D, no people or characters.
<INSERT W0, W1 OR W2 WORLD DESCRIPTION>.
Clearly separated foreground, middle ground and far background for parallax.
Leave a quiet central zone for editable type and game UI.
<STYLE-LOCK>
Negative: readable text, logos, watermark, people, characters, blur, jpeg artifacts.
```

### 3d. Prop sheet

```
Small transparent pixel-art event-production props, matching the PurpleHat palette:
clipboard with abstract schedule blocks, radio headset, event badge, LED wall panel,
moving-head stage light, purple equipment case, gold sparkle burst, gold trophy,
conference chair, camera on tripod. Isolated and evenly spaced, crisp pixel edges.
<STYLE-LOCK>
Negative: text, logos, watermark, blur, drop shadow.
```

---

## 4. Remotion build plan

### Components

- `PixelWorld`: background crop, three-layer parallax and grade.
- `Mascot`: sprite placement, walk-loop timing, lanyard secondary motion and celebration pose.
- `ProgressBar`: frame-driven fill, tick counter and pixel highlights.
- `LevelUp`: gold burst, tier title, three capability rows and earned badge.
- `HallBuild`: staged reveal for set pieces in the empty venue.
- `PixelCTA`: wordmark, live-type URL/QR and final loop-safe resolve.

### Motion rules

- Keep all animations frame-deterministic; no random motion without a seeded value.
- Walk cycles stay at a stable pixel-grid scale. Never smoothly scale pixel art between fractional sizes.
- Use 2–3 px stepped positional movement for deliberate retro character motion; UI can use smoother Remotion interpolation.
- The CTA must hold for at least 3.5 seconds and be readable without sound.

### Audio map

- 0s: startup / coin blip.
- 3s and 11s: soft UI confirmation and level-up flourish.
- 11–19s: construction clicks, light-power-up accents.
- 19s: spacious audience/room lift—not a crowd roar.
- 23s: brief victory resolve, then leave space for CTA readability.

---

## 5. Inputs still required before production

1. PurpleHat Events wordmark or logo in PNG/SVG, plus approved website/QR destination.
2. Confirmation of the exact service list to display.
3. Any brand-font and colour standards that supersede the working palette above.
4. Confirmation that the purple-hat producer mascot is appropriate for the brand.

Until those arrive, build with a text-only `PURPLEHAT EVENTS` lockup and placeholders—do not invent a permanent logo.
