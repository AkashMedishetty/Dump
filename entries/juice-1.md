---
id: juice-1
title: Juice-1 — MagicPath's "design taste" model
kind: model
url: https://tryjuice.ai
demo:
author: MagicPath (Pietro Schirano, @skirano)
license: proprietary (hosted API, paid credits)
license_notes: No weights released as of 2026-12-06. The "runs locally" claim is about the model's size (27B), not a download you can get. You use it through MagicPath's app, API or MCP, under their terms, paying per credit.
pin:
category: [agent-skills]
tags: [mcp, ai-design, landing-page, html, design-taste, ui-design, anti-slop, typography, claude-code-plugin]
stack: [HTTP API, MCP]
runs_in: [cloud, mcp, claude-code]
fit: [client-pitches, social-ops]
aliases: [Juice, Juice 1, Juice One, MagicPath Juice, design taste model, Slop Off benchmark]
hook: A small model trained to make design decisions. Given a brief, it returns a finished HTML page with its own generated imagery, and coding agents can call it over MCP.
source: Instagram reel by @rozgaarrhythms, 2026-12-06
source_ref: IMG_1380 (caption screenshot)
image: assets/IMG_1380.jpg
thumb:
added: 2026-12-06
status: inbox
related: [anthropic-skills, claudedesignskills]
---

## What it is

Juice-1 is a 27B-parameter model from MagicPath, launched 2026-12-04 by Pietro Schirano (ex-Anthropic designer, MagicPath CEO). It was trained to "reason and work like a designer". You give it a design brief and it returns a complete HTML page with layout, type, colour and generated photos. You can use it in three ways:
- a research-preview app,
- an API,
- an MCP server or plugin that coding agents (Claude Code, ChatGPT, Codex) call as their "design brain".

## How it works

- **Positioning:** a design specialist that sits beside a general coding model. The coding agent hands it the visual decisions (type pairing, spacing, hierarchy, imagery) and builds around what comes back. This avoids the generic "AI slop" look of frontier models.
- **Access (per the Juice platform docs, not opened by us):**
  - MCP server at `https://api.tryjuice.ai/mcp` with OAuth 2.1.
  - Local Claude Code: `claude mcp add …`, start a new session, then `/mcp` to approve.
  - claude.ai or desktop: add the URL as a custom connector.
  - Plugin route: `claude plugin marketplace add MagicPathAI/magicpath-agent-plugin` then `claude plugin install magicpath@magicpath`.
  - The same credits work across the app, API and MCP.
- **Benchmark ("Slop Off"):** MagicPath's own benchmark, with prompts and an LLM judge both built by MagicPath. They report:
  - 82% agreement between the judge and expert designers,
  - 92% of Juice pages judged slop-free, against 67% for the next-best model.
- **The rebuildable idea, without the model:** split "taste" from "code". Give a design-critic step its own prompt and rubric (no default fonts, no purple gradients, no generic hero, real hierarchy), and have it judge or rewrite before the coder ships. That is the same pattern as Anthropic's `frontend-design` skill.

## Ideas for us

- **Client pitches:** brief → microsite or landing page for an installation proposal in minutes. Generate 3 variants and pick one, then hand it to Claude Code for real content and the interactive bits.
- **Social ops:** event and campaign landing pages, link-in-bio pages and promo one-pagers for CTX clients without a designer pass on every one.
- **Installation companion pages:** the "your takeaway is here" web page a QR code points to after an experience (memory-mosaic, digital-doodles-wall). Juice drafts the look and we wire in the data.
- **Benchmark our own skills:** run the same brief through Juice and through Claude with `frontend-design`. Keep whichever wins as the house default and steal its choices into our design tokens.

## Notes

- **Status inbox, not verified:** this container's network blocked magicpath.ai, tryjuice.ai and the review sites, and the `MagicPathAI/*` repos are outside this session's GitHub scope. Facts here come from launch coverage and search snippets of the official docs and Schirano's X thread, 2026-12-06. Open the docs and plugin repo before relying on the install commands.
- **Correction to the reel:** it says Juice "runs locally". No weights are published. It is API/MCP only today, and "fits on your computer" is a statement about its size.
- **Claims are self-reported:** the 92% vs 67% figures and "beats Opus / Gemini 4" come from MagicPath's own benchmark and judge. In one independent hands-on (Sulat), each page took 2–3 minutes, cost $0.64–2.21 per design, and results varied a lot between runs.
- **Don't confuse with** `MagicPathAI/agent-skills`, a separate plugin for MagicPath's canvas or component product. Also unrelated: Magic Patterns (magicpatterns.com).
- **Sources:** X thread x.com/skirano/status/2128907172826288167; Juice platform docs tryjuice.ai/platform/docs/agents; news.sulat.com/2026/12/05/juice-design-model; mindstudio.ai/blog/juice-one-ai-design-model-review.
