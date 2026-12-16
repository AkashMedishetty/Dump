// PurpleHat Events — non-reel social content, 21 Dec 2026 → 28 Feb 2027.
// Source of truth for plan.json, PLAN.md, CONTENT.html and every rendered asset.
// Facts used: services, tagline, OPAI 2025, MBSE Summit 2025, ANMPICON 2025, TG ASICON 2026 (details as printed on
// the event's own backdrops/brief). No invented clients, numbers, testimonials or quotes.

const H = {
  core: ['#PurpleHatEvents', '#Hyderabad'],
  conf: ['#ConferenceOrganiser', '#PCO', '#MedicalConferences', '#Conferences'],
  ev: ['#EventManagement', '#EventProfs', '#EventDesign'],
  corp: ['#CorporateEvents', '#AnnualDay', '#Offsite'],
  tech: ['#EventTech', '#EventRegistration'],
  mice: ['#MICE', '#MICEIndia', '#IncentiveTravel'],
  exp: ['#ExperientialDesign', '#Installations', '#BrandExperience'],
};
const tags = (...a) => [...new Set(a.flat())].slice(0, 9);

const END = (title, o = {}) => ({ t: 'end', title, ...o });
const FB = ['facebook'];

// ======================================================================================= posts
// slide.t = template (see templates.mjs). canvas is chosen from format/platform at build time.
export const POSTS = [
  // ===================================================================== W1 · 21–27 Dec · the system, introduced
  {
    id: 'people-places', date: '2026-12-21', platform: 'instagram', format: 'carousel', pillar: 'Brand', crosspost: FB,
    title: 'People + Places: what the three dots mean',
    series: 'People + Places',
    caption: `A person is a circle. A place is a capsule. Put one inside the other and it switches on.

That is the whole idea behind our monogram. The three dots in PhE are people. The strokes are the places they move through: the hall, the stage, the lawn, the lobby.

Everything we make, from a 2,000-seat plenary to a registration form, is built to do one thing: get the right people into the right place, and let the room switch on.

Events for a more connected tomorrow.`.replace('a 2,000-seat plenary', 'a full plenary'),
    hashtags: tags(H.core, '#BrandIdentity', '#EventDesign', '#EventManagement', '#DesignSystem'),
    cta: 'Save this and follow for the year ahead.',
    slides: [
      { t: 'cover', kicker: 'People + Places', title: 'What the|three dots mean.', art: { name: 'halftone', y: 150, h: 620, o: { st: 26 } } },
      { t: 'text', kicker: 'One', title: 'A person|is a circle.', tsize: 'd2', body: 'A delegate, a speaker, a guest at the door. Every event starts with one.', by: 560, art: { name: 'capsule', x: 80, y: 860, w: 920, h: 220, o: { state: 'apart', sw: 7, ox: 330 } } },
      { t: 'text', kicker: 'Two', title: 'A place|is a capsule.', tsize: 'd2', body: 'A hall, a lawn, a ballroom, a stage. Empty until someone walks in.', by: 560, art: { name: 'capsule', x: 80, y: 860, w: 920, h: 220, o: { state: 'arrive', sw: 7, ox: 330 } } },
      { t: 'statement', ground: 'blue', kicker: 'Three', title: 'Put one inside|the other and it|switches on.', tsize: 'd2', y: 300, art: { name: 'capsule', x: 80, y: 820, w: 920, h: 300, o: { state: 'on', sw: 8, line: '#FFFFFF', person: '#FFFFFF' } } },
      { t: 'text', kicker: 'The mark', title: 'Three people.|Three places.|One line.', tsize: 'd2', body: 'The dots in PhE sit under the P, the h and the E. They are the people. The strokes are the places they move through.', by: 640, bw: 860 },
      END('Events for a more|connected tomorrow.', { body: 'Follow along for field notes, cue sheets and the words we use in the control room.' }),
    ],
    alts: [
      'Cover. A field of violet dots on warm white swells into the shape of a capsule with a blue dot at its end. Headline: What the three dots mean.',
      'A violet outlined capsule with an empty circle beside it, outside. Headline: A person is a circle.',
      'The circle has just reached the open end of the capsule. Headline: A place is a capsule.',
      'Electric blue card. A white capsule with a white dot switched on at its right end. Headline: Put one inside the other and it switches on.',
      'Headline: Three people. Three places. One line. Text explains the dots in the PhE monogram are people and the strokes are places.',
      'Closing card with the large PhE monogram and the line: Events for a more connected tomorrow. A blue Talk to us button.',
    ],
  },
  {
    id: 'people-places-li', from: 'people-places', date: '2026-12-22', platform: 'linkedin', format: 'document', pillar: 'Brand',
    title: 'People + Places (LinkedIn document)',
    caption: `Our monogram, explained in six pages.

A person is a circle. A place is a capsule. Put one inside the other and it switches on. That is the idea behind PhE, and it is how we approach every brief: who needs to be in the room, which room, and what has to happen for it to work.

It applies to a medical conference with parallel halls, a leadership offsite, an annual day, an installation at a launch, and a registration form on a phone.

Seven services, one idea: Event Management · Conferences & PCO · MICE · Corporate Events · Experiential Installations · Branding & Design · Websites & Apps.

Events for a more connected tomorrow.`,
    hashtags: tags('#PurpleHatEvents', '#EventManagement', '#BrandIdentity', '#Conferences', '#Hyderabad'),
    cta: 'Follow PurpleHat Events for field notes through Q1.',
  },
  {
    id: 'cto-registration-product', date: '2026-12-23', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 01 — Registration is a product, not a form',
    caption: `Registration is a product, not a form.

Most delegates meet a conference on a phone, weeks before they see the venue. If that first screen is slow, long, or asks for things it never uses, the event has already lost a little trust.

So we treat registration the way a product team treats onboarding:

• One job per screen. Category, details, payment, done.
• Ask only for what the organiser will actually use.
• A confirmation that carries everything: the QR code, the venue, the dates.
• The same record follows the delegate to the desk, the badge and the certificate.

None of this is glamorous. All of it shows up on the day as a shorter queue.

If you run conferences and want to compare notes on registration flows, my inbox is open.`,
    hashtags: ['#EventTech', '#EventRegistration', '#Conferences', '#ProductDesign', '#PurpleHatEvents'],
    cta: 'Comment or message to compare notes.',
    slides: [{ t: 'land', kicker: 'CTO notes · 01', title: 'Registration is|a product, not|a form.', art: { name: 'orbit', o: { n: 7, r0: 54, dr: 46 } } }],
    alts: ['Warm white card. Left: CTO notes 01, headline Registration is a product, not a form. Right: concentric violet rings with dots orbiting a capsule switched on in blue.'],
  },
  {
    id: 'services-li', date: '2026-12-24', platform: 'linkedin', format: 'image', pillar: 'Services',
    title: 'Seven services, one crew',
    caption: `One crew, seven services, one point of contact.

• Event Management
• Conferences & PCO
• MICE
• Corporate Events
• Experiential Installations
• Branding & Design
• Websites & Apps

Most events need four or five of these at once. When the people designing the badge also run the registration desk and build the website it links to, things stop falling between vendors.

Planning for 2027? We are taking briefs for Q1 and Q2 now.`,
    hashtags: tags('#PurpleHatEvents', '#EventManagement', '#Conferences', '#MICE', '#CorporateEvents', '#Hyderabad'),
    cta: 'Message us with your 2027 brief.',
    slides: [{ t: 'land', kicker: 'What we do', title: 'Seven services.|One crew.', body: 'Event Management · Conferences & PCO · MICE · Corporate Events · Experiential Installations · Branding & Design · Websites & Apps', by: 330, art: { name: 'toggles', o: { cw: 150, k: 0.62, seed: 8, y0: 18 } } }],
    alts: ['Warm white card. Headline: Seven services. One crew. The seven PurpleHat services listed below. Right: a field of violet toggle switches, several switched on with blue dots.'],
  },
  {
    id: 'lexicon-run-of-show', date: '2026-12-26', platform: 'instagram', format: 'single', pillar: 'Lexicon', crosspost: FB,
    title: 'The Lexicon 01 — Run of show',
    caption: `The Lexicon, No. 01: Run of show.

The minute-by-minute script of an event. Who walks on, which slide is up, when the lights change, when the doors open. Every cue, in order, with one person calling it.

If an event has one document that matters on the day, it is this one.

We are starting a glossary of the words we use in the control room. Which one should we define next?`,
    hashtags: tags(H.core, '#RunOfShow', '#EventProfs', '#EventManagement', '#ShowCalling'),
    cta: 'Comment the word we should define next.',
    slides: [{ t: 'lexicon', no: '01', word: 'Run of|show', wsize: 'd1', y2: 560, cls: 'noun', def: 'The minute-by-minute script of an event: every cue, in order, with one person calling it.', use: 'Walk-ons, slides, lights, mics, doors. If an event has one document that matters on the day, it is this one.', useH: 380 }],
    alts: ['Dictionary-style card on warm white. Large violet words: Run of show. Noun. Definition: the minute-by-minute script of an event, every cue in order, with one person calling it.'],
  },

  // ===================================================================== W2 · 28 Dec – 3 Jan · New Year
  {
    id: 'seven-cues-2027', date: '2026-12-28', platform: 'instagram', format: 'carousel', pillar: 'Craft', crosspost: FB,
    title: 'Seven cues for 2027',
    series: 'Seven cues for 2027',
    caption: `Seven cues for anyone planning an event in 2027.

01 Lock the date before the design.
02 Design the queue, not just the stage.
03 Treat registration as the first room.
04 Rehearse the transitions.
05 One run of show. One owner.
06 Plan for the rain.
07 Leave room for people to meet.

None of these are new. All of them are skipped every season. Save this for your next planning meeting.`,
    hashtags: tags(H.core, '#EventPlanning', '#EventManagement', '#Conferences', '#CorporateEvents', '#EventProfs'),
    cta: 'Save for your next planning meeting.',
    slides: [
      { t: 'cover', kicker: 'For anyone planning an event', title: 'Seven cues|for 2027.', art: { name: 'score', y: 150, h: 600, o: { sw: 22, seed: 4 } } },
      { t: 'text', num: '01', title: 'Lock the date|before the design.', body: 'Good venues in peak season go early. Hold the date, then dream.', by: 720 },
      { t: 'text', num: '02', title: 'Design the queue,|not just the stage.', body: 'The first ten minutes of any event happen at the door. Most first impressions are made in a line.', by: 720 },
      { t: 'text', num: '03', title: 'Treat registration|as the first room.', body: 'Delegates meet your event on a phone long before they meet it in a hall. Short, clear, mobile first.', by: 720 },
      { t: 'statement', ground: 'blue', kicker: '04', title: 'Rehearse the|transitions.', tsize: 'd1', y: 330, body: 'Speeches are rarely the problem. The thirty seconds between them are.', by: 700 },
      { t: 'text', num: '05', title: 'One run of show.|One owner.', body: 'Every version in someone’s inbox is a version someone will follow.', by: 720 },
      { t: 'text', num: '06', title: 'Plan for|the rain.', body: 'And the power cut, and the late flight. A plan B written down is calm on the day.', by: 720 },
      { t: 'text', num: '07', title: 'Leave room for|people to meet.', body: 'The hallway is part of the programme. Give it time on the agenda.', by: 720, art: { name: 'net', x: 0, y: 930, w: 1080, h: 230, o: { nx: 10, ny: 3, seed: 6, u: 0.8 } } },
      END('Planning something|for 2027? Let’s talk.'),
    ],
    alts: [
      'Cover. Rows of violet rounded strokes each followed by a dot, some dots blue, like a musical score. Headline: Seven cues for 2027.',
      'Large blue number 01. Headline: Lock the date before the design.',
      'Large blue number 02. Headline: Design the queue, not just the stage.',
      'Large blue number 03. Headline: Treat registration as the first room.',
      'Electric blue card. 04. Headline: Rehearse the transitions. Speeches are rarely the problem, the thirty seconds between them are.',
      'Large blue number 05. Headline: One run of show. One owner.',
      'Large blue number 06. Headline: Plan for the rain.',
      'Large blue number 07. Headline: Leave room for people to meet. A network of dots and capsules connected by thin lines.',
      'Closing card with the PhE monogram. Planning something for 2027? Let’s talk. Talk to us button.',
    ],
  },
  {
    id: 'seven-cues-2027-li', from: 'seven-cues-2027', date: '2026-12-29', platform: 'linkedin', format: 'document', pillar: 'Craft',
    title: 'Seven cues for 2027 (LinkedIn document)',
    caption: `Seven cues for anyone planning an event in 2027, from the people who call the show.

1. Lock the date before the design.
2. Design the queue, not just the stage.
3. Treat registration as the first room.
4. Rehearse the transitions.
5. One run of show. One owner.
6. Plan for the rain.
7. Leave room for people to meet.

None of these are new. All of them get skipped every season, usually in the last three weeks, usually under pressure.

If you are planning a conference, an annual day or an offsite for the first half of 2027, this is a good checklist to take into your first meeting.`,
    hashtags: tags('#EventPlanning', '#Conferences', '#CorporateEvents', '#EventManagement', '#PurpleHatEvents'),
    cta: 'Save the document; share it with your planning team.',
  },
  {
    id: 'cto-stop-2027', date: '2026-12-30', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 02 — Three things event tech should stop doing in 2027',
    caption: `Three things I would like event technology to stop doing in 2027.

1. Asking delegates to download an app to read one agenda.
A fast mobile page with the programme, the hall map and their QR code does the job. If an app is needed, it should earn the download.

2. Printing every badge in advance.
Names change, designations change, people register at the door. Print on site, from the live record, and the badge is right the first time.

3. Collecting data nobody uses.
Every extra field on a form slows the queue and adds to what an organiser is responsible for protecting.

Less software, better placed. That is the brief I am giving our team for the new year.

What would you add?`,
    hashtags: ['#EventTech', '#Conferences', '#EventRegistration', '#2027', '#PurpleHatEvents'],
    cta: 'What would you add? Comment below.',
    slides: [{ t: 'quote', series: 'CTO notes · 02', title: 'Three things event tech should stop doing in 2027.', tsize: 'd2', body: '01  Making delegates download an app for one agenda.|02  Printing every badge in advance.|03  Collecting data nobody uses.', by: 760 }],
    alts: ['White card with a small capsule switched on. Headline: Three things event tech should stop doing in 2027. A list of three items, signed Akash Medishetty, Chief Technology Officer, PurpleHat Events.'],
  },
  {
    id: 'standby-2027', date: '2026-12-31', platform: 'instagram', format: 'single', pillar: 'Moments', crosspost: FB, reel: 1,
    title: 'Standby, 2027 (New Year’s Eve)',
    caption: `Standby.

Every show starts with a call, and the GO comes at midnight.

Thank you to every organising committee, crew member, partner and guest who shared a room with us this year. See you on the other side of the cue.`,
    hashtags: tags(H.core, '#NewYearsEve', '#NewYear2027', '#EventProfs'),
    cta: 'Turn on notifications for tomorrow’s reel.',
    slides: [{ t: 'art', ground: 'warm', series: '31 December', right: 'Standby · 2027', kicker: 'New Year’s Eve', title: 'Standby.', tsize: 'xl', y: 930, art: { name: 'cue', y: 140, h: 760, o: { r: 52, n: 6, on: false } } }],
    alts: ['An unlit cue light, a violet outlined circle, at the centre of six concentric violet rings on warm white. Large violet word: Standby. with a blue full stop.'],
  },
  {
    id: 'standby-2027-li', from: 'standby-2027', date: '2026-12-31', platform: 'linkedin', format: 'image', pillar: 'Moments',
    title: 'Year-end thank you (LinkedIn)',
    caption: `Standby.

Before every show there is a moment when everything is ready and nothing has started yet. That is where we are tonight.

Thank you to the organising committees, delegates, crews, venues and partners we worked alongside in 2026. From registration desks to stage screens, every room was a team effort.

Happy New Year from all of us at PurpleHat Events. 2027: go.`,
    hashtags: ['#HappyNewYear', '#NewYear2027', '#PurpleHatEvents', '#Events', '#Hyderabad'],
    cta: '—',
  },

  // ===================================================================== W3 · 4–10 Jan · conference season opens
  {
    id: 'conference-season-li', date: '2027-01-04', platform: 'linkedin', format: 'image', pillar: 'Services',
    title: 'Conference season is here',
    caption: `January to March is conference season in India. Association meetings, CMEs, annual conferences, one after another.

If you are on an organising committee this year, the PCO you choose decides how much of your time goes to the science and how much goes to spreadsheets.

What a PCO takes off the committee’s plate:
• Website, registration and payments
• Abstract submission and review workflow
• Faculty invitations, travel and stay
• Hall plans, AV, signage and badges
• On-site registration, certificates and the run of show

We do all of it as one team. Talk to us if your 2027 or 2028 conference is in planning.`,
    hashtags: ['#Conferences', '#PCO', '#MedicalConferences', '#ConferenceOrganiser', '#PurpleHatEvents', '#Hyderabad'],
    cta: 'Message us about your next conference.',
    slides: [{ t: 'land', kicker: 'Conferences & PCO', title: 'Conference season|is here.', body: 'Website, registration, abstracts, faculty travel, halls, badges and the run of show. One team.', by: 330, art: { pattern: 'Toggle field', vb: [100, 0, 520, 582] } }],
    alts: ['Warm white card. Headline: Conference season is here. Right: a grid of violet capsule toggles, a few switched on with blue dots.'],
  },
  {
    id: 'field-notes-mbse', date: '2027-01-04', platform: 'instagram', format: 'carousel', pillar: 'Proof', crosspost: FB,
    title: 'Field notes 01 — MBSE Summit 2025',
    series: 'Field notes · 01',
    caption: `Field notes, No. 01: MBSE Summit 2025.

INCOSE India’s summit on model-based systems engineering, at PCCOE, Pune, on 13–14 June 2025. The theme: Conquering Complexity with Simplicity.

A summit about simplicity has to feel simple on the ground. So we kept the moving parts few and visible: one registration desk with one list, badges colour-coded by role so the room could read itself, and a stage designed to be readable from the back row.

Swipe for the details.`,
    hashtags: tags(H.core, '#MBSESummit2025', '#INCOSE', '#Pune', '#Conferences', '#EventManagement', '#ConferenceOrganiser'),
    cta: 'Planning a conference in 2027? Talk to us.',
    slides: [
      { t: 'cover', kicker: 'MBSE Summit 2025 · INCOSE India · PCCOE Pune', title: 'Conquering complexity,|kept simple.', tsize: 'd3', photo: { n: 'mbse-stage', pos: 'center 58%', h: 620 } },
      { t: 'text', kicker: 'The brief', title: 'A summit about simplicity has to feel simple on the ground.', tsize: 'd3', blines: 4, body: 'MBSE Summit 2025, by INCOSE India, ran on 13–14 June 2025 at PCCOE, Pune. Its theme: Conquering Complexity with Simplicity. Our job: keep the moving parts few and visible.', art: { name: 'score', x: 0, y: 1000, w: 1080, h: 160, o: { sw: 14, seed: 12 } } },
      { t: 'photo', kicker: 'Registration', title: 'One desk. One list. One crew in matching shirts.', photo: { n: 'mbse-crew', pos: 'center 40%', h: 820 } },
      { t: 'photo', kicker: 'Badges', title: 'Colour-coded by role, so the room can read itself.', photo: { n: 'mbse-laminates', pos: 'center 45%', h: 820 } },
      { t: 'list', title: 'What we took away.', items: [['Colour does the talking.', 'Speaker, delegate, committee: readable from across the hall, no squinting at names.'], ['The desk sets the tone.', 'A calm, uncluttered registration desk tells delegates the event is in hand.'], ['Simple is a design decision.', 'Fewer signs, clearer words, one source of truth for the list.']], ilines: 1 },
      END('Planning a conference|in 2027? Let’s talk.'),
    ],
    alts: [
      'Photo in a capsule frame: the MBSE Summit 2025 stage at PCCOE Pune, an LED backdrop with the summit name, flowers along the stage front. Headline: Conquering complexity, kept simple.',
      'Text card. The brief: a summit about simplicity has to feel simple on the ground. MBSE Summit 2025, INCOSE India, 13–14 June 2025, PCCOE Pune.',
      'Photo: five crew members seated at the MBSE Summit 2025 registration desk under a large Registration Desk sign. Caption: One desk. One list. One crew in matching shirts.',
      'Photo: MBSE Summit 2025 badges on a dark surface, each with a coloured role tab such as Speaker and Delegate, with a printed lanyard. Caption: Colour-coded by role, so the room can read itself.',
      'List card: What we took away. Colour does the talking. The desk sets the tone. Simple is a design decision.',
      'Closing card with the PhE monogram. Planning a conference in 2027? Let’s talk.',
    ],
  },
  {
    id: 'cto-badge-interface', date: '2027-01-06', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 03 — A badge is an interface',
    caption: `A conference badge is an interface. We just don’t design it like one.

It has one job: tell the person in front of you who you are and why you are here, in under a second, from a metre and a half away.

At MBSE Summit 2025 the badges were colour-coded by role (speaker, delegate, organising committee and more), with the role printed on a coloured tab. A volunteer at a hall door doesn’t need to read a name to know who goes where.

A few rules we now apply to every badge:
• Name first and large. Organisation second. Everything else smaller.
• Role in colour and in words, never colour alone.
• The QR code on the back, not competing with the name.
• Printed on site from the live registration record, so it is correct.

Small object. Seen by everyone, all day.`,
    hashtags: ['#EventTech', '#Conferences', '#InformationDesign', '#EventDesign', '#PurpleHatEvents'],
    cta: 'What makes a badge good, in your experience?',
    slides: [{ t: 'land', kicker: 'CTO notes · 03', title: 'A badge is|an interface.', photo: { n: 'mbse-laminates', pos: 'center 40%', shape: 'capL', x: 680, y: 0, w: 520, h: 627 } }],
    alts: ['Warm white card. Headline: A badge is an interface. Right: a tall capsule-shaped photo of colour-coded MBSE Summit 2025 badges and a lanyard.'],
  },
  {
    id: 'field-notes-mbse-li', from: 'field-notes-mbse', date: '2027-01-07', platform: 'linkedin', format: 'document', pillar: 'Proof',
    title: 'Field notes 01 — MBSE Summit 2025 (LinkedIn document)',
    caption: `Field notes 01: MBSE Summit 2025, INCOSE India, PCCOE Pune, 13–14 June 2025.

The theme was Conquering Complexity with Simplicity, and that became our brief for the ground: keep the moving parts few and visible.

• One registration desk, one list, one crew.
• Badges colour-coded by role, so speakers, delegates and the committee could be told apart at a glance.
• A stage that reads from the back row.

Thank you to INCOSE India and the PCCOE team. The full notes are in the document.`,
    hashtags: ['#MBSESummit2025', '#INCOSE', '#SystemsEngineering', '#Conferences', '#PurpleHatEvents'],
    cta: 'Planning a conference? Message us.',
  },
  {
    id: 'lexicon-pco', date: '2027-01-06', platform: 'instagram', format: 'single', pillar: 'Lexicon', crosspost: FB, reel: 2,
    title: 'The Lexicon 02 — PCO',
    caption: `The Lexicon, No. 02: PCO.

Professional Conference Organiser. The team that runs a conference end to end, so the organising committee can focus on the programme.

Website, registration, abstracts, faculty travel, hall plans, badges, the run of show: one desk, one accountable team.

It is the work behind most of the conferences we run. On Friday’s reel, we take one apart, layer by layer.`,
    hashtags: tags(H.core, '#PCO', '#Conferences', '#ConferenceOrganiser', '#MedicalConferences'),
    cta: 'Watch Friday’s reel: what a PCO actually does.',
    slides: [{ t: 'lexicon', no: '02', word: 'PCO', cls: 'noun', say: 'Professional Conference Organiser', def: 'The team that runs a conference end to end, so the organising committee can focus on the programme.', use: 'Website, registration, abstracts, faculty travel, hall plans, badges and the run of show. One desk, one accountable team.', useH: 400 }],
    alts: ['Dictionary-style card. Large violet letters: PCO. Noun, Professional Conference Organiser. Definition: the team that runs a conference end to end, so the organising committee can focus on the programme.'],
  },

  // ===================================================================== W4 · 11–17 Jan · Sankranti
  {
    id: 'pco-timeline', date: '2027-01-11', platform: 'instagram', format: 'carousel', pillar: 'Craft', crosspost: FB, reel: 2,
    title: 'Cue sheet — A conference, from 12 months out',
    series: 'Cue sheet',
    caption: `A conference, from twelve months out.

Friday’s reel showed what a PCO runs. This is when. A typical timeline for an association conference, the way we plan it with organising committees. Every event is different; the order rarely is.

T–12 months: venue, dates, committee brief.
T–9: website and registration live.
T–7: call for abstracts opens.
T–5: faculty invitations and travel.
T–3: abstract review closes; programme drafted.
T–6 weeks: hall plans, badges, signage, AV.
T–1 week: rehearsals, final delegate list.
Day 0: Standby. Go.

Save it, share it with your committee.`,
    hashtags: tags(H.core, '#Conferences', '#PCO', '#MedicalConferences', '#ConferencePlanning', '#ConferenceOrganiser'),
    cta: 'Save and share with your organising committee.',
    slides: [
      { t: 'cover', kicker: 'Cue sheet · For organising committees', title: 'A conference,|from twelve|months out.', art: { name: 'toggles', y: 150, h: 560, o: { cw: 170, k: 0.55, seed: 11, y0: 10 } }, tsize: 'd2' },
      { t: 'cue', title: 'The order rarely changes.', rows: [['T–12 mo', 'Venue, dates, committee brief'], ['T–9 mo', 'Website and registration live'], ['T–7 mo', 'Call for abstracts opens'], ['T–5 mo', 'Faculty invitations and travel'], ['T–3 mo', 'Abstract review closes', 'Programme drafted'], ['T–6 wk', 'Hall plans, badges, signage, AV'], ['T–1 wk', 'Rehearsals, final delegate list'], ['Day 0', 'Standby. Go.']], live: 7, top: 380 },
      { t: 'list', title: 'Where it slips.', items: [['The website goes live late.', 'Everything downstream, from registrations to abstracts, waits for it.'], ['Faculty travel is booked last.', 'Fares rise and the programme changes with every cancellation.'], ['Badges are printed early.', 'Names and roles change in the final week. Print on site.']] },
      { t: 'services', title: 'What a PCO takes off the committee’s plate.', items: [['app', 'Website & registration', 'Forms, payments, confirmations, QR codes'], ['idea', 'Abstracts', 'Submission, review workflow, scheduling'], ['globe', 'Faculty travel', 'Flights, stays, transfers'], ['pin', 'Venue & halls', 'Plans, AV, signage, wayfinding'], ['ticket', 'On site', 'Registration desk, badges, certificates']], top: 400 },
      END('Your conference is in|planning? Let’s talk.'),
    ],
    alts: [
      'Cover. A field of violet toggle switches, those on the upper left switched on with blue dots. Headline: A conference, from twelve months out.',
      'Cue sheet table. Twelve months out: venue, dates, brief. Nine: website and registration. Seven: call for abstracts. Five: faculty travel. Three: review closes. Six weeks: halls, badges, signage, AV. One week: rehearsals. Day 0: Standby. Go, highlighted in blue.',
      'List card: Where it slips. The website goes live late. Faculty travel is booked last. Badges are printed early.',
      'Service list with line icons: website and registration, abstracts, faculty travel, venue and halls, on-site registration and badges.',
      'Closing card with the PhE monogram. Your conference is in planning? Let’s talk.',
    ],
  },
  {
    id: 'pco-timeline-li', from: 'pco-timeline', date: '2027-01-12', platform: 'linkedin', format: 'document', pillar: 'Craft',
    title: 'Cue sheet — A conference from 12 months out (LinkedIn document)',
    caption: `For organising committees: a conference, from twelve months out.

This is the timeline we work to with association conferences. The months move; the order rarely does.

The three places it usually slips:
1. The website goes live late, and registrations and abstracts wait for it.
2. Faculty travel is booked last, when fares are highest and the programme keeps changing.
3. Badges are printed early, then names and roles change in the final week.

If your 2027 or 2028 conference is at T–12 or earlier, this is the right time to bring in a PCO.`,
    hashtags: ['#Conferences', '#PCO', '#MedicalConferences', '#ConferencePlanning', '#PurpleHatEvents'],
    cta: 'Message us if your conference is in planning.',
  },
  {
    id: 'cto-offline-first', date: '2027-01-13', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 04 — Plan for no signal',
    caption: `Plan for no signal.

Venue Wi-Fi that works perfectly at the site visit often struggles at 9 a.m. on day one, when a full hall of delegates opens the same page at once.

That is exactly when your registration desk is busiest.

So we build check-in to be offline-first:
• The delegate list lives on the device, not only in the cloud.
• A scan works with or without a connection, and syncs when it returns.
• Two devices can never print the same badge twice.
• A paper fallback exists, and the crew have rehearsed it.

The best compliment a registration system can get is that no one remembers it.`,
    hashtags: ['#EventTech', '#EventRegistration', '#OfflineFirst', '#Conferences', '#PurpleHatEvents'],
    cta: 'How does your team handle check-in when the network drops?',
    slides: [{ t: 'quote', series: 'CTO notes · 04', title: 'Plan for|no signal.', tsize: 'd1', body: 'Venue Wi-Fi is at its weakest at 9 a.m. on day one: exactly when the registration desk is busiest. Check-in should work offline and sync when the network returns.', by: 640 }],
    alts: ['White card. Large headline: Plan for no signal. A short paragraph on offline-first check-in, signed Akash Medishetty, Chief Technology Officer, PurpleHat Events.'],
  },
  {
    id: 'sankranti-2027', date: '2027-01-14', platform: 'instagram', format: 'single', pillar: 'Moments', crosspost: FB, reel: 3,
    title: 'Sankranti — Every muggu starts with dots',
    caption: `Every muggu starts with dots.

Before the whole city looks up at the kites, someone kneels at the door at dawn: a grid of points, and lines drawn around them until they become one pattern. It is the oldest kind of design we know, and the one closest to our own.

Happy Bhogi, Sankranti and Kanuma from all of us at PurpleHat Events. Tomorrow’s reel looks up.`,
    hashtags: tags(H.core, '#Sankranti', '#Pongal', '#Muggulu', '#Telangana', '#Festival'),
    cta: '—',
    slides: [{ t: 'art', ground: 'warm', series: 'Happy Sankranti', kicker: 'Bhogi · Sankranti · Kanuma', title: 'Every muggu|starts with dots.', y: 930, art: { name: 'muggu', x: 140, y: 150, w: 800, h: 700, o: { n: 7 } } }],
    alts: ['A muggu-style floor pattern drawn in violet capsule loops around a diamond grid of dots, the centre dot in blue, on warm white. Headline: Every muggu starts with dots.'],
  },
  {
    id: 'sankranti-2027-li', from: 'sankranti-2027', date: '2027-01-14', platform: 'linkedin', format: 'image', pillar: 'Moments',
    title: 'Sankranti (LinkedIn)',
    caption: `Every muggu starts with dots: a grid of points, and lines drawn around them until they become one pattern.

Happy Bhogi, Sankranti and Kanuma from all of us at PurpleHat Events.`,
    hashtags: ['#Sankranti', '#Pongal', '#Bhogi', '#Telangana', '#PurpleHatEvents'],
    cta: '—',
  },

  // ===================================================================== W5 · 18–24 Jan · annual days & offsites
  {
    id: 'annual-day-cue', date: '2027-01-18', platform: 'instagram', format: 'carousel', pillar: 'Craft', crosspost: FB,
    title: 'Cue sheet — Annual day, from 12 weeks out',
    series: 'Cue sheet',
    caption: `Annual day in March or April? Then this week is twelve weeks out.

T–12 weeks: brief, budget, date on hold.
T–10: theme and creative route.
T–8: run of show, draft one.
T–6: rehearsal plan for performers.
T–3: tech rider, stage and LED content.
T–1: full rehearsal.
Day 0: Standby. Go.

The three things that get forgotten are on slide three. Save this for your HR and admin team.`,
    hashtags: tags(H.core, '#AnnualDay', '#CorporateEvents', '#HR', '#EventPlanning', '#EmployeeEngagement'),
    cta: 'Save for your HR team. DM us your date.',
    slides: [
      { t: 'cover', kicker: 'Cue sheet · Corporate', title: 'Annual day,|from twelve|weeks out.', tsize: 'd2', art: { pattern: 'Ripple', y: 140, h: 600, vb: [380, 130, 740, 534] } },
      { t: 'cue', title: 'If it’s in March or April, it starts now.', rows: [['T–12 wk', 'Brief, budget, date on hold', 'Lock the venue before anything else'], ['T–10 wk', 'Theme and creative route'], ['T–8 wk', 'Run of show, draft one'], ['T–6 wk', 'Rehearsal plan for performers'], ['T–3 wk', 'Tech rider, stage and LED content'], ['T–1 wk', 'Full rehearsal'], ['Day 0', 'Standby. Go.']], live: 0 },
      { t: 'list', title: 'Three things that get forgotten.', items: [['Rehearsal time for employees on stage.', 'Performers have day jobs. Book their rehearsals like meetings.'], ['A plan for the awards list.', 'Names, spellings, order, who walks on from where.'], ['Getting everyone home.', 'Transport after the last cue is part of the event.']] },
      END('Annual day on the|calendar? Let’s talk.'),
    ],
    alts: [
      'Cover. Violet capsule outlines ripple outward from a blue dot. Headline: Annual day, from twelve weeks out.',
      'Cue sheet table from twelve weeks out to Day 0. The first row, twelve weeks out: brief, budget, date on hold, is highlighted in blue as the current cue.',
      'List card: Three things that get forgotten. Rehearsal time for employees on stage. A plan for the awards list. Getting everyone home.',
      'Closing card with the PhE monogram. Annual day on the calendar? Let’s talk.',
    ],
  },
  {
    id: 'annual-day-cue-li', from: 'annual-day-cue', date: '2027-01-19', platform: 'linkedin', format: 'document', pillar: 'Craft',
    title: 'Annual day, from 12 weeks out (LinkedIn document)',
    caption: `For HR, admin and internal comms teams: if your annual day is in March or April, this week is twelve weeks out.

A working cue sheet, from brief to Day 0, and the three things that are most often forgotten:
• Rehearsal time for employees on stage. They have day jobs; book rehearsals like meetings.
• A plan for the awards list: names, spellings, order, who walks on from where.
• Getting everyone home after the last cue.

Annual days, town halls, leadership offsites: talk to us while there is still time to do it well.`,
    hashtags: ['#AnnualDay', '#CorporateEvents', '#HumanResources', '#EmployeeEngagement', '#PurpleHatEvents'],
    cta: 'Message us your date.',
  },
  {
    id: 'cto-offsite-spec', date: '2027-01-20', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 05 — Write your offsite like a product spec',
    caption: `Write your offsite like a product spec.

Most offsite briefs start with a destination. The good ones start with a problem.

The four lines I ask for before we talk about venues:
1. Outcome: what should be different on the Monday after?
2. Users: who is in the room, and who is deliberately not?
3. Constraints: dates, budget, travel time, the people who can’t be away for long.
4. Success: how will the leadership team know it worked?

With those four lines, the venue, the agenda, and even the seating plan almost choose themselves. Without them, the offsite becomes a very expensive outing.

If you are planning a Q1 or Q2 offsite, I’m happy to share the template we use.`,
    hashtags: ['#Offsite', '#Leadership', '#CorporateEvents', '#ProductThinking', '#PurpleHatEvents'],
    cta: 'Comment “spec” for the template.',
    slides: [{ t: 'land', kicker: 'CTO notes · 05', title: 'Write your offsite|like a product spec.', body: 'Outcome · Users · Constraints · Success', by: 330, art: { name: 'net', o: { nx: 5, ny: 6, seed: 22, u: 1 } } }],
    alts: ['Warm white card. Headline: Write your offsite like a product spec. Outcome, Users, Constraints, Success. Right: a constellation of violet dots and capsules joined by thin lines.'],
  },
  {
    id: 'offsite-not-outing', date: '2027-01-23', platform: 'instagram', format: 'single', pillar: 'Craft', crosspost: FB,
    title: 'An offsite is not an outing',
    caption: `An offsite is not an outing.

An outing is a day away. An offsite is a decision the team couldn’t make in the office: a strategy, a reset, a plan for the year.

Both are good. They just need different venues, different agendas and different briefs. Planning a Q1 offsite? Start with what should be different on the Monday after.`,
    hashtags: tags(H.core, '#Offsite', '#CorporateEvents', '#Leadership', '#TeamBuilding'),
    cta: 'DM us about your offsite.',
    slides: [{ t: 'split', title: 'An offsite is|not an outing.', tsize: 'd3', a: 'Outing', b: 'Offsite', aRows: ['A day away', 'Starts with a destination', 'Agenda: fun', 'Success: everyone enjoyed it'], bRows: ['A decision the team couldn’t make in the office', 'Starts with an outcome', 'Agenda: designed around that outcome', 'Success: something is different on Monday'], top: 440 }],
    alts: ['Two-column comparison. Left, an empty switch labelled Outing: a day away, starts with a destination. Right, a violet switch turned on labelled Offsite: a decision the team couldn’t make in the office, starts with an outcome.'],
  },
  {
    id: 'offsite-not-outing-li', from: 'offsite-not-outing', date: '2027-01-22', platform: 'linkedin', format: 'image', pillar: 'Craft',
    title: 'An offsite is not an outing (LinkedIn)',
    caption: `An offsite is not an outing.

An outing is a day away. An offsite is a decision the team couldn’t make in the office.

Both are worth doing. But they need different venues, agendas and briefs, and most disappointing offsites are outings that were briefed as offsites, or the other way round.

Start with the outcome: what should be different on the Monday after?`,
    hashtags: ['#Offsite', '#Leadership', '#CorporateEvents', '#TeamBuilding', '#PurpleHatEvents'],
    cta: 'Message us about your Q1 or Q2 offsite.',
  },

  // ===================================================================== W6 · 25–31 Jan · Republic Day
  {
    id: 'control-room-words', date: '2027-01-25', platform: 'instagram', format: 'carousel', pillar: 'Lexicon', crosspost: FB, reel: 4,
    title: 'The Lexicon — Five words from the control room',
    series: 'The Lexicon',
    caption: `On Friday you watched the last ten seconds before doors. These are the words that called them.

Five words you will hear on a headset at every show we run.

Standby. Go. Hold. Places. Green room.

Short words, said once, by one voice. That is how a room of a thousand people stays on time without anyone in the audience noticing.

Which one did you already know?`,
    hashtags: tags(H.core, '#ShowCalling', '#EventProfs', '#Backstage', '#EventManagement', '#LiveEvents'),
    cta: 'Comment the word you already knew.',
    slides: [
      { t: 'cover', kicker: 'The Lexicon · Control room edition', title: 'Five words|from the|control room.', tsize: 'd2', art: { name: 'cue', y: 140, h: 600, o: { r: 46, n: 7, fx: 0.72, fy: 0.5 } } },
      { t: 'lexicon', no: '03', word: 'Standby', cls: 'call', def: 'The warning before a cue. Everyone on it gets ready: hands on, eyes up.', use: '“Standby lights four, standby sound two.” Nothing moves yet.', state: 0 },
      { t: 'lexicon', no: '04', word: 'Go.', cls: 'call', def: 'The word that fires the cue. Said once, on the beat, by one voice.', use: '“Lights four, sound two: go.” The room changes; the audience never hears it.', state: 1 },
      { t: 'lexicon', no: '05', word: 'Hold', cls: 'call', def: 'Stop and wait. Nothing moves until the caller clears it.', use: 'A speaker is still walking up. The video waits. So does everyone else.', state: 0.5 },
      { t: 'lexicon', no: '06', word: 'Places', cls: 'call', def: 'Everyone to their starting positions. The show is about to begin.', use: 'Crew at the doors, hosts in the wings, the first slide up, house lights at half.', state: 0.25 },
      { t: 'lexicon', no: '07', word: 'Green|room', wsize: 'd1', y2: 560, cls: 'noun', def: 'The quiet room backstage where speakers and performers wait before they go on.', use: 'Water, a mirror, a screen showing the stage, and someone who knows exactly when to fetch you.', useH: 370, state: 0.75 },
      END('Every show, called|by one voice.', { body: 'Follow The Lexicon for one event word every few weeks.' }),
    ],
    alts: [
      'Cover. A blue cue light surrounded by concentric violet rings. Headline: Five words from the control room.',
      'Dictionary card. Standby, a call: the warning before a cue.',
      'Dictionary card. Go, a call: the word that fires the cue, said once, on the beat, by one voice.',
      'Dictionary card. Hold, a call: stop and wait until the caller clears it.',
      'Dictionary card. Places, a call: everyone to their starting positions.',
      'Dictionary card. Green room, noun: the quiet room backstage where speakers and performers wait.',
      'Closing card with the PhE monogram. Every show, called by one voice.',
    ],
  },
  {
    id: 'republic-day-2027', date: '2027-01-26', platform: 'instagram', format: 'single', pillar: 'Moments', crosspost: FB,
    title: 'Republic Day 2027',
    caption: `Many voices. One republic.

Happy Republic Day from all of us at PurpleHat Events.`,
    hashtags: tags(H.core, '#RepublicDay', '#RepublicDay2027', '#India', '#26January'),
    cta: '—',
    slides: [{ t: 'art', ground: 'white', series: 'Happy Republic Day', right: '26 · 01 · 2027', kicker: 'Happy Republic Day', title: 'Many voices.|One republic.', y: 940, art: { name: 'net', x: 0, y: 150, w: 1080, h: 700, o: { nx: 9, ny: 7, seed: 26, bg: '#FFFFFF' } } }],
    alts: ['A constellation of violet dots and a few capsules joined by thin lines on white, a handful of dots in blue. Headline: Many voices. One republic. Happy Republic Day.'],
  },
  {
    id: 'republic-day-2027-li', from: 'republic-day-2027', date: '2027-01-26', platform: 'linkedin', format: 'image', pillar: 'Moments',
    title: 'Republic Day (LinkedIn)',
    caption: `Many voices. One republic.

Happy Republic Day from all of us at PurpleHat Events.`,
    hashtags: ['#RepublicDay', '#RepublicDay2027', '#India', '#Hyderabad', '#PurpleHatEvents'],
    cta: '—',
  },
  {
    id: 'cto-data-borrowed', date: '2027-01-27', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 06 — Delegate data is borrowed, not owned',
    caption: `Delegate data is borrowed, not owned.

Every conference collects names, phone numbers, emails, institutions, sometimes registration numbers and dietary needs. That is real personal data, and with India’s Digital Personal Data Protection Act, the expectation that it is handled carefully is now law, not courtesy.

What that means in practice for us as the organiser’s technology partner:
• Collect less. If a field is not used on the day or after it, it doesn’t go on the form.
• Say why. The consent text is plain English, next to the field, not hidden in a policy.
• Limit who sees it. Desk crew see what they need to print a badge, not the full record.
• Delete on schedule. Agree with the committee when the data goes, and then let it go.

It is less work than it sounds, and it is the right default.

(Organisers: please take your own legal advice on your obligations. This is how we approach it on our side.)`,
    hashtags: ['#DataPrivacy', '#DPDP', '#EventTech', '#Conferences', '#PurpleHatEvents'],
    cta: 'How is your organisation approaching event data this year?',
    slides: [{ t: 'quote', series: 'CTO notes · 06', title: 'Delegate data is|borrowed, not owned.', tsize: 'd2', body: '01  Collect less.|02  Say why, next to the field.|03  Limit who sees it.|04  Delete on schedule.', by: 700 }],
    alts: ['White card. Headline: Delegate data is borrowed, not owned. Four principles: collect less, say why, limit who sees it, delete on schedule. Signed Akash Medishetty, CTO.'],
  },
  {
    id: 'control-room-words-li', from: 'control-room-words', date: '2027-01-28', platform: 'linkedin', format: 'document', pillar: 'Lexicon',
    title: 'Five words from the control room (LinkedIn document)',
    caption: `Standby. Go. Hold. Places. Green room.

Five words you will hear on a headset at any well-run event. Short, said once, by one voice. That discipline is how a room of hundreds stays on time while the audience notices none of it.

We are building a small glossary of event words, The Lexicon, for clients and teams new to live events. Here is the control-room edition.`,
    hashtags: ['#ShowCalling', '#LiveEvents', '#EventProfs', '#EventManagement', '#PurpleHatEvents'],
    cta: 'Which word should we define next?',
  },

  // ===================================================================== W7 · 1–7 Feb · MICE & the welcome
  {
    id: 'field-notes-anmpicon', date: '2027-02-01', platform: 'instagram', format: 'carousel', pillar: 'Proof', crosspost: FB,
    title: 'Field notes 02 — ANMPICON 2025',
    series: 'Field notes · 02',
    caption: `Field notes, No. 02: ANMPICON 2025.

The 23rd Annual Conference of the Association of Nuclear Medicine Physicians of India, at AIG Hospital, Gachibowli, Hyderabad, 29–31 August 2025. Theme: Advancing Nuclear Medicine: Precision and Innovation.

This one is about the welcome. The first thing a delegate sees is the name of the event, and it should be big enough to photograph and clear enough to read from the car park.

Swipe for what makes a welcome work.`,
    hashtags: tags(H.core, '#ANMPICON2025', '#NuclearMedicine', '#MedicalConferences', '#Conferences', '#EventBranding'),
    cta: 'Planning a conference in Hyderabad? Talk to us.',
    slides: [
      { t: 'cover', kicker: 'ANMPICON 2025 · AIG Hospital, Gachibowli', title: 'The welcome is|the first session.', tsize: 'd3', photo: { n: 'anmpicon-letters', pos: 'center 62%', h: 620 } },
      { t: 'text', kicker: 'The event', title: '23rd Annual Conference of the Association of Nuclear Medicine Physicians of India.', tsize: 'd4', blines: 4, body: 'AIG Hospital, Gachibowli, Hyderabad. 29–31 August 2025. Theme: Advancing Nuclear Medicine: Precision and Innovation.', by: 560, art: { name: 'halftone', x: 0, y: 870, w: 1080, h: 300, o: { st: 18, ch: 200, cw: 760 } } },
      { t: 'photo', kicker: 'The entrance', title: 'Big enough to photograph. Clear enough to read from the door.', photo: { n: 'anmpicon-letters', pos: 'center 20%', h: 820 } },
      { t: 'list', title: 'What makes a welcome work.', items: [['The name, at human scale.', 'Letters people can stand beside, and want to.'], ['The theme, in one line.', 'Readable in the time it takes to walk past.'], ['Dates and venue, always.', 'Every photo of the entrance becomes an announcement.']] },
      END('Planning a conference|in Hyderabad? Let’s talk.'),
    ],
    alts: [
      'Photo in a capsule frame: large white ANMPICON 2025 letters on a plinth in front of the conference backdrop. Headline: The welcome is the first session.',
      'Text card: 23rd Annual Conference of the Association of Nuclear Medicine Physicians of India, AIG Hospital, Gachibowli, Hyderabad, 29–31 August 2025.',
      'Photo: the ANMPICON 2025 entrance with standing letters, the conference backdrop with theme and dates, and a Welcome Delegates sign.',
      'List card: What makes a welcome work. The name, at human scale. The theme, in one line. Dates and venue, always.',
      'Closing card with the PhE monogram. Planning a conference in Hyderabad? Let’s talk.',
    ],
  },
  {
    id: 'field-notes-anmpicon-li', from: 'field-notes-anmpicon', date: '2027-02-02', platform: 'linkedin', format: 'document', pillar: 'Proof',
    title: 'Field notes 02 — ANMPICON 2025 (LinkedIn document)',
    caption: `Field notes 02: ANMPICON 2025, the 23rd Annual Conference of the Association of Nuclear Medicine Physicians of India, AIG Hospital, Gachibowli, Hyderabad.

This one is about the welcome. Before a delegate reaches the first session, they have already formed a view of the conference from the entrance.

Three rules we design entrances by:
• The name at human scale: letters people stand beside and photograph.
• The theme in one line, readable while walking past.
• Dates and venue, always, because every photo of the entrance becomes an announcement.`,
    hashtags: ['#ANMPICON2025', '#NuclearMedicine', '#MedicalConferences', '#EventBranding', '#PurpleHatEvents'],
    cta: 'Message us about your conference.',
  },
  {
    id: 'cto-website-first-venue', date: '2027-02-10', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 07 — The website is the first venue',
    caption: `The conference website is the first venue.

Delegates arrive there months before they arrive at the hall, and most come back many times: to register, to submit an abstract, to check the programme, to find the hotel.

So we design conference sites around the return visit, not the first impression:
• The dates, venue and the one button that matters, visible without scrolling, on a phone.
• The programme as real, searchable content, not a PDF that changes every week.
• Registration and abstracts in the same place, with one login.
• Pages that still load on a weak connection in a hotel lobby.

A beautiful homepage is good. A website that answers the fifth visit in five seconds is better.`,
    hashtags: ['#WebDesign', '#EventTech', '#Conferences', '#UX', '#PurpleHatEvents'],
    cta: 'What do you check most often on a conference website?',
    slides: [{ t: 'land', kicker: 'CTO notes · 07', title: 'The website is|the first venue.', ground: 'blue', art: { name: 'lanes', o: { lh: 52, seed: 7 } } }],
    alts: ['Electric blue card. White headline: The website is the first venue. Right: lanes of white capsules and dots moving across blue.'],
  },
  {
    id: 'lexicon-load-in', date: '2027-02-06', platform: 'instagram', format: 'single', pillar: 'Lexicon', crosspost: FB,
    title: 'The Lexicon 08 — Load-in',
    caption: `The Lexicon, No. 08: Load-in.

The hours before the doors when an empty hall becomes an event: truss up, stage built, LED wall lit, power run, signage placed, the registration desk set.

Nobody in the audience sees it. Everything they do see depends on it.`,
    hashtags: tags(H.core, '#LoadIn', '#Backstage', '#EventProduction', '#EventProfs'),
    cta: 'Follow for the next word.',
    slides: [{ t: 'lexicon', no: '08', word: 'Load-in', cls: 'noun', def: 'The hours before the doors when an empty hall becomes an event.', use: 'Truss up, stage built, LED wall lit, power run, signage placed, the registration desk set. Nobody sees it; everything depends on it.', useH: 420, state: 0.4 }],
    alts: ['Dictionary-style card. Large violet word: Load-in. Noun. Definition: the hours before the doors when an empty hall becomes an event.'],
  },
  {
    id: 'lexicon-load-in-li', from: 'lexicon-load-in', date: '2027-02-05', platform: 'linkedin', format: 'image', pillar: 'Lexicon',
    title: 'The Lexicon — Load-in (LinkedIn)',
    caption: `Load-in: the hours before the doors when an empty hall becomes an event.

Truss, stage, LED, power, signage, the registration desk. For clients, it is the least visible part of the budget and the one that decides whether the morning runs on time.

Two questions worth asking any events partner: how long is the load-in window at the venue, and what happens if it shrinks?`,
    hashtags: ['#EventProduction', '#LiveEvents', '#EventProfs', '#Backstage', '#PurpleHatEvents'],
    cta: 'Follow for more of The Lexicon.',
  },

  // ===================================================================== W8 · 8–14 Feb · experiential installations
  {
    id: 'worth-the-queue', date: '2027-02-08', platform: 'instagram', format: 'carousel', pillar: 'Craft', crosspost: FB, reel: 6,
    title: 'Worth the queue — five rules for installations',
    series: 'Experiential installations',
    caption: `Last Friday: a floor that answers every step. This week: what makes an installation worth queueing for.

01 One gesture.
02 Answer in under a second.
03 Design for the person watching.
04 Plan the throughput.
05 Let the experience carry the brand.

Touch, step, wave: if it needs instructions, it needs a rethink. Swipe for the rest.`,
    hashtags: tags(H.core, H.exp, '#InteractiveDesign', '#Activation'),
    cta: 'Planning a launch or an expo stand? Talk to us.',
    slides: [
      { t: 'cover', kicker: 'Experiential installations', title: 'Worth|the queue.', tsize: 'd1', art: { name: 'toggles', y: 150, h: 600, o: { cw: 200, k: 0.5, seed: 17, y0: 20, sw: 4 } } },
      { t: 'text', num: '01', title: 'One gesture.', tsize: 'd2', blines: 1, body: 'Touch, step, wave. If it needs instructions, it needs a rethink.', by: 560, art: { name: 'capsule', x: 80, y: 820, w: 560, h: 240, o: { state: 'on', sw: 8 } } },
      { t: 'text', num: '02', title: 'Answer in|under a second.', tsize: 'd2', blines: 2, body: 'People trust what responds instantly. A lag reads as broken.', by: 660, art: { name: 'ripple', x: 0, y: 880, w: 1080, h: 290, o: { n: 16, r: 18, fx: 0.7, w0: 1.6, dw: 0.12 } } },
      { t: 'text', num: '03', title: 'Design for the|person watching.', tsize: 'd2', blines: 2, body: 'Most of an installation’s audience is the queue. Make the waiting part of the show.', by: 660 },
      { t: 'statement', ground: 'blue', kicker: '04', title: 'Plan the|throughput.', tsize: 'd1', y: 330, body: 'How many people a minute? Decide it before you design anything else.', by: 700 },
      { t: 'text', num: '05', title: 'Let the experience|carry the brand.', tsize: 'd3', blines: 2, body: 'The best ones need very little logo to be remembered.', by: 640, art: { name: 'super', x: 0, y: 790, w: 1080, h: 400, o: { scale: 2.5, x: 220, y: 6 } } },
      END('Planning a launch|or a stand? Let’s talk.'),
    ],
    alts: [
      'Cover. A field of large violet toggle switches, half switched on with blue dots. Headline: Worth the queue.',
      '01. One gesture. Touch, step, wave. A single capsule switched on.',
      '02. Answer in under a second. Rings ripple out from a blue dot.',
      '03. Design for the person watching. Most of an installation’s audience is the queue.',
      'Electric blue card. 04. Plan the throughput. Decide how many people a minute before you design anything else.',
      '05. Let the experience carry the brand. A cropped section of the PhE monogram at large scale.',
      'Closing card with the PhE monogram. Planning a launch or a stand? Let’s talk.',
    ],
  },
  {
    id: 'worth-the-queue-li', from: 'worth-the-queue', date: '2027-02-09', platform: 'linkedin', format: 'document', pillar: 'Craft',
    title: 'Worth the queue (LinkedIn document)',
    caption: `Five rules we design experiential installations by, for launches, expos and brand activations.

1. One gesture. If it needs instructions, it needs a rethink.
2. Answer in under a second. A lag reads as broken.
3. Design for the person watching. Most of the audience is the queue.
4. Plan the throughput before the look.
5. Let the experience carry the brand.

If you have a launch or an expo on the 2027 calendar, these are the questions worth asking your agency.`,
    hashtags: ['#ExperientialMarketing', '#BrandActivation', '#Installations', '#EventDesign', '#PurpleHatEvents'],
    cta: 'Message us about your next launch.',
  },
  {
    id: 'cto-sensors', date: '2027-02-03', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view', reel: 6,
    title: 'CTO notes 08 — Sensors, not screens',
    caption: `Sensors, not screens.

When people hear “interactive installation” they picture a large touchscreen. Some of the most engaging ones we can build have no screen to touch at all: a floor that responds to footsteps, a wall that ripples as you walk past, a light that follows a crowd.

Why it works:
• No instructions. Your body is the controller.
• Many people at once, so the queue moves.
• Nothing to wipe down, nothing to crash in front of a guest.

The engineering is in the unglamorous parts: calibrating the sensor to a real room, keeping the response instant, and making it run for ten hours without anyone touching a laptop.

That is the kind of problem I enjoy most. On Friday our Instagram reel sketches one: a floor where every tile is a switch.`,
    hashtags: ['#CreativeTechnology', '#InteractiveDesign', '#ExperientialDesign', '#EventTech', '#PurpleHatEvents'],
    cta: 'What is the best installation you have walked through?',
    slides: [{ t: 'quote', series: 'CTO notes · 08', title: 'Sensors,|not screens.', tsize: 'd1', body: 'A floor that answers footsteps. A wall that ripples as you pass. No instructions, many people at once, nothing to crash in front of a guest.', by: 640 }],
    alts: ['White card. Large headline: Sensors, not screens. A short paragraph on screen-free interactive installations, signed Akash Medishetty, CTO.'],
  },
  {
    id: 'equation', date: '2027-01-30', platform: 'instagram', format: 'single', pillar: 'Brand', crosspost: FB, reel: 5,
    title: 'People + Places = Experiences',
    caption: `People + Places = Experiences.

The only equation we work with. A circle, a capsule, and the moment one steps inside the other. Yesterday’s Dot Study set the three dots loose; this is where they are always heading.`,
    hashtags: tags(H.core, '#EventDesign', '#ExperientialDesign', '#BrandIdentity'),
    cta: '—',
    slides: [{ t: 'eq', series: 'People + Places' }],
    alts: ['Three rows on warm white. A violet circle labelled People, plus a violet capsule labelled Places, equals a capsule with a blue dot switched on, labelled Experiences.'],
  },
  {
    id: 'equation-li', from: 'equation', date: '2027-01-29', platform: 'linkedin', format: 'image', pillar: 'Brand',
    title: 'People + Places = Experiences (LinkedIn)',
    caption: `People + Places = Experiences.

The idea behind our identity, and the first question in every brief we take: who needs to be in the room, which room, and what has to happen for it to switch on?`,
    hashtags: ['#EventDesign', '#BrandIdentity', '#ExperientialDesign', '#Events', '#PurpleHatEvents'],
    cta: '—',
  },

  {
    id: 'incentive-cue', date: '2027-02-13', platform: 'instagram', format: 'carousel', pillar: 'Craft', crosspost: FB, reel: 7,
    title: 'Cue sheet — An incentive trip, from 16 weeks out',
    series: 'Cue sheet',
    caption: `Yesterday’s reel took MICE apart letter by letter. Here is the I, planned properly.

An incentive trip, from sixteen weeks out:

T–16 weeks: objective, group, budget.
T–14: destination shortlist and dates.
T–12: flights blocked, hotel contracted.
T–8: the programme, built around one signature moment.
T–6: names, IDs, rooming list.
T–2: travel documents and the briefing pack.
Day 0: airport desk. Go.

A reward should feel like one from the first message. Slide three is how.`,
    hashtags: tags(H.core, H.mice, '#SalesIncentive', '#CorporateTravel'),
    cta: 'Planning a reward trip for your team? DM us.',
    slides: [
      { t: 'cover', kicker: 'Cue sheet · MICE', title: 'An incentive trip,|from sixteen|weeks out.', tsize: 'd2', art: { name: 'orbit', y: 150, h: 600, o: { n: 8, r0: 60, dr: 50, fx: 0.62 } } },
      { t: 'cue', title: 'Book the reward before the year closes.', rows: [['T–16 wk', 'Objective, group, budget', 'Who qualifies, and why it matters'], ['T–14 wk', 'Destination shortlist and dates'], ['T–12 wk', 'Flights blocked, hotel contracted'], ['T–8 wk', 'Programme: one signature moment'], ['T–6 wk', 'Names, IDs, rooming list'], ['T–2 wk', 'Travel documents, briefing pack'], ['Day 0', 'Airport desk. Go.']], live: 6 },
      { t: 'list', title: 'What makes it feel like a reward.', items: [['No queues on arrival.', 'Rooms assigned and keys ready before the coach pulls in.'], ['One moment they will retell.', 'Not a packed itinerary: one evening designed to be remembered.'], ['Free time that is actually free.', 'Nothing scheduled, nothing to sign in to.']] },
      END('Planning a reward|trip? Let’s talk.'),
    ],
    alts: [
      'Cover. Concentric violet rings with dots orbiting a capsule switched on. Headline: An incentive trip, from sixteen weeks out.',
      'Cue sheet from sixteen weeks out to Day 0: objective, destination, flights and hotel, programme, rooming list, documents. Day 0, airport desk, go, highlighted.',
      'List card: What makes it feel like a reward. No queues on arrival. One moment they will retell. Free time that is actually free.',
      'Closing card with the PhE monogram. Planning a reward trip? Let’s talk.',
    ],
  },
  {
    id: 'incentive-cue-li', from: 'incentive-cue', date: '2027-02-12', platform: 'linkedin', format: 'document', pillar: 'Craft',
    title: 'An incentive trip, from 16 weeks out (LinkedIn document)',
    caption: `For sales and HR leaders: if the reward trip for this financial year is still an idea, this is the sixteen-week plan.

Objective and group → destination and dates → flights and hotel → a programme built around one signature moment → names, IDs and rooming → documents and briefing → airport desk.

What separates a reward from a tiring business trip is rarely the destination. It is no queues on arrival, one evening people retell, and free time that is genuinely free.

MICE is one journey, not five bookings. We plan it as one.`,
    hashtags: ['#MICE', '#IncentiveTravel', '#SalesLeadership', '#CorporateTravel', '#PurpleHatEvents'],
    cta: 'Message us about your incentive programme.',
  },

  // ===================================================================== W9 · 15–21 Feb · websites, apps, registration
  {
    id: 'field-notes-opai', date: '2027-02-15', platform: 'instagram', format: 'carousel', pillar: 'Proof', crosspost: FB, reel: 8,
    title: 'Field notes 03 — OPAI 2025 registration',
    series: 'Field notes · 03',
    caption: `Field notes, No. 03: OPAI 2025.

The 35th Annual Conference of the Oculoplastics Association of India, 19–21 September 2025. Theme: Suryodaya – Learn & Enlighten.

This one is about the desk. From the delegate’s registration on a phone to the badge in their hand: one record, one scan, no retyping.

Swipe for how it flows. And on Friday: four of our rooms, told as the four badges a delegate would have worn.`,
    hashtags: tags(H.core, '#OPAI2025', '#Oculoplastics', '#MedicalConferences', '#EventRegistration', '#EventTech'),
    cta: 'Want a registration desk like this? Talk to us.',
    slides: [
      { t: 'cover', kicker: 'OPAI 2025 · 35th Annual Conference', title: 'From click|to check-in.', tsize: 'd2', photo: { n: 'opai-desk', pos: '55% center', h: 600 } },
      { t: 'text', kicker: 'The event', title: '35th Annual Conference of the Oculoplastics Association of India.', tsize: 'd4', blines: 3, body: '19–21 September 2025. Theme: Suryodaya – Learn & Enlighten. Our focus here: the registration desk.', by: 520, art: { name: 'toggles', x: 0, y: 860, w: 1080, h: 300, o: { cw: 120, k: 0.7, seed: 35, y0: 10 } } },
      { t: 'photo', kicker: 'At the door', title: 'Scan, confirm, badge. The record was already there.', photo: { n: 'opai-scan', pos: '35% center', h: 820 } },
      { t: 'flow', title: 'One record, start to finish.', steps: [['Register', 'On a phone, in a few minutes'], ['Confirm', 'Email with a personal QR code'], ['Arrive', 'Scan at the desk'], ['Badge', 'Printed from the same record'], ['In the room', 'Seated before the first session']] },
      END('Want a desk like|this? Let’s talk.'),
    ],
    alts: [
      'Photo in a capsule frame: the OPAI 2025 registration desk, crew in purple shirts handing lanyards to delegates. Headline: From click to check-in.',
      'Text card: 35th Annual Conference of the Oculoplastics Association of India, 19–21 September 2025, theme Suryodaya, Learn and Enlighten.',
      'Photo: a crew member scans a delegate’s phone with a handheld scanner at the OPAI 2025 desk. Caption: Scan, confirm, badge.',
      'Flow diagram of five capsules, the dot moving further along each one: Register, Confirm, Arrive, Badge, In the room.',
      'Closing card with the PhE monogram. Want a desk like this? Let’s talk.',
    ],
  },
  {
    id: 'field-notes-opai-li', from: 'field-notes-opai', date: '2027-02-16', platform: 'linkedin', format: 'document', pillar: 'Proof',
    title: 'Field notes 03 — OPAI 2025 (LinkedIn document)',
    caption: `Field notes 03: OPAI 2025, the 35th Annual Conference of the Oculoplastics Association of India.

This one is about the registration desk, and the idea that makes it fast: one record from start to finish.

Register on a phone → confirmation with a personal QR code → scan at the desk → badge printed from the same record → in the room before the first session.

No retyping, no second spreadsheet, no “can you spell that again?”. The crew spends their time welcoming people, not searching for them.`,
    hashtags: ['#OPAI2025', '#EventRegistration', '#EventTech', '#MedicalConferences', '#PurpleHatEvents'],
    cta: 'Message us about registration for your conference.',
  },
  {
    id: 'cto-invisible', date: '2027-02-17', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 09 — The best event tech goes unnoticed',
    caption: `The best event technology is the kind no delegate ever notices.

Nobody leaves a conference saying the QR scanner was excellent. They say: “registration was quick”, “the hall was easy to find”, “my certificate was in my inbox the same evening”.

That is the bar I hold our software to. Not features, not dashboards: the absence of friction at the exact moments people are tired, late, or in a queue.

How we test for it:
• We rehearse the desk with real devices and a real list, not a demo.
• We time the slowest delegate, not the average one.
• We watch the first hour on site, and fix what we see before lunch.

Invisible is a lot of work.`,
    hashtags: ['#EventTech', '#UX', '#Conferences', '#EventRegistration', '#PurpleHatEvents'],
    cta: 'What is one piece of event tech you wish worked better?',
    slides: [{ t: 'land', kicker: 'CTO notes · 09', title: 'The best event tech|goes unnoticed.', photo: { n: 'opai-scan', pos: '30% center', shape: 'capL', x: 680, y: 0, w: 520, h: 627 } }],
    alts: ['Warm white card. Headline: The best event tech goes unnoticed. Right: a capsule-shaped photo of a delegate’s QR code being scanned at a registration desk.'],
  },
  {
    id: 'lexicon-abstract', date: '2027-02-20', platform: 'instagram', format: 'single', pillar: 'Lexicon', crosspost: FB,
    title: 'The Lexicon 09 — Abstract',
    caption: `The Lexicon, No. 09: Abstract.

A short summary of research, submitted to a conference in the hope of a slot on the programme: a talk, a poster, a video.

Behind every scientific programme is an abstract system: submission, review, scoring, scheduling, and the email that tells a young researcher they are presenting. We build those too.`,
    hashtags: tags(H.core, '#Abstracts', '#MedicalConferences', '#Research', '#Conferences'),
    cta: 'Follow for the next word.',
    slides: [{ t: 'lexicon', no: '09', word: 'Abstract', cls: 'noun', def: 'A short summary of research, submitted to a conference in the hope of a slot on the programme.', use: 'Submission, review, scoring, scheduling, and the email that tells a young researcher they are presenting. All of it runs on one system.', useH: 400 }],
    alts: ['Dictionary-style card. Large violet word: Abstract. Noun. Definition: a short summary of research, submitted to a conference in the hope of a slot on the programme.'],
  },
  {
    id: 'lexicon-abstract-li', from: 'lexicon-abstract', date: '2027-02-19', platform: 'linkedin', format: 'image', pillar: 'Lexicon',
    title: 'The Lexicon — Abstract (LinkedIn)',
    caption: `Abstract: a short summary of research, submitted to a conference in the hope of a slot on the programme.

For the organising committee, abstracts are one of the heaviest workloads of the year: submission, reviewer allocation, scoring, scheduling, and the notifications.

We build abstract systems that keep all of it in one place, so the scientific committee spends its time on the science.`,
    hashtags: ['#Abstracts', '#MedicalConferences', '#Conferences', '#PCO', '#PurpleHatEvents'],
    cta: 'Message us about your abstract workflow.',
  },

  // ===================================================================== W10 · 22–28 Feb · TG ASICON, branding, Q2
  {
    id: 'field-notes-tgasicon', date: '2027-02-22', platform: 'instagram', format: 'carousel', pillar: 'Proof', crosspost: FB, reel: 8,
    title: 'Field notes 04 — TG ASICON 2026',
    series: 'Field notes · 04',
    caption: `Field notes, No. 04: TG ASICON 2026, the fourth badge from Friday’s logbook reel.

The 12th Annual Conference of the Telangana Association of Surgeons of India, 11–13 September 2026, at the Centenary Convention Centre, ESCI, Gachibowli, Hyderabad.

Its theme was a sentence in two halves: Precision Surgery: Roots in Tradition, Reach for Tomorrow. We carried it through everything we made for it, from the conference website and registration to the badges and the content on the stage screens.

One idea, every touchpoint.`,
    hashtags: tags(H.core, '#TGASICON2026', '#Surgery', '#MedicalConferences', '#ConferenceOrganiser', '#EventBranding'),
    cta: 'Planning your 2027 conference? Talk to us.',
    slides: [
      { t: 'cover', kicker: 'TG ASICON 2026 · 12th Annual Conference', title: 'Roots in tradition.|Reach for tomorrow.', tsize: 'd3', art: { name: 'score', y: 150, h: 620, o: { sw: 26, seed: 30 } } },
      { t: 'text', kicker: 'The event', title: '12th Annual Conference, Telangana Association of Surgeons of India.', tsize: 'd4', blines: 3, body: '11–13 September 2026. Centenary Convention Centre, ESCI, Gachibowli, Hyderabad. Theme: Precision Surgery: Roots in Tradition, Reach for Tomorrow.', by: 520, art: { name: 'net', x: 0, y: 900, w: 1080, h: 260, o: { nx: 10, ny: 3, seed: 41, u: 0.8 } } },
      { t: 'services', title: 'One theme, every touchpoint.', items: [['app', 'Conference website', 'The first venue, months before the first session'], ['ticket', 'Registration', 'From the form to the desk'], ['people', 'Badges', 'Readable by role, at a glance'], ['camera', 'Stage content', 'Screens that carry the theme on the day']], top: 420 },
      { t: 'statement', ground: 'blue', kicker: 'The idea', title: 'A theme is a|sentence. Say it|the same way|everywhere.', tsize: 'd2', y: 300 },
      END('Planning your 2027|conference? Let’s talk.'),
    ],
    alts: [
      'Cover. Rows of bold violet strokes each followed by a dot, some dots blue. Headline: Roots in tradition. Reach for tomorrow. TG ASICON 2026.',
      'Text card: 12th Annual Conference, Telangana Association of Surgeons of India, 11–13 September 2026, Centenary Convention Centre, ESCI, Gachibowli, Hyderabad.',
      'List with icons: conference website, registration, badges, stage content. Headline: One theme, every touchpoint.',
      'Electric blue card. Headline: A theme is a sentence. Say it the same way everywhere.',
      'Closing card with the PhE monogram. Planning your 2027 conference? Let’s talk.',
    ],
  },
  {
    id: 'field-notes-tgasicon-li', from: 'field-notes-tgasicon', date: '2027-02-23', platform: 'linkedin', format: 'document', pillar: 'Proof',
    title: 'Field notes 04 — TG ASICON 2026 (LinkedIn document)',
    caption: `Field notes 04: TG ASICON 2026, the 12th Annual Conference of the Telangana Association of Surgeons of India, ESCI, Gachibowli, Hyderabad, 11–13 September 2026.

The theme was a sentence in two halves, “Roots in Tradition, Reach for Tomorrow”, and our approach was simple: say it the same way everywhere. The conference website, registration, badges and stage content all carried one idea.

When the identity is consistent from the first click to the last slide, delegates feel a conference is well run before anyone has said a word.

Thank you to the organising committee of TG ASICON 2026.`,
    hashtags: ['#TGASICON2026', '#MedicalConferences', '#EventBranding', '#ConferenceOrganiser', '#PurpleHatEvents'],
    cta: 'Message us about your 2027 conference.',
  },
  {
    id: 'cto-committee', date: '2027-02-24', platform: 'linkedin', account: 'akash', format: 'image', pillar: 'Point of view',
    title: 'CTO notes 10 — Build for the committee, too',
    caption: `Build for the organising committee, too.

Conference software is usually designed for delegates. But the people who use it most are the organising committee: doctors and professionals running a conference on top of their day jobs.

What they actually need from us:
• One live view of registrations, without asking anyone for a spreadsheet.
• Abstract review they can do on a phone between patients or meetings.
• Faculty travel status in one place.
• Answers in minutes, from a person, when something looks wrong.

A committee that can see everything makes better decisions, and sleeps better in the final week.

That is the brief for our product work in 2027.`,
    hashtags: ['#EventTech', '#Conferences', '#MedicalConferences', '#ProductDesign', '#PurpleHatEvents'],
    cta: 'Committee members: what would you want on that dashboard?',
    slides: [{ t: 'quote', series: 'CTO notes · 10', title: 'Build for the|organising committee,|too.', tsize: 'd2', body: 'One live view of registrations. Abstract review on a phone. Travel status in one place. A person who answers in minutes.', by: 720 }],
    alts: ['White card. Headline: Build for the organising committee, too. A short list of what committees need, signed Akash Medishetty, CTO.'],
  },
  {
    id: 'services-q2', date: '2027-02-27', platform: 'instagram', format: 'single', pillar: 'Services', crosspost: FB,
    title: 'Seven ways we bring people together — Q2 briefs open',
    caption: `Seven ways we bring people together.

Event Management. Conferences & PCO. MICE. Corporate Events. Experiential Installations. Branding & Design. Websites & Apps.

Q2 is closer than it looks. If you have a conference, an offsite, a launch or an annual day between April and June, now is the right time to talk.`,
    hashtags: tags(H.core, '#EventManagement', '#Conferences', '#MICE', '#CorporateEvents', '#ExperientialDesign'),
    cta: 'DM us or visit purplehatevents.in.',
    slides: [{ t: 'services', series: 'What we do', right: 'Q2 briefs open', title: 'Seven ways we bring|people together.', items: [['calendar', 'Event Management'], ['conference', 'Conferences & PCO'], ['globe', 'MICE'], ['people', 'Corporate Events'], ['toggle', 'Experiential Installations'], ['pen', 'Branding & Design'], ['app', 'Websites & Apps']], top: 400 }],
    alts: ['Services list on warm white with line icons: Event Management, Conferences and PCO, MICE, Corporate Events, Experiential Installations, Branding and Design, Websites and Apps. Headline: Seven ways we bring people together.'],
  },
  {
    id: 'services-q2-li', from: 'services-q2', date: '2027-02-26', platform: 'linkedin', format: 'image', pillar: 'Services',
    title: 'Q2 briefs open (LinkedIn)',
    caption: `Q2 is closer than it looks.

If you have a conference, an offsite, a product launch or an annual day between April and June, the good venues and the good dates are being held now.

Seven services, one crew: Event Management · Conferences & PCO · MICE · Corporate Events · Experiential Installations · Branding & Design · Websites & Apps.

Send us the brief, even if it’s three lines.`,
    hashtags: ['#EventManagement', '#Conferences', '#CorporateEvents', '#MICE', '#PurpleHatEvents', '#Hyderabad'],
    cta: 'Message us or visit purplehatevents.in.',
  },
];

