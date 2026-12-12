# Audios 7 — "Cue 7" promo film (treatment v1)

30 s · 1080×1920 (Audios7Cue7) and 1920×1080 (Audios7Cue7Wide) · 30 fps · 900 frames · one continuous camera, no cuts.
Built in Remotion 4 from pure functions of the frame number. Score made in code (`scripts/audios7-promo/score.py`).

## The idea
Every show runs on cues. The hero is a stage manager's cue light: a small black box with a red STANDBY lamp and a
round green GO lamp in brand green #87BE45. It is to Audios 7 what the full stop is to PurpleHat. Red blinks are the
anticipation; GO is the move. Each world opens out of the GO lamp's glow on a downbeat, and the cue light rides
into every world as a practical clamped to the rig (the fly bar, the truss, the wall frame), so it is never off
screen for more than a beat. At the end the GO lamp flies home into the AUDIOS 7 wordmark and lights the 7.

## Grammar
- **No cuts.** A world opens as a circle of green light growing out of the GO lens while the camera pushes into it.
- **Character.** The box has weight. Before every GO it crouches (squash 0.86 on its base), on GO it springs
  (stretch 1.16 up the move), then settles with a damped overshoot. Lamps are glass: lens gradient, specular, bloom.
  Everything it touches reacts: the desk catches a green spill, the rig twitches, dust kicks.
- **Depth.** Four or more layers per world: textured haze and back light, the built object, particles and air,
  then type and the cue-stack readout. A slow push on top of every move. Parallax by layer depth.
- **Type.** Saira Extra Condensed for the world names, Geist Mono for the readout. Glyphs rise out of a mask.
  Facts only (FILMS.md). No client names, no event names, no other numbers.
- **Readout.** A lighting-desk cue list in mono (QLC+ cue-stack layout): `Q2  LIGHT   STANDBY ▸ GO`, with the
  fade bar running. It is the film's clock.
- **Flash safety.** No full-frame flash faster than 3 per second. Full-frame lifts happen on bars only (every 2 s).
  Beat-rate motion is small (a lamp, a cone push), never whole-frame luminance.

## Beat map (120 BPM: beat 0.5 s = 15 f · bar 2 s = 60 f · bars start at 0.0)
Each cue: STANDBY blinks on GO−1.5 s and GO−1.0 s, the crouch on GO−0.5 s, GO on the downbeat.

| s | f | Cue | Picture | Sound |
|---|---|---|---|---|
| 0–0.5 | 0–15 | black | The box rises out of black on a dark desk: rim light only, dust in the air | room tone, desk hum |
| 0.5, 1.0 | 15, 30 | STANDBY | Red lamp blinks twice; the box shivers on each. Readout types `Q1 SOUND STANDBY` | relay click + 1.4 kHz tick |
| 1.5–2.0 | 45–60 | crouch | Box squashes down, red holds, camera eases in | reversed air riser |
| 2.0 | 60 | **Q1 GO** | GO lamp fires green, the box springs. The glow becomes the portal | GO tone (sine 880+1320) + sub thump |
| 2–6 | 60–180 | **Q1 SOUND** | Inside the glow: the green dust cap of a woofer. The cone pushes on every beat and throws rings of air. The camera rides a ring back and up to the line-array hang (J-curve, fly frame, two chain hoists) in haze. Cue light clamped to the fly frame. Type: SOUND · *Line arrays, flown or stacked* | sub thump per beat, air whoosh per ring, low drone |
| 6.0 | 180 | **Q2 GO** | The rings snap into beams: each ring collapses to a lens on a truss | beam snap |
| 6–10 | 180–300 | **Q2 LIGHT** | Moving heads home (pan sweeps to the end stop and back, tilt follows, overshoot), then fire on bar 8.0 through textured haze; beams chase on beats. Type: LIGHT · *1,000+ lighting fixtures owned* | servo whir per head, beam snap on 8.0 |
| 10.0 | 300 | **Q3 GO** | Beams land on an LED wall | digital shimmer |
| 10–14 | 300–420 | **Q3 AV** | The wall ripples alive pixel by pixel: a reaction-diffusion pattern grows across the panels, never blown to white. Type: AV · *LED walls · projection* | shimmer arps |
| 14.0 | 420 | **Q4 GO** | The wall's pixels fly off | metal clunk |
| 14–18 | 420–540 | **Q4 PRODUCTION** | Pixels become truss sections and set pieces that lock together, spigot by spigot. Type: PRODUCTION · *Woodwork, printing, fabrication* | clunks on beats |
| 18.0 | 540 | **Q5 GO** | Pull back | crowd swell |
| 18–22 | 540–660 | **Q5 SHOW** | Full stage, far dark crowd silhouettes for scale, confetti bursts. Type: *80+ production crew* | crowd swell, confetti pops |
| 21.5 | 645 | hush | One beat of silence; only the cue light's red lamp | silence |
| 22.0 | 660 | **Q6 DROP** | The whole rig on the downbeat; full-frame lift on bars only | the drop: kick, sub, chord, crash |
| 24.0 | 720 | **Q7 GO** | Everything goes dark except the GO lamp | sub fall |
| 24.5–26.0 | 735–780 | fly | The lamp crouches, flies an arc (stretch), and lands as the light in the 7 of AUDIOS 7 on the 26.0 downbeat | whoosh, landing thump, chord |
| 26–30 | 780–900 | lockup | AUDIOS 7 · Sound · Light · AV & Production · *Why settle for less?* · Hyderabad, since 2011 | pad tail |

## Camera
One virtual camera (`cam(t)`: x, y, zoom, roll) drives every layer, each by its own depth factor, so a move is
parallax rather than a flat zoom. Hook: a 3 % push. Each GO: a 0.5 s expo push into the GO lens while the portal
opens (no cut, the next world is already behind the glow). Q1: 2.6× on the cone easing back to 1× while the
camera rises to the hang. Q2: a slow pan under the truss, beams across frame. Q5: the long pull back. Q7: a push
on the wordmark that ends dead still on 28.0.

## Sound map (one signature sound per cue)
| Cue | Signature |
|---|---|
| STANDBY | relay click + short 1.4 kHz tick per red blink |
| GO | sine 880 + 1320 with soft edges and a sub thump |
| Q1 SOUND | **sub thump** on every beat (48 Hz sweep), whoosh per ring |
| Q2 LIGHT | **servo whir** (stepped pitch glide with gear buzz) per head, **beam snap** (noise crack + high zip) on 8.0 |
| Q3 AV | **digital shimmer**: fast square-wave arps through a comb |
| Q4 PRODUCTION | **metal clunk**: inharmonic modal partials + thud |
| Q5 SHOW | **crowd swell**: filtered noise swell with random claps |
| Q6 DROP | **the drop**: kick + sub + E5 chord + crash, then a half-time groove |
| Q7 | whoosh, landing thump, A-major pad (the 7 lights) |

Groove from Q1: four-on-the-floor in E minor (Em C G D), hats on eighths, a mono saw bass. Mastered to
−14 LUFS integrated, true peak ≤ −1 dBTP, measured with ffmpeg ebur128.

## Shared clock
`grid.json` holds the BPM, cue GO times and event times. `score.py` reads it to place every sound and the picture
imports it to place every move, so sound and picture cannot drift (agentic-motion-graphics: the score's beat grid
drives the picture).
