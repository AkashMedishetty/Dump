---
name: phe-opener
description: Make a PurpleHat Events stage opener, launch reveal, booth ident or reel opener on the "Cue" engine (prototypes/bang-motion). Use when someone asks for an event opener, a show intro, a launch/logo reveal, a keynote walk-in loop, a pitch teaser opener or "a motion graphic that doesn't look like slides" for a PurpleHat or client event. Turns a brief into a client theme JSON + sequence, lints it against anti-slide and PhE brand rules, and exports stage, 4K and 9:16 masters.
---

# PhE opener (Cue engine)

Cue is a show-control opener: a holding loop runs on the screen until the operator presses GO (clicker, Space, tap, phone), then one continuous camera move carries a single accent dot through a world of type and shapes until the dot lands as the last dot of the mark. The mark holds, then folds back into the dot and the holding loop returns. It is built on the PurpleHat kit (`prototypes/_kit`), so it has output presets, corner pin, themes, the operator panel and frame-exact capture.

The motion rules are our adaptation of **Bang Motion** (bangtutorial/bang-motion, MIT): one world, a camera that moves, a persistent subject, at most two text levels, colour changes with a visible trigger, no fading sections. If the upstream skill is installed too (`/plugin marketplace add bangtutorial/bang-motion`), use it for one-off web films; use this skill whenever the output must run live at a PurpleHat event or carry the PhE brand.

## 1. Brief → style brief (before touching code)

Ask for, or infer and state: client + event, the one feeling, three beats of copy (≤ 18 characters each), the title and one meta line, logo SVG, brand colours, venue output (LED pixel map, projector, 16:9 / 4K / 9:16), and whether it waits for GO (stage) or loops (booth/foyer).

Reply with a short style brief and get a yes:
- **Three concept candidates** and one pick. Cue's default structure is *mark as stage*: cue → word in a pill → word in a circle → line on a slammed block → mark reveal. Alternatives that reuse the same beat kinds: reorder beats, drop one, or make the reveal the title (no logo).
- **Palette with sources**: every colour says where it came from (logo file, brand guide, venue). Grounds are only *night* and *paper*.
- **Type**: DM Sans unless the client supplies an open-licensed font file.
- **One special moment**: what is worth filming (default: the dot landing in the mark).

## 2. Build the brief as data

1. Copy `prototypes/bang-motion/briefs/aurora-launch.json` to `briefs/<client>-<event>.json`. Fill `colors` (`bg`, `ink`, `primary`, `accent`, `muted`, optional `paper`/`paperInk`), `logo.url` (an SVG next to the JSON, cropped tight to the artwork) and `copy` (`holding`, `w1 l1 w2 l2 w3 l3 title meta`).
2. Only if the structure changes, edit `sequence.js`: beat timings, grounds, triggers, camera keys, sound cues. Keep beat `kind`s to the ones `main.js` draws (`cue pill circle block reveal`); a new kind means new drawing code in `main.js` (dot path in `dotAt`, layer in `drawSequence`).
3. Run the linter and fix every FAIL:
   ```bash
   node prototypes/bang-motion/tools/lint-sequence.mjs --theme prototypes/bang-motion/briefs/<brief>.json
   ```

## 3. PhE brand rules (non-negotiable under the PhE theme)

Flat colour only: no gradients, glows, blooms, vignettes or light leaks. Never a violet or purple ground: grounds are projection-safe black `#07060A` or Warm White `#F4F1EB`. Violet `#2A0D6E` is for type and strokes on Warm White. One accent-blue dot per composition besides the logo's own three (here the dot *becomes* the third). The mark comes from `k.theme.logo` (master geometry), never retraced. Client themes may differ, but the same restraint applies.

## 4. Verify like an art director

```bash
cd prototypes && python3 -m http.server   # http://localhost:8000/bang-motion/?theme=briefs/<brief>.json
node prototypes/_tools/check.mjs bang-motion 5000 demo=1
node prototypes/bang-motion/tools/export.mjs --theme prototypes/bang-motion/briefs/<brief>.json --still 17.2
```

Look at stills at the cue, each beat, the drop and the landing (`--still <seconds>`; the demo cue fires at 2.6 s, so beat times in `sequence.js` + 2.6). Check: legible at 5 m (no text under 30 px per 1080), nothing cropped by accident, the label never sits under the dot's path, the mark is optically centred, the client logo SVG has no empty margin (the dot lands right of its bounding box). Iterate until it is calm and exact.

## 5. Deliver

```bash
B=prototypes/bang-motion/briefs/<brief>.json
node prototypes/bang-motion/tools/export.mjs --theme $B --output 1080p --fps 50     # stage master
node prototypes/bang-motion/tools/export.mjs --theme $B --output 4k                 # 4K master
node prototypes/bang-motion/tools/export.mjs --theme $B --output portrait           # reel 9:16
node prototypes/bang-motion/tools/export.mjs --theme $B --output 3840x1080          # wide LED pixel map
```

For live use, run the piece itself (not the MP4): it waits for GO, holds the mark as long as the show needs, and plays sound cues. Operator panel: **C**. Export the panel settings JSON as the show file.
