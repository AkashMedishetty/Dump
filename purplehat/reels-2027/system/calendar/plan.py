"""PurpleHat Events (PhE): 2027 Instagram reel programme. SOURCE OF TRUTH for the calendar.

    python3 system/calendar/plan.py        -> calendar.json, CALENDAR.md, CALENDAR.html (in reels-2027/)

Edit this file, not the outputs. One reel every Friday (52 Fridays, 1 Jan to 24 Dec 2027; 31 Dec is a bonus slot).
Render specs live in specs/wNN.json (weeks 1-9 hand-tuned; weeks 10-52 written by gen_specs.py, which never
overwrites an existing spec). This file reads them for duration, ground and render status.
"""
import json, os, datetime as dt, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SITE = 'purplehatevents.in'  # TO CONFIRM with the client

PILLARS = {
    'anatomy': dict(name='Anatomy', short='ANATOMY', template='anatomy', ground='White #FFFFFF',
        role='Service explainers. One service per reel, drawn as an exploded figure (Fig. 01-07) built only from the '
             "brand's strokes, pills and dots, with numbered callouts. Teaches what we do; saves well.",
        sound='Measured: marimba arpeggio, soft kick, a click on every callout. 120 bpm.'),
    'showcall': dict(name='Show Call', short='SHOW CALL', template='showcall', ground='Warm White #F4F1EB (the paper cue sheet)',
        role='Behind the scenes, told the way a stage manager calls a show: clocks, cue rows, STANDBY -> GO. '
             'The craft clients never see. Code-rendered cue sheets; some weeks use load-in footage.',
        sound='Sub pulse, clock tick, a clean cue tone on every GO, chord hit at the end.'),
    'dots': dict(name='Dot Studies', short='DOT STUDY', template='dotstudy', ground='White / Electric Blue',
        role='10-15 s seamless loops: the three dots of the mark doing one physical thing, landing on the beat. '
             'Pure brand, replayable, the series that teaches the audience our animation device.',
        sound='Every contact is a pitched mallet note; nothing else but a little room.'),
    'lab': dict(name='Lab', short='LAB', template='lab', ground='Electric Blue / White',
        role='Event tech and installation studies: interactive floors, walls, networking and wayfinding, shown as '
             'clean simulations (labelled "concept study") until real builds can be filmed.',
        sound='Glassy plucks for every trigger, airy pad, ripple tones.'),
    'field': dict(name='Field Notes', short='FIELD NOTES', template='logbook', ground='Warm White',
        role='Proof from real events only: OPAI 2025, MBSE Summit 2025, ANMPICON 2025, TG ASICON 2026. '
             'Mostly needs footage from the events; the code-rendered "Logbook" format uses names, places and dates only.',
        sound='Felt piano chords, badge-printer and lanyard foley.'),
    'moments': dict(name='Moments', short='MOMENTS', template='moment', ground='Warm White / Electric Blue / White',
        role="Hyderabad's calendar: New Year, Sankranti, Ramzan, Holi, Ugadi, conference season, monsoon, Bonalu, "
             'Bathukamma, Diwali, year end. Greetings told with the brand device, never clip-art.',
        sound='Warm bells and vibraphone; slower, more air.'),
}

BASE_TAGS = ['#PurpleHatEvents', '#HyderabadEvents', '#EventProfs']
PTAGS = {
    'anatomy': ['#EventManagement', '#EventPlanning', '#MotionDesign'],
    'showcall': ['#BehindTheScenes', '#StageManagement', '#EventProduction'],
    'dots': ['#MotionDesign', '#LoopAnimation', '#BrandIdentity'],
    'lab': ['#ExperientialDesign', '#InteractiveInstallation', '#EventTech'],
    'field': ['#Conferences', '#EventProduction', '#Hyderabad'],
    'moments': ['#Hyderabad', '#Telangana'],
}
CTA = {
    'follow': 'Follow for a new cue every Friday.',
    'brief': 'Planning something for 2027? DM us "CUE" or write via the link in bio.',
    'save': 'Save this for your next event brief.',
    'share': 'Send this to the person who runs your events.',
    'site': f'More at {SITE} (link in bio).',
}

# production: 'code' = code-rendered from a spec; 'footage' = needs footage from events (shot list attached)
W = []
def wk(n, pillar, series, title, production, hook, concept, beats, text, caption, cta, tags=(), fmt='', template=None,
       moment=None, shots=None, notes='', status=None):
    W.append(dict(week=n, pillar=pillar, series=series, title=title, production=production, hook=hook, concept=concept,
                  beats=beats, text=text, caption=caption, cta=cta, tags=list(tags), fmt=fmt, template=template,
                  moment=moment, shots=shots, notes=notes, status=status))

# ======================================================================================== JANUARY
wk(1, 'moments', 'Moments', '2027. Standby... GO.', 'code',
   'Warm White, silence; one Electric Blue cue dot blinks twice beside "STANDBY · 2027".',
   'The year opens the way every show opens: on a call. GO drops the cue dot; each bounce stamps a digit of 2027 '
   'at full width. The digits clear into three dots that land as the PhE mark. Sets up the 52-week series.',
   [('0.0', 'Cue dot blinks on the beat; label STANDBY · 2027.', 'Two soft cue ticks, room tone.'),
    ('1.7', 'Label snaps to GO; the dot falls.', 'Cue tone; air.'),
    ('2.1-4.4', 'Four bounces; each contact stamps one digit, 2 · 0 · 2 · 7, edge to edge.', 'Four mallet hits rising D-F#-A-D, kick under each.'),
    ('4.4-8.0', 'Digits hold; one stroke underlines them; line: "Fifty-two Fridays. Every one called."', 'Vibraphone chord; shaker.'),
    ('8.0-10.0', 'The digits collapse into three dots that hop into place.', 'Three hops, xylophone.'),
    ('10.0-15.0', 'The mark draws from its dots; lockup; tagline. Hold.', 'Harp strokes, bell, tail.')],
   ['STANDBY · 2027', 'GO', '2027', 'Fifty-two Fridays. Every one called.', 'Events for a more connected tomorrow.'],
   'Standby... GO. 2027 starts the way every show does: on a call.\n\nHere is to a year of rooms worth gathering in. '
   'Happy New Year from PurpleHat Events, Hyderabad.',
   CTA['follow'], ['#HappyNewYear2027', '#NewYear'], 'Warm White. 15 s. Loop-safe end.', 'moment/year',
   moment='New Year (1 Jan, fixed)')

wk(2, 'anatomy', 'Anatomy · Fig. 01', 'Conferences & PCO', 'code',
   '"What a PCO actually does" in huge type; the full stop is a blue dot that drops.',
   'A plenary hall seen from above, built from the brand shapes (stage pill, rows of delegate dots). '
   'It explodes into five layers, each a numbered callout: what a Professional Conference Organiser runs.',
   [('0.0', 'Question in two lines; the blue dot drops as the full stop.', 'Tick + low thump.'),
    ('1.6-4.0', 'Plan view of the hall assembles: stage pill, screens, rows of dots fill on 16ths.', 'Marimba arpeggio, clicks per row.'),
    ('4.0-15.0', 'Camera travels down the figure; five callouts land on the beat: 01 Programme & abstracts, '
                 '02 Registration & badging, 03 Hall, stage & AV, 04 Speakers & sessions, 05 Delegate journey.', 'Kick on 1, click on each callout.'),
    ('15.0-18.0', 'Pull back: the whole figure, title "Conferences & PCO — Fig. 01 / 07".', 'Chord.'),
    ('18.0-21.0', 'End card: mark drops in, PurpleHat Events.', 'Three dot landings.')],
   ['What a PCO actually does.', '01 Programme & abstracts', '02 Registration & badging', '03 Hall, stage & AV',
    '04 Speakers & sessions', '05 Delegate journey', 'Conferences & PCO · Fig. 01 / 07'],
   'PCO = Professional Conference Organiser. One partner for the whole conference: the programme, the delegates, '
   'the hall and everything between.\n\nFig. 01 of 07: the services of PurpleHat Events, drawn one at a time.',
   CTA['save'], ['#Conferences', '#PCO', '#MedicalConferences'], 'White. ~21 s.', 'anatomy/plenary')

