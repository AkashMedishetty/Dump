# PhE overlay templates (Remotion)

These are three reusable overlays for hook-led reels shot on our own footage. Each one is a React component with typed props, and each has a demo composition at 9:16 and at 16:9.

| Template | What it does | Compositions |
|---|---|---|
| **MissionCard** | A game-style mission title card: a `MISSION 03` chip with a blinking status dot, a running clock, a title slab, an objective band and a checklist that ticks. A `MISSION COMPLETE` stamp slams in and the status dot hops into it as its full stop. Optional letterbox bars. | `Overlays-mission-card`, `Overlays-mission-card-16x9` |
| **NumberedCallouts** | Numbered labels pinned to points in the footage. A pin ring draws, then a leader line runs out to a capsule card with a number disc, and the 01 / 04 counter rolls. Cards are auto-placed inside the safe zones and never overlap. Exits run in reverse. | `Overlays-callouts`, `Overlays-callouts-16x9` |
| **SpeedRamp** | A frame-accurate speed ramp from clip A into clip B. It includes motion blur during the fast part, a camera push, an optional match cut and a whoosh that peaks on the cut. | `Overlays-speed-ramp`, `Overlays-speed-ramp-16x9` |
| **TemplateDemo** | 9:16, 12 s. All three run over placeholder footage, then the PhE end card ("We compose experiences."). The soundtrack is mastered to -14 LUFS. | `Overlays-template-demo` |

Everything uses our own design system: DM Sans, flat Violet / Night Ink / Warm White slabs, and the brand dot as the single Electric Blue accent. There are no gradients or glows on any graphics. The only blur is the speed ramp's motion blur, which applies to the footage. MissionCard is "game-style" in structure only. It does not use any game's logo, typeface (no Pricedown), artwork or trade dress.

## Swapping in your clip

1. Copy the file into `purplehat/studio/public/`, for example `public/loadin/truss-0412.mp4`. H.264 MP4 or MOV both work; 9:16 phone footage is fine, and so is 16:9, which gets cover-cropped.
2. Set the clip prop to the path relative to `public/`, for example `"loadin/truss-0412.mp4"`. Full `https://` URLs also work.
3. Render, passing the props on the command line (see below) or by editing the demo props in the component file.

```bash
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/phe/entry.ts Overlays-mission-card out/mission.mp4 \
  --props='{"clip":"loadin/truss-0412.mp4","clipStart":3.2,"mission":"07","title":"Doors at 7, stage at 6","objective":"Full rehearsal before the first guest walks in.","checklist":[{"label":"Line check","at":30},{"label":"Walk-in loop","at":48}],"timer":{"from":"17:20","to":"18:55"},"inAt":0,"completeAt":70,"outAt":130}' \
  --browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac
```

`--props` merges over the demo props key by key: anything you don't pass keeps its demo value. Pass `"clip": ""` for a transparent render with no footage. You can also put the JSON in a file and pass `--props=./my-mission.json`.

Times are **frames** at 30 fps. Put entrances and pops on the beat of your track: at 120 bpm a beat is 15 frames; at 128 bpm it is 14.06.

Positions (callout points, match-cut points) are **design px**: the frame is always 1080 x 1920 in portrait and 1920 x 1080 in landscape, whatever the output resolution. Values between 0 and 1 are read as fractions of the frame, so `{"x":0.5,"y":0.37}` is centre, 37% down. To find a point, open the composition in the Studio (`npm run dev`), scrub to the frame, and read the pixel off a screenshot of the 1080-wide preview.

Every template also exports an overlay-only component (`MissionOverlay`, `CalloutsOverlay`). Leave `clip` unset and the template renders transparent, so you can stack it in your own composition over any footage layer. `TemplateDemo.tsx` shows how.

## Props

### MissionCard

