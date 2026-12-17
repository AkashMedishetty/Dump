# W05 · Dot Study 01 · Staircase (Dot Studies)

PhE 2027 reel, week 5 (Fri 29 Jan 2027) · 18.0 s · 1080x1920 · 30 fps · 90 bpm, 4/4, D major · medium: musical score (reuses `mediums/score`)

## Caption

Dot Study 01: Staircase. The three dots of our mark are how it moves. Here they climb a D major scale, one step a beat, and every contact is a note. Then they fall home into the mark.

Sound on. Watch it twice.

Follow for a new cue every Friday.

#PurpleHatEvents #HyderabadEvents #EventProfs #MotionDesign #BrandIdentity

## The film

A composer's page on warm manuscript paper. The staircase is the music: a scale written on the staff climbs one line or space each beat.

| t (s) | Picture | Sound |
|---|---|---|
| 0.0–0.7 | Close on the first staff while a rastrum (five-nib pen) rules it. The treble clef, the D major key signature and 4/4 are written in. The blue dot is already falling on frame 0, and it hits the first step (D4) on the downbeat. The contact writes the note. | Five nibs scratching, clef and key scratches, the first note |
| 0.7–2.7 | The dot climbs one step a beat, writing each note as it lands. Two more dots drop in one beat apart and climb the same stairs: a canon. The camera eases back to the whole page: "Dot study 01 / Staircase", ♩ = 90, and "PurpleHat Events" where the composer credit goes. | Each dot plays the step it lands on, in its own register: felt piano with a celesta octave above it, piano an octave down, and marimba two octaves down. Dmaj7, then Bm7. |
| 5.4–6.4 | The carriage return: at the end of system 1 each dot drops off the top step, swings through the gap and lands on the first step of system 2, on three beats in a row. | Gmaj7 |
| 6.4–10.0 | Flight two climbs out of the staff on ledger lines up to D6, which is a half note. Below, the pen writes the PhE mark into the coda staff: its top strokes lie on the top line and its dots on the bottom line. | A6, then A9sus4 held through the fall. The broad-nib pen. |
| 10.0–12.9 | From the top step each dot falls down the page into the mark: to P, h and E, one beat apart. Each lands with one small rebound. | A little air on each fall, then landings on D5, F#5 and A5 over IV, V and I, ending on D(add9) |
| 12.9–14.9 | The page is taken back: the staves pull away left to right, the notes go and the title lifts. The camera settles on the mark. "We compose experiences." and then purplehatevents.in. | Paper hush. The final chord rings. |
| 14.9–18.0 | Hold on the end card (3.1 s after it settles). | Ring-out |

## Brand checks

- **Grounds and texture.** The ground is Warm White paper only (the score medium's `paper.jpg`). Texture comes from the medium: paper grain and a static ink-edge wander on the notation. There are no gradients, glows, blur, bloom or 3D. No violet ground.
- **Colour.**
  - Violet ink: notation, mark strokes and title.
  - Night Ink: labels.
  - Electric Blue: only the three dots, which are the logo's own three. They land as the P, h and E dots.
- **Logo.**
  - The mark is drawn by `PheLogo` from the master geometry, using the brand stroke order, with uniform scale and translate only (the camera is too).
  - The dots are master circles at the master centres. They come to rest exactly at the P, h and E positions, with squash about the ground contact and at most one rebound.
- **Type.**
  - DM Sans 500.
  - "Staircase" is set as h1 and centred like a score title. Labels are caps with wide tracking. The end tagline is h2.
- **Safe zones.**
  - All type sits between y 250 and 1500, inside x 90–990.
  - Notation runs to x 50 at the sides (staff lines, not text), as it does in the score medium.
- **Facts.** There are no invented clients, events or numbers. On screen: the true tempo (♩ = 90), the key, the company name and the series title. The URL purplehatevents.in is **still to confirm**.
- **Sound.**
  - Original, synthesised in numpy and scipy (`score.py`) from the same timeline the picture reads.
  - Reel: −14.1 LUFS integrated, true peak −1.2 dBTP after AAC.

## Technique and sources

- **Medium.** This week's composition imports from `mediums/score` without changing it:
  - the paper (`paper.jpg`);
  - the Petaluma glyph set (`glyphs.ts`);
  - the staff geometry (`yOf`, `MARK_TOP` and `MARK_SPACE`), so the coda staff is the mark's own staff.

  The sharp, the half notehead and the extra dynamics are new Petaluma extractions in `weeks/w05/glyphs.ts`, made with `tools/glyphs.py`. Petaluma is © Steinberg, SIL OFL 1.1 (licence at `mediums/score/PETALUMA-OFL.txt`).
- **Engraving.** The two systems have aligned note columns, so the second flight sits over the first. Ledger lines are drawn by the pen as each note is written. Noteheads bloom on contact, and a follower's contact presses the head.
- **Physics.**
  - Step hops are ballistic, with stretch from vertical speed and squash on contact.
  - Long moves (the carriage return and the fall into the mark) are cubic swoops: the dot drops off the step, crosses the gap and comes down onto the target from above. Each dot comes down outside the mark's strokes (P from the left, h through the gap after its arch, E from the right).
- **Library references:** `remotion` (the renderer; the company-tier licence is still to confirm) and `code-rendered-motion-video` (frames are a pure function of time; contact sheets came before the render). `claude-opus-video-motion-blur` was used for the idea only: a numpy score placed on the visual events' timestamps, and QA stills at the beats. No code was copied.
- **Original:** the composition (scale canon and harmony), every sound, and the layout, choreography and camera code.

## Files

- `reel.mp4`: with sound, 13.3 MB, H.264 2-pass 5.6 Mbps with tune grain, AAC 192k, 18.0 s
- `reel-silent.mp4`: picture only, 12.8 MB
- `cover.png`: the finished page (title, the two-octave staircase, and the PhE mark with its dots at rest in the coda). The title sits inside the centre 1080x1440.
- `sheet.jpg`: 12 stills at the beats, with timecodes

Rebuild (from `purplehat/studio`):

```bash
node --no-warnings src/purplehat/weeks/w05/tools/cues.mjs > /tmp/w05.cues.json
python3 src/purplehat/weeks/w05/score.py /tmp/w05.cues.json src/purplehat/weeks/w05/score.wav   # -14 LUFS
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/phe/entry.ts PheWeek-05 master.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --crf=12 --audio-codec=aac
npx remotion still  src/phe/entry.ts PheWeek-05-cover cover.png --browser-executable=$BX
node src/purplehat/weeks/w05/tools/stills.mjs <outdir> 20 172 300 cover   # QA stills (muted)
```

`PheWeek-05` and `PheWeek-05-cover` are registered in `src/phe/PheRoot.tsx` (via `weeks/w05/index.tsx`).
