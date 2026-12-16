#!/usr/bin/env python3
"""Write specs/wNN.json for the code-rendered weeks 10-52.

Only writes a spec that does not exist yet (hand-tuned specs are never overwritten); pass --force to rewrite all of
weeks 10-52. Content comes from the calendar plan (plan.py); this file adds the template parameters and the score.
Run from anywhere:  python3 system/calendar/gen_specs.py [--force]
Then:               node system/render.mjs N --stills 2,6,10 --no-video   (smoke test)  /  node system/render.mjs N
"""
import json, sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SPECS = os.path.join(ROOT, 'specs')
GN = {'warm': 'Warm White', 'white': 'White', 'blue': 'Electric Blue'}

# ------------------------------------------------------------------ music presets (bpm, progression, bed layers)
def m_moment(bpm=96, prog=('Dmaj7', 'Bm9', 'Gmaj7', 'Asus4'), to=14):
    return {'bpm': bpm, 'start': 0, 'prog': list(prog), 'room': 0.55, 'wet': 0.22, 'layers': [
        {'kind': 'pad', 'from': 0, 'to': to, 'vel': 0.11, 'oct': 3, 'attack': 1.0},
        {'kind': 'bass', 'from': 2.5, 'to': to - 3, 'every': 4, 'vel': 0.3},
        {'kind': 'shaker', 'from': 2.5, 'to': to - 4, 'step': 0.5, 'vel': 0.06}]}

def m_groove(bpm=120, prog=('D', 'Bm7', 'Gmaj7', 'A'), a=2.5, z=15.5):
    return {'bpm': bpm, 'start': 0, 'prog': list(prog), 'room': 0.45, 'layers': [
        {'kind': 'kick', 'from': a, 'to': z - 1, 'beats': [0, 2], 'vel': 0.5},
        {'kind': 'clap', 'from': a, 'to': z - 1, 'beats': [1, 3], 'vel': 0.16},
        {'kind': 'hats', 'from': a, 'to': z - 1, 'step': 0.5, 'off': 0.5, 'vel': 0.09},
        {'kind': 'bass', 'from': a, 'to': z, 'every': 2, 'vel': 0.4},
        {'kind': 'pad', 'from': 2.0, 'to': z + 3, 'vel': 0.1, 'oct': 3}]}

def m_showcall(cue_end, prog=('Bm', 'G', 'D', 'A')):
    return {'bpm': 120, 'start': 0, 'prog': list(prog), 'room': 0.4, 'layers': [
        {'kind': 'pulse', 'from': 0, 'to': cue_end, 'step': 1, 'vel': 0.33},
        {'kind': 'drone', 'from': 0, 'to': cue_end, 'chord': 'B5', 'oct': 2, 'vel': 0.12, 'bright': 700},
        {'kind': 'hats', 'from': cue_end - 4, 'to': cue_end, 'step': 0.25, 'vel': 0.07},
        {'kind': 'pad', 'from': cue_end, 'to': cue_end + 6, 'vel': 0.12, 'oct': 3},
        {'kind': 'arp', 'inst': 'vibes', 'from': cue_end, 'to': cue_end + 4.5, 'step': 1, 'oct': 4, 'vel': 0.25, 'gain': 0.6}]}

def m_loop(bpm, dur, prog=('Dmaj7', 'Bm7', 'Gmaj7', 'A6'), arp=None):
    L = [{'kind': 'pad', 'from': 0, 'to': dur, 'vel': 0.1, 'oct': 3, 'attack': 1.0},
         {'kind': 'bass', 'from': 0, 'to': dur, 'every': 4, 'vel': 0.3}]
    if arp: L.append({'kind': 'arp', 'inst': arp, 'from': 0, 'to': dur, 'step': 1, 'oct': 4, 'vel': 0.2, 'gain': 0.6})
    return {'bpm': bpm, 'start': 0, 'prog': list(prog), 'bar': 4, 'room': 0.5, 'loop': True, 'layers': L}

