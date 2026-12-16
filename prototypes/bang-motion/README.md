# Cue — a show-control stage opener (Bang Motion method, on the PurpleHat kit)

![poster](poster.jpg)

## The experience

**Concept.** Most event openers are a rendered MP4 that someone hits play on, and most AI-made "motion graphics" are slides with fades. Cue is neither. It is a live, operator-cued opener that moves like a film. One accent dot is the whole story. It orbits the holding screen while the room fills. On GO it draws the PhE "people" pill around the first word and the "places" circle around the second. It falls onto a floor line that slams the night back in, underlines the third line, then sweeps the mark into being and lands as the mark's last dot. *People + places = experiences*, told by the shapes of the logo itself.

**Target output and venue.** A keynote stage LED wall or projection (1920×1080 or 4K, or a wide pixel map like 3840×1080), a launch reveal, a foyer or booth ident in loop mode, and the same piece exported as a 9:16 reel opener or a pitch-deck teaser.

| Phase | What happens |
|---|---|
| **Attract** (holding) | Night ground with a living dot grid. The event title drifts through the frame as ghost outline type. The accent dot orbits a hairline ring with four quiet ticks, like a clock face for the show. A "Starting soon" caption sits bottom left and a small mark bottom right. It runs forever. |
| **Engage** (GO) | The ring folds into the dot and the camera pushes in. The dot pops a shockwave ring that opens a Warm White ground. Then: word 1 rises into a masked line while the dot draws a violet pill around it. A whip pan to word 2, where the dot draws a circle. The dot drops onto a floor line, and the impact slams a night block up. Word 3 slides in and the dot underlines it. |
| **Payoff** | The dot sweeps the mark in from left to right, passing over the mark's own dots, and lands as the third one. The title rises in, then one meta line. The mark holds for a set time, or until the next GO in stage mode. |
| **Reset** | The title leaves, the mark folds back into the dot (wiped away towards it), the dot returns to its orbit and the holding loop draws itself back in. |

**Art direction.**
- **Palette:** PhE flat colours only. Projection-safe black `#07060A` and Warm White `#F4F1EB` are the only grounds. Violet `#2A0D6E` is used for type and strokes on Warm White, and Warm White type on night. Electric Blue `#2563EB` is used for exactly one dot, which becomes the mark's third. There are no gradients, glows, vignettes or leaks.
- **Type:** DM Sans 700 for display (tracking −3.5 %), and 500 for labels in sentence case. Every text element is at least 30 px per 1080 px.
- **Motion:** authored easings (outQuint rises, an inOutQuint whip with a 2° bank, gravity on the drop, a squash on impact, a small overshoot on landing). A breathing camera sits on top of the authored keys. The dot grid moves with parallax.
- **Sound:** live cues from Tone.js: a membrane thump on the pop and the impact, pink-noise air on the whip, a pluck when the circle closes, and a bell chord plus pad when the dot lands. Turn them off in the panel when the show's own playback carries the music.

## Run

```bash
cd prototypes && python3 -m http.server     # http://localhost:8000/bang-motion/
#   ?demo=1                                   synthetic GO every ~23 s
#   ?theme=briefs/aurora-launch.json          a client brief (fictional example)
#   ?theme=phe-light | gallery                other built-in themes
#   ?output=4k | portrait | 3840x1080         output size (also in the panel)
node _tools/check.mjs bang-motion 5000 demo=1
node _tools/capture.mjs bang-motion          # showcase.mp4, poster.jpg, preview.png
node bang-motion/tools/lint-sequence.mjs     # anti-slide + brand checks on sequence.js
```

## Controls

- **GO:** Space, Enter, Page Down, → or ↓ (so any presentation clicker works), a tap or click, a phone on the relay (Input → Phone controllers, with `node _kit/relay/server.mjs`), or the panel's **GO** button. GO during the reveal hold goes straight to reset.
- **Blackout:** **B** or **.** (the clicker "blank screen" keys) or the panel button. It fades to the ground colour and back.
- **Operator panel (C or a triple-tap top-left).** It has the kit sections (output preset and pixel map, rotation, corner pin, theme and client JSON loader, idle, volume) plus these piece settings:
  - **Mode:** *Stage* waits for GO. *Loop* (booth/foyer) auto-cues after the holding time.
  - **Sequence speed:** 0.7–1.4.
  - **Hold the mark for:** a number of seconds, or **hold until next GO** for keynotes.
  - **Holding ghost title**, **living dot grid**, **dot trail** and **sound cues** switches.
  - Settings persist and export as JSON: that file is the show file.

