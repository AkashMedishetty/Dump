# Score: notation as the medium

**PhE film #score · "We compose experiences."** 18.0 s · 30 fps · 120 bpm, 4/4, C major

The tagline taken literally. A composer's page is ruled, a short original melody is written into it note by note and plays as the ink lands, and the last bar of the score turns out to be the PhE mark. Then the notes come back home into its three dots.

## The film, beat by beat (9:16)

| Time | What happens | Sound |
|---|---|---|
| 0.0–1.5 s | Close on warm manuscript paper. A rastrum (the five-nib pen copyists used to rule staves) draws all five lines in one stroke, so they share one wobble. The camera eases back to show the whole page: three systems, the treble clefs and 4/4 written in, the tempo mark ♩ = 120, and "For people + places" with "PurpleHat Events" in the composer-credit spot. | Five nibs scratching on cotton paper, a little apart in time and across the stereo field |
| 1.6–9.5 s | Four bars written in real time. Each notehead touches the paper on the beat it sounds, the stem flicks out of it, beams go down on eighth-note pairs, and a phrase mark follows the pen over each system. The top of the phrase (G5, bar 3, beat 1) is the one blue note: the spark. | Felt piano melody over Cmaj7, Am7, Fmaj9, G9sus, Dm7, G7sus pads, with a pen tap under each note and a celesta doubling the blue note |
| 9.6–10.6 s | Coda. The stems, beams and phrase marks lift back into their heads, so every note is now a dot sitting on the staff. In the short last system the pen writes the final bar, and it is the PhE mark: its top strokes lie on the top staff line, and its baseline and dots on the bottom line (E4). | A broad-nib pen gesture, a rolled Am9 |
| 10.3–12.0 s | The condense. All 20 ink notes hop down the page, in melody order, into the mark's three dots. Each dot is an ink pool that grows with every note it catches. | The whole melody again at about 14 notes a second, as music-box notes an octave up: the piece replayed in compressed time |
| 11.7–12.6 s | The staves are pulled away like threads, and the pen takes back the clefs and barlines. Only the mark and the blue note are left on the page. | Paper hush |
| 12.6–13.6 s | The blue note runs P to h to E, one beat each, and lights each dot. It becomes the E dot on the final chord. The camera settles on the mark. | Celesta E5, E5, E6 on F, G, C(add9): IV, V, I |
| 14.0–18.0 s | "We compose experiences." and purplehatevents.in. The type is left-aligned to the P stem and sits under the mark's clear space; the mark and type are centred as a group. It holds for 4 s. | The final chord rings out |

The 16:9 version is recomposed, not cropped. Bars 1–4 run on one long system across the frame, with the coda system centred below it. In the end frame the tagline sits on one line and the lockup is centred as a group.

## Technique

- **Remotion (React), every frame a pure function of time.** This is the seek(t) rule from the Library's `code-rendered-motion-video` entry. Each pen stroke is an SVG centre-line path revealed with `pathLength` dashes, with authored eases: the pen starts fast and eases into the end of the line, so no pen-down blobs.
- **It is engraved like real music.** Sizes are built from the staff space `s`:
  - staff lines 0.085 s;
  - stems 0.12 s, 3.4–3.5 s long, up below the middle line and down on or above it;
  - beams 0.5 s, on the side of the stem tips, with clamped slope;
  - slurs drawn as filled crescents (0.1 s at the tips, 0.22 s in the middle);
  - proportional spacing (quarter = 3 units, eighth = 2).

  The phrase-mark pen follows the music: its tip moves from note to note in time.