def m_lab(to=22):
    return {'bpm': 120, 'start': 0, 'prog': ['Dmaj7', 'Bm9', 'Gmaj7', 'Asus4'], 'room': 0.6, 'wet': 0.24, 'layers': [
        {'kind': 'pad', 'from': 0, 'to': to, 'vel': 0.12, 'oct': 3, 'attack': 1.2, 'bright': 2200},
        {'kind': 'pulse', 'from': 1.5, 'to': to - 6, 'step': 2, 'vel': 0.25},
        {'kind': 'hats', 'from': 7.5, 'to': to - 6, 'step': 0.5, 'off': 0.25, 'vel': 0.07}]}

# ------------------------------------------------------------------ helpers
def base(n, slug, title, series, template, ground, **kw):
    d = {'week': n, 'slug': slug, 'title': title, 'series': series, 'template': template, 'ground': ground, 'ground_name': GN[ground]}
    d.update(kw); d.setdefault('blur', 4); return d

def co(items):  # [(title, desc)] -> callouts
    return [{'n': i + 1, 'title': t, 'desc': d} for i, (t, d) in enumerate(items)]

def cues(rows, start=2, step=2):  # [(q, dept, text)] -> cue rows on a 2 s grid
    return [{'q': q, 'dept': d, 'text': t, 'at': start + i * step} for i, (q, d, t) in enumerate(rows)]

def layers(n, slug, title, fig, ground, hook, items, figTitle, figLabel, glyphs=None, per=4, **kw):
    return base(n, slug, title, f'Anatomy · {fig}', 'anatomy', ground, figure='layers', hook=hook, callouts=co(items),
                figTitle=figTitle, figLabel=figLabel, per=per, glyphs=glyphs, music=m_groove(), **kw)

def showcall(n, slug, title, num, ground, clock, rows, big, line, bigSize=230):
    c = cues(rows)
    h, m = map(int, clock.pop('at').split(':')); s0 = h * 3600 + m * 60 - c[-1]['at']  # last cue lands on the round minute
    clock = {'start': f'{s0 // 3600 % 24:02d}:{s0 // 60 % 60:02d}:{s0 % 60:02d}', **clock}
    return base(n, slug, title, f'Show Call · {num:02d}', 'showcall', ground, clock=clock, standbyLead=1.0, cues=c,
                big=big, bigSize=bigSize, line=line, music=m_showcall(c[-1]['at']))

S = {}
def add(d): S[d['week']] = d

# ------------------------------------------------------------------ weeks
add(base(10, 'ramzan-nights', 'Ramzan nights', 'Moments', 'moment', 'warm', motif='lamps', strings=3, lampsPer=9,
         greet=['Ramzan Mubarak.'], sub='From all of us at PurpleHat Events.', music=m_moment(90)))
add(base(12, 'holi-in-three-colours', 'Holi, in three colours', 'Moments', 'moment', 'warm', motif='splash',
         colors=['blue', 'white', 'warm', 'blue', 'white', 'blue'], greet=['Happy Holi.', 'In three colours.'],
         music=m_moment(120, ('D', 'G', 'Em7', 'A'))))
add(layers(13, 'anatomy-corporate-events', 'Corporate Events', 'Fig. 03', 'white', ['Annual day.', 'Launch.', 'Town hall.', 'Offsite.'], [
    ('The story', 'What the room should feel and remember when it leaves.'),
    ('The stage', 'Set, screens, light and sound, built around the story.'),
    ('The room', 'Seating, flow and timing for every guest.'),
    ('The guests', 'Invites, arrivals, badges and the welcome.'),
    ('The moment', 'The one beat the whole evening is built to land.')],
    'Corporate Events', 'Fig. 03 / 07 · Corporate Events', glyphs=['rhythm', 'grid', 'toggle', 'people', 'rings']))
