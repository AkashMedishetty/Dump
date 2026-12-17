# Stage Crop: print specification

**Client:** PurpleHat Events, Hyderabad. **Card:** Akash Medishetty, Chief Technology Officer.
**Contact details are placeholders** (phone, email). Replace them in `src/design.mjs` → `PERSON` and rebuild before going to press.

## 1. Format

| | |
|---|---|
| Trim | **89.00 × 51.00 mm**, square corners |
| Bleed | 3 mm on all sides (artwork 95 × 57 mm) |
| Safe zone | 3 mm inside trim. All type and the back mark sit inside it. On the front, only the deliberate crops run to the bleed. Every dot sits ≥ 5.9 mm inside trim on all six crops. |
| Finished thickness | ≈ 1.0 mm (duplex mounted) |
| Orientation | Landscape, front and back head to head |

## 2. Stock

| Ply | Material | Notes |
|---|---|---|
| Front | **400 gsm coated board** (C1S/C2S art board, white core, e.g. Hi-Kote / Invercote G class) | Must accept HP Indigo or offset solids, then soft-touch lamination, then JETvarnish |
| Back | **350 gsm uncoated Warm White** (e.g. Colorplan Natural / Rives Design Bright White / Conqueror Smooth Diamond White, or the nearest Indian-stocked warm-white uncoated) | Printed separately. Uncoated so the type sits matte and the violet goes slightly warmer |
| Mount | Full-coverage cold adhesive or duplex film | Mount **after** embellishment so the front ply runs through the JETvarnish flat |

Optional upgrade: edge-paint in Night Ink 5255 C so the white board core does not show on the black card. It is not in the base spec or the cost.

## 3. Colour

| Name | Screen | Print intent |
|---|---|---|
| Night Ink (front field) | #1A1033 | **Pantone 5255 C**. On Indigo: rich build C78 M84 Y30 K58, or IndiChrome spot. Solid, no screen |
| Warm White (front strokes) | #F4F1EB | Knock out to the white board and add a tint of C2 M3 Y7 K0. On Indigo you can add one hit of Indigo White if the board is not bright enough |
| Electric Blue (front dot, back dot) | #2563EB | **Pantone 2727 C** (C82 M58 Y0 K0) |
| Violet (back mark and type) | #2A0D6E | **Pantone 2685 C** (C96 M100 Y14 K18) |

- **Front:** 3 colours (5255 C field, Warm White tint, 2727 C dot), or a CMYK build on Indigo.
- **Back:** 2 spots. 2685 C carries everything except one dot. 2727 C is the holder's own dot (the h-dot for the CTO). If you need a single colour, set the back to 2685 C only and print all three dots violet.
- **Trap:** the light colour spreads 0.08 mm under the Night Ink. Do not choke the dot.
- **Proof:** sign off a hard proof on the actual laminated board. Soft-touch film darkens and desaturates Night Ink by about 5–8 %.

## 4. Order of operations

1. **Print front** (HP Indigo 7K/12K or 4-colour + spot offset): field, strokes, dot. Let it cure fully: ≥ 24 h for Indigo before lamination.
2. **Soft-touch (velvet) matte lamination**, full bleed, on the front sheet only.
3. **MGI JETvarnish 3D, pass A (JV-A):** clear gloss **40 µm** on the strokes, inset **0.15 mm** each side. Register to the print with the machine's AIS camera.
4. **MGI JETvarnish 3D, pass B (JV-B):** clear dome **180 µm** on the dot, inset **0.20 mm**. Run it as a second, built-up pass so the dome keeps a flat crown and a rounded edge.
5. **Print back** (Indigo or offset, 2685 C + 2727 C) on the uncoated ply.
6. **Duplex mount** front to back on the crop marks, tolerance ±0.3 mm.
7. **Guillotine trim** to 89 × 51 mm, square corners. Trim from the back so the varnish does not chip.

No dies, no foil blocks, no plates for the embellishment. Every crop in the team set is only a different file.

## 5. Plates and files (`print/`)

Each PDF is vector, at trim plus 3 mm bleed, with crop marks, registration targets and a slug. On separations, **100 % black = ink or finish**.

