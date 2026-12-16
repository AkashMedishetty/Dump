# PhE business card: **Core**, print specification

PurpleHat Events · Akash Medishetty, Chief Technology Officer · v1 for vendor quote and proof.
Contact details are **placeholders** (`+91 00000 00000`, `hello@purplehat.events`). Confirm them before plate-making.

---

## 1. The card in one line

A cotton triplex with an Electric Blue core. The PhE strokes are bitten into the face in violet letterpress. The three dots are not printed: they are three holes punched through the face ply, so each one is a small well with blue at the bottom. The same blue shows as a hairline on every edge.

## 2. Format

| | |
|---|---|
| Trim | **89.00 × 51.00 mm**, all four corners **r 1.10 mm** (the stroke cap radius at this scale) |
| Thickness | **≈ 1.25 mm** (face 0.45 + core 0.35 + back 0.45, plus two adhesive films) |
| Bleed | 3 mm on every file. Nothing bleeds on purpose: both faces are uncoated paper colour |
| Safe zone | 3 mm inside trim. The design keeps 7 mm (mark and type sit on x = 7.00 and on the 7 mm bottom margin) |
| Sides | Front = face ply (mark only). Back = back ply (type only) |

## 3. Stock and material

| Ply | Spec | Notes |
|---|---|---|
| Face | Warm White 100 % cotton, **≈ 300 gsm, ≈ 0.45 mm** caliper. Crane Lettra Pearl White 300 gsm (imported) or an Indian 100 % cotton board of the same weight | Must be soft enough to take a 0.25-0.35 mm bite. Check that the white matches the Warm White #F4F1EB swatch, not optical white |
| Core | **Through-dyed Electric Blue** board, **270-350 gsm, ≈ 0.35 mm**, matched to **PANTONE 2727 C** from a physical chip | Through-dyed (dyed in the pulp) is mandatory: the colour must reach the cut edge and the floor of each well. Choose it from physical swatch books (GF Smith Colorplan, Gmund Colors or an Indian coloured board) against a 2727 C chip |
| Back | Same cotton as the face, ≈ 300 gsm, ≈ 0.45 mm | Grain long (parallel to 89 mm) on all three plies so the card does not curl |
| Adhesive | Cold-set mounting film or water-based PVA roller-coat, ≤ 50 µm | No heat lamination: heat flattens the letterpress bite |

**Fallbacks if no through-dyed 2727 C board can be sourced:**
- **A (preferred):** build the core from two sheets of 150-170 gsm through-dyed blue paper. Same look, one extra glue line.
- **B:** screen-print 2727 C on both faces of a white core. The wells still read blue, but under a loupe the edge shows a white line in the middle of the blue. Do **not** edge-paint to hide this, because paint would also cover the white plies.

## 4. Colour