add(base(14, 'ugadi-six-tastes', 'Ugadi: six tastes, one year', 'Moments', 'moment', 'warm', motif='set',
         items=['Sweet', 'Sour', 'Salt', 'Bitter', 'Heat', 'Tang'], lines=['Six tastes.', 'One year.'],
         greet=['Ugadi', 'Subhakankshalu.'], music=m_moment(100, ('D', 'Gmaj7', 'Bm7', 'A'))))
add(showcall(15, 'show-call-changeover', 'Changeover', 2, 'warm', {'at': '11:30', 'left': 'Changeover', 'right': 'Session 3 · 11:30'},
    [('Q1', 'Stage', 'Lectern reset'), ('Q2', 'Sound', 'Mics swapped'), ('Q3', 'Video', 'Deck loaded'),
     ('Q4', 'Sound', 'Walk-in sting'), ('Q5', 'Stage', 'Chair to stage'), ('Q6', 'Front of house', 'Session 3')],
    'On time.', ['Twelve minutes.', 'Nobody noticed.']))
add(base(16, 'lab-networking-made-visible', 'Networking, made visible', 'Lab · 02', 'lab', 'white', sim='constellation',
         line='Who should you meet?', zones=['AI & data', 'Systems', 'Health'], people=42, seed=12,
         callouts=co([('Choose', 'At registration, each delegate picks what they want to talk about.'),
                      ('Match', 'Their dot drifts towards people who picked the same.'),
                      ('Meet', 'Lines form; the wall shows who should find whom.')]),
         final=['A room that', 'introduces itself.'], music=m_lab(20)))
add(base(18, 'dot-study-staircase-up', 'Staircase II: up', 'Dot Study · 03', 'dotstudy', 'blue', study='staircase', dir='up',
         name='Up', sub='The same steps, climbed.', loop=True, blur=5, music=m_loop(80, 12)))
add(layers(19, 'anatomy-event-management', 'Event Management', 'Fig. 04', 'warm', ['One event.', 'Every moving', 'part.'], [
    ('Venue', 'Shortlist, recce, contract, floor plan.'),
    ('Vendors', 'Production, AV, catering, transport, held to one schedule.'),
    ('Run of show', 'Every cue, minute by minute, rehearsed.'),
    ('People', 'Crew, hosts, speakers and guests, each with a brief.'),
    ('The day', 'One call, from load-in to hand-back.')],
    'Event Management', 'Fig. 04 / 07 · Event Management', glyphs=['grid', 'people', 'rhythm', 'people', 'toggle']))
add(base(21, 'lab-wayfinding', 'Wayfinding that breathes', 'Lab · 03', 'lab', 'blue', sim='floor', layout='lanes',
         requires='lab/floor lanes layout', line='Follow your dot.', visitors=4, seed=21,
         callouts=co([('Register', 'Your badge knows which hall you are in.'), ('Walk', 'The lane ahead of you lights; behind you, it fades.'),
                      ('Arrive', 'No signs to read, no queue at the help desk.')]), final=['The floor', 'shows the way.'], music=m_lab()))
add(base(22, 'telangana-formation-day', 'Telangana Formation Day', 'Moments', 'moment', 'warm', motif='year', big='2 June', bigSize=250,
         standby='Standby', standbyTag='2 June', ticks=0, lines=['Telangana Formation Day.', 'Proudly from Hyderabad.'], blur=5,
         music=m_moment(120, ('D', 'Bm7', 'Gmaj7', 'Asus4'))))
add(layers(24, 'anatomy-branding-design', 'Branding & Design', 'Fig. 05', 'white', ['An identity', 'is built,', 'not drawn.'], [
    ('Grid', 'Proportions every application will share.'),
    ('Mark', 'A symbol that survives a lanyard and a stage screen.'),
    ('Type', 'One family, set for signage, slides and badges.'),
    ('Colour', 'A small palette, flat, used the same way everywhere.'),
    ('Applications', 'Badges, stage, signage, social, merch.')],
    'Branding & Design', 'Fig. 05 / 07 · Branding & Design', glyphs=['grid', 'rings', 'rhythm', 'toggle', 'people']))