- **The mark is written into the staff.** The coda's staff space is the mark's own: (147.09 − 12.63) / 4 = 33.6 units, so the staff's top line runs through the P and E top strokes, and the bottom line runs through the baseline and dots. The mark is drawn by `PheLogo` from the master geometry, with the brand's stroke order and sting timings, and only uniform scale and translate are applied, including the camera. The dots are drawn as the master circles: same centre, same radius, same squash about the ground contact.
- **Medium texture, not effects:**
  - Paper: the sheet (`paper.jpg`, from `tools/paper.py`) is Warm White #F4F1EB with pulp grain, fibre clumping and pale fibres. It is seeded, and its mean colour is exactly Warm White.
  - Ink: a static `feTurbulence` plus `feDisplacementMap` (2.2 px) gives the notation's ink edges a fibrous wander. It is static, so the edges do not boil.
  - The PhE mark is outside that filter and stays geometrically exact.
  - There are no gradients, glows, blur or 3D. The only colours are Violet ink, Electric Blue (the one spark note plus the logo's three dots), Night Ink labels and Warm White paper.
- **Physics.** The hops use the kit's ballistic `hopPx` (stretch along speed, squash on contact, jelly settle). Each dot's ink pool grows with the square root of the notes it has caught, ending exactly at r = 12.75 units.
- **Sound.** `tools/synth.py` uses numpy and scipy only, from the same timeline (`timeline.ts` → `tools/cues.mjs`), so every sound lands on the frame of the event that makes it.
  - Felt piano: additive partials with a little stiffness, a hammer thump and a damper.
  - Bowed pad and round bass.
  - Celesta: bell partials 1, 2.76, 5.40.
  - Music box for the condense.
  - Pen foley: band-passed noise with fibre flutter, and loudness that follows pen speed.
  - A synthetic room.

  The mix is normalised to **−14.0 LUFS** integrated. True peak measures −2.5 dBTP after AAC encoding.

## References from the Idea Library

- `remotion`: the renderer. Remotion's licence is source-available, not OSI; the company tier still needs confirming for client work (see the entry).
- `code-rendered-motion-video`: the method. Frames are a pure function of time, there is a treatment before code, and contact sheets come before the full render.
- `claude-opus-video-motion-blur`: two ideas taken from it: a numpy score whose sounds sit on the visual events' timestamps, and rendering QA stills at the beats. No code was used: the repo has no licence, so it was read only for ideas.
- `gsap`: its timeline/`seek()` model is the idea behind `timeline.ts`, a single clock that both the picture and the sound read. GSAP itself is not used.

## What's original, and what isn't

- **Original:** the melody, harmony and arrangement, every synthesised sound, the paper texture, the engraving and layout code, the camera, the condense choreography, and the cover.
- **Third party:**
  - **Petaluma** (Steinberg Media Technologies GmbH, 2018, SIL Open Font License 1.1, https://github.com/steinbergmedia/petaluma). It is a hand-drawn SMuFL music font, used only for the treble clef, the 4/4 digits and the notehead outline. The outlines were extracted with fontTools (`tools/petaluma_glyphs.py` → `glyphs.ts`), and the licence is next to them (`PETALUMA-OFL.txt`). Stems, beams, slurs, staff lines and barlines are drawn in code.
  - DM Sans (SIL OFL), the kit's stand-in for Satoshi.
- **Real facts only:** the score shows its true tempo (♩ = 120), the brand concept "people + places", and the company name. It invents no clients, events or numbers.

## Files

| File | Spec |
|---|---|
| `film-9x16.mp4` | 1080×1920, 30 fps, 18.0 s, H.264 + AAC, 6.8 MB |
| `film-9x16-silent.mp4` | the same picture, no audio track |
| `film-16x9.mp4` | 1920×1080 recomposition, with sound, 5.6 MB |
| `cover.png` | 1080×1920 reel cover: the whole score written out, with the completed PhE mark as its last bar, and "We compose experiences." All text is inside the safe zones. |
| `sheet.jpg` | 12 stills at the beats, with timecodes |

The source is in `purplehat/studio/src/purplehat/mediums/score/`: `Score.tsx`, `layout.ts`, `timeline.ts`, `glyphs.ts`, `paper.jpg`, `score.wav` and `tools/`.

```bash
cd purplehat/studio
node --no-warnings src/purplehat/mediums/score/tools/cues.mjs > /tmp/score.cues.json
python3 src/purplehat/mediums/score/tools/synth.py /tmp/score.cues.json src/purplehat/mediums/score/score.wav
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/phe/entry.ts PheMedium-score       out-9x16.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac --crf=19
npx remotion render src/phe/entry.ts PheMedium-score-16x9  out-16x9.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac --crf=19
npx remotion still  src/phe/entry.ts PheMedium-score-cover cover.png --frame=0 --browser-executable=$BX
node src/purplehat/mediums/score/tools/stills.mjs PheMedium-score /tmp/qa 0,60,298,384,500   # QA stills with one bundle
```

**The composition ID is `PheMedium-score`, not `PheMedium_score`.** Remotion 4 rejects `_` in composition IDs, and one invalid ID stops the whole `PheRoot` from loading.

## Open points

- `purplehatevents.in` is still **to confirm**, as the kit notes.
- The type is DM Sans standing in for Satoshi.
- **The cover deliberately shows the mark written on the staff,** so the hairlines run inside its clear space. This is an illustration of the idea, not a lockup, and it needs the client's OK. In the film the staves are pulled away before the end card, so the end card's clear space is clean.

## Instagram

**Caption**

> Every event is a score.
> People and places, a hundred small cues, and the one moment that has to land on the beat.
> We write it all down, then we play it.
>
> We compose experiences.
>
> Music and ink composed from scratch, note by note.

**Hashtags:** #PurpleHatEvents #WeComposeExperiences #EventDesign #ExperientialDesign #Hyderabad