| Element | Process | Colour |
|---|---|---|
| Front strokes | Letterpress, 1 spot | **PANTONE 2685 C** (brand Violet #2A0D6E). Opaque rubber-based or oil-based letterpress ink, matte |
| Back type | Letterpress, 1 spot | **PANTONE 2685 C** |
| Dots (wells) and edge line | **Not ink.** This is the core showing through | **PANTONE 2727 C** (Electric Blue #2563EB), through-dyed core |
| CMYK reference only (screen proofs) | n/a | 2685 C ≈ C96 M100 Y0 K8 · 2727 C ≈ C82 M58 Y0 K0 |

No CMYK print run, no foil, no varnish, no lamination, no edge paint.

## 5. Order of operations

Work on SRA3 sheets (320 × 450 mm), 21-up (3 × 7). Each card sits on a 95 × 57 pitch (89 × 51 plus 3 mm bleed each side). Grain long.

1. **Proof first.** Make a physical drawdown of 2685 C on the cotton, approve the blue core against a 2727 C chip, and do a test bite at 0.25 / 0.30 / 0.35 mm.
2. **PUNCH (plate 1).** Face-ply sheets: steel punch three Ø 2.32 mm holes per card, plus two Ø 4 mm pin-register holes in the gripper margin, all in one hit. Core and back sheets get the **pin holes only**.
3. **LP-FRONT (plate 2).** On the face ply, pinned to the punched holes. Deep impression, target **0.25-0.35 mm** (start at 0.25 and only go deeper if the proof shows no blow-through).
4. **LP-BACK (plate 3).** On the back ply, pinned. Medium impression, **0.15-0.20 mm**.
5. **NFC POCKET (plate 5, optional).** Die-cut a Ø 15.6 mm pocket through the core and seat a Ø 15 mm NTAG213 wet inlay.
6. **MOUNT (plate 4a/4b).** Laminate face + core + back on the pins, with the adhesive maps. Use cold press only, then cure flat under weight for 24 h. Printing each ply **before** mounting hides the impression bruise inside the sandwich and keeps press pressure off the chip.
7. **TRIM / CORNER (plate 6).** Steel-rule die, 89 × 51 mm with r 1.10 mm corners, pinned. Cut the full 1.25 mm in one clean hit. Do not burnish or paint the edge.
8. **QC.** Check all wells for glue squeeze-out, edge delamination and register (section 7). Pack in 50s, face to back, with tissue between bundles.

## 6. Plates and files (`print/`)

All PDFs are vector, trim plus 3 mm bleed with crop marks, two register targets and a slug. Finish separations use **100 % K = finish**.

| # | File | What it is |
|---|---|---|
| 0 | `core-00-PROOF-composite.pdf` | 1:1 visual proof, front and back with all layers coloured |
| 1 | `core-01-PUNCH-face-ply.pdf` | 3 × Ø 2.32 holes, face ply only, with centre coordinates |
| 2 | `core-02-LP-FRONT-2685C.pdf` | Page 1: strokes in 2685 C (preview). Page 2: the same artwork in 100 % K for the photopolymer film |
| 3 | `core-03-LP-BACK-2685C.pdf` | Page 1: type in 2685 C, outlined. Page 2: 100 % K film |
| 4 | `core-04-MOUNT-adhesive.pdf` | 4a: face to core (0.6 mm dry ring round each well). 4b: core to back (NFC pocket kept clear) |
| 5 | `core-05-NFC-recess-core.pdf` | Optional Ø 15.6 pocket in the core, plus the Ø 18.6 keep-out |
| 6 | `core-06-TRIM-die-r110.pdf` | Cutting die, r 1.10 corners |
| 7 | `core-07-SRA3-punch-imposition.pdf` | 21-up punch sheet with the two pin-register holes |

**Key coordinates** (mm from trim top-left, front view):
- Mark: x 7.00-47.00, y 29.44-44.00. Scale 0.09112 from master `logo-geom.js`. Stroke 2.19 mm, round caps.
- Holes: P (8.16, 42.03) · h (32.17, 42.84) · E (45.84, 42.84), all Ø 2.32.
- Back type (x 7.00): name 9.5 pt / 500 at baseline 12.60. Title 6.8 pt / 500, +100 tracking, caps, at 16.80. Contact lines 7 pt with 3.6 mm leading at 33.40 / 37.00 / 40.60 / 44.20. Typeface DM Sans as the Satoshi stand-in; all type is outlined in the plate files.
- NFC (back view): centre **(66.0, 17.0)**, Ø 15. *This was moved from the concept's (66.0, 25.5).* At 25.5 the Ø 18.6 keep-out overlapped the front mark's impression zone by about 3.6 mm (the h stem sits at front x 24.06 from y 30.57). At 17.0 it is clear of every bite on both faces.

## 7. Tolerances

| Item | Tolerance |
|---|---|
| Hole diameter | 2.32 ± 0.05 mm, clean wall, no fibre tear-out, no burr on the floor |
| Hole position to trim | ± 0.10 mm |
| LP-FRONT to holes | ± 0.15 mm. The closest stroke-to-well gap is 0.65 mm (P stem to its dot), so the gap must stay ≥ 0.50 mm |
| LP-BACK to front (show-through alignment) | ± 0.30 mm |
| Trim to print | ± 0.25 mm |
| Corner radius | 1.10 ± 0.10 mm, the same on all four corners |
| Impression depth | Front 0.25-0.35 mm. Back 0.15-0.20 mm. No cracking at the stroke ends |
| Minimum line / stroke | Mark stroke 2.19 mm. Finest type stem is about 0.21 mm (7 pt DM Sans 400), well above the letterpress minimum of 0.09 mm |
| Minimum text size | 6.8 pt (title, caps, tracked). Nothing below 6.5 pt |
| Ink | Solid, even lay. Slight cotton tooth in the solid is accepted; no halo, no slur |
| Edge | Three plies visible: white / blue / white. Blue continuous on all four sides; no glue line darker than the core |
| Flatness | ≤ 0.5 mm bow over 89 mm after 24 h |

## 8. Quantity and cost (estimates, INR, before GST)

| Item | 100 cards | 250 cards | 500 cards |
|---|---|---|---|
| One-time tooling: punch + pins, 2 photopolymer plates, trim die (and NFC pocket die) | ₹9,000-18,000 | same | same |
| Stock (imported cotton × 2 + blue core, with 30 % overs for the deep-bite make-ready) | ₹4,000-9,000 | ₹8,000-18,000 | ₹15,000-32,000 |
| Press, punch, mount and trim (hand work) | ₹10,000-22,000 | ₹14,000-38,000 | ₹22,000-60,000 |
| **Per card, all-in** | **₹230-490** | **₹120-300** | **₹90-220** |
| Optional NFC (NTAG213 Ø 15 inlay ₹15-25, plus seating and encoding) | +₹50-110 | **+₹40-90** | +₹35-70 |

Lead time is 10-15 working days after proof approval, plus import time for Lettra if it is not in stock. Order the 250 run with 10 % overs.

## 9. Suggested vendors (from `cards-lux/research/RESEARCH.md`)

- **SA Creative, Bengaluru:** 600 gsm cotton, letterpress, foil and edge paint in house. Ask about triplex mounting and a 2727 C core.
- **Ink & Gradient, Bengaluru:** letterpress on cotton.
- **Chase the Key, Bengaluru:** letterpress studio.
- **Famous Letterpress, Dimapur:** ships pan-India. Use as a second quote.
- **Abroad, as a quality benchmark or fallback:** Aura Print (UK, triplex specialist) and Jukebox Print (Canada, triplex, Colorplan). Both have stock blue cores.
- **NFC inlays:** Smart Chip Tree, Sensedge, Robocraze (NTAG213).

No verified Hyderabad studio does true triplex with deep letterpress. Brief the Bengaluru studio with this document and ask for a physical proof of the blue core and a test bite before the run.

## 10. Why this card (for the client, in five lines)

1. The three dots are literally holes into the brand blue, so the hero device is part of the card itself, not printed on it.
2. Nothing is added on top: no foil, no gloss, no gimmick. Luxury comes from craft you can feel, which is thickness, cotton and bite.
3. The blue edge line appears the moment someone picks the card up or fans a stack, the same reveal PhE stages at events.
4. It answers the rejected drafts: no rendered dots, no drawn capsule, no busy back. One idea, quiet from across the table and rich in the hand.
5. As an option, an invisible NFC chip turns a tap into the three-dot animation and a vCard, technology that stays hidden, as a CTO's should.