wk(3, 'moments', 'Moments', 'Sankranti: everyone looks up', 'code',
   'Electric Blue sky; three Warm White strings whip up from the bottom edge.',
   'Sankranti week in Hyderabad is the one time the whole city looks up. Three flat diamond kites with dot tails fly on '
   'round-capped strings, dance, one string is cut, and the free kite drifts down, lands and opens the end card.',
   [('0.0', 'Strings shoot up; the three dots climb on them.', 'Wind, plucked strings.'),
    ('2.0-7.0', 'Kites sway and loop; "Sankranti week." then "Everyone looks up."', 'Bells, light groove.'),
    ('7.0-9.5', 'Two strings cross; one is cut; the dot floats free.', 'Snap, a falling glide.'),
    ('9.5-12.5', 'It drifts down and lands; the end card opens from that point.', 'Landing bell.'),
    ('12.5-15.0', '"Happy Sankranti, Hyderabad." + logo.', 'Chord, tail.')],
   ['Sankranti week.', 'Everyone looks up.', 'Happy Sankranti, Hyderabad.'],
   'Bhogi, Sankranti, Kanuma: the week the whole city looks up.\n\nHappy Sankranti from PurpleHat Events.',
   CTA['follow'], ['#Sankranti', '#MakarSankranti', '#KiteFestival'], 'Electric Blue. 15 s.', 'moment/kites',
   moment='Bhogi / Sankranti / Kanuma, about 13-15 Jan 2027 (confirm exact dates)')

wk(4, 'showcall', 'Show Call · 01', 'Doors', 'code',
   'A clock reads 19:29:50 with a blinking blue cue light: STANDBY.',
   'The last ten seconds before doors, called the way a stage manager calls them. The reel runs in real time: '
   'five cue rows go STANDBY -> GO on the beat; each GO switches its capsule on. At 19:30:00 the doors open.',
   [('0.0', 'Clock 19:29:50, cue light blinking; "STANDBY".', 'Sub pulse, clock tick.'),
    ('1.5-11.5', 'Cue list: Q1 House to half, Q2 Walk-in music out, Q3 LED wall: opener, Q4 Presenter mic live, '
                 'Q5 Doors. Each goes GO on a downbeat; the playhead dot moves down.', 'Tick per second, cue tone per GO.'),
    ('11.5-14.0', '19:30:00, every capsule on; "Doors." in huge type.', 'Hit + chord.'),
    ('14.0-20.0', '"You will never hear the call." then the mark.', 'Tail.')],
   ['19:29:50', 'STANDBY', 'Q1 House to half', 'Q2 Walk-in music out', 'Q3 LED wall: opener', 'Q4 Presenter mic live',
    'Q5 Doors', 'GO', 'Doors.', 'You will never hear the call.'],
   'Ten seconds before doors, in real time. Somebody calls every one of these cues, so that you never hear them.\n\n'
   'Show Call: how a PurpleHat show is run, one cue at a time.',
   CTA['follow'], ['#ShowCaller'], 'Warm White (paper cue sheet). ~20 s.', 'showcall')

wk(5, 'dots', 'Dot Study · 01', 'Staircase', 'code',
   'A blue dot falls into frame and hits the first step on the downbeat.',
   'A staircase of violet capsules. The three dots bounce down it one beat apart, each contact a note, and the '
   'last step hands them back to the top. A seamless loop: watch it twice.',
   [('0.0', 'First dot lands on the top capsule.', 'Mallet note.'),
    ('0.0-12.0', 'Three dots bounce step to step, offset by a beat; a melody falls with them. Small label "Dot Study 01 · Staircase".', 'One note per contact, D major.'),
    ('12.0', 'Last frame matches the first.', 'Loop.')],
   ['Dot Study 01', 'Staircase'],
   'Dot Study 01. The three dots of our mark are its animation device: they drop, bounce and land on the beat.\n\n'
   'Sound on. Watch it twice.',
   CTA['follow'], [], 'White. 12 s seamless loop.', 'dotstudy/staircase')

# ======================================================================================== FEBRUARY
wk(6, 'lab', 'Lab · 01', 'The floor that answers', 'code',
   'An isometric floor of capsule switches on Electric Blue; one dot steps in and the tile under it switches ON.',
   'Concept study of an interactive floor: every tile is a capsule switch. Visitors (dots) walk; tiles switch on '
   'under them and ripple outwards; when two paths cross, the floor draws a line between them. Callouts: '
   'Sense, Think, Answer.',
   [('0.0', 'First step switches the first tile on.', 'Glass pluck.'),
    ('1.5-8.0', 'More visitors; trails of ON tiles; ripples. "Every step is an input."', 'Plucks per tile, airy pad.'),
    ('8.0-14.0', 'Callouts: 01 Sense (depth camera), 02 Think (tracking software), 03 Answer (light, sound, projection).', 'Clicks.'),
    ('14.0-17.0', 'Two paths meet: a line joins them, all tiles pulse once. "People + places = experiences."', 'Chord swell.'),
    ('17.0-20.0', 'End card: Experiential Installations.', 'Landings.')],
   ['Every step is an input.', '01 Sense', '02 Think', '03 Answer', 'People + places = experiences.', 'Concept study'],
   'Lab 01: a floor that answers. Each tile is a switch; every visitor is an input; the room responds.\n\n'
   'A concept study from our Experiential Installations team.',
   CTA['brief'], ['#InteractiveFloor', '#Projection'], 'Electric Blue. ~20 s. Labelled "Concept study".', 'lab/floor')

wk(7, 'anatomy', 'Anatomy · Fig. 02', 'MICE, letter by letter', 'code',
   'Four huge letters M I C E slam in on four beats.',
   'MICE is the industry acronym nobody explains. Each letter opens into its word and a small machine made of '
   'brand shapes: Meetings (a table of dots), Incentives (a dot climbing to a podium pill), Conferences '
   '(rows facing a stage), Exhibitions (a grid of booths).',
   [('0.0-1.5', 'M, I, C, E stamp in on four beats.', 'Four kicks.'),
    ('1.5-14.0', 'Each letter expands into its word and figure for ~3 s; numbered 01-04.', 'Marimba motif per letter.'),
    ('14.0-17.0', 'All four collapse back into MICE; "Meetings · Incentives · Conferences · Exhibitions".', 'Chord.'),
    ('17.0-20.0', 'End card.', 'Landings.')],
   ['M', 'I', 'C', 'E', 'Meetings', 'Incentives', 'Conferences', 'Exhibitions', 'MICE · Fig. 02 / 07'],
   'MICE: Meetings, Incentives, Conferences, Exhibitions. Four kinds of gathering, one team to plan the travel, '
   'stays, rooms and moments in between.\n\nAnatomy, Fig. 02 of 07.',
   CTA['save'], ['#MICE', '#CorporateTravel', '#Incentives'], 'White. ~20 s.', 'anatomy/mice')

wk(8, 'field', 'Field Notes · 01', 'Logbook: four badges', 'code',
   'A delegate badge slides out of a printer slot, the lanyard snaps taut.',
   'Our recent rooms, as the badges a delegate would have worn: OPAI 2025, MBSE Summit 2025 '
   '(INCOSE India, PCCOE Pune), ANMPICON 2025 (AIG Hospital, Hyderabad), TG ASICON 2026 (ESCI, Gachibowli). '
   'Names, places and dates only: no invented numbers. (Swapped in for the footage-led OPAI reel, now week 11.)',
   [('0.0', 'Badge 1 prints and swings on its lanyard.', 'Printer whirr, lanyard click.'),
    ('1.5-13.0', 'Badges 2-4 print one per bar and stack; each shows event, place, date.', 'Felt piano chord per badge.'),
    ('13.0-16.5', 'The stack fans out; "Four rooms. One call."', 'Chord.'),
    ('16.5-20.0', 'End card.', 'Landings.')],
   ['OPAI 2025', 'MBSE Summit 2025 · INCOSE India · PCCOE Pune', 'ANMPICON 2025 · AIG Hospital, Hyderabad',
    'TG ASICON 2026 · ESCI, Gachibowli · 11-13 Sept 2026', 'Four rooms. One call.'],
   'Field Notes 01: the logbook. Four rooms from 2025-26, in the badges their delegates wore.\n\n'
   'Planning a conference for 2027? We would like to print your badge next.',
   CTA['brief'], ['#OPAI2025', '#MBSESummit', '#ANMPICON', '#ASICON'], 'Warm White. ~20 s.', 'logbook',
   notes='OPAI 2025 is named without a city (venue city unconfirmed; event photo suggests Kolkata). Client to confirm the exact dates/edition names of OPAI 2025, MBSE Summit 2025 and ANMPICON 2025 before publishing; '
         'only TG ASICON 2026 dates are confirmed in the brief.')

