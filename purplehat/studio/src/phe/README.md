# PhE motion kit (PurpleHat Events): Remotion

The kit for 9:16 reels: 1080 x 1920, 30 fps. Every component draws SVG into one full-frame `<svg>` (`PheFrame`), so positions are exact pixels and text sits on real baselines.

## Brand rules the kit enforces

- **Grounds:** Warm White `#F4F1EB`, white, or a brief Electric Blue moment (`GROUND`). There is no violet ground. The kit uses flat colour only: no gradients, glows, blur or 3D.
- **Colour balance:** about 70% neutral, 20% Violet `#2A0D6E` (type and strokes) and 10% Electric Blue `#2563EB`. Use at most **one** accent blue dot per composition, besides the logo's own three.
- **Logo:** drawn from the master geometry in `brand/phe-logo.js`, which is copied verbatim from `purplehat/brand/code`. The kit only applies uniform scale and translate. `placeLogo` throws if a lockup would go below its minimum width. Clear space is `place.clear` (51 units).
- **Type:** DM Sans, loaded locally from `public/phe/fonts`, stands in for Satoshi. Headlines are Medium with tight tracking, body is Regular, and labels are Medium caps with wide tracking. Use sentence case.
- **Motion:** easing is authored (beziers and springs), never linear. Strokes draw along their centre lines. Dots drop, bounce at most twice, and land on the beat.
- **Safe zones:** keep text out of the top 220 px and the bottom 420 px, with 90 px side margins (`SAFE`). The debug overlay never shows in renders.

## Files

| File | What it gives you |
|---|---|
| `tokens.ts` | `C` (palette), `GROUND`, `FRAME`, `TYPE` (display/h1/h2/h3/bodyL/body/label at 1080 px), `FONT_STACK` |
| `motion.ts` | Easing, springs, beats, stagger and dot physics (see below) |
| `Layout.tsx` | `PheFrame`, `SAFE`, `SAFE_RECT`, `GRID`, `colX(c)`, `span(n)`, `snap(y)`, `Fill`, `DebugOverlay` |
| `Logo.tsx` | `placeLogo`, `PheLogo`, the poses (`drawDropPose`, `dotRunPose`, `breathePose`, `restPose`), `PeoplePlaces`, `timingOnBeats`, cue helpers |
| `Dot.tsx` | `Dot` (squash/stretch about its ground contact), `DropDot`, `hopPose` |
| `Stroke.tsx` | `Stroke` (centre-line draw over a `range`), `PillStroke`, path builders (`linePath`, `circlePath`, `pillHalves`, `pillShape`) |
| `Capsule.tsx` | `Capsule` (pill plus person toggle), `toggleAnim` (draw, anticipation, travel, squash), `knobX` |
| `Type.tsx` | `usePheFont`, `measure`, `wrap`, `layoutText`, `TextBlock`, `Headline`, `Body`, `Label` |
| `Patterns.tsx` | The nine systems: `ToggleField`, `Ripple`, `StrokeGapDot`, `Constellation`, `Monogram`, `Lanes`, `HalftoneCapsule`, `Supergraphic`, `Orbit` (and `PATTERNS`) |
| `Transitions.tsx` | `PillReveal`/`PillWipe`, `IrisReveal`/`DotIris`, `StrokeReveal`/`StrokeSweep`, `matchDot`, `matchRect`, `swapped` |
| `EndCard.tsx` | `EndCard`, `endCardLayout`, `endCardTimes`, `endCardHoldOK`, `END_CARD_TAGLINE`, `END_CARD_URL` |
| `index.ts` | Barrel export of everything above |
| `PheRoot.tsx`, `entry.ts` | A stand-alone Remotion root for the kit, so renders stay offline |
| `kit-test/` | `PheKitTest` (the 6 s test piece), `timeline.ts` (its beat sheet and sound cues), `PheKitSheet` (a QA sheet of the nine patterns) |

## motion.ts

```ts
EASE.arrive | drop | travel | pulse        // the guidelines' four curves (p.41)
EASE.enter | exit | overshoot | anticipate | draw | pen
SPRING.enter | overshoot | snappy | heavy   // use with springAt(frame, fps, start, "overshoot")
prog(frame, start, dur, ease)              // eased progress, 0..1
tween(frame, start, dur, from, to, ease)
keys(frame, [[f, v], [f, v, "overshoot"], ...])   // keyframes with an ease per segment

beatGrid(bpm, fps, offset?)                // const B = beatGrid(150, 30); B(4) gives frame 48; B.len is 12
framesPerBeat(bpm, fps), beatFrame(n, bpm, fps)
stagger(i, n, step, "start"|"end"|"center"), staggerProg(frame, start, i, step, dur, ease)

dropLand(tSec, { unit, fromPx, h1, e, squash })   // the brand's gravity: drop, at most 2 rebounds, jelly settle
dropLandAt(frame, landFrame, fps, opts)
hopPx(frame, f0, f1, x0, y0, x1, y1, apex, fps)  // ballistic hop, stretches along its speed
squash(s), stretchFromVelocity(vy), contactSquash(frame, f, hold), settle(frame, f, fps)
anticipation(frame, goFrame, dur, amount), breathe(frame, period, amp)
```

## Logo

