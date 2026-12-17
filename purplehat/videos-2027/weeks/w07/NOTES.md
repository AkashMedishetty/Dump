# W07 · 2027. MICE, letter by letter (Anatomy · Fig. 02)

PhE 2027 reel, week 7 (Fri 12 Feb 2027) · 19.7 s · 1080x1920 · 30 fps · 120 bpm · halftone editorial paper collage

## Caption

MICE: Meetings, Incentives, Conferences, Exhibitions. Four kinds of gathering, and one team to plan the travel, the stays, the rooms and the moments in between.

Anatomy, Fig. 02 of 07. Save this for your next event brief.

#PurpleHatEvents #HyderabadEvents #MICE #EventProfs #MotionDesign

## The film

Every letter is cut with scissors out of the printed matter of its own kind of gathering, like a ransom note. The pieces are one-ink halftone prints on bright stock, with torn and scissor-cut edges, tape and hand-cut type strips. They are filmed like stop motion under a rostrum camera: the picture moves on twos, pieces boil slightly between moves, and a slam makes the table jolt.

| t (s) | Beat | Picture | Sound |
|---|---|---|---|
| 0.0–2.0 | Hook | Four cut letters slam onto warm paper, one per beat: **M** (a violet halftone of the OPAI 2025 registration desk), **I** (a slice of a boarding pass), **C** (a Night Ink halftone of the MBSE Summit 2025 delegate badges), **E** (an expo floor plan). Then the "MICE · Fig. 02 / 07" strip. | Four palm-on-table kicks, with marimba stacking D, F#, A, D |
| 2.0–4.5 | 01 Meetings | A fresh sheet slides over. The desk photo lies on it intact; the scissors go in and the M is lifted out, leaving an M-shaped hole (the M appears twice, as positive and negative). Then "01", "Meetings", two lines of description and a credit strip "OPAI 2025". A blue dot sticker becomes the full stop. | 5/4 paper groove (palm, slap, scissor-snip hats), bass on D, marimba motif; slide, snip-snip, lift, slaps, tape |
| 4.5–7.0 | 02 Incentives | A boarding pass stands on end (Class: Incentive, Passenger: The team). The I is cut out of it, with a hotel key card. | The same motif on Bm7 |
| 7.0–9.5 | 03 Conferences | The badges print, with a C-shaped hole. The cut C, a torn scrap of the MBSE Summit 2025 stage fascia, and the credit "MBSE Summit 2025 · PCCOE Pune". | Gmaj7 |
| 9.5–12.0 | 04 Exhibitions | A hall plan with screened stands. The E is cut out, the blue "you are here" sticker goes on, and there is a torn scrap of the ANMPICON 2025 display. | A |
| 12.0–14.0 | MICE | The four sheets are pulled off in reverse. MICE is back, and a word strip is stuck onto each letter (this frame is the cover). | Four whooshes, a rising marimba run, D major |
| 14.0–19.7 | End card | The scraps are cleared. The PhE mark prints as a violet halftone until the cells close up solid, its three blue dots drop on the beat, the wordmark rises, then "We / compose / experiences." and purplehatevents.in are laid down as cut strips. 2.6 s hold. | Ink flood, three pitched pops (A, D, F#) with the brand's two soft rebounds, Dmaj9, a bell |

## Brand checks

- **Grounds:** warm paper only (#F4F1EB, and one sheet a shade deeper, #EFEBE3). There are no violet backgrounds, gradients, glows, bloom or 3D. All texture comes from the medium: paper tooth and fibres, halftone dots, torn white cores, tape, and the soft cast shadows of pieces lifted off the table.
- **Colour:** Violet and Night Ink are the two print inks. Electric Blue appears only as the one dot sticker in a section (the full stop after "Meetings", "you are here" on the plan) and as the logo's own three dots.
- **Logo:** master geometry through `drawCanvas` from `src/phe/brand/phe-logo.js`, with uniform scale only. The halftone flood is masked by that same geometry, then hands over to the vector mark. The tagline is "We compose experiences."
- **Type:** DM Sans (the Satoshi stand-in). Words are set in Medium with tight tracking, and labels in caps with wide tracking. The cut letters are DM Sans Bold capitals.
- **Safe zones:** all text sits between y 240 and 1490, inside x 90–990.
- **Facts:** the photos are real and credited only to their own events: OPAI 2025 (registration desk), MBSE Summit 2025 at PCCOE Pune (badges and stage), and ANMPICON 2025 (display). The boarding pass, key card and hall plan are generic props. "HYD", "01A" and the booth numbers are decoration, not claims, and no airline, hotel, venue or client is named. The section descriptions are condensed from `specs/w07.json`. The URL purplehatevents.in is **still to confirm**.
- **Sound:** original, synthesised in numpy (`score.py`). It measures −14.2 LUFS integrated with a −1.7 dBFS peak. Every hit is placed from `timeline.json`, the same file the picture reads.

## Technique and sources

- The paper, halftone screening, torn edges, strips and tape are imported unchanged from the collage medium (`studio/src/purplehat/mediums/collage/paper.ts`). The table instruments (palm, slap, snip, tape, slide, bass, ink) are imported from its `score.py`, so the series looks and sounds like one table.
- New in `studio/src/purplehat/weeks/w07/`:
  - `materials.ts`: the scissors, which cut a glyph out of any print with a wandering blade, soft corners and a white core, and leave the hole behind. Also the screened tints, the boarding pass, key card and hall plan.
  - `scene.ts`: the sheets, lift choreography and end card.
  - `score.py`: a marimba and the 5/4 arrangement.
- Library references:
  - `entries/gbro-collage-broll.md` (MIT): the editorial look, with halftone cut-outs that lock in on the beat instead of fading.
  - `entries/vox-editorial.md`: no licence, so only the idea of a paper-collage explainer was used. No code was looked at or copied.

## Files

- `reel.mp4`: with sound. 11.9 MB, H.264 2-pass with tune grain, AAC 192k.
- `reel-silent.mp4`: picture only.
- `cover.png`: frame 408, MICE with the four words and "Fig. 02 / 07". The title sits inside the centre 1080x1440.
- `sheet.jpg`: 12 stills, one at each beat.

Rebuild (from `purplehat/studio`):

```bash
python3 src/purplehat/weeks/w07/score.py            # writes src/purplehat/weeks/w07/score.wav (-14 LUFS)
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/phe/entry.ts PheWeek-07 out.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac --crf=16
# then 2-pass x264 at 4700k (-tune grain) to stay under 15 MB
node src/purplehat/weeks/w07/stills.mjs <outdir> 56 128 408 560    # QA stills (muted)
```

The composition `PheWeek-07` is registered in `src/phe/PheRoot.tsx`.
