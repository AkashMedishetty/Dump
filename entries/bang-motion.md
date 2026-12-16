---
id: bang-motion
title: Bang Motion — agent skill for motion graphics that aren't slides
kind: skill
url: https://github.com/bangtutorial/bang-motion
demo: prototypes/bang-motion/index.html
author: Bang Tutorial
license: MIT
license_notes: Deliverables load GSAP and fonts from a CDN at play time (GSAP has its own license terms). The gallery images in docs/ include images generated with GPT Image. They are examples, so don't reuse them.
pin: c1aa65e921c970d858705fcb4a53a8294d1a4131
category: [agent-skills, motion-video]
tags: [claude-code-skill, claude-code-plugin, gsap, threejs, kinetic-type, show-opener, deterministic-rendering, motion-graphics, explainer, anti-slide, show-control, reveal]
stack: [HTML, CSS, JavaScript, GSAP, Three.js, Node.js]
runs_in: [claude-code, browser, node]
fit: [event-stages, client-pitches, reels-content, social-ops, living-swarm, collective-heartbeat]
aliases: [bang-motion skill, Bang Tutorial motion skill, anti-PPT motion graphics, Cue opener]
hook: An agent skill that makes Claude Code, Codex, Gemini CLI or Cursor build openers and explainers as one continuous camera world instead of fading slides. We turned its rules into a live, operator-cued PhE stage opener with a linter and exporter.
source: gittrend.io (Instagram reel; the caption doesn't name the repo)
source_ref: https://www.instagram.com/reel/DfKJNWvjPgg/
image:
thumb: assets/thumbs/bang-motion.jpg
added: 2026-12-16
status: verified
related: [agentic-motion-graphics, code-rendered-motion-video, hyperframes, hyperframes-community-skills, remotion-agent-skills, event-opening-motion-intro]
---

## What it is

An open **Agent Skills** package (`SKILL.md` plus `references/`, `assets/` starters and `scripts/`). It also ships as a Claude Code plugin (`/plugin marketplace add bangtutorial/bang-motion`). It tells a coding agent how to build motion graphics in the browser: openers, promos, SaaS demos, kinetic type, bumpers and six explainer styles. Each one is delivered as a single `index.html` that autoplays and loops like video, with `?debug=1` for a scrub bar and a frame-by-frame MP4 export. Version 1.19.0 (2026-09-15). The SKILL.md and references are written in Indonesian, and the README is in English.

## How it works

- **Style brief before code.** The agent proposes three concepts from a menu of 19 opener concepts and 10 style directions. It gives one recommendation, a "structure fingerprint" that must differ from the previous video, and a palette in which every colour names its source (the brand, not the starter).
- **Mechanical anti-slide checks** that the agent runs on its own code:
  - three or more `<section>`s toggled by opacity means a slide deck;
  - there must be a persistent subject or a single world;
  - at most two text levels per scene;
  - Ken Burns is not allowed as the only motion;
  - transitions can't all be fades;
  - no "miniature" worlds (zoom < 1.08);
  - no template skeletons (hook → feature → feature → logo → CTA).
- **Architecture** (`references/architecture.md`):
  - a fixed 1920×1080 stage, scaled to fit;
  - a `#world` camera rig that wraps both WebGL and type;
  - one master GSAP timeline in absolute seconds;
  - WebGL that reads tweened state and keeps no clock of its own;
  - streaming motion as a tweened distance, never `pos += v*dt`, so scrubbing and export are reproducible;
  - colour changes only with a visible trigger;
  - a background that never sits still.
- **Tools:** `snap.mjs` captures key seconds so the agent can review them. `export-frames.mjs` renders with puppeteer and ffmpeg to MP4. `vo-pauses.html` finds voice-over pauses in the browser so the timeline can re-time itself. There is also an After Effects bridge through the Higgsfield MCP for cartoon explainers.

## Ideas for us

- **Built: "Cue", a show-control stage opener** (`prototypes/bang-motion/`). It is on our kit, so it has output presets, LED pixel maps, corner pin, themes and an operator panel.
  - **Holding loop:** an orbiting accent dot on a hairline ring, with ghost title type and a living dot grid.
  - **GO:** fired by a clicker, Space, a tap or a phone. One camera move follows the dot. The dot draws the PhE pill around "People" and the circle around "+ places", drops onto a floor line that slams the night back in, and underlines "= experiences".
  - **Payoff:** the dot sweeps the mark in and lands as its third dot.
  - The hold time is set, or lasts until the next GO, before the piece folds back to holding. Stage and loop (booth) modes, blackout, and live sound cues.
- **Production pipeline:**
  - `briefs/<client>.json` (a client theme: colours, logo SVG, copy) makes a new event opener without code.
  - `tools/lint-sequence.mjs` checks the sequence data against Bang Motion's structural rules and the PhE brand rules, with exit code 1 on failure.
  - `tools/export.mjs` renders frame-exact masters per brief and format: 16:9 stage, 4K, 9:16 reel, wide LED maps, and stills.
  - `skill/phe-opener/SKILL.md` lets Claude Code go from brief to masters with the same rules.
- **Event stages:** keynote walk-ins, launch reveals and award stings, run live rather than as a dead MP4. The mark can hold as long as the show needs.
- **Client pitches:** the same piece with the client's JSON brief becomes a personalised teaser in minutes. For a one-off web film, install the upstream skill as well.
- **Reels:** `export.mjs --output portrait` per brief. Lay the music in the edit, because exports are silent.

## Notes

- Verified 2026-12-16: we read the README, SKILL.md (structural rules section), the CHANGELOG, the plugin manifest and the file tree at the pinned commit (HEAD of `main`, v1.19.0). The license is MIT (LICENSE file, © 2026 Bang Tutorial). Star count and push date were not checked, because the GitHub API was not reachable from this session.
- **What we built and how it differs from the reel.** The reel only shows the skill's outputs: GSAP pages with grainy gradients, glows and light leaks. Cue uses **no code from the repo**. We wrote our own deterministic engine on the PurpleHat kit and our own linter, exporter and skill. We kept the method (one world, a moving camera, a persistent subject, ≤ 2 text levels, triggered colour changes, no fades) and dropped the look: the PhE rules forbid gradients and glows, so Cue is flat black and Warm White with violet strokes and one blue dot. Unlike Bang Motion's autoplay-and-loop films, Cue is cue-driven for live shows and works offline with no CDN.
- An earlier rough first pass (a three.js swarm opener with a light leak) was replaced: its glow and gradient look broke the PhE brand rules.
- Upstream is fast-moving (19 minor versions in about a month). Re-pin before copying any of its rules into new docs.
