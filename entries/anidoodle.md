---
id: anidoodle
title: anidoodle — hand-drawn art and drawing-process films written as code (agent skill)
kind: skill
url: https://github.com/alexgreensh/anidoodle
demo: prototypes/anidoodle/index.html
author: Alex Greenshpun (alexgreensh)
license: Apache-2.0
license_notes: Repo is Apache-2.0 (LICENSE + NOTICE). Optional sound pack is downloaded separately; VCSL instrument samples are CC0, and the OpenAIR room impulse responses are CC BY 4.0, which requires attribution when redistributed. One public-domain reference image (Van Gogh, Almond Blossom) ships in the engine. The engine's optional Remotion backend has its own license, and companies above a small size need a paid Remotion company license. The core still and film tools use esbuild, three.js and Playwright (all permissive).
pin: 4c782c89199ed27ab6394b9b1a744eb61e9fc159
category: [generative-art, agent-skills]
tags: [drawing-process, drawing-to-animation, timelapse, making-of, hand-drawn, watercolour, risograph, pixel-art, deterministic-render, claude-code-skill, claude-code-plugin, doodle-wall, procedural-music]
stack: [TypeScript, Node.js, Canvas 2D, three.js, Playwright]
runs_in: [claude-code, node, browser]
fit: [digital-doodles-wall, mural-wall, reels-content, client-pitches, merch-takeaway]
aliases: [ani doodle, alexgreensh/anidoodle, drawing timelapse skill, code-drawn illustration, The Making Of wall]
hook: An agent skill that draws illustrations as code in 32 hand-made styles and ships the film of each one being made, mark by mark in the medium's own order. We turned the idea into a doodle wall that draws every guest's drawing back to them.
source: githubsignals (Instagram)
source_ref: https://www.instagram.com/reel/Dduy3iTjmaa/
image:
thumb: assets/thumbs/anidoodle.jpg
added: 2026-12-16
status: verified
related: [claude-paint, p5-brush, claude-animation-base, code-rendered-motion-video, remotion-agent-skills]
---

## What it is

anidoodle is an open-source **agent skill and plugin** (Claude Code, Codex, Grok Build, or any agent that reads skills). It makes illustrations, drawing timelapses, explainers, launch films and interactive web art entirely in code, in 32 styles. Examples include ballpoint, pencil & watercolour, risograph, pixel art, woodcut, sumi-e, embroidery and toy brick. Every style ships the finished still and, from the same source, a film of it being drawn in the order an artist in that medium works. Scores are composed in code too (21 music "vocabularies", plus an optional real-instrument sample pack). Renders are deterministic: the same source gives the same pixels and sound on any machine. The reel calls it a "code library". It is really a skill: a `SKILL.md` with large reference docs (styles, storytelling, motion grammar, music theory) plus a Node/TypeScript engine with still, render, gate and launch-video tools.

## How it works

- **A picture is a list of marks, each one a pure function.** Seeded randomness makes every render identical.
- **Drawing films** (`references/workflows/drawing-process.md`):
  - Frame 0 is the bare ground.
  - Marks follow the medium's order. Watercolour goes pencil, then light to dark washes, then detail and line. Woodcut prints the keyblock, then the colour blocks. Pixel art goes masses, then line, then shading clusters, then highlights.
  - "Marks are made, never faded": strokes grow along their path, and washes spread from where the brush touched.
  - The film runs at a hand's pace (fast long strokes, slow fiddly ones, rests of up to 0.5 s), and its last stretch equals the still pixel for pixel.
  - A gate fails films with dead air.
- **Tools:** `still`, `render`, `gate` and `emit` scripts, `launch.mjs` for product launch films in four aspect ratios, a `music.mjs check` for scores, and an `<ani-doodle>` web component for interactive illustrations.

## Ideas for us

- **Built: "The Making Of" drawing wall** (`prototypes/anidoodle/`, digital-doodles-wall and mural-wall).
  - Guests draw on a touch wall or their phone. On pen-up the wall redraws their drawing as a making-of film in one of three hands (Ink & wash, Risograph, Pixel grid), at their own recorded pace, and files it as the next numbered plate.
  - Every N drawings the whole wall wipes and replays itself in order, ending on "{n} hands. One wall."
  - The operator exports each guest's drawing as a 9:16 reel, the wall as PNG, and the full archive (stroke timing included) as JSON.
- **Reels content:** export guest making-of reels the same night. At the end of the event, cut the wall replay to the event's sound.
- **Use anidoodle itself in Claude Code** for:
  - bespoke drawn title cards and launch films for client pitches (its `launch.mjs` does 16:9, 1:1, 4:5 and 9:16 with captions);
  - drawing lessons as a brand activity;
  - an animated "the logo draws itself" moment for event openers.
- **Merch takeaway:** reprint any archived plate at print resolution, since the strokes are vector data, as a postcard or tote print.
- **Mural wall:** keep one medium per event ("one hand") so a full day of guest drawings reads as a single coherent mural.

## Notes

- **Verified on 2026-12-16** by cloning the repo at `4c782c8` (v0.10.2, last commit 2026-12-07) and reading the README, `SKILL.md`, the drawing-process workflow, the plugin manifest and NOTICE. The GitHub API was not reachable from this session, so the star count was not checked.
- **Correction to the reel:** it is not an importable "code library". It is an agent skill with an engine, driven by asking the agent ("a risograph lighthouse for our careers page, 1600×900").
- **Our prototype is original code** (no anidoodle code or assets copied). It applies the principle to live guest input:
  - Strokes are captured with timestamps, then smoothed and resampled.
  - The nib ribbon tapers in and out and thickens where the hand slowed.
  - Washes are flat fills, slightly off-register, revealed by a ragged disc that grows from the stroke's first point.
  - The pixel raster orders cells as masses, then line, then highlights.
  - Each film runs at the guest's own timing.
- **PhE brand compliance:** flat colour only, no violet grounds, one accent dot (the CTA). The night theme and client themes are supported.
- **Differences from the reel:**
  - The reel shows authored illustrations; ours replays guest doodles live.
  - The reel shows 32 styles; we ship three hands tuned for projection legibility at 5 m.
  - We added a collective payoff (the wall replay) and an archive and reel pipeline.