```tsx
const place = placeLogo("primary", { width: 600, left: SAFE.side, top: 560 }); // "mark" | "primary" | "horizontal" | "stacked"
<PheLogo place={place} pose={drawDropPose(t, timingOnBeats(DRAW_DROP_BRAND, [2.4, 2.6, 2.8]))} />
<PheLogo place={place} pose={dotRunPose(t)} />
<PheLogo place={place} pose={breathePose(t)} />      // idle; 4 s seamless loop
<PeoplePlaces place={place} t={t} />                 // the brand's "C" film: pill plus circle, toggle, morph into the E
```

`drawDropPose` options: `strokes`, `beats` and `word` (in seconds), `dropHeight` (in units), and `drawEase` (`EASE.pen` avoids pen-down blobs at 30 fps). `DRAW_DROP_STING` is the guidelines' 2.1 s sting; `DRAW_DROP_BRAND` is the 5 s preset. `place.dot(id)` gives a dot's rest centre in px, for match cuts. Pass `hideDots` when the caller draws a dot itself. `variant` is `twotone` (the default), `violet`, `blue`, `white` or `black`.

## Type

```tsx
const head = layoutText(["Ideas take", "shape here."], "display", SAFE.side, 1040, { stop: "dot" });
<TextBlock layout={head} frame={frame} reveal={{ start: 30, stagger: 6, dur: 15, by: "line" }}
           exit={{ start: 60, stagger: 2, dur: 10, ease: "drop", dir: "down" }} />
// head.stop gives { x, y, r }: the full-stop slot where a brand dot can land
<Label text="People + places" x={90} baseline={640} frame={frame} reveal={{ start: 15 }} />   // tracking settles in
<Body text="..." x={90} baseline={1300} width={span(5)} frame={frame} reveal={{ start: 40 }} />
```

Reveals rise through a mask on each line's or word's own band, with no fades or blurs. Baselines snap to the 8 px grid.

## Capsule

```tsx
const tog = toggleAnim(frame, fps, { drawAt: 13, drawDur: 14, onAt: 27, onDur: 9 });
<Capsule cx={270} cy={760} w={360} h={144} ring={16} {...tog} />   // outline track, the knob turns blue (p.40)
// fill={tog.on} gives the solid people-places style; retract={0..1} reels the empty pill out
```

## Patterns

```tsx
<Ripple x={0} y={1100} w={1080} h={600} u={64} progress={p} exclude={[textBox]} />
```

All nine take `x, y, w, h, u` (the module in px), `color`, `accent` (the one blue shape), `progress` (animate-in), `t` (seconds, for loops), `exclude` and `seed`. Shapes that would touch an `exclude` rect are not drawn, so patterns never sit under text or the logo. Pass the text and logo boxes plus their clear space.

## Transitions

```tsx
<PillReveal p={p} rows={6} dir="right">{nextScene}</PillReveal>
<PillWipe p={p} color={C.white} />                       // the plate covers at p 0 to 0.5, then uncovers
<DotIris p={p} x={dot.x} y={dot.y} r0={dot.r} color={C.blue} />   // the only sanctioned blue full-bleed moment
<StrokeReveal p={p} bands={5} angle={-24}>{nextScene}</StrokeReveal>
const m = matchDot(frame, fps, knobGeom, stopGeom, f0, f1, apex);  // match-cut one dot between layouts
```

Plates are Warm White, white or Electric Blue, never Violet.

## End card

```tsx
<EndCard frame={frame} fps={fps} beats={[72, 78, 84]} heroFrom={prevSceneDot} heroDepart={62} />
```

The end card shows the primary lockup (draw-on with the P, h and E dots landing on `beats`), then the tagline "Events for a more connected tomorrow." and the URL. `heroFrom` lets the previous scene's accent dot hop in and become the E dot. Hold at least 2.5 s after `endCardTimes(beats, fps).settled`; `endCardHoldOK(beats, fps, endFrame)` checks this. `END_CARD_URL` (purplehatevents.in) is still **to confirm** with the client.

## Sound

```bash
node --no-warnings scripts/phe-cues.mjs src/phe/kit-test/timeline.ts > public/phe/audio/kit-test.cues.json
python3 scripts/phe_score.py public/phe/audio/kit-test.cues.json public/phe/audio/kit-test.wav   # -14 LUFS, peaks under -1 dBTP
```

`phe_score.py` (numpy plus ffmpeg) synthesises everything itself:

- a warm additive pad that follows a roman-numeral chord plan, with a bass root;
- a soft pluck bed on the beat grid;
- foley on cues: `land`, `bounce`, `pop` (pitched to the key, with automatic brand rebounds), `tick`, `toggle`, `whoosh`, `draw`, `rise` and `sign` (a chime).

It then normalises to -14 LUFS. A composition plays the result with `<Html5Audio src={staticFile("phe/audio/....wav")} />`; `PheKitTest` passes it through `PheFrame`'s `html` slot.

## Render

The compositions are registered in `src/Root.tsx` (Studio) and in `src/phe/PheRoot.tsx`. Render through `src/phe/entry.ts`: the main root also loads other projects that fetch web fonts, which fails offline.

```bash
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion still  src/phe/entry.ts PheKitTest out.png --frame=100 --props='{"muted":true}' --browser-executable=$BX
npx remotion still  src/phe/entry.ts PheKitTest dbg.png --frame=40 --props='{"muted":true,"debug":"force"}' --browser-executable=$BX   # safe-zone overlay
npx remotion render src/phe/entry.ts PheKitTest ../reels-2027/remotion/_kit-test.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac
```
