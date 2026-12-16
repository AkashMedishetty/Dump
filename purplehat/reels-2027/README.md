# PurpleHat Events: Instagram reels 2027

One reel every Friday of 2027 (52 weeks, 1 Jan to 24 Dec). Everything here is generated from code: the picture is drawn
on a canvas from a JSON spec, the music is synthesised from the same spec, and a script turns both into finished files.

| File | What it is |
|---|---|
| `CALENDAR.md` | The full plan, week by week: hook, concept, script, on-screen text, caption, hashtags, CTA, format, production method. |
| `CALENDAR.html` | The year at a glance. Open it in a browser. |
| `calendar.json` | The same data, for other tools. Another agent reads it to build the non-reel posts. |
| `specs/wNN.json` | One render spec per code-rendered week (weeks 1-9 are hand-tuned; weeks 10-52 are generated). |
| `out/wNN/` | Finished files for week NN (see below). |
| `system/` | The reel system: page, templates, renderer, synthesiser. |

## Rendered so far

Weeks 1 to 9 (all of January and February). Each `out/wNN/` folder holds:

- `PhE-2027-WNN-<slug>.mp4`: 1080x1920, 30 fps, H.264 (CRF 18, yuv420p), AAC 192k, mastered to -14 LUFS, true peak -1.2 dBTP or lower
- `...-silent.mp4`: the same picture with no audio track (to add Instagram's own music, or for silent autoplay previews)
- `...-cover.png`: a 1080x1920 cover frame
- `...-sheet.jpg`: a contact sheet of 12 frames, for review

## Render week N

```bash
cd purplehat/reels-2027
node system/render.mjs N                        # full render: cover, sheet, score, video, master, silent version
node system/render.mjs N --stills 1.5,6,12      # just a few review frames, written to the scratch folder
node system/render.mjs N --no-video             # cover, contact sheet and score only
```

Options: `--workers 4` (parallel browser pages), `--scratch <dir>`, `--keep-frames`.
A 20-second reel renders in about 30 seconds. Frame PNGs go to the scratch folder and are deleted after encoding.

Requirements:

- Node 18+ with `playwright` and its Chromium
- `ffmpeg` (with libx264)
- `python3` with `numpy` and `pillow`

The renderer starts its own static server rooted at `purplehat/`, so the brand code (`brand/code/phe-logo.js`,
`brand/motion-hero/js/ease.js`) and the font (`brand/fonts/DMSans.ttf`) load from the brand folder. Do not copy them in.

### Live preview

From `purplehat/`, run `python3 -m http.server 8000`. Then open
`http://localhost:8000/reels-2027/system/reel.html?spec=/reels-2027/specs/w03.json&play=1`.

Query options:

- `&guides=1` shows the safe zones.
- `&t=6.5` (without `play`) freezes the reel on one frame.

### Before you render a week from 10 onwards

1. Check the week in `CALENDAR.md`. Its status is one of:
   - **spec ready**: render it.
   - **needs: module X**: the template piece does not exist yet (see "Adding a module").
   - **shot list (needs footage)**: it needs a shoot, not a render.
2. Confirm any festival date or event detail marked "confirm".
3. Render with `--stills` first and look at the frames. Then do the full render.
4. Run `python3 system/calendar/plan.py` so the calendar's status and file links update.

## How the system works

```
specs/wNN.json --> system/reel.html + engine/main.js + templates/<template>.js   (picture: canvas 1080x1920)
               \-> window.EV (sound cues logged by the template) + spec.music --> system/score.py (WAV)
render.mjs: frames -> ffmpeg H.264 -> two-pass loudnorm + measured correction -> mux -> MP4 / silent MP4 / cover / sheet
```

**Render contract.** The page sets these globals:

- `window.DUR`: seconds.
- `window.render(t)`: draws the frame at time t. It is deterministic: no clocks and no random calls without a seed.
- `window.READY`: true once fonts and spec have loaded.
- `window.EV`: sound cues.
- `window.COVER`: cover time.
- `window.ERROR`: set if the build fails.

Motion blur is the average of `spec.blur` sub-frames over `spec.shutter` of a frame.

**Brand rules built into the engine (`engine/kit.js`):**

- **Colour:** flat colour only. No gradients, glows or soft blurs.
- **Grounds:** only four exist: Warm White, White, Electric Blue and Night Ink. Night Ink is not used, because on phones it read as violet. Violet is used only for strokes and shapes, never as a background.
- **Logo:** always drawn by `brand/code/phe-logo.js` (`kit.mark`). It is never retraced.
- **Safe zone:** text stays out of the top 220 px and the bottom 420 px, with 90 px side margins.
- **Series chrome:** the series label and "Nº NN · 2027" sit at the top of the safe area.
- **End card:** every reel ends on the same card. A Warm White wipe opens from the last action, the mark draws, its three dots land on the beat, then the wordmark and the tagline "Events for a more connected tomorrow." appear.
- **Exception:** Dot Studies have no end card, because they are seamless loops.

**Sound (`system/score.py`):** pure numpy synthesis.

- Mallets, vibes, glock, bells, felt piano, plucks, FM glass, pads, sub, kick, hats, shaker, clap, cue tones, whooshes and risers, printer and lanyard foley, plus a convolution room.
- Every visual event is a sound cue (`ev.push({t, type, ...})` in the template).
- `spec.music` adds the bed: bpm, chord progression (`prog`), and `layers` of arp/pad/bass/kick/clap/hats/shaker/pulse/tick/drone.
- Loops (`"loop": true`) wrap their reverb tail back into the head, so the audio loops cleanly too.

## Templates (pillars)

| Template | Pillar | Variants (`spec` key) | Key spec fields |
|---|---|---|---|
| `anatomy` | Anatomy | `figure`: `plenary` (Fig. 01), `mice` (Fig. 02), `layers` (any service as stacked isometric plates) | `hook` (lines), `callouts` [{n,title,desc}], `figTitle`, `figLabel`, `per` (beats per callout), `glyphs` |
| `showcall` | Show Call | none | `clock` {start,left,right}, `cues` [{q,dept,text,at}], `big`, `bigSize`, `line` |
| `dotstudy` | Dot Studies | `study`: `staircase` (`dir: "up"`, `steps`, `stepNames`, `pitches`), `orbit` (`beats`, `revs`, `captures`) | `name`, `sub`, `loop: true` |
| `lab` | Lab | `sim`: `floor`, `constellation` (`zones`, `people`) | `line`, `callouts`, `final`, `seed`. Always labelled "Concept study". |
| `logbook` | Field Notes | none | `badges` [{name,lines,date}], `role`, `kicker`, `line` |
| `moment` | Moments | `motif`: `year` (`big`, `ticks`), `kites`, `lamps` (`strings`, `lampsPer`, `fast`), `splash` (`colors`), `set` (`items`) | `lines`, `greet`, `sub` |

Every spec also has:

- Identity: `week`, `slug`, `title`, `series`
- `ground` (`warm` / `white` / `blue`) and `ground_name`
- `blur`
- `music`
- Optionally, `dur`

## Adding a module

Some planned weeks need a template piece that does not exist yet. Their spec carries a `requires` field and the
calendar shows them as "needs: ...". As of now:

- `dotstudy/rain` (W25)
- `dotstudy/cradle` (W32)
- `dotstudy/breath` (W48)
- `lab/wall` (W27)
- `lab/poll` (W34)
- the `lanes` layout for `lab/floor` (W21, W47)
- W50 needs the client's list of 2027 events. Its badges are placeholders.

To add one:

1. Write a function `(spec, K, ev) => ({ dur, draw(g, t), cover })` next to the others in the template file and register it. For example, add `STUDIES.rain = rain` in `dotstudy.js`.
2. Use only `K` helpers and brand colours. Push a sound cue for every visible action. End with `K.endcard(...)` and `K.endcardEvents(...)`, unless the reel is a loop.
3. Remove `requires` from the spec and render with `--stills`.

## Regenerating the calendar and specs

```bash
python3 system/calendar/plan.py        # calendar.json, CALENDAR.md, CALENDAR.html (source of truth for copy)
python3 system/calendar/gen_specs.py   # writes specs/w10-w52 that do not exist yet (--force rewrites them)
```

Edit copy in `plan.py`, never in the generated files. Hand-tuned specs (weeks 1-9) are never touched by `gen_specs.py`.