wk(9, 'dots', 'Dot Study · 02', 'Orbit', 'code',
   'On Electric Blue, three dots already circling a Warm White capsule, mid-swing.',
   'The Orbit pattern from the guidelines, alive: people circling the place they are heading to. The dots '
   'orbit at three radii, slingshot in on the beat and click the capsule ON, then release and orbit again. Seamless loop.',
   [('0.0', 'Three dots orbit the capsule; rings breathe.', 'Low pulse.'),
    ('0.0-12.0', 'One by one they fall in; the capsule toggles ON at the downbeat; release; repeat.', 'Mallet per entry, toggle click.'),
    ('12.0', 'Loop point.', '')],
   ['Dot Study 02', 'Orbit'],
   'Dot Study 02: people circling the place they are heading to. Sound on.',
   CTA['follow'], [], 'Electric Blue. 12 s seamless loop.', 'dotstudy/orbit')

# ======================================================================================== MARCH
wk(10, 'moments', 'Moments', 'Ramzan nights', 'code',
   'Warm White; three strings of lamps (dots on a stroke) light one by one.',
   "Hyderabad's Ramzan nights, told with restraint: strings of dot-lamps light across the frame like the lanes "
   'around the old city after iftar, then gather into the mark. Greeting: "Ramzan Mubarak."',
   [('0.0', 'First lamp lights.', 'Bell.'), ('1.5-8.0', 'Strings of lamps light in waves.', 'Vibraphone, soft pulse.'),
    ('8.0-12.0', 'Greeting line.', 'Chord.'), ('12.0-15.0', 'Mark.', 'Tail.')],
   ['Ramzan Mubarak.', 'From all of us at PurpleHat Events.'],
   'Ramzan Mubarak, Hyderabad. Wishing you long evenings, full tables and good company.',
   CTA['follow'], ['#Ramzan', '#RamadanMubarak', '#HyderabadNights'], 'Warm White. 15 s.', 'moment/lamps',
   moment='Ramzan about 8 Feb - 9 Mar 2027; Eid al-Fitr about 10 Mar (moon-dependent). Option: post an Eid greeting off-cycle.')

wk(11, 'field', 'Field Notes · 02', 'OPAI 2025: the room before', 'footage',
   'A locked-off wide of the empty OPAI 2025 hall; a blue dot (overlay) marks the stage.',
   'Before / after: the empty room at load-in, then the same frames full. Overlay callouts drawn in the brand '
   'shapes mark what we built (to be confirmed with the client). The code system renders the overlays and end card.',
   [('0.0', 'Empty hall, overlay dot.', 'Room tone.'), ('1.5-8.0', 'Matched cuts empty -> full on the beat.', 'Piano + kick.'),
    ('8.0-14.0', 'Detail shots: registration, stage, signage, with callout pills.', 'Clicks.'), ('14.0-18.0', 'End card.', 'Landings.')],
   ['OPAI 2025', 'The room before.', 'The room during.'],
   'OPAI 2025: the same room, twelve hours apart.', CTA['brief'], ['#OPAI2025'],
   '9:16 footage + code overlays. ~18 s.', None,
   shots=['Locked-off wide of the empty hall from the back (tripod, 9:16, eye height): hold 10 s',
          'The same framing during the event (same tripod mark): hold 10 s',
          'Registration desk: empty, then with the first delegates (two matched shots)',
          'Stage from the side wing: empty, then lit with a speaker',
          'Signage / wayfinding detail, 3-4 close-ups, 3 s each',
          'Crew on headset at the desk (faces only with consent)',
          'Delegate badge in hand, macro'],
   notes='Moved from week 8 so Jan-Feb are all code-rendered. Needs event footage and the client to confirm scope. Do not state a city for OPAI 2025 until confirmed.')

wk(12, 'moments', 'Moments', 'Holi, in three colours', 'code',
   'A dot bursts into a flat Electric Blue circle that floods the frame.',
   'Holi with a brand twist: only our three colours. Dots fly in and burst into flat full-frame circles - blue, '
   'violet, Warm White - each wipe on the beat, until the last circle shrinks back into the E dot. No gradients, no powder clip-art.',
   [('0.0', 'First burst.', 'Pop + kick.'), ('1.0-9.0', 'Circle wipes on every beat, alternating colours; type "Happy Holi."', 'Percussion groove.'),
    ('9.0-12.0', 'Collapse into the mark.', 'Riser, hit.'), ('12.0-14.0', 'Hold.', 'Tail.')],
   ['Happy Holi.', 'In three colours.'],
   'Happy Holi! We only own three colours, so we used all of them.', CTA['share'], ['#Holi', '#HappyHoli'],
   'Electric Blue / Violet shapes / Warm White. 14 s.', 'moment/splash', moment='Holi about 22 Mar 2027 (confirm)')

wk(13, 'anatomy', 'Anatomy · Fig. 03', 'Corporate Events', 'code',
   '"Annual day. Launch. Town hall. Offsite." stack on four beats.',
   'A corporate event exploded into its layers like a technical drawing: the story, the stage, the room, the '
   'guests, the moment. Each layer is a capsule plate lifting off the one below, labelled.',
   [('0.0-1.6', 'Four formats stack.', 'Kicks.'), ('1.6-14.0', 'Five plates lift and are labelled 01-05.', 'Marimba, clicks.'),
    ('14.0-17.0', 'Plates drop back into one; "Corporate Events · Fig. 03 / 07".', 'Chord.'), ('17.0-20.0', 'End card.', 'Landings.')],
   ['Annual day. Launch. Town hall. Offsite.', '01 The story', '02 The stage', '03 The room', '04 The guests', '05 The moment'],
   'Every corporate event is five things stacked on top of each other. Fig. 03 of 07.', CTA['save'],
   ['#CorporateEvents', '#AnnualDay', '#ProductLaunch'], 'White. ~20 s.', 'anatomy/layers')

wk(14, 'moments', 'Moments', 'Ugadi: six tastes, one year', 'code',
   'Six dots drop into a capsule, one per beat.',
   'Ugadi pachadi holds six tastes - sweet, sour, salt, bitter, heat and tang - for the year ahead. Six dots, '
   'each named, drop into one capsule and settle together.',
   [('0.0-6.0', 'Six dots drop, each labelled.', 'Six mallet notes.'), ('6.0-10.0', 'They settle; "Six tastes. One year."', 'Chord.'),
    ('10.0-14.0', '"Ugadi Subhakankshalu." + mark.', 'Tail.')],
   ['Sweet', 'Sour', 'Salt', 'Bitter', 'Heat', 'Tang', 'Six tastes. One year.', 'Ugadi Subhakankshalu.'],
   'Six tastes, one year. Ugadi Subhakankshalu from PurpleHat Events.', CTA['follow'], ['#Ugadi', '#TeluguNewYear'],
   'Warm White. 14 s.', 'moment/set', moment='Ugadi about 7 Apr 2027 (confirm); posted the Friday before')

# ======================================================================================== APRIL
wk(15, 'showcall', 'Show Call · 02', 'Changeover', 'code',
   'The show clock reads 11:29:48 under "CHANGEOVER"; the first cue row goes STANDBY.',
   'The changeover between two sessions, as cues: lectern reset, mics swapped, slides loaded, walk-in sting, '
   'chair cue. Everything that happens while the audience checks its phone.',
   [('0.0', 'Clock + STANDBY.', 'Pulse.'), ('1.5-12.0', 'Six cues GO on the beat.', 'Ticks, tones.'),
    ('12.0-15.0', '"Session 3. On time."', 'Hit.'), ('15.0-19.0', 'End card.', 'Tail.')],
   ['Changeover', 'Q1 Lectern reset', 'Q2 Mics swapped', 'Q3 Deck loaded', 'Q4 Walk-in sting', 'Q5 Chair to stage', 'Q6 Session 3', 'On time.'],
   'Changeover: the minutes between sessions where a conference is won or lost.', CTA['share'], [], 'Warm White (paper cue sheet). ~20 s.', 'showcall')