add(base(25, 'dot-study-monsoon', 'Monsoon', 'Dot Study · 04', 'dotstudy', 'white', study='rain', requires='dotstudy/rain',
         name='Monsoon', sub='Every drop is a note.', loop=True, blur=5, music=m_loop(80, 12)))
add(showcall(26, 'show-call-plan-b', 'Plan B is a plan', 4, 'warm', {'at': '18:40', 'left': 'Rain · 18:40', 'right': 'Dinner 19:30'},
    [('Q1', 'Stage', 'Canopy up'), ('Q2', 'Power', 'Power to dry side'), ('Q3', 'Front of house', 'Reroute guests'),
     ('Q4', 'Sound', 'Music indoors'), ('Q5', 'Catering', 'Dessert moves')], 'Dry.', ['Nobody', 'got wet.']))
add(base(27, 'lab-wall-that-waves-back', 'The wall that waves back', 'Lab · 04', 'lab', 'blue', sim='wall', requires='lab/wall',
         line='Hello, wall.', callouts=co([('Sense', 'A depth sensor reads people as they pass.'), ('Wave', 'Capsule switches flip in a wave that follows them.'),
                                           ('Greet', 'Every arrival gets their own hello.')]), music=m_lab()))
add(base(29, 'bonalu', 'Bonalu', 'Moments', 'moment', 'warm', motif='lamps', strings=2, lampsPer=7,
         greet=['Bonalu', 'Subhakankshalu.'], music=m_moment(96, ('D', 'G', 'Bm7', 'A'))))
add(layers(30, 'anatomy-websites-apps', 'Websites & Apps', 'Fig. 06', 'blue', ['The event', 'starts on', 'a phone.'], [
    ('Register', 'One form, one confirmation, the badge prepared.'),
    ('Schedule', 'Sessions, halls and speakers, always current.'),
    ('Ticket', 'A pass that scans at the door.'),
    ('Live', 'Q&A, polls and alerts during the day.'),
    ('After', 'Slides, certificates and feedback.')],
    'Websites & Apps', 'Fig. 06 / 07 · Websites & Apps', glyphs=['toggle', 'rhythm', 'grid', 'rings', 'people']))
add(showcall(31, 'show-call-how-we-write-a-cue', 'How we write a cue', 5, 'warm', {'at': '20:00', 'left': 'Anatomy of a cue', 'right': 'Opening 20:00'},
    [('Q14', 'Lighting', 'House to half'), ('Q15', 'Sound', 'Sting'), ('Q16', 'Video', 'Title card'), ('Q17', 'Stage', 'Host walks on')],
    'GO.', ['Number. Department.', 'Action. Trigger.'], bigSize=300))
add(base(32, 'dot-study-cradle', 'Cradle', 'Dot Study · 05', 'dotstudy', 'blue', study='cradle', requires='dotstudy/cradle',
         name='Cradle', sub='The middle dot never moves.', loop=True, blur=5, music=m_loop(90, 10.67)))
add(base(33, 'independence-day', 'Independence Day', 'Moments', 'moment', 'warm', motif='year', big='15 August', bigSize=170,
         standby='Standby', standbyTag='15 Aug', ticks=0, lines=['Free to gather.', 'Happy Independence Day.'], blur=5,
         music=m_moment(120, ('D', 'Bm7', 'Gmaj7', 'Asus4'))))
add(base(34, 'lab-live-poll', 'Live poll, live room', 'Lab · 05', 'lab', 'white', sim='poll', requires='lab/poll',
         line='Ask the room.', callouts=co([('Ask', 'A question appears on the stage screen.'), ('Vote', 'Each answer flies from a seat as a dot.'),
                                            ('See', 'Capsule bars fill while the room watches.')]), music=m_lab()))
