---
id: ai-video-reel-references
title: If Only (ifonly.ai) — AI-generated surreal video reels as references
kind: source
url: https://www.instagram.com/ifonly.ai/
demo: https://www.instagram.com/reel/DcwAQu0Mb3J/
author: If Only AI (ifonly.ai)
license: all rights reserved (creator's videos)
license_notes: Reference only. Their clips are their work; brand-partner pieces (e.g. Artlist, Xiaomi) carry the partner's rights too. Anything we generate in a similar style must use our own prompts and tools, and each model's own output terms apply.
pin:
category: [ai-video-generation]
tags: [ai-video, surreal, festival, burning-man, moodboard, reference, text-to-video, image-to-video]
stack: []
runs_in: [cloud, gpu]
fit: [reels-content, client-pitches, synesthetic-room, event-stages]
aliases: [If Only AI, ifonlyai, AI Burning Man video, surreal AI reels]
hook: A creator account making surreal, festival-scale AI video (Burning Man 2026, flying mansions, sushi houses) — a mood and pacing reference for pitching dream-like event visuals.
source: ifonly.ai (Instagram)
source_ref: https://www.instagram.com/reel/DcwAQu0Mb3J/
image:
thumb:
added: 2026-12-16
status: inbox
related: [wan-video, ltx-video, hunyuan-video, comfyui, framepack]
---

## What it is

If Only AI posts AI-generated videos of surreal concepts. A creator profile describes flying mansions, sushi houses and immersive paintings, and lists brand partners such as Artlist, Devred 1902, Xiaomi and Agoria. The saved reel is "Burning Man 2026": an imagined festival with giant art pieces, glowing structures and crowds, made entirely with generative video. The caption gives no method or tools.

## How it works

The caption doesn't say, but this kind of reel is usually made like this (rebuildable with tools already in the library):

1. **Look frames first:** generate 10–20 stills with a consistent style key (lens, time of day, palette, "dust at golden hour", "LED art car at night") in an image model; pick the strongest.
2. **Image-to-video per shot:** animate each still 4–8 s with an image-to-video model (open: wan-video, ltx-video, hunyuan-video via comfyui; hosted: Kling, Veo, Runway, Seedance). Slow push-ins and drone-like orbits hide model weaknesses better than fast action.
3. **Edit like a festival aftermovie:** cut on the beat, 1–2 s per shot, mix wide establishing shots with close details (fabric, fire, faces kept small or out of focus).
4. **Upscale and grade:** 2× upscale, a shared colour grade and film grain to unify clips from different models.

## Ideas for us

- **client-pitches:** for a festival or brand-activation pitch, make a 20–30 s "if only" film of the *proposed* event (their stage, our installations, their colours) before anything is built. It sells the vision; label it as concept.
- **synesthetic-room / event-stages:** dream-like AI loops as LED-wall or projection content where realism doesn't matter (slow, surreal, abstract).
- **reels-content:** a monthly "If PurpleHat did X" concept reel (an event on the moon, an underwater gala) keeps the feed going between real shows.

## Notes

Searched 2026-12-16. The account's site (linktr.ee) and Instagram profile were not readable here; the description and brand-partner list come from a third-party creator profile (Motion app) found by search. No source linked the account to the real Burning Man; treat the reel as fan-made concept art. Status `inbox`. Our workflow steps above are a general recipe, not their confirmed method.
