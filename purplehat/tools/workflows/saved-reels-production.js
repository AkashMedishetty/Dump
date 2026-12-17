export const meta = {
  name: 'saved-reels-production',
  description: 'Production builds of the saved-reel ideas on the kit (venue-ready, showcase films), with an art-director gate',
  phases: [
    { title: 'Build', detail: 'one agent per batch' },
    { title: 'Gate', detail: 'art director reviews each batch and fixes or flags' },
  ],
}
const BRIEF = args.brief
const R = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, built: { type: 'boolean' }, kind: { type: 'string' }, showcase: { type: 'string' }, poster: { type: 'string' }, self_score: { type: 'number' }, notes: { type: 'string' } }, required: ['id', 'built'] } } }, required: ['items'] }
const G = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, score: { type: 'number' }, pass: { type: 'boolean' }, fixed: { type: 'array', items: { type: 'string' } }, remaining: { type: 'array', items: { type: 'string' } } }, required: ['id', 'score', 'pass'] } } }, required: ['items'] }
const res = await pipeline(args.batches,
  ids => agent(`${BRIEF}\n\nYOUR IDEAS: ${ids.join(', ')}`, { label: `build:${ids[0]}`, phase: 'Build', schema: R }),
  (r, ids) => agent(`You are an exacting art director and creative-tech lead for PurpleHat Events (client rejects tacky, demo-grade or off-brand work). Review these builds against /home/user/Dump/prototypes/PRODUCTION-STANDARD.md: ${ids.map(i => 'prototypes/' + i + '/').join(', ')}. For each: run node prototypes/_tools/check.mjs <id> 5000 demo=1; extract 6 frames across showcase.mp4 and LOOK at them and poster.jpg (Read tool); open the code briefly for operator-panel/fallback/theme completeness. Score 1–10. Then FIX what you can directly (art direction, timing, legibility, brand rules, missing panel params, README venue section), re-capture with node prototypes/_tools/capture.mjs <id>, re-check, up to 2 rounds. pass = true only if ≥ 8/10 and no standard rule broken. Keep entries/<id>.md thumb/demo links valid. Don't commit.\nBuilder report: ${JSON.stringify(r).slice(0, 4000)}`, { label: `gate:${ids[0]}`, phase: 'Gate', schema: G }).then(g => ({ build: r, gate: g })))
return res.filter(Boolean)