wk(16, 'lab', 'Lab · 02', 'Networking, made visible', 'code',
   'A room of scattered dots; two of them draw a line to each other.',
   'Concept study: delegates choose interests at registration; on a lobby wall their dots drift towards '
   'people with the same interests and lines connect. The room learns who should meet whom.',
   [('0.0', 'Two dots connect.', 'Pluck.'), ('1.5-10.0', 'Constellation grows; capsule zones form.', 'Plucks, pad.'),
    ('10.0-15.0', 'Callouts: 01 Choose, 02 Match, 03 Meet.', 'Clicks.'), ('15.0-19.0', 'End card.', 'Landings.')],
   ['Who should you meet?', '01 Choose', '02 Match', '03 Meet', 'Concept study'],
   'Lab 02: a lobby wall that shows who you should meet.', CTA['brief'], ['#Networking', '#DelegateExperience'],
   'White. ~19 s.', 'lab/constellation')

wk(17, 'field', 'Field Notes · 03', 'MBSE Summit 2025, Pune', 'footage',
   'Hand clips a delegate badge; cut to the full hall at PCCOE Pune.',
   'A 15-second cut of the MBSE Summit 2025 (INCOSE India) at PCCOE Pune on a 120 bpm grid; the code system '
   'adds the brand chrome, callouts and end card.',
   [('0.0', 'Badge clip.', 'Click.'), ('1.5-12.0', 'Eight 1.25 s shots on the beat.', 'Groove.'), ('12.0-16.0', 'End card.', 'Landings.')],
   ['MBSE Summit 2025', 'INCOSE India · PCCOE Pune'],
   'MBSE Summit 2025 with INCOSE India at PCCOE Pune.', CTA['brief'], ['#MBSE', '#INCOSE', '#Pune'],
   '9:16 footage + overlays. 16 s.', None,
   shots=['Badge clipped to lanyard, macro', 'Wide of the hall from the back, full', 'Speaker at lectern, side angle',
          'Delegates at registration', 'Signage / stage branding detail', 'Q&A mic in the aisle', 'Crew at FOH desk', 'Empty hall after strike'],
   notes='Needs event footage and client confirmation of PurpleHat scope at the summit.')

wk(18, 'dots', 'Dot Study · 03', 'Staircase II: up', 'code',
   'A dot springs off the bottom step, upwards.',
   'The staircase, reversed: the dots climb on rising notes, each hop a little higher. Rhymes with Study 01.',
   [('0.0-12.0', 'Dots climb capsule steps; loop.', 'Rising notes.')], ['Dot Study 03', 'Up'],
   'Dot Study 03: what goes down must go up.', CTA['follow'], [], 'Electric Blue. 12 s loop.', 'dotstudy/staircase')

wk(19, 'anatomy', 'Anatomy · Fig. 04', 'Event Management', 'code',
   '"One event. Every moving part." with the dots splitting into many.',
   'Event management as layers: venue, vendors, run of show, people, the day. Each plate is one accountable list.',
   [('0.0-1.6', 'Title.', 'Kick.'), ('1.6-14.0', 'Five plates lift and label.', 'Marimba.'), ('14.0-20.0', 'Fig. 04 / 07, end card.', 'Chord.')],
   ['One event. Every moving part.', '01 Venue', '02 Vendors', '03 Run of show', '04 People', '05 The day'],
   'Event management is a promise that every moving part has an owner. Fig. 04 of 07.', CTA['save'], [],
   'White. ~20 s.', 'anatomy/layers')

wk(20, 'showcall', 'Show Call · 03', 'Load-in, 6 a.m.', 'footage',
   'Time-lapse: an empty ballroom at 06:00, clock overlay.',
   'A full load-in compressed to 18 s, with the code-rendered cue sheet overlay ticking each department to GO.',
   [('0.0', 'Empty room, 06:00.', 'Pulse.'), ('1.5-14.0', 'Time-lapse; cues tick: truss, LED, lighting, staging, '
     'registration, focus.', 'Ticks.'), ('14.0-18.0', 'Doors; end card.', 'Hit.')],
   ['06:00', 'Q1 Truss', 'Q2 LED wall', 'Q3 Lights', 'Q4 Stage', 'Q5 Registration', 'Q6 Focus', 'Doors'],
   'Load-in, from first truss to doors.', CTA['follow'], ['#Timelapse', '#LoadIn'], 'Footage + overlay. 18 s.', None,
   shots=['Locked-off time-lapse of the ballroom from a high corner, 1 frame / 2 s, from 06:00 to doors (GoPro or phone on a clamp)',
          'Second angle from the stage looking out, same interval', 'Close inserts: a truss pin, a cable snap, a lamp on (1 s each)',
          'Clock or phone screen showing the time at each department sign-off'],
   notes='Film at the next conference load-in (Q2).')

wk(21, 'lab', 'Lab · 03', 'Wayfinding that breathes', 'code',
   'Lanes of capsules light up ahead of a walking dot, like a runway.',
   'Concept study: floor lanes that light the way to the hall you are registered for and fade behind you.',
   [('0.0', 'A dot enters; its lane lights ahead.', 'Pluck.'), ('1.5-12.0', 'Several dots, several lanes, colour-coded '
     'only by blue vs violet.', 'Plucks.'), ('12.0-18.0', 'Callouts + end card.', 'Chord.')],
   ['Follow your dot.', 'Concept study'], 'Lab 03: wayfinding that lights only your way.', CTA['brief'], ['#Wayfinding'],
   'Warm White. ~18 s.', 'lab/floor')

wk(22, 'moments', 'Moments', 'Telangana Formation Day', 'code',
   '"2 June" in huge type; the three dots land under it.',
   'A simple, proud greeting for the state the company is from: date, line, mark.',
   [('0.0-4.0', 'Date stamps in.', 'Hits.'), ('4.0-9.0', '"Proudly from Telangana."', 'Chord.'), ('9.0-13.0', 'Mark.', 'Tail.')],
   ['2 June', 'Telangana Formation Day', 'Proudly from Hyderabad.'], 'Happy Telangana Formation Day.', CTA['follow'],
   ['#TelanganaFormationDay'], 'Warm White. 13 s.', 'moment/year', moment='Telangana Formation Day, 2 June (fixed); posted the Friday before')

# ======================================================================================== JUNE
wk(23, 'field', 'Field Notes · 04', 'ANMPICON 2025, AIG Hospital', 'footage',
   'Macro of a lanyard turning to reveal ANMPICON 2025.',
   'A calm, clinical cut of ANMPICON 2025 at AIG Hospital, Hyderabad: registration, sessions, the hall. '
   'Brand chrome, callouts and end card from the code system.',
   [('0.0', 'Lanyard.', 'Click.'), ('1.5-12.0', 'Shots on the beat.', 'Piano.'), ('12.0-16.0', 'End card.', 'Landings.')],
   ['ANMPICON 2025', 'AIG Hospital · Hyderabad'], 'ANMPICON 2025 at AIG Hospital, Hyderabad.', CTA['brief'],
   ['#ANMPICON', '#MedicalConference'], 'Footage + overlays. 16 s.', None,
   shots=['Lanyard macro, slow turn', 'Registration in use', 'Hall wide', 'Speaker close', 'Signage detail', 'Crew at desk', 'Hall empty after'],
   notes='Hospital venue: check filming permissions and patient-area restrictions.')

wk(24, 'anatomy', 'Anatomy · Fig. 05', 'Branding & Design', 'code',
   '"An identity is built, not drawn." in huge type; the full stop is a blue dot that drops.',
   'How an event identity is built: grid, mark, type, colour, applications. Five plates, ending on our own mark.',
   [('0.0-1.6', 'Grid + stroke.', 'Tick.'), ('1.6-14.0', 'Five plates: 01 Grid 02 Mark 03 Type 04 Colour 05 Applications.', 'Marimba.'),
    ('14.0-20.0', 'Fig. 05 / 07 + end card.', 'Chord.')],
   ['01 Grid', '02 Mark', '03 Type', '04 Colour', '05 Applications'], 'Every event deserves an identity, not a banner. Fig. 05 of 07.',
   CTA['save'], ['#BrandDesign', '#EventBranding'], 'White. ~20 s.', 'anatomy/layers')

