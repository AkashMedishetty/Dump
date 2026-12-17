export const meta = {
  name: 'phe-luxury-business-cards',
  description: 'Research modern luxury print techniques, ideate killer PhE business card concepts, design 4 finalists with print plates and photoreal mockups, then critique and polish',
  phases: [
    { title: 'Research', detail: '3 researchers: print techniques, award-winning references, event-industry mechanisms' },
    { title: 'Concepts', detail: 'creative director: 10+ concepts, scored, 4 finalists specced' },
    { title: 'Design', detail: 'one designer per finalist: code-built print files + photoreal mockups' },
    { title: 'Polish', detail: 'critics review renders, fix weaknesses, rank' },
  ],
}

const ROOT = '/home/user/Dump/purplehat/brand/cards-lux'
const BRAND = `CLIENT: PurpleHat Events (Hyderabad) — event management, conferences & PCO, MICE, corporate events, experiential installations, branding & design, websites & apps. Tagline "Events for a more connected tomorrow." Card holder: Akash Medishetty, Chief Technology Officer (never "Founder"). Contact details are PLACEHOLDERS (see PERSON in /home/user/Dump/purplehat/brand/guidelines/src/print.mjs). Taste: ultra-premium, Apple/Google/Pentagram level; he REJECTED earlier drafts (Ripple concentric pills, Monolith violet deboss, Window capsule die-cut — see /home/user/Dump/purplehat/brand/guidelines/cards/*mockup.png) as "not nice". Rejects generic, childish, tacky, "AI slop".
BRAND: the PhE monogram — round-capped monoline strokes + THREE DOTS on the baseline (under P, under h terminal, end of E). Concept: People + Places = Experiences; a circle (person) inside a capsule/pill (place) = a toggle switched ON. The three dots are the brand's animation/hero device. Colours: Violet #2A0D6E (strokes), Electric Blue #2563EB (dots/accent), Warm White #F4F1EB, Night Ink #1A1033. Violet or black full-bleed is fine on cards. Type: Satoshi intended, DM Sans 500 stand-in (/home/user/Dump/purplehat/brand/fonts/DMSans.ttf). LOGO: never retrace — use master geometry: /home/user/Dump/purplehat/brand/logo-geom.js, svg/phe-mark-*.svg, and helpers in /home/user/Dump/purplehat/brand/guidelines/src/lib.mjs (markInner, C, T, W/H, DOTS) — import read-only. Briefs: /home/user/Dump/purplehat/brand/BRIEF.md, /home/user/Dump/purplehat/CONVERSATION-BRIEF.md.`

const RESEARCH = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    items: { type: 'array', items: { type: 'object', properties: {
      name: { type: 'string' }, what: { type: 'string' }, why_premium: { type: 'string' },
      phe_application: { type: 'string' }, feasibility_india: { type: 'string' },
      approx_cost: { type: 'string' }, sources: { type: 'array', items: { type: 'string' } } },
      required: ['name', 'what', 'phe_application'] } },
  },
  required: ['summary', 'items'],
}

const LENSES = [
  { key: 'techniques', p: `Research MODERN and LUXURY business-card print & production techniques (2024–2026 state of the art). Cover at least: foil types (hot foil, cold foil, holographic/iridescent/pattern-holo, clear/gloss foil, multi-level foil-emboss/sculpted), letterpress (deep impression on cotton), blind deboss/emboss incl. multi-level and sculpted dies, triplex/quadruplex/duplex boards with coloured cores, painted/foil/gilded edges, raised spot UV & digital embellishment (Scodix, MGI JETvarnish 3D, HP Indigo with ElectroInk silver/fluorescent/invisible UV inks), white ink on dark/clear stocks, laser cutting/etching (paper, acrylic, wood, metal), photo-etched/anodised/brushed/black metal cards (stainless, titanium, brass), frosted & coloured acrylic, glass-like PETG, transparent vellum overlays, lenticular, thermochromic & photochromic inks, glow/UV-reactive inks, micro-perforation, NFC/QR embedded (NFC inlay in paper or metal), seed paper, cotton/Gmund/Colorplan/GF Smith stocks. For each: what it achieves visually/tactilely, how it could express the PhE (strokes, three dots, capsule toggle), feasibility in India (Hyderabad/Mumbai/Delhi vendors if you can find them, e.g. premium printers offering foil, letterpress, metal cards), rough cost per 100–250 cards, minimum line weights / registration tolerances. Use WebSearch (load it with ToolSearch "select:WebSearch") — cite sources. Some sites are blocked by this network; rely on search results if fetch fails.` },
  { key: 'references', p: `Research AWARD-WINNING and iconic business cards and identity stationery (D&AD, Pentawards, Red Dot, Type Directors Club, Brand New / Underconsideration, Behance featured, It's Nice That, studios like Pentagram, Collins, Koto, Base, DIA, Order, Mucho, Studio Dumbar, Lundgren+Lindqvist, Build). Identify 15+ standout examples: what the idea was, the technique, why it is memorable (interaction, material, reveal, crop, typography), and extract the PRINCIPLES that separate "killer" from "nice". Then propose how each principle maps onto the PhE identity (supergraphic crops of the monogram, the three dots as foil/die-cut/embossed objects, the capsule toggle as a physical mechanism, Electric Blue core reveals). Use WebSearch (load with ToolSearch "select:WebSearch"); cite sources.` },
  { key: 'mechanisms', p: `Research INTERACTIVE and event-industry-specific card ideas — a card for an events company should feel like an event object or create a moment. Explore: physical mechanisms (pull-tab slider that switches the capsule toggle ON, rotating disc/volvelle, pop-up, fold-out, tear-off ticket stub, sliding sleeve revealing the name, magnetic two-part card, layered die-cut parallax), event artefacts (access pass/backstage laminate, wristband, ticket with perforated stub, lanyard-ready slot, VIP credential with hologram), tech (NFC tap → portfolio/vCard, AR trigger, QR as pattern, UV-hidden message, glow-in-dark "lights down" side), sensory (sound? scent? texture), sustainability options. For each: the experience in 1–2 lines, how it expresses "People + Places = Experiences" / the toggle / the three dots, production method and feasibility/cost in India, risk of feeling gimmicky (and how to keep it luxurious). Use WebSearch (load with ToolSearch "select:WebSearch"); cite sources.` },
]