| Prop | Type | Default | Notes |
|---|---|---|---|
| `clip` | string | none | Footage under the card. Omit for a transparent overlay. |
| `clipStart` | number (s) | 0 | Seconds into the clip. |
| `clipVolume` | 0..1 | 0 | The clip's own audio (muted by default). |
| `mission` | string | **required** | Shown in the chip as `MISSION <mission>`, e.g. `"03"`. |
| `kicker` | string | `"Mission"` | The chip word, e.g. `"Day"` or `"Level"`. |
| `title` | string | **required** | Sentence case. Balanced wrap; `\n` forces a break. The card hugs the title. |
| `objective` | string | none | One line in the Violet band under the title. |
| `objectiveLabel` | string | `"Objective"` | |
| `checklist` | `{label, at}[]` | none | Each row ticks on frame `at`. A count and a progress bar follow. |
| `timer` | `{from, to, suffix?, label?}` | none | Clock pill. `from` and `to` are `HH:MM` or `HH:MM:SS`. It counts from `inAt` to `completeAt` (or to the last tick). `suffix` is e.g. `"AM"`; `label` defaults to `"Clock"`. Pass `{"from":"10:00","to":"00:00","label":"T-minus"}` for a countdown. |
| `inAt` | frame | 0 | The entrance. Put it on a beat: the bars slam in, slabs wipe on, and text rises through masks. |
| `completeAt` | frame | none | The stamp lands, the HUD kicks, and the status dot hops into the stamp. Omit for no stamp. |
| `stampText` | string | `"Mission complete"` | Set in caps. |
| `outAt` | frame | none | The exit (about 14 frames). Omit to hold to the end. |
| `letterbox` | boolean | true | Night Ink bars: 150 px in portrait, 104 px in landscape. |
| `sfx` | boolean | true | One-shots: slam, ticks, stamp and exit. |
| `debug` | boolean | false | Shows the safe zones. |

### NumberedCallouts

| Prop | Type | Default | Notes |
|---|---|---|---|
| `clip`, `clipStart`, `clipVolume` | | | As for MissionCard. |
| `items` | `CalloutItem[]` | **required** | See the next table. |
| `title` | string | none | A Violet heading chip next to the counter, e.g. `"Anatomy of a load-in"`. |
| `outAt` | frame | none | Every remaining callout exits (reverse draw). |
| `counter` | boolean | true | The `01 / 04` counter with the blue dot. |
| `sfx` | boolean | true | A pop per pin, and a whoosh on exit. |
| `debug` | boolean | false | |

`CalloutItem` fields:

| Field | Type | Notes |
|---|---|---|
| `label` | string | Short and in sentence case. Set at 42 px so it reads on a phone. |
| `sub` | string | Optional second line, set at 30 px. |
| `x`, `y` | number | The point in the footage, in design px or as a 0..1 fraction. |
| `at` | frame | When the pin starts drawing. The card lands 13 frames later. |
| `n` | number | The number on the disc (default: list position). |
| `until` | frame | This callout's own exit (default: `outAt`). |
| `side` | `"left"`, `"right"` or `"auto"` | Forces the card to one side of the pin. Auto picks the side with more room. If neither side fits, the card hangs above the pin. |
| `dy` | px | Nudges the card up (negative) or down (positive) from its automatic spot. |

Safe zones are respected automatically: in 9:16, top 220, bottom 420 and sides 90 px; in 16:9, top 72, bottom 88 and sides 120. Points can sit anywhere in the frame; only the cards and text are kept inside the safe zones.

### SpeedRamp

| Prop | Type | Default | Notes |
|---|---|---|---|
| `clipA`, `clipB` | string | **required** | The outgoing and incoming clips. |
| `aStart` | s | 0 | Where A starts at frame 0. |
| `bStart` | s | 0 | Where B is at the cut. |
| `cutAt` | frame | **required** | The first frame of B. Put it on a downbeat. |
| `rampFrames` | frames | 16 | The total ramp: half speeds A up before the cut, half slows B down after. 12 to 24 feels right. |
| `curve` | `"expo"`, `"smooth"`, `"snap"` or `[x1,y1,x2,y2]` | `"expo"` | The shape of the speed build. A 4-number array is a cubic bezier. |
| `peakRate` | x realtime | 8 | The top speed at the cut. |
| `direction` | `"up"`, `"down"`, `"left"` or `"right"` | `"up"` | The push travel and the blur axis. |
| `push` | 0..1 | 1 | Camera push strength (zoom plus travel, always inside the overscan, so no edges show). |
| `blur` | 0..1 | 1 | Motion blur: up to 8 real source frames averaged across a 180-degree shutter, plus a one-axis blur along `direction`. 0 turns it off. |
| `match` | `{a:[x,y], b:[x,y]}` | none | Match cut. A zooms into point `a`; B lands with point `b` sitting on `a`, then glides home. There is no flash frame and no blank frame. |
| `sfx`, `sfxVolume` | | true, 0.9 | The whoosh (short, medium or long, picked from `rampFrames`) peaks on the cut. |