wk(25, 'dots', 'Dot Study · 04', 'Monsoon', 'code',
   'One dot falls like the first raindrop and rings outwards.',
   "Hyderabad's first rain: dots fall, land on capsule puddles and ring out; the rhythm thickens then thins. Loop.",
   [('0.0-12.0', 'Drops, rings, loop.', 'Each drop a note.')], ['Dot Study 04', 'Monsoon'],
   'Dot Study 04: first rain.', CTA['follow'], ['#Monsoon'], 'Electric Blue. 12 s loop.', 'dotstudy/orbit',
   notes='Renders now as an Orbit variant; a dedicated "rain" study is listed in README as a module to add.')

wk(26, 'showcall', 'Show Call · 04', 'Plan B is a plan', 'code',
   '"RAIN · 18:40" flashes on the cue screen.',
   'An outdoor dinner, a forecast that changes, and the calm rain call: cues for canopy, power, guest routing, '
   'music, the moment moved indoors. A competence reel for monsoon season.',
   [('0.0', 'RAIN alert.', 'Tone.'), ('1.5-13.0', 'Six cues GO.', 'Ticks.'), ('13.0-18.0', '"Nobody got wet." + end card.', 'Chord.')],
   ['RAIN · 18:40', 'Q1 Canopy up', 'Q2 Power to dry side', 'Q3 Reroute guests', 'Q4 Music indoors', 'Q5 Dessert moves', 'Nobody got wet.'],
   'Every outdoor event in June has a Plan B. Ours is written before the forecast changes.', CTA['share'], ['#Monsoon'],
   'Warm White (paper cue sheet). ~20 s.', 'showcall')

# ======================================================================================== JULY
wk(27, 'lab', 'Lab · 04', 'The wall that waves back', 'code',
   'A wall of capsules; a dot passes and they flip on like a wave.',
   'Concept study: an entrance wall that greets every arriving guest with a wave of switches.',
   [('0.0', 'Wave.', 'Plucks.'), ('1.5-12.0', 'Guests pass; waves follow them.', 'Plucks.'), ('12.0-18.0', 'Callouts; end card.', 'Chord.')],
   ['Hello, wall.', 'Concept study'], 'Lab 04: an entrance wall that waves back.', CTA['brief'], ['#EntranceDesign'],
   'Electric Blue. ~18 s.', 'lab/floor')

wk(28, 'field', 'Field Notes · 05', 'TG ASICON 2026: the build', 'footage',
   'Time-lapse of the hall at ESCI, Gachibowli filling with structure.',
   'The build of TG ASICON 2026 (11-13 Sept 2026, ESCI Gachibowli) as a cue sheet over footage.',
   [('0.0', 'Empty hall.', 'Pulse.'), ('1.5-13.0', 'Build time-lapse + cues.', 'Ticks.'), ('13.0-17.0', 'End card.', 'Chord.')],
   ['TG ASICON 2026', 'ESCI · Gachibowli', '11-13 Sept 2026'], 'TG ASICON 2026 at ESCI, Gachibowli: the build.', CTA['brief'],
   ['#ASICON', '#Anaesthesiology'], 'Footage + overlays. 17 s.', None,
   shots=['Any build time-lapse or phone clips from Sept 2026 load-in', 'Registration in use', 'Hall wide during sessions',
          'Exhibition stalls (no third-party logos in focus)', 'Crew portraits on headset'],
   notes='Uses archive footage from Sept 2026; avoid showing sponsor/exhibitor logos without permission.')

wk(29, 'moments', 'Moments', 'Bonalu', 'code',
   'A single lamp lights at the centre of a Warm White frame.',
   'A restrained Bonalu greeting for Hyderabad: lamps light in a circle, one line of type, the mark.',
   [('0.0-6.0', 'Lamps light in a circle.', 'Bells.'), ('6.0-10.0', 'Greeting.', 'Chord.'), ('10.0-13.0', 'Mark.', 'Tail.')],
   ['Bonalu Subhakankshalu.'], 'Bonalu greetings, Hyderabad.', CTA['follow'], ['#Bonalu'], 'Warm White. 13 s.', 'moment/lamps',
   moment='Ashada Bonalu, Jul-Aug 2027 (confirm Sundays)')

wk(30, 'anatomy', 'Anatomy · Fig. 06', 'Websites & Apps', 'code',
   '"The event starts on a phone." in huge type; the full stop is a blue dot that drops.',
   'The event app and website as layers: register, schedule, ticket, live, after. Five plates.',
   [('0.0-1.6', 'Phone stroke.', 'Tick.'), ('1.6-14.0', 'Five plates.', 'Marimba.'), ('14.0-20.0', 'Fig. 06 / 07, end card.', 'Chord.')],
   ['01 Register', '02 Schedule', '03 Ticket', '04 Live', '05 After'], 'The event before the event: its website and app. Fig. 06 of 07.',
   CTA['save'], ['#EventApp', '#WebDesign'], 'White. ~20 s.', 'anatomy/layers')

wk(31, 'showcall', 'Show Call · 05', 'How we write a cue', 'code',
   'The clock reads 19:59:52; Q14 "Lighting · House to half" goes STANDBY.',
   'Anatomy of one line of a run of show: number, department, action, trigger, called live into the opening at 20:00.',
   [('0.0-12.0', 'Clock runs to 20:00:00; Q14-Q17 go STANDBY -> GO, each row showing number, department and action.', 'Tick per second, cue tone per GO.'),
    ('12.0-14.5', '"GO." in huge type.', 'Hit + chord.'), ('14.5-18.0', '"Number. Department. Action. Trigger." then end card.', 'Landings.')],
   ['19:59:52', 'Q14 Lighting · House to half', 'Q15 Sound · Sting', 'Q16 Video · Title card', 'Q17 Stage · Host walks on', 'GO.',
    'Number. Department. Action. Trigger.'], 'A show is a list. This is how one line of it is written.', CTA['save'], [],
   'Warm White (paper cue sheet). ~20 s.', 'showcall')

wk(32, 'dots', 'Dot Study · 05', 'Cradle', 'code',
   'Three dots in a row; the first swings out.',
   "Newton's cradle with the three dots: energy passes through the middle dot on every beat. Loop.",
   [('0.0-12.0', 'Swing, click, swing.', 'Click per hit.')], ['Dot Study 05', 'Cradle'], 'Dot Study 05: pass it on.', CTA['follow'], [],
   'Warm White. 12 s loop.', 'dotstudy/staircase', notes='Renders now as a Staircase variant; a dedicated "cradle" study is listed in README.')

# ======================================================================================== AUGUST
wk(33, 'moments', 'Moments', 'Independence Day', 'code',
   '"15 August" stamps in.', 'A clean typographic greeting: date, line, mark.',
   [('0.0-4.0', 'Date.', 'Hits.'), ('4.0-9.0', '"Free to gather."', 'Chord.'), ('9.0-13.0', 'Mark.', 'Tail.')],
   ['15 August', 'Free to gather.'], 'Happy Independence Day from PurpleHat Events.', CTA['follow'], ['#IndependenceDay'],
   'Warm White. 13 s.', 'moment/year', moment='15 August (fixed); posted 13 Aug')

wk(34, 'lab', 'Lab · 05', 'Live poll, live room', 'code',
   'A question on a screen; dots fly from the audience into capsule bars.',
   'Concept study: audience votes as dots that physically fill capsule bars on the stage screen.',
   [('0.0', 'Question.', 'Tone.'), ('1.5-12.0', 'Dots fly into bars.', 'Plucks.'), ('12.0-17.0', 'End card.', 'Chord.')],
   ['Ask the room.', 'Concept study'], 'Lab 05: ask the room, and let the room see itself answer.', CTA['brief'],
   ['#AudienceEngagement'], 'White. ~17 s.', 'lab/floor')

wk(35, 'field', 'Field Notes · 06', 'Behind the badge desk', 'footage',
   "Over-the-shoulder at a registration desk as the doors open.",
   'Conference season opener: the registration desk in the first ten minutes, cut to the beat.',
   [('0.0', 'Desk OTS.', 'Pulse.'), ('1.5-12.0', 'Badge, scan, smile, lanyard; repeat.', 'Groove.'), ('12.0-16.0', 'End card.', 'Chord.')],
   ['Doors open.', 'Conference season.'], 'The first ten minutes of a conference happen at the badge desk.', CTA['brief'], [],
   'Footage + overlays. 16 s.', None,
   shots=['OTS of registration crew as doors open', 'Badge printing macro', 'Scanner beep close-up', 'Lanyard handed over',
          'Queue wide (no identifiable faces without consent)'], notes='Film at the first conference of the Aug-Dec season.')