const CONCEPTS = {
  type: 'object',
  properties: {
    concepts: { type: 'array', items: { type: 'object', properties: {
      slug: { type: 'string' }, name: { type: 'string' }, idea: { type: 'string' }, score: { type: 'number' } },
      required: ['slug', 'name', 'idea', 'score'] } },
    finalists: { type: 'array', items: { type: 'object', properties: {
      slug: { type: 'string', description: 'kebab-case folder name' }, name: { type: 'string' },
      big_idea: { type: 'string' }, why_killer: { type: 'string' },
      front: { type: 'string' }, back: { type: 'string' },
      size_mm: { type: 'string' }, stock_material: { type: 'string' },
      finishes: { type: 'array', items: { type: 'string' } }, plates: { type: 'array', items: { type: 'string' } },
      interaction: { type: 'string' }, mockup_direction: { type: 'string' },
      vendor_notes: { type: 'string' }, cost_tier: { type: 'string' } },
      required: ['slug', 'name', 'big_idea', 'front', 'back', 'stock_material', 'finishes', 'plates', 'mockup_direction'] } },
  },
  required: ['concepts', 'finalists'],
}

const DESIGN = {
  type: 'object',
  properties: {
    slug: { type: 'string' }, name: { type: 'string' },
    hero_mockup: { type: 'string', description: 'absolute path of the best mockup PNG' },
    mockups: { type: 'array', items: { type: 'string' } },
    print_pdfs: { type: 'array', items: { type: 'string' } },
    spec: { type: 'string', description: 'absolute path of SPEC.md' },
    build_cmd: { type: 'string' },
    self_assessment: { type: 'string' }, open_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['slug', 'hero_mockup', 'mockups', 'print_pdfs', 'spec', 'build_cmd'],
}

const REVIEW = {
  type: 'object',
  properties: {
    cards: { type: 'array', items: { type: 'object', properties: {
      slug: { type: 'string' }, score_before: { type: 'number' }, score_after: { type: 'number' },
      fixes_made: { type: 'array', items: { type: 'string' } }, verdict: { type: 'string' },
      hero_mockup: { type: 'string' } }, required: ['slug', 'score_after', 'verdict'] } },
  },
  required: ['cards'],
}

phase('Research')
const research = (await parallel(LENSES.map(l => () =>
  agent(`${BRAND}\n\nTASK (research, no files to write): ${l.p}\nReturn 12–25 high-quality items, most promising first.`,
    { label: `research:${l.key}`, phase: 'Research', schema: RESEARCH })
    .then(r => ({ lens: l.key, ...r }))))).filter(Boolean)
log(`research: ${research.map(r => `${r.lens} ${r.items.length}`).join(', ')}`)

phase('Concepts')
const cd = await agent(`${BRAND}

You are the CREATIVE DIRECTOR. Below is research from three researchers (JSON). 
1. Write ${ROOT}/research/RESEARCH.md: a well-organised, sourced digest of the research (techniques with costs/feasibility, reference principles, mechanisms) — this is a deliverable the client will read.
2. Generate at least 12 distinct, genuinely original business-card concepts for PhE. Each must be built on ONE big idea rooted in the identity (the three dots, the capsule toggle, People + Places = Experiences, huge cropped monogram, the event-as-moment), executed through one or two modern print techniques — not a pile of finishes. Avoid anything resembling the rejected Ripple/Monolith/Window drafts. Score each 1–10 on: memorability/"keep it forever" factor, brand fit, luxury restraint, craft feasibility in India, cost sanity. Write ${ROOT}/CONCEPTS.md with all concepts and scores.
3. Pick 4 FINALISTS that are maximally different from each other (e.g. one material-led like metal/acrylic, one paper-craft luxury led like letterpress cotton + foil + painted edge, one interactive mechanism like a toggle slider, one bold graphic supergraphic/holographic). Spec each precisely for a designer: front/back layout in mm with the PhE prominent, materials, finishes, separation plates required, interaction, and the photoreal mockup direction (lighting, surface, angles, props). Keep text sizes printable (name ≥ 9 pt, details ≥ 6.5 pt).

RESEARCH JSON:
${JSON.stringify(research)}`, { label: 'creative-director', phase: 'Concepts', schema: CONCEPTS })

const finalists = (cd && cd.finalists ? cd.finalists : []).slice(0, 4)
log(`finalists: ${finalists.map(f => f.name).join(' | ')}`)

phase('Design')
const designs = await pipeline(finalists, f => agent(`${BRAND}

You are a senior identity designer + print production artist. Build ONE business card concept, fully, in code. Work ONLY inside ${ROOT}/${f.slug}/ (create it). Other designers are building other concepts in sibling folders at the same time; don't touch them or anything else under brand/.

CONCEPT SPEC (from the creative director):
${JSON.stringify(f, null, 1)}

Deliver in ${ROOT}/${f.slug}/:
- src/ — your generator (Node ESM). Import logo/brand helpers read-only from /home/user/Dump/purplehat/brand/guidelines/src/lib.mjs (markInner, C, T, f2, W, H, DOTS, G) — never retrace the logo. Embed DM Sans via @font-face from /home/user/Dump/purplehat/brand/fonts/DMSans.ttf.
- print/ — print-ready vector PDFs, front and back, at the specified trim size with 3 mm bleed and crop marks: the ink plate (CMYK/Pantone intent noted), plus one separation PDF per finish (foil, deboss/emboss, spot UV, white ink, die/laser line, edge paint, etc. — 100% black = finish). Render PDFs via Playwright (require('playwright') works globally; chromium.launch() needs no options; page.pdf with preferCSSPageSize).
- mockups/ — PHOTOREAL presentation mockups at 2400 px+ wide: a hero shot (angled, raking light that shows foil/emboss/edges/material), a front+back flat-lay, a macro detail of the signature finish, and if interactive an in-hand or mechanism sequence (2–3 frames). Strongly recommended: three.js with MeshPhysicalMaterial (clearcoat, iridescence for holographic foil, metalness/roughness for metal, transmission/roughness for frosted acrylic, normal/displacement maps generated from your plates for deboss/letterpress/emboss) rendered headless in Playwright with WebGL (npm install three into ${ROOT}/${f.slug}/node_modules — add a .gitignore for node_modules), soft area-like lighting, subtle shadows, a refined surface (stone, linen, dark felt, concrete) — no cheesy props. An SVG/canvas approach is acceptable only if it reaches the same realism.
- SPEC.md — print specification for the vendor: trim, stock/material + weight/thickness, finishes in order of operations, Pantone/CMYK, plate list with filenames, tolerances (min line weight, registration), quantity/cost estimate range in INR, suggested Indian vendors from research if known, and the design rationale in 5 lines for the client.
- README.md with the one build command.

QUALITY LOOP: after rendering, LOOK at every mockup and plate with the Read tool. Be ruthless: does it look like a real object photographed in a studio? Is PhE prominent and the logo geometry exact? Is it restrained and luxurious rather than busy? Typography kerning/hierarchy, text sizes printable, nothing cropped, bleed/safe zones (3 mm inside trim) respected? Iterate at least 3 times until it would hold up next to award-winning work. Keep scratch frames in /tmp/claude-0/s/199845414859/scratchpad/cards/${f.slug}. Do NOT commit.`,
  { label: `design:${f.slug}`, phase: 'Design', schema: DESIGN }))

const built = designs.filter(Boolean)
log(`designed ${built.length}/${finalists.length}`)

phase('Polish')
const pairs = [built.slice(0, 2), built.slice(2, 4)].filter(p => p.length)
const reviews = (await parallel(pairs.map((p, i) => () => agent(`${BRAND}

You are an exacting art director and print production critic (think Pentagram partner + master printer). Review and IMPROVE these ${p.length} business-card builds. For each: open every mockup and print PDF/plate (Read tool on PNGs; render PDF pages to PNG with Playwright or pdftoppm if available to inspect). Score 1–10 before. Then FIX the weaknesses directly in that card's folder (edit its src, re-run its build command, re-render, re-inspect) — realism of the mockups (lighting, material response, shadows, depth), typographic finesse, logo accuracy vs /home/user/Dump/purplehat/brand/svg/phe-mark-primary.svg, restraint, printability (bleed, min sizes, plate registration, plate completeness), SPEC.md accuracy. Iterate until each is ≥ 9/10 or explain precisely what blocks it. Only edit inside those cards' folders. Do NOT commit.

BUILDS:
${JSON.stringify(p, null, 1)}`, { label: `polish:${i + 1}`, phase: 'Polish', schema: REVIEW })))).filter(Boolean)

return { concepts: cd ? cd.concepts : [], finalists, built, reviews: reviews.flatMap(r => r.cards) }