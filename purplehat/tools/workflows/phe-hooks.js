export const meta = {
  name: 'phe-hook-reels',
  description: 'Hook-led agency-style PhE reels: write concepts with one-line idea + first-second hook, gate them ("would you send it to a friend?"), build only the passers in Remotion, art-director review',
  phases: [
    { title: 'Concepts', detail: 'two creatives write concepts independently' },
    { title: 'Gate', detail: 'skeptic panel: would someone send this to a friend?' },
    { title: 'Build', detail: 'one motion designer per passing concept' },
    { title: 'Review', detail: 'art director fixes and passes/fails' },
  ],
}
const S = '/home/user/Dump/purplehat/studio'
const OUT = '/home/user/Dump/purplehat/videos-2027/hooks'
const STANDARD = `PurpleHat Events (Hyderabad): event management, conferences & PCO, MICE, corporate events, experiential installations, branding & design, websites & apps, and WhatsApp event setups (badges, maps, sessions, polls, certificates delivered in chat). Tagline "We compose experiences." The client (CTO) finds the reels so far plain: no idea, no hook, nothing like agency creative. NEW STANDARD for every reel: ONE idea with a setup and a payoff (not a message plus a logo); the first second stops the scroll (a question or claim on screen, a sudden move, a surprise — never a slow dot drop); kinetic type and motion graphics cut on the beat, with sound design, speed ramps, match cuts and camera moves. PhE kit still holds: warm white ground, violet #2A0D6E and blue #2563EB, flat colour, the supplied logo from master geometry, end card "We compose experiences." No invented clients/numbers; use made-up events like "Demo Conference 2027" for demos. Real events allowed by name only: OPAI 2025, MBSE Summit 2025 (INCOSE India, PCCOE Pune), ANMPICON 2025 (AIG Hospital, Hyderabad), TG ASICON 2026. Reels must be fully code-made in Remotion (no filmed footage needed). Avoid other brands' logos/trade dress.`
const C = { type: 'object', properties: { concepts: { type: 'array', items: { type: 'object', properties: {
  slug: { type: 'string' }, title: { type: 'string' }, concept: { type: 'string', description: 'ONE line' }, hook: { type: 'string', description: 'ONE line: exactly what is on screen/heard in the first second' },
  payoff: { type: 'string' }, beats: { type: 'string', description: 'beat sheet with timings, 12-20 s' }, service: { type: 'string' }, send_to_friend: { type: 'string', description: 'honest answer: would someone send this to a friend, and why' } },
  required: ['slug', 'title', 'concept', 'hook', 'payoff', 'beats', 'send_to_friend'] } } }, required: ['concepts'] }
const G = { type: 'object', properties: { votes: { type: 'array', items: { type: 'object', properties: { slug: { type: 'string' }, send: { type: 'boolean' }, score: { type: 'number' }, why: { type: 'string' } }, required: ['slug', 'send', 'score'] } } }, required: ['votes'] }
const V = { type: 'object', properties: { slug: { type: 'string' }, score: { type: 'number' }, pass: { type: 'boolean' }, issues: { type: 'array', items: { type: 'string' } } }, required: ['slug', 'score', 'pass'] }

phase('Concepts')
const angles = ['Behind-the-scenes truths of running events (the stuff only crews know) — relatable, funny, specific', 'Product-style demos of what PhE actually delivers (WhatsApp setups, registration, badges, stage, installations, websites) framed as surprising before/after reveals or challenges']
const sets = (await parallel(angles.map((a, i) => () => agent(`${STANDARD}\n\nYou are a senior creative at a top social-first agency. Angle: ${a}. Write 8 reel concepts. For each: concept in ONE line, first-second hook in ONE line, payoff, beat sheet (12–20 s), which service it sells, and an honest "would someone send this to a friend?" answer. Kill your darlings: only ideas you'd stake your name on. Not "We compose experiences" as the idea itself. Distinct from each other and from "A delegate just typed hi" (already being made).`, { label: `concepts:${i + 1}`, phase: 'Concepts', schema: C })))).filter(Boolean)
const all = sets.flatMap(s => s.concepts)
log(`${all.length} concepts`)

phase('Gate')
const lenses = ['a 24-year-old event-industry Instagram user scrolling fast', 'a corporate HR / conference organiser who books event agencies', 'a ruthless agency ECD who has seen every trend']
const votes = (await parallel(lenses.map((l, i) => () => agent(`${STANDARD}\n\nJudge as ${l}. For each concept below: would you stop on the first second AND send it to a friend/colleague? Be harsh: default to send=false unless the hook and payoff are genuinely good. Score 1–10.\n${JSON.stringify(all.map(c => ({ slug: c.slug, title: c.title, concept: c.concept, hook: c.hook, payoff: c.payoff })))}`, { label: `gate:${i + 1}`, phase: 'Gate', schema: G, effort: 'medium' })))).filter(Boolean)
const tally = {}
for (const v of votes.flatMap(x => x.votes)) { const t = tally[v.slug] || (tally[v.slug] = { yes: 0, score: 0 }); if (v.send) t.yes++; t.score += v.score }
const passed = all.filter(c => tally[c.slug] && tally[c.slug].yes >= 2).sort((a, b) => tally[b.slug].score - tally[a.slug].score).slice(0, args.max || 5)
log(`passed gate: ${passed.map(c => c.slug).join(', ') || 'none'} (of ${all.length})`)

const res = await pipeline(passed,
  c => agent(`${STANDARD}\n\nBuild this reel in Remotion at ${S} (Remotion 4.0.502; PhE kit in src/phe — read src/phe/README.md; code only in src/purplehat/hooks/${c.slug}/; register composition PheHook-${c.slug} (hyphens only) by a minimal append in src/phe/PheRoot.tsx, re-reading it right before editing; render via src/phe/entry.ts with --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --concurrency=2). Reference for the bar: ${S}/src/purplehat/hooks/delegate-hi/ (if it exists) — match or beat it.\nCONCEPT: ${JSON.stringify(c)}\nOriginal sound made in code (beat, whooshes, pops, impacts, risers), −14 LUFS. Safe zones: no key text in top 220 / bottom 420 / sides 90 px. Deliver to ${OUT}/${c.slug}/: reel.mp4 (1080x1920, 30 fps, ≤15 MB), reel-silent.mp4, cover.png (the hook frame), sheet.jpg (12 stills), NOTES.md (concept, hook, caption + 5 hashtags). LOOK at stills at every beat and around every cut; iterate ≥3 rounds. Don't commit.`, { label: `build:${c.slug}`, phase: 'Build' }),
  (r, c) => agent(`${STANDARD}\n\nYou are the ECD. Review ${OUT}/${c.slug}/ (frames via ffmpeg -vf fps=4 around the first 2 s, fps=2 elsewhere; LOOK at them; ebur128 loudness) and source ${S}/src/purplehat/hooks/${c.slug}/. Does the first second stop the scroll? Is there a real setup and payoff? Is it cut on the beat with real motion craft? On-brand? FIX in that folder only, re-render, re-check (≤2 rounds). pass = true only if ≥ 8.5 — failing reels are dropped. Don't commit.\nBuilder: ${String(r).slice(0, 2000)}`, { label: `review:${c.slug}`, phase: 'Review', schema: V }))
return { concepts: all.map(c => ({ ...c, votes: tally[c.slug] })), built: res.filter(Boolean) }