// ======================================================================================= stories (1080×1920)
// sticker: where the native Instagram sticker goes (y range is inside the safe zone 220–1500).
const story = (date, id, pillar, title, s, o = {}) => ({ id, date, platform: 'instagram', format: 'story', pillar, title, ...o, slides: [{ t: 'story', ...s }] });
export const STORIES = [
  // W1 — no reels until 1 Jan: the bridge
  story('2026-12-22', 'st-poll-more-bigger', 'Community', 'Poll — more events or bigger ones?', { kicker: 'Poll · 2027', title: 'Next year, will|you run more|events, or|bigger ones?', tsize: 'd2', y: 300, art: { name: 'toggles', y: 1500, h: 420, o: { cw: 170, k: 0.4, seed: 2 } } },
    { sticker: { type: 'poll', y: [1000, 1260], options: ['More', 'Bigger'] }, alt: 'Story: Next year, will you run more events, or bigger ones? Poll.' }),
  story('2026-12-24', 'st-reels-coming', 'Reel support', 'Coming 1 January: a reel every Friday', { kicker: 'From 1 January', title: 'A new reel,|every Friday.', tsize: 'd2', y: 300, art: { name: 'score', y: 760, h: 1160, o: { sw: 30, seed: 52 } } },
    { reel: 1, sticker: { type: 'reminder', y: [560, 700], options: ['Optional: add a “Notify me” reminder for 1 Jan if the reel is scheduled'] }, alt: 'Story: From 1 January, a new reel every Friday. Rows of strokes and dots like a score.' }),
  story('2026-12-25', 'st-christmas', 'Moments', 'Merry Christmas', { kicker: 'Merry Christmas', title: 'All lights|on.', tsize: 'xl', y: 940, art: { name: 'toggles', y: 140, h: 760, o: { cw: 170, all: true, seed: 25 } } },
    { alt: 'Story: a field of capsule switches, every one switched on with a blue dot. Text: Merry Christmas. All lights on.' }),
  story('2026-12-26', 'st-share-lexicon-01', 'Lexicon', 'Share — The Lexicon 01', { kicker: 'New series', title: 'The Lexicon.|One event word|at a time.', tsize: 'd2', y: 300, card: 'lexicon-run-of-show' },
    { sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: The Lexicon, one event word at a time, with the Run of show card below.' }),
  story('2026-12-27', 'st-quiz-pco', 'Community', 'Quiz — what does PCO stand for?', { kicker: 'Quiz', title: 'What does|PCO stand for?', tsize: 'd2', y: 300, art: { name: 'score', y: 1500, h: 420, o: { sw: 18, seed: 3 } } },
    { reel: 2, sticker: { type: 'quiz', y: [800, 1250], options: ['Professional Conference Organiser (correct)', 'Programme Coordination Office', 'Public Conference Operator'] }, alt: 'Story quiz: What does PCO stand for?' }),
  // W2
  story('2026-12-28', 'st-share-seven-cues', 'Craft', 'Share — Seven cues for 2027', { kicker: 'New post', title: 'Seven cues|for 2027.', tsize: 'd2', y: 300, card: 'seven-cues-2027' },
    { sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: Seven cues for 2027, with the carousel cover below.' }),
  story('2026-12-30', 'st-poll-headache', 'Community', 'Poll — the queue or the Wi-Fi?', { kicker: 'Poll', title: 'The bigger|event headache?', tsize: 'd2', y: 300, art: { name: 'lanes', y: 1500, h: 420, o: { lh: 56, seed: 30 } } },
    { sticker: { type: 'poll', y: [800, 1060], options: ['The queue', 'The Wi-Fi'] }, alt: 'Story poll: The bigger event headache? The queue or the Wi-Fi.' }),
  story('2026-12-31', 'st-countdown-2027', 'Moments', 'Countdown to 2027', { kicker: '31 December', title: 'Standing by|for 2027.', tsize: 'd1', y: 300, art: { name: 'cue', y: 1060, h: 860, o: { r: 60, n: 7, on: false, fy: 0.42 } } },
    { reel: 1, sticker: { type: 'countdown', y: [760, 1000], options: ['Countdown: “2027”, ends 1 Jan 2027 00:00'] }, alt: 'Story: Standing by for 2027. An unlit cue light inside rings, with a countdown sticker.' }),
  story('2027-01-01', 'st-reel-1', 'Reel support', 'Reel 1 share — 2027. Standby… GO.', { kicker: 'Happy New Year · New reel', title: 'And… go.', tsize: 'xl', y: 300, ground: 'blue', art: { name: 'lanes', y: 900, h: 1020, o: { lh: 70, seed: 27 } } },
    { reel: 1, sticker: { type: 'link', y: [700, 820], options: ['Share the reel / link sticker to it'] }, alt: 'Electric blue story. Happy New Year, new reel. And… go. Lanes of white capsules and dots below.' }),
  story('2027-01-03', 'st-question-2027', 'Community', 'Question box — what are you planning in 2027?', { kicker: 'Ask us', title: 'What are you|planning|in 2027?', tsize: 'd2', y: 300, art: { name: 'net', y: 1480, h: 440, o: { nx: 7, ny: 3, seed: 5 } } },
    { sticker: { type: 'question', y: [900, 1300], options: ['Question box: “Tell us about it”'] }, alt: 'Story with a question box: What are you planning in 2027?' }),
  // W3
  story('2027-01-04', 'st-share-mbse', 'Proof', 'Share — Field notes 01 MBSE', { kicker: 'Field notes · 01', title: 'MBSE Summit 2025,|from the desk.', tsize: 'd3', y: 300, photo: { n: 'mbse-crew', y: 600, h: 700, pos: 'center 40%' } },
    { sticker: { type: 'link', y: [1300, 1390], options: ['Tap the post'] }, alt: 'Story: photo of the MBSE Summit 2025 registration crew at their desk. Field notes 01.' }),
  story('2027-01-05', 'st-quiz-badge', 'Community', 'Quiz — the green badge', { kicker: 'Quiz · Field notes', title: 'At MBSE Summit|2025, the green|badge was for…', tsize: 'd3', y: 300, photo: { n: 'mbse-laminates', x: 90, y: 720, w: 900, h: 260, pos: 'center 30%', shape: 'capsule' } },
    { sticker: { type: 'quiz', y: [1020, 1340], options: ['Speakers (correct)', 'Delegates', 'Organising committee'] }, caption: 'Check against the badge photo before posting: the green tab reads SPEAKER.', alt: 'Story quiz with a photo of colour-coded badges: At MBSE Summit 2025, the green badge was for?' }),
  story('2027-01-06', 'st-share-lexicon-pco', 'Lexicon', 'Share — The Lexicon 02 PCO + quiz answer', { kicker: 'Answer: Speakers · New post', title: 'Green meant|speaker. Now:|what’s a PCO?', tsize: 'd2', y: 300, card: 'lexicon-pco', cardY: 980, cardW: 560 },
    { reel: 2, sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: Green meant speaker. Now, what’s a PCO? With the PCO lexicon card.' }),
  story('2027-01-08', 'st-reel-2', 'Reel support', 'Reel 2 share — What does a PCO actually do?', { kicker: 'New reel · Anatomy · Fig. 01', title: 'A PCO, taken|apart layer|by layer.', tsize: 'd2', y: 300, ground: 'white', art: { name: 'orbit', y: 1000, h: 920, o: { n: 8, r0: 70, dr: 52, bg: '#FFFFFF' } } },
    { reel: 2, sticker: { type: 'link', y: [820, 940], options: ['Share the reel / link sticker to it'] }, alt: 'Story: New reel, Anatomy, figure 01. A PCO, taken apart layer by layer. Rings and dots orbit a capsule.' }),
  // W4
  story('2027-01-11', 'st-share-pco-timeline', 'Craft', 'Share — A conference from 12 months out', { kicker: 'Cue sheet', title: 'Twelve months,|one page.', tsize: 'd2', y: 300, card: 'pco-timeline', cardSlide: 1 },
    { reel: 2, sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: Twelve months, one page, with the conference cue sheet below.' }),
  story('2027-01-13', 'st-poll-kites', 'Moments', 'Poll — kites or muggulu?', { kicker: 'Poll · Sankranti week', title: 'Kites on the|terrace, or|muggulu at|the door?', tsize: 'd2', y: 300, art: { name: 'muggu', x: 290, y: 1460, w: 500, h: 460, o: { n: 5 } } },
    { reel: 3, sticker: { type: 'poll', y: [1000, 1260], options: ['Kites', 'Muggulu'] }, alt: 'Story poll: Kites on the terrace, or muggulu at the door?' }),
  story('2027-01-14', 'st-bhogi', 'Moments', 'Bhogi — share the muggu post', { kicker: 'Happy Bhogi', title: 'Every muggu|starts with dots.', tsize: 'd2', y: 300, art: { name: 'muggu', x: 90, y: 620, w: 900, h: 700, o: { n: 9 } } },
    { reel: 3, sticker: { type: 'link', y: [1300, 1390], options: ['Tap the post'] }, alt: 'Story: Happy Bhogi. Every muggu starts with dots. A large muggu of capsule loops around a grid of dots.' }),
  story('2027-01-15', 'st-reel-3', 'Reel support', 'Reel 3 share — Sankranti: everyone looks up', { kicker: 'Happy Sankranti · New reel', title: 'Yesterday we|looked down.|Today, up.', tsize: 'd2', y: 300, ground: 'white', art: { name: 'net', y: 1000, h: 920, o: { nx: 6, ny: 6, seed: 15, bg: '#FFFFFF' } } },
    { reel: 3, sticker: { type: 'link', y: [820, 940], options: ['Share the reel / link sticker to it'] }, alt: 'Story: Happy Sankranti, new reel. Yesterday we looked down. Today, up. A constellation of dots and capsules.' }),
  // W5
  story('2027-01-18', 'st-share-annual-day', 'Craft', 'Share — Annual day from 12 weeks out', { kicker: 'Cue sheet · Corporate', title: 'Annual day in|April? It starts|this week.', tsize: 'd2', y: 300, card: 'annual-day-cue', cardSlide: 1 },
    { sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: Annual day in April? It starts this week. Cue sheet card below.' }),
  story('2027-01-20', 'st-poll-offsite', 'Community', 'Poll — offsite in the city or out of town?', { kicker: 'Poll · Offsites', title: 'Your next|offsite: in the|city, or out|of town?', tsize: 'd2', y: 300, art: { name: 'orbit', y: 1460, h: 460, o: { n: 6, r0: 50, dr: 40, fy: 0.6 } } },
    { sticker: { type: 'poll', y: [1060, 1320], options: ['In the city', 'Out of town'] }, alt: 'Story poll: Your next offsite, in the city or out of town?' }),
  story('2027-01-22', 'st-reel-4', 'Reel support', 'Reel 4 share — Doors', { kicker: 'New reel · Show call', title: 'Ten seconds|before doors.', tsize: 'd2', y: 300, ground: 'blue', art: { name: 'lanes', y: 760, h: 1160, o: { lh: 64, seed: 51 } } },
    { reel: 4, sticker: { type: 'link', y: [600, 700], options: ['Share the reel / link sticker to it'] }, alt: 'Electric blue story: New reel, show call. Ten seconds before doors.' }),
  story('2027-01-24', 'st-question-offsite', 'Community', 'Question box — what should an offsite fix?', { kicker: 'Ask us', title: 'What should|your team’s|offsite fix?', tsize: 'd2', y: 300, card: 'offsite-not-outing', cardY: 1000, cardW: 520 },
    { sticker: { type: 'question', y: [760, 960], options: ['Question box: “One line is enough”'] }, alt: 'Story with a question box: What should your team’s offsite fix? The offsite vs outing card below.' }),
  // W6
  story('2027-01-25', 'st-share-control-room', 'Lexicon', 'Share — Five words from the control room', { kicker: 'The Lexicon', title: 'The words|behind Friday’s|call.', tsize: 'd2', y: 300, card: 'control-room-words', cardSlide: 2 },
    { reel: 4, sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: The words behind Friday’s call, with the Go lexicon card below.' }),
  story('2027-01-26', 'st-republic-day', 'Moments', 'Happy Republic Day', { kicker: 'Happy Republic Day', title: 'Many voices.|One republic.', tsize: 'd2', y: 300, ground: 'white', art: { name: 'net', y: 620, h: 900, o: { nx: 7, ny: 9, seed: 126, bg: '#FFFFFF' } } },
    { alt: 'Story: Happy Republic Day. Many voices. One republic. A constellation of dots and capsules.' }),
  story('2027-01-27', 'st-quiz-standby', 'Community', 'Quiz — after Standby comes…', { kicker: 'Quiz · Control room', title: 'In a show call,|what comes after|“Standby”?', tsize: 'd3', y: 300, art: { name: 'cue', y: 1460, h: 460, o: { r: 34, n: 5, on: false } } },
    { reel: 4, sticker: { type: 'quiz', y: [780, 1200], options: ['Go (correct)', 'Action', 'Ready'] }, alt: 'Story quiz: In a show call, what comes after Standby?' }),
  story('2027-01-28', 'st-answer-go', 'Community', 'Quiz answer — Go.', { kicker: 'Answer', title: 'Go.', tsize: 'xl', y: 300, ground: 'blue', body: 'Said once, on the beat, by one voice. The room changes; the audience never hears it.', by: 620, art: { name: 'lanes', y: 1100, h: 820, o: { lh: 60, seed: 31 } } },
    { alt: 'Electric blue story. Answer: Go. Said once, on the beat, by one voice.' }),
  story('2027-01-29', 'st-reel-5', 'Reel support', 'Reel 5 share — Dot Study 01: Staircase', { kicker: 'New reel · Dot Study 01', title: 'Watch it|twice.', tsize: 'xl', y: 300, art: { name: 'score', y: 900, h: 1020, o: { sw: 34, seed: 29 } } },
    { reel: 5, sticker: { type: 'link', y: [700, 820], options: ['Share the reel / link sticker to it'] }, alt: 'Story: New reel, Dot Study 01. Watch it twice. Rows of strokes and dots.' }),
  // W7
  story('2027-02-01', 'st-share-anmpicon', 'Proof', 'Share — Field notes 02 ANMPICON', { kicker: 'Field notes · 02', title: 'The welcome is|the first session.', tsize: 'd3', y: 300, photo: { n: 'anmpicon-letters', y: 600, h: 700, pos: 'center 62%' } },
    { sticker: { type: 'link', y: [1300, 1390], options: ['Tap the post'] }, alt: 'Story: photo of the ANMPICON 2025 entrance letters. The welcome is the first session.' }),
  story('2027-02-03', 'st-poll-app', 'Community', 'Poll — app or link?', { kicker: 'Poll · Conferences', title: 'Conference|programme: an|app, or just|a link?', tsize: 'd2', y: 300, art: { name: 'score', y: 1480, h: 440, o: { sw: 20, seed: 33 } } },
    { sticker: { type: 'poll', y: [1060, 1320], options: ['An app', 'Just a link'] }, alt: 'Story poll: Conference programme, an app or just a link?' }),
  story('2027-02-05', 'st-reel-6', 'Reel support', 'Reel 6 share — The floor that answers', { kicker: 'New reel · Lab', title: 'What if the|floor answered|every step?', tsize: 'd2', y: 300, art: { name: 'toggles', y: 900, h: 1020, o: { cw: 200, k: 0.45, seed: 40 } } },
    { reel: 6, sticker: { type: 'link', y: [720, 840], options: ['Share the reel / link sticker to it'] }, alt: 'Story: New reel, Lab. What if the floor answered every step? A field of capsule switches.' }),
  story('2027-02-06', 'st-quiz-mice', 'Community', 'Quiz — the C in MICE', { kicker: 'Quiz · Before Friday’s reel', title: 'In MICE, what|does the C|stand for?', tsize: 'd2', y: 300, art: { name: 'toggles', y: 1480, h: 440, o: { cw: 150, k: 0.5, seed: 60 } } },
    { reel: 7, sticker: { type: 'quiz', y: [900, 1320], options: ['Conferences (correct)', 'Corporate', 'Catering'] }, alt: 'Story quiz: In MICE, what does the C stand for?' }),
  // W8
  story('2027-02-08', 'st-share-queue', 'Craft', 'Share — Worth the queue', { kicker: 'After Friday’s floor', title: 'Worth|the queue.', tsize: 'd1', y: 300, card: 'worth-the-queue' },
    { reel: 6, sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: Worth the queue, with the carousel cover below.' }),
  story('2027-02-09', 'st-ramzan', 'Moments', 'Ramzan Mubarak (first day of Ramzan, moon-dependent)', { kicker: 'Ramzan Mubarak', title: 'To long|evenings and|shared tables.', tsize: 'd2', y: 300, art: { name: 'lamps', y: 900, h: 1020 } },
    { caption: 'Post on the first day of Ramzan (expected about 8–9 Feb 2027; confirm on the moon sighting). The Ramzan Nights reel runs 5 Mar.', alt: 'Story: Ramzan Mubarak. To long evenings and shared tables. Strings of violet and blue dot-lamps hang across the lower half.' }),
  story('2027-02-10', 'st-poll-play-watch', 'Community', 'Poll — play first or watch first?', { kicker: 'Poll · Installations', title: 'At an|installation, do|you play first, or|watch first?', tsize: 'd2', y: 300, art: { name: 'ripple', y: 1460, h: 460, o: { n: 14, r: 20, fx: 0.5, w0: 1.6, dw: 0.12 } } },
    { sticker: { type: 'poll', y: [1060, 1320], options: ['Play first', 'Watch first'] }, alt: 'Story poll: At an installation, do you play first or watch first?' }),
  story('2027-02-12', 'st-reel-7', 'Reel support', 'Reel 7 share — MICE, letter by letter (+ quiz answer)', { kicker: 'Answer: Conferences · New reel', title: 'M. I. C. E.|Four letters,|opened up.', tsize: 'd2', y: 300, ground: 'white', art: { name: 'super', y: 1000, h: 920, o: { scale: 3.6, x: -120, y: 120 } } },
    { reel: 7, sticker: { type: 'link', y: [820, 940], options: ['Share the reel / link sticker to it'] }, alt: 'Story: Answer, Conferences. New reel: M. I. C. E. Four letters, opened up. The PhE monogram at large scale below.' }),
  story('2027-02-13', 'st-share-incentive', 'Craft', 'Share — An incentive trip from 16 weeks out', { kicker: 'Cue sheet · MICE', title: 'The I in MICE,|planned properly.', tsize: 'd2', y: 300, card: 'incentive-cue', cardSlide: 1 },
    { reel: 7, sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: The I in MICE, planned properly, with the incentive trip cue sheet.' }),
  // W9
  story('2027-02-15', 'st-share-opai', 'Proof', 'Share — Field notes 03 OPAI', { kicker: 'Field notes · 03', title: 'From click|to check-in.', tsize: 'd2', y: 300, photo: { n: 'opai-scan', y: 640, h: 660, pos: '30% center' } },
    { reel: 8, sticker: { type: 'link', y: [1300, 1390], options: ['Tap the post'] }, alt: 'Story: photo of a delegate’s QR code being scanned at OPAI 2025. From click to check-in.' }),
  story('2027-02-17', 'st-poll-qr', 'Community', 'Poll — QR on phone or printed?', { kicker: 'Poll · Registration', title: 'Checking in:|QR on your|phone, or|printed?', tsize: 'd2', y: 300, art: { name: 'halftone', y: 1460, h: 460, o: { st: 20, ch: 220, cw: 760 } } },
    { sticker: { type: 'poll', y: [1060, 1320], options: ['On my phone', 'Printed'] }, alt: 'Story poll: Checking in, QR on your phone or printed?' }),
  story('2027-02-19', 'st-reel-8', 'Reel support', 'Reel 8 share — Logbook: four badges', { kicker: 'New reel · Field notes', title: 'Four rooms,|four badges.', tsize: 'd2', y: 300, photo: { n: 'mbse-laminates', x: 90, y: 600, w: 900, h: 640, pos: 'center 45%', shape: 'capsule' } },
    { reel: 8, sticker: { type: 'link', y: [1300, 1390], options: ['Share the reel / link sticker to it'] }, alt: 'Story: New reel, field notes. Four rooms, four badges. A rounded photo of conference badges and a lanyard.' }),
  story('2027-02-20', 'st-share-abstract', 'Lexicon', 'Share — The Lexicon 09 Abstract', { kicker: 'The Lexicon · 09', title: 'For everyone|presenting this|season.', tsize: 'd2', y: 300, card: 'lexicon-abstract' },
    { sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: For everyone presenting this season, with the Abstract lexicon card.' }),
  // W10
  story('2027-02-22', 'st-share-tgasicon', 'Proof', 'Share — Field notes 04 TG ASICON', { kicker: 'Field notes · 04', title: 'The fourth|badge, opened.', tsize: 'd2', y: 300, card: 'field-notes-tgasicon' },
    { reel: 8, sticker: { type: 'link', y: [1250, 1340], options: ['Tap the post'] }, alt: 'Story: The fourth badge, opened, with the TG ASICON 2026 field notes cover.' }),
  story('2027-02-24', 'st-poll-q2', 'Community', 'Poll — planning Q2 already?', { kicker: 'Poll · Q2', title: 'Planning an|event for April|to June yet?', tsize: 'd2', y: 300, art: { name: 'toggles', y: 1480, h: 440, o: { cw: 150, k: 0.75, seed: 70 } } },
    { sticker: { type: 'poll', y: [1060, 1320], options: ['Already on it', 'Not yet'] }, alt: 'Story poll: Planning an event for April to June yet?' }),
  story('2027-02-26', 'st-reel-9', 'Reel support', 'Reel 9 share — Dot Study 02: Orbit', { kicker: 'New reel · Dot Study 02', title: 'Round and|round, then in.', tsize: 'd2', y: 300, art: { name: 'orbit', y: 700, h: 1220, o: { n: 10, r0: 80, dr: 50 } } },
    { reel: 9, sticker: { type: 'link', y: [560, 660], options: ['Share the reel / link sticker to it'] }, alt: 'Story: New reel, Dot Study 02. Round and round, then in. Rings and dots orbit a capsule.' }),
  story('2027-02-28', 'st-question-ama', 'Community', 'Question box — ask us anything', { kicker: 'Ask us anything', title: 'Your next|event, our|honest answer.', tsize: 'd2', y: 300, card: 'services-q2', cardY: 1000, cardW: 520 },
    { sticker: { type: 'question', y: [760, 960], options: ['Question box: “Ask about your event”'] }, alt: 'Story with a question box: Your next event, our honest answer. The services card below.' }),
];