| # | File | Content |
|---|---|---|
| 01 | `h-dot/01-front-ink.pdf` | Front composite (5255 C / Warm White / 2727 C) |
| 02 | `h-dot/02-front-sep-night-ink.pdf` | Night Ink separation, strokes and dot knocked out |
| 03 | `h-dot/03-front-sep-warm-white.pdf` | Warm White tint, strokes |
| 04 | `h-dot/04-front-sep-electric-blue.pdf` | 2727 C dot, Ø 10.20 mm |
| 05 | `h-dot/05-front-LAM-soft-touch.pdf` | Soft-touch lamination, full bleed |
| 06 | `h-dot/06-front-JV-A-stroke-gloss-40um.pdf` | JETvarnish A: strokes, inset 0.15 mm (stroke 9.30 mm) |
| 07 | `h-dot/07-front-JV-B-dot-dome-180um.pdf` | JETvarnish B: dome, Ø 9.80 mm |
| 08 | `back/08-back-ink.pdf` | Back composite (2685 C + 2727 C) |
| 09 | `back/09-back-sep-violet.pdf` | Back, 2685 C |
| 10 | `back/10-back-sep-electric-blue.pdf` | Back, 2727 C (the holder's dot) |
| 11 | `back/11-trim-and-mount.pdf` | Trim line and mounting note (not printed) |
| | `proof-front-h-dot.pdf`, `proof-back.pdf` | Proofs with trim (magenta) and 3 mm safe (cyan) guides |
| | `team/<crop>/01…07` | The same front plate set (ink, 3 separations, LAM, JV-A, JV-B) for the other five crops |
| | `team/00-team-system-overview.pdf` | The six crops as two edge-to-edge rows, labelled |

**Team crops.** All six use the master mark at 0.400 mm/unit. Each card shows **exactly one dot**. The mark has three dots, so a row of three cards laid edge to edge is the largest tiling that keeps one dot per card. The set is therefore two rows of three, and **each row rebuilds the whole PhE on its own**. `L, T` give the card's top-left corner in CTO-card millimetres (`src/design.mjs` → `CROPS`).

| Row | Crop | L, T | Dot in frame (centre) |
|---|---|---|---|
| A | `p-stem` (P · Stem) | −89, 0 | dot-P (53.60, 36.44) |
| A | **`h-dot` (h · Arch, CTO)** | 0, 0 | **dot-h (70.00, 40.00)** |
| A | `e-bowl` (E · Bowl) | 89, 0 | dot-E (41.00, 40.00) |
| B | `p-bowl` (P · Bowl) | −62, 16 | dot-P (26.60, 20.44) |
| B | `h-shoulder` (h · Shoulder) | 27, 16 | dot-h (43.00, 24.00) |
| B | `e-stop` (E · Full stop) | 116, 16 | dot-E (14.00, 24.00) |

- **Row A** is the CTO's row. The dots sit on y 40 and the h ascender runs off the top.
- **Row B** shifts the seams 27 mm and moves the mark up 16 mm. The cut points change, and the lower half of each card becomes open Night Ink, the "stage floor".
- Row B's vertical position was chosen so that no stroke meets a trim edge as a thin sliver. For example, the E bowl's top bar is either fully off the card or fully on it.
- The build refuses to write if any crop has anything other than one dot inside the trim.
- **The back is per person anyway, because of the name.** Print the holder's own dot (P, h or E) in 2727 C and the other two in 2685 C. The CTO's back file is `back/`.

### Front geometry (CTO card, h-dot)

All values in mm from the top-left of trim, generated from `brand/logo-geom.js` at s = 0.400 mm/unit (stroke 24 u → 9.60 mm), dot-h centre at (70.00, 40.00).

- **h-stem:** x 29.60–39.20, runs off the top, ends (round cap) at y 43.46.
- **h-arch:** x 39.20–74.80, top at y 4.00. The right leg ends (round cap) at y 31.40.
- **P bowl:** enters from the left edge, x ≤ 21.05, y ≤ 27.17. The brief said 28.47; the master geometry gives 27.17, because the bowl's lowest point is the arc bottom at 103.02 u plus half the stroke.
- **E bowl:** sliver at the right, x 83.72 to the bleed, y 3.91–44.80.
- **Dot:** Ø 10.20, x 64.90–75.10, y 34.90–45.10, 3.50 mm clear of the arch cap.

### Back geometry

- **Mark:** s = 0.05923 (26.00 wide), x 56.00–82.00, y 7.00–16.47. Dots Ø 1.51 at (56.76, 15.18), (72.36, 15.71), (81.24, 15.71).
- **Type:** DM Sans as the stand-in, Satoshi on final.
  - Name, 9.5 pt Medium, x 7.00, baseline 12.60.
  - Title, 6.8 pt Medium caps, +100 tracking, baseline 16.80.
  - Contacts, 7 pt (company in Medium), baselines 33.40, 37.00, 40.60 and 44.20.

## 6. Tolerances

| Item | Minimum / tolerance |
|---|---|
| Smallest printed element | Back dots Ø 1.51 mm. Smallest type 6.8 pt caps on uncoated, about 0.13 mm stem |
| JETvarnish line width | ≥ 0.5 mm. The narrowest varnish here is the clipped stroke ends at the trim, ≥ 4 mm |
| JETvarnish registration | ±0.1 mm to print (AIS camera). The 0.15 / 0.20 mm insets absorb this |
| Dome height | 180 µm ±20 µm. Approve a physical drawdown first; domes over 200 µm can crack at the guillotine |
| Soft-touch + varnish adhesion | Use a JETvarnish-compatible soft-touch film (the vendor must confirm it on their film), plus a tape test after 24 h |
| Print to trim | ±0.3 mm. Crops are designed to run off, so nothing critical sits within 3 mm of the trim except the intended bleed-offs |
| Mount registration | ±0.3 mm |

## 7. Quantity and cost (INR, estimates, ex-GST)

| Run | Per card (all in) | Job |
|---|---|---|
| 100 (one name) | ₹70–130 | plus ₹5–10k minimum JETvarnish setup |
| 250 (one name) | **₹35–90** | plus ₹5–10k minimum job charge |
| 6 × 100 (team set, six crops) | ₹45–100 | One make-ready. The crops are files, so there is no per-person tooling. |

These are estimates based on Indian digital-embellishment pricing (₹15–60 per card for JETvarnish alone), Indigo duplex print, soft-touch lamination and hand mounting. Get written quotes before committing.

## 8. Vendors (from our research; confirm capacity and soft-touch compatibility)

- **JD Graphics**, Mumbai: MGI JETvarnish 3D.
- **Dina Color Lab**, Chennai: MGI JETvarnish 3D.
- **Bahubali Digiglam**, Delhi: two MGI JETvarnish units.
- **Printology Xperts**, Delhi: MGI JETvarnish 3D.
- **Sai Vardhan**, Hyderabad: installed a Scodix S75+ in 2014. Its current status is **unverified**. It is the only local option, so check it first, because Scodix can also do the 40 µm and 180 µm builds.
- Lamination and mounting can be done by any of the above, or by the Hyderabad print house that runs the Indigo job.

## 9. Rationale (for the client)

1. One letter, under the lights: the master **h** at 4.4× runs off the card, which is a confident crop instead of another centred logo.
2. Luxury comes from the finish, not from ornament: gloss strokes flash against dead-matte soft-touch, and one blue dome catches the light like a drop.
3. The CTO holds the h: the middle dot, the one that connects People and Places into Experiences.
4. It is a system, not a single card: six crops, one per person and one dot each, in two rows of three. Either row laid edge to edge rebuilds PhE, which works at pitches and on social.
5. It is fully digital (no dies, no blocks), so each new hire costs only a file, and every crop is generated from the master geometry, never retraced.

## 10. Presentation files (`mockups/`)

These are three.js renders made in headless Chromium. The card face is evaluated from the same master geometry as the plates.

| File | What it shows |
|---|---|
| `stage-crop-hero.png` | The CTO card on honed basalt in the pool of one narrow spot raking from 10 o'clock. The gloss strokes flash along the diagonal, the soft-touch stays matte, and the dome catches a point. |
| `stage-crop-flatlay.png` | Front and back, top-down |
| `stage-crop-macro.png` | The 180 µm dome at 60° off its normal, next to the h-arch terminal |
| `stage-crop-system.png` | The six crops as two edge-to-edge rows, each rebuilding PhE |
| `stage-crop-tilt-1/2/3.png` | The same card seen from 41°, 49° and 57°. The flash slides along the strokes; the field never shines. |
