# PhE business card · The Switch · print specification

PurpleHat Events, Hyderabad. Card holder: **Akash Medishetty, Chief Technology Officer**.
Contact details on every file are **placeholders** (`+91 00000 00000`, `hello@purplehat.events`). Confirm them before plate-making.

All coordinates are in mm from the **trim top-left**, x to the right, y down. Unless a file says otherwise, they are in **front view** (violet ply up, mouth on the right).
Every number below is generated from `src/design.mjs`, and the plates are drawn from the same source.

---

## Design rationale (for the client)

1. You hand the card over OFF, and the other person switches it ON. People + Places = Experiences becomes something they do, not something they read.
2. The blue circle is the person and the capsule is the place. That is the PhE toggle, built as a real 9 mm slider that clicks at both ends.
3. The front is a silent violet field with one small slot. The whole mark and the name are kept to the Warm White back, so each side does one job.
4. When the insert slides, the dark track gives way to Warm White: the house lights come up. That is what PurpleHat does at every event.
5. Electric Blue has one job (the knob), and every material shows its true colour at the cut edges. Nothing is simulated.

---

## 1. Format and construction

| | |
|---|---|
| Sleeve trim | **89.00 × 51.00 mm**, square corners |
| Assembled thickness | **≈ 1.45 mm** (0.43 front + 0.55 rails + 0.45 back + glue film). Check that it fits standard card holders. |
| Insert | **86.00 mm** long. Head 8.00 × 44.40 mm, body 43.00 mm tall, ≈ 0.43 mm thick |
| Travel | **9.00 mm**, OFF to ON |
| Bleed | 3 mm on all printed sheets. Crop marks sit at the trim, offset 4.5 mm. |
| Safe zone | 3 mm inside the trim. The nearest ink is 7.00 mm from the trim and 9 mm from the notch. |

### Parts (bottom to top when the card lies face up)
1. **Back ply:** Warm White cotton, 350 gsm, ≈ 0.45 mm. Violet letterpress on the outside face. Outline with the thumb notch.
2. **Rails:** a single U-shaped piece of 0.55 mm board, glued to both plies.
   - Stop rail x 0–3.00.
   - Top and bottom rails 3.00 mm wide for x 3–20, giving a 45.00 channel. They step to 3.70 mm for x 20–89, giving a 43.60 channel.
   - Detent notches 0.50 mm deep at x 6.0–7.5 (OFF) and x 15.0–16.5 (ON), in the top rail only. Each is a circular segment, r 0.81.
3. **Insert:** Warm White 350 gsm, free-sliding in the channel (0.12 mm vertical clearance).
   - A detent bump 0.40 × 1.50 mm (r 0.90) on the head's top edge, at insert u 3.0–4.5.
   - Head y 3.30–47.70 (0.30 clearance each side in the 45.00 channel). Body y 4.00–47.00 (0.30 clearance in the 43.60 channel).
4. **Front ply:** through-dyed violet, 350 gsm, ≈ 0.43 mm.
   - Capsule slot 16.00 × 7.00, r 3.50, at x 64.00–80.00, y 36.00–43.00.
   - Thumb notch r 5.00 centred at (89.00, 25.50), cut through **both** plies.

### Mechanism
- **OFF:** the insert is home against the stop rail at x 3.00–89.00, flush with the mouth. The bump sits in the OFF notch.
- **ON:** the insert is pulled 9.00 mm by the thumb notch. The head (now x 12–20) meets the rail step at x 20.00, so the insert **cannot come out**. The bump drops into the ON notch.
- Between the notches the bump rides 0.10 mm into the rail edge. That interference is what clicks. Tune it in the dummy rounds: 0.05–0.15 mm.

---

## 2. Stock and materials

| Part | Spec | Candidates (swatch before ordering) |
|---|---|---|
| Front ply | Through-dyed violet, 350 gsm, ≈ 0.43 mm. Match to **Pantone 2685 C** within ΔE ≤ 3 under D50. The cut walls must be violet, so no white core. | G.F Smith Colorplan or Fedrigoni Sirio Color violet/purple shades at 350 gsm (import). Choose by physical swatch. If nothing is close enough: use the nearest dark through-dyed violet and offset-flood 2685 C on the face. The walls stay coloured. |
| Rails | 0.55 mm board (≈ 450–540 gsm), dyed to the same violet so the edges read as one violet body over a white back | The same mill as the front ply. Fallback: Night Ink / black 0.55 mm board; the edges then read violet / ink / white. |
| Back ply | Warm White 100 % cotton, 300–350 gsm, ≈ 0.45 mm (Warm White ≈ C3 M4 Y8 K0) | Crane Lettra Pearl White 300 gsm, or Indian cotton rag from SA Creative (Bengaluru) |
| Insert | Smooth uncoated natural white, 350 gsm, **caliper 0.42–0.44 mm (critical)**. Grain long, parallel to the pull. | Any premium smooth uncoated natural white board. Reject sheets over 0.45 mm. |