add(base(36, 'ganesh-chaturthi', 'Ganesh Chaturthi', 'Moments', 'moment', 'blue', motif='lamps', strings=3, lampsPer=8,
         greet=['Ganesh Chaturthi', 'greetings.'], music=m_moment(96)))
add(layers(38, 'anatomy-experiential-installations', 'Experiential Installations', 'Fig. 07', 'blue', ['The floor', 'that answers,', 'in layers.'], [
    ('Idea', 'One interaction, simple enough to get in a second.'),
    ('Sensing', 'Cameras or sensors that see people, not devices.'),
    ('Software', 'Turns positions into decisions, live.'),
    ('Output', 'Light, sound and projection that answer.'),
    ('The moment', 'The bit people film and share.')],
    'Experiential Installations', 'Fig. 07 / 07 · Experiential Installations', glyphs=['rings', 'people', 'grid', 'toggle', 'rhythm']))
add(showcall(39, 'show-call-speaker-ready-room', 'Speaker ready room', 6, 'warm', {'at': '09:12', 'left': 'Speaker ready', 'right': 'Keynote 09:30'},
    [('Q1', 'Video', 'Deck received'), ('Q2', 'Video', 'Fonts checked'), ('Q3', 'Stage', 'Clicker paired'),
     ('Q4', 'Sound', 'Mic fitted'), ('Q5', 'Stage', 'Walk to stage')], 'On stage.', ['Calm is', 'a checklist.'], bigSize=210))
add(base(40, 'bathukamma', 'Bathukamma', 'Moments', 'moment', 'warm', motif='set',
         items=['Gunugu', 'Tangedu', 'Banti', 'Chamanti', 'Gummadi'], lines=['Flower', 'by flower.'],
         greet=['Bathukamma', 'Subhakankshalu.'], music=m_moment(100, ('D', 'G', 'Bm7', 'A'))))
add(base(41, 'dot-study-seven-steps', 'Seven steps', 'Dot Study · 06', 'dotstudy', 'white', study='staircase', steps=7,
         stepNames=['Event Mgmt', 'PCO', 'MICE', 'Corporate', 'Installations', 'Branding', 'Web & Apps'],
         name='Seven', sub='Seven services, one bounce.', loop=True, blur=5, music=m_loop(80, 12)))
add(base(42, 'lab-constellation', 'Constellation', 'Lab · 06', 'lab', 'blue', sim='constellation',
         line='Strangers, then not.', zones=['Founders', 'Builders', 'Investors'], people=48, seed=42,
         callouts=co([('Arrive', 'Every badge is a dot on the lobby wall.'), ('Drift', 'Shared interests pull dots together.'),
                      ('Connect', 'A line appears when two people should talk.')]), final=['A room that', 'introduces itself.'], music=m_lab(20)))
add(layers(43, 'anatomy-index', 'Seven figures, one company', 'Index', 'white', ['Seven figures.', 'One company.'], [
    ('Conferences & PCO', 'Fig. 01'), ('MICE', 'Fig. 02'), ('Corporate Events', 'Fig. 03'), ('Event Management', 'Fig. 04'),
    ('Branding & Design', 'Fig. 05'), ('Websites & Apps', 'Fig. 06'), ('Experiential Installations', 'Fig. 07')],
    'PurpleHat Events', 'Fig. 01–07 · Index', per=2))
add(base(44, 'diwali', 'Diwali', 'Moments', 'moment', 'blue', motif='lamps', strings=4, lampsPer=9, fast=True,
         greet=['A room full of light', 'starts with one.'], sub='Happy Diwali.', music=m_moment(96, ('Dmaj9', 'Gmaj7', 'Bm9', 'Asus4'))))
add(showcall(45, 'show-call-strike', 'Strike', 7, 'warm', {'at': '23:10', 'left': 'Show down', 'right': 'Venue back 06:00'},
    [('Q1', 'Lighting', 'House lights'), ('Q2', 'Front of house', 'Guests out'), ('Q3', 'Stage', 'Strike'),
     ('Q4', 'Transport', 'Load-out'), ('Q5', 'Venue', 'Hand back')], 'Handed back.', ['Leave it', 'as we found it.'], bigSize=180))