# ======================================================================================== SEPTEMBER
wk(36, 'moments', 'Moments', 'Ganesh Chaturthi', 'code',
   'One lamp lights; the city answers.', 'A short, respectful greeting during the week Hyderabad builds its largest stages.',
   [('0.0-6.0', 'Lamps.', 'Bells.'), ('6.0-10.0', 'Greeting.', 'Chord.'), ('10.0-13.0', 'Mark.', 'Tail.')],
   ['Ganesh Chaturthi greetings.'], 'Happy Ganesh Chaturthi, Hyderabad.', CTA['follow'], ['#GaneshChaturthi'],
   'Warm White. 13 s.', 'moment/lamps', moment='Ganesh Chaturthi about 4 Sep 2027 (confirm)')

wk(37, 'field', 'Field Notes · 07', 'One year since TG ASICON 2026', 'footage',
   'Cut from an archive frame of the hall to the same view today.',
   'Anniversary edit of TG ASICON 2026 (11-13 Sept 2026): archive footage, three moments, the line we learnt.',
   [('0.0', 'Archive frame.', 'Piano.'), ('1.5-12.0', 'Three moments.', 'Piano.'), ('12.0-16.0', 'End card.', 'Chord.')],
   ['TG ASICON 2026', 'One year on.'], 'One year since TG ASICON 2026 at ESCI, Gachibowli.', CTA['brief'], ['#ASICON'],
   'Footage + overlays. 16 s.', None, shots=['Archive footage from Sept 2026', 'Optional: the empty hall today, same framing'])

wk(38, 'anatomy', 'Anatomy · Fig. 07', 'Experiential Installations', 'code',
   'The interactive floor from Lab 01 seen in plan, exploded.',
   'The installation as layers: idea, sensing, software, output, the shareable moment. Fig. 07 closes the set.',
   [('0.0-1.6', 'Floor.', 'Pluck.'), ('1.6-14.0', 'Five plates.', 'Marimba.'), ('14.0-20.0', 'Fig. 07 / 07, end card.', 'Chord.')],
   ['01 Idea', '02 Sensing', '03 Software', '04 Output', '05 The moment'], 'Fig. 07 of 07: how an installation is built.',
   CTA['brief'], ['#ExperientialDesign'], 'White. ~20 s.', 'anatomy/layers')

wk(39, 'showcall', 'Show Call · 06', 'Speaker ready room', 'code',
   '"SPEAKER READY · 09:12" on the cue screen.',
   'The cues of a speaker ready room: deck received, fonts checked, clicker paired, mic fitted, walk to stage.',
   [('0.0', 'Screen.', 'Tone.'), ('1.5-12.0', 'Cues GO.', 'Ticks.'), ('12.0-17.0', '"On stage." + end card.', 'Chord.')],
   ['Q1 Deck received', 'Q2 Fonts checked', 'Q3 Clicker paired', 'Q4 Mic fitted', 'Q5 Walk to stage', 'On stage.'],
   'The calmest room at any conference, if it is run well.', CTA['share'], ['#Speakers'], 'Warm White (paper cue sheet). ~20 s.', 'showcall')

# ======================================================================================== OCTOBER
wk(40, 'moments', 'Moments', 'Bathukamma', 'code',
   'Five named flowers drop, one per beat, into one capsule.',
   "Bathukamma, Telangana's festival of flowers: five of its flowers (gunugu, tangedu, banti, chamanti, gummadi) drop into one capsule and settle together.",
   [('0.0-7.0', 'Rings stack on the beat.', 'Bells.'), ('7.0-10.0', 'Greeting.', 'Chord.'), ('10.0-13.0', 'Mark.', 'Tail.')],
   ['Bathukamma Subhakankshalu.'], 'Bathukamma greetings from PurpleHat Events.', CTA['follow'], ['#Bathukamma'],
   'Warm White. 13 s.', 'moment/set', moment='Bathukamma about 30 Sep - 8 Oct 2027 (confirm)')

wk(41, 'dots', 'Dot Study · 06', 'Seven steps', 'code',
   'Seven capsule steps, one per service.', 'The staircase with seven steps, each named after a service.',
   [('0.0-12.0', 'Dots bounce through seven steps; loop.', 'Seven notes.')], ['Dot Study 06', 'Seven'],
   'Seven services, three dots.', CTA['follow'], [], 'Warm White. 12 s loop.', 'dotstudy/staircase')

wk(42, 'lab', 'Lab · 06', 'Constellation', 'code',
   'Dots drift and connect across an Electric Blue field.', 'The guidelines Constellation pattern as a live networking display.',
   [('0.0-12.0', 'Constellation forms.', 'Plucks.'), ('12.0-17.0', 'End card.', 'Chord.')], ['Concept study'],
   'Lab 06: the room as a constellation.', CTA['brief'], [], 'Electric Blue. ~17 s.', 'lab/constellation')

wk(43, 'anatomy', 'Anatomy · Index', 'Seven figures, one company', 'code',
   'Fig. 01-07 flash by, one per beat.', 'Recap of the seven service figures, ending on the full services line.',
   [('0.0-10.0', 'Seven figures, one per bar.', 'Groove.'), ('10.0-16.0', 'Services list + end card.', 'Chord.')],
   ['Fig. 01-07'], 'All seven, in one place.', CTA['site'], [], 'White. ~16 s.', 'anatomy/layers')

wk(44, 'moments', 'Moments', 'Diwali', 'code',
   'On Electric Blue, a single lamp lights; four strings answer.', 'One lamp lights another until the frame is full; "A room full of light starts with one."',
   [('0.0-7.0', 'Lamps.', 'Bells.'), ('7.0-11.0', 'Line.', 'Chord.'), ('11.0-14.0', 'Mark.', 'Tail.')],
   ['A room full of light starts with one.', 'Happy Diwali.'], 'Happy Diwali from PurpleHat Events.', CTA['share'], ['#Diwali'],
   'Electric Blue. 15 s.', 'moment/lamps', moment='Diwali about 29 Oct 2027 (confirm)')

# ======================================================================================== NOVEMBER
wk(45, 'showcall', 'Show Call · 07', 'Strike', 'code',
   '"23:10 · SHOW DOWN" and every capsule switches OFF in sequence.',
   'The cues after the applause: house lights, guests out, strike, load-out, the room handed back empty.',
   [('0.0', 'Show down.', 'Tone.'), ('1.5-12.0', 'Cues GO in reverse.', 'Ticks.'), ('12.0-17.0', '"Handed back." + end card.', 'Chord.')],
   ['Q1 House lights', 'Q2 Guests out', 'Q3 Strike', 'Q4 Load-out', 'Q5 Hand back', 'Handed back.'],
   'The last cue of every show: give the room back as we found it.', CTA['follow'], [], 'Warm White (paper cue sheet). ~20 s.', 'showcall')

wk(46, 'field', 'Field Notes · 08', 'Crew', 'footage',
   'Portrait: a crew member on headset turns to camera.', 'Four crew portraits on headset, each with their call sign. No names unless they agree.',
   [('0.0-12.0', 'Four portraits, 3 s each.', 'Piano.'), ('12.0-16.0', 'End card.', 'Chord.')], ['The people on headset.'],
   'The people on headset.', CTA['follow'], ['#EventCrew'], 'Footage. 16 s.', None,
   shots=['Four 9:16 portraits, crew on headset, slow push, 5 s each, consent forms signed', 'Hands on the cue desk'],
   notes='Model releases needed.')

wk(47, 'lab', 'Lab · 07', 'Follow your dot', 'code',
   'Lanes light ahead of an arriving guest.', 'Wayfinding concept revisited for a multi-hall venue.',
   [('0.0-12.0', 'Lanes.', 'Plucks.'), ('12.0-17.0', 'End card.', 'Chord.')], ['Concept study'],
   'Lab 07: follow your dot.', CTA['brief'], ['#Wayfinding'], 'Warm White. ~17 s.', 'lab/floor')

wk(48, 'dots', 'Dot Study · 07', 'Count-in', 'code',
   'Three dots breathe in time: one, two, three.', 'A breathing count-in loop: the dots grow and settle on each beat, then the bar resets.',
   [('0.0-12.0', 'Breathing loop.', 'Soft notes.')], ['Dot Study 07', 'Count-in'], 'Dot Study 07: one, two, three.', CTA['follow'], [],
   'Electric Blue. 12 s loop.', 'dotstudy/orbit')