The mockups show these materials as specified: through-dyed violet, cotton back, smooth insert. They are staged on dark honed stone with a Night Ink cast.

---

## 3. Colour

| Ink | Where | Pantone | CMYK fallback (brand book) |
|---|---|---|---|
| Violet | Letterpress, back ply (mark + type) | **PANTONE 2685 C** | C95 M100 Y0 K25 |
| Night Ink | Insert track field | **PANTONE 5255 C** | C85 M90 Y40 K60 |
| Electric Blue | Insert knob, the card's only blue | **PANTONE 2727 C** | C82 M58 Y0 K0 |
| Violet stock | Front ply and rails, no ink | match to 2685 C | – |

Electric Blue has one job on this card: the knob. The dots of the mark on the back are violet, part of the single letterpress plate.

---

## 4. Order of operations

1. **Letterpress the back-ply sheet.** One photopolymer plate, 2685 C, light-to-medium impression, **max bite 0.10 mm**. The reverse of this ply is the inside of the sleeve, and the insert slides over it, so there must be no heavy show-through. Let it cure 24 h.
2. **Print the insert sheet.** Two spots: 5255 C field first, then 2727 C knob (opaque, double hit if needed). Offset or screen; HP Indigo with Pantone-matched inks is fine for runs under 300.
3. **Die-cut** (steel rule, cut from the face side):
   - front ply: outline + slot + notch
   - back ply: outline + notch, registered to the letterpress
   - rails: U piece. Detent radii r 0.81: if the rule can't bend that tight, laser-cut the rails.
   - insert: registered to the print.
4. **Adhesive:** laminate a non-migrating transfer film (e.g. 3M 467MP) to both faces of the rail sheet and kiss-cut it with the rail die. Glue is held back 0.60 mm from every channel edge and clear of the detents.
5. **Hand assembly in two jigs:**
   - Jig 1: back ply printed side **down**, then the rails, registered on the stop rail and the outline. Drop the insert in, head against the stop rail (OFF).
   - Jig 2: front ply on top, slot over the knob. Press for 2 s.
6. **QC every set:**
   - Cycle OFF/ON 5×. There are two clicks and no drag.
   - The knob is concentric in the left slot cap (± 0.30).
   - No paper shows above or below the dark field. The field runs 2 mm past the slot on both sides.
   - Edges are clean, with no glue squeeze at the mouth.

---

## 5. Plate list (`print/`)

Every PDF has 3 mm bleed, crop marks, registration targets and a slug that names the plate, view and tolerances. **Separations: 100 % K = the finish.**

| File | What | View |
|---|---|---|
| `the-switch-01-FRONT-composite-OFF.pdf` | Proof: violet ply + insert seen through the slot, OFF. Not a plate. | front |
| `the-switch-02-FRONT-composite-ON.pdf` | Proof: pulled 9 mm, ON. Not a plate. | front |
| `the-switch-03-BACK-composite.pdf` | **Ink plate composite:** 2685 C on Warm White, with swatches | back |
| `the-switch-04-DIE-FRONT.pdf` | Die: outline, capsule slot, thumb notch | front |
| `the-switch-05-DIE-BACK.pdf` | Die: outline, thumb notch | back |
| `the-switch-06-DIE-RAILS.pdf` | Die: U rail with step and detent notches | front |
| `the-switch-07-DIE-INSERT.pdf` | Die: head, body, bump | insert |
| `the-switch-08-PRINT-INSERT-composite.pdf` | **Ink plate composite:** 5255 C field + 2727 C knob | insert |
| `the-switch-09-PRINT-INSERT-5255C.pdf` | Separation: Night Ink field | insert |
| `the-switch-10-PRINT-INSERT-2727C.pdf` | Separation: Electric Blue knob | insert |
| `the-switch-11-LP-BACK-2685C.pdf` | Separation: letterpress plate, right-reading (the platemaker flips it) | back |
| `the-switch-12-GLUE-MAP.pdf` | Adhesive on the rails, both faces. The insert is free. | front |
| `the-switch-13-ASSEMBLY-drawing.pdf` | A4 drawing: OFF/ON plans, section through the slot, order of work | – |

Type on the plates is outlined from DM Sans 500/400, the stand-in for Satoshi Medium. Swap in Satoshi and re-run the build once the licence is in place. Slug text uses DM Sans via `@font-face`.

### Artwork positions
- **Insert print** (insert coordinates: u = sleeve x − 3 when OFF):
  - Night Ink field u 68–77, y 34–45. It sits at sleeve x 71–80 OFF and 80–89 ON (ending exactly at the mouth).
  - Knob Ø 5.20 at u 64.5, y 39.5. It sits at sleeve (67.50, 39.50) OFF and (76.50, 39.50) ON, concentric with each slot cap and 0.90 mm clear of the slot wall.
