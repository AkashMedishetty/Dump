# PurpleHat work: status at the restore point (17 Dec 2026)

All work was stopped on Akash's request and everything was committed to `claude/clever-ritchie-pi6hzz`. Nothing is running.

## Done and approved
| What | Where |
|---|---|
| Tagline "We compose experiences." everywhere (guidelines, stationery, social, content, end cards) | `brand/`, `content-2027/`, `studio/src/phe/EndCard.tsx` |
| Brand guidelines (65 pages), reel-cover templates, stationery check | `brand/guidelines/` |
| Non-reel social content, 21 Dec – 28 Feb (126 items, 200 PNG, 11 PDF) | `content-2027/` |
| Hero film, logo sting, W10 Ramzan, W12 Holi (Remotion, art-director passed) | `reels-2027/remotion/` |
| "A delegate just typed hi" hook sample | `videos-2027/hooks/delegate-hi/` |
| Overlay templates (mission card, numbered callouts, speed ramp) | `studio/src/purplehat/overlays/`, `videos-2027/overlays/` |
| Experiences link (4 saved-reel builds) | claude.ai artifact "PhE experiences" |

## Built but not yet reviewed
- Older-style reels with the new end card: W1, W2, W3 (ends on "Happy Sankranti, Hyderabad."), W13, 30 s showreel. They are in `reels-2027/remotion/`.
- Technique films: score, isometric, one take, paper cut, plotter, crowd. They are in `videos-2027/<slug>/`.
- Weeks in the new techniques: W1 (riso) and W2 (isometric). W2's "FIG. 01 / 07" label doesn't advance. W3 to W7 have renders too. These are in `videos-2027/weeks/`.
- Saved-reel builds: Bang Motion "Cue", Other Worlds, touch-cube "Open", Anidoodle. They are in `../prototypes/`.

## Stopped mid-way
- Weeks 8 and 9, and the reviews for weeks 1–9 (`tools/workflows/phe-weeks.js`).
- Hook-led reels, three in progress: run-of-show-vs-reality, walkie-decoder, speaker-overtime (`tools/workflows/phe-hooks.js`).
- Business cards. Gobo, Core, Stage Crop and The Switch have sources, plates and mockups, but no final polish review yet (`brand/cards-lux/`, `tools/workflows/phe-luxury-business-cards.js`).
- Technique films not built: riso, collage, ink wash, brushstroke, origami (`tools/workflows/phe-mediums.js`).
- Saved-reel production builds: 12 top-priority builds, the projection & landscapes suite and about 65 others (`tools/workflows/saved-reels-production.js`, `../prototypes/BUILD-BRIEF.md`, `../inbox/ig-ideas.json`, which is private and not committed).

## Open questions for Akash
- Confirm purplehatevents.in, the Satoshi font files and real contact details.
- Which city was OPAI 2025 held in?
- The W1 riso reel has a full-blue GO frame and a riso-textured logo. Keep both?
- W3 Sankranti: keep the greeting, or use the tagline?
- Is it fine to use the word "WhatsApp" descriptively in paid posts?

## Resuming
- Re-run any workflow in `tools/workflows/` with the Workflow tool, passing the same `args` as before.
- Render commands are in `studio/src/phe/README.md`. Always pass `--browser-executable` pointing to the local headless shell.