# ======================================================================================== DECEMBER
wk(49, 'anatomy', 'Anatomy · Brief', 'Five things to send us', 'code',
   '"Planning 2028? Send us five things." stamps in.',
   'Lead-gen for Q1 2028 planning: the five things that make a good event brief (purpose, audience, date window, '
   'city & venue ideas, budget range), as stacked plates.',
   [('0.0-1.6', 'Title.', 'Kick.'), ('1.6-14.0', 'Five plates.', 'Marimba.'), ('14.0-20.0', 'CTA + end card.', 'Chord.')],
   ['01 Purpose', '02 Audience', '03 Date window', '04 City & venue', '05 Budget range'], 'A good brief is five lines long.',
   CTA['brief'], ['#EventBrief'], 'White. ~20 s.', 'anatomy/layers')

wk(50, 'field', 'Field Notes · 09', '2027, logged', 'code',
   'A badge prints: "2027".', "The year's real events as printed badges (client to supply the list).",
   [('0.0-13.0', 'Badges print.', 'Piano.'), ('13.0-18.0', 'End card.', 'Chord.')], ['2027, logged.'],
   'The rooms we called in 2027.', CTA['brief'], [], 'Warm White. ~18 s.', 'logbook',
   notes='Needs the client to confirm the list of 2027 events that can be named.')

wk(51, 'showcall', 'Show Call · 08', 'Last call of the year', 'code',
   'The show clock reads 23:59:50; Q48 goes STANDBY.', 'Fifty-two Fridays, one cue each: the year as a run of show, called down to its last line at midnight.',
   [('0.0-10.0', 'Q48 Count-in, Q49 Five things, Q50 2027 logged, Q51 This one, Q52 Standby 2028 go STANDBY -> GO.', 'Tick per second, cue tone per GO.'),
    ('10.0-14.0', '00:00:00; "GO."; "Fifty-two Fridays. Every one called."', 'Hit + chord.'), ('14.0-20.0', 'End card.', 'Landings.')],
   ['23:59:50', 'Q48 Count-in', 'Q49 Five things', 'Q50 2027, logged', 'Q51 This one', 'Q52 Standby 2028', 'GO.', 'Fifty-two Fridays. Every one called.'], 'Q52. Thank you for watching all year.', CTA['follow'], [], 'Warm White (paper cue sheet). ~20 s.', 'showcall')

wk(52, 'moments', 'Moments', "Season's greetings", 'code',
   'Lamps on a string light across Warm White.', "Season's greetings to close the year: three strings of lamps light across Warm White, then the end card.",
   [('0.0-7.0', 'Lamps.', 'Bells.'), ('7.0-11.0', 'Greeting.', 'Chord.'), ('11.0-14.0', 'Mark.', 'Tail.')],
   ["Season's greetings.", 'See you in 2028.'], "Season's greetings from PurpleHat Events.", CTA['follow'], ['#Christmas', '#SeasonsGreetings'],
   'Warm White. 14 s.', 'moment/lamps', moment="Christmas 25 Dec (fixed). Bonus slot 31 Dec: re-render week 1's spec with year 2028.")


# ======================================================================================== build
def date_of(n):
    return dt.date(2027, 1, 1) + dt.timedelta(weeks=n - 1)

def load_spec(n):
    p = os.path.join(ROOT, 'specs', f'w{n:02d}.json')
    return (json.load(open(p)), f'specs/w{n:02d}.json') if os.path.exists(p) else (None, None)

def out_files(n, slug):
    d = f'out/w{n:02d}'
    base = f'{d}/PhE-2027-W{n:02d}-{slug}'
    names = dict(mp4=base + '.mp4', silent=base + '-silent.mp4', cover=base + '-cover.png', sheet=base + '-sheet.jpg')
    return {k: v for k, v in names.items() if os.path.exists(os.path.join(ROOT, v))}

def slugify(s):
    import re
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:40]

OPEN_ITEMS = [
    'Website: purplehatevents.in is written as the site but must be confirmed. Phone and email are placeholders.',
    'OPAI 2025: named without a city (the city is unconfirmed; the event photo suggests Kolkata). Confirm the city and dates, '
    'plus the exact names and dates of MBSE Summit 2025 and ANMPICON 2025. Only TG ASICON 2026 (11-13 Sept 2026, ESCI Gachibowli) is confirmed.',
    'Festival dates follow the lunar calendar (Sankranti, Ramzan, Holi, Ugadi, Bonalu, Ganesh Chaturthi, Bathukamma, Diwali): confirm each before scheduling.',
    'Footage weeks (11, 17, 20, 23, 28, 35, 37, 46) need shoots or archive footage and written permission to show the venues and people.',
    'Lab reels are concept studies, labelled on screen; nothing claims PhE has built them.',
    'Typeface: the brand face is Satoshi; the reels use the guidelines\' stand-in, DM Sans (brand/fonts). Supply Satoshi files to swap it in (one line in engine/kit.js).',
    'Night Ink is defined as a ground but is not used: on phones it reads as violet, which the screen rules forbid as a background.',
    'Week 50 (2027, logged) needs the list of 2027 events that can be named.',
    'Posting time: test 12:30 vs 19:00 IST in Jan-Feb, then fix one slot.',
]

def build():
    weeks = []
    for w in W:
        n = w['week']; spec, sp = load_spec(n); slug = (spec or {}).get('slug') or slugify(w['title'])
        files = out_files(n, slug)
        status = w['status'] or ('rendered' if files.get('mp4') else 'spec ready' if sp else
                                 'shot list (needs footage)' if w['production'] == 'footage' else 'planned')
        if spec and spec.get('requires'): r = spec['requires']; status += ' · needs: ' + (r if isinstance(r, str) else ', '.join(r))
        weeks.append(dict(
            week=n, date=date_of(n).isoformat(), weekday='Friday', month=date_of(n).strftime('%B'),
            pillar=w['pillar'], pillar_name=PILLARS[w['pillar']]['name'], series=w['series'], title=w['title'], slug=slug,
            production='code-rendered' if w['production'] == 'code' else 'needs footage from events',
            template=w['template'], duration_s=(spec or {}).get('dur'), ground=(spec or {}).get('ground_name'),
            hook=w['hook'], concept=w['concept'],
            script=[dict(t=b[0], picture=b[1], sound=b[2]) for b in w['beats']],
            on_screen_text=w['text'], caption=w['caption'], hashtags=BASE_TAGS + PTAGS[w['pillar']] + w['tags'],
            cta=w['cta'], format=dict(aspect='9:16', size='1080x1920', fps=30, notes=w['fmt'],
                                       safe_zone='no text in top 220 px / bottom 420 px; 90 px side margins',
                                       cover_crop='grid shows the centre 1080x1440: keep title inside it'),
            moment=w['moment'], shot_list=w['shots'], notes=w['notes'], spec=sp, status=status, files=files))
    cal = dict(
        title='PurpleHat Events: Instagram reels 2027', brand='PhE', city='Hyderabad',
        cadence='One reel every Friday, 52 weeks (1 Jan - 24 Dec 2027). Bonus slot: Fri 31 Dec 2027.',
        posting_time='Fridays 19:00 IST suggested (test 12:30 vs 19:00 in Jan-Feb)',
        website=SITE + ' (to confirm)', contact='placeholders until confirmed (+91 00000 00000, hello@purplehat.events)',
        pillars={k: dict(v, key=k, weeks=[w['week'] for w in weeks if w['pillar'] == k]) for k, v in PILLARS.items()},
        rendered_now='Weeks 1-9 (Jan + Feb 2027): MP4 with sound, silent MP4, cover PNG, contact sheet in out/wNN/',
        rules=['Flat colour only. No violet backgrounds, no gradients, glows or soft blurs.',
               'Logo drawn from brand/code/phe-logo.js; never retraced.',
               'Only real events: OPAI 2025, MBSE Summit 2025, ANMPICON 2025, TG ASICON 2026. No invented clients, numbers or testimonials.'],
        open_items=OPEN_ITEMS, weeks=weeks)
    json.dump(cal, open(os.path.join(ROOT, 'calendar.json'), 'w'), indent=1, ensure_ascii=False)
    write_md(cal); write_html(cal)
    print('calendar: %d weeks, %d code-rendered, %d footage, %d rendered' % (
        len(weeks), sum(w['production'] == 'code-rendered' for w in weeks),
        sum(w['production'] != 'code-rendered' for w in weeks), sum(w['status'] == 'rendered' for w in weeks)))