## The production pipeline (what PurpleHat actually uses)

| Piece | File |
|---|---|
| Live engine (kit piece) | `main.js`: draws the sequence as a pure function of state, seconds since GO and clock time. Capture, scrubbing and live playback match frame for frame. |
| The opener as data | `sequence.js`: beats, grounds and their triggers, camera keys, text sizes and sound cues. |
| Client brief | `briefs/<client>.json`: a kit client theme with colours, logo SVG and copy (`holding w1 l1 w2 l2 w3 l3 title meta`). See `briefs/aurora-launch.json` (a fictional product launch). |
| Rules check | `tools/lint-sequence.mjs`: no fading sections, varied transitions, a persistent subject, ≤ 2 text levels, ≥ 30 px text, triggered colour changes, on-brand grounds, a moving camera, length. Exit code 1 on failure, so an agent can self-check. |
| Masters | `tools/export.mjs --theme <brief> --output 1080p|4k|portrait|WxH [--fps 50] [--still t]`: frame-exact MP4 or PNG into `exports/` (git-ignored). |
| Agent skill | `skill/phe-opener/SKILL.md`: copy it to `~/.claude/skills/phe-opener/` (or the project's `.claude/skills/`). Claude Code then turns a brief into a style brief, the client JSON, lint and stills, and delivers the masters. |

A new client opener is usually a JSON file and a logo. Only a structural change touches `sequence.js`, and new beat kinds touch `main.js`.

## Venue setup

- **LED wall:** set Output → Custom to the processor's pixel map (for example 3840×1080 for a 12×3.4 m P3.9 wall). Line weights and text scale from the short side, so check the labels from the back row. At a P3.9 pitch the 30 px minimum is about 12 cm cap height.
- **Projection:** 10,000+ lumen laser for stage, or 6,000+ for a foyer. Use a short throw if the presenter walks in front. Use the corner pin (panel → Calibration) to key the image in. The night ground is black, so the blacks stay clean.
- **PC:** any laptop with a recent GPU and Chrome in kiosk mode (`--kiosk --autoplay-policy=no-user-gesture-required`). It is a light 2D canvas piece (a few hundred grid dots, a handful of paths and glyphs) with adaptive quality on the grid and trail. Verify 60 fps on the show machine at the real output size. A wired clicker or a phone on the venue LAN is the cue.
- **Show control:** if the show runs from QLab, Resolume or a vision mixer, feed Cue as a live input and fire GO with a clicker or keyboard macro. Or export the masters with `export.mjs` and play them as clips (they are silent: lay the music in the show playback).
- **Install:**
  1. Serve `prototypes/` locally and open the piece with the client brief.
  2. Press C. Set the output size, corner pin, mode and hold, and the volume.
  3. Run GO twice in rehearsal and export the settings JSON.
  4. On show day, set kiosk fullscreen and hide the cursor.

## Serves

Event stages (keynote walk-ins, launch reveals, award stings), *living-swarm* and *collective-heartbeat* brand moments, client pitches (the same piece with the client's brief, sent as a link or an MP4), and reels (export `--output portrait`).

## Credits and licenses

- **Method:** [Bang Motion](https://github.com/bangtutorial/bang-motion) by Bang Tutorial, MIT, read at `c1aa65e921c970d858705fcb4a53a8294d1a4131` (v1.19.0). We adapted its structural anti-slide rules (one world, a moving camera, a persistent subject, ≤ 2 text levels, visible triggers for colour changes, no fading sections) into a linter and a skill. **No code from the repo is used.** Bang Motion builds single-file GSAP pages loaded from a CDN. Cue is our own deterministic engine on the PurpleHat kit, and it runs offline.
- **Ours:** all code here. The PhE mark is drawn from `_kit/brand/logo-geom.js` (master geometry). DM Sans is under the SIL OFL. Tone.js is MIT, vendored in `_lib/`.
- **Fictional:** the "Aurora One" brief and logo are invented for testing client themes.
