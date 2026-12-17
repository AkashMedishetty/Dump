# Week 3 (Fri 15 Jan 2027): "Sankranti: everyone looks up"

**Medium:** layered paper cut. It reuses the paper engine in `mediums/paper-cut` (cut edges, card thickness, contact shadows, fibre grain, stamped type) and its ink stocks, so it belongs to the same series as the paper-cut brand film.

**Film:** Hyderabad terraces in cut card, a sky of paper patangs, and the Charminar in sand-coloured stock. Three kite lines whip taut from the flyers' hands and everyone on the rooftops looks up. The camera tilts into the sky: "Sankranti week." "Everyone looks up." The blue kite loops. A violet kite crosses its line, and the film cuts in close on the pench: two twisted manja lines in an X, sawing three times on the beat, until the blue line snaps. Back in the wide, the cut blue kite drifts down like a leaf, trailing its thread. The camera comes back down to the rooftops while the PhE mark is laid into the sky as cut strips and the P and h dots drop in on the beat. The falling kite folds into the E's dot, and the rooftops cheer. The end card reads "HAPPY SANKRANTI, HYDERABAD", the primary lockup, "We compose experiences." and the URL.

| File | What |
|---|---|
| `reel.mp4` | 1080x1920, 30 fps, 15.6 s, H.264 + AAC, -14.1 LUFS integrated (true peak under -1 dBTP), 12.9 MB |
| `reel-silent.mp4` | the same picture with no audio track |
| `cover.png` | frame 100 (3.33 s): the title over the kites. The title sits inside the centre 1080x1440 grid crop. |
| `sheet.jpg` | 12 stills at the beats, with timecodes |

**Source:** `purplehat/studio/src/purplehat/weeks/w03/`. That folder holds:
- `scene.ts`: the world, camera, kites, figures, the pench insert and the end card
- `timeline.json`: every event frame, shared by the picture and the sound
- `Week03.tsx`
- `entry.ts`: a stand-alone root
- `score.py`
- `tools/stills.mjs`: a QA stills renderer

The composition is registered as `PheWeek-03` in `src/phe/PheRoot.tsx`. The Remotion render is silent; the score is muxed afterwards:

```bash
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/phe/entry.ts PheWeek-03 out.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --crf=18 --muted
python3 src/purplehat/weeks/w03/score.py score.wav
ffmpeg -i out.mp4 -i score.wav -c:v copy -c:a aac -b:a 192k -shortest reel.mp4
```

## Craft notes

- **Grounds and colour:** the sky is the Warm White board itself, with paper grain only. The calendar spec called for an Electric Blue ground, but the new direction (paper grounds; blue is only the spark) overrides it. There is no violet ground, and no gradients, glows or blur.
  - The depth ladder runs: sand Charminar and violet-100 far skyline, then violet-200 and violet-400 neighbours' terraces, then a Violet parapet in front. The people are Violet with Night Ink heads, made as a capsule body plus a round head (people = circles).
  - There is one blue sheet. The hero kite is cut from it, and so are the logo's own dots.
- **Kites:** patang-style diamonds, slightly top-heavy, with a small tail, the bamboo spine and bow showing through the paper, and two-tone patches. The kites move on twos in a seeded wind, with whip-launches and a loop.
  - The far kites have no visible lines, because at that distance a thread is invisible. They are also placed so they never sit under the headline or the end card.
- **Lines:** hairline Night Ink threads with sag and flutter, and a travelling wave as they whip taut.
  - The insert draws the manja as twisted cord, with a light twist that slides when the line is pulled (that is the sawing). The lines kink where they press, and fibres fray more with every saw.
  - At the snap, the ends recoil and fray.
- **Camera:** a vertical tilt with per-layer parallax: far 0.45 and 0.7, neighbours 1.0, our parapet 1.5. It moves on ones; the pieces move on twos. The camera jolts for three frames at the snap.
- **Logo:** drawn with `drawCanvas` from the master geometry (`src/phe/brand/phe-logo.js`) and laid as one die-cut card. Only uniform scale and translate are applied.
  - It uses the kit's `endCardLayout` placement: primary lockup, 600 px, left 90, top 560. The strokes are laid along their centre lines.
  - The P and h dots drop with the brand's `drop()` physics, without squash, because paper doesn't squash. The E dot is the cut kite: it shrinks as it drifts away, folds its corners under in the last six frames, and lands on the E beat.
- **Type:** DM Sans 500 (the stand-in for Satoshi), stamped as cut cards. The headline is 104 px with tight tracking. The label and URL are caps with 0.2 em tracking.
  - All text is inside the safe zones: nothing in the top 220 px or the bottom 420 px, and 90 px side margins.
- **Sound (`score.py`, numpy only):** 100 bpm, D major. The cues sit on the picture's frames from `timeline.json`.
  - **Music:** a tanpura drone with a moving jivari overtone (Pa Sa Sa Sa), a hammered santoor-like arpeggio through the sky, and a light dholak groove from the first word to the cut. A bansuri-like flute glides down with the falling kite, over A and G, and resolves to D as the kite lands.
  - **Foley:** wind, three plucked lines snapping taut, paper flutter, card taps for each word, three manja rasps and a snap, brushed strips for the mark, pitched paper discs (A, D, F#), a small bell on the E, and a few rooftop claps.
  - The paper-cut medium's foley and reverb are imported from `mediums/paper-cut/score.py`, and the loudness helpers from `scripts/phe_score.py`.
- **Truth:** no clients, numbers or events are claimed. The festival details (patangs, manja, the pench, rooftops, the Charminar) are general Sankranti-in-Hyderabad imagery. The URL purplehatevents.in is still **to confirm** with the client.

## Instagram caption

> Bhogi, Sankranti, Kanuma: the week the whole city looks up.
> Strings on every terrace, a sky full of patangs, and one blue kite that got away.
>
> Happy Sankranti from PurpleHat Events. We compose experiences.

#PurpleHatEvents #Sankranti #MakarSankranti #KiteFestival #Hyderabad

(Confirm the 2027 festival dates before posting: Bhogi, Sankranti and Kanuma fall on about 13 to 15 January.)