def write_md(cal):
    L = ['# PurpleHat Events: Instagram reels 2027', '',
         f"{cal['cadence']} Posting: {cal['posting_time']}. Data: `calendar.json` (generated from `system/calendar/plan.py`). "
         'Year at a glance: `CALENDAR.html`. How to render a week: `README.md`.', '',
         '## Pillars', '', '| Pillar | What it is | Ground | Sound | Weeks |', '|---|---|---|---|---|']
    for k, p in cal['pillars'].items():
        L.append(f"| **{p['name']}** | {p['role']} | {p['ground']} | {p['sound']} | {', '.join(map(str, p['weeks']))} |")
    L += ['', '## Open items for the client', ''] + [f'- {x}' for x in cal['open_items']]
    L += ['', '## The year', '', '| Wk | Date (Fri) | Pillar | Title | Production | Status |', '|---|---|---|---|---|---|']
    for w in cal['weeks']:
        L.append(f"| {w['week']} | {w['date']} | {w['series']} | {w['title']} | {w['production']} | {w['status']} |")
    L += ['', '## Week by week', '']
    month = None
    for w in cal['weeks']:
        if w['month'] != month: month = w['month']; L += [f'### {month}', '']
        L += [f"#### W{w['week']:02d} · {w['date']} · {w['series']}: {w['title']}", '',
              f"- **Production:** {w['production']}" + (f" (spec `{w['spec']}`)" if w['spec'] else '') + f" · **Status:** {w['status']}",
              f"- **Hook (first 1.5 s):** {w['hook']}", f"- **Concept:** {w['concept']}"]
        if w['moment']: L.append(f"- **Date note:** {w['moment']}")
        L += ['- **Script:**', '', '  | t (s) | Picture | Sound |', '  |---|---|---|']
        L += [f"  | {b['t']} | {b['picture']} | {b['sound']} |" for b in w['script']]
        L += ['', '- **On-screen text:** ' + ' / '.join(f'"{t}"' for t in w['on_screen_text']),
              '- **Caption:** ' + w['caption'].replace('\n\n', ' ¶ '), '- **Hashtags:** ' + ' '.join(w['hashtags']),
              f"- **CTA:** {w['cta']}", f"- **Format:** {w['format']['notes']}"]
        if w['shot_list']: L += ['- **Shot list:**'] + [f'  {i + 1}. {s}' for i, s in enumerate(w['shot_list'])]
        if w['notes']: L.append(f"- **Notes:** {w['notes']}")
        if w['files']: L.append('- **Files:** ' + ' · '.join(f'`{v}`' for v in w['files'].values()))
        L.append('')
    open(os.path.join(ROOT, 'CALENDAR.md'), 'w').write('\n'.join(L))

def write_html(cal):
    C = dict(v='#2A0D6E', b='#2563EB', w='#F4F1EB', i='#1A1033', white='#FFFFFF')
    PC = {'anatomy': ('#FFFFFF', C['v']), 'showcall': (C['i'], C['w']), 'dots': (C['b'], '#FFFFFF'),
          'lab': (C['w'], C['b']), 'field': (C['w'], C['i']), 'moments': (C['w'], C['v'])}
    e = html.escape
    months = {}
    for w in cal['weeks']: months.setdefault(w['month'], []).append(w)
    cards = ''
    for m, ws in months.items():
        cards += f'<section class="m"><h2>{m}</h2><div class="row">'
        for w in ws:
            p = w['pillar']; foot = w['production'] != 'code-rendered'
            cover = w['files'].get('cover')
            thumb = f'<img src="{e(cover)}" alt="">' if cover else f'<div class="ph ph-{p}"><i></i><i></i><i></i></div>'
            cards += (f'<a class="c c-{p}{" foot" if foot else ""}" href="{e(w["files"].get("mp4", "CALENDAR.md"))}">{thumb}'
                      f'<div class="meta"><span class="wk">W{w["week"]:02d} · {dt.date.fromisoformat(w["date"]).strftime("%d %b")}</span>'
                      f'<span class="pl"><b class="dot d-{p}"></b>{e(w["series"])}</span><strong>{e(w["title"])}</strong>'
                      f'<span class="st">{"Footage" if foot else "Code"} · {e(w["status"].split(" · ")[0])}</span></div></a>')
        cards += '</div></section>'
    legend = ''.join(f'<span><b class="dot d-{k}"></b>{e(p["name"])} <em>{len(p["weeks"])}</em></span>' for k, p in cal['pillars'].items())
    dots = ''.join(f'.d-{k}{{background:{v[1] if k in ("anatomy","lab","moments") else C["b"] if k=="dots" else C["v"] if k=="field" else C["i"]}}}' for k, v in PC.items())
    ph = ''.join(f'.ph-{k}{{background:{bg}}}.ph-{k} i{{background:{fg}}}' for k, (bg, fg) in PC.items())
    doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PhE Reels 2027: the year at a glance</title><style>
@font-face{{font-family:DM;src:url(../brand/fonts/DMSans.ttf);font-weight:100 1000}}
*{{box-sizing:border-box;margin:0}}body{{background:{C['w']};color:{C['i']};font:500 14px/1.4 DM,system-ui,sans-serif;padding:56px 48px 80px}}
header{{display:flex;justify-content:space-between;align-items:flex-end;gap:40px;margin-bottom:40px;border-bottom:2px solid {C['v']};padding-bottom:28px}}
h1{{font-size:56px;font-weight:500;letter-spacing:-.03em;line-height:1;color:{C['v']}}}h1 span{{color:{C['b']}}}
.sub{{max-width:520px;color:{C['i']};opacity:.75}}.legend{{display:flex;flex-wrap:wrap;gap:18px;margin:0 0 36px}}
.legend span{{display:flex;align-items:center;gap:8px;font-size:13px;letter-spacing:.02em}}.legend em{{font-style:normal;opacity:.5}}
.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;flex:none}}{dots}
.m{{display:grid;grid-template-columns:110px 1fr;gap:24px;padding:22px 0;border-top:1px solid #d9d3c7}}
h2{{font-size:13px;text-transform:uppercase;letter-spacing:.14em;color:{C['v']};padding-top:6px}}
.row{{display:grid;grid-template-columns:repeat(5,1fr);gap:16px}}
.c{{display:block;text-decoration:none;color:inherit;background:#fff;border-radius:22px;overflow:hidden;border:1px solid #e4ded2}}
.c img,.ph{{display:block;width:100%;aspect-ratio:3/4;object-fit:cover;object-position:center}}
.ph{{display:flex;align-items:center;justify-content:center;gap:10px}}.ph i{{width:14px;height:14px;border-radius:50%}}
{ph}.foot .ph{{background:repeating-linear-gradient(0deg,transparent 0 0)}}.foot .ph{{outline:2px dashed {C['v']};outline-offset:-10px}}
.meta{{padding:12px 14px 14px;display:flex;flex-direction:column;gap:4px}}.wk{{font-size:11px;letter-spacing:.12em;opacity:.55}}
.pl{{display:flex;align-items:center;gap:6px;font-size:12px}}strong{{font-size:15px;font-weight:500;letter-spacing:-.01em;line-height:1.2}}
.st{{font-size:11px;opacity:.6}}footer{{margin-top:40px;font-size:12px;opacity:.6}}
@media(max-width:1100px){{.row{{grid-template-columns:repeat(3,1fr)}}.m{{grid-template-columns:1fr}}}}
</style></head><body><header><div><h1>Reels <span>2027</span></h1></div>
<p class="sub">PurpleHat Events. One reel every Friday, 52 weeks, six recurring series. Weeks 1-9 are rendered; the rest are specs ready to render or shot lists for event footage. Click a card to play it.</p></header>
<div class="legend">{legend}</div>{cards}
<footer>Generated from system/calendar/plan.py · {e(cal['website'])} · contact details are placeholders.</footer></body></html>'''
    open(os.path.join(ROOT, 'CALENDAR.html'), 'w').write(doc)

if __name__ == '__main__':
    build()