The source timing is exact. Every output frame shows a computed source time (via `<Freeze>` and `<OffthreadVideo>`), and the ramp maths is exported as `rampModel()`. Footage shot at 50 or 60 fps gives smoother ramps and better blur.

## Render commands

Run everything from `purplehat/studio`. The kit entry keeps renders offline. If another project registered in `PheRoot` is mid-edit and breaks the bundle, swap `src/phe/entry.ts` for `src/purplehat/overlays/entry.ts`, which registers only this pack.

```bash
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
R="--browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac"

# 9:16 (1080 x 1920)
npx remotion render src/phe/entry.ts Overlays-mission-card  out/mission-9x16.mp4  $R
npx remotion render src/phe/entry.ts Overlays-callouts      out/callouts-9x16.mp4 $R
npx remotion render src/phe/entry.ts Overlays-speed-ramp    out/ramp-9x16.mp4     $R
npx remotion render src/phe/entry.ts Overlays-template-demo out/template-demo.mp4 $R

# 16:9 (1920 x 1080): the same components re-lay themselves out for landscape
npx remotion render src/phe/entry.ts Overlays-mission-card-16x9 out/mission-16x9.mp4  $R
npx remotion render src/phe/entry.ts Overlays-callouts-16x9     out/callouts-16x9.mp4 $R
npx remotion render src/phe/entry.ts Overlays-speed-ramp-16x9   out/ramp-16x9.mp4     $R

# stills
npx remotion still src/phe/entry.ts Overlays-mission-card out/mission.png --frame=112 --browser-executable=$BX
npx remotion still src/phe/entry.ts Overlays-callouts     out/callouts.png --frame=100 --browser-executable=$BX

# transparent overlay only (ProRes 4444 with alpha), to lay over footage in an NLE
npx remotion render src/phe/entry.ts Overlays-mission-card out/mission-alpha.mov \
  --props='{"clip":"","sfx":false}' \
  --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --browser-executable=$BX
```

When you set your own clip, its duration does not change the composition's length (the demos run 180, 150 and 90 frames). Add `--frames=0-239` to render a range, or register your own `<Composition>` with the duration you need.

## Sound

- **One-shots** (`public/overlays/sfx/*.wav`): slam, tick, stamp, pop, out and three whooshes. They are synthesised with the PhE score's own voices (no samples) and peak-normalised to -3 dBFS:
  `python3 src/purplehat/overlays/sound/make_sfx.py public/overlays/sfx`
- **TemplateDemo soundtrack**: `timeline.ts` holds the beat sheet and the cue list. It renders a pad, plucks and foley on every event, mastered to **-14 LUFS** with true peak under -1 dBTP:
  ```bash
  node --no-warnings scripts/phe-cues.mjs src/purplehat/overlays/timeline.ts > public/overlays/audio/template-demo.cues.json
  python3 scripts/phe_score.py public/overlays/audio/template-demo.cues.json public/overlays/audio/template-demo.wav
  ```
- When you lay the templates' `sfx` over your own music, check the final mix and normalise it to -14 LUFS, for example `ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1:LRA=11 -c:v copy out.mp4`.

## Files

| File | |
|---|---|
| `MissionCard.tsx`, `NumberedCallouts.tsx`, `SpeedRamp.tsx` | The templates, with demo props at the bottom of each file. |
| `TemplateDemo.tsx`, `timeline.ts` | The 12 s showcase and its beat sheet and cue list. |
| `stage.tsx` | Design-space SVG, aspect-aware safe zones, `Footage` (cover-fit, frame remap) and `SfxAt`. |
| `parts.tsx` | Slabs (wipe on, retract, flat offset block), tabular clock digits, balanced wrap, shake. |
| `Placeholder.tsx` | Synthetic placeholder clips A and B. Re-render them with `npx remotion render src/phe/entry.ts Overlays-placeholder-a public/overlays/placeholder.mp4 --muted` (and `-b` to `placeholder-b.mp4`). |
| `Root.tsx`, `entry.ts` | Composition registry (appended to `src/phe/PheRoot.tsx`) and the pack-only entry. |
| `sound/make_sfx.py` | The one-shot SFX generator. |

The end card URL (`purplehatevents.in`) is still marked "to confirm" in the kit.
