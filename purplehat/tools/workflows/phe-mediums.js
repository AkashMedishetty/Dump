export const meta = {
  name: 'phe-new-direction-mediums',
  description: 'New PhE video direction: "We compose experiences" — each film a different crafted medium from the Idea Library; creative-director gate; manifesto film from the winners',
  phases: [
    { title: 'Mediums', detail: 'one motion designer per medium film' },
    { title: 'Select', detail: 'creative director compares all, fixes, passes only the best' },
    { title: 'Manifesto', detail: '45 s manifesto film cut from the winning mediums' },
  ],
}
const S = '/home/user/Dump/purplehat/studio'
const OUT = '/home/user/Dump/purplehat/videos-2027'
const DIRECTION = `NEW CREATIVE DIRECTION — "We compose experiences." (PurpleHat Events' real tagline.)
The client (CTO, PurpleHat Events, Hyderabad) rejected the previous videos as repetitive: the same flat dots-and-capsules minimalism every time, and earlier R3F 3D that looked tacky. He wants work that uses the breadth of techniques collected in this repo's Idea Library (/home/user/Dump/entries/*.md, index in /home/user/Dump/INDEX.md) — so each film is crafted in a DIFFERENT, tactile, hand-made-feeling medium, like a composer writing for a different instrument each time, and every film resolves to the same signature: the PhE mark + "We compose experiences."
Brand anchors (read /home/user/Dump/purplehat/brand/BRIEF.md and brand/guidelines/BASIC-GUIDELINES.md): PhE logo from master geometry only (studio/src/phe Logo/EndCard — the EndCard tagline is already "We compose experiences."; never retrace/distort the logo). Inks: Violet #2A0D6E, Electric Blue #2563EB (the spark, used sparingly), Night Ink #1A1033, Warm White/paper #F4F1EB. Grounds: paper / Warm White / white — NEVER a violet or purple background, no digital gradients, glows, bloom, lens flares, light leaks, chrome 3D. Texture is welcome when it comes from the medium itself (paper grain, ink bleed, riso misregistration, halftone, brush bristles, pen lines) — that is craft, not slop. DM Sans for type (headlines Medium tight, labels caps wide). Music and foley original, made in code (studio/scripts/phe_score.py or your own numpy synthesis), −14 LUFS, cut on the beat. No invented facts, clients or numbers; real events you may show: OPAI 2025 (no city), MBSE Summit 2025 (INCOSE India, PCCOE Pune), ANMPICON 2025 (AIG Hospital, Hyderabad), TG ASICON 2026; real photos in ${S}/public/purplehat/showreel/ (anmpicon-letters, mbse-crew, mbse-laminates, mbse-stage, opai-desk, opai-scan). Site purplehatevents.in (to confirm). 9:16 safe zones: no text in top 220 px / bottom 420 px, 90 px side margins.
Finish bar: a film a top motion studio would put on its reel — composition, rhythm, craft, restraint. Not a tech demo, not a template.`
const TECH = `Build in Remotion at ${S} (Remotion 4.0.502, node_modules installed). Read ${S}/src/phe/README.md for the PhE kit (render via src/phe/entry.ts root; register your composition in src/phe/PheRoot.tsx with a minimal append — re-read right before editing, others append too). Render with --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --concurrency=2. 2D canvas/WebGL2 shaders inside Remotion are fine (deterministic per frame); avoid 3D-looking renders. Study the Library entries named for your medium (read the entry; clone the repo from GitHub into /tmp/claude-0/s/199845414859/scratchpad/repos/ to study technique if useful — write your own code; never copy from unlicensed/non-permissive repos). Your code goes in ${S}/src/purplehat/mediums/<slug>/ only.`
const brief = m => `${DIRECTION}\n\n${TECH}\n\nYOUR MEDIUM: ${m.name} (slug ${m.slug}). Library entries to study: ${m.refs}.\nSTORY: ${m.story}\nDeliver to ${OUT}/${m.slug}/: film-9x16.mp4 (1080x1920, 30 fps, 12–20 s, with sound, ≤15 MB), film-9x16-silent.mp4, film-16x9.mp4 (1920x1080 recomposition, not a crop), cover.png, sheet.jpg (12 stills), NOTES.md (technique, references, what's original, caption for Instagram + 5 hashtags). Composition name PheMedium_${m.slug.replace(/-/g, '_')}.\nQuality loop: render stills at every beat and LOOK at them (Read tool); iterate ≥3 rounds until it is genuinely beautiful and unmistakably crafted in its medium, then the PhE resolve. Don't commit.`
const V = { type: 'object', properties: { verdicts: { type: 'array', items: { type: 'object', properties: { slug: { type: 'string' }, score: { type: 'number' }, pass: { type: 'boolean' }, rank: { type: 'integer' }, notes: { type: 'string' }, fixed: { type: 'array', items: { type: 'string' } } }, required: ['slug', 'score', 'pass', 'rank'] } } }, required: ['verdicts'] }