add(base(47, 'lab-follow-your-dot', 'Follow your dot', 'Lab · 07', 'lab', 'white', sim='floor', layout='lanes',
         requires='lab/floor lanes layout', line='Five halls. One floor.', visitors=6, seed=47,
         callouts=co([('Hall', 'Each guest is routed to their own hall.'), ('Lane', 'The floor lights ahead, fades behind.'),
                      ('Seat', 'Everyone sat before the doors close.')]), final=['The floor', 'shows the way.'], music=m_lab()))
add(base(48, 'dot-study-count-in', 'Count-in', 'Dot Study · 07', 'dotstudy', 'blue', study='breath', requires='dotstudy/breath',
         name='Count-in', sub='One, two, three, GO.', loop=True, blur=5, music=m_loop(90, 10.67)))
add(layers(49, 'anatomy-five-things-to-send-us', 'Five things to send us', 'Brief', 'warm', ['Planning 2028?', 'Send us', 'five things.'], [
    ('Purpose', 'Why the event exists, in one line.'),
    ('Audience', 'Who is in the room, and how many.'),
    ('Date window', 'Fixed, or a range of weeks.'),
    ('City & venue', 'Booked, shortlisted, or open.'),
    ('Budget range', 'A range is enough to start.')],
    'Send us five things.', 'The brief · DM or write to us', glyphs=['rings', 'people', 'rhythm', 'grid', 'toggle']))
add(base(50, 'field-notes-2027-logged', '2027, logged', 'Field Notes · 09', 'logbook', 'warm', role='Delegate', kicker='Logbook',
         requires='client list of 2027 events (badges below are placeholders and must be replaced)',
         badges=[{'name': 'Event name', 'lines': ['Venue', 'City'], 'date': '2027'} for _ in range(4)],
         line=['2027,', 'logged.'], music={'bpm': 100, 'start': 0.15, 'prog': ['Dmaj7', 'Bm9', 'Gmaj7', 'Asus4'], 'room': 0.5, 'layers': [
             {'kind': 'pad', 'from': 0, 'to': 14, 'vel': 0.1, 'oct': 3}, {'kind': 'bass', 'from': 1.45, 'to': 12, 'every': 4, 'vel': 0.35},
             {'kind': 'shaker', 'from': 2.5, 'to': 9.8, 'step': 0.5, 'vel': 0.07}]}))
add(showcall(51, 'show-call-last-call', 'Last call of the year', 8, 'warm', {'at': '00:00', 'left': 'Show clock', 'right': '2028 00:00'},
    [('Q48', 'Show', 'Count-in'), ('Q49', 'Show', 'Five things'), ('Q50', 'Show', '2027, logged'), ('Q51', 'Show', 'This one'), ('Q52', 'Show', 'Standby 2028')],
    'GO.', ['Fifty-two Fridays.', 'Every one called.'], bigSize=300))
add(base(52, 'seasons-greetings', "Season's greetings", 'Moments', 'moment', 'warm', motif='lamps', strings=3, lampsPer=10,
         greet=["Season's greetings."], sub='See you in 2028.', music=m_moment(90, ('Dmaj9', 'Bm9', 'Gmaj7', 'A6'))))

if __name__ == '__main__':
    force = '--force' in sys.argv
    wrote = []
    for n, d in sorted(S.items()):
        d = {k: v for k, v in d.items() if v is not None}
        p = os.path.join(SPECS, f'w{n:02d}.json')
        if os.path.exists(p) and not force: continue
        with open(p, 'w') as f: json.dump(d, f, indent=1, ensure_ascii=False); f.write('\n')
        wrote.append(n)
    print('wrote', wrote, '| requires modules:', {n: d['requires'] for n, d in S.items() if d.get('requires')})