- **Back ply** (back view, mouth on the left):
  - Whole mark at s = 0.06378: 28.00 × 10.19 mm at x 54.00–82.00, y 7.00–17.19. Stroke 1.53 mm. Dots Ø 1.63 at (54.81, 15.81), (71.62, 16.38) and (81.19, 16.38).
  - Type at x 14.00:
    - "Akash Medishetty" 9.5 pt / 500, tracking −8, baseline 12.60
    - "CHIEF TECHNOLOGY OFFICER" **6.5 pt / 500, tracking +60**, baseline 16.80
    - "PurpleHat Events" 7 pt / 500, baseline 33.40
    - phone, email and "purplehat.events · Hyderabad" 7 pt / 400, baselines 37.00 / 40.60 / 44.20
  - *Deviation from the concept sheet:* the title was specified at 6.8 pt / +100. At that size and tracking it runs to x 52.87, 1.1 mm from the P dot. At 6.5 pt / +60 it ends at x 49.04, a 5 mm gap that keeps the title and the mark as two separate groups. That is exactly the 6.5 pt minimum in the ground rules.

---

## 6. Tolerances

| Item | Value |
|---|---|
| Thinnest printed element | Mark stroke 1.53 mm. Smallest type is 6.5 pt caps at 500 weight (stems ≈ 0.25 mm), within the letterpress minimum of 0.09 mm line / 6 pt |
| Letterpress bite | ≤ 0.10 mm (the inside face must stay smooth) |
| Die position (slot to outline) | ± 0.10 mm |
| Rail channel width | ± 0.05 mm. Slider clearance is under 0.5 mm by design (0.30 per side). |
| Insert print to insert die | ± 0.20 mm |
| Letterpress to back die | ± 0.20 mm |
| Knob to slot cap after assembly | ± 0.30 mm, absorbed by the 0.90 mm ring of clearance |
| Insert caliper | 0.43 ± 0.02 mm |
| Field overrun past the slot | 2.00 mm top and bottom |

---

## 7. Quantity and cost (INR, estimates, ex-GST)

| Item | 200–300 sets |
|---|---|
| Paper engineering + 3–5 dummy rounds (friction, detents, glue) | ₹15,000–25,000 once |
| Four steel-rule dies (or laser-cut for the dummies) | ₹6,000–16,000 once |
| Letterpress plate + run, 1 colour on cotton | ₹6,000–15,000 |
| Insert 2-spot print | ₹3,000–8,000 |
| Stock (imported dyed board, cotton, board for the rails) | ₹30–90 per set |
| Hand assembly + QC | ₹40–90 per set |
| **Total** | **≈ ₹180–450 per set at 200–300**, plus the one-off paper engineering |

A matching A6 launch mailer reuses the same mechanism at 1.7× scale. Quote it with the same vendor.

---

## 8. Suggested vendors (India)

None of these have been visited or contacted. Order physical samples.
- **Letterpress on cotton (back ply):** SA Creative, Ink & Gradient or Chase the Key (Bengaluru); Famous Letterpress (ships pan-India). There is no verified letterpress studio in Hyderabad.
- **Paper engineering and slider assembly:** a rigid-box or folding-carton finishing house with slider-pack experience (Mumbai, Bengaluru, Sivakasi). Lead to verify. Burgopak (UK), the reference for slider packs, cites tolerances under 0.5 mm; use that as the benchmark in the brief.
- **Dies:** the steel-rule die makers who serve the wedding-card trade in Hyderabad (Koti) and Sivakasi.
- **Dummies:** CO₂ laser-cutting for rounds 1–2 at any Hyderabad maker space, then steel rule for production.
- **Insert print:** any good offset or Indigo house; Printo (Hyderabad) for quick proofs.

---

## 9. Mockups (`mockups/`)

Three.js renders made from the real part geometry above (not retraced), on dark honed stone with a Night Ink cast. A soft box lights from the top-left and a small cool kicker from the right lights the cut edges. In the macro the key comes from the front-left so that the violet slot wall catches the light.
- `the-switch-hero.png`: closed, OFF, three-quarter view, with a second card behind it showing the letterpress back
- `the-switch-flatlay.png`: front (OFF) and back
- `the-switch-macro.png`: the slot at about 45°, showing the violet cut wall and the blue circle
- `the-switch-seq-1-off.png`, `seq-2-half.png`, `seq-3-on.png`: the pull sequence from one camera
- `the-switch-sequence.png`: the three pull frames on one board (OFF, sliding, ON)
- `the-switch-loop.mp4`: a 3 s, 4:5 reel loop (a CG previz; shoot the real loop with the dummy)

The real photography brief has neutral hands and no jewellery or props. Frame 2 is a thumb in the notch. Hands are deliberately not rendered here.