phase('Mediums')
const ITEMS = args.items
const built = await parallel(ITEMS.map(m => () => agent(brief(m), { label: `medium:${m.slug}`, phase: 'Mediums' }).then(r => ({ m, r }), e => ({ m, r: 'FAILED ' + e.message }))))
const ok = built.filter(Boolean)
log(`built ${ok.length}/${ITEMS.length}`)
if (!args.select) return ok.map(x => ({ slug: x.m.slug, report: String(x.r).slice(0, 2500) }))

phase('Select')
const halves = [ok.filter((_, i) => i % 2 === 0), ok.filter((_, i) => i % 2 === 1)]
const sel = (await parallel(halves.map((h, i) => () => agent(`${DIRECTION}\n\nYou are the creative director. Review these medium films side by side: ${h.map(x => `${OUT}/${x.m.slug}/`).join(', ')} (sources in ${S}/src/purplehat/mediums/<slug>/). For each: extract frames (ffmpeg -vf fps=2), LOOK at them and the sheet/cover with the Read tool, check loudness (ebur128). Judge: is it beautiful, genuinely crafted in its medium, distinct from the others, on-brand (anchors above), safe zones, ending on the PhE mark + "We compose experiences."? Score 1–10. FIX what you can in each film's source folder only and re-render (up to 2 rounds each). pass = true only if ≥ 8.5 and no rule broken — failing films are dropped, so be honest. Rank them.\nDesigner reports:\n${h.map(x => `--- ${x.m.slug}\n${String(x.r).slice(0, 1500)}`).join('\n')}`, { label: `select:${i + 1}`, phase: 'Select', schema: V })))).filter(Boolean)
const verdicts = sel.flatMap(s => s.verdicts)
const winners = verdicts.filter(v => v.pass).sort((a, b) => b.score - a.score).map(v => v.slug)
log(`passed: ${winners.join(', ') || 'none'}`)

phase('Manifesto')
let manifesto = null
if (winners.length >= 3) manifesto = await agent(`${DIRECTION}\n\n${TECH}\n\nBuild the 40–50 s MANIFESTO film "We compose experiences." from the passed medium films: ${winners.map(s => `${S}/src/purplehat/mediums/${s}/`).join(', ')} (rendered in ${OUT}/<slug>/). Concept: a composition in movements — a single score (original, made in code) with a stave/notation motif where the PhE dots are notes and the strokes are staff lines; each movement switches medium on a musical downbeat with a motivated match-cut (shape, motion or colour carries across), and the finale resolves every medium into the PhE mark and "We compose experiences." Reuse the medium components (import them; don't fork them). Composition PheManifesto16x9 and PheManifesto9x16 in ${S}/src/purplehat/mediums/manifesto/. Render to ${OUT}/manifesto/: manifesto-16x9.mp4, manifesto-9x16.mp4 (with sound), silent versions, poster.png, sheet.jpg. Review stills at every cut and iterate ≥3 rounds. Don't commit.`, { label: 'manifesto', phase: 'Manifesto' })
return { verdicts, winners, manifesto: manifesto ? String(manifesto).slice(0, 3000) : null }
